#!/usr/bin/env python3
"""YM2 (2026-12-05): the 'shadow' of P1 commands with WM FFFFh, replayed on tools/v9k/ym1's port log. The datasheet
(p. 74): in P1 the side not specified as the destination must be write-protected by WM (R#46 layer A, R#47 layer
B). If the chip writes the other layer at the destination's offsets whatever the value, which source pixels does
each copy read after such a write? Pixel states: 0 unknown, 1 data (CPU-written, or copied from data), 2 shadowed.
Model-agnostic about the value written. Usage: shadow.py LOG"""
import sys
import numpy as np

H = 2048
lay = np.zeros((2, H, 256), np.uint8)     # [layer, line, column]

def report(t, r, tag):
    pass

def main():
    reg = [0] * 64
    wa = 0
    out = []
    for ln in open(sys.argv[1]):
        p = ln.split()
        if p[0] == 'R':
            r, v = int(p[2]), int(p[3], 16)
            reg[r] = v
            if r <= 2:
                wa = reg[0] | reg[1] << 8 | (reg[2] & 7) << 16
            if r != 52:
                continue
            t = float(p[1])
            w = lambda j: reg[j] | reg[j + 1] << 8
            sx, sy, dx, dy, nx, ny = w(32), w(34), w(36), w(38), w(40) or 2048, w(42) or 4096
            wm, op = w(46), v >> 4
            if op not in (2, 4):
                continue
            dl, dc = (dx >> 9) & 1, dx & 255
            rows = range(ny)
            for j in rows:
                yd = (dy + j) % H
                if op == 4:
                    sl, sc = (sx >> 9) & 1, sx & 255
                    src = lay[sl, (sy + j) % H, sc:sc + nx].copy()
                    if tag_on(t):
                        dmg = int((src == 2).sum())
                        acc.setdefault((t, sx, sy, dx, dy, nx, ny), [0, 0, []])
                        a = acc[(t, sx, sy, dx, dy, nx, ny)]
                        a[0] += dmg; a[1] += src.size
                        a[2].append(src == 2)
                    lay[dl, yd, dc:dc + nx] = src[:256 - dc]
                else:
                    lay[dl, yd, dc:dc + nx] = 1
                if (dl == 0 and (wm >> 8)) or (dl == 1 and (wm & 0xFF)):
                    lay[1 - dl, yd, dc:dc + nx] = 2
        elif p[0] == 'D':
            n = len(p[2]) // 2
            for a in (wa, wa + n - 1):
                pass
            a0 = wa & 0x3FFFF
            L = (wa >> 18) & 1
            flat = lay[L].reshape(-1)
            i0 = a0 * 2
            i1 = min(i0 + n * 2, flat.size)
            flat[i0:i1] = 1
            wa += n

acc = {}
def tag_on(t):
    return 34.0 < t < 38.5 or 44.5 < t < 52.0

main()
for k, (d, s, m) in sorted(acc.items()):
    t, sx, sy, dx, dy, nx, ny = k
    m = np.array(m)
    cols = np.where(m.any(axis=0))[0]
    span = f'source columns {cols.min()}-{cols.max()} shadowed' if cols.size else 'clean'
    if nx * ny >= 232 * 56 or (ny >= 96 and nx >= 104):
        print(f'{t:.4f} S({sx},{sy}) D({dx},{dy}) N({nx},{ny}): {100 * d / s:5.1f}% of the source read shadowed; {span}')
