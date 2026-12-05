"""YM1: each P#0 byte's write time against the V9990's frame (anchored at the frame interrupt's acknowledgement, P#6)
and R#8's DISP, for the story's pictures and the logo's source in layer B."""
import sys, bisect
import numpy as np
W = sys.argv[1]
ev = [l.split() for l in open(W + '/r1.log')]
vi = [float(p[1]) for p in ev if p[0] == 'P' and p[2] == '66' and float(sys.argv[2]) <= float(p[1]) < float(sys.argv[3])]
regs = [0] * 64
wa = 0
info = {}; T0, T1 = float(sys.argv[2]), float(sys.argv[3])
for k, p in enumerate(ev):
    t = float(p[1])
    if p[0] == 'R':
        r = int(p[2]); regs[r] = int(p[3], 16)
        if r <= 2: wa = ((regs[2] & 7) << 16) | regs[1] << 8 | regs[0]
    elif p[0] == 'D':
        n = len(p[2]) // 2
        tn = float(ev[k + 1][1]) if k + 1 < len(ev) else t
        dt = min((tn - t) / n, 8e-6)
        disp = regs[8] >> 7
        for i in range(n):
            ti = t + i * dt
            j = bisect.bisect_right(vi, ti) - 1
            ph = (ti - vi[j]) * 1000 if j >= 0 else -1
            if T0 <= ti < T1: info.setdefault((wa + i) & 0x7FFFF, (ti, disp, ph))
        wa = (wa + n) & 0x7FFFF
def report(name, base, rows, c0, c1):
    for a, b in ((c0, c0 + 24), (c0 + 24, c1)):
        rec = [info.get(base + 128 * y + c) for y in rows for c in range(a, b)]
        rec = [r for r in rec if r]
        if not rec: print(name, 'cols', a, b, 'none'); continue
        t = np.array([r[0] for r in rec]); d = np.array([r[1] for r in rec]); ph = np.array([r[2] for r in rec])
        print(f'{name} cols {a}-{b - 1}: n {len(rec)} t {t.min():.3f}-{t.max():.3f} disp-on {100 * d.mean():.0f}% '
              f'phase<3.2ms {100 * np.mean(ph < 3.2):.0f}% phase median {np.median(ph):.1f}ms')
report('pic0', 0x40000, range(96), 0, 80)
report('pic1', 0x43000, range(96), 0, 80)
report('pic3', 0x4B000, range(96), 0, 80)
report('logo', 0x48000, range(0, 56), 8, 124)
print('frame interrupts acknowledged:', len(vi), 'period ms', round(1000 * (vi[-1] - vi[0]) / (len(vi) - 1), 3))
d8 = [(float(p[1]), p[3]) for p in ev if p[0] == 'R' and p[2] == '8']
print('R#8 writes (t, value):', [(round(t, 3), v) for t, v in d8][:40])
