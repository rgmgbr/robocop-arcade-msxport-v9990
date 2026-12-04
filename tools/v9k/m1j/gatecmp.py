#!/usr/bin/env python3
"""M1J: the crowd gate's code (msx/v9k/v9gate.asm's labels) in two builds, label body by label body, after relocation:
a word that points to the same label (+ the same offset from a gate label) in both, or the gate's bank constant, counts
as relocated; anything else is listed.   gatecmp.py ABASE ABANK BBASE BBANK [SRC...]   (e.g. test31 far30 test32 far24)"""
import sys, re, bisect
AB, AK, BB, BK = sys.argv[1:5]
srcs = sys.argv[5:] or ['msx/v9k/v9gate.asm']
names = []
for s in srcs:
    names += [m.group(1) for m in re.finditer(r'^([A-Za-z_]\w*):', open(s).read(), re.M)]
names = list(dict.fromkeys(names))
def L(p):
    d = {}
    for ln in open(p):
        m = re.match(r'(\S+):\s+equ \$([0-9a-fA-F]+)', ln)
        if m: d[m.group(1)] = int(m.group(2), 16)
    return d
def side(base, bank):
    lab = L(base + '.' + bank + '.labels'); code = open(base + '.' + bank + '.bin', 'rb').read()
    inv = {}
    for n, v in lab.items(): inv.setdefault(v, set()).add(n)
    g = sorted((lab[n], n) for n in names if n in lab and 0xA000 <= lab[n] < 0xA000 + len(code))
    alls = sorted(v for v in lab.values() if 0xA000 <= v <= 0xA000 + len(code))
    return lab, code, inv, g, alls
la, ca, ia, ga, aa = side(AB, AK); lb, cb, ib, gb, ab = side(BB, BK)
gna = [n for _, n in ga]; gnb = [n for _, n in gb]
print('gate labels: A %d (%04X-%04X), B %d (%04X-%04X); only A %s, only B %s' % (len(ga), ga[0][0], ga[-1][0], len(gb), gb[0][0], gb[-1][0],
      sorted(set(gna) - set(gnb)), sorted(set(gnb) - set(gna))))
def ref(lab, inv, g, w):
    s = set(inv.get(w, ()))
    i = bisect.bisect_right([a for a, _ in g], w) - 1
    if 0 <= i and w - g[i][0] < 0x200: s.add('%s+%d' % (g[i][1], w - g[i][0]))
    return s
bank_a, bank_b = la.get(AK.upper() + '_BANK'), lb.get(BK.upper() + '_BANK')
def body(code, g, alls, n):
    a = dict((x, y) for y, x in g)[n]
    nxt = alls[bisect.bisect_right(alls, a)] if bisect.bisect_right(alls, a) < len(alls) else 0xA000 + len(code)
    return a, code[a - 0xA000:nxt - 0xA000]
tot = same = rel = bk = 0; bad = []
for n in gna:
    if n not in gnb: continue
    a0, x = body(ca, ga, aa, n); b0, y = body(cb, gb, ab, n)
    tot += 1
    if len(x) != len(y): bad.append((n, 'length %d %d' % (len(x), len(y)))); continue
    i, diffs = 0, []
    while i < len(x):
        if x[i] == y[i]: i += 1; continue
        ok = False
        for j in (i - 1, i):
            if 0 <= j and j + 1 < len(x):
                wa, wb = x[j] | x[j + 1] << 8, y[j] | y[j + 1] << 8
                if ref(la, ia, ga, wa) & ref(lb, ib, gb, wb): ok = True; rel += 1; i = j + 2; break
        if not ok and x[i] == bank_a and y[i] == bank_b: ok = True; bk += 1; i += 1
        if not ok: diffs.append((i, x[i], y[i])); i += 1
    if diffs: bad.append((n, diffs[:6]))
    elif x == y: same += 1
print('label bodies compared %d: identical %d, relocated words %d, bank constants %d; not explained: %d' % (tot, same, rel, bk, len(bad)))
for b in bad: print('  ', b)
