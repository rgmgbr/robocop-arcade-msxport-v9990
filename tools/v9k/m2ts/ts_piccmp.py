#!/usr/bin/env python3
"""tools/v9k/m2ts/ts_piccmp.py (m2ts, 2026-12-14): two change-dump series picture for picture (tools/v9990screen.py's
render of each dump, the same dump numbers), from dump A to B, or with --shift S series 2's dump n + S against series
1's n (a later part that moved by S dumps). Prints the count of equal pictures and the first that differ (their pixels).

Usage: ts_piccmp.py DIR1 DIR2 A B [--shift S]"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import v9990screen as V  # noqa: E402


def pic(d, n):
    p = os.path.join(d, f"c{n:04d}")
    if not os.path.exists(p + ".v9vram"):
        return None
    return V.render(V.load(p))[0]


def main(argv):
    d1, d2, a, b = argv[0], argv[1], int(argv[2]), int(argv[3])
    sh = int(argv[argv.index("--shift") + 1]) if "--shift" in argv else 0
    eq = ne = miss = 0
    shown = 0
    for n in range(a, b + 1):
        p1, p2 = pic(d1, n), pic(d2, n + sh)
        if p1 is None or p2 is None:
            miss += 1
            continue
        if p1 == p2:
            eq += 1
            continue
        ne += 1
        if shown < 5:
            k = sum(1 for r1, r2 in zip(p1, p2) for x, y in zip(r1, r2) if x != y)
            print(f"  dump {n} (and {n + sh}): {k} pixels differ")
            shown += 1
    print(f"{d1} {a}-{b} against {d2} (+{sh}): {eq} equal, {ne} differ, {miss} missing")
    return 1 if ne else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
