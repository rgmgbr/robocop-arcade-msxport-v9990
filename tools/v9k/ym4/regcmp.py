#!/usr/bin/env python3
"""tools/v9k/ym4/regcmp.py (YM4, 2026-12-05): the port's bank-0 FM writes (tools/v9k/ym4/h4io.tcl's log of C4h/C5h)
against the arcade's YM3812 writes (tools/mamesound.lua's sound.txt, its 'opl' lines) over one tune each: every value
the port writes to 20h-35h, 40h-55h, 60h-75h, 80h-95h and C0h-C8h that the arcade never writes in its tune, once the
port's documented changes are taken out (a TL 10 steps higher = op_lvl, a TL of 3Fh = a key off's silence or the fade,
C0h's outputs A and B = 30h); then the shortest gaps between the port's FM accesses (openMSX's R800 timing).
Usage: regcmp.py SOUND.TXT A0 A1 IO.LOG P0 P1   (each tune's window in seconds)"""
import sys
from collections import Counter

snd, a0, a1, io, p0, p1 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4], float(sys.argv[5]), float(sys.argv[6])
arc, sel = {}, 0
for line in open(snd):
    p = line.split()
    if len(p) < 5 or p[2] != "opl":
        continue
    t, off, v = float(p[0]), int(p[3]), int(p[4], 16)
    if off == 0:
        sel = v
    elif a0 <= t < a1:
        arc.setdefault(sel, set()).add(v)
port, sel, acc = Counter(), 0, []
for line in open(io):
    t, pt, v = line.split()
    t, pt, v = float(t), int(pt, 16) & 0xFF, int(v, 16)
    if pt in (0xC4, 0xC5, 0xC6, 0xC7):
        acc.append((t, pt))
    if pt == 0xC4:
        sel = v
    elif pt == 0xC5 and p0 <= t < p1:
        port[(sel, v)] += 1
def explained(r, v):
    a = arc.get(r, set())
    if 0xC0 <= r <= 0xC8:
        return (v & 0xF0) == 0x30 and any((x & 0x0F) == (v & 0x0F) for x in a)
    if 0x40 <= r <= 0x55:
        tl, ksl = v & 0x3F, v & 0xC0
        return v in a or tl == 0x3F or any((x & 0xC0) == ksl and min(0x3F, (x & 0x3F) + 10) == tl for x in a) \
            or any((x & 0xC0) == ksl and (x & 0x3F) < tl for x in a)  # the fade's steps (TL + 2n)
    return v in a
cls = {"20h": (0x20, 0x35), "40h": (0x40, 0x55), "60h": (0x60, 0x75), "80h": (0x80, 0x95), "C0h": (0xC0, 0xC8)}
for name, (lo, hi) in cls.items():
    tot = sum(n for (r, v), n in port.items() if lo <= r <= hi)
    bad = sorted((r, v, n) for (r, v), n in port.items() if lo <= r <= hi and not explained(r, v))
    print("  %s: %d writes, %d not the arcade's: %s" % (name, tot, len(bad), " ".join("%02X=%02X(%d)" % b for b in bad[:12])))
fb = Counter((r, v & 0x0F) for (r, v), n in port.items() if 0xC0 <= r <= 0xC8)
print("  C0h (FB<<1|CNT) by channel, the port's:", " ".join("ch%d:%X" % (r - 0xC0, v) for (r, v) in sorted(fb)))
print("  C0h by channel, the arcade's:", " ".join("ch%d:%s" % (r - 0xC0, ",".join("%X" % (x & 0x0F) for x in sorted(arc.get(r, ())))) for r in range(0xC0, 0xC9)))
g = [(acc[i + 1][0] - acc[i][0]) * 1e6 for i in range(len(acc) - 1)]
sd = [(acc[i + 1][0] - acc[i][0]) * 1e6 for i in range(len(acc) - 1) if acc[i][1] in (0xC4, 0xC6)]
ds = [(acc[i + 1][0] - acc[i][0]) * 1e6 for i in range(len(acc) - 1) if acc[i][1] in (0xC5, 0xC7)]
print("  the port's FM accesses: %d; the shortest gap %.2f us; select->data %.2f us; data->next %.2f us" % (len(acc), min(g), min(sd), min(ds)))
