#!/usr/bin/env python3
"""ot3_bank0.py: palette bank 0 of round 9: the front and the city behind the top row's window panes, and the lift's cage.

    fit(...) -> a dict: banks (scenes x 16 x 3, 5 bits), the index images of the front and of the city, the cage's pens, the loss

The tower is an L: a shaft that is climbed (layer B shows it, dot for dot with the camera) and the top row over it. The front of that row has six
panes that are holes (world x 579-863, y 320-479); behind them the arcade's back layer, the city, moves a quarter of the camera's way. While the
camera moves there the front is layer A's and the city layer B's, BOTH in this bank; in the fight the camera stands and layer B has the two in one
picture, layer A the robot. So front and city have ONE set of fifteen, and nothing changes its colour when the layers change hands.

The scenes: 0 the shaft from the camera's y CUTS on down, 1 its top floor and the row's left part, 2 the row from the camera's x CUT[0] on, where the
city comes in (from 324 on), 3 from CUT[1] on (the rescue and the talk). Round 4's rule stands: a pixel keeps one entry over the whole map, and an item
(a colour in the scenes that see it) takes only an entry of one colour over all of them, so that nothing on the screen changes at a cut. The front never
takes pen 0 (a hole in layer A), the city may (black). The rule of the colours is jy3_bank0.py's, the search nf3_tune.py's; the choice among its best sets
was made by eye (the buildings' light sides, the blue of the floors' numbers), two entries of it moved by hand."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ot3com as C  # noqa: E402
import oc3_sprites as S8  # noqa: E402
import jy3_bank0 as B4  # noqa: E402
import nf3_tune as TU  # noqa: E402
import om3_bank0 as B7  # noqa: E402

J, V = C.J, C.V
ALL5 = B4.ALL5
CUT = (320, 640)                                # the camera's x from which the next scene holds, on the top row
CUTS = (388,)                                   # the camera's y under which the next scene holds, in the shaft: 12 px from the first place on either side where an
#                                                 entry that changes shows (y 376 and 400)
MARGIN = 4                                      # a pixel seen so near a cut is seen across it
R0, R1 = J.WIN0, J.WIN0 + J.WINH
CAGE_W = 9.0                                # the cage's pictures' weight beside the scenery's (round 8's)
TALK_W = ((1, .03), (5, .01))                # the talk's two whites, palette 5's: their weight, a share of the last scene's pixels
KICKS = 150
START = [[[int(v) for v in c.split(",")] for c in s.split()] for s in (      # the best of a long search: each scene's entries 1 to 15
    "7,11,9 16,20,25 7,7,3 4,4,7 12,12,7 0,1,1 3,8,6 19,21,18 16,12,12 23,24,24 12,3,2 0,4,2 21,21,13 4,6,6 12,15,15",
    "7,11,9 16,20,25 7,7,3 23,25,22 12,12,7 0,1,1 3,8,6 19,21,18 16,12,12 23,24,24 12,3,2 0,4,2 21,21,13 4,6,6 12,15,15",
    "7,11,9 13,15,13 7,7,3 23,25,22 12,12,7 0,1,1 3,8,6 19,21,18 16,12,12 13,19,19 12,3,2 0,4,2 21,21,13 4,6,6 12,15,15",
    "7,11,9 13,15,13 7,7,3 23,25,22 12,12,7 0,1,1 3,8,6 19,21,18 27,27,27 13,19,19 12,3,2 0,4,2 21,21,13 4,6,6 12,15,15")]
# the cage's pens by round 8's entries (tools/v9k/oc3/oc3_bank0.py): its record is round 8's when the six greys stand at those numbers
CAGE_OF = {3: (225, 227, 228), 5: (229, 230), 1: (231,), 11: (232, 233), 15: (234, 235), 6: (236, 237, 238, 239)}


def back_x(cx):
    """The city's x at the window's left edge for a camera's x."""
    return 256 + ((cx - 256) >> 2)


def scene_of(cx, cy, cut=CUT, cuts=CUTS):
    """The scene of a camera: cuts, the shaft's by its y (the first scene is from the first of them on down); then the row's one by its x."""
    return len(cuts) + sum(cx >= x for x in cut) if cy <= C.ROW_CY + 8 and cx >= cut[0] else sum(cy < y for y in cuts)


