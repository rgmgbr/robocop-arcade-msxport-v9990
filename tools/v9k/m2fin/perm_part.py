#!/usr/bin/env python3
"""m2fin: the van's fight's part that the player cannot clear, on a passenger's way: RoboCop's room and his shots' room
(FAR24's g2c_crob and the larger of g2c_cs0/cs1, from his feet's line), the van's own pictures as drawn (class-0 objects
other than RoboCop, his shots and the enemy bullets) and one passenger's way (g2c_pdoor, from his door 24 lines above the
ground under RoboCop). For the pictures from tick T0 with RoboCop on the ground (his lowest line the course's commonest):
the most on any line."""
import sys, collections
def words(h):
    return [int(h[i + 2:i + 4] + h[i:i + 2], 16) for i in range(0, len(h), 4)]
def table(pieces):
    out = {}; c = 0; pts = sorted(pieces)
    for i, (d, ch) in enumerate(pts):
        c += ch
        nxt = pts[i + 1][0] if i + 1 < len(pts) else d
        for k in range(d, nxt):
            out[k] = c
    return out
crob = table([(-169, 1), (-153, 2), (-90, 1), (-32, 1), (-20, -2), (-12, -1), (11, -2)])
cs0 = table([(-401, 3), (-95, 1), (-25, -4)])
cs1 = table([(-401, 4), (-25, -2), (17, -2)])
pdoor = table([(-74, 2), (-46, 1), (9, -1), (25, -1), (35, -1)])
path, t0 = sys.argv[1], int(sys.argv[2])
pics = []
for line in open(path):
    if not line.startswith("P "):
        continue
    f = line.split("|"); tick = int(f[0].split()[2])
    if tick < t0:
        continue
    objt = words(f[2].strip()); obji = words(f[3].strip())
    ys = [int(x) for x in f[5].split(",") if x.strip() != ""]
    van = [0] * 256; feet = None
    for k, w in enumerate(objt):
        if w >> 8 != 0:
            continue
        oid = obji[k] if k < len(obji) else 0
        e0 = w & 255; e1 = (objt[k + 1] & 255) if k + 1 < len(objt) else len(ys)
        if oid == 0xE0E0:
            tops = [(ys[e] + 1) & 255 for e in range(e0, e1)]
            tops = [t for t in tops if t < 240]
            if tops:
                feet = max(tops) + 15
            continue
        if 0xE0C8 <= oid < 0xE0E0 or 0xE480 <= oid < 0xE5C0:
            continue
        for e in range(e0, e1):
            top = (ys[e] + 1) & 255
            for d in range(16):
                van[(top + d) & 255] += 1
    if feet is not None:
        pics.append((tick, feet, van))
mode = collections.Counter(p[1] for p in pics).most_common(1)[0][0]
best = (0,)
for tick, feet, van in pics:
    if feet != mode:
        continue
    door = feet - 24
    for ln in range(212):
        r = crob.get(ln - feet, 0) + max(cs0.get(ln - feet, 0), cs1.get(ln - feet, 0))
        tot = r + van[ln] + pdoor.get(ln - door, 0)
        if tot > best[0]:
            best = (tot, tick, ln, r, van[ln], pdoor.get(ln - door, 0))
print("%s: %d pictures from %d, %d with RoboCop's lowest line at %d; the most: %d (tick %d, line %d: RoboCop and his shots' room %d, the van's own %d, the passenger %d)" % (
    path.split("/")[-2], len(pics), t0, sum(1 for p in pics if p[1] == mode), mode, *best))
