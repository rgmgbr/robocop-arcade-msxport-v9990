#!/usr/bin/env python3
"""r4sync.py (jy5, 2026-12-18): a MAME run of round 4 as a table for tools/v9k/jy5/r4sync.tcl: its keys by tick, RoboCop's place,
the camera, his energy, his weapon. No type of map 4 draws random numbers (the arcade's $FF8008 is read by map 5's $27 alone of the
port's types), so the same keys from the round's first tick give the same round.

Usage: r4sync.py RUN OUT.tcl
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "jy1"))
import jycom  # noqa: E402


def main(a):
    tr = jycom.Run(a[1]).trace
    n = max(tr)
    f = open(a[2], "w")
    for name, key, dflt in (("k", "k", "-"), ("x", "x", 0), ("y", "y", 0), ("st", "st", 0), ("cx", "cx", 0), ("cy", "cy", 0),
                            ("en", "en", 40), ("wp", "wp", 0)):
        last, v = dflt, []
        for t in range(n + 1):
            last = tr[t][key] if t in tr else last
            v.append(str(last).split("/")[0])
        f.write(f"set ::r5_s{name} {{{' '.join(v)}}}\n")
    print(a[1], n, "ticks")


main(sys.argv)
