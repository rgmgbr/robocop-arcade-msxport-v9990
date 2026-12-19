#!/usr/bin/env python3
"""nflines.py: the sprites on every line of map 3 and in the whole picture (section e of step nf1's survey; 2026-12-19).

    nflines.py OUT.json RUN [RUN ...]

For every logic tick the shown sprite list is cut into its 16 x 16 cells and counted on layout A's window (raster lines
36-247, the arcade's visible lines 28-239), x 0-255, as jylines.py does:
- cells: every cell on all 16 of its lines; pix: the cells with an opaque pixel in the window on that line (about what the
  re-cut of tools/v9k/v9recut.py leaves).
Four sets: all; "plan": without the flights $0A, the cab $16 and the rail $15 (the plan's section 3.1 puts them in layers);
"fixed": also without what never moves (crates, drums, pickups, the police car $19); "people": RoboCop and the enemies.
A tick's picture: the cells with a pixel in the window (the V9990 shows 125).
Prints a table a stretch (every run together, then n5n and n5q), who stands on the lines over 16 in the set "plan", and the
worst 20 moments of the line and of the picture (a moment: the most of its 60 ticks; runs that share their keys count once)."""
import collections
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nfcom import J, L  # noqa: E402

SETS = ("all", "plan", "fixed", "people")
NAMES = {"all": "all", "plan": "without flights, cab, rail", "fixed": "and without what never moves", "people": "people alone"}


def count(run):
    """{tick: (stretch, {set: (cells by line, pix by line, cells in the picture)}, who)}; who: (row, name, pix mask, in plan)"""
    c = J.cells()
    out = {}
    for t, (cx, cy, ent) in run.ticks.items():
        tr = run.trace.get(t)
        if tr is None or t not in run.own or t < 1:
            continue
        a = {s: [np.zeros(J.WINH, np.int64), np.zeros(J.WINH, np.int64), 0] for s in SETS}
        who = []
        for code, pal, fx, fy, x, y, i, ow in J.spr_cells(ent, run.own[t][1]):
            r = y - J.WIN0
            if x <= -16 or x >= 256 or r <= -16 or r >= J.WINH:
                continue
            nm, layer, fixed, person = L.kind(ow, code, tr)
            p = J.V.cell_pens(c, code, fx, fy)[:, max(0, -x):min(16, 256 - x)].any(1)
            r0, r1 = max(0, r), min(J.WINH, r + 16)
            vis = bool(p[r0 - r:r1 - r].any())
            for s in SETS:
                if s != "all" and layer or s in ("fixed", "people") and fixed or s == "people" and not person:
                    continue
                a[s][0][r0:r1] += 1
                a[s][1][r0:r1] += p[r0 - r:r1 - r]
                a[s][2] += vis
            who.append((r, nm, p, not layer))
        out[t] = (L.stretch(tr), a, who)
    return out


def on_line(who, ln, plan):
    w = collections.Counter()
    for r, nm, p, inplan in who:
        if (inplan or not plan) and 0 <= ln - r < 16 and p[ln - r]:
            w[nm] += 1
    return w


def moments(cn, value, n=20):
    """The worst moments: [(value, run, tick)], one per 60 ticks, the runs' shared keys once."""
    al = sorted(((value(v), name, t) for name, c in cn.items() for t, v in c.items()), key=lambda q: (-q[0], q[1], q[2]))
    picked, seen = [], set()
    for v, name, t in al:
        s = cn[name][t][0]
        sig = (t, s, v)
        if sig in seen or any(q[1] == name and abs(q[2] - t) <= 60 for q in picked) or any(q[2] == t and q[0] == v for q in picked):
            continue
        if any(abs(q[2] - t) <= 60 and cn[q[1]][q[2]][0] == s and q[0] == v for q in picked):
            continue
        seen.add(sig)
        picked.append((v, name, t))
        if len(picked) == n:
            break
    return picked


