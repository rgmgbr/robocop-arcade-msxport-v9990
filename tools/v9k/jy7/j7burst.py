#!/usr/bin/env python3
"""Frames in a row of a burst (tools/v9k/jy4/burst.tcl's .jyb), each one looked at (step jy7).

    j7burst.py FILE.jyb [--sheet OUT.png] [--cols C] [--from A] [--to B] [--step N] [--changes]

A line a frame: the pixels lit, those that differ from the frame before and their box, the most sprites on a line, and whether the V9990's
memory changed between its first line and its last where the picture shows it (the same frame drawn from both: "torn N"). --changes: the
sheet shows only the frames that differ from the one before.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "jy4"))
import fastp1 as F  # noqa: E402


def opt(argv, k, d, f=int):
    return f(argv[argv.index(k) + 1]) if k in argv else d


def main(argv):
    fr = F.burst(argv[1])
    a, b = opt(argv, "--from", 0), opt(argv, "--to", len(fr) - 1)
    last, pics, names = None, [], []
    for i in range(a, min(b, len(fr) - 1) + 1):
        x = fr[i]
        if not x["segs"][0][1][8] & 0x80 and x["v1"] is not x["v0"]:
            x["v0"] = x["v1"]           # the display came on inside this frame: the lines it shows are those after, from the memory then
        p, cnt = F.draw(x["v0"], x["segs"])
        torn = 0
        if x["v1"] is not x["v0"]:
            q, _ = F.draw(x["v1"], x["segs"])
            torn = int((p != q).any(2).sum())
        d = "first"
        if last is not None:
            m = (p != last).any(2)
            d = "same"
            if m.any():
                ys, xs = np.nonzero(m)
                d = f"{int(m.sum())} px x {xs.min()}-{xs.max()} y {ys.min()}-{ys.max()}"
        last = p
        print(f"{i:3d} t {x['t']:.4f} lit {int(p.any(2).sum())} {d}; most {int(cnt.max())}; torn {torn}")
        if (i - a) % opt(argv, "--step", 1) == 0 and not ("--changes" in argv and d == "same"):
            pics.append(p)
            names.append(f"{i} {d[:34]}")
    if "--sheet" in argv:
        F.sheet(pics, names, opt(argv, "--cols", 6), opt(argv, "--sheet", "", str))
        print(opt(argv, "--sheet", "", str), len(pics))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
