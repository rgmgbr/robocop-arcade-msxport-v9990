#!/usr/bin/env python3
"""tools/v9k/m2i/m2i_flash.py (m2i, 2026-12-13): what the arcade shows for an object while its hit flash (+$2B) is set,
from a MAME run's raw.txt (the objects after each logic tick) and v9k_sprites.txt (the MXC06 list that tick built).

    m2i_flash.py RUN [RUN...]        (RUN: build/v9k/mame2/m2n, .../m2q)

Each MXC06 entry is given to the object whose anchor (cam + $FF - x, cam + $FF - y; obj_draw $7ABA) is nearest
(|dx|, |dy| < 112). Printed by type: the ticks with +$2B set, the palettes of its entries on those ticks and on the
others, and each flash's ticks (first tick, length) with the palettes then.
"""
import collections
import sys


def s16(v):
    return v - 0x10000 if v & 0x8000 else v


def objs_of(line):
    out = []
    for p in line.split("|"):
        p = p.strip()
        if not p.startswith("O "):
            continue
        for e in p[2:].split():
            slot, hx = e.split(":")
            b = bytes.fromhex(hx)
            out.append({"slot": int(slot), "type": b[0], "var": b[1], "x": s16(b[2] << 8 | b[3]),
                        "y": s16(b[6] << 8 | b[7]), "frame": b[0x12], "pal": b[0x13], "flash": b[0x2B],
                        "dying": b[0x16]})
    return out


def run(d):
    objs = {}
    for line in open(d + "/raw.txt"):
        if line.startswith("T "):
            objs[int(line.split()[1])] = objs_of(line)
    by = collections.defaultdict(lambda: {"fl": collections.Counter(), "no": collections.Counter(), "ticks": []})
    for line in open(d + "/v9k_sprites.txt"):
        if not line.startswith("T "):
            continue
        f = line.split()
        t, cx, cy = int(f[1]), int(f[2]), int(f[3])
        os_ = objs.get(t, [])
        pals = collections.defaultdict(collections.Counter)
        for e in f[4:]:
            w0, w2, codes = e.split(":")
            w0, w2 = int(w0, 16), int(w2, 16)
            sx, sy, pal = w2 & 0x1FF, w0 & 0x1FF, w2 >> 12
            best = None
            for o in os_:
                ax, ay = (cx + 0xFF - o["x"]) & 0x1FF, (cy + 0xFF - o["y"]) & 0x1FF
                dx, dy = (sx - ax + 256) % 512 - 256, (sy - ay + 256) % 512 - 256
                if abs(dx) < 112 and abs(dy) < 112 and (best is None or abs(dx) + abs(dy) < best[0]):
                    best = (abs(dx) + abs(dy), o["slot"])
            if best:
                pals[best[1]][pal] += len(codes.split(","))
        for o in os_:
            k = by[o["type"]]
            k["fl" if o["flash"] else "no"].update(pals.get(o["slot"], {}))
            if o["flash"]:
                k["ticks"].append((t, o["slot"], o["flash"], dict(pals.get(o["slot"], {}))))
    print(f"== {d}")
    for typ in sorted(by):
        k = by[typ]
        if not k["ticks"]:
            continue
        print(f"type {typ:02X}: flash ticks {len(k['ticks'])}; palettes while flashing {dict(k['fl'])}; "
              f"otherwise {dict(k['no'])}")
        runs, last = [], None
        for t, slot, fl, p in k["ticks"]:
            if last and last[1] == slot and t == last[0] + 1:
                runs[-1][1] += 1
                runs[-1][2].append((fl, p))
            else:
                runs.append([t, 1, [(fl, p)], slot])
            last = (t, slot)
        for t0, n, ps, slot in runs[:40]:
            print(f"   tick {t0} slot {slot} x{n}: " + "  ".join(f"+2B={fl} {p}" for fl, p in ps))
        if len(runs) > 40:
            print(f"   ... {len(runs) - 40} more")


if __name__ == "__main__":
    for d in sys.argv[1:]:
        run(d)
