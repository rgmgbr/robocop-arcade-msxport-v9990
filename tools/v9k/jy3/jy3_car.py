#!/usr/bin/env python3
"""jy3_car.py: the police car on map 4. Map 2 draws it in bank 3 and swaps six of its entries in from window line 120 while the car is
on the screen. On map 4 a crate (palette 6) and the thugs $2B (palette 10) stand beside it and show those very entries (jy3_proof.py:
the crate came out 42 to 57 dE off), and bank 3 has one free entry there. Bank 1 has five: 4, 8, 10, 13, 14. So the car has cells of
its own in bank 1, and its band writes bank 1.

    build(banks, usage) -> {"bank", "free", "colours", "cells": {(code, pal): 16 x 16 entries}, "recs": the 4 frames, "runs", "loss"}"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jy3com as C  # noqa: E402

V, J, MK = C.V, C.J, C.MK
CAM_MAX, BAND = 335, (120, 187)                  # the last camera x that shows the car; the band's first line, the car's last


def build(banks, use, bank=1, log=print):
    """banks: the four banks (5 bits); use: what the rest of the play shows there by line (212 x 64 bool, cameras up to 335)."""
    prog, cells = J.prog(), J.cells()
    fs = MK.frame_set(prog, 0x19)[:4]
    frames = [MK.mxc06_cells(MK.enemy_ents(prog, at, False, 5), 0, 0)[::-1] for at in fs]
    w = {}
    for pcs in frames:
        for code, p, *_ in pcs:
            q = cells[code % len(cells)]
            for pen, n in zip(*np.unique(q[q > 0], return_counts=True)):
                w[(int(p), int(pen))] = w.get((int(p), int(pen)), 0) + int(n)
    free = [e for e in range(1, 16) if not use[BAND[0]:BAND[1] + 1, 16 * bank + e].any() and not (bank == 1 and e < 3)]
    shared = [e for e in range(1, 16) if e not in free]
    keys = sorted(w)
    pal8 = J.Run("j4n").pal.astype(np.int64)
    cols = np.array([pal8[256 + 16 * p + q] for p, q in keys])
    wt = np.array([w[k] for k in keys], np.float64)
    best = min((V.fit_bank(cols, wt, len(free), fixed5=banks[bank][shared], restarts=8, seed=s) for s in range(24)), key=lambda r: r[1])
    b = np.array(banks[bank]).copy()
    b[free] = best[0]
    near = V.nearest(cols, b[1:]) + 1
    pm = {k: int(e) for k, e in zip(keys, near)}
    swapped = sorted({e for e in pm.values() if e in free})
    imgs = {}
    for pcs in frames:
        for code, p, *_ in pcs:
            q = cells[code % len(cells)]
            v = np.zeros((16, 16), np.uint8)
            for pen in np.unique(q[q > 0]):
                v[q == pen] = pm[(int(p), int(pen))]
            imgs[(code % len(cells), int(p))] = v
    recs = []
    for pcs in frames:
        r = []
        for code, p, fx, fy, x, y, fl in pcs:
            v = imgs[(code % len(cells), int(p))]
            v = v[:, ::-1] if fx else v
            r.append((np.ascontiguousarray(v[::-1] if fy else v), bank, bool(fl), int(x), int(y)))
        recs.append(r)
    runs = []
    for e in swapped:
        c = [int(v) for v in b[e]]
        if runs and runs[-1][1] + len(runs[-1][2]) == e:
            runs[-1][2].append(c)
        else:
            runs.append([bank, e, [c]])
    return {"bank": bank, "free": free, "swapped": swapped, "cells": imgs, "recs": recs, "runs": runs, "loss": V.figures(cols, wt, b[near])}


def usage(penmap, bank_of, pal_row, runs=C.RUNS):
    """What the play shows without the car while the car is on the screen: (212 x 64) bool."""
    cells = J.cells()
    use = np.zeros((J.WINH, 64), bool)
    for name in runs:
        run = J.Run(name)
        done = set()
        for t, (cx, cy, ent) in run.ticks.items():
            if cx > CAM_MAX:
                continue
            own = run.own[t][1] if t in run.own else None
            for code, pal, fx, fy, x, y, i, ow in J.spr_cells(ent, own):
                r = y - J.WIN0
                q = run.trace.get(t, {"objs": {}})["objs"].get(int(ow[1:])) if ow and ow[0] == "o" else None
                if x <= -16 or x >= 256 or r <= -16 or r >= J.WINH or pal == 5 or q and q["type"] == 0x19:
                    continue
                k = (code, pal, fy, r)
                if k in done:
                    continue
                done.add(k)
                row, p = pal_row(code, pal), cells[code % len(cells)]
                p = p[::-1] if fy else p
                for j in range(16):
                    if 0 <= r + j < J.WINH:
                        u = np.unique(p[j])
                        use[r + j, 16 * bank_of[row] + penmap[row][u[u > 0]]] = True
    return use


if __name__ == "__main__":
    import jy3_sprites as S
    z = np.load(C.G4 / "fit4.npz")
    fb = np.load(C.M2F / "fit.npz")["banks"].astype(np.int64)
    u = usage(z["penmap"], z["bank_of"], S.pal_row)
    for bk in (1, 2, 3):
        r = build(fb, u, bk)
        print(bk, "free", r["free"], "swapped", r["swapped"], "loss", r["loss"], json.dumps(r["runs"]))
