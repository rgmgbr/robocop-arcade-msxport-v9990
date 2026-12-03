#!/usr/bin/env python3
"""TM3B: the dumped frames rendered (tools/v9990screen.py) and compared; the OPL4's play-time sequences; the wave
accesses of wv_w (msx/opl4/player.asm) and the polls' cost.  tb_more.py K OLD NEW FORCED SNDLABELS"""
import glob, os, re, sys, collections
K, OLD, NEW, FOR, LAB = sys.argv[1:6]
sys.path.insert(0, os.path.join(K, 'tools'))
import v9990screen as V
same = diff = 0
bad = []
for f in sorted(glob.glob(os.path.join(OLD, 'p*t*.v9vram'))):
    k = os.path.basename(f)[:-7]
    g = os.path.join(NEW, k)
    if not os.path.exists(g + '.v9vram'):
        continue
    pa, _ = V.render(V.load(f[:-7]))
    pb, _ = V.render(V.load(g))
    if (pa == pb).all() if hasattr(pa, 'all') else pa == pb:
        same += 1
    else:
        diff += 1
        bad.append(k)
print('rendered frames: identical %d, differ %d %s' % (same, diff, bad[:10]))
lab = open(LAB).read()
A = {n: int(re.search(r'^%s:\s+equ \$([0-9a-fA-F]+)' % n, lab, re.M).group(1), 16) for n in ('wv_w', 'wv_bz', 'ok_cmd', 'op_s4')}


def scan(path):
    t_play = float(open(os.path.join(path, 'tb.txt')).read().split('\nR ')[0].split()[1]) if False else None
    R = [float(l.split()[1]) for l in open(os.path.join(path, 'tb.txt')) if l.startswith('R ')]
    seq = collections.defaultdict(list)
    wv, wv_ok, last = 0, 0, None
    cmds, cur = [], None
    for ln in open(os.path.join(path, 'io.txt')):
        p = ln.split()
        if len(p) < 11 or p[0] != 'A':
            continue
        t, n, d, port, pc, x, v0, v1 = float(p[1]), int(p[3]), p[4], int(p[5]), int(p[6]), p[7], p[9], p[10]
        if port not in (196, 197, 198, 199, 126, 127):
            continue
        if t >= R[0] and d == 'w' and port in (197, 199, 127):
            seq[(port, x)].extend([v0] if n == 1 else [v0, v1] if n == 2 else [v0] + ['?'] * (n - 2) + [v1])
        if port in (126, 127) and A['wv_w'] <= pc < A['wv_bz']:
            wv += n
            if last and last[0] == 'r' and last[1] == 196 and (int(last[2]) & 3) == 0:
                wv_ok += 1
            if d == 'w' and port == 126 and x == '126' and False:
                pass
            if d == 'w' and port == 126 and 104 <= int(v0) <= 127:
                if v0 == v1 and n == 1 and (cur is None or t - cur[1] > 0.004):
                    cur = [t, t]
                    cmds.append(cur)
            if cur is not None:
                cur[1] = t
        last = (d, port, v1)
    return R, seq, wv, wv_ok, cmds


def eq(a, b):
    return len(a) == len(b) and all(x == y or '?' in (x, y) for x, y in zip(a, b))


Ro, so, wvo, oko, co = scan(OLD)
Rn, sn, wvn, okn, cn = scan(NEW)
Rf, sf, wvf, okf, cf = scan(FOR)
regs = sorted(set(so) | set(sn))
bad = [r for r in regs if not eq(so.get(r, []), sn.get(r, []))]
print('OPL4 data registers written from the first play on: %d; sequences identical (merge placeholders aside) %d, differ %s' % (len(regs), len(regs) - len(bad), bad))
print('wv_w accesses: new %d, each after a C4h read with BUSY and LD clear: %d (old %d, %d)' % (wvn, okn, wvo, oko))
d_o = [c[1] - c[0] for c in co]
d_n = [c[1] - c[0] for c in cn]
d_f = [c[1] - c[0] for c in cf]
print('phrases (first wave access to the key-on): old %d mean %.1f us, new %d mean %.1f us (max %.1f), forced %d mean %.1f us max %.1f' % (
    len(d_o), 1e6 * sum(d_o) / max(1, len(d_o)), len(d_n), 1e6 * sum(d_n) / max(1, len(d_n)), 1e6 * max(d_n or [0]),
    len(d_f), 1e6 * sum(d_f) / max(1, len(d_f)), 1e6 * max(d_f or [0])))
print('forced: first phrases us %s' % ['%.0f' % (1e6 * x) for x in d_f[:6]])
wf = {k: v for k, v in sf.items() if k[0] == 127}
print('forced: wave registers %d, each identical to the normal run\'s over the same span: %d' % (
    len(wf), sum(1 for k, v in wf.items() if eq(v, sn.get(k, [])[:len(v)]))))
fm = {k: v for k, v in sf.items() if k[0] != 127}
print('forced: FM registers %d, a prefix of the normal run\'s: %d; plays %s' % (len(fm), sum(1 for k, v in fm.items() if eq(v, sn.get(k, [])[:len(v)])), Rf))
dur = (Rn[-1] - Rn[0]) if len(Rn) > 1 else 1
print('phrases a second in the new run %.2f (frames 60 a second): %.3f a frame' % (len(cn) / 200.0, len(cn) / 200.0 / 60))
