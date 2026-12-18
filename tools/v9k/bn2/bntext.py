#!/usr/bin/env python3
"""The round's two texts in the ROM against MAME's, glyph by glyph (bn2, 2026-12-18).

    bntext.py [--white] RUN OUT A-B FROM-TO     OUT: a folder of tools/v9k/bn2/bn2.tcl's frames as shown (sSSS.sss.*), those from the
                                      seconds A to B; RUN: a MAME run with snapshots of the frames b0 + FROM to b0 + TO

This edition types every text between the rounds 12 lines higher than the arcade's (rows 8-14 of 28 lines cut off at the
top: docs/V9990_BONUS_PLAN.md): our line y is MAME's y + 28. Each of our frames must equal one of MAME's frames of the text
in 5 bits a channel; prints which, and what differs when none does. --white: the texts' second white (25) taken as the
first (28): the font of every text between this edition's rounds has one (as released since map 1).
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bn1"))
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from arc import Run, V  # noqa: E402
from shot import frame  # noqa: E402


def main(argv):
    white = "--white" in argv                   # (the arcade's second white taken as the first: this font has one)
    argv = [v for v in argv if v != "--white"]
    if len(argv) != 5:
        print(__doc__, file=sys.stderr)
        return 2
    run, d = Run(Path(argv[1])), Path(argv[2])
    a, b = (float(v) for v in argv[3].split("-"))
    neg = argv[4].startswith("-")
    p = argv[4].lstrip("-").split("-", 1)
    lo, hi = int(p[0]) * (-1 if neg else 1), int(p[1])
    if neg and argv[4].count("-") == 3:         # (-113--1)
        hi = -int(p[1].lstrip("-"))
    theirs = {f: V.to5(run.snap(run.b0 + f)).astype(np.int64)[28:240] for f in range(lo, hi + 1) if run.b0 + f in run.snaps}
    if white:
        for t in theirs.values():
            t[(t == 25).all(2)] = 28
    n = bad = 0
    for s in sorted(d.glob("s*.v9bands")):
        if not a <= float(s.stem[1:]) <= b:
            continue
        pic = frame(d / s.stem)[0][:212]
        best = min(theirs, key=lambda f: (int((theirs[f] != pic[:len(theirs[f])]).any(2).sum()), f))
        dif = (theirs[best] != pic[:len(theirs[best])]).any(2)
        n += 1
        bad += bool(dif.any())
        ys, xs = np.nonzero(dif)
        ink = int((pic > 0).any(2).sum())
        print(f"{s.stem}: {ink} pixels of text, the arcade's b0 {best:+d}: {len(ys)} differ"
              + (f" x {xs.min()}-{xs.max()} y {ys.min()}-{ys.max()} first {tuple(theirs[best][ys[0], xs[0]].tolist())} -> "
                 f"{tuple(pic[ys[0], xs[0]].tolist())}" if len(ys) else ""))
    print(f"{n} frames of text: {bad} differ from every frame of MAME's")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
