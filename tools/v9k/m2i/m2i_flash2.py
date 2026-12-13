#!/usr/bin/env python3
"""tools/v9k/m2i/m2i_flash2.py (m2i): one object's MXC06 entries around a tick (m2i_flash.py's association), to see
its palette before, during and after a hit flash.   m2i_flash2.py RUN SLOT TICK [SPAN]"""
import sys
sys.path.insert(0, __import__("os").path.dirname(__file__))
from m2i_flash import objs_of  # noqa: E402

d, slot, t0 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
span = int(sys.argv[4]) if len(sys.argv) > 4 else 2
objs = {}
for line in open(d + "/raw.txt"):
    if line.startswith("T "):
        t = int(line.split()[1])
        if t0 - span <= t <= t0 + span:
            objs[t] = objs_of(line)
for line in open(d + "/v9k_sprites.txt"):
    f = line.split()
    if not line.startswith("T ") or not t0 - span <= int(f[1]) <= t0 + span:
        continue
    t, cx, cy = int(f[1]), int(f[2]), int(f[3])
    os_ = objs[t]
    me = [o for o in os_ if o["slot"] == slot]
    if not me:
        print(t, "no object in slot", slot)
        continue
    o = me[0]
    out = []
    for e in f[4:]:
        w0, w2, codes = e.split(":")
        w0, w2 = int(w0, 16), int(w2, 16)
        sx, sy = w2 & 0x1FF, w0 & 0x1FF
        best = None
        for p in os_:
            ax, ay = (cx + 0xFF - p["x"]) & 0x1FF, (cy + 0xFF - p["y"]) & 0x1FF
            dx, dy = (sx - ax + 256) % 512 - 256, (sy - ay + 256) % 512 - 256
            if abs(dx) < 112 and abs(dy) < 112 and (best is None or abs(dx) + abs(dy) < best[0]):
                best = (abs(dx) + abs(dy), p["slot"], dx, dy)
        if best and best[1] == slot:
            out.append(f"p{w2 >> 12}({best[2]},{best[3]}){'F' if w0 & 0x1000 else ''}:{codes}")
    print(f"T {t} type {o['type']:02X} v{o['var']} x {o['x']} y {o['y']} fr {o['frame']} pal {o['pal']} "
          f"2B {o['flash']} dying {o['dying']}: " + " ".join(out))
