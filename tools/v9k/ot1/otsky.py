#!/usr/bin/env python3
"""otsky.py: the top row's window with the skyline behind it (section a of step ot1's survey, 2026-12-23).

    otsky.py

From the program's block maps and the set's tiles: where the front layer is transparent; what of it a picture shows at each camera; how
far the back layer lies from the front at each camera (back x = 256 + (camera x - 256) >> 2, y with the camera: jymap.py's fit of every
frame); the 8 x 8 patterns of the top row by layer, and of both drawn into one at the still cameras 512 to 523 and at 768 (what one layer
of names would hold there); the cells of the talk's box."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import otcom as O  # noqa: E402

J = O.J


def pats(a):
    """The distinct 8 x 8 patterns of an array of palette numbers whose sides are multiples of 8"""
    h, w = a.shape
    return {p.tobytes() for p in a.reshape(h // 8, 8, w // 8, 8).transpose(0, 2, 1, 3).reshape(-1, 64)}


def main():
    f, b = O.world("front")[0], O.world("back")[0]
    y0, y1 = 256, 512                                        # the top row: world y 256 to 511
    hole = f[y0:y1, 256:1024] < 0
    ys, xs = np.nonzero(hole)
    print(f"the front layer's transparent pixels in the top row: x {256 + xs.min()} to {256 + xs.max()}, y {y0 + ys.min()} to {y0 + ys.max()}, {hole.sum()} px; in the shaft (y 512 to 1791, x 256 to 511): {(f[512:1792, 256:512] < 0).sum()}")
    cols = hole.any(0)
    edge = [256 + i for i in range(768) if cols[i] != (cols[i - 1] if i else False)]
    print("   the holes' columns begin and end at x:", edge)
    print("camera x | back x | the back lies at x - | transparent px in the window (layout A: y 284 to 495) | share")
    for c in (256, 320, 321, 336, 384, 448, 512, 513, 514, 515, 516, 519, 520, 523, 640, 767, 768):
        v = f[284:496, c:c + 256] < 0
        bx = 256 + ((c - 256) >> 2)
        print(f"{c} | {bx} | {c - bx} | {int(v.sum())} | {100 * v.mean():.1f} %")
    fr = f[y0:y1, 256:1024]
    print(f"8 x 8 patterns (with their palettes) of the top row, x 256 to 1023: the front {len(pats(fr))}; the skyline the walk can show {len(pats(b[y0:y1, 256:256 + ((768 - 256) >> 2) + 256]))}")
    print("both in one layer, the names of the window's columns at a still camera: camera x | patterns of the picture (the window's 33 columns, rows 32 to 63) | of them holding skyline")
    allp = set()
    for c in list(range(512, 524)) + [768]:
        off = c - (256 + ((c - 256) >> 2))
        x0, x1 = c // 8 * 8, min(1024, -(-(c + 256) // 8) * 8)
        a, g = f[y0:y1, x0:x1], b[y0:y1, x0 - off:x1 - off]
        m = np.where(a >= 0, a, g)
        p = pats(m)
        h, w = a.shape
        cell = (a < 0).reshape(h // 8, 8, w // 8, 8).any((1, 3))
        q = {t for t in pats(m)} if not cell.any() else {m[8 * r:8 * r + 8, 8 * k:8 * k + 8].tobytes() for r, k in zip(*np.nonzero(cell))}
        allp |= p
        print(f"   {c} | {len(p)} | {len(q)} ({int(cell.sum())} names)")
    print(f"   all these cameras together: {len(allp)}")
    x, y, n, m, word = O.TALK
    print(f"the talk's box: world x {x} to {x + 16 * n - 1}, y {y} to {y + 16 * m - 1}; at camera (768, 256): picture x {x - 768} to {x - 768 + 16 * n - 1}, raster lines {y - 256} to {y - 256 + 16 * m - 1}, "
          f"layout A's lines {y - 256 - J.WIN0} to {y - 256 + 16 * m - 1 - J.WIN0}: {2 * n} x {2 * m} names of 8 x 8")


if __name__ == "__main__":
    main()
