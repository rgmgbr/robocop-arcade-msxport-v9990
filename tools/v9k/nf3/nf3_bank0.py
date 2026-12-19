#!/usr/bin/env python3
"""nf3_bank0.py: palette bank 0 of round 5 by scene: the walls (layer B, the rail in them), the flights and the crane's cab (layer A).

    fit(...) -> a dict: banks (scenes x 16 x 3, 5 bits), the index images of the two layers, the crane's pens, the loss

The scenes follow the camera's place, x and y (scene_of): 0 the floors, 1 the top floor with its sky (the camera higher than Y1), 2 the
roof (the camera past X2). START is the search's result, so that a build only settles from it; fit(start=None) searches again. jy3_bank0.py's
rules and its search stand, with the scene's number in the place of its camera's x: a pixel keeps
one entry over the whole map, and an item (a colour of one layer in the scenes that see it) takes only an entry that holds one colour over
all of them, so that nothing on the screen changes at a cut. Layer B's black is pen 0, the backdrop."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nf3com as C  # noqa: E402
import jy3_bank0 as B4  # noqa: E402
import nf3_tune as TU  # noqa: E402

J, V = C.J, C.V
ALL5 = B4.ALL5
Y1, X2 = 420, 1312                          # the top floor's scene: the camera higher than Y1 (its sky shows from camera y 363 up; of the cuts
#                                             from 352 to 470 the one that costs least);
#                                             the roof's: its x from X2 on (the hall is out of the picture from 1280 on)
NS = 3
MARGIN = 8                                  # a pixel seen so near a cut is seen across it
TOP, NTOP = B4.TOP, 2                       # the HUD's top group takes two entries on the window's lines 0 to TOP - 1; FREE: under them each
FREE = True                                 # scene has its own two colours there (the engine puts them into MID's run at a scene's change)
CAB, LINK = 1.5, 0x424                      # the cab's and the ball's weight, of things that stand still on the roof's screen; the chain's cell
R0, R1 = J.WIN0, J.WIN0 + J.WINH
BOX = (C.WX0, C.WY0, C.WX0 + 8 * C.COLS, 1024)
LIMITS = ((638, 255), (200, 255))           # the patterns and the 16 x 16 tiles that the walls and the flights may take
FLIGHTS = 1.5                               # the flights' weight: what the player climbs
WEIGH = {(17, 11, 9): 4, (9, 9, 4): 2, (11, 11, 7): 2}              # small areas that the eye goes to: the barrels' bright band, the crates
TUNE = 100                                  # the tuning's kicks (nf3_tune.py)
FAR = 5                                     # plain()
START = (                                   # the search's result: entries 1 to 15 of each scene, our own choice for this chip's 15 at a time
    ((8, 8, 3), (14, 8, 4), (8, 2, 0), (16, 14, 12), (7, 4, 0), (4, 7, 4), (0, 2, 0), (2, 4, 2), (14, 16, 14), (21, 23, 19), (7, 9, 8), (9, 11, 9), (12, 11, 7), (17, 11, 9), (9, 7, 2)),
    ((12, 19, 19), (14, 8, 4), (12, 14, 10), (16, 14, 12), (7, 4, 0), (4, 7, 4), (0, 2, 0), (2, 4, 2), (14, 16, 14), (21, 23, 19), (7, 9, 8), (9, 11, 9), (12, 11, 7), (16, 19, 19), (9, 7, 2)),
    ((12, 19, 19), (18, 9, 1), (12, 14, 10), (2, 2, 1), (12, 8, 2), (4, 7, 4), (10, 2, 1), (2, 4, 2), (23, 14, 2), (21, 23, 19), (4, 2, 0), (9, 11, 9), (9, 7, 2), (16, 19, 19), (7, 7, 5)),
)
CAB_Y = -111                                # the cab's picture's top from its place (nf3_layers.py)


def scene_of(cx, cy):
    return 2 if cx >= X2 else 1 if cy < Y1 else 0


def path():
    """A walk through the map for a fit without captures: (camera x, y) a pixel apart, from the floors, the flights and the camera's locks."""
    out = []

    def way(x0, y0, x1, y1):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        out.extend((round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)) for i in range(n + 1))
    for a, b in zip(PATH, PATH[1:]):
        way(*a, *b)
    return out


PATH = ((256, 752), (464, 752), (512, 640), (320, 640), (256, 512), (372, 512), (320, 512), (256, 384), (638, 384), (527, 512), (400, 512), (896, 512), (832, 512),
        (656, 384), (1024, 384), (1024, 376), (912, 256), (1151, 256), (1536, 256))


