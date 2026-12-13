#!/usr/bin/env python3
"""Step d2s, item 5: the van's arena (stretch F) under L5, and its HUD bands.

    M2B_RUNS=... D2S_RUNS=... V9K_MAP=2 ~/.venvs/msxports/bin/python -I tools/v9k/m2b/d2s/d2s_arena.py   (after d2s_refit.py)

Way B (m2b's arena part, tools/v9k/m2b/arena/arena_prev.py: banks() and render()) gives bank 0 at T: black, 8 entries
for the arena's scenery and 7 exclusive entries for the van (the hit flash rewrites them), the door from any entry.
Under L5 layer A takes bank 0 too, so the arena's rubble (palette 13, layer A) can use entries 1-8 only (index 0 is
clear in layer A, and 9-15 flash with the van):
- L5a's way: the rubble takes bank 0's nearest of 1-8 at T;
- a joint refit of the 8 entries over the arena's scenery (with the black backdrop) and the rubble (d2scommon.fit_joint,
  size 9), the van's 7 kept; the rubble weighted wp times, the smallest of the ladder with no pixel past K3b's guards;
- if the rubble fails: the option of a sprite bank giving way in the arena (layer A on its own bank from T, R#13; the
  characters in two banks there): m2b's figures (Way B's rubble in 15 of its own; the sprites' two-bank fit scoped
  to F, m2bspr_fit's T1_2b_k00_generic_F, against the three-bank T1_3b_k00_generic_F).
The depth: Way B's composite (arena_prev.render: masks, list 4's order) at m2n tick 1340, 1840 and 1980 against the
arcade's list order (arena.arcade_label): the wrong pixels on window A. The HUD on F: bank 0's entries layer B (the
scenery, the van, the door) and layer A (the rubble, L5's indices) show on each band at every F tick of m2n and m2q,
the sprite banks' from d2s_sprites' tick table under the chosen refit; the group fits and the swaps as d2s_sprites.
Writes D2S_RUNS/arena.json and arena.npz.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d2scommon as D  # noqa: E402

A, V = D.A, D.V
import arena as R  # noqa: E402
import arena_cost as AC  # noqa: E402
import arena_prev as AP  # noqa: E402
import l1l4_bands as LB  # noqa: E402
import v9hud as HUD  # noqa: E402
import d2s_sprites as S  # noqa: E402

WP_LADDER = (1, 2, 4, 8, 16, 32)
ROW0 = R.ROW0                                    # window A's first row on MAME's picture (28)


def door_colours(pal):
    """The door's colours over every van picture of both runs (arena_cost.van_parts), as arena_prev.banks counts them."""
    from collections import Counter
    door = Counter()
    seen = set()
    for run, (t0, t1) in R.RUNS.items():
        tk = V.read_ticks(A.CAPS[run])
        for t in range(t0, t1 + 1):
            cells, _ = R.tick_cells(tk[t][2])
            s = AC.van_parts(cells)
            if s is None or s["key"][:-1] in seen:
                continue
            seen.add(s["key"][:-1])
            for c in s["door"]:
                for pen in c[3][c[3] != 0].ravel():
                    door[tuple(int(v) for v in pal[256 + 16 + int(pen)])] += 1
    return np.array(list(door), np.uint8), np.array(list(door.values()), np.float64)


def rubble_colours(pal):
    """The arena's rubble (palette 13 cells at m2n tick 1300, as arena_prev.banks takes them)."""
    from collections import Counter
    rub = Counter()
    cells, _ = R.tick_cells(V.read_ticks(A.CAPS["m2n"])[1300][2])
    for c in cells:
        if c[1] == "prop":
            for pen in c[3][c[3] != 0].ravel():
                rub[tuple(int(v) for v in pal[256 + 16 * c[2] + int(pen)])] += 1
    return np.array(list(rub), np.uint8), np.array(list(rub.values()), np.float64)


def fg(m):
    return {k: m[k] for k in ("mean_dE", "p95_dE", "breaks_pct", "colours_shown")}


