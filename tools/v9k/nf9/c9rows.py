#!/usr/bin/env python3
"""c9rows.py (nf9, 2026-12-19): the roof's crate of round 5 across each switch between sprites and layer A (msx/v9k/v9crate5.asm).

    c9rows.py RUN ROM [--round N] [--sheet OUT.png] [--spoil shift|bank|late]

RUN: a run with V9990 frames in a row (tools/v9k/nf9/c9lab.tcl, tools/v9k/nf4/n4rows.tcl, or tools/v9k/nf6/c5end.tcl's bursts: --jyb NAME);
ROM: its prefix. For every change of "the crate is in layer A" (tools/v9k/nf4/n4chk.py crates(), by the rules' bytes) the frames from N (10)
before the first one that shows the new state to N after it:
  1. each is the model's picture (tools/v9k/nf3/v9pic5.py) in every pixel;
  2. the crate, the sky and the rail round it (world x 1541-1596, y 432-491): each pixel that no person, shot or letter covers in two
     frames running has the same colour in both, at its place in the world. The frames' own pixels: no model, but for who covers what. In
     the tick of his hit the crate itself turns green, then it is gone: there the sky and the rail alone.
--spoil: a fault put into the frames behind the switch (the crate one pixel off, in another bank's colours; a frame with a hole): 1 and 2 must fail."""
import sys
from pathlib import Path

import numpy as np

K = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(K / "tools/v9k" / d) for d in ("jy4", "nf4", "nf6")]
import c5chk  # noqa: E402
import j4chk  # noqa: E402
import n4chk  # noqa: E402

BOX = (1541, 1597, 432, 492)                                    # the crate (1553-1584, 448-479) and what is round it
CRATE = (1553, 1585, 448, 480)


def states(c):
    """[(picture, in the layer)] of the run, in order."""
    return sorted(c.crate.items())


def switches(c):
    out, st = [], states(c)
    for (a, i), (b, j) in zip(st, st[1:]):
        if i != j:
            out.append((b, j))
    return out


def picture(c, n):
    """(the frame that the model makes of picture n, who covers each pixel: 0 or less nobody, the camera's corner in the world)"""
    p, cam, objs, blink, left = c.done[n]
    roof = c.arena(p)
    st = {"cam": list(cam), "objs": objs, "behind": [bool(q[3] & 2) for q in objs], "blink": blink, "text": c.text(p),
          "late": bool((c.next.get(n) or p).b(n4chk.LATE)), "gone": c.gone(n, p), "red": c.red(p), "cab": c.cab(p) if roof else None, "crate": c.crate.get(n)}
    m = c.d.draw(st, limit=16)
    return (m.rgb.astype(int) + 4) * 31 // 255, m.who, (cam[0], cam[1] + 36), objs


def spoiled(a, cam, what, i):
    x0, x1, y0, y1 = CRATE[0] - cam[0], CRATE[1] - cam[0], CRATE[2] - cam[1], CRATE[3] - cam[1]
    x0, x1 = max(0, x0), min(255, x1)
    if i < 0 or x1 <= x0:
        return a
    a = a.copy()
    if what == "shift":
        a[y0:y1, x0 + 1:x1 + 1] = a[y0:y1, x0:x1].copy()
    if what == "bank":
        a[y0:y1, x0:x1] = a[y0:y1, x0:x1, ::-1]
    if what == "late" and i == 0:
        a[y0 + 8:y0 + 16, x0:x1] = a[y0 - 12, x0]
    return a


