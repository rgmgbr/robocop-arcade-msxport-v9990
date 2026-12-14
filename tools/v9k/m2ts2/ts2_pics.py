#!/usr/bin/env python3
"""tools/v9k/m2ts2/ts2_pics.py (m2ts2, 2026-12-14): two change-dump series (tools/v9k/m2r/m2r_pl.tcl's chgN) picture for
picture (tools/v9990screen.py's render), dumps A to B of series 1 against series 2's n + S; a picture that differs is
looked for among series 2's dumps n + S - W to n + S + W (the same picture a few frames off: a time shift only). Prints
the counts (equal at the shift, found within W, not found) and each not found with its pixel count against n + S.

Usage: ts2_pics.py DIR1 DIR2 A B [--shift S] [--win W]"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import v9990screen as V  # noqa: E402

_c = {}


def pic(d, n):
    if (d, n) not in _c:
        p = os.path.join(d, f"c{n:04d}")
        _c[(d, n)] = tuple(map(tuple, V.render(V.load(p))[0])) if os.path.exists(p + ".v9vram") else None
    return _c[(d, n)]


def main(argv):
    d1, d2, a, b = argv[0], argv[1], int(argv[2]), int(argv[3])
    sh = int(argv[argv.index("--shift") + 1]) if "--shift" in argv else 0
    w = int(argv[argv.index("--win") + 1]) if "--win" in argv else 0
    eq = near = nf = miss = 0
    for n in range(a, b + 1):
        p1 = pic(d1, n)
        p2 = pic(d2, n + sh)
        if p1 is None or p2 is None:
            miss += 1
            continue
        if p1 == p2:
            eq += 1
            continue
        hit = [m for m in range(n + sh - w, n + sh + w + 1) if pic(d2, m) == p1]
        if hit:
            near += 1
            continue
        nf += 1
        k = sum(1 for r1, r2 in zip(p1, p2) for x, y in zip(r1, r2) if x != y)
        print(f"  dump {n} (against {n + sh}): not found within {w}, {k} pixels differ")
    print(f"{os.path.basename(d1)} {a}-{b} against {os.path.basename(d2)} (+{sh}, window {w}): {eq} equal, {near} found"
          f" within the window, {nf} not found, {miss} missing")
    return 1 if nf else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
