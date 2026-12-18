import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "jy1"))
import jycom as J
c = J.cells()
ext = {}
for name in sys.argv[1:]:
    run = J.Run(name)
    nt = ov_body = ov_grp = tilec = 0
    gapmin = 999
    worst = []
    for t in sorted(run.ticks):
        tr = run.trace.get(t)
        if tr is None or t not in run.own or tr["cx"] < 1792:
            continue
        veh = {o["v"]: o for s, o in tr["objs"].items() if o["type"] == 0x22}
        if not veh:
            continue
        ent = run.ticks[t][2]
        box = {}
        m = {(k, v): np.zeros((J.WINH, 320), bool) for k in "bac" for v in (1, 2)}
        for code, pal, fx, fy, x, y, i, ow in J.spr_cells(ent, run.own[t][1]):
            r = y - J.WIN0
            o = tr["objs"].get(int(ow[1:])) if ow and ow[0] == "o" else None
            ty = o["type"] if o else 0
            if ty not in (0x22, 0x23, 0x24):
                continue
            if ty == 0x24:
                arms = [(abs(q["x"] - o["x"]), q["v"]) for q in tr["objs"].values() if q["type"] == 0x23]
                side = min(arms)[1] if arms else 0
            else:
                side = o["v"]
            if ty == 0x22:
                e = ext.setdefault(side, [999, -999, 999, -999])
                wx = x + tr["cx"]
                p = J.V.cell_pens(c, code, fx, fy) > 0
                xs = np.nonzero(p.any(0))[0]; ys = np.nonzero(p.any(1))[0]
                if len(xs):
                    e[0] = min(e[0], wx + xs[0] - o["x"]); e[1] = max(e[1], wx + xs[-1] - o["x"])
                    e[2] = min(e[2], r + ys[0] + 420 - o["y"]); e[3] = max(e[3], r + ys[-1] + 420 - o["y"])
            if not side or x <= -32 or x >= 288 or r <= -16 or r >= J.WINH:
                continue
            p = J.V.cell_pens(c, code, fx, fy) > 0
            for yy in range(16):
                if 0 <= r + yy < J.WINH:
                    for xx in np.nonzero(p[yy])[0]:
                        if 0 <= x + xx + 32 < 320:
                            m[("b" if ty == 0x22 else "a" if ty == 0x23 else "c", side)][r + yy, x + xx + 32] = True
        nt += 1
        if len(veh) < 2:
            continue
        b1, b2 = m[("b", 1)], m[("b", 2)]
        g1 = b1 | m[("a", 1)] | m[("c", 1)]; g2 = b2 | m[("a", 2)] | m[("c", 2)]
        if (b1 & b2).any():
            ov_body += 1
        if (g1 & g2).any():
            ov_grp += 1
            worst.append((t, int((g1 & g2).sum())))
        # the gap between the two groups in x on the whole box
        x1 = np.nonzero(g1[:, 32:288].any(0))[0]; x2 = np.nonzero(g2[:, 32:288].any(0))[0]
        if len(x1) and len(x2):
            gapmin = min(gapmin, int(x1[0] - x2[-1]))
    print(f"{name}: {nt} ticks; bodies overlap in pixels {ov_body}, groups {ov_grp}; the smallest gap between the groups' columns {gapmin}; {worst[:6]}", flush=True)
print("extent of the body from its anchor (x0, x1, y0, y1) by side:", {k: [int(a) for a in v] for k, v in ext.items()})
