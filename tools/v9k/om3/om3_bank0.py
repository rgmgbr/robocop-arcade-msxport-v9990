#!/usr/bin/env python3
"""om3_bank0.py: palette bank 0 of round 7 by scene: the front with its flights (layer A), the back (layer B), the boss's place (layer B)
with the boss (layer A), the round's own sprites that stand in this bank (turrets, spikes, the bridge's boxes).

    fit(...) -> a dict: banks (scenes x 16 x 3, 5 bits), the index images of the two layers, the boss's pens, the sprites' pens, the loss

The scenes: the walk by the camera's x (CUTS), then the lower part of the boss's place. There the walk's last scene stays above; a band at the
window's line BAND gives KBOSS entries to the boss alone, whose picture begins at line BOSS_TOP: what they hold above it (the sky, the far
walls, the water's blues) is not on the lines below. So all of him can turn green in a hit, by the same band with other colours (FLASH), and the
scenery beside him, whose greys are none of his, does not. Round 4's rule stands: a pixel keeps one entry over the whole map, and an item (a
colour of one layer in the scenes that see it) takes only an entry of one colour over all of them. So nothing jumps, neither at a cut nor when
the layers switch at the boss's place, whose scenery has the walk's entries (its black is layer B's pen 0 there). The search is jy3_bank0.py's,
the tuning nf3_tune.py's."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import om3com as C  # noqa: E402
import jy3_bank0 as B4  # noqa: E402
import nf3_tune as TU  # noqa: E402

J, V = C.J, C.V
ALL5 = B4.ALL5
CUTS = (500, 800)                           # the walk's two cuts: the best of twelve ways tried (one to four cuts)
MARGIN = 8                                  # a pixel seen so near a cut is seen across it
TOP, NTOP = B4.TOP, 2                       # the HUD's top group has entries 14 and 15 on the window's lines 0 to TOP - 1
BAND, NBAND = 55, 13                        # the lower set's band: its line and its longest run (entry k is in force from line BAND + 1 + k)
LEAD = 4                                    # the band's run begins with four entries that stay as they are: his change later, and the far building
#                                             beside him keeps its blue as low as line 65 (his first line has four to spare; the run's slot holds 12)
BOSS_TOP = 479 - 116 - 256 - C.R0           # the boss's first line (71)
KBOSS = 8                                   # his own entries: a ninth (2.05 against 2.64 for him) would take the walls' light grey under the band, and
#                                             the gate's building and the tanks beside him showed a step there
BOSS_GROUPS = ((1, 2, 3, 4, 8), (5, 6), (7,), (9,), (10,), (11,), (12, 13), (14, 15))    # his pens by entry: the best of all the ways to put 15 pens
#                                             into eight (searched whole), a hit's picture weighing FLASH; his blacks are one, his greens all apart
FLASH = 0.1                                 # a hit's picture against his plain one, in the choice of what shares an entry
THINGS = {"turret": 1.0, "spike": 2.0, "box": 1.0}
FLIGHTS = 1.5
LIMITS = (508, 60)                          # the patterns that the front with its flights and the back may take
TUNE = 60
# One of 27 long searches (seed 5: 19.57 where the lowest is 19.35; it has the fewest patterns and, unlike the lower ones, no hue swapped on the
# bridge's boxes): the walk's three scenes, entries 1 to 15; START_OWN: the boss's entries, the first and how many. A build only settles from it
START = (((23, 23, 23), (12, 12, 12), (15, 15, 15), (4, 4, 4), (8, 8, 8), (17, 17, 17), (1, 3, 9), (4, 13, 22), (15, 11, 4), (6, 8, 10), (0, 0, 0), (9, 1, 0),
          (16, 18, 20), (20, 5, 0), (0, 3, 23)),
         ((23, 23, 23), (12, 12, 12), (15, 15, 15), (4, 4, 4), (8, 8, 8), (17, 17, 17), (1, 3, 9), (4, 13, 22), (15, 11, 4), (6, 8, 10), (0, 0, 0), (1, 0, 13),
          (16, 18, 20), (20, 5, 0), (0, 3, 23)),
         ((23, 23, 23), (12, 12, 12), (15, 15, 15), (4, 4, 4), (8, 8, 8), (17, 17, 17), (0, 0, 9), (4, 13, 22), (15, 11, 4), (6, 8, 10), (0, 0, 0), (1, 0, 13),
          (16, 18, 20), (0, 10, 27), (0, 3, 23)))
START_OWN = (7, 8)
H = C.WY0 + 256


def scene_of(cx, cuts=CUTS):
    """The walk's scene of a camera's x."""
    return sum(cx >= c for c in cuts)


def cameras(runs=None):
    """{camera x: ticks before the boss's place is switched} and the ticks after it, over the runs."""
    cams, after = {}, 0
    for r in C.runs(runs):
        run = J.Run(r)
        for t, tr in run.trace.items():
            if C.stretch(tr) in "FG":
                after += 1
            else:
                cams[tr["cx"]] = cams.get(tr["cx"], 0) + 1
    if not cams:
        cams, after = {x: 2 for x in range(C.CX0, C.CX1 + 1)}, 2000
    return {x: n for x, n in cams.items() if C.CX0 <= x <= C.CX1}, after


class View:
    """What the cameras see: for each layer's pixel the ticks' weight, the first and the last scene, whether it shows on the top band."""

    def __init__(self, cuts=CUTS, cams=None):
        self.cuts, self.nw = cuts, len(cuts) + 1
        self.ns = self.nw + 1
        self.cams, self.after = cams or cameras()
        self.pal = C.pal()
        self.layers = [C.back(), C.front()]                             # 0 layer B, 1 layer A
        h, w = self.layers[0].shape
        self.W = [np.zeros((h, w), np.float32) for _ in range(2)]
        self.lo = [np.full((h, w), 99, np.int32) for _ in range(2)]
        self.hi = [np.full((h, w), -1, np.int32) for _ in range(2)]
        self.top = [np.zeros((h, w), bool) for _ in range(2)]
        self.by = np.zeros(self.ns)
        self.see = {}                                                   # scene: its pictures (camera x, first line, last line + 1, weight)
        for cx, n in sorted(self.cams.items()):
            near = {scene_of(cx + d, cuts) for d in (-MARGIN, 0, MARGIN) if C.CX0 <= cx + d <= C.CX1}
            self._add(cx, 0, J.WINH, float(n) ** 0.5, min(near), max(near), scene_of(cx, cuts))
        n = float(self.after) ** 0.5 * 8                                # (the fight: many moments of one place)
        U, L = self.nw - 1, self.nw
        self._add(C.CX1, 0, BAND + 1, n, U, U, U)
        self._add(C.CX1, BAND + 1, BAND + 1 + NBAND, n, U, L, U)
        self._add(C.CX1, BAND + 1 + NBAND, J.WINH, n, L, L, L)
        for k in (0, 1):                                                # by 8 x 8 tiles: a tile's pixels are in one zone, and all drawn
            t = lambda a: a.reshape(h // 8, 8, w // 8, 8)                                                     # noqa: E731
            up = lambda a: np.repeat(np.repeat(a, 8, 0), 8, 1)                                                # noqa: E731
            self.lo[k] = up(t(self.lo[k]).min((1, 3)))
            low = self.hi[k] == L                                       # (the boss's place by lines, not by tiles)
            self.hi[k] = np.where(low, L, up(t(np.where(low, U, self.hi[k])).max((1, 3))))
            self.top[k] = up(t(self.top[k]).any((1, 3)))
        self.hi[1][(self.hi[1] == L) & (V.to5(self.pal)[np.maximum(self.layers[1], 0)].sum(-1) == 0)] = U       # (the front's black: pen 0 there)
        c5 = V.to5(self.pal)
        self.cid = c5[:, 0] * 1024 + c5[:, 1] * 32 + c5[:, 2]

    def _add(self, cx, a, b, n, lo, hi, s):
        yf, yb, bx = C.CY + C.R0, C.BWY + C.R0, C.back_x(cx)
        f = self.layers[1][yf + a:yf + b, cx:cx + 256] >= 0
        for k, at, m in ((0, np.s_[yb + a:yb + b, bx:bx + 256], ~f), (1, np.s_[yf + a:yf + b, cx:cx + 256], f)):
            self.W[k][at] += n * m
            q = self.lo[k][at]
            np.minimum(q, np.where(m, lo, 99), out=q)
            q = self.hi[k][at]
            np.maximum(q, np.where(m, hi, -1), out=q)
            if a < TOP:
                self.top[k][at][:TOP - a] |= m[:TOP - a]
        self.by[s] += n * f.size
        self.see.setdefault(s, []).append((cx, a, b, n))


def items_of(view, k):
    """The items of a layer (0 B, 1 A): (rows {layer, rgb, c5, w, zone, top}, the item number of each pixel, -1 never seen or nothing)."""
    layer = view.layers[k]
    seen = (view.hi[k] >= 0) & (layer >= 0)
    key = np.where(seen, view.cid[np.maximum(layer, 0)] * 512 + view.top[k] * 256 + np.clip(view.lo[k], 0, 15) * 16 + np.clip(view.hi[k], 0, 15), -1)
    u, at, inv = np.unique(key, return_index=True, return_inverse=True)
    inv = inv.reshape(key.shape)
    w = np.bincount(inv.ravel(), view.W[k].ravel().astype(np.float64), len(u))
    rows, num = [], np.full(len(u), -1)
    for i, q in enumerate(u):
        if q < 0:
            continue
        num[i] = len(rows)
        c = int(q) // 512
        rows.append({"top": bool(int(q) & 256), "layer": ("back", "front")[k], "c5": (c >> 10, c >> 5 & 31, c & 31),
                     "rgb": tuple(int(v) for v in view.pal[layer.ravel()[at[i]]]), "w": float(w[i]), "zone": (int(q) >> 4 & 15, int(q) & 15)})
    return rows, num[inv]


def picture(cs, box=(-88, -144, 96, 32)):
    """Cells (code, palette, flip x, flip y, dx, dy, ...) drawn at their places: palette numbers, -1 nothing."""
    x0, y0, x1, y1 = box
    img = np.full((y1 - y0, x1 - x0), -1, np.int64)
    for c, p, fx, fy, dx, dy, *_ in cs:
        q = V.cell_pens(J.cells(), c, fx, fy)
        t = img[dy - y0:dy - y0 + 16, dx - x0:dx - x0 + 16]
        t[q > 0] = 256 + 16 * p + q[q > 0].astype(np.int64)
    return img


def things(view):
    """The pictures that take entries of bank 0 beside the layers' and the boss: (name, image of palette numbers, zone, on the top band?,
    weight). The last turret shows at the boss's place too, on lines 28 to 43: above the band."""
    U = view.nw - 1
    out = []
    for f in range(1, 8):
        out.append(("turret", picture(C.frame_cells(0x1F, f, False, 0)), (0, U), True, THINGS["turret"] * 2 / 7))
    for f in range(1, 6):
        out.append(("spike", picture(C.frame_cells(0x17, f, False, 0)), (scene_of(440, view.cuts), scene_of(768, view.cuts)), False, THINGS["spike"] * 3 / 5))
    for f in range(9, 17):
        out.append(("box", picture(C.frame_cells(0x1B, f, False, 0)), (scene_of(790, view.cuts), scene_of(1460, view.cuts)), False, THINGS["box"] / 4))
    return out


FAKE = [(31, 0, 31), (31, 31, 0), (0, 31, 31), (31, 0, 0), (0, 31, 0), (0, 0, 31), (31, 16, 0), (16, 0, 31), (0, 16, 8), (31, 16, 24)]


def boss_pens(view):
    """The boss's colours: (pens, their share of his pixels, plain colours, the hit's: palette 15's), 8 bits."""
    n = np.zeros(16)
    for f in range(1, 9):
        img = picture(C.frame_cells(C.BOSS, f, False, 1))
        n += np.bincount(img[img >= 0] - 256 - 16, minlength=16)
    p = np.nonzero(n)[0]
    return p, n[p] / n.sum(), view.pal[256 + 16 + p].astype(np.float64), view.pal[256 + 240 + p].astype(np.float64)


def boss_fit(view, k, part=FLASH, tries=200):
    """His k entries: ({pen: entry number 0 to k - 1}, plain colours, the hit's colours, (mean dE plain, in the hit))."""
    p, w, a, b = boss_pens(view)
    D = [w[:, None] * B4.cost_all(q).astype(np.float64) for q in (a, b)]
    if k == len(BOSS_GROUPS):
        g = np.array([next(i for i, q in enumerate(BOSS_GROUPS) if x in q) for x in p])
        return boss_told(p, w, a, b, g, [[int(d[g == e].sum(0).argmin()) for e in range(k)] for d in D])
    rng, best = np.random.default_rng(7), None
    for _ in range(tries):
        g = np.concatenate([np.arange(k), rng.integers(0, k, len(p) - k)])
        g = g[rng.permutation(len(p))]
        last = None
        while True:
            col = [[int(d[g == e].sum(0).argmin()) if (g == e).any() else 0 for e in range(k)] for d in D]
            c = D[0][:, col[0]] + part * D[1][:, col[1]]
            v = float(c[np.arange(len(p)), g].sum())
            if last is not None and v > last - 1e-9:
                break
            last, g = v, c.argmin(1)
        if best is None or v < best[0]:
            best = (v, g.copy(), col)
    v, g, col = best
    return boss_told(p, w, a, b, g, col)


def boss_told(p, w, a, b, g, col):
    lab = [V.lab(q) for q in (a, b)]
    de = [float((w * np.sqrt(((lab[i] - V.lab(V.shown(ALL5[col[i]]))[g]) ** 2).sum(1))).sum()) for i in (0, 1)]
    return {int(x): int(y) for x, y in zip(p, g)}, ALL5[col[0]], ALL5[col[1]], [round(x, 2) for x in de]


def thing_items(view):
    """Their colours as items of the scenes that show them, weighed by the pictures of those scenes. Returns (items, pictures as item numbers)."""
    out, num, pics = [], {}, []
    area = 256 * J.WINH
    for who, img, zone, top, w in things(view):
        tot = sum(view.by[s] for s in range(zone[0], min(zone[1], view.nw - 1) + 1)) / area * w
        u, n = np.unique(img[img >= 0], return_counts=True)
        q = np.full(img.shape, -1)
        for p, c in zip(u.tolist(), n.tolist()):
            if (who, p) not in num:
                num[(who, p)] = len(out)
                out.append({"top": top, "layer": who, "pen": p - 256, "c5": tuple(int(v) for v in V.to5(view.pal[p])),
                            "rgb": tuple(int(v) for v in view.pal[p]), "w": 0.0, "zone": zone})
            out[num[(who, p)]]["w"] += c * tot
            q[img == p] = num[(who, p)]
        pics.append((q, tot, zone))
    return out, pics


def touch(view, comp, n):
    """nf3_tune.pairs for this round's pictures: (scenes, items, items), how often two items touch. comp: (cx, a, b) -> item numbers."""
    out = np.zeros((view.ns, n, n))
    for s, pics in view.see.items():
        for cx, a, b, w in pics[::3] if s < view.nw else pics:
            q = comp(cx, a, b)
            for A, B in ((q[:, :-1], q[:, 1:]), (q[:-1], q[1:])):
                m = (A >= 0) & (B >= 0) & (A != B)
                t = np.bincount(A[m] * n + B[m], minlength=n * n).reshape(n, n) * (w * (3 if s < view.nw else 1))
                out[s] += t + t.T
    return out


def loss(view, banks, idx, runs=None):
    """The mean dE of the two layers' pixels as the cameras see them, by scene: [(the front's, the back's)]."""
    lp, lb = V.lab(view.pal.astype(np.float64)), np.stack([V.lab(V.shown(b)) for b in banks])
    tot = np.zeros((view.ns, 2, 2))
    for s, pics in view.see.items():
        for cx, a, b, w in pics[::5] if s < view.nw else pics:
            f = view.layers[1][C.CY + C.R0 + a:C.CY + C.R0 + b, cx:cx + 256]
            bx = C.back_x(cx)
            g = np.s_[C.BWY + C.R0 + a:C.BWY + C.R0 + b, bx:bx + 256]
            fi = idx[1][C.CY + C.R0 + a:C.CY + C.R0 + b, cx:cx + 256]
            if s == view.nw:                                            # (the front's black is layer B's pen 0 at the boss's place)
                fi = np.where((f >= 0) & (view.pal[np.maximum(f, 0)].sum(-1) == 0), 0, fi)
            for k, m, src, e in ((0, f >= 0, f, fi), (1, f < 0, view.layers[0][g], idx[0][g])):
                d = np.sqrt(((lp[src[m]] - lb[s][e[m]]) ** 2).sum(-1))
                tot[s, k] += (float(d.sum()), d.size)
    return [[round(float(a / max(1, n)), 2) for a, n in t] for t in tot]


def nearest(S, colours, tops, hud):
    """Each item's entry by its own colour's cost alone, of those that it may take."""
    ns = colours.shape[0]
    P = np.concatenate([np.zeros((1, ns), np.int64), (colours[..., 0] * 1024 + colours[..., 1] * 32 + colours[..., 2]).T])
    out = np.zeros(len(S.items), np.int64)
    for i, (x, y) in enumerate(S.zone):
        ok = (P[:, x:y + 1] == P[:, x:x + 1]).all(1)
        ok[0] = S.items[i]["layer"] == "back"
        if tops[i] and hud:
            ok[16 - hud:] = False
        out[i] = np.where(ok, S.D[S.ci[i], P[:, x]], np.inf).argmin()
    return out


def shape(S, items, P, a, mine, nw):
    """The scenery under the band has few greys left, and each colour's nearest one made a tank's streak of light wider there than above it. What
    is one entry above the band is one entry under it: the best for all of its colours together. Returns the items' entries so."""
    ns = P.shape[1]
    Q = np.concatenate([np.zeros((1, ns), np.int64), P])
    above = {(i["layer"], i["c5"]): int(a[k]) for k, i in enumerate(items) if i["layer"] in ("back", "front") and i["zone"][1] == nw - 1}
    groups = {}
    for k, i in enumerate(items):
        if i["layer"] in ("back", "front") and i["zone"][1] == nw and (i["layer"], i["c5"]) in above:
            groups.setdefault((i["layer"], above[i["layer"], i["c5"]]), []).append(k)
    a = a.copy()
    for ks in groups.values():
        cost = np.zeros(len(Q))
        for k in ks:
            x, y = items[k]["zone"]
            ok = (Q[:, x:y + 1] == Q[:, x:x + 1]).all(1)
            ok[[0] + sorted(mine)] = False
            cost += np.where(ok, items[k]["w"] * S.D[S.ci[k], Q[:, x]], np.inf)
        if np.isfinite(cost).any():
            a[ks] = int(cost.argmin())
    return a


def his_from(e, first):
    """The window's first line on which entry e of the boss's holds his colour."""
    return BAND + 1 + LEAD + e - first


def late(view, items, a, banks, first, own, idx):
    """idx (layer B's image, layer A's) with the pixels of the boss's place put back in their entry above the band on the lines where that one
    still has the walk's colour."""
    U, L = view.nw - 1, view.nw
    up = [np.zeros(1 << 15, np.int64) for _ in range(2)]
    for k, i in enumerate(items):
        if i["layer"] in ("back", "front") and i["zone"][1] == U:
            up[("back", "front").index(i["layer"])][i["c5"][0] * 1024 + i["c5"][1] * 32 + i["c5"][2]] = a[k]
    for k, y0, x0 in ((0, C.BWY + C.R0, C.back_x(C.CX1)), (1, C.CY + C.R0, C.CX1)):
        for y in range(BAND + 1, his_from(first + own - 1, first)):
            at = np.s_[y0 + y, x0:x0 + 256]
            e = up[k][view.cid[np.maximum(view.layers[k][at], 0)]]
            still = np.array([his_from(q, first) if first <= q < first + own else 999 for q in range(16)])[e] > y
            same = np.array([[bool((banks[lo:U + 1, q] == banks[U, q]).all()) for q in range(16)] for lo in range(U + 1)])[np.clip(view.lo[k][at], 0, U), e]
            idx[k][at] = np.where((view.layers[k][at] >= 0) & (view.hi[k][at] == L) & (e > 0) & still & same, e, idx[k][at])
    return idx


def car_pens(bank):
    """The police car's pens in the first scene's colours: {16 x palette + pen: entry}. It is nearly all greys, which the street has (mean dE 2.6;
    rounds 2 to 5's own band for it: 2.6). Its lamp's middle red takes the dark one, so that it still blinks in three steps."""
    out = {}
    for p in (4, 5):
        near = V.nearest(C.pal()[256 + 16 * p + 1:256 + 16 * p + 16], bank[1:]) + 1
        out.update({16 * p + 1 + i: int(e) for i, e in enumerate(near)})
    reds = [e for e in range(1, 16) if bank[e][0] > 2 * bank[e][1] + 4 and bank[e][0] > 2 * bank[e][2] + 4]
    out[16 * 4 + 4] = min(reds, key=lambda e: bank[e][0])
    return out


def fit(seeds=range(2), view=None, kicks=40, hud=NTOP, log=False, tune=TUNE, lam=TU.LAM, start=None, free=True, seconds=None, own=KBOSS, limits=LIMITS):
    """seeds, kicks: the search's starts and kicks; tune: the kicks of each one's tuning; start: the walk's scenes (START's form) in the search's
    place, without kicks; own: how many entries the boss has."""
    view = view or View()
    ns = view.ns
    bi, bn = items_of(view, 0)
    fi, fn = items_of(view, 1)
    flights = C.flights_alone() >= 0
    ti, pics = thing_items(view)
    area = sum(i["w"] for i in bi + fi)
    fake = [{"top": False, "layer": "boss", "pen": k, "c5": c, "rgb": tuple(int(v) for v in V.shown(np.array([c]))[0]), "w": area / 10, "zone": (view.nw, view.nw)}
            for k, c in enumerate(FAKE[:own])]                          # (his places: colours that nothing else can use)
    items = bi + fi + ti + fake
    n, off = len(items), len(bi)
    nf = np.where(fn >= 0, fn + off, -1)
    w = np.bincount(fn[flights & (fn >= 0)], view.W[1][flights & (fn >= 0)].astype(np.float64), len(fi)) * (FLIGHTS - 1)
    for i, x in zip(fi, w):                                             # the flights' own pixels weigh more: what the player climbs
        i["w"] += float(x)
    S = B4.Search(items, ns, 0)
    tops = np.array([i["top"] for i in items])

    def comp(cx, a, b):
        bx = C.back_x(cx)
        q = nf[C.CY + C.R0 + a:C.CY + C.R0 + b, cx:cx + 256]
        return np.where(q >= 0, q, bn[C.BWY + C.R0 + a:C.BWY + C.R0 + b, bx:bx + 256])
    N = touch(view, comp, n)
    for img, w, zone in pics:
        q = np.where(img >= 0, img + off + len(fi), -1)
        for A, B in ((q[:, :-1], q[:, 1:]), (q[:-1], q[1:])):
            m = (A >= 0) & (B >= 0) & (A != B)
            t = np.bincount(A[m] * n + B[m], minlength=n * n).reshape(n, n) * w
            N[zone[1]] += t + t.T
    box = (C.WX0, C.WY0, C.WX0 + 8 * C.COLS, C.WY0 + 256)
    tiles = [B4.tiles_of(nf, 0, box), B4.tiles_of(bn, 0, (256, C.BWY, 832, C.BWY + 256))]
    best = None
    for seed in seeds if start is None else (0,):
        S.rng = np.random.default_rng(seed)
        if start is None:
            lines, v = S.run(kicks, False, hud)
            P, a = B4.numbers(S, lines, ((bn, 0), (fn, off)), None)
        else:
            S.hud = hud
            c = np.asarray(tuple(start) + (start[-1],)).copy()
            assert START_OWN[1] == own
            c[-1, START_OWN[0] - 1:START_OWN[0] - 1 + own] = FAKE[:own]
            P, a = (c[..., 0] * 1024 + c[..., 1] * 32 + c[..., 2]).T, nearest(S, c, tops, hud)
        T = TU.Tune(S, N, tiles, limits, hud, lam, seed, free)
        P, a, v = T.run(P, a, tune if start is None else 0, log, seconds)
        if log:
            one, two = T.parts()
            print(f"  seed {seed}: {v / T.unit:.3f} = {one / T.unit:.2f} + {lam} x {two / T.unit:.2f}; patterns {T.counts()}", flush=True)
        mine = {int(e) for e in a[-own:]}
        low = {int(e) for i, e in zip(items[:-own], a[:-own]) if i["zone"][1] == view.nw and i["layer"] in ("back", "front")}
        if len(mine) != own or 0 in mine or low & mine:                 # (a colour of the scenery under the band took one of the boss's: no use)
            if log:
                print(f"  seed {seed}: the boss's entries {sorted(mine)} are not his alone {sorted(low & mine)}", flush=True)
            continue
        if best is None or v < best[0]:
            best = (v, P.copy(), a.copy(), T.unit, T.counts())
    if best is None:
        raise ValueError("no start left the boss his entries")
    total, P, a, unit, counts = best
    mine = [int(e) for e in a[-own:]]
    a = shape(S, items, P, a, mine, view.nw)
    # the numbers: his in a row, for the band is one run; 14 and 15 stay the HUD's
    high = [e for e in (14, 15) if e in mine]
    order = [e for e in range(1, 14) if e not in mine] + [e for e in range(1, 14) if e in mine]
    new = {e: i + 1 for i, e in enumerate(order)}
    new.update({14: 14, 15: 15} if high != [15] else {15: 14, 14: 15})
    if not high:                                                        # (his end at 13)
        pass
    a = np.array([new.get(int(e), 0) for e in a])
    P = P[[e - 1 for e in sorted(new, key=new.get)]]
    pen_of, plain, hit, bde = boss_fit(view, own)
    first = min(new[e] for e in mine)
    assert sorted(new[e] for e in mine) == list(range(first, first + own)), (mine, new)
    banks = np.zeros((ns, 16, 3), np.int64)
    for s in range(ns):
        banks[s, 1:] = ALL5[P[:, s]]
    flash = banks[-1].copy()
    # the darkest first: his black takes the entry that the walk's black has, if that is one of them
    walk = banks[-2][first:first + own]
    order = np.argsort(plain.sum(1), kind="stable")
    k0 = int(np.abs(walk).sum(1).argmin())
    place = [k0] + [i for i in range(own) if i != k0]
    at = {int(o): first + place[i] for i, o in enumerate(order)}
    for o, e in at.items():
        banks[-1][e], flash[e] = plain[o], hit[o]
    A = np.append(a, 0)
    idxB = np.where(bn >= 0, A[np.where(bn >= 0, bn, -1)], 0).astype(np.uint8)
    idxA = np.where(nf >= 0, A[nf], 0).astype(np.uint8)
    idxB, idxA = late(view, items, a, banks, first, own, (idxB, idxA))
    pens = {"boss": {p: at[g] for p, g in pen_of.items()}}
    for k, it in enumerate(ti):
        pens.setdefault(it["layer"], {})[it["pen"]] = int(a[off + len(fi) + k])
    pens["car"] = car_pens(banks[0])
    rep = {"scenes": loss(view, banks, (idxB, idxA)), "boss": bde}
    for q in ("back", "front", "turret", "spike", "box"):
        rep[q] = B4.de(S, P, a, lambda i, q=q: i["layer"] == q)
    return {"tops": list(range(S.cap - hud + 1, S.cap + 1)), "banks": banks, "flash": flash, "own": (first, own), "B": idxB, "A": idxA, "pens": pens, "report": rep,
            "cost": total / unit, "changes": [int((P[:, s] != P[:, s + 1]).sum()) for s in range(ns - 2)], "items": items, "a": a, "P": P, "view": view, "patterns": counts}


def show(r):
    print("cost", round(r["cost"], 2), "items", len(r["items"]), "changes", r["changes"], r["report"])
    for s, b in enumerate(list(r["banks"]) + [r["flash"]]):
        print("  ", s, " ".join("%d,%d,%d" % tuple(int(v) for v in c) for c in b[1:]))
    print("   boss", r["own"], r["pens"]["boss"], flush=True)


if __name__ == "__main__":
    import time
    t0 = time.time()
    v = View()
    for own in (7, 8, 9, 10):
        show(fit(range(1), v, 20, tune=20, own=own))
        print(own, round(time.time() - t0, 1), "s", flush=True)
