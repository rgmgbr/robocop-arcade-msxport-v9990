#!/usr/bin/env python3
"""jypress.py: the lines of map 4's pit if the presses were in a tile layer (section e of step jy1's survey, 2026-12-18).

    jypress.py RUN [RUN ...]

The presses ($1A) are in list 4, in front of RoboCop and of nearly everything. Their gantry (cells $4DD-$4E2) never
moves. If it lay in the front layer with the scenery, behind the sprites, it would still have to be in front of whoever
passes behind it. So for every tick with a press's cell in layout A's window this counts, on every line, the sprites
with a pixel there (as jylines.py's "pix"):
- all: as the arcade draws it;
- covers: the gantry in the layer, and one of its cells a sprite only where an opaque pixel of it lies on an opaque pixel
  of a sprite drawn before it (the cells that must cover somebody);
- covers 2: the platform and its rods the same way (they move: 2.5 px a tick down, 1 px up);
- none: neither.
Prints the share of those ticks with a line over 16, the most on a line and the most covering cells at once."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jycom as J  # noqa: E402
from jylines import GANTRY, PRESS  # noqa: E402


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    c = J.cells()
    print("run | ticks with a press in the window | over 16: all | covers | covers 2 | none | the most: all | covers | covers 2 | none | "
          "the most covering cells: gantry, platform and rods | ticks with somebody behind the gantry")
    for name in argv[1:]:
        run = J.Run(name)
        rows = []
        for t, (cx, cy, ent) in run.ticks.items():
            if t < 1:
                continue
            lst = J.spr_cells(ent)
            if not any((q[0] & 0x1FFF) in GANTRY and -16 < q[4] < 256 and -16 < q[5] - J.WIN0 < J.WINH for q in lst):
                continue
            occ = np.zeros((J.WINH, 256), bool)               # the sprites before this one that are not a press's
            n = np.zeros((4, J.WINH), np.int64)
            cov = [0, 0]
            for code, pal, fx, fy, x, y, i, ow in lst:
                r = y - J.WIN0
                if x <= -16 or x >= 256 or r <= -16 or r >= J.WINH:
                    continue
                p = J.V.cell_pens(c, code, fx, fy) > 0
                a0, a1, b0, b1 = max(0, r), min(J.WINH, r + 16), max(0, x), min(256, x + 16)
                w = p[a0 - r:a1 - r, b0 - x:b1 - x]
                ln = w.any(1)
                k = code & 0x1FFF
                g, m = k in GANTRY, k in PRESS
                hit = bool((occ[a0:a1, b0:b1] & w).any())
                n[0, a0:a1] += ln
                if not g or hit:
                    n[1, a0:a1] += ln
                if not (g or m) or hit:
                    n[2, a0:a1] += ln
                if not (g or m):
                    n[3, a0:a1] += ln
                    occ[a0:a1, b0:b1] |= w
                elif hit:
                    cov[0 if g else 1] += 1
            rows.append(list(n.max(1)) + cov)
        a = np.array(rows)
        if len(a):
            print(f"{name} | {len(a)} | " + " | ".join(f"{100 * float((a[:, k] > 16).mean()):.1f} %" for k in range(4)) + " | "
                  + " | ".join(str(int(a[:, k].max())) for k in range(4)) + f" | {int(a[:, 4].max())}, {int(a[:, 5].max())} | "
                  + f"{100 * float((a[:, 4] > 0).mean()):.1f} %")


if __name__ == "__main__":
    main(sys.argv)
