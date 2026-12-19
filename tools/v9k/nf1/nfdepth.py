#!/usr/bin/env python3
"""nfdepth.py: the slots that decide who is in front inside one draw list on map 3 (section b of step nf1's survey; 2026-12-19).

    nfdepth.py RUN [RUN ...]

jydepth.py reads the order in MAME's pixels; here the entries' own order says why. The flights $0A, slabs $12, clamps $13,
explosions $0E and the hostage's HELP share list 4; the rail $15 shares list 1 with most of the enemies: the later entry of the
sprite RAM is in front, and a list's entries follow the objects' slots. For every tick where a cell with pixels of one lies over
opaque pixels of the other (window columns, the arcade's 240 lines), by record:
1. each flight (its record's place) against slabs, clamps, explosions and HELP: the ticks in front and behind, the slots;
2. the rail against everyone of list 1;
3. the check of the rule "later slot in front": the pairs whose order differs from their slots' (0 expected)."""
import collections
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nfcom import J  # noqa: E402

FL = {(671, 919): "flight 1", (359, 799): "flight 2", (359, 671): "flight 3", (703, 647): "flight 4", (871, 671): "flight 5", (1127, 543): "flight 6"}


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    c = J.cells()
    res = collections.defaultdict(lambda: [0, 0, collections.Counter(), collections.Counter(), None, None])
    rule = collections.Counter()
    for name in argv[1:]:
        run = J.Run(name)
        for t, (cx, cy, ent) in run.ticks.items():
            tr = run.trace.get(t)
            if tr is None or t not in run.own or t < 1:
                continue
            objs = tr["objs"]
            ref = {s: FL.get((o["x"], o["y"])) for s, o in objs.items() if o["type"] == 0x0A}
            ref.update({s: "rail" for s, o in objs.items() if o["type"] == 0x15})
            if not ref:
                continue
            counts, ow = run.own[t]
            lst = []
            for k, n in enumerate(counts):
                lst += [k] * n
            k, parts = 0, collections.defaultdict(list)              # (slot, list) -> its cells with the entry's number
            for i, e in enumerate(ent):
                o, li = (ow[k], lst[k]) if k < len(ow) and k < len(lst) else ("?", 0)
                k += len(e[2])
                if o[0] != "o":
                    continue
                for code, pal, fx, fy, x, y in J.V.cells_of([e]):
                    if -16 < x < 256 and J.VIS0 - 16 < y < J.VIS0 + J.ROWS:
                        parts[(int(o[1:]), li)].append((code, fx, fy, x, y, i))
            for s, nm in ref.items():
                li = 9 if nm != "rail" else 1
                base = parts.get((s, li))
                if not base:
                    continue
                m = np.zeros((288, 288), bool)
                first = min(q[5] for q in base)
                for code, fx, fy, x, y, i in base:
                    p = J.V.cell_pens(c, code, fx, fy) > 0
                    m[y + 16:y + 32, x + 16:x + 32] |= p
                for (s2, l2), cs in parts.items():
                    if s2 in ref or l2 != li:
                        continue
                    hit = False
                    for code, fx, fy, x, y, i in cs:
                        p = J.V.cell_pens(c, code, fx, fy) > 0
                        if (p & m[y + 16:y + 32, x + 16:x + 32]).any():
                            hit = True
                            break
                    if not hit:
                        continue
                    o2 = objs.get(s2)
                    if o2 is None:
                        continue
                    k2 = J.TYPES.get(o2["type"], hex(o2["type"]))
                    if o2["type"] == 0x04 and li == 9:
                        k2 = "HELP of the hostage $04"
                    front = min(q[5] for q in cs) > first
                    r = res[(nm, k2)]
                    r[0 if front else 1] += 1
                    r[2 if front else 3][(s, s2)] += 1
                    if r[4 if front else 5] is None:
                        r[4 if front else 5] = (name, t)
                    rule["as the slots say" if front == (s2 > s) else "NOT as the slots say"] += 1
    print("what is drawn over or under | ticks over it | ticks under it | its slot, the other's (ticks over) | (ticks under) | first seen over, under")
    for (nm, k2), r in sorted(res.items()):
        print(f"{nm} | {k2} | {r[0]} | {r[1]} | " + ", ".join(f"{a}/{b}: {n}" for (a, b), n in r[2].most_common(6)) + " | "
              + ", ".join(f"{a}/{b}: {n}" for (a, b), n in r[3].most_common(6)) + f" | {r[4]}, {r[5]}")
    print("the rule, the later slot in front:", dict(rule))


if __name__ == "__main__":
    main(sys.argv)
