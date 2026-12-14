#!/usr/bin/env python3
"""tools/v9k/m2pf2/m2pf2_rt.py (m2pf2): the routines' cost in ms a second and a tick from m2pf_prof.py's listing.

usage: m2pf2_rt.py STEM PROF T0 T1 NAME... (the routines' labels; prints each and their sum)
"""
import re, subprocess, sys
P = '/Users/rodrigogarcia/msxports-work/v9k/m2pf2/tools/v9k/m2pf/m2pf_prof.py'
stem, prof, t0, t1 = sys.argv[1:5]
names = sys.argv[5:]
out = subprocess.run([sys.executable, P, '--win', t0, t1, '--top', '2000', stem, prof],
                     capture_output=True, text=True).stdout
m = re.search(r'pictures, ([0-9.]+)/s, ticks ([0-9.]+)/s', out)
pps, tps = float(m.group(1)), float(m.group(2))
ms = {}
for ln in out.splitlines():
    f = ln.split()
    if len(f) >= 5 and f[2] in names:
        try:
            ms[f[2]] = ms.get(f[2], 0.0) + float(f[-1])
        except ValueError:
            pass
tot = 0.0
parts = []
for n in names:
    v = ms.get(n, 0.0) * pps
    tot += v
    parts.append(f'{n} {v:.2f}')
print(f'{pps:.2f} pic/s {tps:.2f} ticks/s | sum {tot:.2f} ms/s = {tot / tps:.3f} ms a tick | ' + ' '.join(parts))
