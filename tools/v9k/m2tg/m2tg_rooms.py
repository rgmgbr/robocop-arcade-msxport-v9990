#!/usr/bin/env python3
"""tools/v9k/m2tg/m2tg_rooms.py (m2tg, 2026-12-14): map 2's measured rooms by window line from k4m_pics.txt (the
pictures of courses): the HUD's entries (before the first object), and the van's parts (class 0 objects outside
RoboCop's, his shots' and the bullets' blocks) from a tick on.

    m2tg_rooms.py FROM_TICK COURSE [COURSE ...]

Prints the most a line of each, over every picture (the HUD) and over the pictures from FROM_TICK (the van), as runs
"line0-line1:n", and the class 0 ids seen from FROM_TICK with their most entries a picture."""
import collections
import sys

def words(h):
    return [int(h[i + 2:i + 4] + h[i:i + 2], 16) for i in range(0, len(h), 4)]

def runs(v):
    out, a = [], 0
    for i in range(1, len(v) + 1):
        if i == len(v) or v[i] != v[a]:
            if v[a]:
                out.append(f"{a}-{i - 1}:{v[a]}")
            a = i
    return " ".join(out)

def main():
    t0 = int(sys.argv[1])
    hud, van = [0] * 212, [0] * 212
    ids = collections.Counter()
    for d in sys.argv[2:]:
        for line in open(d + "/k4m_pics.txt"):
            if not line.startswith("P "):
                continue
            f = line.split("|")
            tick = int(f[0].split()[2])
            objt, obji = words(f[1 + 1].strip()), words(f[3].strip())
            ys = [int(x) for x in f[5].split(",") if x.strip()]
            first = (objt[0] & 255) if objt else len(ys)
            c = [0] * 256
            for y in ys[:first]:
                for k in range(1, 17):
                    c[(y + k) & 255] += 1
            for i in range(212):
                hud[i] = max(hud[i], c[i])
            if tick < t0:
                continue
            c = [0] * 256
            for k, w in enumerate(objt):
                cls, e0 = w >> 8, w & 255
                e1 = (objt[k + 1] & 255) if k + 1 < len(objt) else len(ys)
                oid = obji[k] if k < len(obji) else 0
                if cls != 0 or 0xE0C0 <= oid < 0xE0F0 or 0xE480 <= oid < 0xE5C0:
                    continue
                ids[oid] = max(ids[oid], e1 - e0)
                for y in ys[e0:e1]:
                    for j in range(1, 17):
                        c[(y + j) & 255] += 1
            for i in range(212):
                van[i] = max(van[i], c[i])
    print("HUD:", runs(hud))
    print(f"van (from tick {t0}):", runs(van))
    print("class 0 ids:", " ".join(f"{i:04X}:{n}" for i, n in sorted(ids.items())))

if __name__ == "__main__":
    main()
