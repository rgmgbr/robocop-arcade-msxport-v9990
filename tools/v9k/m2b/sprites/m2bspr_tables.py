#!/usr/bin/env python3
"""Step m2b, part "sprites" (2026-12-12): the tables of map 2's sprite colour demand, from the census and the fits.

    V9K_MAP=2 ~/.venvs/msxports/bin/python -I tools/v9k/m2b/sprites/m2bspr_tables.py OUT    (after m2bspr_fit.py)

Prints the tables (markdown) and writes OUT/figures.json with the same numbers.
"""
import collections
import json
import os
import sys
from pathlib import Path

import numpy as np

os.environ.setdefault("V9K_MAP", "2")
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1]), str(HERE.parents[2]), str(HERE)]
from m2bspr_census import name  # noqa: E402
from m2bspr_fit import PAL_NAMES  # noqa: E402

SHARED = {4: "explosions, shots, bullets, HELP, the van's smoke and gun flash, the drum",
          8: "the taker $03; the +$13 8 records ($01 v2, $02 44/47/49/56)", 10: "the thugs $01 v1/v4, $2B, $02 5/65, "
          "guns, the window gunman, the riders", 12: "$1D, the bars $11, $01 v2/v3", 15: "the hit flash"}


def pname(p):
    return PAL_NAMES.get(p) or SHARED.get(p, "")


def fig(a):
    if not a:
        return "-"
    return f"{a['mean_dE']} / {a['p95_dE']} / {a['over15_pct']} % / {a['breaks_pct']} %"


CHAR_PALS = (0, 3, 8, 9, 10, 11, 12, 15)     # the characters' palettes (4, 6, 7: shots, explosions, crates, pickups)


def chars(res):
    """The characters' palettes alone: their pixels' mean dE, share over 15, share past the guards, worst palette."""
    bp = res["by_palette"]
    ps = [str(p) for p in CHAR_PALS if str(p) in bp]
    W = sum(bp[p]["pixels"] for p in ps)
    worst = max(ps, key=lambda p: bp[p]["mean_dE"])
    return {"mean_dE": round(sum(bp[p]["mean_dE"] * bp[p]["pixels"] for p in ps) / W, 2),
            "over15_pct": round(sum(bp[p]["over15_pct"] * bp[p]["pixels"] for p in ps) / W, 2),
            "breaks_pct": round(sum(bp[p]["breaks_pct"] * bp[p]["pixels"] for p in ps) / W, 3),
            "worst": f"p{worst} {bp[worst]['mean_dE']}", "robocop": bp.get("0", {}).get("mean_dE")}


def cfig(c):
    return f"{c['mean_dE']} / {c['over15_pct']} % / {c['breaks_pct']} % (worst {c['worst']}, RoboCop {c['robocop']})"


def who_list(res):
    seen = collections.OrderedDict()
    for c in res["failing"]:
        k = (c["who"] if c["palette"] in PAL_NAMES else c["type"], c["palette"])
        seen.setdefault(k, 0)
        seen[k] += int(round(c["breaks_pct"] * c["pixels"] / 100))
    return seen