def band_presence(world, pal, bk, layer_a_bank):
    """Over every F tick of m2n and m2q (arena.RUNS), the layers' entries shown on window A's bands under Way B's
    composite (arena_prev.render): layer B's (bank 0: the scenery, the van, the door) and layer A's rubble (in
    layer_a_bank). Returns {"top", "bot": (4, 16) bool, "first": the first line >= 36 an entry shows, "last": the last
    line < 192, "banks": the layers' banks, "ticks"}. Layer pixels count also where a sprite covers them."""
    banks = sorted({0, layer_a_bank})
    top, bot = np.zeros((4, 16), bool), np.zeros((4, 16), bool)
    first, last = np.full((4, 16), A.WIN_H), np.full((4, 16), -1)
    n = 0
    w = slice(ROW0, ROW0 + A.WIN_H)
    rr = np.repeat(np.arange(A.WIN_H), 256)
    for run, (t0, t1) in R.RUNS.items():
        tkr = V.read_ticks(A.CAPS[run])
        for t in range(t0, t1 + 1):
            ents = tkr[t][2]
            cells, _ = R.tick_cells(ents)
            _, (kind, cellk, spr, front, keep, a_idx, b_idx), _ = AP.render(world, ents, cells, "B", bk, pal)
            for bank, img, skip0 in ((0, b_idx[w], False), (layer_a_bank, a_idx[w], True)):
                lines = np.zeros(A.WIN_H * 16, bool)
                lines[np.unique(rr * 16 + img.reshape(-1))] = True
                lines = lines.reshape(A.WIN_H, 16)
                if skip0:
                    lines[:, 0] = False
                top[bank] |= lines[:D.TOP].any(0)
                bot[bank] |= lines[D.BOT:].any(0)
                on = lines[D.TOP:].any(0)
                fi = D.TOP + lines[D.TOP:].argmax(0)
                first[bank] = np.where(on, np.minimum(first[bank], fi), first[bank])
                on = lines[:D.BOT].any(0)
                la = D.BOT - 1 - lines[:D.BOT][::-1].argmax(0)
                last[bank] = np.where(on, np.maximum(last[bank], la), last[bank])
            n += 1
    return {"top": top, "bot": bot, "first": first, "last": last, "banks": banks, "ticks": n}


