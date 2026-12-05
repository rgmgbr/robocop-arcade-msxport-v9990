#!/usr/bin/env python3
"""YM3: the WM (R#46-R#47) and DX9 (R#37 bit 1: DX10-8 is R#37) in effect at each command (R#52 write) of an io.txt trace, by the
writing PC, with the nearest label below the PC from the given label files."""
import sys, collections, re
io, labfiles = sys.argv[1], sys.argv[2:]
labs = []
for lf in labfiles:
    tag = re.sub(r'.*game_v9k_test\d+\.?', '', lf).replace('labels', '') or 'main'
    for ln in open(lf):
        m = re.match(r'^(\w+):\s+equ\s+\$([0-9a-fA-F]+)', ln)
        if m: labs.append((int(m.group(2), 16), m.group(1), tag))
def near(pc, tag):
    c = [l for l in labs if l[2] == tag and l[0] <= pc]
    return max(c)[1] + '+%X' % (pc - max(c)[0]) if c else '?'
last = {}; by = collections.defaultdict(collections.Counter); tt = {}
for ln in open(io):
    if not ln.startswith('A '): continue
    p = ln.split()
    if int(p[5]) != 99 or p[4] != 'w' or not p[7].startswith('R'): continue
    r = int(p[7][1:]); last[r] = int(p[10])
    if r == 52:
        n = int(p[3]); pc = int(p[6])
        wm = (last.get(47, -1) << 8 | last.get(46, -1)) if 46 in last and 47 in last else -1
        dx9 = (last.get(37, 0) >> 1) & 1
        by[pc][(wm, dx9)] += n
        t = float(p[1]); a, b = tt.get(pc, (t, t)); tt[pc] = (min(a, t), max(b, t))
for pc in sorted(by):
    print('PC %04X %-14s %-20s %8.3f-%8.3f s  ' % (pc, near(pc, 'far32.'), near(pc, 'main'), *tt[pc]),
          ' '.join('WM %04X DX9 %d: %d' % (wm & 0xFFFF, d, k) for (wm, d), k in sorted(by[pc].items())))
