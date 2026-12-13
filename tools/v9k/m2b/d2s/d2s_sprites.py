#!/usr/bin/env python3
"""Step d2s, items 2-4: the characters with three sprite banks under L5, the HUD's raster swaps under L5 (the free
entries on its bands), and the police car under L5.

    M2B_RUNS=... D2S_RUNS=... V9K_MAP=2 ~/.venvs/msxports/bin/python -I tools/v9k/m2b/d2s/d2s_sprites.py   (after d2s_bank0.py)

The play's sprites of every tick of MAME runs m2n and m2q (l1l4's runs.pkl: the cells and their classes; the props, the
car and its light are layers under L5, and in the van's arena the van and its door are in layer B by Way B, as
arena.role_of tells them) are drawn line by line on window A: for each tick, the (palette, pen) pairs a band's lines
show (every opaque pixel of a play cell, covered or not: the safe count), their first line from 36 and last line
before 192, the pairs on the car's lines (window lines 144-187), and the cells a line. The fits (m2b's sprites part,
m2bspr_fit.py): L4t's two banks = T1_2b_k00_generic_map_f02 (V9990 banks 2 and 3), L5's three = T1_3b_k00_generic_map_f02
(V9990 banks 1, 2 and 3); a palette's pen takes its bank's nearest entry (m2bspr_fit.pen_table's rule), entries 1-15.
- Item 3: by stretch A-E, bank 0's entries no scenery or prop pixel shows on a band's lines in any frame (L5's way from
  d2s_bank0.py: layer B's and layer A's indices; l1l4_bands.presence) and each sprite bank's entries no play sprite
  shows there in any tick; "by palette": a sprite entry is busy when any palette that shows on the band uses it (any
  of its pens, seen or not). The HUD's groups in the free entries (v9hud.group_fit), the swaps (l1l4_bands'
  schedule_top and schedule_bot: one entry a line, TM2D), per tick the free count.
- Item 2: the characters' figures under the two fits (m2b's), the three-bank fit refitted if items 3 or 4 reserve
  sprite entries, RoboCop's colours on map 1 (build/v9k/map1/sprites.npz: the banks and pen map the game build writes)
  against map 2's under both fits, entry by entry.
- Item 4: the car (a) in layer B with bank 0's raster swaps on its lines (l1l4_layers' rule on L5's bank 0: the props'
  entries on its lines are busy too); (b) as sprites behind the characters, 10 entries of its own: the lines over 16 it
  adds on stretch A, and the sprite entries free on its lines during its ticks.
Writes D2S_RUNS/sprites.json and ticks_use.npz.
"""
import json
import pickle
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d2scommon as D  # noqa: E402

A, V = D.A, D.V
import l1l4common as L  # noqa: E402
import l1l4_bands as LB  # noqa: E402
import v9hud as HUD  # noqa: E402
import arena as R  # noqa: E402

FIT2, FIT3 = "T1_2b_k00_generic_map_f02", "T1_3b_k00_generic_map_f02"
CAR_LINES = (144, 188)                    # the car's window lines 144-187 (l1l4 layers.json "car")
CHAR_KEYS = [("RoboCop", 0x100, 0), ("the hostage $04 (its dress, palette 9)", 0x04, 9),
             ("the chainsaw thug $09 (palette 11)", 0x09, 11), ("$01 thug, palette 8", 0x01, 8),
             ("$01 thug, palette 12", 0x01, 12), ("$02 gunman, palette 8", 0x02, 8), ("$02 gunman, palette 12", 0x02, 12),
             ("$1D thrower (palette 12)", 0x1D, 12), ("$03 taker (palette 8)", 0x03, 8),
             ("the hit flash (palette 15) on RoboCop", 0x100, 15)]


def van_cell(code, p):
    """The van's body, wheels and door cells (arena.role_of's codes): in layer B by Way B, not sprites."""
    return (p in (1, 2, 15) and (0x300 <= code <= 0x33F or code == 0x340)) or (p in (1, 15) and code in (0x32C, 0x330, 0x334))


