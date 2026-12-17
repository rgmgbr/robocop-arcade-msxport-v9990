#!/usr/bin/env python3
"""tools/v9k/m2s16/s16_colours.py (m2s16, 2026-12-17): the props rule (b) test for a solid left out on map 2: its sprite
entries' colours (the dump's SAT entries in a box, their palette bank and the pens their patterns use, the RGB of those
pens in the palette in force on their lines, the dump's bands) against each scene's shared layer-A bank (build/v9k/
d2s_runs/bank0.npz banks_c): a colour holds when the bank has it exactly (the same 5-bit RGB).

usage: s16_colours.py DUMP_PREFIX X0 X1 Y0 Y1   (a box in window pixels: the sprites whose top-left lies in it)
"""
import sys
sys.path.insert(0, "tools")
import numpy as np
import v9990screen as vs


def main(argv):
    d = vs.load(argv[1])
    x0, x1, y0, y1 = (int(v) for v in argv[2:6])
    r = d.regs
    pal = d.pal
    banks = np.load("build/v9k/d2s_runs/bank0.npz")["banks_c"]
    ents = []
    for s in range(125):
        a = 0x3FE00 + 4 * s
        y = (d.v(a) + 1) & 0xFF
        attr = d.v(a + 3)
        x = d.v(a + 2) + 256 * (attr & 3)
        if x0 <= x <= x1 and y0 <= y <= y1 and not attr & 0x10:
            ents.append((s, x, y, d.v(a + 1), (attr >> 6) & 3))
    print("entries:", ents)
    # the pattern base as tools/v9990screen.py's p1 renderer takes it (its caller's window): R#25
    base = (r[25] & 0x0E) << 14
    pens = {}
    for s, x, y, n, bank in ents:
        for row in range(16):
            pat = base + 128 * ((n & 0xF0) + row) + 8 * (n & 0x0F)
            for k in range(8):
                b = d.v(pat + k)
                for p in (b >> 4, b & 15):
                    if p:
                        pens[(bank, p)] = pens.get((bank, p), 0) + 1
    print("pens (bank, pen): pixels", dict(sorted(pens.items())))
    # the palette on the entries' lines: the band in force at the first entry's y (the dump's bands: first line, 256)
    yref = min(e[2] for e in ents) if ents else 0
    p = pal
    for first, nums in d.bands:
        if first <= yref:
            p = nums
    def rgb(i):                                 # (the dumps' palettes: 64 entries of R, G, B, 0)
        return tuple(int(v) for v in p[4 * i:4 * i + 3])
    cols = {}
    for (bank, pen), n in pens.items():
        cols[(bank, pen)] = rgb(16 * bank + pen)
    print("colours:", cols)
    for sc in range(len(banks)):
        bk = [tuple(int(v) for v in c) for c in banks[sc]]
        held = [k for k, c in cols.items() if c in bk]
        print(f"scene {sc}: {len(held)} of {len(cols)} pens' colours in its layer-A bank; missing:",
              {k: cols[k] for k in cols if k not in held})


if __name__ == "__main__":
    main(sys.argv)
