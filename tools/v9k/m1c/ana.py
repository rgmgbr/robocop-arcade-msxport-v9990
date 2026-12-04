# M1C: the closings and openings in harness A's dumps, from palline's PNGs (the actual palette by line).
# usage: ana.py PNGDIR LOG  -> per window: the $30's time, each frame's newly black / newly open window lines (as the
# arcade's rows: line + 28), torn rows (neither black nor the frozen picture's), the steps against MAME's closing
import sys, glob, os, re
import numpy as np
from PIL import Image
pngs = sorted(glob.glob(os.path.join(sys.argv[1], '*.png')))
t_of = lambda p: float(re.search(r'd(\d+\.\d+)', os.path.basename(p)).group(1))
sfx = [float(l.split()[0]) for l in open(sys.argv[2]) if 'sfx30' in l]
exp = []                                     # MAME's closing (build/archive/m1c): arcade rows a frame
for k in range(30): exp.append({4*k, 4*k+2, 239-4*k, 237-4*k})
exp.append({119, 120})
for j in range(29): exp.append({1+4*j, 3+4*j, 238-4*j, 236-4*j})
exp.append({117, 122})
exp = [{r for r in s if r >= 28} for s in exp]
wins = []; cur = []
for p in pngs:
    if cur and t_of(p) - t_of(cur[-1]) > 0.05: wins.append(cur); cur = []
    cur.append(p)
if cur: wins.append(cur)
for w in wins:
    t0, t1 = t_of(w[0]), t_of(w[-1])
    print('== window %.3f-%.3f, %d dumps; $30 at %s' % (t0, t1, len(w), [round(s, 3) for s in sfx if t0 - 0.5 <= s <= t1]))
    prev = None; prevb = set(); ref = None; steps = []; torn = 0
    for p in w:
        a = np.asarray(Image.open(p).convert('RGB')).astype(np.int32)
        blk = (a.reshape(a.shape[0], -1) == 0).all(axis=1)
        b = set(int(y) for y in np.nonzero(blk)[0])
        if prev is not None:
            new = sorted(b - prevb); opn = sorted(prevb - b)
            if ref is None and new: ref = prev
            if ref is not None:
                for y in range(a.shape[0]):
                    if not blk[y] and (a[y] != ref[y]).any() and new: torn += 1
            if new or opn:
                steps.append((t_of(p), [y + 28 for y in new], [y + 28 for y in opn]))
        prev, prevb = a, b
    cl = [s for s in steps if s[1] and not s[2]]
    ok = [set(s[1]) == e for s, e in zip(cl, exp)]
    print(' closing steps %d, as MAME %d of %d; rows changed while closing (torn or not frozen) %d' % (len(cl), sum(ok), min(len(cl), len(exp)), torn))
    for s in steps[:3] + steps[-3:]:
        print('  %.3f +%s -%s' % (s[0], s[1][:8], s[2][:8]))
    op = [s for s in steps if s[2] and not s[1]]
    if op: print(' opening steps %d, first %.3f (+%d rows), last %.3f; sizes %s' % (len(op), op[0][0], len(op[0][2]), op[-1][0], [len(s[2]) for s in op][:6]))
