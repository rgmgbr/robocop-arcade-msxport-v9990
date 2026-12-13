#!/usr/bin/env python3
"""Step m2f, item 3: the police car $19 as sprites sharing sprite bank 3 (L5), for m2i.

    M2B_RUNS=... D2S_RUNS=... M2F_RUNS=... V9K_MAP=2 ~/.venvs/msxports/bin/python -I tools/v9k/m2f/m2f_car.py SET MAINCPU

The car's ticks and cells: m2b's l1l4 runs (runs.pkl: every tick's cells with their kind; the car's and its light's).
Bank 3's entries free on the car's lines (window lines 144-187) in every car tick, by the other sprites' pixels under
the final banks (M2F_OUT/fit.npz), are the ones the car's colours take (swapped in above line 144, put back in the
blank); the rest of bank 3 is shared. Then, entry by entry, whether each swapped entry is also free on the 6 lines
above 144 (where the swaps go, one a line); against the HUD (item 2's stretch A bottom swaps, M2F_OUT/hud_swaps.json:
an entry the car shows written before line 188 would show on it); and the blank's writes beside the HUD's (map 1's
rule: one entry a line in the true blank; map 1's blank run writes 27 entries). The cells: the car's frames 1-4 as
map 1's generator reads them (tools/v9k/mkv9game.py: frame_set($19)[:4], palette 5, its roof light the last piece),
each (code, palette) one 16 x 16 cell in bank 3's entries. Writes M2F_RUNS/car.json and M2F_OUT/car.npz.
"""
import json
import pickle
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import m2fcommon as M  # noqa: E402

D = M.D
V, A = D.V, D.A
import l1l4common as L  # noqa: E402
MK = M.mkv9game()
from robocop_frames import sprite_cells  # noqa: E402

CAR = (144, 188)
ABOVE = 6


