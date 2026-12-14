#!/usr/bin/env python3
"""tools/v9k/m2h4/m2h4_brk.py (m2h4, 2026-12-13): item 2, the broken crate's wall. From a course's m2c_log.txt (T lines)
and m2h3_obs.txt (C lines): each crate (kind 0) whose state goes to 0, with RoboCop's keys, x, y and state from the
break tick - 2 to + 4 (T lines at tk_go n hold tick n - 1's state: printed under n - 1).
Usage: m2h4_brk.py RUNDIR [RUNDIR2]   (a second run's x beside the first's)"""
import sys
from pathlib import Path


def tl(d):
    t = {}
    for ln in (Path(d) / "m2c_log.txt").read_text().splitlines():
        p = ln.split()
        if p and p[0] == "T":
            t[int(p[1]) - 1] = (p[3], int(p[4]), int(p[5]), p[6])
    return t


def breaks(d):
    st, out = {}, []
    for ln in (Path(d) / "m2h3_obs.txt").read_text().splitlines():
        p = ln.split()
        if not p or p[0] != "C":
            continue
        n, i = int(p[1]), int(p[2])
        kind, s = int(p[p.index("kind") + 1]), int(p[p.index("st") + 1])
        x, y = int(p[p.index("x") + 1]), int(p[p.index("y") + 1])
        if kind == 0 and st.get(i, 0) and s == 0:
            out.append((n, i, x, y))
        st[i] = s
    return out


a = sys.argv[1]
ta = tl(a)
tb = tl(sys.argv[2]) if len(sys.argv) > 2 else {}
for n, i, x, y in breaks(a):
    print(f"crate {i} at ({x},{y}) state 0 seen at C tick {n}")
    for k in range(n - 3, n + 4):
        r = ta.get(k)
        rb = tb.get(k)
        print(f"   tick {k}: keys {r[0] if r else '?'} x {r[1] if r else '?'} y {r[2] if r else '?'} st {r[3] if r else '?'}"
              + (f" | B keys {rb[0]} x {rb[1]} st {rb[3]}" if rb else ""))
