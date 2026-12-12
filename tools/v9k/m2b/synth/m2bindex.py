#!/usr/bin/env python3
"""Step m2b, part synth: map 2's previews' index and the figures as a table (make -f Makefile -f tools/v9k/map2.mk
v9prev2).

    ~/.venvs/msxports/bin/python -I tools/v9k/m2b/synth/m2bindex.py PREVDIR [RUNSDIR]

PREVDIR: build/v9k/previews_map2, with the parts' previews (l4t/, l1l4/, l2l3/, arena/, sprites/).
RUNSDIR: the parts' run folders (l1l4/, l2l3/, arena/, sprites/, synth/: their JSON outputs). When given and present, the
figures are collected from them into PREVDIR/figures.json; otherwise PREVDIR/figures.json is read as it is.
Writes PREVDIR/figures.txt (the figures as a table, every figure with its source file) and PREVDIR/index.png (every
preview as a thumbnail under its section, and the table's head). Every figure here is V: read from a part's output
(the measures themselves are the parts'; see build/archive/m2b/m2b.md).
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ST = "ABCDE"


def font(n, mono=False):
    for f in (("/System/Library/Fonts/Menlo.ttc",) if mono else ("/System/Library/Fonts/Helvetica.ttc",
                                                                  "/System/Library/Fonts/SFNS.ttf")):
        try:
            return ImageFont.truetype(f, n)
        except OSError:
            pass
    return ImageFont.load_default()


def jl(p):
    return json.load(open(p))


def sc(d, past="breaks_pct"):
    """(colours shown, mean, p95, % past K3b's guards) of a figures dict."""
    if not d:
        return None
    return [d.get("colours_shown"), d["mean_dE"], d["p95_dE"], d.get(past, d.get("past_guards_pct", d.get("breaks_pct")))]


def hud(e):
    """(free entries, merges, max dE of the merges' fit) of a group fit."""
    return [e["free"], len(e["merged"]), e["max_dE"]]


def collect(R):
    """Every figure of the table, from the parts' outputs under R."""
    F = {"sources": {}}
    src = F["sources"]
    # --- the scenery and the props by stretch
    ly = jl(R / "l1l4/layers.json")
    l4t = jl(R / "synth/l4t/l4t.json")
    fits = jl(R / "l2l3/fits.json")
    pl2 = jl(R / "l2l3/props_l2.json")
    src["scenery"] = "l1l4/layers.json by_stretch (L1, L4 k8); synth/l4t/l4t.json (L4t); l2l3/fits.json (L2t, L3i)"
    F["scenery"] = {
        "L1": {s: sc(ly["by_stretch"][s]["scenery_L1"]) for s in ST},
        "L4": {s: sc(ly["by_stretch"][s]["scenery_L4_k8"]) for s in ST},
        "L4t": {s: sc(l4t["variants"]["L4t"]["by_stretch"][s]["scenery"]) for s in ST},
        "L2t": {s: sc(fits["L2t"]["scenery"][s], "past_guards_pct") for s in ST + "F"},
        "L3": {s: sc(fits["L3i"]["scenery"][s], "past_guards_pct") for s in ST + "F"},
    }
    F["cells_in_A"] = {"L4": {s: ly["by_stretch"][s]["cells_in_A_L4_k8"] for s in ST},
                       "L4t": {s: l4t["variants"]["L4t"]["by_stretch"][s]["cells_in_A"] for s in ST},
                       "moved": {"L4": ly["L4"]["variants"]["8"]["cells_moved"],
                                 "L4t": l4t["variants"]["L4t"]["cells_moved"]}}
    src["props"] = "l1l4/layers.json by_stretch props_k15, props_k8; l2l3/props_l2.json L2t bank0; l2l3/fits.json L3ii"
    F["props"] = {
        "L1 (k15, layer A)": {s: sc(ly["by_stretch"][s]["props_k15"]) for s in ST},
        "L4, L4t (k8, layer A)": {s: sc(ly["by_stretch"][s]["props_k8"]) for s in ST},
        "L2t (sprites, bank 0)": {s: sc(pl2["L2t"]["props"][s]["bank0"], "past_guards_pct") for s in ST},
        "L3 (drawn into A)": {s: sc(fits["L3ii"]["props"][s], "past_guards_pct") for s in ST},
    }
    # --- the police car
    car = ly["car"]
    F["car"] = {"L1 (layer B, entries 11-14 swapped on its lines)": sc(ly["by_stretch"]["A"]["car_L1"]),
                "L1 without the swap": sc(car["L1_in_B_base_bank0"]),
                "L4 (27 of 44 cells in A)": sc(ly["by_stretch"]["A"]["car_L4_k8"]),
                "L4t": sc(l4t["variants"]["L4t"]["by_stretch"]["A"]["car"])}
    src["car"] = "l1l4/layers.json car, by_stretch A; synth/l4t/l4t.json"
    # --- the HUD's colours by swaps
    b = jl(R / "l1l4/bands.json")["designs"]
    bt = jl(R / "synth/l4t/L4t/bands.json")["designs"]
    h2 = jl(R / "l2l3/hud.json")["designs"]
    F["hud"] = {}
    for dn, d in (("L1", b["L1_k15"]), ("L4", b["L4_k8"]), ("L4t", bt["L4_k8"])):
        F["hud"][dn] = {s: {"top": hud(d[s]["hud_top"]), "bot": hud(d[s]["hud_bot"]),
                            "slack": [d[s]["swap_top"]["min_slack_lines"], d[s]["swap_bot"]["min_slack_lines"]]}
                        for s in ST}
    for dn, key in (("L2t", "L2t"), ("L3*", "L3i")):
        F["hud"][dn] = {s: {"top": hud(h2[key][s]["hud_top"]), "bot": hud(h2[key][s]["hud_bot"]), "slack": None}
                        for s in ST + "F"}
    assert jl(R / "synth/l4t/L4t/bands.json")["designs"]["L1_k15"] == b["L1_k15"], "L4t's run must repeat l1l4's L1"
    src["hud"] = ("l1l4/bands.json (L1_k15, L4_k8); synth/l4t/L4t/bands.json L4_k8 (L4t; its L1_k15 equals l1l4's); "
                  "l2l3/hud.json (L2t, L3i)")
    F["play_spare"] = {dn: {s: {"bank0": d[s]["bank0"]["free_play"], "bank1": d[s]["bank1"]["free_play"]} for s in ST}
                       for dn, d in (("L1", b["L1_k15"]), ("L4", b["L4_k8"]), ("L4t", bt["L4_k8"]))}
    # --- the sprites' colour demand
    fd = R / "sprites/fits"
    F["sprites"] = {}
    for name, tag in (("T1: 2 banks (K3b's weights)", "T1_2b_k00_generic_map"),
                      ("T1: 2 banks, every palette weighted >= 2 %", "T1_2b_k00_generic_map_f02"),
                      ("T1: 3 banks", "T1_3b_k00_generic_map"),
                      ("T1: 3 banks, floor 2 %", "T1_3b_k00_generic_map_f02"),
                      ("L2: props and car as sprites, 2 banks", "L2_2b_k00_generic_map"),
                      ("L3: props and car as sprites, 3 banks", "L2_3b_k00_generic_map"),
                      ("map 1 by the same method, 2 banks", "m1all_2b_k00_generic_map")):
        d = jl(fd / f"{tag}.json")
        a, bp = d["all"], d["by_palette"]
        F["sprites"][name] = {"tag": tag, "colours": d["colours_in"], "mean": a["mean_dE"], "p95": a["p95_dE"],
                              "over15": a["over15_pct"], "past": a["breaks_pct"],
                              "p0": bp.get("0", {}).get("mean_dE"), "p9": bp.get("9", {}).get("mean_dE"),
                              "p11": bp.get("11", {}).get("mean_dE"),
                              "failing": sorted({str(f[0]) if isinstance(f, (list, tuple)) else str(f.get("who"))
                                                 for f in (d.get("failing") or [])})}
    src["sprites"] = "sprites/fits/<tag>.json (all, by_palette: 0 RoboCop, 9 the hostage's dress, 11 the chainsaw thug)"
    # --- lines over 16 (cells on all 16 lines, the V9990's count)
    ln = jl(R / "l1l4/lines.json")["runs"]
    F["lines"] = {run: {s: {"arcade": [ln[run][s]["arc_c"]["over16_pct"], ln[run][s]["arc_c"]["most"]],
                            "props_out": [ln[run][s]["l1_c"]["over16_pct"], ln[run][s]["l1_c"]["most"]],
                            "props_out_hud": ln[run][s]["l1_c"]["over16_hud_pct"]} for s in ST} for run in ln}
    src["lines"] = "l1l4/lines.json runs (arc_c, l1_c); arena/measure.json lines (cells)"
    am = jl(R / "arena/measure.json")
    F["arena_lines"] = {run: {w: [am[run]["lines"][w]["cells"]["pct_over16"], am[run]["lines"][w]["cells"]["most"]]
                              for w in ("arcade", "WB", "WB_edge", "WA", "WR")} for run in ("m2n", "m2q")}
    # --- the depth
    dp = jl(R / "synth/depth.json")
    more = jl(R / "arena/more.json")
    F["depth_streets"] = {run: {"explosions in front (l1l4)": [dp[run]["front"]["pixels"], dp[run]["front"]["n_ticks"]],
                                "list 4's order": [dp[run]["order"]["pixels"], dp[run]["order"]["n_ticks"]]}
                          for run in ("m2n", "m2q")}
    F["depth_arena"] = {run: {w: [am[run]["wrong_depth"][w]["pixels_total"], am[run]["wrong_depth"][w]["ticks_with_any"]]
                              for w in ("WB", "WA", "WR", "WAb", "WA2")} for run in ("m2n", "m2q")}
    for run in ("m2n", "m2q"):
        e = more["WB_explosions_bit_by_list4_order"][run]
        F["depth_arena"][run]["WB + list 4's order"] = [e["pixels_total"], e["ticks_with_any"]]
    F["depth_L3_props_in_A"] = {}
    for run in ("m2n", "m2q"):
        c = np.load(R / f"l2l3/cells_{run}.npz")
        st, dep = c["stretch"], c["depth"][:, 0]
        key = (lambda i, s: s) if st.dtype.kind in "US" else (lambda i, s: i)
        F["depth_L3_props_in_A"][run] = {s: [int(dep[st == key(i, s)].sum()), int((dep[st == key(i, s)] > 0).sum())]
                                         for i, s in enumerate("ABCDEF")}
    src["depth"] = ("synth/depth.json (streets, T1); arena/measure.json wrong_depth, arena/more.json "
                    "(WB with list 4's order); l2l3/cells_<run>.npz depth[:, 0] (L3 with the props drawn into A)")
    # --- the arena's ways: work, VRAM, colours
    cost = jl(R / "arena/cost.json")
    F["arena_work"] = {run: cost[run]["way_b"] | {"way_a": cost[run]["way_a"]} for run in ("m2n", "m2q")}
    F["arena_vram"] = {k: more[k] for k in ("wayA_patterns", "wayA_names", "wayA_door_patterns_in_B",
                                            "wayB_total_bytes", "wayB_total_patterns", "L4_far_scenery_cells_under_the_van")}
    F["arena_banks"] = {k: sc(v) for k, v in cost["banks"].items()}
    src["arena"] = "arena/measure.json, cost.json, more.json"
    # --- ROM banks (8 KiB)
    r1 = jl(R / "l1l4/rom.json")
    rt = jl(R / "synth/l4t/rom_L4t/rom.json")
    r2 = jl(R / "l2l3/rom.json")
    F["rom"] = {"L1": [r1["total_L1"]["raw_bytes"], r1["total_L1"]["raw_banks"], r1["total_L1"]["zx0_bytes"],
                       r1["total_L1"]["zx0_banks_one_blob"]],
                "L4": [r1["total_L4"]["raw_bytes"], r1["total_L4"]["raw_banks"], r1["total_L4"]["zx0_bytes"],
                       r1["total_L4"]["zx0_banks_one_blob"]],
                "L4t": [rt["total_L4"]["raw_bytes"], rt["total_L4"]["raw_banks"], rt["total_L4"]["zx0_bytes"],
                        rt["total_L4"]["zx0_banks_one_blob"]]}
    for dn, key in (("L2t", "L2t"), ("L3", "L3i")):
        F["rom"][dn] = [r2[key]["raw_bytes"], r2[key]["raw_banks"], r2[key]["zx0_bytes"], r2[key]["zx0_banks"]]
    F["rom_patterns"] = {"L1": [r1["layer_A_L1"]["patterns"], r1["layer_B"]["patterns"]],
                         "L4": [r1["layer_A_L4"]["patterns"], r1["layer_B"]["patterns"]],
                         "L4t": [rt["layer_A_L4"]["patterns"], rt["layer_B"]["patterns"]],
                         "L2t": [r2["L2t"]["patterns_A"], r2["L2t"]["patterns_B"]],
                         "L3": [r2["L3i"]["patterns_A"], r2["L3i"]["patterns_B"]]}
    src["rom"] = "l1l4/rom.json; synth/l4t/rom_L4t/rom.json (l1l4_rom.py on L4t); l2l3/rom.json"
    return F


def f1(v, n=2):
    return "-" if v is None else (f"{v:.{n}f}" if isinstance(v, float) else str(v))


def table(F):
    """The figures as text lines."""
    L = ["Map 2 (the arcade's round 2) on the V9990: step m2b's figures (2026-12-12). All V, read from the parts' outputs",
         "(sources at the end). dE = CIE76 against the 5-bit colour shown; 'past' = the share of pixels past K3b's hue and",
         "lightness guards. Stretches: A upper street west (cameras 256-447), B east (448-767), C the walkway and the way",
         "down, D lower street west (768-1023), E east (1024-1279), F the van's arena (from T, camera (1280, 512)).",
         "Designs: L1 scenery in B, props in A (15 entries); L4 L1 + far scenery cells in A (props 8 entries, scenery 7);",
         "L4t = L4 with the cells the HUD's top band shows kept in B (recommended); L2t scenery split over A and B, props",
         "as sprites from bank 0; L3 scenery in A (one bank), B empty, a third sprite bank.", ""]
    L.append("1. The scenery: colours shown, mean / p95 dE, % past the guards")
    L.append("   design " + "".join(f"| {s:<22}" for s in ST) + "| F")
    for dn, d in F["scenery"].items():
        row = f"   {dn:<6} "
        for s in ST:
            v = d[s]
            row += f"| {v[0]:>2}c {v[1]:.2f}/{v[2]:4.1f} {v[3]:.3f}% "
        row += f"| {d['F'][1]:.2f}/{d['F'][2]:.1f} {d['F'][3]:.3f}%" if "F" in d else "| (arena: its own bank)"
        L.append(row)
    L.append(f"   cells in layer A: L4 {F['cells_in_A']['moved']['L4']} moved ("
             + ", ".join(f"{s} {F['cells_in_A']['L4'][s]}" for s in ST) + f"); L4t {F['cells_in_A']['moved']['L4t']} ("
             + ", ".join(f"{s} {F['cells_in_A']['L4t'][s]}" for s in ST) + ")")
    L.append("")
    L.append("2. The props ($0A railings, $0B rubble): colours shown, mean / p95 dE, % past")
    for dn, d in F["props"].items():
        L.append(f"   {dn:<23}" + "".join(f"| {d[s][0]:>2}c {d[s][1]:.2f}/{d[s][2]:4.1f} {d[s][3]:.1f}% " for s in ST))
    L.append("")
    L.append("3. The police car $19 (stretch A): colours shown, mean / p95 dE, % past")
    for dn, v in F["car"].items():
        L.append(f"   {dn:<50} {v[0]}c {v[1]:.2f}/{v[2]:.1f} {v[3]:.3f}%")
    L.append("")
    L.append("4. The HUD by raster swaps: top group (17 colours) / bottom group (13): free entries, merges, max dE;")
    L.append("   swap slack in lines (top put-back / bottom writes; TM2E's aim 2). 'exact' = no merge")
    for dn, d in F["hud"].items():
        row = f"   {dn:<4} "
        for s in (ST + "F" if "F" in d else ST):
            e = d[s]
            t = "exact" if e["top"][1] == 0 else f"{e['top'][1]}m/{e['top'][2]:.0f}"
            bb = "exact" if e["bot"][1] == 0 else f"{e['bot'][1]}m/{e['bot'][2]:.0f}"
            sl = "" if e["slack"] is None else f" s{e['slack'][0]}/{e['slack'][1]}"
            row += f"| {s} {e['top'][0]:>2}:{t} {e['bot'][0]:>2}:{bb}{sl} "
        L.append(row)
    L.append("   L3*: bank 1's free entries only; under L3 the rest come from bank 0, the third sprite bank, so its pieces")
    L.append("   keep off the HUD's bands (l2l3: about window lines 49-187)")
    L.append("   layer entries spare for the sprites on the play band (bank 0 + bank 1): "
             + "; ".join(f"{dn} " + ", ".join(f"{s} {len(v[s]['bank0']) + len(v[s]['bank1'])}" for s in ST)
                         for dn, v in F["play_spare"].items()))
    L.append("")
    L.append("5. The sprites' colours (T1's demand: 100 colours in 11 palettes, the props, the van and the car out),")
    L.append("   window A of both runs: colours, mean / p95 dE, % over 15, % past; RoboCop (p0), the hostage's dress (p9),")
    L.append("   the chainsaw thug (p11); who is past the guards")
    for name, v in F["sprites"].items():
        L.append(f"   {name:<45} {v['colours']:>3} {v['mean']:.2f}/{v['p95']:4.1f} {v['over15']:.2f}% {v['past']:.3f}% "
                 f"| p0 {f1(v['p0'])} p9 {f1(v['p9'])} p11 {f1(v['p11'])} | {', '.join(v['failing']) or 'none'}")
    L.append("")
    L.append("6. Ticks with a line over 16 sprites (%, the most on a line): the arcade's list / the props out of the")
    L.append("   sprites (T1: L1, L4, L4t) / the same with the HUD's sprites. L2 and L3 keep the props as sprites (the")
    L.append("   arcade's column)")
    for run, d in F["lines"].items():
        L.append(f"   {run} " + "".join(f"| {s} {d[s]['arcade'][0]:.1f}%({d[s]['arcade'][1]}) -> {d[s]['props_out'][0]:.1f}%"
                                      f"({d[s]['props_out'][1]}) {d[s]['props_out_hud']:.1f}% " for s in ST))
    for run, d in F["arena_lines"].items():
        L.append(f"   {run} F: " + ", ".join(f"{w} {v[0]:.1f}% ({v[1]})" for w, v in d.items()))
    L.append("")
    L.append("7. Wrong-depth pixels against the arcade's list order, window A, every tick (pixels, ticks)")
    for run, d in F["depth_streets"].items():
        L.append(f"   streets A-E, T1, {run}: " + "; ".join(f"{k} {v[0]} px in {v[1]}" for k, v in d.items()))
    for run, d in F["depth_L3_props_in_A"].items():
        L.append(f"   L3 with the props drawn into A, {run}: " + ", ".join(f"{s} {v[0]} px in {v[1]}" for s, v in d.items()))
    for run, d in F["depth_arena"].items():
        L.append(f"   arena F, {run}: " + "; ".join(f"{w} {v[0]} px in {v[1]}" for w, v in d.items()))
    L.append("   (WB: the van drawn into layer B, the props in A; WA: the van alone in A, the props as sprites; WR: the")
    L.append("   van alone in B, R#27 = 04h; WAb: WA with the props in B behind the boots; WA2: the van and the props in A)")
    L.append("")
    L.append("8. The arena's ways: Way B's canvas work (openMSX's command rates, K0) and VRAM")
    for run, v in F["arena_work"].items():
        L.append(f"   {run}: {v['pictures_redrawn']} pictures redrawn ({v['pct_redrawn']}%), mean {v['dots_mean_redrawn']:.0f}"
                 f" dots = {v['ms_mean_redrawn']} ms, max {v['dots_max']} dots = {v['ms_max']} ms, {v['vs_k4h_dots']}x "
                 f"K4h's slot; Way A: {v['way_a']['x_scroll_writes']} X-scroll writes, {v['way_a']['wheel_frame_changes']}"
                 f" wheel changes, {v['way_a']['flash_on_off_events']} flash edges")
    L.append("   VRAM: " + ", ".join(f"{k} {v}" for k, v in F["arena_vram"].items()))
    L.append("   banks: " + "; ".join(f"{k} {v[1]:.2f}/{v[2]:.1f} {v[3]:.1f}%" for k, v in F["arena_banks"].items()
                                     if k.startswith(("scenery_black+8", "scenery_black+15", "van_15", "van_7", "van_8"))))
    L.append("")
    L.append("9. ROM (8 KiB banks): raw bytes (banks) / ZX0 bytes (banks); patterns A / B")
    for dn, v in F["rom"].items():
        p = F["rom_patterns"][dn]
        L.append(f"   {dn:<4} {v[0]:>6} ({v[1]:>2}) / {v[2]:>6} ({v[3]})   patterns {p[0]} / {p[1]}")
    L.append("")
    L.append("Sources (the parts' run folders: map2.mk's V9M2BRUNS, the scripts' M2B_RUNS):")
    for k, v in F["sources"].items():
        L.append(f"   {k}: {v}")
    return L


SECTIONS = [
    ("Streets, the recommended design L4t: MAME | L1 | L4t (A-E, a typical and the worst-colour position)", "l4t",
     ["A_typical_m2q_t00080", "A_worst_m2q_t00140", "B_typical_m2q_t00260", "B_worst_m2n_t00260",
      "C_typical_m2n_t00560", "C_worst_m2n_t00680", "D_typical_m2q_t00720", "D_worst_m2q_t00780",
      "E_typical_m2n_t01080", "E_worst_m2q_t00880"]),
    ("Streets, L2 and L3: MAME | L2 | L3 (props as sprites) | L3 (props drawn into A)", "l2l3",
     [f"stretch_{s}_{k}" for s in ST for k in ("typical", "worst")]),
    ("The van's arena (F): MAME | Way B | Way A (Way R's picture is Way A's)", "arena",
     ["arena_passenger_t1840", "arena_robocop_t1980", "arena_flash_t1340"]),
    ("The props, the car and the worst tiles (L4t: MAME | L1 | L4t | the props' pixels; L2/L3 as above)", None,
     ["l4t/rubble_boots_m2q_t00180", "l4t/railings_char_m2q_t00420", "l4t/explosion_rubble_m2n_t00251",
      "l4t/help_nearest_m2n_t00120", "l4t/police_car_m2n_t00020", "l2l3/boots", "l2l3/boom_help", "l2l3/help_rubble",
      "l2l3/car", "l4t/worst_tiles", "l2l3/worst_tiles"]),
    ("The characters' colours: arcade | 2 banks | 2 banks, floor 2 % | 3 banks | 3 banks, floor 2 %", "sprites",
     ["09_robocop", "10_the_hit_flash_on_robocop", "01_the_hostage__04__record_4_s_teal_dress",
      "02_the_chainsaw_thug__09", "03_01_thug", "08_01_thug", "04_1d_thrower", "06_03_taker",
      "05_02_gunman_up_high___falling", "07_02_gunman_up_high___falling"]),
]


def index(P, lines):
    W, COLS, GAP, CAPH = 2400, 3, 12, 22
    cw = (W - GAP * (COLS + 1)) // COLS
    blocks = []
    f_t, f_s, f_c = font(30), font(22), font(15)
    for title, sub, names in SECTIONS:
        ims = []
        for n in names:
            p = P / (f"{sub}/{n}.png" if sub else f"{n}.png")
            if p.exists():
                ims.append((str(p.relative_to(P)), Image.open(p).convert("RGB")))
        blocks.append((title, ims))
    # heights
    def thumb(im):
        s = cw / im.width
        return im.resize((cw, max(1, round(im.height * s))), Image.LANCZOS)
    rows = []
    for title, ims in blocks:
        th = [(c, thumb(im)) for c, im in ims]
        grid = [th[i:i + COLS] for i in range(0, len(th), COLS)]
        rows.append((title, grid))
    tf = font(14, mono=True)
    head = lines[:]
    line_h = 17
    table_h = line_h * len(head) + 50
    H = 60 + sum(40 + sum(max(t.height for _, t in g) + CAPH + GAP for g in grid) for _, grid in rows) + table_h
    img = Image.new("RGB", (W, H), (16, 16, 18))
    d = ImageDraw.Draw(img)
    d.text((GAP, 14), "Map 2 (round 2) on the V9990, step m2b: the previews (MAME beside the port's pictures) and the "
                      "figures. Recommended: L4t on the streets, Way B in the van's arena.", font=f_t, fill=(235, 235, 235))
    y = 60
    for title, grid in rows:
        d.rectangle([0, y, W, y + 34], fill=(40, 44, 52))
        d.text((GAP, y + 6), title, font=f_s, fill=(250, 220, 120))
        y += 40
        for g in grid:
            hh = max(t.height for _, t in g)
            for k, (cap, t) in enumerate(g):
                x = GAP + k * (cw + GAP)
                d.text((x, y + 2), cap, font=f_c, fill=(200, 200, 200))
                img.paste(t, (x, y + CAPH))
            y += hh + CAPH + GAP
    d.rectangle([0, y, W, y + 34], fill=(40, 44, 52))
    d.text((GAP, y + 6), "The figures (figures.txt beside this picture)", font=f_s, fill=(250, 220, 120))
    y += 44
    for ln in head:
        d.text((GAP, y), ln, font=tf, fill=(225, 225, 225))
        y += line_h
    img = img.crop((0, 0, W, min(H, y + 20)))
    img.save(P / "index.png", optimize=True)
    return img.size


def main(P, R=None):
    P = Path(P)
    if R is not None and Path(R).is_dir():
        F = collect(Path(R))
        json.dump(F, open(P / "figures.json", "w"), indent=1)
    F = jl(P / "figures.json")
    lines = table(F)
    (P / "figures.txt").write_text("\n".join(lines) + "\n")
    size = index(P, lines)
    print(f"{P / 'index.png'}: {size[0]} x {size[1]}; {P / 'figures.txt'}: {len(lines)} lines")


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    main(*sys.argv[1:])
