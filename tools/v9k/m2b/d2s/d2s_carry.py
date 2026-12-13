#!/usr/bin/env python3
"""Step d2s, item 6 (what L5 carries over from L1, checked once) and the police car's whole-frame bank (item 4).

    M2B_RUNS=... D2S_RUNS=... V9K_MAP=2 ~/.venvs/msxports/bin/python -I tools/v9k/m2b/d2s/d2s_carry.py   (after d2s_refit.py)

- The street's depth under T1 with list 4's order (m2b's synth/m2b_depth.py street(), rule "order") at m2n ticks
  248-254 and m2q tick 249 (the explosions over the rubble and a shot's flash): the window's pixels whose source differs
  from the arcade's list order. L5 changes colours only, so the depth is L1's.
- The lines over 16: d2s_sprites.py's figures (with the HUD's sprites, and with the top group moved to layer A).
- The ROM: l1l4_rom.py's pattern and column counts (its functions) on the best bank-0 way's layer images (bank0.npz,
  bank0.json's "best"): layer B the scenery alone (the car leaves B under item 4's way (b)), layer A the props; plus
  the scenes' banks (L5c's, or L5b's one bank), and the car's
  cells and its light's phases as sprite cells (16 x 16 at 4 bits, 128 B each, one facing).
- The car's whole-frame bank: per refit (refit.json), the sprite banks none of whose palettes shows anywhere in the
  window while the car is on screen (m2n ticks 1-107, m2q 1-86): such a bank can take the car's 10 colours for the
  frames it shows, with no raster swap. Also the palettes on the car's lines and the 10 lines either side.
Writes D2S_RUNS/carry.json.
"""
import json
import pickle
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d2scommon as D  # noqa: E402

A, V = D.A, D.V
import arena as R  # noqa: E402
import m2b_depth as MD  # noqa: E402
import l1l4_rom as LR  # noqa: E402
import l1l4common as L  # noqa: E402

DEPTH_TICKS = {"m2n": range(248, 255), "m2q": (249,)}
CAR_LINES = (144, 188)
SWAP_MARGIN = 10                     # one entry a line: 10 entries take 10 lines before the car's first and after its last


def depth():
    out = {}
    for run, ticks in DEPTH_TICKS.items():
        tk = V.read_ticks(A.CAPS[run])
        for t in ticks:
            ents = tk[t][2]
            cells, _ = R.tick_cells(ents)
            l4 = MD.list4(cells, ents)
            arc = R.arcade_label(cells)
            r = {}
            for rule in ("front", "order"):
                lab_ = MD.street(cells, l4, rule)
                r[rule] = int((lab_ != arc)[R.ROW0:R.ROW1].sum())
            r["list4_cells"] = int(sum(l4))
            r["prop_cells"] = sum(1 for c in cells if c[1] == "prop")
            out[f"{run} {t}"] = r
    return out