def main():

    D.progress("item 5 (arena): start")
    world = A.load_world()
    pal = A.palette(A.CAPS["m2n"])
    bk, fb = AP.banks(world, pal)
    B0 = np.asarray(bk["B0"], np.int64)
    win = A.window(world, *R.CAM)
    opq = A.window(world, *R.CAM, "opaque").astype(bool)
    scen, sw = A.colours_of(win[opq])
    rn, rw = rubble_colours(pal)
    dn, dw = door_colours(pal)
    res = {"m2b_wayB": fb, "B0": B0.tolist(), "rubble_colours": int(len(rn)), "rubble_pixels": int(rw.sum())}
    # L5a's way: the rubble from bank 0's 1-8
    res["L5a_rubble_in_1_8"] = fg(A.measure(rn, rw, B0[1:9]))
    res["rubble_in_1_15_flashing"] = fg(A.measure(rn, rw, B0[1:]))
    res["wayB_rubble_own_15"] = fb["wayB_rubble_own_15"]
    # the joint refit of the 8 entries (the van's 7 kept apart)
    ladder = {}
    chosen = None
    for wp in WP_LADDER:
        b9, tot = D.fit_joint(scen, sw, rn, rw * wp, restarts=6, starts=(B0[:9],), size=9)
        ms, mr = A.measure(scen, sw, b9), A.measure(rn, rw, b9[1:])
        b0n = np.concatenate([b9, B0[9:]])
        md = A.measure(dn, dw, b0n)
        ladder[wp] = {"bank9": b9.tolist(), "scenery": fg(ms), "rubble": fg(mr), "door": fg(md)}
        print("arena wp", wp, ladder[wp], flush=True)
        if chosen is None and mr["breaks_pct"] == 0 and ms["breaks_pct"] == 0:
            chosen = wp
    res["joint_ladder"] = ladder
    res["joint_weight"] = chosen
    if chosen is None:
        chosen = min(ladder, key=lambda w: (ladder[w]["rubble"]["breaks_pct"] + ladder[w]["scenery"]["breaks_pct"],
                                            ladder[w]["rubble"]["mean_dE"]))
        res["joint_weight_best_failing"] = chosen
    b9 = np.array(ladder[chosen]["bank9"], np.int64)
    B0n = np.concatenate([b9, B0[9:]])
    res["B0_L5"] = B0n.tolist()
    # the option: a sprite bank giving way in the arena (m2b's fits scoped to F)
    fF = {t: json.load(open(D.M2B / "sprites" / "fits" / f"{t}.json")) for t in ("T1_2b_k00_generic_F", "T1_3b_k00_generic_F")}
    res["option_two_banks_in_F"] = {t: {"all": f["all"], "robocop": f["by_palette"].get("0"), "assign": f["assign"]}
                                    for t, f in fF.items()}
    # the depth at the preview ticks (Way B's layers; L5 changes only the colours)
    tk = V.read_ticks(A.CAPS["m2n"])
    depth = {}
    bkL5 = dict(bk)
    bkL5["B0"], bkL5["B0_flash"] = B0n, np.concatenate([b9, np.asarray(bk["B0_flash"])[9:]])
    bkL5["BA"] = b9                                 # layer A's rubble: render's codes 1-8 are bank 0's entries 1-8
    for t in (1340, 1840, 1980):
        ents = tk[t][2]
        cells, _ = R.tick_cells(ents)
        out, src, info = AP.render(world, ents, cells, "B", bkL5, pal)
        depth[t] = {"wrong_depth_px_window": info["wrong_depth_px_window"],
                    "label_equals_compose": info["label_equals_compose"], "flash": info["flash"],
                    "lines_over16_cells": info["lines_over16_cells"], "most_on_a_line_cells": info["most_on_a_line_cells"]}
    res["depth"] = depth
    D.progress(f"item 5: banks and depth done (rubble L5a {res['L5a_rubble_in_1_8']['breaks_pct']} %, joint wp {chosen}); "
               f"the HUD bands next")
    # --- the HUD on F: the layers' entries on each band at every F tick (layer B: render's b_idx, bank 0; layer A: the
    # rubble, bank 0 under L5 (entries 1-8), bank 1 under L4t (its own 15))
    presL5 = band_presence(world, pal, bkL5, layer_a_bank=0)
    presL4 = band_presence(world, pal, bk, layer_a_bank=1)
    nF = presL5["ticks"]
    U = S.tick_use()
    rows = U["rows"]
    rj = json.load(open(D.RUNS / "refit.json"))
    weight, hpal = S.hud_weights()
    cen = np.load(D.M2B / "sprites" / "census.npz")
    spal = cen["spal_m2"].astype(np.int64)
    hudF = {}
    designs = {}
    for name, rf in rj["refits"].items():
        a = {int(p): int(b) - 1 for p, b in rf["assign_v9990_banks"].items()}
        banks = [np.array(b, np.int64) for b in rf["banks5"]]
        bank_of = np.full(16, -1)
        entry = np.zeros((16, 16), np.int64)
        for p, b in a.items():
            bank_of[p] = b + 1
            entry[p, 1:] = V.nearest(spal[p * 16 + 1:p * 16 + 16], banks[b]) + 1
        designs["L5 " + name] = (presL5, bank_of, entry, (1, 2, 3))
    _, b2, e2, _, _ = S.fit_maps(S.FIT2, 2)
    designs["L4t two banks"] = (presL4, b2, e2, (2, 3))
    sel = rows[:, 2] == 5
    topm, botm = U["top"][sel].any(0), U["bot"][sel].any(0)
    fl, ll = U["first"][sel].min(0), U["last"][sel].max(0)
    for name, (pres, bank_of, entry, sbanks) in designs.items():
        lay_t = {b: [x for x in range(1, 16) if not pres["top"][b, x]] for b in pres["banks"]}
        lay_b = {b: [x for x in range(1, 16) if not pres["bot"][b, x]] for b in pres["banks"]}
        e = {"layers_free_top": lay_t, "layers_free_bot": lay_b,
             "palettes_on_top": [int(p) for p in range(16) if topm[p].any()],
             "palettes_on_bot": [int(p) for p in range(16) if botm[p].any()]}
        for mode in ("observed", "by_palette"):
            ut = S.used_entries(topm, bank_of, entry, mode == "by_palette")
            ub = S.used_entries(botm, bank_of, entry, mode == "by_palette")
            ft = {b: [x for x in range(1, 16) if (b, x) not in ut] for b in sbanks}
            fbb = {b: [x for x in range(1, 16) if (b, x) not in ub] for b in sbanks}
            first_s, last_s = {}, {}
            for p in range(16):
                if bank_of[p] < 0:
                    continue
                for q in range(1, 16):
                    k_ = (int(bank_of[p]), int(entry[p, q]))
                    if fl[p, q] < 999:
                        first_s[k_] = min(first_s.get(k_, A.WIN_H), int(fl[p, q]))
                    if ll[p, q] >= 0:
                        last_s[k_] = max(last_s.get(k_, -1), int(ll[p, q]))
            fr_t = {**lay_t, **ft}
            fr_b = {**lay_b, **fbb}
            ht = HUD.group_fit(weight["top"], hpal, {b: v for b, v in fr_t.items() if v})
            hb = HUD.group_fit(weight["bot"], hpal, {b: v for b, v in fr_b.items() if v})
            fu = {(b, x): int(pres["first"][b, x]) for b in lay_t for x in lay_t[b]}
            fu.update({(b, x): first_s.get((b, x), A.WIN_H) for b in sbanks for x in ft[b]})
            lu = {(b, x): int(pres["last"][b, x]) for b in lay_b for x in lay_b[b]}
            lu.update({(b, x): last_s.get((b, x), -1) for b in sbanks for x in fbb[b]})
            tk_ = S.take(list(fu), ht["colours5"] - len(ht["merged"]), lambda bx: -fu[bx])
            bk_ = S.take(list(lu), hb["colours5"] - len(hb["merged"]), lambda bx: lu[bx])
            st, smin = LB.schedule_top({f"{b}:{x}": fu[(b, x)] for b, x in tk_})
            sb, bmin = LB.schedule_bot({f"{b}:{x}": lu[(b, x)] + 1 for b, x in bk_})
            e[mode] = {"free_top": sum(len(v) for v in fr_t.values()), "free_bot": sum(len(v) for v in fr_b.values()),
                       "hud_top": [ht["free"], len(ht["merged"]), ht["max_dE"], ht["merged"]],
                       "hud_bot": [hb["free"], len(hb["merged"]), hb["max_dE"], hb["merged"]],
                       "slack": [smin, bmin], "swap_top": [f"{b}:{x}" for b, x in tk_],
                       "swap_bot": [f"{b}:{x}" for b, x in bk_]}
        hudF[name] = e
    res["hud_F"] = hudF
    res["F_ticks"] = nF
    json.dump(res, open(D.RUNS / "arena.json", "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))
    np.savez_compressed(D.RUNS / "arena.npz", B0_L5=B0n, B0_flash_L5=bkL5["B0_flash"], BA=np.asarray(bk["BA"]))
    D.progress("item 5: done")
    print(json.dumps({k: v for k, v in res.items() if k not in ("joint_ladder", "m2b_wayB", "hud_F")}, default=str)[:3000])
    for n, e in hudF.items():
        print(n, {k: v for k, v in e.items() if k not in ("observed", "by_palette")},
              {m: (e[m]["free_top"], e[m]["hud_top"][:3], e[m]["free_bot"], e[m]["hud_bot"][:3], e[m]["slack"])
               for m in ("observed", "by_palette")})


if __name__ == "__main__":
    main()