def cameras(runs=None):
    """{(camera x, y): frames}: the runs' (every frame), else path()'s."""
    cams = {}
    for r in C.runs(runs):
        run = J.Run(r)
        u, n = np.unique(np.stack([run.fx, run.fy], 1), axis=0, return_counts=True)
        for k, c in zip(map(tuple, u.tolist()), n.tolist()):
            cams[k] = cams.get(k, 0) + c
    if not cams:
        for k in path():
            cams[k] = cams.get(k, 0) + 1
    return {(x, y): n for (x, y), n in cams.items() if C.CX0 <= x <= C.CX1 and C.CY0 <= y <= C.CY1}


class View:
    """What the cameras see: for each layer's pixel the frames' weight, the first and the last scene, whether it shows on the top band."""

    def __init__(self, cams=None):
        self.cams = cams or cameras()
        self.pal = C.pal()
        self.layers = [C.walls(), C.flights()]                          # 0 layer B, 1 layer A
        early = C.flights(False) >= 0                                   # (on the floors below the broken flight's own it is not there: the
        #                                                                 wall behind its lower end is seen)
        h, w = self.layers[0].shape
        self.W = [np.zeros((h, w), np.float32) for _ in range(2)]
        self.lo = [np.full((h, w), 99, np.int32) for _ in range(2)]
        self.hi = [np.full((h, w), -1, np.int32) for _ in range(2)]
        self.top = [np.zeros((h, w), bool) for _ in range(2)]
        self.by = np.zeros(NS)                                          # the picture's weight by scene
        for (cx, cy), n in sorted(self.cams.items()):
            n = float(n) ** 0.5                                         # a long wait in one place counts less than a walk through it
            at = np.s_[cy + R0:cy + R1, cx:cx + 256]
            f = (self.layers[1][at] >= 0) if cy <= C.LATE_CAM[1] else early[at]
            near = {scene_of(cx + dx, cy + dy) for dx in (-MARGIN, 0, MARGIN) for dy in (-MARGIN, 0, MARGIN)}
            near = {s for s in near if abs(s - scene_of(cx, cy)) <= 1}
            for k, m in ((0, ~f & (self.layers[0][at] >= 0)), (1, f)):
                self.W[k][at] += n * m
                q = self.lo[k][at]
                np.minimum(q, np.where(m, min(near), 99), out=q)
                q = self.hi[k][at]
                np.maximum(q, np.where(m, max(near), -1), out=q)
                self.top[k][at][:TOP] |= m[:TOP]
            self.by[scene_of(cx, cy)] += n * f.size
        for k in (0, 1):                                                # by 8 x 8 tiles: a tile's pixels are in one zone, and all drawn
            t = lambda a: a.reshape(h // 8, 8, w // 8, 8)                                                     # noqa: E731
            up = lambda a: np.repeat(np.repeat(a, 8, 0), 8, 1)                                                # noqa: E731
            self.lo[k], self.hi[k] = up(t(self.lo[k]).min((1, 3))), up(t(self.hi[k]).max((1, 3)))
            self.top[k] = up(t(self.top[k]).any((1, 3)))
        c5 = V.to5(self.pal)
        self.cid = c5[:, 0] * 1024 + c5[:, 1] * 32 + c5[:, 2]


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
                     "rgb": tuple(int(v) for v in view.pal[layer.ravel()[at[i]]]), "w": float(w[i]) * WEIGH.get((c >> 10, c >> 5 & 31, c & 31), 1), "zone": (int(q) >> 4 & 15, int(q) & 15)})
    return rows, num[inv]


def crane():
    """The crane's pictures as (what, arcade palette) -> cells (code, flip x, flip y, dx, dy): the cab, the ball, a link of its chain."""
    out = {}
    for c, p, fx, fy, dx, dy, b in C.frame_cells(0x16, 1):
        out.setdefault(("cab", p), []).append((c, fx, fy, dx, dy))
    for c, p, fx, fy, dx, dy, b in C.frame_cells(0x14, 1):
        out.setdefault(("ball", p), []).append((c, fx, fy, dx, dy))
    out[("link", 2)] = [(LINK, False, False, 0, 0)]
    return out


