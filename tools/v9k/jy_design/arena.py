#!/usr/bin/env python3
"""arena.py (main thread, 2026-12-18): map 4's boss arena, the sprites a line under the drawing options (jyblines.py's count)."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "jy1"))
import jycom as J
c = J.cells()
OPT = {
 "O1 moving body in a layer": lambda ty, mv: ty == 0x22 and mv,
 "O2 moving body+arm": lambda ty, mv: ty in (0x22, 0x23) and mv,
 "O3 moving body+arm+claws": lambda ty, mv: ty in (0x22, 0x23, 0x24) and mv,
 "O4 both bodies": lambda ty, mv: ty == 0x22,
 "O5 both bodies, moving arm+claws": lambda ty, mv: ty == 0x22 or (ty in (0x23, 0x24) and mv),
 "O6 both bodies, both arms": lambda ty, mv: ty in (0x22, 0x23),
 "O7 both bodies, arms, claws": lambda ty, mv: ty in (0x22, 0x23, 0x24),
}
tot = {}
for name in sys.argv[1:]:
    run = J.Run(name)
    most = {(s, e): [] for s in OPT for e in (0, 1)}
    moved, prev = 1, {}
    for t in sorted(run.ticks):
        tr = run.trace.get(t)
        if tr is None or t not in run.own or tr["cx"] < 1792:
            continue
        veh = {s: o for s, o in tr["objs"].items() if o["type"] == 0x22}
        if not veh:
            continue
        for s, o in veh.items():
            if s in prev and prev[s] != o["x"]:
                moved = o["v"]
        prev = {s: o["x"] for s, o in veh.items()}
        ent = run.ticks[t][2]
        n = {k: np.zeros(J.WINH, np.int64) for k in most}
        for code, pal, fx, fy, x, y, i, ow in J.spr_cells(ent, run.own[t][1]):
            r = y - J.WIN0
            if x <= -16 or x >= 256 or r <= -16 or r >= J.WINH:
                continue
            p = J.V.cell_pens(c, code, fx, fy)[:, max(0, -x):min(16, 256 - x)].any(1)
            if not p.any():
                continue
            r0, r1 = max(0, r), min(J.WINH, r + 16)         # the V9990 counts whole cells: 16 lines
            o = tr["objs"].get(int(ow[1:])) if ow and ow[0] == "o" else None
            ty = o["type"] if o else 0
            side = 0
            if ty in (0x22, 0x23):
                side = o["v"]
            elif ty == 0x24:
                arms = [(abs(q["x"] - o["x"]), q["v"]) for q in tr["objs"].values() if q["type"] == 0x23]
                side = min(arms)[1] if arms else 0
            for s, f in OPT.items():
                if side and f(ty, side == moved):
                    continue
                n[(s, 0)][r0:r1] += 1
                if ty != 0x0E:
                    n[(s, 1)][r0:r1] += 1
        for k in most:
            most[k].append(int(n[k].max()))
    k0 = len(next(iter(most.values())))
    print(f"{name}: {k0} ticks with a vehicle (whole cells, 16 lines each)")
    for s in OPT:
        a, b = np.array(most[(s, 0)]), np.array(most[(s, 1)])
        print(f"   {s:36s} over 16: {100*(a>16).mean():5.1f} % most {a.max():2d} | without explosions {100*(b>16).mean():5.1f} % most {b.max():2d}")
