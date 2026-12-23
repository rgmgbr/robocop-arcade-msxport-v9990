#!/usr/bin/env python3
"""oc3_bank0.py: palette bank 0 of round 8: the scenery (layer B) and the lift's cage, the one sprite of this bank.

    fit(...) -> a dict: banks (scenes x 16 x 3, 5 bits), the index image of the scenery, the cage's pens, the loss

The HUD's top group leaves this bank alone on this round: on a map that is climbed every piece of the scenery passes under it, so two entries of
its own colours (rounds 4 to 7: 14 and 15, the weapon's icon's blues) would be lost to the scenery. They stand in bank 1's 4 and 8, as on round
2 (oc3_hud.py). The black is pen 0, the backdrop. A scene is a stretch of the climb (CUTS, the camera's y); round 4's rule stands: a pixel keeps one entry over
the whole map, and an item (a colour in the scenes that see it) takes only an entry of one colour over all of them, so that nothing
on the screen changes at a cut. Over the search's scenes stands one more, by eye: the top floor's (TOP), with a yellow of its own. The rule of the colours is jy3_bank0.py's, the search nf3_tune.py's."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import oc3com as C  # noqa: E402
import oc3_sprites as S8  # noqa: E402
import jy3_bank0 as B4  # noqa: E402
import nf3_tune as TU  # noqa: E402
import om3_bank0 as B7  # noqa: E402

J, V = C.J, C.V
ALL5 = B4.ALL5
CUTS = (900,)                               # the cuts by the camera's y, from the ground up: scene 0 is the ground floor's, from the camera's y 900 on down.
                                            # Its glass bricks (world y 1152 on, in the window from 905 on) are the round's only teal, and the red of the upper
                                            # floors' signs is not seen there: one entry serves both. (Further cuts gained nothing in the search.)
TOP = 329                                   # one cut more, by eye: the top floor's scene, under this camera y. The black and yellow stripes of its shaft (world y 292-364) are the
TOP_E, TOP_C = 9, (11, 13, 0)               # map's only yellow, come into the window at camera y 328, and went to a green (dE 21 to 37); the last keypad's green light, entry 9's
YELLOW = ((71, 90, 0), (90, 104, 0), (104, 123, 1))      # only wearer, has left it at 329. So that entry is the lights' below the cut and the stripes' over it
SCENES = CUTS + (TOP,)
MARGIN = 4                                  # a pixel seen so near a cut is seen across it (the lifts move the camera 2 a tick)
R0, R1 = J.WIN0, J.WIN0 + J.WINH
THINGS = {"cage": 9.0}                      # its pictures' weight beside the scenery's (one or two stand on the screen in half of the ticks)
LAMP = ((142, 176, 221), (159, 195, 221), (56, 123, 142), (56, 104, 123))        # the wall lamps' blues, small and the only blue of the scenery:
LAMP_W = 4.0                                # by their size alone they would be grey
KICKS = 150
START = [[(8, 10, 8), (7, 9, 4), (0, 2, 1), (9, 11, 7), (5, 7, 8), (24, 25, 25), (3, 4, 1), (4, 7, 3), (0, 19, 0), (18, 22, 26), (12, 14, 12), e12,
          (7, 14, 16), (21, 24, 17), (16, 19, 17)] for e12 in ((0, 5, 3), (14, 3, 2))]        # the search's result for one scene (32 seeds, 400 kicks), then
                                            # by eye: entry 12 by scene, among the searches with the cut, and entry 9. The search had a second grey there,
                                            # 12,14,14, which the cage alone wore. It is the green light of the keypads beside the doors now, the
                                            # round's only green: 0.03 % of the scenery, so that no search would keep it (it went to the lamps' cream).
CAGE_PENS = {231: 1, 232: 11, 233: 11, 234: 15}        # the cage's four greys that had that entry, by eye: three steps of its round metal instead of one


def scene_of(cx, cy, cuts=CUTS):
    """The scene of a camera's y: 0 the lowest."""
    return sum(cy < c for c in cuts)