def boxed(a, who, cam, objs):
    """The box's pixels that nobody covers: {(x, y): colour} as arrays over the world, NaN elsewhere; and which of them are the crate's."""
    x0, x1, y0, y1 = BOX
    out = np.full((y1 - y0, x1 - x0, 3), -1, int)
    own = {i + 1 for i, q in enumerate(objs) if isinstance(q[0], int) and tuple(q[1:3]) == (1568, 463)}     # (the crate itself, as sprites)
    free = (who <= 0) | np.isin(who, list(own))
    sx0, sy0 = x0 - cam[0], y0 - cam[1]
    xs = np.arange(max(0, sx0), min(256, x1 - cam[0]))
    ys = np.arange(max(0, sy0), min(212, y1 - cam[1]))
    if len(xs) and len(ys):
        q = np.where(free[np.ix_(ys, xs)][..., None], a[np.ix_(ys, xs)], -1)
        out[np.ix_(ys - sy0, xs - sx0)] = q
    return out


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    opt = lambda k, d=None: argv[argv.index(k) + 1] if k in argv else d                                      # noqa: E731
    c = c5chk.Check(argv[1], argv[2])
    c.run()
    path = Path(argv[1]) / (opt("--jyb", "j4") + ".jyb")
    fr = list(j4chk.frames(path))
    N, bad, ims, names = int(opt("--round", 10)), 0, [], []
    for at, inn in switches(c):
        p = c.done[at][0]
        green = bool(p.b(c.L["m3_flt"]) and p.b(c.L["m3_fli"]) == n4chk.CRATE + 1)
        why = "in" if inn else "hit" if green else "broken" if not p.b(c.L["H_BLK"] + c.L["SDO_ST"] + n4chk.CRATE) else "the crane" if p.b(c.L["ED_PH"]) >= 2 \
            else "he dies" if p.b(c.L["r_state"]) == 6 else "the camera" if c.done[at][1][0] < 1280 else "another"
        first = next((i for i, f in enumerate(fr) if f["n"] == at and i and fr[i - 1]["n"] == at - 1), None)
        if first is None:
            print(f"  picture {at}: {why}: no frames in a row round it")
            continue
        lst = [(i, fr[i]) for i in range(max(0, first - N), min(len(fr), first + N + 1)) if abs(fr[i]["t"] - fr[first]["t"]) < (N + 2) / 59.5]
        wrong, changed, looked, gaps, prev = [], [], 0, 0, None
        for i, f in lst:
            n = f["n"]
            a = j4chk.fastp1.draw(f["v0"], f["segs"])[0]
            b = a if f["v1"] is f["v0"] else j4chk.fastp1.draw(f["v1"], f["segs"])[0]
            want, who, cam, objs = picture(c, n)
            if opt("--spoil"):
                a = b = spoiled(a, cam, opt("--spoil"), i - first)
            if (a != want).any() or (b != want).any():
                wrong.append((i - first, n, int((a != want).any(2).sum())))
            box = boxed(a, who, cam, objs)
            if why in ("hit", "broken"):                        # (the crate turns green, then it is gone: what is round it)
                box[CRATE[2] - BOX[2]:CRATE[3] - BOX[2], CRATE[0] - BOX[0]:CRATE[1] - BOX[0]] = -1
            if prev is not None:
                both = (box[..., 0] >= 0) & (prev[1][..., 0] >= 0)
                looked += int(both.sum())
                k = int(((box != prev[1]).any(2) & both).sum())
                if k:
                    changed.append((i - first, n, k))
                gaps += not 0 < f["t"] - prev[0] < 0.02
            prev = (f["t"], box)
            if opt("--sheet") and -3 <= i - first <= 3:
                ims.append(a)
                names.append(f"{why} {i - first:+d}: picture {n} {'layer A' if c.crate.get(n) else 'sprites'}")
        cam = c.done[at][1]
        print(f"  picture {at}: {why} (camera {cam[0]}, {cam[1]}): {len(lst)} frames in a row from {lst[0][0] - first:+d} to {lst[-1][0] - first:+d}, gaps {gaps}; "
              f"not the model's: {wrong[:4] or 0}; {looked} pixels of the crate, the sky and the rail looked at from frame to frame, changed: {changed[:4] or 0}")
        bad += bool(wrong or changed or gaps)
    if opt("--sheet") and ims:
        j4chk.fastp1.sheet(ims, names, 3, opt("--sheet"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