def table(cn, names, title):
    rep = {}
    print(f"\n== {title}")
    print("stretch | ticks | lines over 16, % of the ticks (pix; in brackets with whole cells): " + " | ".join(NAMES[s] for s in SETS)
          + " | the most on a line (pix / cells): " + " | ".join(NAMES[s] for s in SETS) + " | the most in the picture: " + " | ".join(NAMES[s] for s in SETS)
          + " | the picture over 125, %: all / plan | window lines over 16 (plan, pix)")
    for s, nm in L.STRETCH + [("*", "the whole map")]:
        v = [q for n in names for q in cn[n].values() if s in ("*", q[0])]
        if not v:
            continue
        row = {"ticks": len(v)}
        for k in SETS:
            px = np.array([q[1][k][1].max() for q in v])
            ce = np.array([q[1][k][0].max() for q in v])
            pi = np.array([q[1][k][2] for q in v])
            row[k] = {"over16_pix": round(100 * float((px > 16).mean()), 2), "over16_cells": round(100 * float((ce > 16).mean()), 2), "ticks_over": int((px > 16).sum()),
                      "max_pix": int(px.max()), "max_cells": int(ce.max()), "max_picture": int(pi.max()), "over125": round(100 * float((pi > 125).mean()), 2)}
        band = np.zeros(J.WINH, np.int64)
        for q in v:
            band += q[1]["plan"][1] > 16
        row["bands"] = {f"{16 * i}-{16 * i + 15}": int(band[16 * i:16 * i + 16].sum()) for i in range(14) if band[16 * i:16 * i + 16].sum()}
        rep[s] = row
        print(f"{s} {nm} | {len(v)} | " + " | ".join(f"{row[k]['over16_pix']} ({row[k]['over16_cells']})" for k in SETS) + " | "
              + " | ".join(f"{row[k]['max_pix']} / {row[k]['max_cells']}" for k in SETS) + " | " + " | ".join(str(row[k]["max_picture"]) for k in SETS)
              + f" | {row['all']['over125']} / {row['plan']['over125']} | " + ", ".join(f"{a}: {n}" for a, n in row["bands"].items()))
    return rep


def main(argv):
    if len(argv) < 3:
        sys.exit(__doc__)
    cn = {n: count(J.Run(n)) for n in argv[2:]}
    tr = {}
    rep = {"tables": {"every run": table(cn, list(cn), f"every run together ({', '.join(cn)})")}}
    for n in ("n5n", "n5q"):
        if n in cn:
            rep["tables"][n] = table(cn, [n], n)
    print("\n== who stands on the lines over 16 (the set \"plan\", pix): the kinds on the worst line of each such tick, the share of these ticks with the kind "
          "and its mean cells there")
    for s, nm in L.STRETCH:
        k, tot, n = collections.Counter(), collections.Counter(), 0
        for c in cn.values():
            for q in c.values():
                if q[0] == s and q[1]["plan"][1].max() > 16:
                    n += 1
                    w = on_line(q[2], int(q[1]["plan"][1].argmax()), True)
                    for a, b in w.items():
                        k[a] += 1
                        tot[a] += b
        if n:
            print(f"{s} {nm}: {n} ticks: " + ", ".join(f"{a} {100 * b / n:.0f} % ({tot[a] / b:.1f})" for a, b in k.most_common()))
    hist = collections.Counter(int(q[1]["plan"][1].max()) for c in cn.values() for q in c.values())
    print("the most on a line, ticks (set \"plan\", pix, 15 and over): " + ", ".join(f"{k}: {v}" for k, v in sorted(hist.items()) if k >= 15))
    out = {}
    for title, val, plan in (("the worst 20 moments of a line, without flights, cab and rail", lambda v: int(v[1]["plan"][1].max()), True),
                             ("the worst 20 moments of a line, everything a sprite", lambda v: int(v[1]["all"][1].max()), False),
                             ("the worst 20 moments of the picture, without flights, cab and rail (cells with a pixel in the window)", lambda v: v[1]["plan"][2], True)):
        print(f"\n== {title}")
        print("cells | stretch | run, tick | line | who" if "line" in title else "cells in the picture | stretch | run, tick | who")
        rows = []
        for n, name, t in moments(cn, val):
            s, a, who = cn[name][t]
            tr.setdefault(name, J.Run(name).trace)
            q = tr[name][t]
            if "picture" in title:
                w = collections.Counter()
                for r, nm, p, inplan in who:
                    r0, r1 = max(0, r), min(J.WINH, r + 16)
                    if inplan and p[r0 - r:r1 - r].any():
                        w[nm] += 1
                ln = None
            else:
                ln = int(a["plan" if plan else "all"][1].argmax())
                w = on_line(who, ln, plan)
            rows.append({"n": n, "run": name, "tick": t, "stretch": s, "line": ln, "who": dict(w.most_common()), "robocop": [q["x"], q["y"]], "camera": [q["cx"], q["cy"]]})
            print(f"{n} | {s} | {name} t {t} | " + (f"{ln} | " if ln is not None else "") + ", ".join(f"{v} {k}" for k, v in w.most_common())
                  + f" | he at ({q['x']}, {q['y']}), camera ({q['cx']}, {q['cy']})")
        out[title] = rows
    rep["worst"] = out
    json.dump(rep, open(argv[1], "w"), indent=0)


if __name__ == "__main__":
    main(sys.argv)
