#!/usr/bin/env python3
"""Two builds' runs of the bonus round, picture by picture, where one of them has a frame more somewhere (eq1b, 2026-12-21): tools/v9k/bn2/bnsame.tcl's
logs, as tools/v9k/bn2/bnsame.py compares them, but by the order of the pictures.

    samepics.py A_DIR B_DIR        exit 1: a picture of the one that the other has not in that place

A frame's picture: the CRCs of the V9990's memory and of its palette. The frames are matched in order; what is left over is told with its second,
and whether it only repeats the picture beside it (a longer hold) or is another picture."""
import difflib
import sys
from pathlib import Path


def load(d):
    return [(float(p[1]), p[2], p[4]) for p in (ln.split() for ln in open(Path(d) / "bn_same.txt")) if p and p[0] == "f"]


def main(argv):
    if len(argv) != 3:
        raise SystemExit(__doc__)
    a, b = load(argv[1]), load(argv[2])
    ka, kb = [f[1:] for f in a], [f[1:] for f in b]
    same = next((i for i, (x, y) in enumerate(zip(ka, kb)) if x != y), min(len(a), len(b)))
    print(f"{len(a)} and {len(b)} frames; the first {same} the same one by one" + (f" (up to {a[same][0]:.3f} s)" if same < len(a) else ""))
    bad = 0
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, ka, kb, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        for who, k, f, x, y in (("A", ka, a, i1, i2), ("B", kb, b, j1, j2)):
            for i in range(x, y):
                near = {k[j] for j in (i - 1, y) if 0 <= j < len(k)}
                hold = k[i] in near
                tail = i >= len(k) - 4                  # (the log's end cuts the later of the two)
                bad += not hold and not tail
                print(f"  only in {who}: frame {i} at {f[i][0]:.3f} s: " + ("the picture beside it, held a frame longer" if hold else "the log's end" if tail else "another picture"))
    print("the same pictures in the same order" if not bad else f"{bad} pictures of one alone")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
