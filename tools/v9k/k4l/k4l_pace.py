#!/usr/bin/env python3
"""K4l (2026-12-03): the pace (pictures a second and ticks a second) of runs at TM2F's three stretches, from their
OUT/k4f_log.txt 0.5 s samples ("S t camxw npic ticks ...", tools/v9k/k4f/k4f_go.tcl).

usage: k4l_pace.py OUT [OUT ...] [--win T0 T1 ...]   (default 32 46 60 72 74 86)
"""
import sys
from pathlib import Path


def samples(out: Path) -> dict:
    s = {}
    for line in (out / "k4f_log.txt").read_text().splitlines():
        f = line.split()
        if len(f) > 4 and f[0] == "S":
            s[round(float(f[1]), 2)] = (int(f[3]), int(f[4]))
    return s


def main() -> int:
    args = sys.argv[1:]
    win = [32, 46, 60, 72, 74, 86]
    if "--win" in args:
        i = args.index("--win")
        win = [float(x) for x in args[i + 1:]]
        args = args[:i]
    print("run".ljust(14) + "".join(f"{a:g}-{b:g} s".rjust(22) for a, b in zip(win[::2], win[1::2])))
    print(" " * 14 + "".join("pics/s  ticks/s".rjust(22) for _ in win[::2]))
    for o in args:
        s = samples(Path(o))
        row = Path(o).name.ljust(14)
        for a, b in zip(win[::2], win[1::2]):
            if round(a, 2) in s and round(b, 2) in s:
                (p0, k0), (p1, k1) = s[round(a, 2)], s[round(b, 2)]
                row += f"{(p1 - p0) / (b - a):8.2f} {(k1 - k0) / (b - a):8.2f}".rjust(22)
            else:
                row += "-".rjust(22)
        print(row)
    return 0


if __name__ == "__main__":
    sys.exit(main())
