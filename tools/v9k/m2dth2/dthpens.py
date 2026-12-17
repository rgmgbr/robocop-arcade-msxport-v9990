#!/usr/bin/env python3
"""tools/v9k/m2dth2/dthpens.py (m2dth2, 2026-12-17): the pens each layer shows in a dump, for a cover entry of its own.

    dthpens.py PREFIX [...]   (~/.venvs/msxports python)

For each dump (tools/v9990screen.py's), from the views' names (R#17-R#24, the roll mask; whatever the display shows):
layer A's pixel index on every line and column of the 256 x 212 picture, layer B's where A's is 0, by band (top lines
0-31, the play's 32-182, the bottom 183-211): the count of each pen 1-15 and the pens neither layer uses; pen 5's
pixels (A's, else B's) and A's own; the palette banks of the sprites shown (SAT byte 3 bits 7-6, those with Y 216 or
E0h-FFh, or bit 4 set, not counted)."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import v9990screen as V  # noqa: E402

W, H = 256, 212


def layers(d):
    r = d.regs
    ax, ay, bx, by = V.scroll(r)
    rmask = V.roll_mask(r, 0x1FF)
    v = np.frombuffer(bytes(d.vram), dtype=np.uint8) if hasattr(d, 'vram') else None
    A = np.zeros((H, W), np.uint8); B = np.zeros((H, W), np.uint8)
    for y in range(H):
        day = (ay & ~rmask & 0x1FF) + ((y + ay) & rmask)
        dby = (y + by) & 0x1FF
        for x in range(W):
            A[y, x] = V.layer_index(d, 0x7C000, 0x00000, (x + ax) & 511, day)
            B[y, x] = V.layer_index(d, 0x7E000, 0x40000, (x + bx) & 511, dby)
    return A, B


def sprites(d):
    banks = {}
    for i in range(125):
        a = 0x3FE00 + 4 * i
        y, p, x, f = d.v(a), d.v(a + 1), d.v(a + 2), d.v(a + 3)
        if f & 0x10 or y == 216 or y >= 0xE0: continue
        banks[f >> 6] = banks.get(f >> 6, 0) + 1
    return banks


for pref in sys.argv[1:]:
    d = V.load(pref)
    A, B = layers(d)
    vis = np.where(A != 0, A, B)
    srcA = (A != 0)
    out = []
    for name, rows in (('top', slice(0, 32)), ('play', slice(32, 183)), ('bot', slice(183, 212))):
        a = A[rows]; b = B[rows]; vv = vis[rows]
        ua = np.bincount(a[a != 0].ravel(), minlength=16)
        ub = np.bincount(b[(a == 0) & (b != 0)].ravel(), minlength=16)
        unused = [p for p in range(1, 16) if ua[p] == 0 and ub[p] == 0]
        out.append(f"{name}: A {[int(x) for x in ua[1:]]} B {[int(x) for x in ub[1:]]} unused {unused}")
    p5 = int(((vis == 5)).sum()); p5a = int(((A == 5)).sum())
    print(Path(pref).name, 'r13', d.regs[13], 'nyreg', d.regs[17] + 256 * (d.regs[18] & 1), 'pen5 vis', p5, f'{p5/(W*H):.3f}', 'pen5 in A', p5a, 'spr banks', sprites(d))
    for o in out: print('   ', o)
