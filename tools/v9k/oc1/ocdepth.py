#!/usr/bin/env python3
"""ocdepth.py: who is drawn before whom on map 6 (section b of step oc1's survey; 2026-12-23), after om1's omdepth.py.

    ocdepth.py OUT.json RUN [RUN ...]

jyproof.py proves that the sprite list, drawn in its order (the later entry in front), gives MAME's pictures back; so the order is
read here in every logic tick, not only in the snapshots. A pair counts in a tick when opaque pixels of the two lie on one place of
the arcade's picture (lines 8-247). Prints:
1. every pair of kinds: the ticks and the most pixels with the first in front of the second, and the ticks the other way;
2. for each thing of THINGS (the lifts, the beams, the spikes, the bars, the turrets, both robots): whoever is behind it and before it,
   the ticks and the pixels, and the 16 x 16 cells of it that would have to be drawn again over a sprite (its covers) if it lay in
   the front layer: how many a tick, how many on one line;
3. the slots of those alive with the robots (list 1: the later slot is in front), and the ticks with anybody but shots, turrets and
   explosions on the picture in the fight."""
import collections
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from occom import BOSSES, J, L, name_of  # noqa: E402

THINGS = ("lift", "laser $18", "spike $17", "bar $11", "turret $1F", "robot $1C", "boss $2A", "ED-209 $2C")

PEN = {}


def mask(code, fx, fy):
    k = (code, fx, fy)
    if k not in PEN:
        PEN[k] = J.V.cell_pens(J.cells(), code, fx, fy) > 0
    return PEN[k]


def kind(ow, tr, projs):
    nm, t = name_of(ow, tr)
    if nm == "bullet":
        return "projectile %d" % projs.get(int(ow[1:]), 0)
    if t is not None and tr["objs"][int(ow[1:])]["dying"] and t != 0x0E:
        return nm + ", dying"
    return nm


def ticks_of(run):
    for t, (cx, cy, ent) in run.ticks.items():
        tr = run.trace.get(t)
        if tr is None or t not in run.own or t < 1:
            continue
        projs = {int(p[0]): int(p[1]) for p in tr["projs"]}
        yield t, tr, projs, ent, J.spr_cells(ent, run.own[t][1])


def main(argv):
    if len(argv) < 3:
        sys.exit(__doc__)
    pairs = collections.defaultdict(lambda: [0, 0, None, 0])
    cover = collections.defaultdict(collections.Counter)            # thing -> covers a tick (all that it hides)
    cover_line = collections.defaultdict(collections.Counter)
    slots, fight, total = collections.Counter(), collections.Counter(), 0
    for name in argv[2:]:
        run = J.Run(name)
        for t, tr, projs, ent, lst in ticks_of(run):
            total += 1
            ks = {}
            who = np.zeros((J.ROWS, 256), np.int64)                 # a bit a kind drawn there so far
            hit = collections.Counter()
            cov = collections.defaultdict(set)
            for code, pal, fx, fy, x, y, i, ow in lst:
                ry = y - J.VIS0
                a0, a1, b0, b1 = max(0, ry), min(J.ROWS, ry + 16), max(0, x), min(256, x + 16)
                if a0 >= a1 or b0 >= b1:
                    continue
                k = kind(ow, tr, projs)
                b = ks.setdefault(k, len(ks))
                m = mask(code, fx, fy)[a0 - ry:a1 - ry, b0 - x:b1 - x]
                w = who[a0:a1, b0:b1]
                under = w[m]
                got = int(np.bitwise_or.reduce(under)) if under.size else 0
                got &= ~(1 << b)
                if got:
                    for k2, b2 in ks.items():
                        if got >> b2 & 1:
                            hit[k, k2] += int((under >> b2 & 1).sum())
                            if k in THINGS:
                                cov[k].add((x, y))
                w[m] |= 1 << b
            for (a, b), n in hit.items():
                r = pairs[a, b]
                r[0] += 1
                r[3] += n
                if n > r[1]:
                    r[1], r[2] = n, (name, t)
            for k, cs in cov.items():
                cover[k][len(cs)] += 1
                cover_line[k][max(sum(1 for _, y in cs if y <= ln < y + 16) for ln in {y for _, y in cs})] += 1
            b = {s: o for s, o in tr["objs"].items() if o["type"] in BOSSES}
            if b:
                fight["ticks with a robot"] += 1
                for k in ks:
                    fight["on the picture: " + k] += 1
                for s, o in tr["objs"].items():
                    if s not in b and o["type"] in (1, 0x0F, 0x1C, 0x1D, 0x1F, 0x2B):
                        for s2, o2 in b.items():
                            slots[J.TYPES[o["type"]], "later slot than" if s > s2 else "earlier slot than", J.TYPES[o2["type"]]] += 1
    print(f"ocdepth: {total} ticks of {len(argv) - 2} runs")
    print("in front | behind | ticks | most pixels in one | there | mean pixels | ticks the other way")
    for (a, b), r in sorted(pairs.items()):
        print(f"{a} | {b} | {r[0]} | {r[1]} | {r[2][0]} {r[2][1]} | {r[3] / r[0]:.0f} | {pairs[b, a][0] if (b, a) in pairs else 0}")
    for thing in THINGS:
        hid = sorted(((b, r) for (a, b), r in pairs.items() if a == thing), key=lambda q: -q[1][0])
        over = sorted(((a, r) for (a, b), r in pairs.items() if b == thing), key=lambda q: -q[1][0])
        print(f"\n{thing} hides: " + (", ".join(f"{b} {r[0]} ticks (mean {r[3] / r[0]:.0f} px, most {r[1]})" for b, r in hid) or "nobody"))
        print(f"{thing} is hidden by: " + (", ".join(f"{a} {r[0]} ({r[3] / r[0]:.0f}, {r[1]})" for a, r in over) or "nobody"))
        c = cover[thing]
        if c:
            n = sum(c.values())
            print(f"   its cells to draw again over them: {n} ticks, mean {sum(k * v for k, v in c.items()) / n:.1f}, most {max(c)}; on one line at the most "
                  + ", ".join(f"{k}: {v}" for k, v in sorted(cover_line[thing].items())))
    print("\nin the fight, ticks: " + ", ".join(f"{k} {n}" for k, n in fight.most_common()))
    print("alive with the robots, ticks by slot: " + ", ".join(f"{a} {b} {c} {n}" for (a, b, c), n in sorted(slots.items())))
    json.dump({"pairs": {f"{a} > {b}": r for (a, b), r in pairs.items()}, "covers": {k: dict(c) for k, c in cover.items()}, "fight": dict(fight)},
              open(argv[1], "w"), indent=0)


if __name__ == "__main__":
    main(sys.argv)
