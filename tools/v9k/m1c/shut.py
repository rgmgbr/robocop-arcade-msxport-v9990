# M1C: a shutter's rows frame by frame from PNG dumps (MAME snapshots or the port's renders).
# usage: shut.py DIR FIRST_FRAME [y0 y1]  -> per frame: black rows, the rows newly black/open, open rows changed
import sys, glob, os
import numpy as np
from PIL import Image
d, f0 = sys.argv[1], int(sys.argv[2])
fs = sorted(glob.glob(os.path.join(d, '*.png')))
prev = None; prevb = None
for i, p in enumerate(fs):
    a = np.asarray(Image.open(p).convert('RGB')).astype(np.int32)
    if len(sys.argv) > 4: a = a[int(sys.argv[3]):int(sys.argv[4])]
    blk = (a.reshape(a.shape[0], -1) == 0).all(axis=1)
    b = set(np.nonzero(blk)[0].tolist())
    if prev is not None:
        both = [y for y in range(a.shape[0]) if not blk[y] and y not in prevb]
        ch = sum(1 for y in both if (a[y] != prev[y]).any())
        new = sorted(b - prevb); opened = sorted(prevb - b)
        def s(l): return (str(l[:6]) + ('...%d' % len(l) if len(l) > 6 else '')) if l else '-'
        print(f0 + i, 'black', len(b), '+', s(new), 'open+', s(opened), 'chg', ch, 'of', len(both))
    prev, prevb = a, b
