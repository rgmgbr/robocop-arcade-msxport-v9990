#!/usr/bin/env python3
"""Step m2b, part "l2l3": MAME runs m2n and m2q's sprite lists on window A, tick by tick (2026-12-12).

    V9K_MAP=2 python3 -I tools/v9k/m2b/l2l3/l2l3cells.py        (from the clone's root)

For each logic tick (the shown MXC06 list, v9k_sprites.txt), over window A's lines (raster 36-247) and x 0-255:
- the sprites a line as the V9990 counts them: "cells" (every 16 x 16 cell on all its 16 lines, the arcade's cells as
  they are) and "pix" (only the cells with an opaque pixel on that line, close to a re-cut: arcade.md c.1), in all,
  without the props ($0A palette 14, $0B palette 13) and the props' own;
- the props' pixels (and the police car's: palette 5, its light palette 4 inside the car's box while it lives) in world
  co-ordinates (the tick's camera + the raster position), for their colours and for drawing them into a layer;
- the depth: the pixels where a prop is MAME's topmost sprite over another sprite's pixel (drawn into layer A behind
  the sprites, L3's second way, those show the other sprite: a wrong depth), and where a palette-4 sprite of list 4
  (an explosion, the HELP bubble) is topmost over a prop's pixel, or a prop over it (the order inside list 4).
Writes $M2B_RUNS/l2l3/cells_<run>.npz and props_px.npz.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from l2l3com import A, V, OUT, PROP_PALS, CAR_PAL, CAR_LIGHT_PAL, progress

R0, R1 = V.WIN_TOP, V.WIN_TOP + V.WIN_H          # raster 36..247 (window A's lines 0..211)


def run(name, cells):
    cap = A.CAPS[name]
    pal = A.palette(cap)
    tk = A.ticks(cap)
    nt = max(tk) + 1
    lines = V.WIN_H
    cnt = {k: np.zeros((nt, lines), np.int16) for k in ("c_all", "p_all", "c_np", "p_np", "c_pr", "p_pr")}
    st = np.full(nt, -1, np.int8)
    cam = np.zeros((nt, 2), np.int32)
    depth = np.zeros((nt, 3), np.int32)          # prop over another sprite; palette 4 over a prop; a prop over palette 4
    px = []                                      # (tick, wx, wy, r, g, b, pal, sx, sy)
    car_box = None
    for t in sorted(tk):
        cx, cy, s, ents = tk[t]
        st[t] = "ABCDEF".index(s)
        cam[t] = (cx, cy)
        top = np.full((R1 - R0, 256), -1, np.int16)      # the topmost sprite's palette at each window pixel
        npany = np.zeros((R1 - R0, 256), bool)           # any other sprite's pixel there
        cl = V.cells_of(ents)
        # the police car's box (palette 5 cells) at this tick, for its light (palette 4 inside it)
        cb = [(x, y) for (code, p, fx, fy, x, y) in cl if p == CAR_PAL]
        car_box = (min(x for x, _ in cb) - 8, min(y for _, y in cb) - 8, max(x for x, _ in cb) + 24,
                   max(y for _, y in cb) + 24) if cb else None
        for code, p, fx, fy, x, y in cl:
            if x + 15 < 0 or x > 255 or y + 15 < R0 or y > R1 - 1:
                continue
            m = V.cell_pens(cells, code, fx, fy)
            lo, hi = max(0, -x), min(16, 256 - x)
            r_lo, r_hi = max(0, R0 - y), min(16, R1 - y)
            mv = m[r_lo:r_hi, lo:hi]
            L0 = y + r_lo - R0
            ra = (mv != 0).any(1).astype(np.int16)
            prop = p in PROP_PALS
            cnt["c_all"][t, L0:L0 + len(ra)] += 1
            cnt["p_all"][t, L0:L0 + len(ra)] += ra
            k = "pr" if prop else "np"
            cnt["c_" + k][t, L0:L0 + len(ra)] += 1
            cnt["p_" + k][t, L0:L0 + len(ra)] += ra
            op = mv != 0
            reg = np.s_[L0:L0 + mv.shape[0], x + lo:x + hi]
            tv = top[reg]
            if prop:
                # a prop over a palette-4 sprite drawn before it (a bullet, a shot, or an explosion of a lower slot)
                depth[t, 2] += int((op & (tv == CAR_LIGHT_PAL)).sum())
            else:
                if p == CAR_LIGHT_PAL:   # drawn after a prop: list 4's explosion or HELP bubble over it
                    depth[t, 1] += int((op & np.isin(tv, PROP_PALS)).sum())
                npany[reg] |= op
            tv[op] = p
            top[reg] = tv
            keep = prop or p == CAR_PAL or (p == CAR_LIGHT_PAL and car_box is not None and
                                            car_box[0] <= x <= car_box[2] and car_box[1] <= y <= car_box[3])
            if keep:
                rr, cc = np.nonzero(op)
                cols = pal[256 + 16 * p + mv[rr, cc].astype(np.int64)]
                sx, sy = x + lo + cc, y + r_lo + rr
                px.append(np.stack([np.full(len(rr), t), cx + sx, cy + sy, cols[:, 0], cols[:, 1], cols[:, 2],
                                    np.full(len(rr), p), sx, sy], 1))
        depth[t, 0] = int((np.isin(top, PROP_PALS) & npany).sum())
    np.savez_compressed(OUT / f"cells_{name}.npz", stretch=st, cam=cam, depth=depth, **cnt)
    return np.concatenate(px).astype(np.int32) if px else np.zeros((0, 9), np.int32)


def main():
    from robocop_frames import sprite_cells
    cells = sprite_cells(A.SET)
    progress("cells: counting the lists of m2n and m2q on window A")
    out = {}
    for name in ("m2n", "m2q"):
        out[name] = run(name, cells)
        print(name, "props/car pixels", len(out[name]))
    np.savez_compressed(OUT / "props_px.npz", **out)
    progress("cells: done")
    return 0


if __name__ == "__main__":
    sys.exit(main())
