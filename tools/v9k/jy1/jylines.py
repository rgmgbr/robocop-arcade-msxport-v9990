#!/usr/bin/env python3
"""jylines.py: the sprites on every line of map 4 (section e of step jy1's survey, 2026-12-18).

    jylines.py OUT.json RUN [RUN ...]

For every logic tick of a run the shown sprite list is cut into its 16 x 16 cells (jycom.spr_cells) and counted on layout
A's 212 lines (raster 36-247) for x 0-255, two ways, as map 2's survey did (m2p/arcade.md c.1):
- cells: every cell on all 16 of its lines (a V9990 sprite per arcade cell);
- pix: the cells with an opaque pixel inside the window's 256 columns on that line.
Four sets: all; "still": without the parts that never move on the map (the crates, drums and pickups of the solids list,
the police car $19, the presses' gantry (cells $4DD-$4E2), the conveyor's rollers $1B, which turn at one place);
"machines": also without the big machines that move (the presses' platform and rods, cells $4E3-$4E7; the magnets $21;
the lift's platform; the boss's vehicles $22, arms $23 and claws $24); "people": RoboCop and the enemies alone
(no explosion, grenade, bullet or slab either).
Prints a table by stretch for each run, and the worst moments with who stands on the worst line."""
import collections
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jycom as J  # noqa: E402

STRETCH = [("A", "the street, the conveyor (camera x 256-607)"), ("B", "the pit with the two presses (608-863)"),
           ("C", "under the tall girders: slabs, sniper, magnet (864-1151)"), ("D", "the street to the lift (1152-1371)"),
           ("E", "on the lift"), ("H", "the girders left of the lift's top"), ("F", "the upper street (to 1791)"),
           ("G", "the boss's arena (1792)")]
GANTRY = set(range(0x4DD, 0x4E3))
PRESS = set(range(0x4E3, 0x4E8))
PEOPLE = {0x01, 0x02, 0x03, 0x04, 0x05, 0x08, 0x09, 0x0F, 0x1D, 0x2B, 0x29}


def stretch(tr):
    if tr["cx"] >= 1792:
        return "G"
    if tr["cy"] < 512:
        return "H" if tr["x"] < 1455 else "E" if tr["x"] <= 1503 else "F"
    return "A" if tr["cx"] < 608 else "B" if tr["cx"] < 864 else "C" if tr["cx"] < 1152 else "D"


def kind(owner, code, tr):
    """(name for the lists, still, machine, person)"""
    if owner is None:
        return "?", False, False, False
    k = owner[0]
    if k == "r":
        return "RoboCop", False, False, True
    if k == "l":
        return "lift", False, True, False
    if k == "p":
        return "bullet", False, False, False
    if k == "h":
        return "his shot", False, False, False
    if k == "c":
        return "crate/drum/pickup", True, False, False
    o = tr["objs"].get(int(owner[1:]))
    if o is None:
        return "gone", False, False, False
    t = o["type"]
    if t == 0x1A:
        g = code in GANTRY
        return ("press's gantry" if g else "press's platform"), g, not g, False
    return J.TYPES.get(t, hex(t)), t in (0x19, 0x1B), t in (0x21, 0x22, 0x23, 0x24), t in PEOPLE


def count(run):
    """{tick: {set: (cells by line, pix by line)}, 'who'}"""
    c = J.cells()
    out = {}
    for t, (cx, cy, ent) in run.ticks.items():
        tr = run.trace.get(t)
        if tr is None or t not in run.own:
            continue
        lst = J.spr_cells(ent, run.own[t][1])
        a = {s: np.zeros((2, J.WINH), np.int64) for s in ("all", "still", "machines", "people")}
        who = []
        for code, pal, fx, fy, x, y, i, ow in lst:
            if x <= -16 or x >= 256:
                continue
            r = y - J.WIN0
            if r <= -16 or r >= J.WINH:
                continue
            nm, st, mc, pp = kind(ow, code, tr)
            p = J.V.cell_pens(c, code, fx, fy)[:, max(0, -x):min(16, 256 - x)].any(1)
            for s in a:
                if s in ("still", "machines") and st or s == "machines" and mc or s == "people" and not pp:
                    continue
                r0, r1 = max(0, r), min(J.WINH, r + 16)
                a[s][0, r0:r1] += 1
                a[s][1, r0:r1] += p[r0 - r:r1 - r]
            who.append((r, nm, ow, p))
        out[t] = (stretch(tr), a, who)
    return out


