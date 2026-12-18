#!/usr/bin/env python3
"""jy3_bank0.py: palette bank 0 of map 4 by scene: both layers and the machines' sprite palettes 1, 2 and 14.

    fit(cuts, ...) -> a dict: banks (scenes x 16 x 3, 5 bits), the index images of the two layers, the pens of the machines'
    palettes, the loss

The scenes follow the camera's x alone (the camera goes up and down only between x 1280 and 1371): scene 0 from 256, the next
ones from each cut, the last one the arena, switched at the boss point (1792, 384: the vehicles).

A change of scene must not be seen. Each pixel of a layer keeps one entry over the whole map, so:
- an item is one arcade colour of one layer in one zone: the scenes from the first to the last camera that sees the pixel's 8 x 8
  tile (MAME's camera places, every frame of the runs), 8 px of the camera's way more at both ends;
- an entry's way over the scenes is cut into segments of one colour each; an item may only take a segment that covers its whole
  zone. So no pixel on the screen changes colour at a cut, however many entries change there;
- the machines' colours (palettes 1, 2, 14) are items of the scenes that show them; they weigh MACH of the scenery there.
The search: the 15 entries one after the other are emptied and filled again, each time with the best way of cutting the scenes into
segments and the best colour of each (exact, by dynamic programming, the other 14 as they stand); the colours are then moved to the
best of all 32,768; and again after losing a few entries at random, as long as it helps.
The colours: v9conv.py's rule (hue weighted, lightness guarded). Layer B's pixels may also take entry 0, the backdrop's black."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jy3com as C  # noqa: E402

J, V = C.J, C.V
ALL5 = np.array([(r, g, b) for r in range(32) for g in range(32) for b in range(32)], np.int64)
MACH = {"press": 0.6, "lift": 0.2, "rollers": 0.4, "vehicle": 0.4}      # a machine palette's weight, of the scenery's where it is shown
CUTS = (1000, 1520)                         # the street's two cuts: the best of the places tried (880 to 1200, 1400 to 1680); more
#                                             cuts win next to nothing (11 of them: 2 % of the cost)
POWER = 0.9                                 # an item's weight: its pixels' weight to this power (under 1 the rare colours count more)
MARGIN = 8                                  # a pixel seen so near a cut is seen across it
TOP, NTOP = 34, 2                           # entries that hold one colour over the whole map and never show on the window's lines 0 to
#                                             TOP - 1: the HUD's top group takes them there (its two pens that map 2 has in bank 1)
# the machines: (name, arcade palette) -> the first and the last camera x that show it (the runs' lists)
MACHINES = {("lift", 1): (1210, 1496), ("rollers", 2): (296, 735), ("press", 14): (514, 959), ("vehicle", 1): (1792, 1792), ("vehicle", 2): (1792, 1792)}
_lab_all = None


def cost_all(src8):
    """(n, 32768) float32: the rule's cost of each source colour shown as each 5-bit colour."""
    global _lab_all
    if _lab_all is None:
        _lab_all = V.lab(V.shown(ALL5))
    ls = V.lab(np.asarray(src8, np.float64))
    return np.concatenate([V.cost(ls[i:i + 8], _lab_all).astype(np.float32) for i in range(0, len(ls), 8)])


def cameras(runs=C.RUNS):
    """{(front x, y, back x, y): frames} over the runs."""
    cams = {}
    for r in runs:
        run = J.Run(r)
        u, n = np.unique(np.stack([run.fx, run.fy, run.bx, run.by], 1), axis=0, return_counts=True)
        for k, c in zip(map(tuple, u.tolist()), n.tolist()):
            cams[k] = cams.get(k, 0) + c
    return cams