def cameras(runs=None):
    """{(camera x, y): frames}: the runs' (every frame), else a plain climb."""
    cams = {}
    for r in C.runs(runs):
        run = J.Run(r)
        u, n = np.unique(np.stack([run.fx, run.fy], 1), axis=0, return_counts=True)
        for k, c in zip(map(tuple, u.tolist()), n.tolist()):
            cams[k] = cams.get(k, 0) + c
    if not cams:
        cams = {(x, y): 1 for y in range(C.CY0, C.CY1 + 1, 4) for x in range(C.CX0, C.CX1 + 1, 32)}
    return {(x, y): n for (x, y), n in cams.items() if C.CX0 <= x <= C.CX1 and C.CY0 <= y <= C.CY1}


def scenery():
    """Layer B's picture: the front of the world, which covers its back everywhere (palette numbers; -1 outside the map)."""
    f, b = J.world("front")[0], J.world("back")[0]
    return np.where(f >= 0, f, b)


class View:
    """What the cameras see: each pixel's weight in frames, the first and the last scene that see it."""

    def __init__(self, cuts=CUTS, cams=None):
        self.cuts, self.ns = tuple(cuts), len(cuts) + 1
        self.cams = cams or cameras()
        self.pal = C.pal()
        self.layers = [scenery()]
        h, w = self.layers[0].shape
        self.W = [np.zeros((h, w), np.float32)]
        lo, hi = np.full((h, w), 99, np.int32), np.full((h, w), -1, np.int32)
        self.by = np.zeros(self.ns)
        for (cx, cy), n in sorted(self.cams.items()):
            n = float(n) ** 0.5                                    # a long wait in one place counts less than a walk through it
            at = np.s_[cy + R0:cy + R1, cx:cx + 256]
            near = {scene_of(cx, cy + d, self.cuts) for d in (-MARGIN, 0, MARGIN)}
            self.W[0][at] += n
            np.minimum(lo[at], min(near), out=lo[at])
            np.maximum(hi[at], max(near), out=hi[at])
            self.by[scene_of(cx, cy, self.cuts)] += n * 256 * J.WINH
        t = lambda a: a.reshape(h // 8, 8, w // 8, 8)              # by 8 x 8 tiles: a tile's pixels are in one zone, and all drawn           # noqa: E731
        up = lambda a: np.repeat(np.repeat(a, 8, 0), 8, 1)                                                    # noqa: E731
        self.lo, self.hi = [up(t(lo).min((1, 3)))], [up(t(hi).max((1, 3)))]
        self.top = [np.zeros((h, w), bool)]
        c5 = V.to5(self.pal)
        self.cid = c5[:, 0] * 1024 + c5[:, 1] * 32 + c5[:, 2]


def things(view):
    """The pictures of the sprites that take entries of bank 0: (name, image of palette numbers, weight)."""
    return [("cage", B7.picture(S8.CAGE), THINGS["cage"])]


def thing_items(view):
    """Their colours as items of all scenes, weighed by the pictures. Returns (items, pictures as item numbers)."""
    out, num, pics = [], {}, []
    tot0 = view.by.sum() / (256 * J.WINH)
    for who, img, w in things(view):
        u, n = np.unique(img[img >= 0], return_counts=True)
        q = np.full(img.shape, -1)
        for p, c in zip(u.tolist(), n.tolist()):
            if (who, p) not in num:
                num[(who, p)] = len(out)
                out.append({"top": False, "layer": who, "pen": p - 256, "c5": tuple(int(v) for v in V.to5(view.pal[p])), "rgb": tuple(int(v) for v in view.pal[p]),
                            "w": 0.0, "zone": (0, view.ns - 1)})
            out[num[(who, p)]]["w"] += c * tot0 * w
            q[img == p] = num[(who, p)]
        pics.append((q, tot0 * w))
    return out, pics


def seed_colours(S, ns, rng):
    """A start: fifteen of the items' own colours, each the one that helps most, with a little chance."""
    cost, new = S.none.copy(), []
    for _ in range(15):
        gain = np.array([(cost - np.minimum(cost, S.w * S.D[S.ci, c])).sum() for c in S.cand]) * rng.uniform(0.8, 1.0, len(S.cand))
        new.append(int(S.cand[gain.argmax()]))
        cost = np.minimum(cost, S.w * S.D[S.ci, new[-1]])
    return np.repeat(np.array(new)[:, None], ns, 1)


def nearest(S, P):
    """Each item's entry by its own colour's cost alone, of those that it may take."""
    Q = np.concatenate([np.zeros((1, P.shape[1]), np.int64), P])
    out = np.zeros(len(S.items), np.int64)
    for i, (x, y) in enumerate(S.zone):
        ok = (Q[:, x:y + 1] == Q[:, x:x + 1]).all(1)
        ok[0] = S.items[i]["layer"] == "back"
        out[i] = np.where(ok, S.D[S.ci[i], Q[:, x]], np.inf).argmin()
    return out


def top_scene(view, banks, idx, pens):
    """The top floor's scene behind the search's: its bank, and the stripes' pixels moved to its yellow. Nobody may see either colour in the other's scene."""
    pen = [p for p in range(len(view.pal)) if tuple(int(v) for v in view.pal[p]) in YELLOW]
    yellow = np.isin(view.layers[0], pen) & (view.W[0] > 0)
    lights = (idx == TOP_E) & (view.W[0] > 0)
    rows = lambda m: np.where(m.any(1))[0]                                                                # noqa: E731
    assert yellow.any() and rows(yellow).max() - R0 < TOP <= rows(lights).min() - R1 + 1, "a wearer of the top scene's entry shows on both sides of its cut"
    assert not any(TOP_E in p.values() for p in pens.values()), "a sprite wears the top scene's entry"
    banks, idx = np.concatenate([banks, banks[-1:]]), idx.copy()
    banks[-1, TOP_E], idx[yellow] = TOP_C, TOP_E
    return banks, idx


def loss(view, banks, idx):
    """The scenery's mean dE as the cameras see it, by floor (the window's middle): {the floor's top (world y): (mean, the share over 10)}."""
    lp, lb = V.lab(view.pal.astype(np.float64)), np.stack([V.lab(V.shown(b)) for b in banks])
    tot = {}
    for (cx, cy), n in sorted(view.cams.items())[::5]:
        at, s = np.s_[cy + R0:cy + R1, cx:cx + 256], scene_of(cx, cy, SCENES if len(banks) > view.ns else view.cuts)
        d = np.sqrt(((lp[view.layers[0][at]] - lb[s][idx[at]]) ** 2).sum(-1))
        r = tot.setdefault((cy + R0 + J.WINH // 2) // 128 * 128, [0.0, 0, 0])
        r[0], r[1], r[2] = r[0] + float(d.sum()), r[1] + d.size, r[2] + int((d > 10).sum())
    return {int(k): (round(a / n, 2), round(100 * c / n, 2)) for k, (a, n, c) in sorted(tot.items(), reverse=True)}


def still(T, P, a):
    """The entries' colours stay as they are given: only what wears them settles."""
    T.set(P, a)
    for _ in range(40):
        if not T.assign() + T.gather():
            break
    return T.P[1:].copy(), T.a.copy(), T.cost()


def fit(seeds=range(4), view=None, kicks=KICKS, start=START, lam=TU.LAM, log=False, seconds=None):
    """seeds, kicks: the search's starts and kicks; start: the entries' colours (scenes x 15 x 3) in the search's place, kept as they are."""
    view = view or View()
    ns = view.ns
    bi, bn = B4_items(view)
    ti, pics = thing_items(view)
    items = bi + ti
    n, off = len(items), len(bi)
    S = B4.Search(items, ns, 0)
    N = TU.pairs(view, lambda x, y: scene_of(x, y, view.cuts), bn, n, ns, R0, R1)
    for img, w in pics:
        q = np.where(img >= 0, img + off, -1)
        for A, B in ((q[:, :-1], q[:, 1:]), (q[:-1], q[1:])):
            m = (A >= 0) & (B >= 0) & (A != B)
            t = np.bincount(A[m] * n + B[m], minlength=n * n).reshape(n, n) * w
            N += (t + t.T) * (view.by / view.by.sum())[:, None, None]
    best = None
    for seed in seeds if start is None else (0,):
        rng = np.random.default_rng(seed)
        if start is None:
            P = seed_colours(S, ns, rng)
        else:
            c = np.asarray(start)
            P = (c[..., 0] * 1024 + c[..., 1] * 32 + c[..., 2]).T
        T = TU.Tune(S, N, [], (), 0, lam, seed)
        P, a, v = T.run(P, nearest(S, P), kicks, log, seconds) if start is None else still(T, P, nearest(S, P))
        if log:
            one, two = T.parts()
            print(f"  seed {seed}: {v / T.unit:.3f} = {one / T.unit:.2f} + {lam} x {two / T.unit:.2f}", flush=True)
        if best is None or v < best[0]:
            best = (v, P.copy(), a.copy(), T.unit)
    total, P, a, unit = best
    if start is not None:
        for k, it in enumerate(ti):
            a[off + k] = CAGE_PENS.get(it["pen"], a[off + k])
    banks = np.zeros((ns, 16, 3), np.int64)
    for s in range(ns):
        banks[s, 1:] = ALL5[P[:, s]]
    idx = np.where(bn >= 0, np.append(a, 0)[np.where(bn >= 0, bn, -1)], 0).astype(np.uint8)
    pens = {}
    for k, it in enumerate(ti):
        pens.setdefault(it["layer"], {})[it["pen"]] = int(a[off + k])
    if start is not None:
        banks, idx = top_scene(view, banks, idx, pens)
    rep = {"floors": loss(view, banks, idx)}
    for q in ("back", "cage"):
        rep[q] = B4.de(S, P, a, lambda i, q=q: i["layer"] == q)
    return {"banks": banks, "B": idx, "pens": pens, "report": rep, "cost": total / unit, "items": items, "a": a, "P": P, "view": view,
            "changes": [int((P[:, s] != P[:, s + 1]).sum()) for s in range(ns - 1)]}


def B4_items(view):
    """The scenery's items: rows {layer, rgb, c5, w, zone, top}, and the item number of each pixel (-1 never seen)."""
    keep = view.layers, view.W, view.lo, view.hi, view.top
    try:
        rows, num = B7.items_of(view, 0)
        for it in rows:
            it["w"] *= LAMP_W if tuple(it["rgb"]) in LAMP else 1
        return rows, num
    finally:
        view.layers, view.W, view.lo, view.hi, view.top = keep


def show(r):
    print("cost", round(r["cost"], 3), "items", len(r["items"]), "changes", r["changes"], r["report"])
    for s, b in enumerate(r["banks"]):
        print("  ", s, " ".join("%d,%d,%d" % tuple(int(v) for v in c) for c in b[1:]))
    print("   pens", r["pens"], flush=True)


if __name__ == "__main__":
    import time
    t0 = time.time()
    cuts = tuple(int(x) for x in sys.argv[1].split(",")) if len(sys.argv) > 1 and sys.argv[1] else ()
    v = View(cuts)
    print("cameras", len(v.cams), round(time.time() - t0, 1), "s")
    show(fit(range(int(sys.argv[2]) if len(sys.argv) > 2 else 3), v, int(sys.argv[3]) if len(sys.argv) > 3 else 40, None, log=True))
    print(round(time.time() - t0, 1), "s")