def tick_use():
    """Per run and tick: the play cells' (palette, pen) on the top band, the bottom band and the car's lines; the first
    line >= 36 and the last line < 192 of each pair; the cells a window line (all 16 lines of a cell)."""
    f = D.RUNS / "ticks_use.npz"
    if f.exists():
        z = np.load(f)
        return {k: z[k] for k in z.files}
    Rn = pickle.load(open(D.M2B / "l1l4" / "runs.pkl", "rb"))
    rows = []
    T, B, C, F, Lst, N, NB = [], [], [], [], [], [], []
    for ri, run in enumerate(("m2n", "m2q")):
        for t in sorted(Rn[run]):
            cx, cy, s, cl, kk = Rn[run][t]
            top = np.zeros((16, 16), bool)
            bot = np.zeros((16, 16), bool)
            car = np.zeros((16, 16), bool)
            first = np.full((16, 16), 999, np.int16)
            last = np.full((16, 16), -1, np.int16)
            n = np.zeros(A.WIN_H, np.int16)
            nb = np.zeros(A.WIN_H, np.int16)          # the play cells that meet a prop cell's box (PR1)
            for (code, p, fx, fy, x, y), k in zip(cl, kk):
                if k in ("prop", "car", "light") or (s == "F" and van_cell(code, p)):
                    continue
                if x < -15 or x > 255:
                    continue
                c = L.pens(code, fx, fy)
                b0, b1 = max(0, -x), min(16, 256 - x)
                sub = c[:, b0:b1]
                y0 = y - A.WIN_TOP
                for r in range(16):
                    ln = y0 + r
                    if not 0 <= ln < A.WIN_H:
                        continue
                    n[ln] += 1
                    pens = np.unique(sub[r][sub[r] > 0])
                    if not len(pens):
                        continue
                    if ln < D.TOP:
                        top[p, pens] = True
                    if ln >= D.BOT:
                        bot[p, pens] = True
                    if CAR_LINES[0] <= ln < CAR_LINES[1]:
                        car[p, pens] = True
                    if ln >= D.TOP:
                        first[p, pens] = np.minimum(first[p, pens], ln)
                    if ln < D.BOT:
                        last[p, pens] = np.maximum(last[p, pens], ln)
            rows.append((ri, t, "ABCDEF".index(s), cx, cy))
            T.append(top), B.append(bot), C.append(car), F.append(first), Lst.append(last), N.append(n)
    out = {"rows": np.array(rows, np.int64), "top": np.array(T), "bot": np.array(B), "car": np.array(C),
           "first": np.array(F), "last": np.array(Lst), "cells_a_line": np.array(N)}
    np.savez_compressed(f, **out)
    return out


def fit_maps(tag, offset):
    """A fit's (palette -> V9990 bank), (palette, pen) -> entry 1-15, and the banks (V9990 bank -> 16 x 3, entry 0 none)."""
    fj = json.load(open(D.M2B / "sprites" / "fits" / f"{tag}.json"))
    cen = np.load(D.M2B / "sprites" / "census.npz")
    spal = cen["spal_m2"].astype(np.int64)
    banks = {}
    for b, bk in enumerate(fj["banks5"]):
        a = np.zeros((16, 3), np.int64)
        a[1:1 + len(bk)] = np.array(bk, np.int64)
        banks[b + offset] = a
    bank_of = np.full(16, -1)
    entry = np.zeros((16, 16), np.int64)
    for p, b in fj["assign"].items():
        p = int(p)
        bank_of[p] = b + offset
        entry[p, 1:] = V.nearest(spal[p * 16 + 1:p * 16 + 16], banks[b + offset][1:]) + 1
    return fj, bank_of, entry, banks, spal


def used_entries(mask, bank_of, entry, by_palette=False):
    """(palette, pen) mask (16 x 16) -> the set of (bank, entry) used; by_palette: every pen of a palette shown."""
    out = set()
    for p in range(16):
        if not mask[p].any() or bank_of[p] < 0:
            continue
        pens = range(1, 16) if by_palette else np.where(mask[p])[0]
        for q in pens:
            if q:
                out.add((int(bank_of[p]), int(entry[p, q])))
    return out


