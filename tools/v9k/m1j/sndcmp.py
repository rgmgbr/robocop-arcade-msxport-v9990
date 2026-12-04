#!/usr/bin/env python3
"""M1J: two walks' music and sound commands (SP harness m1j_work/jw.tcl: tb.txt's MQ, SQ, OT, OK lines beside the logic
ticks) compared by play and logic tick, and the OPL4's FM streams (io.txt, ports C5h and C7h: each register's values in
order, tb_cmp.py's form) where they part: the first differing write's time in each walk, and the commands around it.
    sndcmp.py OLD NEW
MQ v>0: a request to the music (mus_q); MQ 0: the VBL's driver took it; SQ: an effect queued (sfx); OT: the OPL4 player's
tune (op_tune); OK: a command at the VBL for the OPL4's wavetable (ok_cmd)."""
import sys, os, difflib, collections

def walk(d):
    ev, last, ticks = [], {}, {}
    for ln in open(os.path.join(d, 'tb.txt')):
        p = ln.split()
        if not p: continue
        k = p[0]
        if k == 'T': ticks[(int(p[2]), int(p[3]))] = float(p[1]); last[int(p[2])] = int(p[3])
        elif k in ('MQ', 'SQ', 'OT'): ev.append((k, int(p[2]), int(p[3]), int(p[4]), int(p[7]), float(p[1])))
        elif k == 'OK': ev.append((k, int(p[2]), int(p[3]), int(p[4]), int(p[6]), float(p[1])))
    return ev, last, ticks

def fm(d):
    seq = collections.defaultdict(list)
    for ln in open(os.path.join(d, 'io.txt')):
        p = ln.split()
        if len(p) < 11 or p[0] != 'A' or p[4] != 'w': continue
        port = int(p[5])
        if port not in (197, 199): continue
        t, n, x, v0, v1 = float(p[1]), int(p[3]), p[7], p[9], p[10]
        vals = [v0] if n == 1 else [v0, v1] if n == 2 else [v0] + ['?'] * (n - 2) + [v1]
        seq[(port, x)].extend((v, t) for v in vals)
    return seq

A, B = sys.argv[1], sys.argv[2]
ea, la, ta = walk(A); eb, lb, tb = walk(B)
print('plays: old %s, new %s (last ticks)' % (la, lb))
cut = {p: min(la.get(p, 0), lb.get(p, 0)) for p in set(la) | set(lb)}
def key(e, take):
    k, pl, tk, v, h, t = e
    if pl == 0 or tk > cut.get(pl, 0): return None
    if k == 'MQ' and v == 0 and not take: return None
    return (k, pl, tk, v)
for name, kinds, take in (('requests (MQ v>0), effects (SQ), tunes (OT)', ('MQ', 'SQ', 'OT'), False),
                          ('the drivers takes (MQ 0)', ('MQ',), True), ('the wavetable (OK)', ('OK',), False)):
    xa = [e for e in ea if e[0] in kinds and key(e, take) and (not take or e[3] == 0)]
    xb = [e for e in eb if e[0] in kinds and key(e, take) and (not take or e[3] == 0)]
    sa, sb = [key(e, take) for e in xa], [key(e, take) for e in xb]
    sm = difflib.SequenceMatcher(None, sa, sb, autojunk=False)
    eq = sum(b.size for b in sm.get_matching_blocks())
    print('\n%s: old %d, new %d, equal in order %d' % (name, len(sa), len(sb), eq))
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == 'equal': continue
        print('  %s (old %d, new %d) old %s new %s' % (op, i2 - i1, j2 - j1, [(*sa[i], 'h%d' % xa[i][4], '%.3f' % xa[i][5]) for i in range(i1, min(i2, i1 + 4))],
                                      [(*sb[j], 'h%d' % xb[j][4], '%.3f' % xb[j][5]) for j in range(j1, min(j2, j1 + 4))]))
# the FM streams cut at the OPL4 player's tune starts (OT, equal in order): each tune's writes compared register by register
def segs(ev, f):
    ot = [e[5] for e in ev if e[0] == 'OT']
    import bisect
    d = collections.defaultdict(list)
    for k, s in f.items():
        for v, t in s: d[(bisect.bisect_right(ot, t), k)].append(v)
    return ot, d
fa, fb = fm(A), fm(B)
ota, sa_ = segs(ea, fa); otb, sb_ = segs(eb, fb)
ns = min(len(ota), len(otb))
res = collections.Counter(); notes = []
for (i, k) in set(sa_) | set(sb_):
    if i >= ns: continue
    x, y = sa_.get((i, k), []), sb_.get((i, k), [])
    r = 'equal' if x == y else 'old a prefix' if y[:len(x)] == x else 'new a prefix' if x[:len(y)] == y else 'other'
    res[r] += 1
    if r != 'equal': notes.append((i, r, k, len(x), len(y)))
print('\nFM by tune (the segments between OT writes, %d in common): %s' % (ns, dict(res)))
for i in sorted({n[0] for n in notes}):
    nn = [n for n in notes if n[0] == i]
    t0a = ota[i - 1] if i else 0; t0b = otb[i - 1] if i else 0
    print('  segment %d (old from %.3f to %.3f, new from %.3f to %.3f): %d registers %s; e.g. %s' % (i, t0a, ota[i] if i < len(ota) else -1,
          t0b, otb[i] if i < len(otb) else -1, len(nn), sorted({n[1] for n in nn}), nn[:3]))
# where the FM streams part
end_a = max((s[-1][1] for s in fa.values() if s), default=0); end_b = max((s[-1][1] for s in fb.values() if s), default=0)
parts = []
for k in set(fa) | set(fb):
    a, b = fa.get(k, []), fb.get(k, [])
    n = min(len(a), len(b))
    i = next((i for i in range(n) if a[i][0] != b[i][0]), None)
    if i is None: continue
    parts.append((b[i][1], a[i][1], k, i, [v for v, _ in a[max(0, i - 2):i + 3]], [v for v, _ in b[max(0, i - 2):i + 3]]))
parts.sort()
print('\nFM registers %d; parting (not a prefix) %d' % (len(set(fa) | set(fb)), len(parts)))
for x in parts[:8]: print('  new t %.3f old t %.3f reg %s index %d old %s new %s' % x)
if parts:
    tb0, ta0 = parts[0][0], parts[0][1]
    def tune_at(ev, t):
        cur = None
        for e in ev:
            if e[5] > t: break
            if e[0] == 'OT': cur = e
        return cur
    for nm, ev, t0 in (('old', ea, ta0), ('new', eb, tb0)):
        print('\n%s: the FM parts at %.3f; the commands from 4 s before to 1 s after:' % (nm, t0))
        for e in ev:
            if t0 - 4 <= e[5] <= t0 + 1 and e[0] in ('MQ', 'OT'):
                ot = tune_at(ev, e[5] - 1e-6)
                print('   %s play %d tick %d v %d hold %d t %.3f; tune %s started %.3f s before' % (e[0], e[1], e[2], e[3], e[4], e[5],
                      ot[3] if ot else None, e[5] - ot[5] if ot else -1))
