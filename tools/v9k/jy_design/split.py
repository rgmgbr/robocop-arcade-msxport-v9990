#!/usr/bin/env python3
"""split.py (main thread, 2026-12-18): what a second raster change of the scenery's bank would give map 4's street (stretches A-D, camera y 512):
the scenery's and the machines' loss with one bank of 15, and with a bank above and one below a line, the machines' entries the same in both."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "jy1"))
import jycom as J, jylines as L
V = J.V
runs = sys.argv[1:] or ["j4n", "j4q", "j4h"]
W = {}; pal = None; Sp = {}
c = J.cells()
for name in runs:
    run = J.Run(name)
    pal = run.pal
    for t in sorted(run.ticks)[::6]:
        tr = run.trace.get(t)
        if tr is None or t < 45 or tr["t02"]:
            continue
        fi = run.first_frame(t)
        if fi is None:
            continue
        s = L.stretch(tr)
        f = J.layer_rows("front", int(run.fx[fi]), int(run.fy[fi]), J.WIN0, J.WINH)
        b = J.layer_rows("back", int(run.bx[fi]), int(run.by[fi]), J.WIN0, J.WINH)
        p = np.where(f >= 0, f, b)
        w = W.setdefault(s, np.zeros((J.WINH, 1024), np.int64))
        np.add.at(w, (np.repeat(np.arange(J.WINH), 256), p.reshape(-1)), 1)
        sp = Sp.setdefault(s, np.zeros((J.WINH, 1024), np.int64))
        for code, pl, fx, fy, x, y, *_ in J.spr_cells(run.ticks[t][2]):
            if pl not in (1, 2, 14):
                continue
            q = V.cell_pens(c, code, fx, fy)
            r = y - J.WIN0
            for k in range(16):
                if 0 <= r + k < J.WINH:
                    v = q[k][max(0, -x):max(0, min(16, 256 - x))]
                    v = v[v > 0]
                    if len(v):
                        np.add.at(sp[r + k], 256 + 16 * pl + v.astype(np.int64), 1)
def prep(w):
    i = np.nonzero(w)[0]
    c5 = V.to5(pal[i]); u, inv = np.unique(c5, axis=0, return_inverse=True); inv = inv.reshape(-1)
    src = np.array([pal[i][inv == j][0] for j in range(len(u))]); ww = np.array([w[i][inv == j].sum() for j in range(len(u))], float)
    return u, src, ww
def loss(w, bank):
    u, src, ww = prep(w)
    f = V.figures(src, ww, bank[V.nearest(src, bank)])
    return f["mean_dE"], f["p95_dE"], f["over15_pct"], f["hue_swapped_pct"]
def fit(w, k):
    u, src, ww = prep(w)
    return V.to5(src) if len(u) <= k else V.fit_bank(src, ww, k)[0]
for s in [x for x in "ABCD" if x in W]:
    w, sp = W[s], Sp[s]
    sc = w.sum(0); ms = sp.sum(0)
    big = ms * max(1.0, 0.25 * sc.sum() / max(1, ms.sum())) if ms.sum() > 2000 else ms
    one = fit(sc + big, 15)
    print(f"{s}: one bank: scenery {loss(sc, one)} machines {loss(ms, one) if ms.sum() else '-'}; the scenery alone in 15: {loss(sc, fit(sc, 15))}", flush=True)
    res = []
    for L0 in range(50, 190, 10):
        # the machines' entries: k of them shared, the rest by band
        for km in ((0,) if ms.sum() < 2000 else (4, 5, 6)):
            mb = fit(ms, km) if km else np.zeros((0, 3), int)
            out = []
            tot = 0
            for a, b in ((0, L0), (L0, J.WINH)):
                wb = w[a:b].sum(0)
                # residual: the colours the shared entries already hold well weigh less in the free entries' fit
                u, src, ww = prep(wb)
                if km:
                    near = mb[V.nearest(src, mb)]
                    from msxlevel import lab as cl
                    d = np.sqrt(((cl(V.shown(V.to5(src))) - cl(V.shown(near))) ** 2).sum(1))
                    ww2 = ww * np.clip(d / 6.0, 0.02, 1)
                else:
                    ww2 = ww
                bk = V.fit_bank(src, ww2, 15 - km)[0] if len(u) > 15 - km else V.to5(src)
                bank = np.concatenate([np.asarray(mb), np.asarray(bk)]) if km else np.asarray(bk)
                l = loss(wb, bank)
                out.append((l, wb.sum())); tot += l[0] * wb.sum()
            res.append((tot / w.sum(), L0, km, out[0][0], out[1][0], loss(ms, mb) if km else "-"))
    res.sort(key=lambda r: r[0])
    for r in res[:3]:
        print("   split at line %d, %d shared entries: scenery mean %.2f (above %s, below %s), machines by the shared ones %s" % (r[1], r[2], r[0], r[3], r[4], r[5]), flush=True)