def cab_items(view, weight=CAB):
    """The crane's colours in the roof's scene: the cab's by arcade palette (1, 11), the ball's and its chain's (2). Those that show on the
    window's lines 0 to TOP - 1 are "top": the chain's (from line 26 on) and what the cab has in its first eight rows (lines 28-35).
    Returns (the items; the pictures as item numbers: (picture, how many are on the screen))."""
    out, num, pics = [], {}, []
    parts = crane()
    tot = view.by[NS - 1] / (256 * J.WINH) * weight                      # the roof's pictures
    top = {}
    for (who, p), cs in parts.items():
        for c, fx, fy, dx, dy in cs:
            q = V.cell_pens(J.cells(), c, fx, fy)
            for y in range(16):
                if who == "link" or who == "cab" and dy + y - CAB_Y < 8:
                    top.setdefault((who, p), set()).update(np.unique(q[y]).tolist())
    for (who, p), cs in sorted(parts.items()):
        h = sum(np.bincount(J.cells()[c].ravel(), minlength=16) for c, *_ in cs) * (12 if who == "link" else 1)
        h[0] = 0
        for pen in np.nonzero(h)[0]:
            rgb = view.pal[256 + 16 * p + int(pen)]
            num[(who, p, int(pen))] = len(out)
            out.append({"top": int(pen) in top.get((who, p), ()), "layer": (who, p), "pen": int(pen), "c5": tuple(int(v) for v in V.to5(rgb)),
                        "rgb": tuple(int(v) for v in rgb), "w": float(h[pen] * tot), "zone": (NS - 1, NS - 1)})
    for what, n in (("cab", 1), ("ball", 1), ("link", 12)):
        img = np.full((160, 160), -1)
        for (who, p), cs in parts.items():
            if who == what:
                for c, fx, fy, dx, dy in cs:
                    q = V.cell_pens(J.cells(), c, fx, fy)
                    t = img[dy + 120:dy + 136, dx + 64:dx + 80]
                    t[q > 0] = [num[(who, p, int(v))] for v in q[q > 0]]
        pics.append((img, n * tot))
    return out, pics


def loss(view, banks, idx):
    """The mean dE of the two layers' pixels as the cameras see them, by scene: {scene: (walls, flights)}."""
    lp = V.lab(view.pal.astype(np.float64)).astype(np.float32)
    lb = np.stack([V.lab(V.shown(b)) for b in banks]).astype(np.float32)
    tot = np.zeros((len(banks), 2, 2))
    for cx, cy in sorted(view.cams)[::7]:
        at, s = np.s_[cy + R0:cy + R1, cx:cx + 256], scene_of(cx, cy)
        f = view.layers[1][at] >= 0
        for k, m in ((0, ~f & (view.layers[0][at] >= 0)), (1, f)):
            d = np.sqrt(((lp[view.layers[k][at][m]] - lb[s][idx[k][at][m]]) ** 2).sum(-1))
            tot[s, k] += (float(d.sum()), d.size)
    return {s: [round(a / max(1, n), 2) for a, n in tot[s]] for s in range(len(banks))}


def nearest(S, colours, tops, hud):
    """Each item's entry by its own colour's cost alone, of those that it may take."""
    P = np.concatenate([np.zeros((1, NS), np.int64), (colours[..., 0] * 1024 + colours[..., 1] * 32 + colours[..., 2]).T])
    out = np.zeros(len(S.items), np.int64)
    for i, (x, y) in enumerate(S.zone):
        ok = (P[:, x:y + 1] == P[:, x:x + 1]).all(1)
        ok[0] = S.items[i]["layer"] == "back"
        if tops[i] and hud:
            ok[16 - hud:] = False
        out[i] = np.where(ok, S.D[S.ci[i], P[:, x]], np.inf).argmin()
    return out


def plain(S, banks, a, tops, hud):
    """The rule's cost weighs the hue, and for a nearly grey colour that can choose a vivid entry of the same hue: the letters of EXIT, 23 pixels
    of the whole map, were as teal as the sky. An item of the walls whose entry is farther than the nearest one by more than FAR (CIELAB)
    takes the nearest. Returns the entries and the items that moved."""
    lab, out, odd = np.stack([V.lab(V.shown(b)) for b in banks]), a.copy(), []
    for i, (x, y) in enumerate(S.zone):
        if S.items[i]["layer"] != "back":
            continue
        ok = (banks[x:y + 1] == banks[x:x + 1]).all((0, 2))
        if tops[i] and hud:
            ok[16 - hud:] = False
        d = np.sqrt(((lab[x] - V.lab(np.array(S.items[i]["rgb"], np.float64)[None])[0]) ** 2).sum(1))
        if d[a[i]] > np.where(ok, d, np.inf).min() + FAR:
            out[i] = np.where(ok, d, np.inf).argmin()
            odd.append(i)
    return out, odd


