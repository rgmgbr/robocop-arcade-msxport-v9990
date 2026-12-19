#!/usr/bin/env python3
"""c5tab.py (nf6, 2026-12-19): a MAME run of round 5 (step nf1's, $JY_RUNS) as a table for tools/v9k/nf6/c5lab.tcl: its keys by tick, RoboCop's
place and state, his energy, and ::r5_t0, the tick that makes the crane. The form is tools/v9k/nf5/r5sync.py's.

Usage: c5tab.py RUN OUT.tcl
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
    t0 = next((t for t in sorted(tr) if any(o["type"] == 0x16 for o in tr[t]["objs"].values())), 0)
    with open(a[2], "w") as f:
        for name, dflt in (("k", "-"), ("x", 0), ("y", 0), ("st", 0), ("en", 40)):
            last, v = dflt, []
            for t in range(n + 1):
                last = tr[t][name] if t in tr else last
                v.append(str(last).split("/")[0])
            f.write(f"set ::r5_s{name} {{{' '.join(v)}}}\n")
        f.write(f"set ::r5_t0 {t0}\n")
    print(a[1], min(tr), n, "ticks; the crane at", t0)


if __name__ == "__main__":
    main(sys.argv)
