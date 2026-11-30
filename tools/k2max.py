#!/usr/bin/env python3
"""The crowds against MAME (K2b, docs/V9990_CROWDS.md section 3): the most of each type alive at once over a camera
range (world x), from a MAME walk's trace (make walk: trace.txt) and the port's probe logs (tools/gate/k2probe.tcl).

usage: k2max.py MAP CAM_LO CAM_HI MAME_TRACE K2P_LOG [K2P_LOG ...]
"""
import re, sys, collections as C
def mame(path, lo, hi):
    mx = C.Counter(); n = 0
    for ln in open(path):
        if not ln.startswith('T '): continue
        cx = int(re.search(r'\| cam (\d+)', ln).group(1))
        if not lo <= cx <= hi: continue
        o = re.search(r'\| O ([^|]*)', ln); c = C.Counter()
        if o:
            for e in o.group(1).split(';'):
                f = e.split()
                if len(f) > 1: c[int(f[1], 16)] += 1
        n += 1
        for t, k in c.items(): mx[t] = max(mx[t], k)
    return n, mx
def port(path, m, lo, hi):
    mx = C.Counter(); n = 0
    for ln in open(path):
        p = ln.split('|'); h = p[0].split()
        if int(h[1]) != m or not lo <= int(h[2]) <= hi: continue
        c = C.Counter(int(t, 16) for part in p[1:] for t in part.split() if t != '-')
        n += 1
        for t, k in c.items(): mx[t] = max(mx[t], k)
    return n, mx
m, lo, hi, tr = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
for name, (n, mx) in [("MAME", mame(tr, lo, hi))] + [(f.split('/')[-1], port(f, m, lo, hi)) for f in sys.argv[5:]]:
    print(f"map {m} {name}: {n} ticks; most alive at once: " + ", ".join(f"${t:02X} {k}" for t, k in sorted(mx.items())))