def main(argv):
    zip_path, prog = Path(argv[1]), Path(argv[2]).read_bytes()
    M.progress("m2f item 3 (car): start")
    fit = np.load(M.OUT / "fit.npz")
    banks, bank_of, penmap = fit["banks"].copy(), fit["bank_of"], fit["penmap"]
    cen = np.load(D.M2B / "sprites" / "census.npz")
    spal = cen["spal_m2"].astype(np.int64)
    Rn = pickle.load(open(D.M2B / "l1l4" / "runs.pkl", "rb"))
    used = np.zeros((A.WIN_H, 16), bool)                  # bank 3's entries shown by the other sprites, by window line
    carw = {}                                             # (palette, pen) -> the car's pixels
    ticks, low = 0, 0
    for run in ("m2n", "m2q"):
        for t in sorted(Rn[run]):
            cx, cy, s, cl, kk = Rn[run][t]
            if not any(k in ("car", "light") for k in kk):
                continue
            ticks += 1
            for (code, p, fx, fy, x, y), k in zip(cl, kk):
                pens = L.pens(code, fx, fy)
                if k in ("car", "light"):
                    for q, n in zip(*np.unique(pens[pens > 0], return_counts=True)):
                        carw[(int(p), int(q))] = carw.get((int(p), int(q)), 0) + int(n)
                    if (pens > 0).any():
                        low = max(low, y - A.WIN_TOP + int(np.nonzero(pens.any(1))[0].max()))
                    continue
                if k == "prop" or bank_of[p] != 3 or x < -15 or x > 255:
                    continue
                for r in range(16):
                    ln = y - A.WIN_TOP + r
                    if 0 <= ln < A.WIN_H:
                        row = pens[r][pens[r] > 0]
                        used[ln, penmap[p][row]] = True
    on_car = used[CAR[0]:CAR[1]].any(0)
    free = [e for e in range(1, 16) if not on_car[e]]
    above = {e: [int(ln) for ln in range(CAR[0] - ABOVE, CAR[0]) if used[ln, e]] for e in free}
    shared = [e for e in range(1, 16) if e not in free]
    keys = sorted(carw)
    cols = np.array([spal[p * 16 + q] for p, q in keys], np.int64)
    w = np.array([carw[k] for k in keys], np.float64)
    u, inv = np.unique(cols, axis=0, return_inverse=True)
    wu = np.zeros(len(u))
    np.add.at(wu, inv.ravel(), w)
    best = min((V.fit_bank(u, wu, len(free), fixed5=banks[3, shared], restarts=8, seed=s) for s in M.SEEDS),
               key=lambda r: r[1])
    car_bank = banks[3].copy()
    car_bank[free] = best[0]
    near = V.nearest(cols, car_bank[1:]) + 1
    pm = {k: int(e) for k, e in zip(keys, near)}
    figs = V.figures(cols, w, car_bank[near])
    swapped = sorted({e for e in pm.values() if e in free})
    # the HUD's bottom swaps on stretch A (item 2): an entry the car shows, written before the car's last line
    hs = json.load(open(M.OUT / "hud_swaps.json"))["stretches"]["A"]
    car_entries = {(3, e) for e in pm.values()}
    clash = [s_ for s_ in hs["bot"]["swap_lines"] if tuple(int(v) for v in s_[0].split(":")) in car_entries and s_[1] <= low]
    early = min(s_[1] for s_ in hs["bot"]["swap_lines"]) if hs["bot"]["swap_lines"] else None
    top = {(e["bank"], e["entry"]) for e in hs["top"]["entries"]}
    bot = {(e["bank"], e["entry"]) for e in hs["bot"]["entries"]}
    blank = top | bot | {(3, e) for e in swapped}
    # the cells: the car's frames as map 1's generator reads them (palette 5; the light's own palette on its piece)
    cells = sprite_cells(zip_path)
    fs = MK.frame_set(prog, 0x19)[:4]
    recs, cid = [], {}
    for at in fs:
        pcs = MK.mxc06_cells(MK.enemy_ents(prog, at, False, 5), 0, 0)[::-1]
        r = []
        for code, p, fx, fy, x, y, fl in pcs:
            k = (code % len(cells), int(p))
            cid.setdefault(k, len(cid))
            r.append((cid[k], int(fx), int(fy), int(fl), int(x), int(y)))
        recs.append(r)
    imgs = np.zeros((len(cid), 16, 16), np.uint8)
    miss = set()
    for (code, p), i in cid.items():
        pens = cells[code]
        for q in np.unique(pens[pens > 0]):
            e = pm.get((p, int(q)))
            if e is None:                         # a pen the runs never showed: its nearest in the car's bank
                e = int(V.nearest(spal[p * 16 + int(q)][None], car_bank[1:])[0]) + 1
                miss.add((p, int(q)))
            imgs[i][pens == q] = e
    res = {"car_ticks": ticks, "car_lowest_window_line": low, "bank3_free_on_car_lines": free, "bank3_shared": shared,
           "swapped_entries": swapped, "swap_colours5": {e: car_bank[e].tolist() for e in swapped},
           "free_above_144_by_entry": {e: (not above[e]) for e in free}, "lines_used_above_144": above,
           "figures": figs, "pens": {f"{p}:{q}": e for (p, q), e in pm.items()},
           "pens_never_shown": sorted(miss), "cells": len(cid),
           "cells_by_palette": {int(p): sum(1 for (c, pp) in cid if pp == p) for p in sorted({pp for _, pp in cid})},
           "hud_A_bottom": {"first_swap_line": early, "entries_the_car_shows_written_by_its_last_line": clash},
           "blank_writes": {"hud_top": len(top), "hud_bottom_put_back": len(bot), "car_put_back": len(swapped),
                            "distinct": len(blank), "map1_blank_run": 27}}
    np.savez_compressed(M.OUT / "car.npz", bank3=car_bank, swapped=np.array(swapped), cells=imgs,
                        keys=np.array(sorted(cid, key=cid.get)), recs=np.array(json.dumps(recs)))
    M.dump(res, M.RUNS / "car.json")
    M.progress(f"m2f item 3: done: {ticks} ticks, free {free}, swapped {swapped}, above-144 free "
               f"{res['free_above_144_by_entry']}, figures {figs}, cells {len(cid)}, HUD clash {clash}, blank "
               f"{res['blank_writes']}")


if __name__ == "__main__":
    main(sys.argv)