def rom():
    world = A.load_world()
    Ld, lj = D.l1l4_layers()
    b0 = np.load(D.RUNS / "bank0.npz")
    bj = json.load(open(D.RUNS / "bank0.json"))
    seen = world["seen"]
    H, W = D.H, D.W
    keep_seen = seen.reshape(H // 8, 8, W // 8, 8).any((1, 3))
    k = {"L5a": "a", "L5b": "b", "L5c": "c"}[bj["best"]]
    idxB = b0[f"idxB_{k}"].astype(np.int64)
    idxA = b0[f"idxA_{k}"].astype(np.int64)
    pb, nb = LR.patterns(idxB, keep_seen)
    bB, cB = LR.vram_rows(pb), LR.columns(nb)
    prop_m = Ld["prop_mask"]
    keepA = prop_m.reshape(H // 8, 8, W // 8, 8).any((1, 3))
    pa, na = LR.patterns(idxA, keepA)
    bA = LR.vram_rows(pa)
    used = [c for c in range(W // 8) if na[:, c].any()]
    cAs = LR.columns(na, used)
    cA = LR.columns(na)
    scenes = np.asarray(bj["L5c_banks"], np.int64) if k == "c" else np.zeros((1, 16, 3), np.int64)
    scene_bytes = int(scenes.size)                       # the scenes' banks: n x 16 entries x 3 bytes (5-bit R, G, B)
    # the car's cells and its light's phases (MAME's lists: the car's and the light's codes over the car's ticks)
    Rn = pickle.load(open(D.M2B / "l1l4" / "runs.pkl", "rb"))
    car_codes, light_codes = set(), set()
    for run in ("m2n", "m2q"):
        for t in sorted(Rn[run]):
            cx, cy, s, cl, kk = Rn[run][t]
            for (code, p, fx, fy, x, y), k in zip(cl, kk):
                if k == "car":
                    car_codes.add((code, p, fx, fy))
                elif k == "light":
                    light_codes.add((code, p, fx, fy))
    car_cells = len({c for c in car_codes})
    light_cells = len({c for c in light_codes})
    sprite_bytes = 128 * (car_cells + light_cells)
    res = {"layer_B": {"patterns": len(pb), "pattern_bytes": len(bB), "pattern_banks": LR.banks(len(bB)),
                       "pattern_zx0": LR.packed(bB), "column_bytes": len(cB), "column_banks": LR.banks(len(cB)),
                       "column_zx0": LR.packed(cB)},
           "layer_A": {"patterns": len(pa), "cells": int(keepA.sum()), "pattern_bytes": len(bA),
                       "pattern_banks": LR.banks(len(bA)), "pattern_zx0": LR.packed(bA), "used_columns": len(used),
                       "used_column_bytes": len(cAs), "used_column_banks": LR.banks(len(cAs)),
                       "column_zx0": LR.packed(cA), "names_nonzero": int((na > 0).sum())},
           "scene_banks_bytes": scene_bytes,
           "bank0_way": bj["best"],
           "scene_rewrites_bytes": int(sum(s.get("bytes_at_next_cut", 0) for s in bj["L5c_scenes"])) if k == "c" else 0,
           "car_sprite_cells": car_cells, "light_sprite_cells": light_cells, "car_sprite_bytes": sprite_bytes}
    raw = len(bB) + len(cB) + len(bA) + len(cAs)
    zx = res["layer_B"]["pattern_zx0"] + res["layer_B"]["column_zx0"] + res["layer_A"]["pattern_zx0"] + \
        res["layer_A"]["column_zx0"]
    res["total"] = {"raw_bytes": raw, "raw_banks": res["layer_B"]["pattern_banks"] + res["layer_B"]["column_banks"] +
                    res["layer_A"]["pattern_banks"] + res["layer_A"]["used_column_banks"],
                    "zx0_bytes": zx, "zx0_banks_one_blob": LR.banks(zx),
                    "with_scenes_and_car_raw_bytes": raw + scene_bytes + sprite_bytes,
                    "with_scenes_and_car_zx0_bytes_upper": zx + scene_bytes + sprite_bytes}
    res["L1_m2b"] = json.load(open(D.M2B / "l1l4" / "rom.json"))["total_L1"]
    res["L4t_m2b"] = "75,520 B raw (12 banks), 20,435 B ZX0 (m2b.md 3.4)"
    return res


def car_bank():
    """The palettes the window shows while the car is on screen, and the sprite banks free of them, per refit."""
    Rn = pickle.load(open(D.M2B / "l1l4" / "runs.pkl", "rb"))
    whole, near, on = set(), set(), set()
    span = {}                                        # palette -> [first, last] window line shown in the car's ticks
    nt = 0
    for run in ("m2n", "m2q"):
        for t in sorted(Rn[run]):
            cx, cy, s, cl, kk = Rn[run][t]
            if not any(k in ("car", "light") for k in kk):
                continue
            nt += 1
            for (code, p, fx, fy, x, y), k in zip(cl, kk):
                if k in ("prop", "car", "light") or x < -15 or x > 255:
                    continue
                y0 = y - A.WIN_TOP
                if y0 + 16 <= 0 or y0 >= A.WIN_H:
                    continue
                c = L.pens(code, fx, fy)
                rows = [r for r in range(16) if 0 <= y0 + r < A.WIN_H and (c[r] > 0).any()]
                if not rows:
                    continue
                whole.add(p)
                lines = [y0 + r for r in rows]
                sp = span.setdefault(int(p), [A.WIN_H, -1])
                sp[0], sp[1] = min(sp[0], min(lines)), max(sp[1], max(lines))
                if any(CAR_LINES[0] - SWAP_MARGIN <= ln < CAR_LINES[1] + SWAP_MARGIN for ln in lines):
                    near.add(p)
                if any(CAR_LINES[0] <= ln < CAR_LINES[1] for ln in lines):
                    on.add(p)
    rj = json.load(open(D.RUNS / "refit.json"))
    Ld, _ = D.l1l4_layers()
    lpix = np.concatenate([im[m] for im, m in zip(Ld["light_img"], Ld["light_mask"])])
    u, w = A.colours_of(np.concatenate([Ld["car_rgb"][Ld["car_mask"]], lpix]))
    out = {"car_ticks": nt, "palettes_in_window": sorted(whole), "palettes_on_car_lines": sorted(on),
           "palettes_on_car_lines_and_10_either_side": sorted(near), "palette_line_span": span, "refits": {}}
    for name, rf in rj["refits"].items():
        a = {int(p): int(b) for p, b in rf["assign_v9990_banks"].items()}
        free_whole = [b for b in (1, 2, 3) if not any(a.get(p) == b for p in whole)]
        free_near = [b for b in (1, 2, 3) if not any(a.get(p) == b for p in near)]
        free_on = [b for b in (1, 2, 3) if not any(a.get(p) == b for p in on)]
        below = [b for b in (1, 2, 3) if not any(a.get(p) == b and span[p][1] >= CAR_LINES[0] - SWAP_MARGIN
                                                  for p in span)]
        out["refits"][name] = {"banks_free_in_window": free_whole, "banks_free_on_car_lines_and_margin": free_near,
                               "banks_free_on_car_lines": free_on,
                               "banks_free_from_line_134_to_the_window_end": below}
        # the car in one sprite bank: its entries free on the car's lines (refit.json, observed) take the car's
        # colours by a swap, the others stay the characters' and the car shares them
        shared = {}
        for b, fr in rf["car_free_on_its_lines"]["observed"].items():
            b = int(b)
            bank = np.array(rf["banks5"][b - 1], np.int64)
            keep = [e for e in range(1, 16) if e not in fr]
            if not fr:
                continue
            m = A.fit_bank(u, w, k=len(fr), fixed5=bank[np.array(keep) - 1] if keep else ())
            shared[b] = {"free": len(fr), "mean_dE": m["mean_dE"], "p95_dE": m["p95_dE"],
                         "max_dE": m["figures"]["max_dE"], "breaks_pct": m["breaks_pct"]}
        out["refits"][name]["car_in_one_bank_shared"] = shared
    return out


def main():
    D.progress("item 6 (carry-over) and the car's bank: start")
    res = {"depth": depth()}
    D.progress(f"item 6: depth {res['depth']}")
    res["car_bank"] = car_bank()
    D.progress(f"item 4: the car's bank {res['car_bank']['refits']}")
    sj = json.load(open(D.RUNS / "sprites.json"))
    res["lines_over16"] = sj["lines_over16"]
    res["rom"] = rom()
    D.progress(f"item 6: ROM {res['rom']['total']}")
    json.dump(res, open(D.RUNS / "carry.json", "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "lines_over16"}, indent=1))
    D.progress("item 6: done")


if __name__ == "__main__":
    main()
