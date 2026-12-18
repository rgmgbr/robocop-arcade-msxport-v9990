#!/usr/bin/env python3
"""tools/v9k/m2fin/pics_rate.py COURSE [COURSE ...] [--stretch A-B ...]: pictures a tick by stretch (k4m_pics.txt's P lines: time,
tick), ticks a second (m2c_log.txt's T lines from the first to the last), and ticks over 60 ms by stretch."""
import os, sys
args = sys.argv[1:]
st = ["1-1100", "1100-2600", "3000-3500", "3500-4000"]
if "--stretch" in args:
    i = args.index("--stretch"); st = args[i + 1:]; args = args[:i]
for c in args:
    pt = []
    for ln in open(os.path.join(c, "k4m_pics.txt")):
        f = ln.split()
        if f and f[0] == "P":
            pt.append(int(f[2]))
    t = {}
    for ln in open(os.path.join(c, "m2c_log.txt")):
        f = ln.split()
        if f and f[0] == "T":
            t[int(f[1])] = float(f[2])
    ks = sorted(t)
    tps = (ks[-1] - ks[1]) / (t[ks[-1]] - t[ks[1]]) if len(ks) > 2 else 0
    gap = {k: (t[k] - t[k - 1]) * 1000 for k in t if k - 1 in t}
    out = []
    for s in st:
        lo, hi = [int(x) for x in s.split("-")]
        n = sum(1 for k in pt if lo <= k < hi)
        nt = sum(1 for k in ks if lo <= k < hi)
        g = [x for k, x in gap.items() if lo <= k < hi]
        out.append("%s %.3f (%d/%d) >60ms %d max %.0f" % (s, n / nt if nt else 0, n, nt, sum(1 for x in g if x > 60), max(g) if g else 0))
    print("%s: ticks %d, %.2f a second; %s" % (c, ks[-1] if ks else 0, tps, "; ".join(out)))