def cameras(runs=None):
    """{(camera x, y): frames} of the runs; the boss's place at this edition's one camera."""
    cams = {}
    for r in C.runs(runs):
        run = J.Run(r)
        locked = False
        for t in sorted(run.ticks):
            cx, cy, _ = run.ticks[t]
            locked = locked or cx >= C.BOSS_CX
            if locked and cx < 524:
                cx = C.LOCK_CX
            cams[cx, cy] = cams.get((cx, cy), 0) + 1
    if not cams:
        cams = {(256, y): 1 for y in range(C.CY0, C.CY1 + 1, 4)}
        cams.update({(x, 256): 2 for x in range(256, 769, 2)})
    return {(int(x), int(y)): n for (x, y), n in cams.items() if C.CX0 <= x <= C.CX1 and C.CY0 <= y <= C.CY1}


def layers():
    """[the city, the front]: palette numbers by world place; the front -1 where it is a hole or nothing."""
    return [J.world("back")[0], J.world("front")[0]]


def city_at(cx, cy):
    """The city's part behind the window for a camera (a slice of the city's picture)."""
    bx = back_x(cx)
    return np.s_[cy + R0:cy + R1, bx:bx + 256]


class View:
    """What the cameras see: each layer's pixels' weight in frames, the first and the last scene that see them."""

    def __init__(self, cut=CUT, cams=None, cuts=CUTS):
        self.cut, self.cuts = (cut,) if isinstance(cut, int) else tuple(cut), tuple(cuts)
        self.ns = len(self.cuts) + len(self.cut) + 1
        self.cams = cams or cameras()
        self.pal = C.pal()
        self.layers = layers()
        h, w = self.layers[1].shape
        self.W = [np.zeros((h, w), np.float32) for _ in range(2)]
        lo, hi = [np.full((h, w), 99, np.int32) for _ in range(2)], [np.full((h, w), -1, np.int32) for _ in range(2)]
        self.by = np.zeros(self.ns)
        for (cx, cy), n in sorted(self.cams.items()):
            n = float(n) ** 0.5                                    # a long wait in one place counts less than a walk through it
            near = {self.scene(cx + d, cy + e) for d, e in ((0, 0), (-MARGIN, 0), (MARGIN, 0), (0, -MARGIN), (0, MARGIN))}
            at = np.s_[cy + R0:cy + R1, cx:cx + 256]
            f = self.layers[1][at] >= 0
            for k, a, m in ((1, at, f), (0, city_at(cx, cy), ~f)):
                if m.any():
                    self.W[k][a] += n * m
                    q = lo[k][a]
                    np.minimum(q, np.where(m, min(near), 99), out=q)
                    q = hi[k][a]
                    np.maximum(q, np.where(m, max(near), -1), out=q)
            self.by[self.scene(cx, cy)] += n * f.size
        t = lambda a: a.reshape(h // 8, 8, w // 8, 8)              # by 8 x 8 tiles: a tile's pixels are in one zone, and all drawn           # noqa: E731
        up = lambda a: np.repeat(np.repeat(a, 8, 0), 8, 1)                                                    # noqa: E731
        self.lo, self.hi = [up(t(a).min((1, 3))) for a in lo], [up(t(a).max((1, 3))) for a in hi]
        self.top = [np.zeros((h, w), bool) for _ in range(2)]
        c5 = V.to5(self.pal)
        self.cid = c5[:, 0] * 1024 + c5[:, 1] * 32 + c5[:, 2]

    def scene(self, cx, cy):
        return scene_of(cx, cy, self.cut, self.cuts)


def picture_of(view, num, cx, cy):
    """The window's picture of a camera out of two world images (num: [the city's, the front's], -1 nothing)."""
    f = num[1][cy + R0:cy + R1, cx:cx + 256]
    hole = view.layers[1][cy + R0:cy + R1, cx:cx + 256] < 0
    return np.where(hole, num[0][city_at(cx, cy)], f)


def pairs(view, num, n):
    """(scenes, items, items): how often two items touch, by scene, over the cameras (a third of them)."""
    out = np.zeros((view.ns, n, n))
    for k, ((cx, cy), c) in enumerate(sorted(view.cams.items())):
        if k % 3 and c < 300:
            continue
        q = picture_of(view, num, cx, cy)
        w = float(c) ** 0.5 * (3 if c < 300 else 1)
        for A, B in ((q[:, :-1], q[:, 1:]), (q[:-1], q[1:])):
            m = (A >= 0) & (B >= 0) & (A != B)
            t = np.bincount(A[m] * n + B[m], minlength=n * n).reshape(n, n) * w
            out[view.scene(cx, cy)] += t + t.T
    return out


def cage_items(view):
    """The cage's colours as items of the scene that shows it, by round 8's six greys: the pens of one grey are one item each, tied by `tie`."""
    img = B7.picture(S8.CAGE)
    u, n = np.unique(img[img >= 0], return_counts=True)
    n0 = len(view.cuts) + 1                                    # (the scenes of the shaft and of the row's left part)
    tot = view.by[:n0].sum() / (256 * J.WINH) * CAGE_W
    rows = [{"top": False, "layer": "cage", "pen": int(p) - 256, "c5": tuple(int(v) for v in V.to5(view.pal[p])), "rgb": tuple(int(v) for v in view.pal[p]),
             "w": float(c) * tot, "zone": (0, n0 - 1)} for p, c in zip(u.tolist(), n.tolist())]
    num = {r["pen"] + 256: i for i, r in enumerate(rows)}
    q = np.full(img.shape, -1)
    for p, i in num.items():
        q[img == p] = i
    return rows, q, tot


# (layer, colour) or (layer, colour, the first and the last scene that see it): an entry chosen by eye, not the search's:
# - the far buildings' grey (dE 7.8; the sky's entry has 5.9). In the sky's entry they were gone but for their shaded edges, thin lines in the sky; in this one,
#   the shaded sides' own, they stand as the arcade's do
# - the lit edge of the sign at the row's left end (dE 11 and 13): both greys stood in the buildings' light entry (19 and 12), a white corner on a dark sign
BY_EYE = {("back", (104, 142, 142)): 15, ("front", (104, 123, 104), (1, 2)): 15, ("front", (123, 142, 123), (1, 2)): 15}
# (colour, 8 bits): what its pixels count beside the others': small things that the eye goes to and that a search by size alone would lose
WEIGHT = {(159, 176, 104): 5, (142, 142, 71): 5, (208, 208, 142): 6, (176, 176, 104): 6, (104, 104, 34): 3,                     # the lamps' yellow light
          (142, 17, 1): 12, (104, 0, 0): 8, (90, 0, 0): 8, (71, 1, 0): 5, (123, 56, 34): 4, (104, 34, 17): 4,                   # the red of the signs
          (123, 159, 208): 5, (142, 176, 208): 5, (56, 104, 123): 2, (56, 123, 142): 3,                                         # the blue of the floors' numbers
          (56, 90, 71): 3, (1, 34, 17): 1.5,                                                                                    # the wall's relief: its lit edges, its shadows
          (195, 208, 176): 2.5, (195, 208, 195): 2.5, (176, 195, 176): 2, (159, 176, 159): 2, (176, 176, 142): 1.5}             # the windows' and the buildings' light sides


def fit(seeds=range(4), view=None, kicks=KICKS, start=START, lam=TU.LAM, log=False, seconds=None, warm=None):
    """seeds, kicks: the search's starts and kicks; start: the entries' colours (scenes x 15 x 3), kept as they are; warm: the same, where the search begins."""
    view = view or View()
    ns = view.ns
    items, num = [], []
    for k in (0, 1):
        rows, nm = B7.items_of(view, k)
        for it in rows:
            it["w"] *= WEIGHT.get(tuple(it["rgb"]), 1)
        num.append(np.where(nm >= 0, nm + len(items), -1))
        items += rows
    off = len(items)
    ci, cq, cw = cage_items(view)
    items += ci
    for p, w in TALK_W:                                         # (the talk's letters: the last scene's)
        items.append({"top": False, "layer": "talk", "pen": p, "c5": tuple(int(v) for v in V.to5(view.pal[80 + p])), "rgb": tuple(int(v) for v in view.pal[80 + p]),
                      "w": w * view.by[-1], "zone": (view.ns - 1, view.ns - 1)})
    n = len(items)
    S = B4.Search(items, ns, 0)
    if getattr(view, "_pairs", None) is None:
        view._pairs = pairs(view, num, n)
    N = view._pairs.copy()
    q = np.where(cq >= 0, cq + off, -1)
    for A, B in ((q[:, :-1], q[:, 1:]), (q[:-1], q[1:])):
        m = (A >= 0) & (B >= 0) & (A != B)
        t = np.bincount(A[m] * n + B[m], minlength=n * n).reshape(n, n) * cw
        N[0] += t + t.T
    best = None
    import oc3_bank0 as B8
    for seed in seeds if start is None else (0,):
        rng = np.random.default_rng(seed)
        if start is None:
            P = B8.seed_colours(S, ns, rng) if warm is None else (np.asarray(warm) @ (1024, 32, 1)).T
        else:
            c = np.asarray(start)
            P = (c[..., 0] * 1024 + c[..., 1] * 32 + c[..., 2]).T
        T = TU.Tune(S, N, [], (), 0, lam, seed)
        P, a, v = T.run(P, B8.nearest(S, P), kicks, log, seconds) if start is None else B8.still(T, P, B8.nearest(S, P))
        if log:
            one, two = T.parts()
            print(f"  seed {seed}: {v / T.unit:.3f} = {one / T.unit:.2f} + {lam} x {two / T.unit:.2f}", flush=True)
        if best is None or v < best[0]:
            best = (v, P.copy(), a.copy(), T.unit)
    total, P, a, unit = best
    for i, it in enumerate(items):
        q = (it["layer"], it["rgb"])
        e = BY_EYE.get(q, BY_EYE.get((*q, tuple(it["zone"])))) if start is not None else None
        if e is not None:
            assert len(set(P[e - 1, it["zone"][0]:it["zone"][1] + 1].tolist())) == 1, (it, e, "is not one colour over its scenes")
            a[i] = e
    banks = np.zeros((ns, 16, 3), np.int64)
    for s in range(ns):
        banks[s, 1:] = ALL5[P[:, s]]
    idx = [np.where(nm >= 0, np.append(a, 0)[np.where(nm >= 0, nm, -1)], 0).astype(np.uint8) for nm in num]
    pens = {"cage": {it["pen"]: int(a[off + k]) for k, it in enumerate(ci)}}
    return {"banks": banks, "city": idx[0], "front": idx[1], "hole": view.layers[1] < 0, "pens": pens, "cost": total / unit, "items": items, "a": a, "P": P, "view": view,
            "changes": [int((P[:, s] != P[:, s + 1]).sum()) for s in range(ns - 1)]}


def loss(r):
    """The mean dE of the front's and the city's pixels as the cameras see them, by place."""
    view, banks = r["view"], r["banks"]
    lp, lb = V.lab(view.pal.astype(np.float64)), np.stack([V.lab(V.shown(b)) for b in banks])
    tot = {}
    for k, ((cx, cy), n) in enumerate(sorted(view.cams.items())):
        if k % 4:
            continue
        s = view.scene(cx, cy)
        at = np.s_[cy + R0:cy + R1, cx:cx + 256]
        f = view.layers[1][at]
        c = city_at(cx, cy)
        for who, m, src, e in (("front", f >= 0, f, r["front"][at]), ("city", f < 0, view.layers[0][c], r["city"][c])):
            if m.any():
                d = np.sqrt(((lp[src[m]] - lb[s][e[m]]) ** 2).sum(-1))
                q = tot.setdefault((f"row {s - len(view.cuts)}" if s > len(view.cuts) else "shaft" if cy > C.ROW_CY + 8 else "row's left", who), [0.0, 0, 0])
                q[0], q[1], q[2] = q[0] + float(d.sum()), q[1] + d.size, q[2] + int((d > 10).sum())
    return {f"{a} {b}": (round(x / n, 2), round(100 * c / n, 2)) for (a, b), (x, n, c) in sorted(tot.items())}


def show(r):
    print("cost", round(r["cost"], 3), "items", len(r["items"]), "changes", r["changes"], loss(r))
    for s, b in enumerate(r["banks"]):
        print("  ", s, " ".join("%d,%d,%d" % tuple(int(v) for v in c) for c in b[1:]))
    print("   cage", r["pens"]["cage"], flush=True)


if __name__ == "__main__":
    import time
    t0 = time.time()
    cut = int(sys.argv[1]) if len(sys.argv) > 1 else CUT
    v = View(cut)
    print("cameras", len(v.cams), round(time.time() - t0, 1), "s", flush=True)
    show(fit(range(int(sys.argv[2]) if len(sys.argv) > 2 else 3), v, int(sys.argv[3]) if len(sys.argv) > 3 else 40, None, log=True))
    print(round(time.time() - t0, 1), "s")
