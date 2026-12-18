#!/usr/bin/env python3
"""m2fin: in a course's k4m_pics.txt from tick T0 on, the van's own pictures (class-0 objects other than RoboCop,
his shots and the enemy bullets) by line: the most on any line, and the most on lines L0 and below."""
import sys, collections
def words(h):
    return [int(h[i + 2:i + 4] + h[i:i + 2], 16) for i in range(0, len(h), 4)]
path, t0 = sys.argv[1], int(sys.argv[2])
l0 = int(sys.argv[3]) if len(sys.argv) > 3 else 100
best = (0, 0, 0, ""); bestl = (0, 0, 0, ""); ids = collections.Counter(); n = 0
for line in open(path):
    if not line.startswith("P "):
        continue
    f = line.split("|"); head = f[0].split(); tick = int(head[2])
    if tick < t0:
        continue
    n += 1
    objt = words(f[2].strip()); obji = words(f[3].strip())
    ys = [int(x) for x in f[5].split(",") if x.strip() != ""]
    cnt = [0] * 256; who = [collections.Counter() for _ in range(256)]
    for k, w in enumerate(objt):
        c = w >> 8
        if c != 0:
            continue
        oid = obji[k] if k < len(obji) else 0
        if oid == 0xE0E0 or 0xE0C8 <= oid < 0xE0E0 or 0xE480 <= oid < 0xE5C0:
            continue
        e0 = w & 255; e1 = (objt[k + 1] & 255) if k + 1 < len(objt) else len(ys)
        for e in range(e0, e1):
            top = (ys[e] + 1) & 255
            for d in range(16):
                ln = (top + d) & 255
                cnt[ln] += 1; who[ln]["%04X" % oid] += 1
        ids["%04X" % oid] += 1
    m = max(cnt); ml = max(cnt[l0:212]) if l0 < 212 else 0
    if m > best[0]:
        best = (m, tick, cnt.index(m), dict(who[cnt.index(m)]))
    if ml > bestl[0]:
        i = l0 + cnt[l0:212].index(ml)
        bestl = (ml, tick, i, dict(who[i]))
print("%s: %d pictures from %d; most %d (tick %d line %d %s); on lines %d-211 most %d (tick %d line %d %s); ids %s" % (
    path.split("/")[-2], n, t0, best[0], best[1], best[2], best[3], l0, bestl[0], bestl[1], bestl[2], bestl[3], dict(ids)))
