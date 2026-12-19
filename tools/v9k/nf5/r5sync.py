#!/usr/bin/env python3
"""r5sync.py (nf5, 2026-12-19): a MAME run of round 5 (step nf1's, $JY_RUNS) as a table for tools/v9k/nf5/r5p5.tcl's mode "sync": its
keys by tick, RoboCop's place and state, the camera, his energy, his weapon and its shots. The form is tools/v9k/jy5/r4sync.py's; map 3's types draw
no random number either (msx/ asks the arcade's $FF8008 for map 5's $27 alone), so that the same keys from the round's first tick give
the same round.

Usage: r5sync.py RUN OUT.tcl
"""
import os
import sys
from pathlib import Path
os.environ.setdefault("JY_RUNS", str(Path.home() / "msxports-work/v9k/nf1_runs/mame"))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "jy1"))
import jycom  # noqa: E402


def main(a):
    jycom.STAGE = 3
    tr = jycom.Run(a[1]).trace
    n = max(tr)
    f = open(a[2], "w")
    for name, key, dflt in (("k", "k", "-"), ("x", "x", 0), ("y", "y", 0), ("st", "st", 0), ("cx", "cx", 0), ("cy", "cy", 0),
                            ("en", "en", 40), ("wp", "wp", 0), ("am", "ammo", 80)):
        last, v = dflt, []
        for t in range(n + 1):
            last = tr[t][key] if t in tr else last
            v.append(str(last).split("/")[0])
        f.write(f"set ::r5_s{name} {{{' '.join(v)}}}\n")
    print(a[1], min(tr), n, "ticks; the first:", {k: v for k, v in tr[min(tr)].items() if k != "objs"})


main(sys.argv)