def main(argv):
    if len(argv) < 3:
        sys.exit(__doc__)
    rep, worst = {}, []
    names = dict(STRETCH)
    for name in argv[2:]:
        run = J.Run(name)
        cn = count(run)
        rep[name] = {}
        print(f"\n== {name}: {len(cn)} ticks")
        print("stretch | ticks | over 16, cells / pix: all | without the still parts | and without the machines | people alone | most, cells / pix: "
              "all | still | machines | people | lines over 16 a crowded tick (pix, all): mean / max | window lines over 16 (pix)")
        groups = collections.defaultdict(list)
        for t, (s, a, who) in cn.items():
            if t >= 1:
                groups[s].append(t)
        for s in [x for x, _ in STRETCH if x in groups] + ["*"]:
            ts = sorted(cn) if s == "*" else groups[s]
            ts = [t for t in ts if t >= 1]
            row = {"ticks": len(ts)}
            for k in ("all", "still", "machines", "people"):
                m = np.array([cn[t][1][k].max(1) for t in ts])
                row[k] = [round(100 * float((m[:, 0] > 16).mean()), 1), round(100 * float((m[:, 1] > 16).mean()), 1), int(m[:, 0].max()),
                          int(m[:, 1].max())]
            over = [(cn[t][1]["all"][1] > 16) for t in ts]
            nl = [int(o.sum()) for o in over if o.any()]
            band = np.zeros(J.WINH, np.int64)
            for o in over:
                band += o
            b16 = band.reshape(-1)[:208].reshape(13, 16).sum(1)
            row["lines"] = [round(float(np.mean(nl)), 1) if nl else 0, max(nl) if nl else 0]
            row["bands"] = {f"{16 * i}-{16 * i + 15}": int(v) for i, v in enumerate(b16) if v > 0.05 * max(1, b16.sum())}
            rep[name][s] = row
            print(f"{s} {names.get(s, 'the whole run')} | {row['ticks']} | " + " | ".join(
                f"{row[k][0]} / {row[k][1]} %" for k in ("all", "still", "machines", "people")) + " | " + " | ".join(
                f"{row[k][2]} / {row[k][3]}" for k in ("all", "still", "machines", "people")) + f" | {row['lines'][0]} / {row['lines'][1]} | "
                + ", ".join(row["bands"]))
        # the worst moments: each the most of its 60 ticks around it
        for t, (s, a, who) in cn.items():
            p = a["all"]
            worst.append((int(p[1].max()), int(p[0].max()), name, t, s))
    worst.sort(reverse=True)
    picked = []
    per = collections.Counter()
    for n, c, name, t, s in worst:
        if all(q[2] != name or abs(q[3] - t) > 60 for q in picked) and per[(name, s)] < 3 and per[s] < 6:
            picked.append((n, c, name, t, s))
            per[(name, s)] += 1
            per[s] += 1
        if len(picked) == 24:
            break
    cache = {}
    out = []
    print("\n== the worst moments (pix / cells on the worst line; who: cells with a pixel there)")
    for n, c, name, t, s in picked:
        if name not in cache:
            run = J.Run(name)
            cache[name] = (run, count(run))
        run, cn = cache[name]
        _, a, who = cn[t]
        ln = int(a["all"][1].argmax())
        w = collections.Counter()
        for r, nm, ow, p in who:
            if 0 <= ln - r < 16 and p[ln - r]:
                w[nm] += 1
        tr = run.trace[t]
        rest = [int(a[k][1].max()) for k in ("still", "machines", "people")]
        out.append({"run": name, "tick": t, "stretch": s, "line": ln, "pix": n, "cells": c, "who": dict(w.most_common()), "without": rest,
                    "robocop": [tr["x"], tr["y"]], "camera": [tr["cx"], tr["cy"]]})
        print(f"{n} / {c} | {s} | {name} t {t} | line {ln} | " + ", ".join(f"{v} {k}" for k, v in w.most_common())
              + f" | without: still {rest[0]}, machines {rest[1]}, people alone {rest[2]}")
    json.dump({"tables": rep, "worst": out}, open(argv[1], "w"), indent=0)


if __name__ == "__main__":
    main(sys.argv)
