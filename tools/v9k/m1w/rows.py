import sys, glob, os
from PIL import Image
d, f0 = sys.argv[1], int(sys.argv[2])
prev = None
for i, p in enumerate(sorted(glob.glob(os.path.join(d, '*.png')))):
    im = Image.open(p).convert('RGB'); w, h = im.size; px = im.load()
    black = [y for y in range(h) if all(px[x, y] == (0, 0, 0) for x in range(0, w, 1))]
    s = set(black)
    # describe: black rows count, top run / bottom run, parity pattern
    def runs(rows):
        out = []; 
        for y in rows:
            if out and y == out[-1][1] + 1: out[-1][1] = y
            else: out.append([y, y])
        return out
    r = runs(black)
    key = (len(black), tuple(map(tuple, r[:3])), tuple(map(tuple, r[-3:])))
    if key != prev:
        ev = sum(1 for y in black if y % 2 == 0); od = len(black) - ev
        print(f0 + i, w, h, 'black', len(black), 'even', ev, 'odd', od, 'runs', len(r), r[:2], '...', r[-2:])
    prev = key
