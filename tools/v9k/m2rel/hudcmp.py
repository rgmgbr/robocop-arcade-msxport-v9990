#!/usr/bin/env python3
"""tools/v9k/m2rel/hudcmp.py (m2rel, 2026-12-17): the HUD's top group of two V9990 dumps side by side, and their difference.

    hudcmp.py A_PREFIX B_PREFIX OUT.png [X0 Y0 X1 Y1]      (default the top-left HUD block: 0 0 120 24)

Renders both dumps with tools/v9990screen.py (each band its own palette), crops the box, writes A over B at 4x with
the pixels that differ in magenta below, and prints the count of differing pixels in the box and in the whole picture,
and the box's bounding box of the differences."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import v9990screen as V  # noqa: E402


def pic(prefix):
    d = V.load(prefix)
    return V.render(d)[0]


def main(argv):
    a, b, out = argv[1], argv[2], argv[3]
    x0, y0, x1, y1 = (int(v) for v in argv[4:8]) if len(argv) >= 8 else (0, 0, 120, 24)
    pa, pb = pic(a), pic(b)
    h, w = len(pa), len(pa[0])
    diff_all = sum(1 for y in range(h) for x in range(w) if pa[y][x] != pb[y][x])
    box = [(x, y) for y in range(y0, y1) for x in range(x0, x1) if pa[y][x] != pb[y][x]]
    rows = [pa[y][x0:x1] for y in range(y0, y1)] + [[(31, 0, 31)] * (x1 - x0)] \
        + [pb[y][x0:x1] for y in range(y0, y1)] + [[(31, 0, 31)] * (x1 - x0)] \
        + [[(31, 0, 31) if pa[y][x] != pb[y][x] else (0, 0, 0) for x in range(x0, x1)] for y in range(y0, y1)]
    V.write_png(out, rows, 4)
    bb = (min(x for x, _ in box), min(y for _, y in box), max(x for x, _ in box), max(y for _, y in box)) if box else None
    print(f"box {x0},{y0}-{x1},{y1}: {len(box)} pixels differ, bounding box {bb}; whole picture: {diff_all} differ")


if __name__ == "__main__":
    main(sys.argv)
