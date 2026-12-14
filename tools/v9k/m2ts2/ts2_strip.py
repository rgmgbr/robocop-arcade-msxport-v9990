#!/usr/bin/env python3
"""tools/v9k/m2ts2/ts2_strip.py (m2ts2, 2026-12-14): change dumps side by side into one PNG (tools/v9990screen.py's
render): a row a series, a column a pair of dumps, 4 px of grey between them.

Usage: ts2_strip.py OUT.PNG DIR1 N1,N2,... DIR2 M1,M2,... [SCALE]"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import v9990screen as V  # noqa: E402


def main(a):
    out, rows = a[0], []
    sc = int(a[5]) if len(a) > 5 else 1
    for d, ns in ((a[1], a[2]), (a[3], a[4])):
        pics = [V.render(V.load(os.path.join(d, f"c{int(n):04d}")))[0] for n in ns.split(",")]
        row = []
        for y in range(len(pics[0])):
            line = []
            for i, p in enumerate(pics):
                if i:
                    line += [(12, 12, 12)] * 4
                line += list(p[y])
            row.append(line)
        rows += row + [[(12, 12, 12)] * len(row[0])] * 4
    V.write_png(out, rows[:-4], sc)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
