#!/usr/bin/env python3
"""Step m2b, part "l2l3": the scenery's banks of the designs L2 and L3 and their figures by stretch (2026-12-12).

    V9K_MAP=2 python3 -I tools/v9k/m2b/l2l3/l2l3fit.py        (from the clone's root; after l2l3cells.py)

- L3: the scenery in layer A, one bank of 15 (index 0 clear over the empty layer B: the black backdrop). (i) the base
  conversion (build/v9k/map2: the props as sprites); (ii) the props ($0A, $0B, from MAME's lists) drawn into A over the
  scenery and the bank refitted with them (the MSX2 edition's look: the boots over the rubble); (ii+car) the police car
  $19 drawn in as well.
- L2: the scenery split over the layers cell by cell: each 8 x 8 cell of the 64 x 64 rings wholly in layer A (bank 1)
  or wholly in layer B (bank 0); in both banks index 0 is black (B's entry 0 is the backdrop, A's clear over B's empty
  pattern). The two banks and the cells' split by alternation (each bank refitted to its cells' colours, each cell to
  the bank that shows it best), from several starts. L2p, for comparison: every pixel from either bank (A over B: a cell
  may need a pattern in both layers), i.e. one fit of 30 + black.
- Each design once over the whole course (one pair of banks: map 2's palette never changes), and L2 also with a pair
  per stretch (scene = stretch: an upper bound, the cuts' constraint left out).
The figures (each world pixel window A shows in the stretch's frames of m2n and m2q once, opaque only): l2l3com's
measure_px (v9conv.figures and K3b's guards). Writes $M2B_RUNS/l2l3/fits.npz and fits.json.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from l2l3com import A, V, OUT, ST, PROP_PALS, CAR_PAL, CAR_LIGHT_PAL, measure_px, cost_to_bank, fit, stretch_masks, progress, positions  # noqa: E402

BLACK = ((0, 0, 0),)


def world_props(world):
    """The props' (and the car's) pixels drawn into the world: {name: (mask, rgb)} in the world's array co-ordinates."""
    P = np.load(OUT / "props_px.npz")
    a = np.concatenate([P["m2n"], P["m2q"]])
    x0, y0 = world["box"][:2]
    H, W = world["rgb"].shape[:2]
    out = {}
    for name, pals in (("props", PROP_PALS), ("car", (CAR_PAL,)), ("light", (CAR_LIGHT_PAL,))):
        b = a[np.isin(a[:, 6], pals)]
        m = np.zeros((H, W), bool)
        rgb = np.zeros((H, W, 3), np.uint8)
        yy, xx = b[:, 2] - y0, b[:, 1] - x0
        ok = (yy >= 0) & (yy < H) & (xx >= 0) & (xx < W)
        m[yy[ok], xx[ok]] = True
        rgb[yy[ok], xx[ok]] = b[ok, 3:6]
        out[name] = (m, rgb)
    return out


def uniq(rgb, mask):
    u, inv = np.unique(rgb.reshape(-1, 3), axis=0, return_inverse=True)
    inv = inv.reshape(mask.shape)
    return u, inv


def shown_of(bank5, u, inv, mask):
    """The 5-bit colour shown at each world pixel (nearest entry of bank5); 0 off the mask."""
    near = V.nearest(u, bank5)
    out = bank5[near][inv]
    out[~mask] = 0
    return out, near[inv]


