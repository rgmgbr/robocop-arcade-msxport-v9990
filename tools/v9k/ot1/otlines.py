#!/usr/bin/env python3
"""otlines.py: the sprites a line of map 7 (section e of step ot1's survey, 2026-12-23), by oc1's oclines.py.

    otlines.py OUT.json RUN [RUN ...]

Sprites of 16 x 16 on layout A's window (raster lines 36-247), counted by the lines with a pixel ("pix") and by whole cells, in the sets
"all" (everything a sprite), "layer" (the beams, the spike and $25 in layer A: the plan's 3.1), "turrets" (the turrets in it too), "cages"
(the lifts' cages in it too), "both", and "people" (RoboCop, the thugs, the robots, the kidnapper and the president alone).
oclines.py's tables, its worst moments and who stands there; then the top row by itself: the fight and the rescue at the most, who is on
those lines, and the talk with the box as sprites (14 of 16 px a line) or as names of layer A."""
import collections
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import otcom as O  # noqa: E402

J = O.J
LN = O.oc1("oclines")
IN = {0x17, 0x18, 0x25}
LN.IN = IN
LN.OUT_OF.clear()
LN.OUT_OF.update({"all": set(), "layer": IN, "turrets": IN | {0x1F}, "cages": IN | {"lift"}, "both": IN | {0x1F, "lift"}})
LN.PEOPLE.clear()
LN.PEOPLE.update({0x01, 0x02, 0x1C, 0x1D, 0x27, 0x28})
SINGLE = ("n9n", "n9q", "n9r")


def main(argv):
    if len(argv) < 3:
        sys.exit(__doc__)
    cn = {n: LN.count(J.Run(n)) for n in argv[2:]}
    rep = {"tables": {"every run": LN.table(cn, list(cn), f"every run together ({', '.join(cn)})")}}
    for n in SINGLE:
        if n in cn:
            rep["tables"][n] = LN.table(cn, [n], n)
    for s in ("layer", "both"):
        print(f"\n== who stands on the worst line of each tick over 16 ({s}, pix): the share of these ticks with the kind and its mean cells there")
        for st, nm in O.STRETCH:
            k, tot, n = collections.Counter(), collections.Counter(), 0
            for c in cn.values():
                for q in c.values():
                    if q[0] == st and q[1][s][0].max() > 16:
                        n += 1
                        for a, b in LN.on_line(q[2], int(q[1][s][0].argmax()), s).items():
                            k[a] += 1
                            tot[a] += b
            if n:
                print(f"{st} {nm}: {n} ticks: " + ", ".join(f"{a} {100 * b / n:.0f} % ({tot[a] / b:.1f})" for a, b in k.most_common(9)))
    for s in ("all", "layer", "turrets", "cages", "both"):
        h = collections.Counter(int(q[1][s][0].max()) for c in cn.values() for q in c.values())
        print(f"the most on a line, ticks ({s}, pix, 14 and over): " + ", ".join(f"{k}: {v}" for k, v in sorted(h.items()) if k >= 14))
    out = {}
    for title, val, s, n in (("the worst 20 moments of a line (layer)", lambda v: int(v[1]["layer"][0].max()), "layer", 20),
                             ("the worst 20 moments of a line (everything a sprite)", lambda v: int(v[1]["all"][0].max()), "all", 20),
                             ("the worst 8 moments of the picture (everything a sprite)", lambda v: v[1]["all"][2], None, 8)):
        print(f"\n== {title}\ncells | stretch | run, tick | line | who")
        rows = []
        for m, name, t in LN.moments(cn, val, n):
            st, a, who = cn[name][t]
            ln = int(a[s][0].argmax()) if s else None
            w = LN.on_line(who, ln, s) if s else collections.Counter(q[1] for q in who if q[3].any())
            rows.append({"n": m, "run": name, "tick": t, "stretch": st, "line": ln, "who": dict(w.most_common())})
            print(f"{m} | {st} | {name} t {t} | {ln if s else '-'} | " + ", ".join(f"{v} {k}" for k, v in w.most_common()))
        out[title] = rows
    rep["worst"] = out
    print("\n== the top row: the most on a line by part (pix; $25 in the layer | everything a sprite), its place, who; the most in the picture")
    for part, sts in (("the walk", ("TR",)), ("the boss point", ("P",)), ("the fight", ("E",)), ("$25's end", ("X",)), ("the kidnapper", ("K",)), ("his death and the talk", ("T",))):
        best = {}
        for name, c in cn.items():
            for t, q in c.items():
                if q[0] in sts:
                    for s in ("layer", "all"):
                        v = int(q[1][s][0].max())
                        if v > best.get(s, (-1,))[0]:
                            ln = int(q[1][s][0].argmax())
                            best[s] = (v, name, t, ln, dict(LN.on_line(q[2], ln, s).most_common()), q[1][s][2])
        for s, b in best.items():
            print(f"{part} | {s} | {b[0]} at line {b[3]} ({b[1]} t {b[2]}): {b[4]}; {b[5]} in that picture")
        rep.setdefault("top row", {})[part] = best
    x, y, n, m, _ = O.TALK
    first = {name: O.talk_tick(J.Run(name)) for name in cn}
    talk = [(name, t, q) for name, c in cn.items() for t, q in c.items() if first[name] is not None and t >= first[name]]
    if talk:
        inside = max(int(q[1]["all"][0][max(0, y - 256 - J.WIN0):y + 16 * m - 256 - J.WIN0].max()) for _, _, q in talk)
        print(f"the talk ({len(talk)} ticks): the box covers window lines {max(0, y - 256 - J.WIN0)} to {y + 16 * m - 256 - J.WIN0 - 1}: {n} sprites of 16 px a line and {n * m} in the picture if it is sprites;"
              f" sprites of anybody on those lines: at the most {inside}; on the other lines at the most {max(int(q[1]['all'][0][y + 16 * m - 256 - J.WIN0:].max()) for _, _, q in talk)}")
    json.dump(rep, open(argv[1], "w"), indent=0, default=int)


if __name__ == "__main__":
    main(sys.argv)
