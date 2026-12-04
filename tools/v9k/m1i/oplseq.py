#!/usr/bin/env python3
"""M1I: the OPL4's register sequences of two walks (tb_cmp.py's io(): (port, register) -> values written): equal, the
shorter a prefix of the longer (a run cut by its 200 s), or another difference (where; the $30's wave writes named).
oplseq.py OLD NEW"""
import sys, importlib.util
spec = importlib.util.spec_from_file_location('tbc', 'tools/v9k/tm3b/tb_cmp.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
def seqs(path):
    import collections, os
    seq = collections.defaultdict(list)
    for ln in open(os.path.join(path, 'io.txt')):
        p = ln.split()
        if len(p) < 11 or p[0] != 'A': continue
        n, d, port, x, v0, v1 = int(p[3]), p[4], int(p[5]), p[7], p[9], p[10]
        if d == 'w' and port in (197, 199, 127):
            seq[(port, x)].extend([v0] if n == 1 else [v0, v1] if n == 2 else [v0] + ['?'] * (n - 2) + [v1])
    return seq
a, b = seqs(sys.argv[1]), seqs(sys.argv[2])
eq = pre = oth = 0; bad = []
for k in sorted(set(a) | set(b)):
    x, y = a.get(k, []), b.get(k, [])
    if x == y: eq += 1; continue
    n = min(len(x), len(y))
    if x[:n] == y[:n]: pre += 1; continue
    i = next(i for i in range(n) if x[i] != y[i])
    oth += 1; bad.append((k, len(x), len(y), i, x[max(0, i-2):i+4], y[max(0, i-2):i+4]))
for port in (197, 199, 127):
    ks = [k for k in set(a) | set(b) if k[0] == port]
    print('port %d: registers %d' % (port, len(ks)))
print('sequences equal %d, one a prefix of the other %d, other %d' % (eq, pre, oth))
for x in bad[:12]: print('  ', x)
