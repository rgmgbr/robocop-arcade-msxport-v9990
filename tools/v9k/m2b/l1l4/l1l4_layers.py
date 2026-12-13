#!/usr/bin/env python3
"""Step m2b, part l1l4: designs L1 and L4's layers and colours on the streets (stretches A-E).

    V9K_MAP=2 ~/.venvs/msxports/bin/python -I tools/v9k/m2b/l1l4/l1l4_layers.py

L1: the scenery (the front tile layer) in layer B with bank 0 (entry 0 black, the backdrop); the props ($0B rubble,
palette 13; $0A railings, palette 14) in layer A with bank 1 (index 0 transparent); the police car $19 into layer B.
L4: as L1, and the scenery's 8 x 8 cells at 16 px or more from every prop's 16 x 16 box go into layer A where bank 1's
entries left by the props show them better (a moved cell's pixel takes bank 1's nearest entry, or index 0 and layer B's
colour beneath, whichever is nearer); the car into layer A by the same rule (it is 176 px from the nearest prop).
The props are still (V: 38 cell places, one picture each, in both runs; 16-px aligned), so layer A holds them as tiles.

Writes $M2B_RUNS/l1l4/layers.npz and layers.json: the world images (props, car, light), the banks, each world
pixel's shown 5-bit colour under L1 and L4, the stretch masks, and the figures by stretch.
"""
import json
import pickle
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import l1l4common as L  # noqa: E402

A, V = L.A, L.V
X0, Y0 = 256, 256
GAP = 16                     # L4: a scenery cell goes to layer A only at 16 px or more from every prop box (a 16 x 16
                             # piece meeting a box reaches 15 px past it)


def world_props(R, pal):
    """The props', the car's and the light's world images from both runs' lists (classes from l1l4common)."""
    H, W = 512, 1280
    img = {k: np.zeros((H, W, 3), np.uint8) for k in ("prop", "car")}
    msk = {k: np.zeros((H, W), bool) for k in ("prop", "car")}
    ppal = np.full((H, W), -1, np.int16)
    boxes, light = {}, {}
    life = {}
    for run, d in R.items():
        for t, (cx, cy, s, cl, kk) in d.items():
            for (code, p, fx, fy, x, y), k in zip(cl, kk):
                wx, wy = cx + x, cy + y
                if k in ("prop", "car"):
                    c = L.pens(code, fx, fy)
                    for r in range(16):
                        for q in range(16):
                            if c[r, q]:
                                img[k][wy + r - Y0, wx + q - X0] = pal[256 + 16 * p + int(c[r, q])]
                                msk[k][wy + r - Y0, wx + q - X0] = True
                                if k == "prop":
                                    ppal[wy + r - Y0, wx + q - X0] = p
                    if k == "prop":
                        boxes[(wx, wy)] = p
                        life.setdefault(run, {}).setdefault((wx, wy), [t, t])
                        life[run][(wx, wy)][1] = t
                elif k == "light":
                    light.setdefault(code, (wx, wy, fx, fy, p))
    return img, msk, ppal, boxes, light, life


def stretch_masks(world):
    """Per stretch A-F: the world pixels window A shows in some frame of the stretch (m2n and m2q)."""
    out = {}
    for si, sn in enumerate(L.SNAMES):
        m = np.zeros(world["rgb"].shape[:2], bool)
        for run in ("m2n", "m2q"):
            tab, _ = A.frames(run)
            for wx, wy in np.unique(tab[tab[:, 8] == si][:, 4:6], axis=0):
                m[max(0, wy - Y0):max(0, wy - Y0 + A.WIN_H), max(0, wx - X0):max(0, wx - X0 + 256)] = True
        out[sn] = m
    return out


def figs(src8, dst5):
    """The figures of pixels src8 (n, 3) shown as dst5 (n, 3): colours shown, mean and p95 dE, K3b's breaks."""
    if len(src8) == 0:
        return None
    key = np.concatenate([src8.astype(np.int64), dst5.astype(np.int64)], 1)
    u, w = np.unique(key, axis=0, return_counts=True)
    f = V.figures(u[:, :3], w.astype(np.float64), u[:, 3:])
    b = A.breaks(u[:, :3], w, u[:, 3:])
    return {"pixels": int(len(src8)), "colours": int(len(np.unique(src8, axis=0))),
            "colours_shown": int(len(np.unique(dst5, axis=0))), "mean_dE": f["mean_dE"], "p95_dE": f["p95_dE"],
            "max_dE": f["max_dE"], "over15_pct": f["over15_pct"], "breaks_pct": b[0], "hue_pct": b[1], "light_pct": b[2]}


def de_of(src8, dst5):
    la, lb = V.lab(src8.astype(np.float64)), V.lab(V.shown(dst5.astype(np.float64)))
    return np.sqrt(((la - lb) ** 2).sum(-1))