def main(argv):
    out = Path(argv[1])
    F = lambda t: json.load(open(out / "fits" / f"{t}.json"))  # noqa: E731
    cen = json.load(open(out / "census.json"))
    figs = {}
    pr = print
    # 1. the census by stretch
    pr("### 1. The sprites on window A, by stretch (V: m2bspr_census.py; colours a tick = distinct colours of the "
       "sprite pixels window A shows)\n")
    pr("| Run, stretch | Ticks | Camera x / y | Colours a tick, mean / max (24-bit) | 15-bit mean / max | Palettes a "
       "tick, mean / max | Colours over the stretch (24-bit / 15-bit) | Palettes shown (% of the sprite pixels, >= 1 %) |")
    pr("|---|---|---|---|---|---|---|---|")
    for k, e in cen["by_stretch"].items():
        pals = ", ".join(f"{p} {v}" for p, v in e["palettes"].items() if v >= 1)
        pr(f"| {k} | {e['ticks']} | {e['cam_x'][0]}-{e['cam_x'][1]} / {e['cam_y'][0]}-{e['cam_y'][1]} | "
           f"{e['win_colours24_mean']} / {e['win_colours24_max']} (t {e['win_colours24_max_tick']}) | "
           f"{e['win_colours15_mean']} / {e['win_colours15_max']} | {e['win_palettes_mean']} / {e['win_palettes_max']} | "
           f"{e['union_colours24']} / {e['union_colours15']} | {pals} |")
    figs["census"] = cen["by_stretch"]
    # 2. the k tables
    pr("\n### 2. T1's demand in two sprite banks plus k spare entries (V: m2bspr_fit.py, chain mode)\n")
    pr("Figures: mean dE / p95 / share over 15 / share past K3b's guards, over the demand's 13,506,217 window-A pixels "
       "(m2n + m2q). The characters' palettes: 0, 3, 8, 9, 10, 11, 12, 15 (not 4, 6, 7: shots, explosions, smoke, crates, "
       "pickups). A design can always leave spare entries unused, so the figure at k is at least as good as at any k' < k.\n")
    pr("| k | generic: the fit at k | its characters past the guards | the characters' palettes alone (mean / over 15 / "
       "past) | floor 2 %: the fit at k | floor 2 %: the characters' palettes | L1: sprites (props' colours usable) | L1: "
       "the props in 15 - k entries | L1, floor 2 % | T1car (the car as sprites) |")
    pr("|---|---|---|---|---|---|---|---|---|---|")
    rows = []
    for k in range(16):
        g = F(f"T1_2b_k{k:02d}_generic_map")
        lp = F(f"T1_2b_k{k:02d}_L1props_map")
        a = g["all"]
        w = who_list(g)
        tc = out / "fits" / f"T1car_2b_k{k:02d}_generic_map.json"
        car = fig(json.load(open(tc))["all"]) if tc.exists() else ""
        pa = lp.get("props_in_A") or {}
        props = fig(pa) if pa.get("pixels") else "-"
        ff = out / "fits" / f"T1_2b_k{k:02d}_generic_map_f02.json"
        fl = json.load(open(ff)) if ff.exists() else None
        lf = out / "fits" / f"T1_2b_k{k:02d}_L1props_map_f02.json"
        lfl = json.load(open(lf)) if lf.exists() else None
        pr(f"| {k} | {fig(a)} | {len(w)}: " + ", ".join(f"{n} p{p} ({px} px)" for (n, p), px in w.items()) +
           f" | {cfig(chars(g))} | {fig(fl['all']) if fl else '-'} | {cfig(chars(fl)) if fl else '-'} | {fig(lp['all'])} | "
           f"{props} | {fig(lfl['all']) if lfl else '-'} | {car} |")
        rows.append({"k": k, "generic": a, "failing": [list(x) + [v] for x, v in w.items()], "characters": chars(g),
                     "floor2": fl["all"] if fl else None, "floor2_characters": chars(fl) if fl else None,
                     "floor2_failing": [list(x) + [v] for x, v in who_list(fl).items()] if fl else None,
                     "L1props": lp["all"], "props_in_A": pa, "L1props_floor2": lfl["all"] if lfl else None,
                     "assign": g["assign"], "start": g.get("start")})
    figs["k_table"] = rows
    # 3. the other designs' banks
    pr("\n### 3. Three banks, the other demands, a weight floor, and map 1 (V: m2bspr_fit.py)\n")
    pr("| Config | Demand (classes) | Banks | Colours in (8-bit) / palettes | mean / p95 / over 15 / past | "
       "Characters past the guards | Palettes to banks |")
    pr("|---|---|---|---|---|---|---|")
    other = [("T1_2b_k00_generic_map", "T1: the play's sprites (L1, L4)"), ("T1_3b_k00_generic_map", "T1 (L3 with the props and the car drawn into A)"),
             ("T1_2b_k00_generic_map_f02", "T1, every palette's weight >= 2 % of the fit's"), ("T1_2b_k00_generic_map_f05", "T1, floor 5 %"),
             ("T1_3b_k00_generic_map_f02", "T1, floor 2 %"), ("T1_3b_k00_generic_map_f05", "T1, floor 5 %"),
             ("T1car_2b_k00_generic_map", "T1 + the car as sprites"), ("T1car_3b_k00_generic_map", "T1 + the car as sprites"),
             ("L2_2b_k00_generic_map", "L2: + the props and the car as sprites"), ("L2_3b_k00_generic_map", "L3 with the props as sprites"),
             ("arcade_2b_k00_generic_map", "everything the arcade draws as sprites (the van too)"),
             ("arcade_3b_k00_generic_map", "the same"), ("m1all_2b_k00_generic_map", "map 1 (capture m1, 9,000 ticks), every palette"),
             ("m1all_3b_k00_generic_map", "map 1, the same")]
    figs["designs"] = {}
    for t, label in other:
        r = F(t)
        w = who_list(r)
        banks = collections.defaultdict(list)
        for p, b in r["assign"].items():
            banks[b].append(int(p))
        pr(f"| {t} | {label} | {len(r['sizes'])} | {r['colours_in']} / {len(r['palettes'])} | {fig(r['all'])} | "
           + (", ".join(f"{n} p{p} ({px} px)" for (n, p), px in w.items()) or "none") + " | "
           + "; ".join(f"{b}: {sorted(v)}" for b, v in sorted(banks.items())) + " |")
        figs["designs"][t] = {"label": label, "all": r["all"], "failing": [list(x) + [v] for x, v in w.items()],
                              "assign": r["assign"], "by_palette": r["by_palette"], "banks5": r["banks5"]}
    pr("\nMap 1's sprites as K3b chose them (build/archive/k3b/k3b.md; its own weights: the cells' pixels of ticks 0-1400): "
       "4.24 / 11.0 / 0.73 % / 0.")
    # 4. by stretch
    pr("\n### 4. By stretch: the map's banks, and each stretch's own banks (scene banks, K3b's (b)) (V)\n")
    pr("| Stretch | T1, 2 banks (the map's) | T1, 3 banks (the map's) | T1, 2 banks, floor 2 % | T1, 2 banks of the stretch's "
       "own | T1, 3 banks of its own | L2, 2 banks of its own |")
    pr("|---|---|---|---|---|---|---|")
    m2, m3, mf = F("T1_2b_k00_generic_map"), F("T1_3b_k00_generic_map"), F("T1_2b_k00_generic_map_f02")
    figs["by_stretch"] = {}
    for s in "ABCDEF":
        o2, o3, l2 = F(f"T1_2b_k00_generic_{s}"), F(f"T1_3b_k00_generic_{s}"), F(f"L2_2b_k00_generic_{s}")
        pr(f"| {s} | {fig(m2['by_stretch'].get(s))} | {fig(m3['by_stretch'].get(s))} | {fig(mf['by_stretch'].get(s))} | "
           f"{fig(o2['all'])} | {fig(o3['all'])} | {fig(l2['all'])} |")
        figs["by_stretch"][s] = {"map_2b": m2["by_stretch"].get(s), "map_3b": m3["by_stretch"].get(s),
                                 "map_2b_f02": mf["by_stretch"].get(s), "own_2b": o2["all"], "own_3b": o3["all"],
                                 "own_L2_2b": l2["all"]}
    # 5. by palette
    pr("\n### 5. By palette (each palette = the characters that draw with it; V)\n")
    fits5 = [("2 banks", "T1_2b_k00_generic_map"), ("2 banks, floor 2 %", "T1_2b_k00_generic_map_f02"),
             ("3 banks", "T1_3b_k00_generic_map"), ("3 banks, floor 2 %", "T1_3b_k00_generic_map_f02"),
             ("map 1 (K3b, its own weights)", None)]
    m1k3b = json.load(open(Path(os.environ.get("M2BSPR_M1", "build/v9k/map1/sprites.json"))))["figures_by_palette"] \
        if Path(os.environ.get("M2BSPR_M1", "build/v9k/map1/sprites.json")).exists() else {}
    pr("| Palette | Who | Pixels | " + " | ".join(l for l, _ in fits5) + " |")
    pr("|---|---|---|" + "---|" * len(fits5))
    figs["by_palette"] = {}
    for p in m2["palettes"]:
        cells = []
        for l, t in fits5:
            if t is None:
                f = m1k3b.get(str(p))
                cells.append(f"{f['mean_dE']} / {f['p95_dE']} / {f['over15_pct']} %" if f else "-")
            else:
                cells.append(fig(F(t)["by_palette"].get(str(p))))
        pr(f"| {p} | {pname(p)} | {m2['by_palette'][str(p)]['pixels']} | " + " | ".join(cells) + " |")
        figs["by_palette"][p] = {t: F(t)["by_palette"].get(str(p)) for _, t in fits5 if t}
    # 6. the failing characters in detail
    pr("\n### 6. The pixels past K3b's guards, in detail (V)\n")
    for t in ("T1_2b_k00_generic_map", "T1_3b_k00_generic_map", "L2_2b_k00_generic_map", "L2_3b_k00_generic_map"):
        r = F(t)
        pr(f"**{t}** ({fig(r['all'])}):")
        if not r["failing"]:
            pr("- none")
        agg = collections.OrderedDict()
        for c in r["failing"]:
            k = (c["who"] if c["palette"] in PAL_NAMES else c["type"], c["palette"])
            e = agg.setdefault(k, {"px": 0, "pixels": 0, "pens": {}, "worst": None})
            e["px"] += int(round(c["breaks_pct"] * c["pixels"] / 100))
            e["pixels"] += c["pixels"]
            for d in c["pen_detail"]:
                e["pens"][d["pen"]] = d
            if e["worst"] is None or c["worst"]["pixels_past"] > e["worst"]["pixels_past"]:
                e["worst"] = c["worst"]
        for (who, p), e in list(agg.items())[:14]:
            pens = "; ".join(f"pen {q}: {tuple(d['arcade'])} shown {tuple(d['shown'])} (dE {d['dE']}, "
                             f"{'hue' if d['hue'] else 'lightness'})" for q, d in sorted(e["pens"].items()))
            w = e["worst"]
            pr(f"- {who}, palette {p}: {e['px']} of {e['pixels']} px ({100 * e['px'] / max(1, e['pixels']):.2f} %); {pens}; "
               f"most at MAME run {w['run']} tick {w['tick']}, stretch {w['stretch']}, camera ({w['camera'][0]}, "
               f"{w['camera'][1]}), {w['pixels_past']} px")
        if len(agg) > 14:
            pr(f"- ... {len(agg) - 14} more (attribution by place of the same pens)")
    with open(out / "figures.json", "w") as fh:
        json.dump(figs, fh, indent=1, default=int)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
