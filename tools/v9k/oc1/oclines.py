#!/usr/bin/env python3
"""oclines.py: the sprites on every line of map 6 and in the whole picture (section e of step oc1's survey; 2026-12-23).

    oclines.py OUT.json RUN [RUN ...]

For every logic tick the shown sprite list is cut into its 16 x 16 cells and counted on layout A's window (raster lines 36-247, the
arcade's visible lines 28-239), x 0-255, as jylines.py does. "pix": the cells with an opaque pixel in the window on that line (about
what tools/v9k/v9recut.py's re-cut leaves); "cells": every cell on all 16 of its lines. The sets:
  all      everything a sprite
  layer    the lasers $18, the spikes $17 and both robots $2A and $2C in layer A (the plan's section 3.1)
  turrets  and the turrets $1F too
  cages    "layer" and the lifts' cages
  both     "layer", the turrets and the cages
  people   RoboCop, the enemies and the dome robots alone
A tick's picture: the cells with a pixel in the window (the V9990 shows 125). Prints a table a stretch, who stands on the lines over 16,
the worst 20 moments (one a 60 ticks) of a line and of the picture. A run in $OC_POKED (its people kept alive by pokes) is counted apart."""
import collections
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from occom import J, L, STRETCH, name_of  # noqa: E402

SETS = ("all", "layer", "turrets", "cages", "both", "people")
IN = {0x17, 0x18, 0x2A, 0x2C}
OUT_OF = {"all": set(), "layer": IN, "turrets": IN | {0x1F}, "cages": IN | {"lift"}, "both": IN | {0x1F, "lift"}}
PEOPLE = {0x01, 0x02, 0x0F, 0x1C, 0x1D, 0x2B}
POKED = ("n8x",)
PEN = {}


def mask(code, fx, fy):
    k = (code, fx, fy)
    if k not in PEN:
        PEN[k] = J.V.cell_pens(J.cells(), code, fx, fy) > 0
    return PEN[k]


def count(run):
    """{tick: (stretch, {set: [pix by line, cells by line, cells in the picture]}, who)}; who: (row, name, type, its lines with a pixel)"""
    out = {}
    H, W = J.WINH, 256
    for t, (cx, cy, ent) in run.ticks.items():
        tr = run.trace.get(t)
        if tr is None or t not in run.own or t < 1:
            continue
        a = {s: [np.zeros(H, np.int64), np.zeros(H, np.int64), 0] for s in SETS}
        who = []
        for code, pal, fx, fy, x, y, i, ow in J.spr_cells(ent, run.own[t][1]):
            r = y - J.WIN0
            if x <= -16 or x >= W or r <= -16 or r >= H:
                continue
            nm, ty = name_of(ow, tr)
            key = ty if ty is not None else nm
            m = mask(code, fx, fy)
            b0, b1 = max(0, x), min(W, x + 16)
            r0, r1 = max(0, r), min(H, r + 16)
            q = m[r0 - r:r1 - r, b0 - x:b1 - x]
            p = q.any(1)
            vis = bool(p.any())
            for s in SETS:
                if s == "people":
                    if not (nm == "RoboCop" or ty in PEOPLE):
                        continue
                elif key in OUT_OF[s]:
                    continue
                w = a[s]
                w[0][r0:r1] += p
                w[1][r0:r1] += 1
                w[2] += vis
            who.append((r, nm, key, p if r >= 0 and r + 16 <= H else np.pad(p, (r0 - r, r + 16 - r1)), ow))
        out[t] = (L.stretch(tr), a, who)
    return out


def on_line(who, ln, s):
    w = collections.Counter()
    for r, nm, key, p, ow in who:
        if 0 <= ln - r < 16 and p[ln - r] and key not in OUT_OF[s]:
            w[nm] += 1
    return w


