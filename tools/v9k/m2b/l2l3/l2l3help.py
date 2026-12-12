#!/usr/bin/env python3
"""Step m2b, part "l2l3": the HELP bubble over the rubble (MAME run m2q, stretch B: the tick with the most palette-4
pixels over a prop), as l2l3prev.py's crops: the arcade rebuilt from the front and the tick's list, L2t, L3i, L3ii.

    V9K_MAP=2 python3 -I tools/v9k/m2b/l2l3/l2l3help.py
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from l2l3com import A, V, OUT, PREV, PROP_PALS, CAR_LIGHT_PAL  # noqa: E402
import l2l3prev as P  # noqa: E402


def main():
    from robocop_frames import sprite_cells
    world = A.load_world()
    cells = sprite_cells(A.SET)
    cap = A.CAPS["m2q"]
    pal = A.palette(cap)
    C = np.load(OUT / "cells_m2q.npz")
    st = C["stretch"]
    cand = np.nonzero((st == 1) & (C["depth"][:, 1] > 0))[0]
    t = int(cand[np.argmax(C["depth"][cand, 1])])
    tab = A.frames("m2q")[0]
    row = tab[tab[:, 1] == t][0]
    cx, cy = int(row[4]), int(row[5]) - V.WIN_TOP
    win = lambda a: A.crop({"a": a, "box": world["box"]}, "a", cx, cy + V.WIN_TOP, V.WIN_H, 256)  # noqa: E731
    arc = win(world["rgb"]).copy()
    spr, sm, pn = P.sprites(cap, t, pal, cells)
    arc[sm] = spr[sm]
    # the pixels where a palette-4 sprite is drawn over a prop's pixel (MAME's draw order), and the HELP bubble's place
    top = np.full((V.WIN_H, 256), -1, np.int64)
    over = np.zeros((V.WIN_H, 256), bool)
    for code, p, fx, fy, x, y in V.cells_of(V.read_ticks(cap)[t][2]):
        m = V.cell_pens(cells, code, fx, fy)
        rr, cc = np.nonzero(m)
        yy, xx = y + rr - V.WIN_TOP, x + cc
        ok = (yy >= 0) & (yy < V.WIN_H) & (xx >= 0) & (xx < 256)
        yy, xx = yy[ok], xx[ok]
        if p == CAR_LIGHT_PAL:
            over[yy, xx] |= np.isin(top[yy, xx], PROP_PALS)
        top[yy, xx] = p
    yy, xx = np.nonzero(over)
    print("palette-4 over a prop at window lines", yy.min(), yy.max(), "x", xx.min(), xx.max())
    cyy, cxx = int(np.median(yy)), int(np.median(xx))
    a, b, c, d = max(0, cxx - 64), max(0, cyy - 48), min(256, cxx + 64), min(V.WIN_H, cyy + 40)
    panels = [P.label(np.ascontiguousarray(arc[b:d, a:c]), f"arcade (rebuilt) m2q t{t}")]
    for name in P.DESIGNS:
        img = P.to8(win(P.shown_world(name)))
        s2, m2, _ = P.sprites(cap, t, pal, cells, skip=PROP_PALS if name == "L3ii" else ())
        img[m2] = s2[m2]
        panels.append(P.label(np.ascontiguousarray(img[b:d, a:c]), name))
    P.side(panels, 4).save(PREV / "help_rubble.png")
    print("help_rubble.png: m2q tick", t, "camera", (cx, cy), "palette-4 pixels over a prop", int(C["depth"][t, 1]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