def fit(seeds=range(2), view=None, kicks=60, hud=NTOP, log=False, cab=CAB, limits=LIMITS, tune=TUNE, lam=TU.LAM, flights=FLIGHTS, start=None, free=FREE):
    """seeds, kicks: the search's starts and kicks (jy3_bank0.py); tune: the kicks of each one's tuning (nf3_tune.py); start: the entries'
    colours (scenes x 15 x 3) in the search's place, without kicks; flights: their pixels' weight; free: FREE."""
    view = view or View()
    bi, bn = items_of(view, 0)
    fi, fn = items_of(view, 1)
    for i in fi:
        i["w"] *= flights
    ci, pics = cab_items(view, cab)
    items = bi + fi + ci
    n, off = len(items), len(bi)
    nf = np.where(fn >= 0, fn + off, -1)
    S = B4.Search(items, NS, 0)
    tops = np.array([i["top"] for i in items])
    N = TU.pairs(view, scene_of, np.where(nf >= 0, nf, bn), n, NS, R0, R1)
    for k in range(off, off + len(fi)):                                 # (the flights' own steps weigh as their pixels)
        N[:, k, off:off + len(fi)] *= flights
    for img, w in pics:
        q = np.where(img >= 0, img + off + len(fi), -1)
        for A, B in ((q[:, :-1], q[:, 1:]), (q[:-1], q[1:])):
            m = (A >= 0) & (B >= 0) & (A != B)
            t = np.bincount(A[m] * n + B[m], minlength=n * n).reshape(n, n) * w
            N[NS - 1] += t + t.T
    rb = C.ring(bn)
    tiles = [B4.tiles_of(rb, 0, (0, 0, rb.shape[1], rb.shape[0]), size) for size in (8, 16)]
    best = None
    for seed in seeds if start is None else (0,):
        S.rng = np.random.default_rng(seed)
        if start is None:
            lines, v = S.run(kicks, False, hud)
            P, a = B4.numbers(S, lines, ((bn, 0), (fn, off)), None)
        else:
            S.hud = hud
            c = np.asarray(start)
            P, a = (c[..., 0] * 1024 + c[..., 1] * 32 + c[..., 2]).T, nearest(S, c, tops, hud)
        T = TU.Tune(S, N, tiles, limits[0], hud, lam, seed, free)
        P, a, v = T.run(P, a, tune if start is None else 0, log)
        if log:
            one, two = T.parts()
            print(f"  seed {seed}: {v / T.unit:.3f} = {one / T.unit:.2f} + {lam} x {two / T.unit:.2f}; patterns, tiles {T.counts()}", flush=True)
        if best is None or v < best[0]:
            best = (v, P.copy(), a.copy(), T.counts(), T.unit)
    total, P, a, counts, unit = best
    if counts[0] > limits[0][0] or counts[1] > limits[0][1]:
        print("nf3_bank0: layer B passes its limits:", counts, limits[0], flush=True)
    banks = np.zeros((NS, 16, 3), np.int64)
    for s in range(NS):
        banks[s, 1:] = ALL5[P[:, s]]
    a, odd = plain(S, banks, a, tops, hud)
    A = np.append(a, 0)
    idxB = np.where(bn >= 0, A[np.where(bn >= 0, bn, -1)], 0).astype(np.uint8)
    idxA = np.where(nf >= 0, A[nf], 0).astype(np.uint8)
    pens = {}
    for k, it in enumerate(ci):
        pens.setdefault(it["layer"], [0] * 16)[it["pen"]] = int(a[off + len(fi) + k])
    rep = {"scenes": loss(view, banks, (idxB, idxA))}
    for q in ("back", "front", ("cab", 1), ("cab", 11), ("ball", 2), ("link", 2)):
        rep[str(q)] = B4.de(S, P, a, lambda i, q=q: i["layer"] == q)
    return {"tops": list(range(S.cap - hud + 1, S.cap + 1)), "banks": banks, "B": idxB, "A": idxA, "pens": pens, "joined": counts, "report": rep, "cost": total / unit,
            "changes": [int((P[:, s] != P[:, s + 1]).sum()) for s in range(NS - 1)], "items": items, "a": a, "P": P, "odd": odd}


if __name__ == "__main__":
    import time
    t0 = time.time()
    v = View()
    print("cameras", len(v.cams), round(time.time() - t0, 1), "s")
    for hud in (2, 0):
        r = fit(range(2), v, 40, hud=hud, log=True)
        print("hud", hud, round(time.time() - t0, 1), "s; cost", round(r["cost"], 2), "items", len(r["items"]), "changes", r["changes"])
        print("   ", r["report"], flush=True)
        for s in range(NS):
            print("   ", s, [tuple(int(v) for v in c) for c in r["banks"][s][1:]])
