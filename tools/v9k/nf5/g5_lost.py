#!/usr/bin/env python3
"""g5_lost.py (nf5, 2026-12-19): who loses lines in round 5's pictures: what stands past the 16th sprite of a line, by its place in the table.

    g5_lost.py RUN ROM [--show N] [--only people|props|fire]
        RUN, ROM: as tools/v9k/nf4/n4chk.py's (tools/v9k/jy4/j4run.tcl's recording, the ROM's prefix)

The table's own order is n4chk.py's (checked there entry by entry): HUD, explosions, slabs, clamps, his shots, the bullets (or last, where a line
of theirs is over 16), his spark, RoboCop, grenades, the crowd by its slots, the car, the solids. A line of a piece counts as lost where 16
entries before it stand on it, whether it has pixels there or not.
Prints a row a kind: the pictures in which it loses a line, the lines lost in all, the most in one picture; then, with --show, the longest
stretches: pictures, the kind, its place, the lines lost."""
import collections
import sys
from pathlib import Path

import numpy as np

K = Path(__file__).resolve().parents[3]
for d in ("tools/v9k", "tools/v9k/jy4", "tools/v9k/nf3", "tools/v9k/nf4"):
    sys.path.insert(0, str(K / d))
import n4chk  # noqa: E402

PROPS = {"SOL", "MARK", "CAR", "BAR"}
FIRE = {"EBD", "EBF", "SPARK", "EB_", "FB", "FBF", "FBF2", "GR_", "SH_", "W1_", "W2", "W3", "$0E", "BLAST", "HELP"}


def group(k):
    return "props" if k in PROPS else "fire" if k in FIRE else "people"


class Lost(n4chk.Check):
    def table(self, p, objs, cam, blink):
        real, exp, cnt, first = super().table(p, objs, cam, blink)
        self.order[p.n] = (objs, exp, cnt.copy(), cam)
        return real, exp, cnt, first

    def run(self, span=None):
        self.order = {}
        return super().run(span)


def lost_of(objs, exp, cnt):
    """{object's index: lines lost}: exp in the table's order behind the HUD's"""
    tot = np.zeros(212, int)
    for q in exp:
        tot[max(0, q[1]):max(0, min(212, q[1] + 16))] += 1
    n = cnt - tot                                                  # the HUD's own
    out = collections.Counter()
    for q in exp:
        a, b = max(0, q[1]), max(0, min(212, q[1] + 16))
        k = int((n[a:b] >= 16).sum())
        if k:
            out[q[6]] += k
        n[a:b] += 1
    return out


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    opt = lambda k, d=None: argv[argv.index(k) + 1] if k in argv else d                                      # noqa: E731
    c = Lost(argv[1], argv[2])
    c.run()
    name = c.namer()
    by, tot, most, rows = collections.Counter(), collections.Counter(), collections.Counter(), collections.defaultdict(list)
    grp = collections.defaultdict(set)
    for n in sorted(c.order):
        objs, exp, cnt, cam = c.order[n]
        if cnt.max() <= 16:
            continue
        one = collections.Counter()
        for i, k in lost_of(objs, exp, cnt).items():
            w = name(objs[i])
            one[w] += k
            rows[(w, i if w == "SOL" else 0)].append((n, objs[i][1], objs[i][2], k))
            grp[group(w)].add(n)
        for w, k in one.items():
            by[w] += 1
            tot[w] += k
            most[w] = max(most[w], k)
    over = sum(1 for o in c.order.values() if o[2].max() > 16)
    print(f"{c.dir.name}: {c.gate()}")
    print(f"{c.dir.name}: {len(c.order)} pictures, {over} with a line over 16; lines lost by people in {len(grp['people'])}, by props in {len(grp['props'])}, by fire in "
          f"{len(grp['fire'])}; the table at most {max(k for *_, k in c.lines)} entries")
    if c.err:
        print("  WRONG:", dict(c.err))
    for w in sorted(by, key=lambda w: (group(w), -tot[w])):
        print(f"  {group(w):6s} {w:8s} {by[w]:4d} pictures {tot[w]:5d} lines, {most[w]:3d} at most in one")
    only, show = opt("--only"), int(opt("--show", 0))
    ep = []
    for (w, _), v in rows.items():
        if only and group(w) != only:
            continue
        cur = []
        for q in v:
            if cur and q[0] - cur[-1][0] > 4:
                ep.append((w, cur))
                cur = []
            cur.append(q)
        ep.append((w, cur))
    ep.sort(key=lambda e: -sum(q[3] for q in e[1]))
    for w, v in sorted(ep[:show], key=lambda e: e[1][0][0]):
        z = max(v, key=lambda q: q[3])
        print(f"    {v[0][0]}-{v[-1][0]} {w} at ({z[1]},{z[2]}): {len(set(q[0] for q in v))} pictures, {sum(q[3] for q in v)} lines, {z[3]} at most")
    return 1 if c.err else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