def nearest_map(src8, bank5):
    """Each pixel's nearest bank entry (by unique colours)."""
    u, inv = np.unique(src8.reshape(-1, 3), axis=0, return_inverse=True)
    return V.nearest(u, bank5)[inv.reshape(-1)]


def main():
    L.progress("layers: start")
    R = pickle.load(open(L.OUT / "runs.pkl", "rb"))
    world = A.load_world()
    pal = A.palette(A.CAPS["m2n"])
    pq = A.palette(A.CAPS["m2q"])
    same_pal = bool((pal == pq).all())
    img, msk, ppal, boxes, light, life = world_props(R, pal)
    sm = stretch_masks(world)
    op = world["opaque"]
    bank0 = world["bank"].copy()                     # L1's layer B: the base conversion (16 x 3: 0 black + 15)
    res = {"palettes_equal_m2n_m2q": same_pal, "prop_cells": len(boxes),
           "prop_cells_by_pal": {int(p): sum(1 for v in boxes.values() if v == p) for p in (13, 14)},
           "light_phases": {int(k): v[:2] for k, v in light.items()}}
    # --- the props' colours: bank 1, index 0 transparent; every prop pixel once
    psrc = img["prop"][msk["prop"]]
    u, w = A.colours_of(psrc)
    u5 = np.unique(V.to5(u), axis=0)
    res["props_colours8"], res["props_colours5"] = int(len(u)), int(len(u5))
    curve = {}
    for k in range(4, 16):
        r = A.fit_bank(u, w, k=k, fixed5=())
        curve[k] = {"mean_dE": r["mean_dE"], "p95_dE": r["p95_dE"], "max_dE": r["figures"]["max_dE"],
                    "breaks_pct": r["breaks_pct"], "bank5": r["bank5"].tolist()}
    res["props_fit_curve"] = {k: {q: v for q, v in c.items() if q != "bank5"} for k, c in curve.items()}
    # the default: the fewest entries with no break and mean dE <= 1.0 and max <= 8 (I: the props' colours kept as
    # near as the HUD's; the rest are the sprites' spares)
    kdef = next((k for k in range(4, 16) if curve[k]["breaks_pct"] == 0 and curve[k]["mean_dE"] <= 1.0
                 and curve[k]["max_dE"] <= 8.0), 15)
    res["props_k"] = kdef
    pbank = np.array(curve[kdef]["bank5"], np.int64)            # bank 1's entries 1..kdef
    bank1 = np.zeros((16, 3), np.int64)
    bank1[1:1 + kdef] = pbank
    # --- the car and its light (L1: into layer B, bank 0)
    car_m = msk["car"].copy()
    car_rgb = img["car"].copy()
    lph = []
    for code, (wx, wy, fx, fy, p) in sorted(light.items()):
        c = L.pens(code, fx, fy)
        ph = np.zeros((16, 16, 3), np.uint8)
        pm = c > 0
        for r in range(16):
            for q in range(16):
                if c[r, q]:
                    ph[r, q] = pal[256 + 16 * p + int(c[r, q])]
        lph.append((code, wx, wy, ph, pm))
    # L1, shown colours of every world pixel: the scenery by bank 0 (base indices), the car over it in layer B
    show1 = bank0[world["idx"]].copy()                       # (512, 1280, 3) 5-bit
    # the car in B: its pixels take bank 0's nearest entry (one bank for the course: the base's, unchanged)
    cidx = nearest_map(car_rgb[car_m], bank0)
    car_show_b0 = bank0[cidx]
    res["car"] = {"pixels": int(car_m.sum()), "box": [int(v) for v in (np.where(car_m.any(0))[0].min() + X0,
                                                                         np.where(car_m.any(1))[0].min() + Y0,
                                                                         np.where(car_m.any(0))[0].max() + X0 + 1,
                                                                         np.where(car_m.any(1))[0].max() + Y0 + 1)]}
    lpix = np.concatenate([ph[pm] for (_, _, _, ph, pm) in lph])
    allcar = np.concatenate([car_rgb[car_m], lpix])
    res["car"]["colours8_with_light"] = int(len(np.unique(allcar, axis=0)))
    res["car"]["colours5_with_light"] = int(len(np.unique(V.to5(allcar), axis=0)))
    res["car"]["L1_in_B_base_bank0"] = figs(allcar, bank0[nearest_map(allcar, bank0)])
    # the car's cameras: the frames whose window shows a car pixel; bank 0's entries the scenery leaves free on the car's
    # lines there (a raster swap at its first line, as K3p's V9_CAR_IL on map 1)
    cy0, cy1 = res["car"]["box"][1], res["car"]["box"][3]
    cams = set()
    for run in ("m2n", "m2q"):
        tab, _ = A.frames(run)
        for wx, wy in np.unique(tab[:, 4:6], axis=0):
            if wx < res["car"]["box"][2] and wx + 256 > res["car"]["box"][0] and wy < cy1 and wy + A.WIN_H > cy0:
                cams.add((int(wx), int(wy)))
    used = np.zeros(16, bool)
    for wx, wy in cams:
        sub = world["idx"][cy0 - Y0:cy1 - Y0, max(0, wx - X0):wx - X0 + 256]
        sub_car = car_m[cy0 - Y0:cy1 - Y0, max(0, wx - X0):wx - X0 + 256]
        used[np.unique(sub[~sub_car])] = True
    free_car = [e for e in range(1, 16) if not used[e]]
    res["car"]["cameras"] = [min(c[0] for c in cams), max(c[0] for c in cams)] if cams else None
    res["car"]["lines_world"] = [cy0, cy1 - 1]
    res["car"]["window_lines"] = sorted({cy0 - wy for _, wy in cams} | {cy1 - 1 - wy for _, wy in cams})
    res["car"]["bank0_free_on_its_lines"] = free_car
    if free_car:
        # the car's colours in bank 0's entries free on its lines (fitted) plus the scenery's entries shown there
        keep = [e for e in range(16) if e not in free_car]
        fr = A.fit_bank(*A.colours_of(allcar), k=len(free_car), fixed5=bank0[keep])
        carbank = np.zeros((16, 3), np.int64)
        carbank[keep] = bank0[keep]
        carbank[free_car] = fr["bank5"][len(keep):]
        res["car"]["L1_in_B_swap"] = {"entries": free_car, "colours5": carbank[free_car].tolist(),
                                      "mean_dE": fr["mean_dE"], "p95_dE": fr["p95_dE"],
                                      "max_dE": fr["figures"]["max_dE"], "breaks_pct": fr["breaks_pct"]}
    else:
        carbank = bank0
    show1[car_m] = carbank[nearest_map(car_rgb[car_m], carbank)]
    # --- L4: the scenery cells at GAP px or more from every prop box go into layer A where bank 1's spare entries
    # show them better
    H, W = op.shape
    near = np.zeros((H, W), bool)                         # within GAP - 1 px of a prop box (Chebyshev)
    for (wx, wy) in boxes:
        a0, a1 = max(0, wy - Y0 - (GAP - 1)), min(H, wy - Y0 + 16 + (GAP - 1))
        b0, b1 = max(0, wx - X0 - (GAP - 1)), min(W, wx - X0 + 16 + (GAP - 1))
        near[a0:a1, b0:b1] = True
    cell_near = near.reshape(H // 8, 8, W // 8, 8).any((1, 3))
    seen = world["seen"]
    elig = ~cell_near & seen.reshape(H // 8, 8, W // 8, 8).any((1, 3))
    base_de = np.zeros((H, W))
    m = op & seen
    base_de[m] = de_of(world["rgb"][m], bank0[world["idx"]][m])
    car_de = np.zeros((H, W))
    car_de[car_m] = de_of(car_rgb[car_m], car_show_b0)
    res["L4"] = {"gap_px": GAP, "cells_eligible": int(elig.sum()),
                 "cells_seen": int(seen.reshape(H // 8, 8, W // 8, 8).any((1, 3)).sum()), "variants": {}}
    tgt = world["rgb"].copy()
    tgt[car_m] = car_rgb[car_m]
    allm = (m | car_m)
    de1 = np.zeros((H, W))
    de1[allm] = de_of(tgt[allm], show1[allm])
    el_px = np.repeat(np.repeat(elig, 8, 0), 8, 1)
    variants = {}
    for k4 in (15, 11, 8):
        # bank 1: the props' k4 entries (fitted to the props alone), the other 15 - k4 fitted to the eligible cells'
        # pixels (the scenery and the car), weighted by the square of their dE under L1
        pb = np.array(curve[k4]["bank5"], np.int64)
        m_free = 15 - k4
        b1 = np.zeros((16, 3), np.int64)
        b1[1:1 + k4] = pb
        show4 = show1.copy()
        moved = np.zeros((H // 8, W // 8), bool)
        if m_free:
            srcm = el_px & allm
            key = np.concatenate([tgt[srcm], np.minimum(np.round(de1[srcm]), 40)[:, None].astype(np.uint8)], 1)
            uu, ww = np.unique(key, axis=0, return_counts=True)
            cols, inv = np.unique(uu[:, :3], axis=0, return_inverse=True)
            wt = np.zeros(len(cols))
            np.add.at(wt, inv.reshape(-1), ww * np.maximum(uu[:, 3].astype(np.float64), 0.25) ** 2)
            fr = A.fit_bank(cols, wt, k=m_free, fixed5=pb)
            b1[1:] = fr["bank5"]
            cand = np.zeros_like(show1)
            dA = np.full((H, W), 1e9)
            cand[allm] = b1[nearest_map(tgt[allm], b1[1:]) + 1]
            dA[allm] = de_of(tgt[allm], cand[allm])
            use_a = allm & (dA < de1)
            gain = (de1 - np.where(use_a, dA, de1)).reshape(H // 8, 8, W // 8, 8).sum((1, 3))
            moved = elig & (gain > 8.0)               # I: a cell is worth a pattern when its 64 pixels gain over dE 8 in all
            sel = np.repeat(np.repeat(moved, 8, 0), 8, 1) & use_a
            show4[sel] = cand[sel]
        variants[k4] = (show4, moved, b1, pb)
        res["L4"]["variants"][k4] = {"props_entries": k4, "scenery_entries": m_free, "cells_moved": int(moved.sum()),
                                     "bank1": b1.tolist()}
    K4MAIN = 8                                       # the L4 variant the previews and the ROM figures use
    show4, moved, bank1, _ = variants[K4MAIN]
    res["L4"]["main_variant"] = K4MAIN
    res["L1"] = {"bank0": bank0.tolist(), "bank1": np.concatenate([[[0, 0, 0]], pbank,
                                                                  np.zeros((15 - kdef, 3), np.int64)]).tolist(),
                 "bank1_spare_entries": list(range(1 + kdef, 16)), "props_entries": kdef}
    # --- the figures by stretch (each world pixel once over the stretch's frames)
    by = {}
    for sn in "ABCDE":
        sm_s = sm[sn]
        e = {}
        scen = sm_s & op & ~car_m
        e["scenery_L1"] = figs(world["rgb"][scen], show1[scen])
        e["scenery_perstretch_bank"] = None
        if scen.any():
            uu, ww = A.colours_of(world["rgb"][scen])
            r = A.fit_bank(uu, ww, 15)
            e["scenery_perstretch_bank"] = {q: r[q] for q in ("colours_shown", "mean_dE", "p95_dE", "breaks_pct")}
        pm = sm_s & msk["prop"]
        cm = sm_s & car_m
        e["car_L1"] = figs(car_rgb[cm], show1[cm]) if cm.any() else None
        for k4, (sh, mv, b1, pb) in variants.items():
            e[f"scenery_L4_k{k4}"] = figs(world["rgb"][scen], sh[scen])
            e[f"props_k{k4}"] = figs(img["prop"][pm], pb[nearest_map(img["prop"][pm], pb)]) if pm.any() else None
            e[f"car_L4_k{k4}"] = figs(car_rgb[cm], sh[cm]) if cm.any() else None
            e[f"cells_in_A_L4_k{k4}"] = int((mv & sm_s.reshape(H // 8, 8, W // 8, 8).any((1, 3))).sum())
        by[sn] = e
    res["by_stretch"] = by
    np.savez_compressed(L.OUT / "layers_L4.npz", **{f"show4_k{k}": v[0].astype(np.uint8) for k, v in variants.items()},
                        **{f"moved_k{k}": v[1] for k, v in variants.items()},
                        **{f"bank1_k{k}": v[2] for k, v in variants.items()})
    np.savez_compressed(L.OUT / "layers.npz", prop_rgb=img["prop"], prop_mask=msk["prop"], prop_pal=ppal,
                        car_rgb=car_rgb, car_mask=car_m, show1=show1.astype(np.uint8), show4=show4.astype(np.uint8),
                        moved=moved, elig=elig, bank0=bank0, bank1_L1=np.array(res["L1"]["bank1"]),
                        bank1_L4=bank1, boxes=np.array([(x, y, p) for (x, y), p in sorted(boxes.items())]),
                        light=np.array([(c, x, y) for (c, x, y, _, _) in lph]),
                        light_img=np.array([ph for (_, _, _, ph, _) in lph]),
                        light_mask=np.array([pm for (_, _, _, _, pm) in lph]),
                        **{f"stretch_{k}": v for k, v in sm.items()})
    pickle.dump({"life": life}, open(L.OUT / "prop_life.pkl", "wb"))
    json.dump(res, open(L.OUT / "layers.json", "w"), indent=1, default=int)
    L.progress("layers: done")
    print(json.dumps({k: v for k, v in res.items() if k not in ("props_fit_curve", "L1", "by_stretch")}, default=int)[:3000])
    print("props curve", json.dumps(res["props_fit_curve"], default=int))
    for sn, e in by.items():
        print(sn, json.dumps(e, default=int))


if __name__ == "__main__":
    main()
