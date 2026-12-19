#!/usr/bin/env python3
"""The windows over the arena, frame by frame (step jy7): no pixel that is neither the standing picture's nor black.

    j7shut.py RUNDIR NAME [NAME ...] [--v]        bursts RUNDIR/NAME.jyb (tools/v9k/jy7/j7.tcl: ::j7_kills, ::j7_bursts)

A burst that holds a closing to the whole black and an opening after it. Until the black a pixel is the burst's picture before the first
black line, or black; after it the picture that the opening ends with, or black. A frame during which the memory was written is taken
twice, with the memory at its first line and at its last one (the display off at its first line: at its last one alone); the sprites by
the chip's rule of 16, each line in its own colours.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import j7frm as R  # noqa: E402

F = R.F


def looks(x):
    """The frame's pictures (212 x 256 x 3, 5 bits a colour): one, or two when the memory changed under the beam."""
    two = x["v1"] is not x["v0"]
    on = x["segs"][0][1][8] & 0x80                              # (off: msx/v9k/v9shut4.asm writes all that shows before it comes on)
    out = [F.draw(x["v0"], x["segs"])[0]] if on or not two else []
    if two:
        out.append(F.draw(x["v1"], x["segs"])[0])
    return [np.asarray(p, np.int64) for p in out]


def check(pics):
    """pics: a list of looks() a frame. The first frame with a whole black line, the first black one, the first after it with no
    whole black line, the faults [(frame, pixels, box)]. (The arena's own picture has no line that is all black.)"""
    none = [max(int((p == 0).all((1, 2)).sum()) for p in q) for q in pics]
    start = next(i for i, n in enumerate(none) if n)
    black = next((i for i, n in enumerate(none) if n == 212), len(pics))
    end = next((i for i in range(black, len(pics)) if not none[i]), None)
    faults = []
    for i, q in enumerate(pics[:(end or len(pics) - 1) + 1]):
        if i < start:
            continue
        want = pics[start - 1][-1] if i <= black else pics[end][-1] if end else np.zeros_like(q[0])
        for p in q:
            bad = (p != want).any(2) & (p != 0).any(2)
            if bad.any():
                ys, xs = np.nonzero(bad)
                faults.append((i, int(bad.sum()), (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))))
    return start, black, end, faults


def main(argv):
    run, n = Path(argv[1]), 0
    for name in [a for a in argv[2:] if not a.startswith("--")]:
        pics = [looks(x) for x in R.frames(run / f"{name}.jyb")]
        start, black, end, faults = check(pics)
        n += len(faults)
        print(f"{run.name} {name}: {len(pics)} frames; the closing from frame {start}, black at {black}, the opening whole at {end}; "
              f"frames with a pixel that is neither the picture's nor black: {len(faults)} {faults[:6]}")
    return 1 if n else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