def table(cn, names, title):
    rep = {}
    print(f"\n== {title}")
    print("stretch | ticks | a line over 16, % of the ticks, pix (cells): " + " | ".join(SETS) + " | the most on a line, pix (cells): " + " | ".join(SETS)
          + " | the most in the picture: all / layer / both | over 125: all, %")
    for s, nm in STRETCH + [("*", "the whole map")]:
        v = [q for n in names for q in cn[n].values() if s in ("*", q[0])]
        if not v:
            continue
        row = {"ticks": len(v)}
        for k in SETS:
            px, ce, pi = (np.array(z) for z in zip(*[(q[1][k][0].max(), q[1][k][1].max(), q[1][k][2]) for q in v]))
            row[k] = {"over": round(100 * float((px > 16).mean()), 2), "over_cells": round(100 * float((ce > 16).mean()), 2), "ticks": int((px > 16).sum()),
                      "max": int(px.max()), "max_cells": int(ce.max()), "picture": int(pi.max()), "over125": round(100 * float((pi > 125).mean()), 2)}
        rep[s] = row
        print(f"{s} {nm} | {len(v)} | " + " | ".join(f"{row[k]['over']} ({row[k]['over_cells']})" for k in SETS) + " | "
              + " | ".join(f"{row[k]['max']} ({row[k]['max_cells']})" for k in SETS) + " | " + " / ".join(str(row[k]["picture"]) for k in ("all", "layer", "both"))
              + f" | {row['all']['over125']}")
    return rep


def moments(cn, value, n=20):
    al = sorted(((value(v), name, t) for name, c in cn.items() for t, v in c.items()), key=lambda q: (-q[0], q[1], q[2]))
    picked = []
    for v, name, t in al:
        s = cn[name][t][0]
        if any(abs(q[2] - t) <= 60 and (q[1] == name or cn[q[1]][q[2]][0] == s) for q in picked):
            continue
        picked.append((v, name, t))
        if len(picked) == n:
            break
    return picked


def main(argv):
    if len(argv) < 3:
        sys.exit(__doc__)
    cn = {n: count(J.Run(n)) for n in argv[2:]}
    rep = {"tables": {"every run": table(cn, list(cn), f"every run together ({', '.join(cn)})")}}
    for n in ("n8n", "n8q", "n8x"):
        if n in cn:
            rep["tables"][n] = table(cn, [n], n)
    print("\n== who stands on the worst line of each tick over 16 (layer, pix): the share of these ticks with the kind and its mean cells there")
    for s, nm in STRETCH:
        k, tot, n = collections.Counter(), collections.Counter(), 0
        for c in cn.values():
            for q in c.values():
                if q[0] == s and q[1]["layer"][0].max() > 16:
                    n += 1
                    for a, b in on_line(q[2], int(q[1]["layer"][0].argmax()), "layer").items():
                        k[a] += 1
                        tot[a] += b
        if n:
            print(f"{s} {nm}: {n} ticks: " + ", ".join(f"{a} {100 * b / n:.0f} % ({tot[a] / b:.1f})" for a, b in k.most_common(9)))
    for s in ("all", "layer", "both"):
        h = collections.Counter(int(q[1][s][0].max()) for c in cn.values() for q in c.values())
        print(f"the most on a line, ticks ({s}, pix, 14 and over): " + ", ".join(f"{k}: {v}" for k, v in sorted(h.items()) if k >= 14))
    out = {}
    for title, val, s in (("the worst 20 moments of a line (layer)", lambda v: int(v[1]["layer"][0].max()), "layer"),
                          ("the worst 20 moments of a line (everything a sprite)", lambda v: int(v[1]["all"][0].max()), "all"),
                          ("the worst 8 moments of the picture (everything a sprite)", lambda v: v[1]["all"][2], None)):
        print(f"\n== {title}\ncells | stretch | run, tick | line | who")
        rows = []
        for n, name, t in moments(cn, val, 20 if s else 8):
            st, a, who = cn[name][t]
            ln = int(a[s][0].argmax()) if s else None
            w = on_line(who, ln, s) if s else collections.Counter(q[1] for q in who if q[3].any())
            rows.append({"n": n, "run": name, "tick": t, "stretch": st, "line": ln, "who": dict(w.most_common())})
            print(f"{n} | {st} | {name} t {t} | {ln if s else '-'} | " + ", ".join(f"{v} {k}" for k, v in w.most_common()))
        out[title] = rows
    rep["worst"] = out
    json.dump(rep, open(argv[1], "w"), indent=0, default=int)


if __name__ == "__main__":
    main(sys.argv)
