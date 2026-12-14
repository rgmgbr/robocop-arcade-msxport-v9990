#!/usr/bin/env python3
"""tools/v9k/m2tf/dumpcmp.py (m2tf, 2026-12-14): two course folders' rg_dump9 dump files, byte for byte.

    dumpcmp.py DIR_A DIR_B

Every file of DIR_A that is a dump's (pNNNNN*, p1tNNNNN*, p2tNNNNN*, ... with a .v9* or .png suffix) against DIR_B's of
the same name: prints the counts (equal, differing, missing in B) and the differing names, in order."""
import sys
from pathlib import Path


def main(argv):
    a, b = Path(argv[1]), Path(argv[2])
    names = sorted(p.name for p in a.iterdir() if p.is_file() and ".v9" in p.name)
    eq, diff, miss = 0, [], []
    for n in names:
        q = b / n
        if not q.exists():
            miss.append(n)
        elif (a / n).read_bytes() == q.read_bytes():
            eq += 1
        else:
            diff.append(n)
    print(f"{a.name}: {len(names)} dump files; equal {eq}, differing {len(diff)}, missing in B {len(miss)}")
    for n in diff[:40]:
        print("  differ", n)
    for n in miss[:10]:
        print("  missing", n)
    return 1 if diff or miss else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