class View:
    """What the cameras see: for each layer's pixel the frames' weight, the first and the last camera x."""

    def __init__(self, cams=None):
        self.cams = cams or cameras()
        self.pal = J.Run("j4n").pal.astype(np.int64)
        self.front, self.back = J.world("front")[0], J.world("back")[0]
        h, w = self.front.shape
        r0, r1 = J.WIN0, J.WIN0 + J.WINH
        solid = self.front >= 0
        self.W = [np.zeros((h, w), np.float32) for _ in range(2)]
        self.lo = [np.full((h, w), 9999, np.int32) for _ in range(2)]
        self.hi = [np.zeros((h, w), np.int32) for _ in range(2)]
        self.top = [np.zeros((h, w), bool) for _ in range(2)]       # seen on the top band
        self.by_x = {}                                          # the scenery's weight by the camera's x
        for (cx, cy, bx, by), n in sorted(self.cams.items()):
            n = float(n) ** 0.5                                  # a long wait in one place counts less than a walk through it
            fr = np.s_[cy + r0:cy + r1, cx:cx + 256]
            br = np.s_[by + r0:by + r1, bx:bx + 256]
            s = solid[fr]
            for k, rg, m in ((0, fr, s), (1, br, ~s)):
                self.W[k][rg] += n * m
                q = self.lo[k][rg]
                np.minimum(q, np.where(m, cx, 9999), out=q)
                q = self.hi[k][rg]
                np.maximum(q, np.where(m, cx, 0), out=q)
                self.top[k][rg][:TOP] |= m[:TOP]
            self.by_x[cx] = self.by_x.get(cx, 0) + n * s.size
        for k in (0, 1):                                        # by 8 x 8 tiles: a tile's pixels are in one zone, and all drawn
            t = lambda a: a.reshape(h // 8, 8, w // 8, 8)                                                     # noqa: E731
            up = lambda a: np.repeat(np.repeat(a, 8, 0), 8, 1)                                                # noqa: E731
            self.lo[k], self.hi[k] = up(t(self.lo[k]).min((1, 3))), up(t(self.hi[k]).max((1, 3)))
            self.top[k] = up(t(self.top[k]).any((1, 3)))
        self.layers = [self.front, self.back]
        c5 = V.to5(self.pal)
        self.cid = c5[:, 0] * 1024 + c5[:, 1] * 32 + c5[:, 2]

    def weight(self, a, b):
        return sum(v for x, v in self.by_x.items() if a <= x <= b)


def scene_of(cx, cuts):
    """The scene of a camera x; cuts: the street's, the arena's follows."""
    return int(np.searchsorted(np.array(tuple(cuts) + (C.CX1,)), cx, side="right"))


def items_of(view, k, cuts):
    """The items of layer k (0 the front, 1 the back): (rows {layer, rgb, c5, w, zone}, the item number of each pixel)."""
    marks = np.array(tuple(cuts) + (C.CX1,))
    layer, W = view.layers[k], view.W[k]
    seen = (view.hi[k] > 0) & (layer >= 0)
    a = np.searchsorted(marks, view.lo[k] - MARGIN, side="right")
    b = np.searchsorted(marks, view.hi[k] + MARGIN, side="right")
    key = np.where(seen, view.cid[np.maximum(layer, 0)] * 512 + view.top[k] * 256 + a * 16 + b, -1)
    u, inv = np.unique(key, return_inverse=True)
    inv = inv.reshape(key.shape)
    w = np.bincount(inv.ravel(), W.ravel().astype(np.float64), len(u))
    first = {}
    flat, li = inv.ravel(), layer.ravel()
    for i, p in zip(*np.unique(flat, return_index=True)):
        first[int(i)] = int(li[p])
    rows, num = [], np.full(len(u), -1)
    for i, q in enumerate(u):
        if q < 0:
            continue
        num[i] = len(rows)
        c = int(q) // 512
        rows.append({"top": bool(int(q) & 256), "layer": ("front", "back")[k], "c5": (c >> 10, c >> 5 & 31, c & 31), "rgb": tuple(int(v) for v in view.pal[first[i]]),
                     "w": float(w[i]), "zone": (int(q) >> 4 & 15, int(q) & 15)})
    return rows, num[inv]


def machine_items(view, cuts, mach=MACH):
    """The machines' items from the sprite cells they show (the runs' pictures, every object's cells at one weight)."""
    cells = J.cells()
    codes = {("lift", 1): [0x4CC, 0x4CD], ("rollers", 2): list(range(0x4B2, 0x4C2)), ("press", 14): list(range(0x4DD, 0x4E8))}
    veh = {}
    z = np.load(Path.home() / "msxports-work/v9k/jy1_runs/out/objs.npz")
    import json
    for k, p in zip(z["keys"], z["pics"]):
        k = json.loads(str(k))
        if k[0] == "o" and k[1] in (0x22, 0x23, 0x24) and k[6] != 15:
            for c, p_, *_ in json.loads(str(p)):
                if p_ in (1, 2):
                    veh.setdefault(("vehicle", p_), set()).add(c)
    codes.update({k: sorted(v) for k, v in veh.items()})
    out = []
    for m, cs in codes.items():
        n = np.zeros(16)
        for c in cs:
            n += np.bincount(cells[c].ravel(), minlength=16)
        n[0] = 0
        x0, x1 = MACHINES[m]
        for pen in np.nonzero(n)[0]:
            rgb = view.pal[256 + 16 * m[1] + int(pen)]
            f = mach[m[0]] if isinstance(mach, dict) else mach
            out.append({"top": m[0] in ("press", "vehicle"), "layer": m, "pen": int(pen), "c5": tuple(int(v) for v in V.to5(rgb)), "rgb": tuple(int(v) for v in rgb),
                        "w": float(n[pen] / n.sum() * f * view.weight(x0, x1)), "zone": (scene_of(x0, cuts), scene_of(x1, cuts))})
    return out


class Search:
    """The 15 entries as lines of segments (a, b, colour number)."""

    def __init__(self, items, ns, seed=0, cap=15):
        self.items, self.ns, self.cap = items, ns, cap
        cols = sorted({i["rgb"] for i in items})
        self.ci = np.array([cols.index(i["rgb"]) for i in items])
        self.D = cost_all(cols).astype(np.float64)                             # (colours, 32768)
        w = np.array([i["w"] for i in items], np.float64)
        self.w = np.where(w > 0, np.maximum(w, 1e-9) ** POWER, 0)
        self.w *= w.sum() / self.w.sum()
        self.zone = np.array([i["zone"] for i in items])
        self.cand = np.unique([i["c5"][0] * 1024 + i["c5"][1] * 32 + i["c5"][2] for i in items])
        isb = np.array([i["layer"] == "back" for i in items])
        self.none = self.w * np.where(isb, self.D[self.ci, 0], 2e4)            # no entry: the back's black; else never
        self.ints = [(a, b) for a in range(ns) for b in range(a, ns)]
        zid = {z: k for k, z in enumerate(self.ints)}
        self.H = np.zeros((len(self.ints), len(items)))
        for i, z in enumerate(self.zone):
            self.H[zid[tuple(z)], i] = 1
        self.inside = np.array([[A <= a and b <= B for a, b in self.ints] for A, B in self.ints], np.float64)
        self.zid = zid
        self.rng = np.random.default_rng(seed)
        self.wD = self.w[:, None] * self.D[self.ci][:, self.cand]
        self.top = np.array([i["top"] for i in items])

    def column(self, line, hud=False):
        """Each item's cost in a line (inf where no segment covers its zone), and the segment. hud: one of the top group's lines."""
        c, g = np.full(len(self.w), np.inf), np.full(len(self.w), -1)
        for k, (a, b, col) in enumerate(line):
            m = (self.zone[:, 0] >= a) & (self.zone[:, 1] <= b)
            if hud:
                m &= ~self.top
            c[m], g[m] = self.w[m] * self.D[self.ci[m], col], k
        return c, g

    def fill(self, base, hud=False):
        """The best line beside the costs base: [(a, b, colour)]."""
        gain = np.maximum(0.0, base[:, None] - self.wD)
        if hud:                                                                # one colour over the whole map
            g = gain[~self.top].sum(0)
            return [(0, self.ns - 1, int(self.cand[g.argmax()]))]
        z = self.inside @ (self.H @ gain)                                      # (intervals, candidates)
        best, arg = z.max(1), z.argmax(1)
        top = [0.0] * (self.ns + 1)
        cut = [0] * (self.ns + 1)
        for e in range(1, self.ns + 1):                                        # scenes 0..e-1
            top[e], cut[e] = max((top[s] + best[self.zid[(s, e - 1)]] + 1e-9 * (e - s), s) for s in range(e))
        out, e = [], self.ns
        while e:
            s = cut[e]
            out.append((s, e - 1, int(self.cand[arg[self.zid[(s, e - 1)]]])))
            e = s
        return out[::-1]

    def total(self, M):
        return float(np.minimum(M.min(1), self.none).sum())

    def columns(self, lines, part=0):
        """The items' costs (or the segments) in every line; the last `hud` lines are the top group's."""
        return np.stack([self.column(ln, k >= self.cap - self.hud)[part] for k, ln in enumerate(lines)], 1)

    def recolour(self, lines):
        M, G = self.columns(lines), self.columns(lines, 1)
        a = M.argmin(1)
        ok = M.min(1) < self.none
        for k in range(len(lines)):
            new = []
            for j, (s, e, c) in enumerate(lines[k]):
                m = ok & (a == k) & (G[np.arange(len(a)), a] == j)
                if m.any():
                    u = np.bincount(self.ci[m], self.w[m], len(self.D))
                    i = np.nonzero(u)[0]
                    c = int((u[i] @ self.D[i]).argmin())
                new.append((s, e, c))
            lines[k] = new
        return lines

    def relink(self, lines):
        """The tails of lines cut at the same place, shuffled."""
        for b in self.rng.permutation(self.ns - 1) + 1:
            at = [k for k, ln in enumerate(lines) if any(s == b for s, e, c in ln)]
            if len(at) > 1:
                tails = [[g for g in lines[k] if g[0] >= b] for k in at]
                for k, t in zip(at, [tails[i] for i in self.rng.permutation(len(at))]):
                    lines[k] = [g for g in lines[k] if g[0] < b] + t
        return lines

    def descend(self, lines, turns=40):
        last = None
        for t in range(turns):
            M = self.columns(lines)
            for k in self.rng.permutation(len(lines)):
                h = k >= self.cap - self.hud
                rest = np.minimum(np.delete(M, k, 1).min(1), self.none)
                new = self.fill(rest, h)
                c = self.column(new, h)[0]
                if np.minimum(rest, c).sum() < np.minimum(rest, M[:, k]).sum() - 1e-6:
                    lines[k], M[:, k] = new, c
            lines = self.recolour(lines)
            v = self.total(self.columns(lines))
            if last is not None and v > last * (1 - 1e-5):
                break
            last = v
            lines = self.relink(lines)
        return lines, v

    def run(self, kicks=60, log=False, hud=NTOP):
        self.hud = hud
        lines = []
        base = self.none.copy()
        for k in range(self.cap):
            h = k >= self.cap - hud
            lines.append(self.fill(base, h))
            base = np.minimum(base, self.column(lines[-1], h)[0])
        lines, v = self.descend(lines)
        best = ([list(x) for x in lines], v)
        for q in range(kicks):
            lines = [list(x) for x in best[0]]
            out = set(self.rng.permutation(self.cap)[:int(self.rng.integers(2, 6))].tolist())
            M = self.columns(lines)
            base = np.minimum(M[:, [k for k in range(self.cap) if k not in out]].min(1), self.none)
            for k in out:
                h = k >= self.cap - hud
                i = int(self.rng.choice(len(base), p=base / base.sum()))       # a colour that fares badly gets an entry of its own
                c = self.items[i]["c5"]
                a, b = (0, self.ns - 1) if h else self.zone[i]
                ln = [(int(a), int(b), c[0] * 1024 + c[1] * 32 + c[2])]
                ln = ([(0, int(a) - 1, int(self.rng.choice(self.cand)))] if a else []) + ln + ([(int(b) + 1, self.ns - 1, int(self.rng.choice(self.cand)))] if b < self.ns - 1 else [])
                lines[k] = ln
                base = np.minimum(base, self.column(ln, h)[0])
            lines, v = self.descend(lines, 12)
            if v < best[1] - 1e-6:
                best = ([list(x) for x in lines], v)
                if log:
                    print(f"    kick {q}: {v / self.w.sum():.2f}", flush=True)
        return best


def count_patterns(idx, box, size=8):
    """The unique patterns (8 x 8, or 16 x 16 tiles) of a layer's box (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = box
    q = idx[y0:y1, x0:x1]
    h, w = q.shape
    c = q.reshape(h // size, size, w // size, size).transpose(0, 2, 1, 3).reshape(-1, size * size)
    return len(np.unique(c, axis=0))


def numbers(S, lines, nums, layers):
    """The entries' numbers: at each cut the segments that begin take the number of a segment that ends there, so that the arcade's
    tiles keep one pattern over the zones: the pairs that hold the same arcade colours in the same layer go together."""
    n = len(lines)
    M, G = S.columns(lines), S.columns(lines, 1)
    a = M.argmin(1)
    ok = M.min(1) < S.none
    pix = np.zeros(len(S.w))                                                  # an item's pixels in the map
    for num, off in nums:
        q = num[num >= 0]
        pix[:len(S.w)] += np.bincount(q + off, minlength=len(S.w))[:len(S.w)]
    holds = {}                                                               # (line, segment) -> {(layer, colour): pixels}
    for i in np.nonzero(ok)[0]:
        k = int(a[i])
        d = holds.setdefault((k, int(G[i, k])), {})
        key = (S.items[i]["layer"], S.items[i]["rgb"])
        d[key] = d.get(key, 0) + pix[i]
    at = [[(k, 0)] for k in range(n)]
    cur = list(range(n))                                                      # the number a line has now
    num_of = {(k, 0): k for k in range(n)}
    hist = [dict(holds.get((k, 0), {})) for k in range(n)]                     # what each number has held so far
    for b in range(1, S.ns):
        new = [k for k in range(n) if any(s == b for s, e, c in lines[k])]
        free = [cur[k] for k in new]
        pairs = []
        for k in new:
            j = [i for i, g in enumerate(lines[k]) if g[0] == b][0]
            h = holds.get((k, j), {})
            for f in free:
                pairs.append((sum(min(v, hist[f].get(q, 0)) for q, v in h.items()), k, j, f))
        pairs.sort(key=lambda q: -q[0])
        done, used = set(), set()
        for v, k, j, f in pairs:
            if k in done or f in used:
                continue
            done.add(k)
            used.add(f)
            cur[k] = f
            num_of[(k, j)] = f
            for q, v2 in holds.get((k, j), {}).items():
                hist[f][q] = hist[f].get(q, 0) + v2
    P = np.zeros((n, S.ns), np.int64)
    for k in range(n):
        for j, (s, e, c) in enumerate(lines[k]):
            P[num_of[(k, j)], s:e + 1] = c
    ent = np.array([num_of[(int(a[i]), int(G[i, a[i]]))] + 1 if ok[i] else 0 for i in range(len(a))])
    return P, ent


def tiles_of(num, off, box, size=8):
    """The layer's different tiles as item numbers (rows of size x size; -1: no item)."""
    x0, y0, x1, y1 = box
    q = np.where(num >= 0, num + off, -1)[y0:y1, x0:x1].astype(np.int32)
    h, w = q.shape
    c = q.reshape(h // size, size, w // size, size).transpose(0, 2, 1, 3).reshape(-1, size * size)
    return np.unique(c, axis=0)


def unify(S, P, a, layer, num, off, box, limit):
    """Fewer patterns: a colour that takes several entries over a layer's zones makes the same arcade tile several patterns. One item
    after the other goes to an entry that the same colour has in another zone: the change that saves most patterns for the colour it
    loses, until the layer's box holds at most limit[0] patterns (and limit[1] tiles of 16 x 16). Changes a in place; returns
    (patterns and tiles before, after, the items moved, the mean cost it adds)."""
    T, T2 = tiles_of(num, off, box), tiles_of(num, off, box, 16)

    def count(b, t):
        A = np.append(b, 0).astype(np.uint8)
        return len(np.unique(A[t], axis=0))
    one = [[bool((P[k, s:e + 1] == P[k, s]).all()) for k in range(len(P))] for s, e in S.ints]
    by = {}
    for i, it in enumerate(S.items):
        if it["layer"] == layer:
            by.setdefault(it["rgb"], []).append(i)

    def cost(i, k):
        return float(S.w[i] * (S.D[S.ci[i], P[k - 1, S.zone[i][0]]] if k else S.D[S.ci[i], 0]))
    n0 = (count(a, T), count(a, T2))
    n, moved, add = n0, 0, 0.0
    while n[0] > limit[0] or n[1] > limit[1]:
        best = None
        for c, ix in by.items():
            for k in sorted({int(a[i]) for i in ix}):
                can = [i for i in ix if a[i] != k and (k == 0 or one[S.zid[tuple(S.zone[i])]][k - 1]) and not (S.top[i] and k > S.cap - S.hud)]
                for grp in [[i] for i in can] + ([can] if len(can) > 1 else []):
                    b = a.copy()
                    b[grp] = k
                    v = sum(cost(i, k) - cost(i, int(a[i])) for i in grp)
                    m = count(b, T)
                    save = n[0] - m if n[0] > limit[0] else n[1] - count(b, T2)
                    if save > 0:
                        key = v / save
                        if best is None or key < best[0]:
                            best = (key, grp, k, v)
        if best is None:
            break
        a[best[1]] = best[2]
        moved += len(best[1])
        add += best[3]
        n = (count(a, T), count(a, T2))
    return n0, n, moved, round(add / float(S.w.sum()), 3)


def de(S, P, a, sel):
    """(mean dE76, 95th centile, % past K3b's guards) of the chosen items."""
    i = [k for k in range(len(S.items)) if sel(S.items[k]) and S.w[k] > 0]
    if not i:
        return None
    src = np.array([S.items[k]["rgb"] for k in i])
    dst = np.array([ALL5[P[a[k] - 1, S.zone[k][0]]] if a[k] else (0, 0, 0) for k in i])
    f = V.figures(src, S.w[i], dst)
    return f["mean_dE"], f["p95_dE"], f["hue_swapped_pct"] + f["lightness_moved20_pct"]


FBOX, BBOX = (256, 256, 2048, 768), (256, 512, 896, 768)
STRETCH = {"A": (256, 607), "B": (608, 863), "C": (864, 1151), "D": (1152, 1399), "F": (1400, 1791), "G": (1792, 1792)}


def by_stretch(view, banks, cuts, F, B, every=5):
    """The scenery's mean dE by stretch over the cameras of the runs (each place once)."""
    r0, r1 = J.WIN0, J.WIN0 + J.WINH
    lp = V.lab(view.pal.astype(np.float64)).astype(np.float32)
    lb = np.stack([V.lab(V.shown(b)) for b in banks]).astype(np.float32)
    out = {}
    for s, (x0, x1) in STRETCH.items():
        tot = [0.0, 0]
        for cx, cy, bx, by in sorted(c for c in view.cams if x0 <= c[0] <= x1)[::every]:
            f, b = view.front[cy + r0:cy + r1, cx:cx + 256], view.back[by + r0:by + r1, bx:bx + 256]
            e = np.where(f >= 0, F[cy + r0:cy + r1, cx:cx + 256], B[by + r0:by + r1, bx:bx + 256])
            d = np.sqrt(((lp[np.where(f >= 0, f, b)] - lb[scene_of(cx, cuts)][e]) ** 2).sum(-1))
            tot[0] += float(d.sum())
            tot[1] += d.size
        out[s] = round(tot[0] / max(1, tot[1]), 2)
    return out


def fit(cuts=CUTS, seeds=range(2), view=None, kicks=60, hud=NTOP, log=False, limits=((800, 9999), (256, 255)), mach=MACH):
    view = view or View()
    ns = len(cuts) + 2
    fi, fn = items_of(view, 0, cuts)
    bi, bn = items_of(view, 1, cuts)
    mi = machine_items(view, cuts, mach)
    items = fi + bi + mi
    best = None
    for seed in seeds:
        S = Search(items, ns, seed)
        lines, v = S.run(kicks, False, hud)
        if log:
            print(f"  seed {seed}: {v / S.w.sum():.2f}", flush=True)
        if best is None or v < best[1]:
            best = (lines, v, S)
    lines, total, S = best
    P, a = numbers(S, lines, ((fn, 0), (bn, len(fi))), None)
    joined = {"front": unify(S, P, a, "front", fn, 0, FBOX, limits[0]), "back": unify(S, P, a, "back", bn, len(fi), BBOX, limits[1])}
    banks = np.zeros((ns, 16, 3), np.int64)
    for s in range(ns):
        banks[s, 1:] = ALL5[P[:, s]]
    A = np.append(a, 0)
    idxF = np.where(fn >= 0, A[np.where(fn >= 0, fn, -1)], 0).astype(np.uint8)
    nb = np.where(bn >= 0, bn + len(fi), -1)
    idxB = np.where(nb >= 0, A[nb], 0).astype(np.uint8)
    pens = {}
    for k, it in enumerate(mi):
        pens.setdefault(it["layer"], [0] * 16)[it["pen"]] = int(a[len(fi) + len(bi) + k])
    rep = {"/".join(map(str, m)): de(S, P, a, lambda i, m=m: i["layer"] == m) for m in MACHINES}
    rep["front"], rep["back"] = (de(S, P, a, lambda i, q=q: i["layer"] == q) for q in ("front", "back"))
    rep["stretches"] = by_stretch(view, banks, cuts, idxF, idxB)
    tops = list(range(S.cap - hud + 1, S.cap + 1))                              # the top group's entries
    return {"tops": tops, "banks": banks, "front": idxF, "back": idxB, "pens": pens, "cuts": tuple(cuts), "report": rep, "joined": joined, "cost": total / S.w.sum(),
            "changes": [int((P[:, s] != P[:, s + 1]).sum()) for s in range(ns - 1)], "items": items, "a": a, "P": P}


def despeck(f, most=8, sky=6, contrast=25.0):
    """The far houses' few odd pixels: where a house takes the sky's entry, a dot of its windows may not, and stands alone in the sky,
    darker than the arcade's. A group of up to `most` pixels of one entry with more of the sky's entry round it than of any other, whose
    arcade colours differ from those neighbours' by less than `contrast`, takes it too. Changes f["back"]; returns the groups' places."""
    w = J.world("back")[0]
    lab = V.lab(J.Run("j4n").pal.astype(np.float64))
    b, out = f["back"], []
    h, n = b.shape
    for _ in range(4):                                  # a group gone may leave another bare
        seen, found = (b == sky) | (b == 0), []
        for y, x in zip(*np.nonzero(~seen)):
            if seen[y, x]:
                continue
            group, todo, near, other = [], [(int(y), int(x))], set(), set()
            seen[y, x] = True
            while todo:
                q = todo.pop()
                group.append(q)
                for r in ((q[0] - 1, q[1]), (q[0] + 1, q[1]), (q[0], q[1] - 1), (q[0], q[1] + 1)):
                    if not (0 <= r[0] < h and 0 <= r[1] < n):
                        other.add(r)
                    elif b[r] == sky:
                        near.add(r)
                    elif b[r] != b[q]:
                        other.add(r)
                    elif not seen[r]:
                        seen[r] = True
                        todo.append(r)
            if len(group) > most or len(near) <= len(other):
                continue
            d = max(float(np.linalg.norm(lab[w[q]] - lab[w[r]])) for q in group for r in near if abs(q[0] - r[0]) + abs(q[1] - r[1]) == 1)
            if d < contrast:
                found.append((group, d))
        for group, d in found:
            for q in group:
                b[q] = sky
            out.append((group[0], len(group), round(d, 1)))
        if not found:
            break
    return out


if __name__ == "__main__":
    import time
    t0 = time.time()
    v = View()
    for cuts in [CUTS] + [tuple(int(x) for x in a.split(",")) for a in sys.argv[1:]]:
        r = fit(cuts, range(2), v, 60, log=True)
        print(cuts, round(time.time() - t0, 1), "s; cost", round(r["cost"], 2), "items", len(r["items"]), "changes", r["changes"], "joined", r["joined"])
        print("   ", r["report"], flush=True)
