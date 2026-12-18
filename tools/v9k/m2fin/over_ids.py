#!/usr/bin/env python3
"""m2fin: for the pictures with a line over 16 in a course's k4m_pics.txt, the entries on the worst line by owner,
class-0 owners named by their OBJI id (RoboCop E0E0h, shots E0C8h-E0DFh, bullets E480h-E5BFh)."""
import sys, collections

def words(h):
    return [int(h[i + 2:i + 4] + h[i:i + 2], 16) for i in range(0, len(h), 4)]

def name(c, t, oid):
    if c == 1:
        return "$%02X" % t
    if c == 2:
        return "prop"
    if oid == 0xE0E0:
        return "robo"
    if 0xE0C8 <= oid < 0xE0E0:
        return "shot%d" % ((oid - 0xE0C8) // 8)
    if 0xE480 <= oid < 0xE5C0:
        return ("gren%d" if 16 <= t <= 19 else "bul%d") % ((oid - 0xE480) // 16)
    return "c0@%04X" % oid

def main():
    path = sys.argv[1]
    t0 = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    t1 = int(sys.argv[3]) if len(sys.argv) > 3 else 10 ** 9
    allp = len(sys.argv) > 4
    for line in open(path):
        if not line.startswith("P "):
            continue
        f = line.split("|")
        head = f[0].split()
        tick = int(head[2])
        if tick < t0 or tick > t1:
            continue
        lc = bytes.fromhex(f[1].strip())
        objt = words(f[2].strip())
        obji = words(f[3].strip())
        ty = [int(x) for x in f[4].split(",") if x.strip() != ""]
        ys = [int(x) for x in f[5].split(",") if x.strip() != ""]
        m = max(lc) if lc else 0
        if m <= 16 and not allp:
            continue
        ln = lc.index(m)
        cnt = collections.Counter()
        for e, y in enumerate(ys):
            top = (y + 1) & 255
            if not (top <= ln <= top + 15 or (top > 240 and ln <= (top + 15) - 256)):
                continue
            k = None
            for i, w in enumerate(objt):
                if (w & 255) <= e:
                    k = i
            if k is None:
                cnt["HUD"] += 1
                continue
            c = objt[k] >> 8
            t = ty[k] if k < len(ty) else 255
            oid = obji[k] if k < len(obji) else 0
            cnt[name(c, t, oid)] += 1
        print("tick %d max %d line %d: %s" % (tick, m, ln, ", ".join("%s %d" % kv for kv in sorted(cnt.items()))))

main()
