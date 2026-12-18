#!/usr/bin/env python3
"""r4hooks.py OUT ROM (jy5, 2026-12-18): the runs of bytes in which page 1's RAM copy differs from the ROM's banks 0-1, in round 4 and
in round 1 of the next game (tools/v9k/jy5/r4hooks.tcl): the hooks of map 4 must be in the first alone."""
import sys
from pathlib import Path


def runs(a, b):
    out, i = [], 0
    while i < len(a):
        if a[i] != b[i]:
            j = i
            while j < len(a) and (a[j] != b[j] or a[j:j + 4] != b[j:j + 4]):
                j += 1
            out.append((0x4000 + i, a[i:j], b[i:j]))
            i = j
        i += 1
    return out


def main(argv):
    rom = Path(argv[2]).read_bytes()[:0x4000]
    for n in (4, 1):
        p = Path(argv[1]) / f"page1_{n}.bin"
        if not p.exists():
            print(f"round {n}: no dump")
            continue
        r = runs(p.read_bytes(), rom)
        print(f"round {n}: {sum(len(x[1]) for x in r)} bytes differ in {len(r)} places")
        for a, x, y in r:
            print(f"  {a:04X}h {len(x)}: {x[:12].hex(' ')}{' ...' if len(x) > 12 else ''}  (ROM {y[:12].hex(' ')})")


if __name__ == "__main__":
    main(sys.argv)
