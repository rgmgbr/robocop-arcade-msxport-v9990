#!/usr/bin/env python3
"""Two builds' runs compared frame by frame (bn2, 2026-12-18): tools/v9k/bn2/bnsame.tcl's logs.

    bnsame.py A_DIR B_DIR [T]      A: the base's run, B: ours; up to T seconds (the first fb_go of B's bn_log.txt without it)

Prints the frames compared and, for the V9990's memory, its registers, its palette, the RAM and the frame's time, how many
differ and the first. Exit 1 if any of the V9990's three differs or a frame's time does.
"""
import re
import sys
from pathlib import Path


def load(d):
    return [ln.split() for ln in open(Path(d) / "bn_same.txt") if ln.startswith("f ")]


def main(argv):
    if len(argv) < 3:
        print(__doc__, file=sys.stderr)
        return 2
    a, b = load(argv[1]), load(argv[2])
    if len(argv) > 3:
        end = float(argv[3])
    else:
        end = min(float(m.group(1)) for m in re.finditer(r"^t ([\d.]+) fb_go", (Path(argv[2]) / "bn_log.txt").read_text(), re.M))
    a, b = [f for f in a if float(f[1]) < end], [f for f in b if float(f[1]) < end]
    print(f"{len(a)} and {len(b)} frames up to {end:.5f} s")
    bad = len(a) != len(b)
    for k, name in ((1, "time"), (2, "V9990 memory"), (3, "V9990 registers"), (4, "palette"), (5, "RAM C000h-F37Fh")):
        d = [i for i, (x, y) in enumerate(zip(a, b)) if x[k] != y[k]]
        print(f"{name}: {len(d)} differ" + (f", the first at frame {d[0]} ({a[d[0]][1]} s), the last at {a[d[-1]][1]} s" if d else ""))
        bad |= k < 5 and bool(d)
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