def bank0_presence(idxB, idxA, cams):
    """{(wx, wy): (212, 16) bool}: bank 0's entries shown on each window line (layer B's scenery, layer A's props)."""
    return {c: LB.presence(idxB, *c) | LB.presence(idxA, *c) for c in cams}


def hud_weights():
    pal = A.palette(A.CAPS["m2n"])
    return LB.hud_weights(A.CAPS["m2n"], pal), pal


def take(cands, n, key):
    """The n candidate entries with the most slack first (l1l4_bands.main's take())."""
    return sorted(cands, key=key)[:n]


def hud_table(U, pres, cams, bank3_of, entry3, weight, pal, idxA, log=True):
    """Item 3: by stretch A-E, the HUD's free entries on its bands under L5 (bank 0's from pres, the sprite banks' from
    the fit's maps), the group fits and the swaps' slack, the per-tick free count."""
    rows = U["rows"]
    hud = {}
    for si, sn in enumerate("ABCDE"):
        sel = rows[:, 2] == si
        cs = [c for c, sts in cams.items() if si in sts]
        pr = np.array([pres[c] for c in cs])                       # (n, 212, 16)
        e = {"cameras": len(cs), "ticks": int(sel.sum())}
        top0 = pr[:, :D.TOP].any((0, 1))
        bot0 = pr[:, D.BOT:].any((0, 1))
        e["bank0_free_top"] = [int(x) for x in np.where(~top0[1:])[0] + 1]
        e["bank0_free_bot"] = [int(x) for x in np.where(~bot0[1:])[0] + 1]
        first0 = {x: int(D.TOP + np.argmax(pr[:, D.TOP:, x].any(0))) if pr[:, D.TOP:, x].any() else A.WIN_H
                  for x in e["bank0_free_top"]}
        last0 = {x: int(np.where(pr[:, :D.BOT, x].any(0))[0].max()) if pr[:, :D.BOT, x].any() else -1
                 for x in e["bank0_free_bot"]}
        topm, botm = U["top"][sel].any(0), U["bot"][sel].any(0)
        for mode in ("observed", "by_palette"):
            ut = used_entries(topm, bank3_of, entry3, mode == "by_palette")
            ub = used_entries(botm, bank3_of, entry3, mode == "by_palette")
            ft = {b: [x for x in range(1, 16) if (b, x) not in ut] for b in (1, 2, 3)}
            fb = {b: [x for x in range(1, 16) if (b, x) not in ub] for b in (1, 2, 3)}
            # deadlines and releases of the sprite entries (min first line, max last line over the stretch's ticks)
            fl = U["first"][sel].min(0)
            ll = U["last"][sel].max(0)
            first_s, last_s = {}, {}
            for p in range(16):
                b = bank3_of[p]
                if b < 0:
                    continue
                for q in range(1, 16):
                    k_ = (int(b), int(entry3[p, q]))
                    if fl[p, q] < 999:
                        first_s[k_] = min(first_s.get(k_, A.WIN_H), int(fl[p, q]))
                    if ll[p, q] >= 0:
                        last_s[k_] = max(last_s.get(k_, -1), int(ll[p, q]))
            fr_t = {0: e["bank0_free_top"], **ft}
            fr_b = {0: e["bank0_free_bot"], **fb}
            ht = HUD.group_fit(weight["top"], pal, {b: v for b, v in fr_t.items() if v})
            hb = HUD.group_fit(weight["bot"], pal, {b: v for b, v in fr_b.items() if v})
            fu = {(0, x): first0[x] for x in e["bank0_free_top"]}
            fu.update({(b, x): first_s.get((b, x), A.WIN_H) for b in (1, 2, 3) for x in ft[b]})
            lu = {(0, x): last0[x] for x in e["bank0_free_bot"]}
            lu.update({(b, x): last_s.get((b, x), -1) for b in (1, 2, 3) for x in fb[b]})
            nt = ht["colours5"] - len(ht["merged"])
            nb = hb["colours5"] - len(hb["merged"])
            tk = take(list(fu), nt, lambda bx: -fu[bx])
            bk_ = take(list(lu), nb, lambda bx: lu[bx])
            st, smin = LB.schedule_top({f"{b}:{x}": fu[(b, x)] for b, x in tk})
            sb, bmin = LB.schedule_bot({f"{b}:{x}": lu[(b, x)] + 1 for b, x in bk_})
            e[mode] = {"sprite_free_top": ft, "sprite_free_bot": fb,
                       "free_top": sum(len(v) for v in fr_t.values()), "free_bot": sum(len(v) for v in fr_b.values()),
                       "hud_top": ht, "hud_bot": hb, "swap_top": {"entries": [f"{b}:{x}" for b, x in tk],
                                                                   "min_slack_lines": smin},
                       "swap_bot": {"entries": [f"{b}:{x}" for b, x in bk_], "min_slack_lines": bmin}}
        # per tick (the camera's frames' union for bank 0): the free count, top and bottom
        nt_, nb_ = [], []
        pc = {}
        for i in np.where(sel)[0]:
            run, t = rows[i, 0], rows[i, 1]
            c0 = pres.get((int(rows[i, 3]), int(rows[i, 4]) + A.WIN_TOP))
            if c0 is None:
                continue
            ut = used_entries(U["top"][i], bank3_of, entry3)
            ub = used_entries(U["bot"][i], bank3_of, entry3)
            nt_.append(int((~c0[:D.TOP, 1:].any(0)).sum()) + 45 - len(ut))
            nb_.append(int((~c0[D.BOT:, 1:].any(0)).sum()) + 45 - len(ub))
        e["per_tick"] = {"top_min": min(nt_), "top_share_17": round(100 * float(np.mean(np.array(nt_) >= 17)), 1),
                         "bot_min": min(nb_), "bot_share_13": round(100 * float(np.mean(np.array(nb_) >= 13)), 1),
                         "ticks": len(nt_)}
        # the palettes on each band in the stretch (the characters that reach it)
        e["palettes_on_top"] = [int(p) for p in range(16) if topm[p].any()]
        e["palettes_on_bot"] = [int(p) for p in range(16) if botm[p].any()]
        e["props_on_top_band"] = bool(any((LB.presence(idxA, *c)[:D.TOP, 1:]).any() for c in cs))
        hud[sn] = e
        if log:
            D.progress(f"item 3: stretch {sn}: bank 0 free top {e['bank0_free_top']} bottom {e['bank0_free_bot']}; "
                       f"observed free {e['observed']['free_top']}/{e['observed']['free_bot']}, by palette "
                       f"{e['by_palette']['free_top']}/{e['by_palette']['free_bot']}")
    return hud


