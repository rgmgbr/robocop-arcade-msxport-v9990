#!/usr/bin/env python3
"""c5tab.py (nf6, 2026-12-19): a MAME run of round 5 (step nf1's, $JY_RUNS) as a table for tools/v9k/nf6/c5lab.tcl: its keys by tick, RoboCop's
place and state, his energy, ::r5_t0, the tick that makes the crane, and ::r5_xf, the fraction of his x there (1/256), which the trace does not
hold: the one that explains the pixels of the most knocks after it. The form is tools/v9k/nf5/r5sync.py's.

Usage: c5tab.py RUN OUT.tcl
"""
import os
import sys
from pathlib import Path
os.environ.setdefault("JY_RUNS", str(Path.home() / "msxports-work/v9k/nf1_runs/mame"))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "jy1"))
import jycom  # noqa: E402


def fraction(tr, t0):
    """His x walks in whole pixels; a knock ($183DE) goes 2.25 px less 10/256 more each tick, 32 px at most."""
    runs, t = [], t0
    while t in tr:
        if int(str(tr[t]["st"]).split("/")[0]) == 4:
            s = t
            while t in tr and int(str(tr[t]["st"]).split("/")[0]) == 4:
                t += 1
            runs.append([int(str(tr[k]["x"]).split("/")[0]) for k in range(s - 1, t) if k in tr])
        else:
            t += 1
    best = (-1, False, 0)
    for f0 in range(256):
        f, n = f0, 0
        for xs in runs:
            if len(xs) < 4:
                continue
            x, v, ok, sg = 256 * xs[0] + f, 0, True, 1 if xs[-1] > xs[0] else -1
            for w in xs[1:]:
                v += 10
                x += sg * (576 - v)
                ok = ok and x >> 8 == w
            if not ok:
                break
            n, f = n + 1, x & 255
        best = max(best, (n, f0 % 64 == 0, f0), key=lambda q: q[:2])
    return best[-1], best[0], len(runs)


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
        xf = fraction(tr, t0)
        f.write(f"set ::r5_t0 {t0}\nset ::r5_xf {xf[0]}\n")
    print(a[1], min(tr), n, "ticks; the crane at", t0, "; his x's fraction there", xf[0], f"({xf[1]} of {xf[2]} knocks)")


if __name__ == "__main__":
    main(sys.argv)