def l2_cells(world, seen_op, k=15, iters=8, restarts=4, forced=None):
    """L2's cell-by-cell split: returns (bank0 (16, 3), bank1 (16, 3), group per cell (64, 160): 0 = layer B, 1 = A)."""
    rgb, op = world["rgb"], world["opaque"]
    Hh, Ww = op.shape
    u, inv = uniq(rgb, op)
    cell = (np.arange(Hh)[:, None] // 8) * (Ww // 8) + (np.arange(Ww)[None, :] // 8)
    nc = (Hh // 8) * (Ww // 8)
    Hs = np.zeros((nc, len(u)))
    np.add.at(Hs, (cell[seen_op], inv[seen_op]), 1)
    Ha = np.zeros((nc, len(u)))
    np.add.at(Ha, (cell[op], inv[op]), 1)
    labu = V.lab(u.astype(np.float64))
    # starts: (a) the tile palettes in two groups by their mean colour, (b) the cells' mean lightness split at the
    # median, (c) a fit of 30 + black split in two by lightness
    pals = world["pals"]
    pal_of_cell = np.zeros(nc, np.int64)
    np.maximum.at(pal_of_cell, cell[op], pals[op].astype(np.int64))
    used = Hs.sum(1) > 0
    starts = {}
    pm = {}
    for p in np.unique(pals[seen_op]):
        mm = seen_op & (pals == p)
        pm[int(p)] = labu[inv[mm]].mean(0)
    keys = sorted(pm)
    Lp = np.array([pm[p][0] for p in keys])
    gp = {p: int(Lp[i] > np.median(Lp)) for i, p in enumerate(keys)}
    starts["palettes"] = np.array([gp.get(int(p), 0) for p in pal_of_cell])
    cl = np.where(used, (Hs @ labu[:, 0]) / np.maximum(1, Hs.sum(1)), 0)
    starts["lightness"] = (cl > np.median(cl[used])).astype(np.int64)
    w = Hs.sum(0)
    b30, _ = fit(u, w, 30, BLACK, restarts=4)
    l30 = V.lab(V.shown(b30[1:]))
    hi = l30[:, 0] > np.median(l30[:, 0])
    ba, bb = np.concatenate([b30[:1], b30[1:][~hi]]), np.concatenate([b30[:1], b30[1:][hi]])
    cc = np.stack([Hs @ cost_to_bank(u, ba).min(1), Hs @ cost_to_bank(u, bb).min(1)], 1)
    starts["fit30"] = cc.argmin(1)
    best = None
    log = {}
    fz = np.zeros(nc, bool) if forced is None else forced.reshape(-1)
    for name, g in starts.items():
        g = np.where(fz, 0, g)
        hist = []
        for it in range(iters):
            banks = []
            for b in (0, 1):
                wb = Hs[g == b].sum(0)
                bk, _ = fit(u, wb, k, BLACK, restarts=restarts) if wb.sum() else (np.zeros((16, 3), np.int64), 0)
                banks.append(bk)
            C = np.stack([Hs @ cost_to_bank(u, bk).min(1) for bk in banks], 1)
            tot = float(C.min(1).sum())
            gn = np.where(fz, 0, np.where(used, C.argmin(1), g))
            hist.append(round(tot))
            if (gn == g).all():
                break
            g = gn
        log[name] = hist
        if best is None or tot < best[0]:
            best = (tot, name, g.copy(), banks)
    tot, name, g, banks = best
    # final banks with more restarts; the cells no window shows get the bank that shows all their pixels best
    banks = [fit(u, Hs[g == b].sum(0), k, BLACK, restarts=8)[0] for b in (0, 1)]
    Ca = np.stack([Ha @ cost_to_bank(u, bk).min(1) for bk in banks], 1)
    C = np.stack([Hs @ cost_to_bank(u, bk).min(1) for bk in banks], 1)
    g = np.where(fz, 0, np.where(used, C.argmin(1), Ca.argmin(1)))
    return banks[0], banks[1], g.reshape(Hh // 8, Ww // 8), {"start": name, "log": log, "cost": round(tot)}


def main():
    t0 = time.time()
    progress("fit: started")
    world = A.load_world()
    rgb, op, seen = world["rgb"], world["opaque"], world["seen"]
    masks = stretch_masks(world)
    pr = world_props(world)
    res = {"stretch_pixels": {s: int((masks[s] & op).sum()) for s in ST}}
    save = {}

    def by_stretch(src_rgb, src_mask, dst5):
        out = {}
        for s in ST:
            m = masks[s] & src_mask
            out[s] = measure_px(src_rgb[m], dst5[m]) if m.any() else None
        return out

    # ---- L3 (i): the base conversion (one bank of 15, index 0 clear: black)
    bank = world["bank"]
    sh3 = bank[world["idx"]]
    res["L3i"] = {"bank": bank.tolist(), "scenery": by_stretch(rgb, op, sh3),
                  "scenery_all": measure_px(rgb[seen & op], sh3[seen & op])}
    save["L3i_idx"] = world["idx"]
    save["L3i_bank"] = bank
    # the props alone under the scenery's bank (what they would get drawn in with no refit)
    pm, prgb = pr["props"]
    up, ip = uniq(prgb, pm)
    res["L3i"]["props_in_scenery_bank"] = by_stretch(prgb, pm, bank[V.nearest(up, bank)][ip])
    progress("fit: L3 (i) measured")

    # ---- L3 (ii): the props drawn into A over the scenery; (ii+car): the car too
    for name, extra in (("L3ii", ("props",)), ("L3iic", ("props", "car"))):
        rgb2 = rgb.copy()
        op2 = op.copy()
        for e in extra:
            m, c = pr[e]
            rgb2[m] = c[m]
            op2 |= m
        w_m = (seen & op2)
        u, cnt = np.unique(rgb2[w_m], axis=0, return_counts=True)
        bk, _ = fit(u, cnt, 15, BLACK, restarts=8)
        uu, inv = uniq(rgb2, op2)
        sh, ix = shown_of(bk, uu, inv, op2)
        scen = op2.copy()
        for e in extra:
            scen &= ~pr[e][0]
        res[name] = {"bank": bk.tolist(), "scenery": by_stretch(rgb2, scen, sh),
                     "props": by_stretch(rgb2, pr["props"][0], sh),
                     "scenery_all": measure_px(rgb2[seen & scen], sh[seen & scen])}
        if "car" in extra:
            res[name]["car"] = measure_px(rgb2[pr["car"][0]], sh[pr["car"][0]])
        ix = ix.astype(np.uint8)
        ix[~op2] = 0
        save[name + "_idx"] = ix
        save[name + "_bank"] = bk
        progress(f"fit: {name} done ({time.time() - t0:.0f} s)")

    # the car as the scenery's bank shows it (L3 (i): in A with no refit), for the car's place
    cm, crgb = pr["car"]
    uc, ic = uniq(crgb, cm)
    res["L3i"]["car_in_scenery_bank"] = measure_px(crgb[cm], bank[V.nearest(uc, bank)][ic][cm])

    # ---- L2: cell by cell over the two layers, one pair of banks over the course
    b0, b1, g, info = l2_cells(world, seen & op)
    gpx = np.repeat(np.repeat(g, 8, 0), 8, 1).astype(bool)          # True: layer A (bank 1)
    u, inv = uniq(rgb, op)
    s0, i0 = shown_of(b0, u, inv, op & ~gpx)
    s1, i1 = shown_of(b1, u, inv, op & gpx)
    sh2 = np.where(gpx[..., None], s1, s0)
    res["L2"] = {"bank0": b0.tolist(), "bank1": b1.tolist(), "fit": info, "scenery": by_stretch(rgb, op, sh2),
                 "scenery_all": measure_px(rgb[seen & op], sh2[seen & op]),
                 "cells_A": int(g.sum()), "cells_B": int((~g.astype(bool)).sum())}
    ia = np.where(gpx & op, i1, 0).astype(np.uint8)
    ib = np.where(~gpx & op, i0, 0).astype(np.uint8)
    save.update(L2_idxA=ia, L2_idxB=ib, L2_bank0=b0, L2_bank1=b1, L2_group=g.astype(np.uint8))
    progress(f"fit: L2 done ({time.time() - t0:.0f} s)")

    # ---- L2p: any pixel from either bank (30 + black)
    w_m = seen & op
    uu, cnt = np.unique(rgb[w_m], axis=0, return_counts=True)
    b30, _ = fit(uu, cnt, 30, BLACK, restarts=6)
    sh30, ix30 = shown_of(b30, u, inv, op)
    res["L2p"] = {"bank31": b30.tolist(), "scenery": by_stretch(rgb, op, sh30),
                  "scenery_all": measure_px(rgb[seen & op], sh30[seen & op])}
    ix30 = ix30.astype(np.uint8)
    ix30[~op] = 0
    save.update(L2p_idx=ix30, L2p_bank=b30)
    progress(f"fit: L2p done ({time.time() - t0:.0f} s)")

    # ---- L2 with a pair of banks per stretch (scene = stretch; upper bound), A-E
    res["L2s"] = {}
    for s in "ABCDE":
        wm = masks[s] & op
        sub = {"rgb": np.where(wm[..., None], rgb, 0).astype(np.uint8), "opaque": wm, "pals": world["pals"],
               "box": world["box"]}
        c0, c1, gs, inf = l2_cells(sub, wm, iters=6, restarts=3)
        gp = np.repeat(np.repeat(gs, 8, 0), 8, 1).astype(bool)
        us, ins = uniq(sub["rgb"], wm)
        z0, _ = shown_of(c0, us, ins, wm & ~gp)
        z1, _ = shown_of(c1, us, ins, wm & gp)
        z = np.where(gp[..., None], z1, z0)
        res["L2s"][s] = {"scenery": measure_px(rgb[wm], z[wm]), "bank0": c0.tolist(), "bank1": c1.tolist(),
                         "fit": inf}
        progress(f"fit: L2 per stretch {s} ({time.time() - t0:.0f} s)")
    np.savez_compressed(OUT / "fits.npz", **save)
    with open(OUT / "fits.json", "w") as f:
        json.dump(res, f, indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))
    progress(f"fit: done ({time.time() - t0:.0f} s)")
    for d in ("L3i", "L3ii", "L3iic", "L2", "L2p"):
        print(d, "all:", res[d]["scenery_all"])
        for s in ST:
            print("  ", s, res[d]["scenery"][s])
    for s in "ABCDE":
        print("L2s", s, res["L2s"][s]["scenery"])
    return 0


def main_l2h(which="L2h"):
    """L2h: L2 with the cells the HUD's top band shows on the upper street (window lines 0-51 at cam_y 256: world lines
    288-343, x 256-1023) forced into layer B, so that bank 1's 15 entries are free there for the HUD's top group."""
    progress(f"fit: {which} started")
    world = A.load_world()
    rgb, op, seen = world["rgb"], world["opaque"], world["seen"]
    masks = stretch_masks(world)
    forced = np.zeros((64, 160), bool)
    if which == "L2h":
        forced[(288 - 256) // 8:(344 - 256) // 8, 0:(1024 - 256) // 8] = True
    else:   # L2t: every cell any frame of m2n or m2q shows on window lines 0-51 (the top band and its restores)
        x0, y0 = world["box"][:2]
        for P in positions().values():
            for wx, wy in P:
                r0, c0 = (wy - y0) // 8, max(0, wx - x0) // 8
                forced[max(0, r0):max(0, (wy - y0 + 52 + 7) // 8), c0:min(160, (wx - x0 + 256 + 7) // 8)] = True
    b0, b1, g, info = l2_cells(world, seen & op, forced=forced)
    gpx = np.repeat(np.repeat(g, 8, 0), 8, 1).astype(bool)
    u, inv = uniq(rgb, op)
    s0, i0 = shown_of(b0, u, inv, op & ~gpx)
    s1, i1 = shown_of(b1, u, inv, op & gpx)
    sh2 = np.where(gpx[..., None], s1, s0)
    res = {"bank0": b0.tolist(), "bank1": b1.tolist(), "fit": info, "cells_A": int(g.sum()),
           "scenery": {s: measure_px(rgb[masks[s] & op], sh2[masks[s] & op]) for s in ST},
           "scenery_all": measure_px(rgb[seen & op], sh2[seen & op])}
    F = dict(np.load(OUT / "fits.npz"))
    F.update({which + "_idxA": np.where(gpx & op, i1, 0).astype(np.uint8),
              which + "_idxB": np.where(~gpx & op, i0, 0).astype(np.uint8),
              which + "_bank0": b0, which + "_bank1": b1, which + "_group": g.astype(np.uint8)})
    np.savez_compressed(OUT / "fits.npz", **F)
    R = json.load(open(OUT / "fits.json"))
    R[which] = res
    with open(OUT / "fits.json", "w") as f:
        json.dump(R, f, indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))
    print(which, "all:", res["scenery_all"], "cells A", res["cells_A"], "forced", int(forced.sum()))
    for s in ST:
        print("  ", s, res["scenery"][s])
    progress(f"fit: {which} done")
    return 0


if __name__ == "__main__":
    sys.exit(main_l2h(sys.argv[1]) if sys.argv[1:] in (["L2h"], ["L2t"]) else main())
