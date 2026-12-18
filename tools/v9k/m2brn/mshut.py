#!/usr/bin/env python3
"""tools/v9k/m2brn/mshut.py (m2brn, 2026-12-17): MAME's shutter frames (tools/mamewalk.lua's MAMEWALK_CHANGES
snapshots, snap/fNNNNNN.png) row by row: the rows wholly black (closed), the others (open), whether any closed-looking
row holds a pixel that is not black, and the arcade's darkest brown (34, 17, 1) in the open rows against the play's
share (the frame given as the play's, before the shutter).

  mshut.py WALKDIR FIRST LAST [--play N] [--brown R,G,B]

Prints a line a frame: frame, closed rows, open rows, brown pixels in the open rows, their share of the open rows'
pixels, and the play's share for comparison. Needs Pillow (the shared venv)."""
import argparse
import os
import sys

from PIL import Image


def rows(path, brown):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    px = im.load()
    closed, opened, nb = [], [], 0
    for y in range(h):
        line = [px[x, y] for x in range(w)]
        if all(p == (0, 0, 0) for p in line):
            closed.append(y)
        else:
            opened.append(y)
            nb += sum(1 for p in line if p == brown)
    return w, closed, opened, nb


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("walk")
    ap.add_argument("first", type=int)
    ap.add_argument("last", type=int)
    ap.add_argument("--play", type=int, default=None)
    ap.add_argument("--brown", default="34,17,1")
    a = ap.parse_args()
    brown = tuple(int(v) for v in a.brown.split(","))
    snap = os.path.join(a.walk, "snap")
    share0 = None
    if a.play is not None:
        w, c, o, nb = rows(os.path.join(snap, "f%06d.png" % a.play), brown)
        share0 = nb / max(1, len(o) * w)
        print("play f%06d: open rows %d, brown %d (%.2f %% of the open rows' pixels)" % (a.play, len(o), nb, 100 * share0))
    last = None
    for f in range(a.first, a.last + 1):
        p = os.path.join(snap, "f%06d.png" % f)
        if not os.path.exists(p):
            continue
        w, c, o, nb = rows(p, brown)
        share = nb / max(1, len(o) * w)
        print("f%06d closed %3d open %3d brown %5d %.2f %%" % (f, len(c), len(o), nb, 100 * share))
        last = f
    return 0


if __name__ == "__main__":
    sys.exit(main())
