#!/usr/bin/env python3
"""omlines.py: the sprites on every line of map 5 and in the whole picture (section e of step om1's survey; 2026-12-22).

    omlines.py OUT.json RUN [RUN ...]

For every logic tick the shown sprite list is cut into its 16 x 16 cells and counted on layout A's window (raster lines 36-247, the
arcade's visible lines 28-239), x 0-255, as jylines.py does. "pix": the cells with an opaque pixel in the window on that line (about
what tools/v9k/v9recut.py's re-cut leaves); "cells": every cell on all 16 of its lines. The sets:
  all      everything a sprite
  flights  the stair flights $0A and the boss $2D in the layers
  plan     and the spikes $17 and the scenery $1B too (the plan's section 3.1)
  turrets  and the turrets $1F too
  cover    "plan" with the arcade's depth kept: the layers' 16 x 16 cells that hide something of a sprite are drawn again over it (the
           crate behind the boss left out: it can go into the layer behind it)
  still    "plan" without the crates, pickups and the police car
  people   RoboCop, the enemies and the robots alone
A tick's picture: the cells with a pixel in the window (the V9990 shows 125). Prints a table a stretch, who stands on the lines over 16
(plan), the worst 20 moments (one a 60 ticks) of a line and of the picture, and how many troopers $08 of those in view fit beside
everybody else (16 cells a line and no more, first come, first served by the slot)."""
import collections
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from omcom import BOSS, J, L, STRETCH, name_of  # noqa: E402

SETS = ("all", "flights", "plan", "turrets", "cover", "still", "people")
OUT_OF = {"all": set(), "flights": {0x0A, BOSS}, "plan": {0x0A, BOSS, 0x17, 0x1B}, "turrets": {0x0A, BOSS, 0x17, 0x1B, 0x1F},
          "cover": {0x0A, BOSS, 0x17, 0x1B}, "still": {0x0A, BOSS, 0x17, 0x1B, 0x19, "crate/pickup"}}
LAYER = OUT_OF["plan"]
PEOPLE = {0x01, 0x02, 0x08, 0x0F, 0x1C, 0x1D, 0x2B}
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
        under = np.zeros((H, W), bool)                          # the sprites' opaque pixels so far (what a layer cell may have to hide)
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
            hide = key in LAYER and vis and bool((q & under[r0:r1, b0:b1]).any())
            if key not in LAYER and not (key == "crate/pickup"):
                under[r0:r1, b0:b1] |= q
            for s in SETS:
                if s == "people":
                    if not (nm == "RoboCop" or ty in PEOPLE):
                        continue
                elif key in OUT_OF[s] and not (s == "cover" and hide):
                    continue
                w = a[s]
                w[0][r0:r1] += p
                w[1][r0:r1] += 1
                w[2] += vis
            who.append((r, nm + (" (cover)" if hide else ""), key, p if r >= 0 and r + 16 <= H else np.pad(p, (r0 - r, r + 16 - r1)), ow))
        out[t] = (L.stretch(tr), a, who)
    return out


def on_line(who, ln, s):
    w = collections.Counter()
    for r, nm, key, p, ow in who:
        if 0 <= ln - r < 16 and p[ln - r] and (key not in OUT_OF[s] or s == "cover" and nm.endswith("(cover)")):
            w[nm] += 1
    return w


def table(cn, names, title):
    rep = {}
    print(f"\n== {title}")
    print("stretch | ticks | a line over 16, % of the ticks, pix (cells): " + " | ".join(SETS) + " | the most on a line, pix (cells): " + " | ".join(SETS)
          + " | the most in the picture: all / plan / cover | over 125: all, %")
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
              + " | ".join(f"{row[k]['max']} ({row[k]['max_cells']})" for k in SETS) + " | " + " / ".join(str(row[k]["picture"]) for k in ("all", "plan", "cover"))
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


def squads(cn):
    """Of the troopers with a cell in the window: how many have a place at once beside all the others' cells (the set "cover")."""
    seen, fit, two = collections.Counter(), collections.Counter(), collections.Counter()
    for c in cn.values():
        for s, a, who in c.values():
            tw = collections.defaultdict(list)
            for r, nm, key, p, ow in who:
                if key == 0x08:
                    tw[int(ow[1:])].append((r, p))
            if not tw:
                continue
            ln = a["cover"][0].copy()
            each = {}
            for k, cs in tw.items():
                z = np.zeros(J.WINH + 32, np.int64)
                for r, p in cs:
                    z[r + 16:r + 32] += p
                each[k] = z[16:16 + J.WINH]
                ln -= each[k]
            n = 0
            for k in sorted(each):
                if (ln + each[k]).max() <= 16:
                    ln += each[k]
                    n += 1
            seen[len(tw)] += 1
            fit[n] += 1
            two[len(tw), n] += 1
    print("\n== the troopers $08 in view, ticks: " + ", ".join(f"{k}: {v}" for k, v in sorted(seen.items())))
    print("fit at once beside everybody else, ticks: " + ", ".join(f"{k}: {v}" for k, v in sorted(fit.items())))
    print("in view -> fit: " + "; ".join(f"{k}: " + ", ".join(f"{b} in {v}" for (a, b), v in sorted(two.items()) if a == k) for k in sorted(seen)))
    return {"seen": dict(seen), "fit": dict(fit)}


def main(argv):
    if len(argv) < 3:
        sys.exit(__doc__)
    cn = {n: count(J.Run(n)) for n in argv[2:]}
    rep = {"tables": {"every run": table(cn, list(cn), f"every run together ({', '.join(cn)})")}}
    for n in ("n7n", "n7q", "n7x"):
        if n in cn:
            rep["tables"][n] = table(cn, [n], n)
    print("\n== who stands on the worst line of each tick over 16 (plan, pix): the share of these ticks with the kind and its mean cells there")
    for s, nm in STRETCH:
        k, tot, n = collections.Counter(), collections.Counter(), 0
        for c in cn.values():
            for q in c.values():
                if q[0] == s and q[1]["plan"][0].max() > 16:
                    n += 1
                    for a, b in on_line(q[2], int(q[1]["plan"][0].argmax()), "plan").items():
                        k[a] += 1
                        tot[a] += b
        if n:
            print(f"{s} {nm}: {n} ticks: " + ", ".join(f"{a} {100 * b / n:.0f} % ({tot[a] / b:.1f})" for a, b in k.most_common(9)))
    for s in ("plan", "cover"):
        h = collections.Counter(int(q[1][s][0].max()) for c in cn.values() for q in c.values())
        print(f"the most on a line, ticks ({s}, pix, 14 and over): " + ", ".join(f"{k}: {v}" for k, v in sorted(h.items()) if k >= 14))
    out = {}
    for title, val, s in (("the worst 20 moments of a line (plan)", lambda v: int(v[1]["plan"][0].max()), "plan"),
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
    rep["squads"] = squads(cn)
    json.dump(rep, open(argv[1], "w"), indent=0, default=int)


if __name__ == "__main__":
    main(sys.argv)
