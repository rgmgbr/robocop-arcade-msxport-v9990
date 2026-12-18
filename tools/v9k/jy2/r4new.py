#!/usr/bin/env python3
"""Two games' round 1 by tick (jy2): the logs of tools/v9k/jy2/r4new.tcl. usage: r4new.py A_DIR B_DIR; exit 1 on a difference."""
import sys
from pathlib import Path


def main(argv):
    if len(argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    a, b = ([ln.split() for ln in open(Path(d) / "rn_log.txt")] for d in argv[1:])
    d = [i for i, (x, y) in enumerate(zip(a, b)) if x != y]
    print(f"{len(a)} and {len(b)} ticks: {len(d)} differ" + (f", the first at tick {a[d[0]][0]}: {a[d[0]]} and {b[d[0]]}" if d else ""))
    return 1 if d or len(a) != len(b) or not a else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