def main():
    D.progress("items 2-4 (sprites, HUD, car): start")
    U = tick_use()
    rows = U["rows"]
    weight, pal = hud_weights()
    b0 = np.load(D.RUNS / "bank0.npz")
    bj = json.load(open(D.RUNS / "bank0.json"))
    way = bj["best"]
    key = {"L5a": "a", "L5b": "b", "L5c": "c"}[way]
    idxB, idxA = b0[f"idxB_{key}"].astype(np.int64), b0[f"idxA_{key}"].astype(np.int64)
    cams = D.window_positions()
    pres = bank0_presence(idxB, idxA, cams)
    res = {"bank0_way": way, "fits": {"L4t": FIT2, "L5": FIT3}}
    f3, bank3_of, entry3, banks3, spal = fit_maps(FIT3, 1)
    f2, bank2_of, entry2, banks2, _ = fit_maps(FIT2, 2)
    res["L5_banks_of_palettes"] = {int(p): int(b) for p, b in enumerate(bank3_of) if b >= 0}
    hud = hud_table(U, pres, cams, bank3_of, entry3, weight, pal, idxA)
    res["hud"] = hud
    # L4t's own (m2b synth's bands.json, L4_k8 = L4t)
    lb4 = json.load(open(D.M2B / "synth" / "l4t" / "L4t" / "bands.json"))["designs"]["L4_k8"]
    res["hud_L4t"] = {s: {"top": [lb4[s]["hud_top"]["free"], lb4[s]["hud_top"]["merged"]],
                          "bot": [lb4[s]["hud_bot"]["free"], lb4[s]["hud_bot"]["merged"]],
                          "slack": [lb4[s]["swap_top"]["min_slack_lines"], lb4[s]["swap_bot"]["min_slack_lines"]]}
                      for s in lb4}
    # ---------------- item 6's lines: the cells a line with the HUD's sprites (8 on 0-15, 6 on 16-31, 7 on 196-211)
    # and with the top group drawn into layer A (the bottom group's 7 only)
    hl = np.zeros(A.WIN_H, np.int64)
    hl[0:16], hl[16:32], hl[196:212] = 8, 6, 7
    hb_only = np.zeros(A.WIN_H, np.int64)
    hb_only[196:212] = 7
    lines = {}
    for ri, run in enumerate(("m2n", "m2q")):
        for si, sn in enumerate("ABCDEF"):
            sel = (rows[:, 0] == ri) & (rows[:, 2] == si)
            if not sel.any():
                continue
            n = U["cells_a_line"][sel].astype(np.int64)
            lines[f"{run} {sn}"] = {"ticks": int(sel.sum()),
                                    "no_hud": [round(100 * float((n.max(1) > 16).mean()), 1), int(n.max())],
                                    "hud": [round(100 * float(((n + hl).max(1) > 16).mean()), 1), int((n + hl).max())],
                                    "hud_bottom_only": [round(100 * float(((n + hb_only).max(1) > 16).mean()), 1),
                                                        int((n + hb_only).max())]}
    res["lines_over16"] = lines
    # ---------------- item 4: the car
    Ld, lj = D.l1l4_layers()
    car_m, car_rgb = Ld["car_mask"], Ld["car_rgb"]
    cy0, cy1 = lj["car"]["box"][1], lj["car"]["box"][3]
    lph = [(int(c), int(x), int(y)) for c, x, y in Ld["light"]]
    lpix = np.concatenate([im[m] for im, m in zip(Ld["light_img"], Ld["light_mask"])])
    allcar = np.concatenate([car_rgb[car_m], lpix])
    car_cams = [c for c in cams if c[0] < lj["car"]["box"][2] and c[0] + 256 > lj["car"]["box"][0]
                and c[1] < cy1 and c[1] + A.WIN_H > cy0]
    bank_b = np.array(bj["L5c_banks"][0] if way == "L5c" else (b0["bank_b"] if way == "L5b" else b0["bank_l1"]), np.int64)
    used = np.zeros(16, bool)
    for wx, wy in car_cams:
        sl = (slice(cy0 - D.Y0, cy1 - D.Y0), slice(max(0, wx - D.X0), wx - D.X0 + 256))
        used[np.unique(idxB[sl][~car_m[sl]])] = True
        used[np.unique(idxA[sl][Ld["prop_mask"][sl]])] = True
    free_car = [e for e in range(1, 16) if not used[e]]
    car = {"cameras": len(car_cams), "lines_world": [cy0, cy1 - 1], "bank0_free_on_its_lines": free_car,
           "L1_free_on_its_lines": lj["car"]["bank0_free_on_its_lines"]}
    if free_car:
        keep = [e for e in range(16) if e not in free_car]
        u, w = A.colours_of(allcar)
        fr = A.fit_bank(u, w, k=len(free_car), fixed5=bank_b[keep])
        car["a_in_B_swap"] = {"entries": free_car, "mean_dE": fr["mean_dE"], "p95_dE": fr["p95_dE"],
                              "max_dE": fr["figures"]["max_dE"], "breaks_pct": fr["breaks_pct"],
                              "colours5": fr["bank5"][len(keep):].tolist()}
    car["L1_in_B_swap"] = lj["car"]["L1_in_B_swap"]
    u, w = A.colours_of(allcar)
    own = A.fit_bank(u, w, k=10, fixed5=())
    car["b_sprites_own10"] = {"mean_dE": own["mean_dE"], "p95_dE": own["p95_dE"], "breaks_pct": own["breaks_pct"],
                              "max_dE": own["figures"]["max_dE"], "bank5": own["bank5"].tolist()}
    # (b): the car's ticks on stretch A, the sprite entries the characters use on its lines, the lines over 16 it adds
    Rn = pickle.load(open(D.M2B / "l1l4" / "runs.pkl", "rb"))
    ctk = []
    for ri, run in enumerate(("m2n", "m2q")):
        for t in sorted(Rn[run]):
            cx, cy, s, cl, kk = Rn[run][t]
            if any(k in ("car", "light") for k in kk):
                ctk.append((ri, t, cl, kk, cx, cy))
    car["ticks"] = {r: [min(t for ri, t, *_ in ctk if ri == i), max(t for ri, t, *_ in ctk if ri == i)]
                    for i, r in enumerate(("m2n", "m2q")) if any(ri == i for ri, *_ in ctk)}
    idx_of = {(int(r[0]), int(r[1])): i for i, r in enumerate(rows)}
    cm = np.zeros((16, 16), bool)
    wm = np.zeros((16, 16), bool)
    over = {"T1": 0, "T1_car_sprites": 0, "T1_hud": 0, "T1_car_sprites_hud": 0}
    most = {k: 0 for k in over}
    for ri, t, cl, kk, cx, cy in ctk:
        i = idx_of[(ri, t)]
        cm |= U["car"][i]
        n = U["cells_a_line"][i].astype(np.int64)
        nc = np.zeros(A.WIN_H, np.int64)
        for (code, p, fx, fy, x, y), k in zip(cl, kk):
            if k in ("car", "light") and -15 <= x <= 255:
                for r in range(16):
                    ln = y - A.WIN_TOP + r
                    if 0 <= ln < A.WIN_H:
                        nc[ln] += 1
        for k_, v in (("T1", n), ("T1_car_sprites", n + nc), ("T1_hud", n + hl), ("T1_car_sprites_hud", n + nc + hl)):
            over[k_] += int(v.max() > 16)
            most[k_] = max(most[k_], int(v.max()))
    for ri, t, cl, kk, cx, cy in ctk:                      # every play sprite of the car's ticks, anywhere
        for (code, p, fx, fy, x, y), k in zip(cl, kk):
            if k not in ("prop", "car", "light"):
                wm[p, np.unique(L.pens(code, fx, fy))[1:]] = True
    car["b_lines"] = {"ticks": len(ctk), "ticks_over16": over, "most": most}
    for mode in ("observed", "by_palette"):
        uc = used_entries(cm, bank3_of, entry3, mode == "by_palette")
        uw = used_entries(wm, bank3_of, entry3, mode == "by_palette")
        car[f"b_free_on_its_lines_{mode}"] = {b: [x for x in range(1, 16) if (b, x) not in uc] for b in (1, 2, 3)}
        car[f"b_free_in_window_{mode}"] = {b: [x for x in range(1, 16) if (b, x) not in uw] for b in (1, 2, 3)}
    car["palettes_on_its_lines"] = [int(p) for p in range(16) if cm[p].any()]
    res["car"] = car
    D.progress("item 4: the car measured")
    # ---------------- item 2: the characters, RoboCop between maps
    cen = np.load(D.M2B / "sprites" / "census.npz")
    e5 = np.load(D.M2B / "sprites" / "fits_e5.npz")
    S1 = np.load(D.ROOT / "build" / "v9k" / "map1" / "sprites.npz")
    spal1 = cen["spal_m1"].astype(np.int64)
    robo = []
    Rr = cen["rows"]
    w0 = np.zeros(16)
    for q in range(16):
        w0[q] = Rr[(Rr[:, 0] < 2) & (Rr[:, 5] == 0) & (Rr[:, 6] == q) & (Rr[:, 3] == 0), 7].sum()
    b1 = int(S1["bank_of"][0])
    for q in range(1, 16):
        m1 = S1["banks"][b1][S1["penmap"][0, q]]
        c2 = e5[FIT2][0, q]
        c3 = e5[FIT3][0, q]
        arc2, arc1 = spal[q], spal1[q]
        sh = lambda c: np.round(V.shown(np.asarray(c, np.float64))).astype(int)  # noqa: E731
        robo.append({"pen": q, "pixels_map2": int(w0[q]), "arcade_map2": arc2.tolist(), "arcade_map1": arc1.tolist(),
                     "map1_5bit": [int(v) for v in m1], "L4t_5bit": [int(v) for v in c2], "L5_5bit": [int(v) for v in c3],
                     "dE_map1_vs_L4t": round(float(V.de76(sh(m1)[None], sh(c2)[None])[0]), 2),
                     "dE_map1_vs_L5": round(float(V.de76(sh(m1)[None], sh(c3)[None])[0]), 2),
                     "dE_arcade_map1": round(float(D.de(arc1[None], np.asarray(m1)[None])[0]), 2),
                     "dE_arcade_L4t": round(float(D.de(arc2[None], np.asarray(c2)[None])[0]), 2),
                     "dE_arcade_L5": round(float(D.de(arc2[None], np.asarray(c3)[None])[0]), 2)})
    wt = np.array([r["pixels_map2"] for r in robo], np.float64)
    res["robocop"] = {"map1_bank": b1, "arcade_palette0_same_on_both_maps": bool((spal[:16] == spal1[:16]).all()),
                      "pens": robo,
                      "weighted_dE_map1_vs_L4t": round(float((wt * [r["dE_map1_vs_L4t"] for r in robo]).sum() / wt.sum()), 2),
                      "weighted_dE_map1_vs_L5": round(float((wt * [r["dE_map1_vs_L5"] for r in robo]).sum() / wt.sum()), 2),
                      "max_dE_map1_vs_L4t": max(r["dE_map1_vs_L4t"] for r in robo if r["pixels_map2"] > 0),
                      "max_dE_map1_vs_L5": max(r["dE_map1_vs_L5"] for r in robo if r["pixels_map2"] > 0)}
    chars = {}
    for name, ty, p in CHAR_KEYS:
        row = {}
        for lab_, fj in (("L4t_2_banks", f2), ("L5_3_banks", f3)):
            if p in (0, 9, 11, 15) and ty in (0x100, 0x04, 0x09):
                fig = fj["by_palette"].get(str(p)) if p != 15 else next(
                    (c for c in fj["characters"] if c["palette"] == 15 and c["type_id"] == ty), None)
            else:
                fig = next((c for c in fj["characters"] if c["palette"] == p and c["type_id"] == ty), None)
            row[lab_] = None if fig is None else {k: fig[k] for k in ("mean_dE", "p95_dE", "over15_pct", "breaks_pct", "pixels")}
        chars[name] = row
    res["characters"] = chars
    res["all_sprites"] = {"L4t_2_banks": f2["all"], "L5_3_banks": f3["all"]}
    json.dump(res, open(D.RUNS / "sprites.json", "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))
    D.progress("items 2-4: done")
    for sn, e in hud.items():
        print(sn, "b0 free top", e["bank0_free_top"], "bot", e["bank0_free_bot"], "| pal on top", e["palettes_on_top"],
              "bot", e["palettes_on_bot"], "| props on top", e["props_on_top_band"])
        for mode in ("observed", "by_palette"):
            m = e[mode]
            print("   ", mode, "free", m["free_top"], m["free_bot"], "sprite free top", m["sprite_free_top"],
                  "| hud top", m["hud_top"]["free"], len(m["hud_top"]["merged"]), m["hud_top"]["max_dE"],
                  "bot", m["hud_bot"]["free"], len(m["hud_bot"]["merged"]), m["hud_bot"]["max_dE"],
                  "| slack", m["swap_top"]["min_slack_lines"], m["swap_bot"]["min_slack_lines"])
        print("    per tick", e["per_tick"])
    print("L4t hud", res["hud_L4t"])
    print("lines", json.dumps(lines))
    print("car", json.dumps({k: v for k, v in car.items() if k not in ("b_sprites_own10",)}, default=str)[:3000])
    print("robocop", {k: v for k, v in res["robocop"].items() if k != "pens"})
    for r in robo:
        print("   ", r)
    for k, v in chars.items():
        print(k, v)


if __name__ == "__main__":
    main()
