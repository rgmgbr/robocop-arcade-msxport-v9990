#!/usr/bin/env python3
"""M1I: two tick-locked walks with the gate's log (gl.tcl) compared.  ana.py OLD NEW [LABELS]"""
import sys, re
def load(d):
    T, G, R = {}, [], []
    for ln in open(d + '/tb.txt'):
        f = ln.split()
        if f[0] == 'R': R.append(float(f[1])); continue
        if len(f) < 4: continue
        p, k = int(f[2]), int(f[3])
        if f[0] == 'T': T[(p, k)] = (float(f[1]), f[4], f[5], f[6], f[7] if len(f) > 7 else '')
        elif f[0] in ('G', 'GL', 'GO', 'GY', 'GN', 'L'): G.append((f[0], p, k, float(f[1]), f[4:]))
    return T, G, R
a, b = sys.argv[1], sys.argv[2]
TA, GA, RA = load(a); TB, GB, RB = load(b)
lab = {}
if len(sys.argv) > 3:
    for ln in open(sys.argv[3]):
        m = re.match(r'(\S+):\s+equ \$([0-9A-Fa-f]+)', ln)
        if m: lab.setdefault(int(m.group(2), 16), m.group(1))
def name(x):
    for y in range(x, x - 40, -1):
        if y in lab: return '%s+%d' % (lab[y], x - y) if x != y else lab[y]
    return '?'
print('plays', len(RA), len(RB), 'ticks', len(TA), len(TB))
for p in (1, 2, 3):
    ka = sorted(k for (q, k) in TA if q == p); kb = sorted(k for (q, k) in TB if q == p)
    if not ka or not kb: continue
    print('play %d: ticks %d %d' % (p, ka[-1], kb[-1]))
    for i, nm, base in ((1, 'robo E020', 0xE020), (2, 'D620', 0xD620), (3, 'E9F8', 0xE9F8), (4, 'slots E040', 0xE040)):
        first = None; nd = 0; addrs = {}
        for k in ka:
            if (p, k) not in TB: break
            x, y = TA[(p, k)][i], TB[(p, k)][i]
            if x != y:
                nd += 1
                if first is None: first = k
                for j in range(0, min(len(x), len(y)), 2):
                    if x[j:j+2] != y[j:j+2]: addrs[base + j // 2] = addrs.get(base + j // 2, 0) + 1
        top = sorted(addrs.items(), key=lambda t: -t[1])[:14]
        print('  %-10s first diff tick %s, ticks differing %d; bytes: %s' % (nm, first, nd, ' '.join('%04X(%s)x%d' % (q, name(q), c) for q, c in top)))
def gseq(G, p, lo, hi, kinds=('GY', 'GN')):
    return [(g[0], g[2], g[4][0] if g[4] else '') for g in G if g[1] == p and lo <= g[2] <= hi and g[0] in kinds]
def gwin(lo, hi, p=1):
    sa, sb = gseq(GA, p, lo, hi), gseq(GB, p, lo, hi)
    print('decisions play %d ticks %d-%d: %d %d, equal %s' % (p, lo, hi, len(sa), len(sb), sa == sb))
    if sa != sb:
        for i, (x, y) in enumerate(zip(sa, sb)):
            if x != y: print('   first differ at', i, x, y); break
    ca = [(g[0], g[2], ' '.join(g[4])) for g in GA if g[1] == p and lo <= g[2] <= hi and g[0] in ('GL', 'GO')]
    cb = [(g[0], g[2], ' '.join(g[4])) for g in GB if g[1] == p and lo <= g[2] <= hi and g[0] in ('GL', 'GO')]
    print('   counts lines %d %d, equal %s' % (len(ca), len(cb), ca == cb))
    if ca != cb:
        for i, (x, y) in enumerate(zip(ca, cb)):
            if x != y: print('   first count differ', x[:2], '\n     31', x[2][:120], '\n     32', y[2][:120]); break
    la = [(g[2], g[4][0]) for g in GA if g[0] == 'L' and g[1] == p and lo <= g[2] <= hi]
    lb = [(g[2], g[4][0]) for g in GB if g[0] == 'L' and g[1] == p and lo <= g[2] <= hi]
    print('   pictures (L) %d %d, ticks and counts equal %s' % (len(la), len(lb), la == lb))
gwin(440, 480)
gwin(1, 887)
# the new lives: a gap over 1 s between ticks
for nm, T, G in (('A', TA, GA), ('B', TB, GB)):
    ks = sorted(T)
    for i in range(1, len(ks)):
        if ks[i][0] == ks[i-1][0] and T[ks[i]][0] - T[ks[i-1]][0] > 1.0:
            p, k = ks[i]
            print(nm, 'gap before play %d tick %d (%.3f -> %.3f s)' % (p, k, T[ks[i-1]][0], T[ks[i]][0]))
            for g in G:
                if g[1] == p and k - 2 <= g[2] <= k + 1 and g[0] in ('G', 'GY', 'GN', 'L', 'GL'):
                    print('    ', g[0], g[2], '%.4f' % g[3], ' '.join(x[:60] for x in g[4][:6]))
