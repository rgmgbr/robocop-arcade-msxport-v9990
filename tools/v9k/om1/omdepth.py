#!/usr/bin/env python3
"""omdepth.py: who is drawn before whom on map 5 (section b of step om1's survey; 2026-12-22).

    omdepth.py OUT.json RUN [RUN ...]

jyproof.py proves that the sprite list, drawn in its order (the later entry in front), gives MAME's pictures back; so the order is
read here in every logic tick, not only in the snapshots. A pair counts in a tick when opaque pixels of the two lie on one place of
the arcade's picture (lines 8-247). Prints:
1. every pair of kinds: the ticks and the most pixels with the first in front of the second, and the ticks the other way;
2. the flights: whoever is behind one, by kind, in how many ticks, and the flight's 16 x 16 cells to draw again over them (covers): how
   many a tick and how many on one line;
3. the boss: whoever is behind it and before it, with the slots (list 1: the later slot is in front), and what a boss drawn behind
   every sprite would show wrong: the pixels a tick; the same for the spikes, the scenery and the turrets."""
import collections
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from omcom import BOSS, J, name_of  # noqa: E402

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
    pairs = collections.defaultdict(lambda: [0, 0, None])
    cover = collections.defaultdict(collections.Counter)            # flight -> covers a tick
    cover_line = collections.Counter()
    behind = collections.defaultdict(collections.Counter)
    wrong = collections.defaultdict(lambda: collections.defaultdict(list))
    slots = collections.Counter()
    total = 0
    for name in argv[2:]:
        run = J.Run(name)
        for t, tr, projs, ent, lst in ticks_of(run):
            total += 1
            ks = {}
            who = np.zeros((J.ROWS, 256), np.int64)                 # a bit a kind drawn there so far
            hit = collections.Counter()
            fl = collections.defaultdict(set)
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
                            if k == "flight $0A":
                                fl[tr["objs"][int(ow[1:])]["x"]].add((x, y))
                w[m] |= 1 << b
            for (a, b), n in hit.items():
                r = pairs[a, b]
                r[0] += 1
                if n > r[1]:
                    r[1], r[2] = n, (name, t)
                if a == "flight $0A":
                    behind[b][name] += 1
                for thing in ("boss $2D", "spike $17", "scenery $1B", "turret $1F", "robot $1C"):
                    if a == thing:
                        wrong[thing][b].append(n)
            for x, cs in fl.items():
                cover[x][len(cs)] += 1
                rows = collections.Counter(y for _, y in cs)
                cover_line[max(sum(1 for _, y in cs if y <= ln < y + 16) for ln in {y for _, y in cs})] += 1
            b = [s for s, o in tr["objs"].items() if o["type"] == BOSS]
            if b:
                for s, o in tr["objs"].items():
                    if o["type"] in (1, 2, 8, 0x1C, 0x1D, 0x0E, 0x0F, 0x2B) and s != b[0]:
                        slots[J.TYPES[o["type"]], "later slot" if s > b[0] else "earlier slot"] += 1
    print(f"omdepth: {total} ticks of {len(argv) - 2} runs")
    print("in front | behind | ticks | most pixels in one | there | ticks the other way")
    for (a, b), r in sorted(pairs.items()):
        print(f"{a} | {b} | {r[0]} | {r[1]} | {r[2][0]} {r[2][1]} | {pairs[b, a][0] if (b, a) in pairs else 0}")
    print("\nbehind the flights, ticks by kind: " + ", ".join(f"{k} {sum(c.values())}" for k, c in sorted(behind.items(), key=lambda q: -sum(q[1].values()))))
    for x, c in sorted(cover.items()):
        n = sum(c.values())
        print(f"flight at x {x}: covers in {n} ticks: mean {sum(k * v for k, v in c.items()) / n:.1f}, most {max(c)}; {dict(sorted(c.items()))}")
    print("covers on the worst line of a tick: " + ", ".join(f"{k}: {v}" for k, v in sorted(cover_line.items())))
    for thing, d in wrong.items():
        print(f"behind the {thing}: " + ", ".join(f"{k} {len(v)} ticks (mean {np.mean(v):.0f} px, most {max(v)})" for k, v in sorted(d.items(), key=lambda q: -len(q[1]))))
    print("objects alive with the boss, ticks by slot: " + ", ".join(f"{a} {b} {n}" for (a, b), n in sorted(slots.items())))
    json.dump({f"{a} > {b}": r for (a, b), r in pairs.items()}, open(argv[1], "w"), indent=0)


if __name__ == "__main__":
    main(sys.argv)
