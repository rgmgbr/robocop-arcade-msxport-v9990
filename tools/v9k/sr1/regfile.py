#!/usr/bin/env python3
"""SR1: the music ticks of two walks (SP harness sr1_work/sprobe.tcl: tb.txt's ST, NEST, SD, SE lines) and the OPL4's
FM register file at the tune starts where the old walk's tick nested.  regfile.py OLD NEW
The ticks are paired by their order. At each nest of OLD (its ST line of depth 2, index j), both walks' FM writes
(io.txt, ports C4h-C7h; a data write goes to the register its bank addressed last, as on the chip) are applied up to
the start of tick j+1, and the two register files compared: a register that differs is named, with OLD's cut pairs
(an address write followed by another before its data) around it."""
import os, sys, collections
def ticks(d):
    st, other = [], collections.Counter()
    for ln in open(os.path.join(d, 'tb.txt')):
        p = ln.split()
        if not p: continue
        if p[0] == 'ST': st.append((float(p[1]), int(p[2]), int(p[3]), int(p[4])))
        elif p[0] in ('NEST', 'SD', 'SE', 'R'): other[p[0]] += 1
    return st, other
def fm(d):
    w = []
    for ln in open(os.path.join(d, 'io.txt')):
        p = ln.split()
        if len(p) < 11 or p[0] != 'A' or p[4] != 'w': continue
        port = int(p[5])
        if port in (196, 197, 198, 199) and int(p[3]) == 1: w.append((float(p[1]), port, int(p[9], 16) if p[9].startswith('0x') else int(p[9])))
    return w
def state(w, t):
    lat, reg, cut, last = [0, 0], {}, [], [None, None]
    for tt, port, v in w:
        if tt >= t: break
        b = 1 if port in (198, 199) else 0
        if port in (196, 198):
            if last[b] == 'a': cut.append((tt, b, lat[b], v))
            lat[b] = v; last[b] = 'a'
        else:
            reg[(b, lat[b])] = v; last[b] = 'd'
    return reg, cut
old, new = sys.argv[1], sys.argv[2]
so, oo = ticks(old); sn, on = ticks(new)
print('ticks: old %d (depth 2: %d), new %d (depth 2: %d); old %s; new %s' % (len(so), sum(1 for x in so if x[3] > 1), len(sn), sum(1 for x in sn if x[3] > 1), dict(oo), dict(on)))
for k in sorted(set(x[1] for x in so) | set(x[1] for x in sn)):
    print('  play %d: old %d new %d' % (k, sum(1 for x in so if x[1] == k), sum(1 for x in sn if x[1] == k)))
wo, wn = fm(old), fm(new)
print('FM writes: old %d, new %d' % (len(wo), len(wn)))
_, cuts = state(wo, 1e9); _, cutn = state(wn, 1e9)
print('cut pairs: old %d %s; new %d %s' % (len(cuts), ['%.4f bank %d %02Xh->%02Xh' % c for c in cuts], len(cutn), ['%.4f bank %d %02Xh->%02Xh' % c for c in cutn]))
n = min(len(so), len(sn)); seen = 0
for j in range(1, n - 1):
    if so[j][3] < 2 or so[j - 1][3] != 1: continue
    to, tn = so[j + 1][0], sn[j + 1][0]
    ro, _ = state(wo, to); rn, _ = state(wn, tn)
    diff = sorted(k for k in set(ro) | set(rn) if ro.get(k) != rn.get(k))
    near = [c for c in cuts if so[j - 1][0] <= c[0] < to]
    seen += 1
    if diff or near or seen <= 3:
        print('nest %d: old tick %d (play %d logic %d) %.4f-%.4f, new %.4f-%.4f (play %d logic %d): %d registers differ %s; old cut pairs in it %s' % (seen, j, so[j][1], so[j][2], so[j - 1][0], to, sn[j - 1][0], tn, sn[j][1], sn[j][2], len(diff), ['b%d %02Xh old %s new %s' % (k[0], k[1], ro.get(k), rn.get(k)) for k in diff[:8]], ['%.4f %02Xh->%02Xh' % (c[0], c[2], c[3]) for c in near]))
print('nests compared:', seen)
