#!/usr/bin/env python3
"""The crowds against MAME (K2a, docs/V9990_CROWDS.md section 3): the live enemies and projectiles a tick, and the
spawns by type, over the camera range (world x) that a MAME walk's trace (make walk: trace.txt) and the port's
probe log (tools/gate/k2probe.tcl: OUT/TAG_k2p.txt) share.

usage: k2crowd.py MAP MAME_TRACE K2P_LOG [K2P_LOG ...]
"""
import sys, re, statistics as st, collections as C
SCEN = {0x19, 0x0A, 0x0B, 0x2C, 0x11}       # the police car, scenery, the bike's parked frame, the bar: not enemies
def mame(path):
    out = []
    for ln in open(path):
        if not ln.startswith('T '): continue
        t = int(ln.split()[1]); cx = int(re.search(r'\| cam (\d+)', ln).group(1))
        np_ = int(re.search(r' np (\d+)', ln).group(1))
        o = re.search(r'\| O ([^|]*)', ln); types = []
        if o and o.group(1).strip():
            for e in o.group(1).split(';'):
                f = e.split()
                if len(f) > 1: types.append(int(f[1], 16))
        out.append((t, cx, np_, [x for x in types if x not in SCEN]))
    return out
def port(path, m):
    out = []
    for ln in open(path):
        p = ln.split('|'); h = p[0].split()
        if int(h[1]) != m or int(h[0]) < 2: continue
        types = [int(x, 16) for x in (p[1] + p[2] + p[3]).split() if x != '-']
        out.append((int(h[0]), int(h[2]) + 256, int(h[3]), types))
    return out
def spawns(rows):
    c = C.Counter(); prev = C.Counter()
    for r in rows:
        cur = C.Counter(r[3])
        for k, v in cur.items():
            if v > prev[k]: c[k] += v - prev[k]
        prev = cur
    return c
def summ(name, rows, lo, hi):
    R = [r for r in rows if lo <= r[1] < hi]
    if not R: print(name, 'none'); return
    e = [len(r[3]) for r in R]; p = [r[2] for r in R]
    q = lambda v, x: sorted(v)[min(len(v) - 1, int(x * len(v)))]
    win = C.defaultdict(int)
    for r in R: win[r[1] // 512] = max(win[r[1] // 512], len(r[3]))
    sp = spawns(R)
    print(f"{name}: ticks {len(R)} cam {lo}-{hi}: enemies median {st.median(e)} p90 {q(e,.9)} max {max(e)}; projectiles median {st.median(p)} p90 {q(p,.9)} max {max(p)}")
    print(f"   max enemies by 512-px camera window: {dict(sorted(win.items()))}")
    print(f"   spawns by type (rises of a type's live count): {{{', '.join('%02X:%d' % kv for kv in sorted(sp.items()))}}}")

if __name__ == "__main__":
    m = int(sys.argv[1]); a = mame(sys.argv[2])
    for pp in sys.argv[3:]:
        b = port(pp, m)
        lo = max(min(r[1] for r in a), min(r[1] for r in b)); hi = min(max(r[1] for r in a), max(r[1] for r in b)) + 1
        print(f"== map {m}, {pp}: the common camera range {lo}-{hi}")
        summ("  MAME walk", a, lo, hi); summ("  port     ", b, lo, hi)
