#!/usr/bin/env python3
"""jybelt.py: the conveyor and the junk slab's answer to his punch, from the traces of map 4's runs (step jy1).

    python jybelt.py [run ...]        (default j4n j4q j4h j4s j4p) -> $JY_OUT/belt.txt and the screen

- The belt: the map's ground cells $8C (tools/ground.py's probe) and who moves on them. RoboCop: his step in x by the
  joystick, on the belt and on the other floors, in state 0 with no change of y. The objects on it: their step less
  their own speed (+$A).
- The slab ($12): every change of its speeds that is not a fall's, with his place, his punch and the score's step.
  j4p (tools/mamewalk_map4.lua's slab) is the run in which he punches it.
"""
import re
import sys
from collections import Counter

import jycom as J

sys.path[:0] = [str(J.REPO / "tools")]
import ground as G  # noqa: E402


def belt():
    """{y: (first x, last x)} of the $8C cells, and the count of $8D ones."""
    p, rows, left = J.prog(), {}, 0
    x0, y0, w, h = G.front_box(p, J.STAGE)
    for y in range(256 * y0, 256 * (y0 + h), 16):
        for x in range(256 * x0, 256 * (x0 + w), 16):
            v = G.probe(p, J.STAGE, x, y)
            if v == 0x8C:
                a, b = rows.get(y, (x, x))
                rows[y] = (min(a, x), max(b, x + 15))
            left += v == 0x8D
    return rows, left


def ticks(run):
    for ln in open(J.RUNS / run / "trace.txt"):
        if not ln.startswith("T "):
            continue
        r = re.search(r" k (\S+) j (\S+) (\S+) \| cam .*?\| R (-?\d+) (-?\d+) st (\d+)", ln)
        objs = {}
        for e in re.search(r"\| O (.*?) \| P", ln)[1].split(";"):
            f = e.split()
            if f:
                objs[int(f[0])] = (int(f[1], 16), int(f[2]), int(f[3]), int(f[4]), float(f[-2]), float(f[-1]))
        yield (int(ln.split()[1]), int(r[2], 16), int(r[4]), int(r[5]), int(r[6]), int(re.search(r" pt (\d+)", ln)[1]),
               objs)


def main():
    runs = sys.argv[1:] or ["j4n", "j4q", "j4h", "j4s", "j4p"]
    out = []
    rows, left = belt()
    out.append(f"the belt's cells ($8C): {rows}; cells $8D: {left}")
    on_belt = lambda x, y: any(a <= x <= b and y in (r - 1, r) for r, (a, b) in rows.items())  # noqa: E731
    for run in runs:
        his, other, theirs, slab, prev = Counter(), Counter(), Counter(), [], None
        for t, j, x, y, st, pt, objs in ticks(run):
            if prev and prev[0] == t - 1:
                _, _, px, py, pst, ppt, pobjs = prev
                if st == 0 and pst == 0 and y == py:
                    way = "right" if j & 8 else "left" if j & 4 else "none"
                    (his if on_belt(px, py) else other)[(way, x - px)] += 1
                for s, (ty, v, ox, oy, vx, vy) in objs.items():
                    p = pobjs.get(s)
                    if not p or p[:2] != (ty, v):
                        continue
                    if oy == p[3] and on_belt(p[2], p[3]) and vx == p[4]:
                        theirs[(f"${ty:02X}", ox - p[2] - vx)] += 1
                    if ty == 0x12 and p[5] - vy > 1:
                        slab.append((t, (ox, oy), vx, (p[5], vy), (x, y), pt - ppt))
            prev = (t, j, x, y, st, pt, objs)
        out.append(f"{run}: his steps on the belt {dict(his.most_common(6))}; elsewhere {dict(other.most_common(6))}")
        out.append(f"{run}: objects on the belt, their step less their speed {dict(theirs.most_common(6))}")
        for t, o, vx, vy, r, pts in slab:
            near = " (within his fist's reach)" if abs(o[0] - r[0]) < 48 and abs(o[1] - r[1]) < 64 else ""
            out.append(f"{run}: tick {t}: the slab at {o}, x speed {vx}, y speed {vy[0]} to {vy[1]}; he at {r}; "
                       f"the score +{pts}{near}")
    (J.OUT / "belt.txt").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
