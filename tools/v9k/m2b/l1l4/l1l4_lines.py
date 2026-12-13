#!/usr/bin/env python3
"""Step m2b, part l1l4: the lines over 16 sprites and the depth of designs L1 and L4, tick by tick over MAME runs m2n
and m2q (stretches A-E), from MAME's lists.

    V9K_MAP=2 ~/.venvs/msxports/bin/python -I tools/v9k/m2b/l1l4/l1l4_lines.py      (after l1l4_layers.py)

Lines (window A's lines 0-211 = raster 36-247; a cell counts on a line when its 16 lines cover it and its x meets
0-255, as arcade.md c.1): "cells" each cell on all 16 lines (as the V9990 counts a sprite), "pix" only the lines where
the cell has an opaque pixel. Sets: the arcade (every cell), L1/L4 (no prop cell: the props are layer A), L1/L4 with
the car in a layer (no car or light cell either), and each with the HUD's sprites (map 2's v9hud.py: 8 a line on
window lines 0-15, 6 on 16-31, 7 on 196-211).
Depth (V9990 P1's rules, [AM] p. 32 (PDF 38): a sprite with PR1 = 1 is behind the front layer A; the first listed
sprite with a colour at a pixel is the one picked, K0 and tools/v9990screen.py): the arcade's picture of the tick
(every cell in draw order, later over earlier, over the scenery) against
- L1: layer A = the props (static), layer B = the scenery and the car; the sprite table: the explosions $0E and the
  HELP bubble first (no PR1), then every other cell in the arcade's front-to-back order with PR1 = 1;
- L4 (k = 8): layer A = the props and the moved scenery cells' pixels; a cell (piece) whose 16 x 16 box meets a prop
  cell's box has PR1 = 1, any other cell none; the explosions and HELP none; the table in the arcade's front-to-back
  order with the explosions and HELP first.
A pixel is wrong when the source it shows (a sprite cell, the props, the car, the scenery) differs from the arcade's.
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
WT = A.WIN_TOP              # 36: window line 0 = raster line 36
HUD_LINES = np.zeros(A.WIN_H, np.int64)
HUD_LINES[0:16], HUD_LINES[16:32], HUD_LINES[196:212] = 8, 6, 7
SCEN, PROP, CAR = -1, -2, -3


def crop(a, wx, wy, h=A.WIN_H, w=256):
    out = np.zeros((h, w) + a.shape[2:], a.dtype)
    r0, r1, c0, c1 = max(wy, Y0), min(wy + h, Y0 + a.shape[0]), max(wx, X0), min(wx + w, X0 + a.shape[1])
    if r0 < r1 and c0 < c1:
        out[r0 - wy:r1 - wy, c0 - wx:c1 - wx] = a[r0 - Y0:r1 - Y0, c0 - X0:c1 - X0]
    return out


def main():
    L.progress("lines: start")
    R = pickle.load(open(L.OUT / "runs.pkl", "rb"))
    Ld = np.load(L.OUT / "layers.npz")
    L4 = np.load(L.OUT / "layers_L4.npz")
    prop_m = Ld["prop_mask"]
    car_m = Ld["car_mask"].copy()          # the car's body; its light's phase comes from the tick's cells (layer B's
                                            # names rewritten when the phase changes: 3 phases, 6 patterns)
    mv = np.repeat(np.repeat(L4["moved_k8"], 8, 0), 8, 1)
    a4 = mv & (L4["show4_k8"] != Ld["show1"]).any(-1)          # L4's layer-A scenery (and car) pixels
    boxes = [(int(x), int(y)) for x, y, p in Ld["boxes"]]
    res = {"hud_lines": "8 on 0-15, 6 on 16-31, 7 on 196-211", "runs": {}}
    worst = {}
    for run, d in R.items():
        per = {}
        for t in sorted(d):
            cx, cy, s, cl, kk = d[t]
            if s == "F":
                continue
            wx, wy = cx, cy + WT
            # --- the lines
            cnt = {k: np.zeros(A.WIN_H, np.int64) for k in ("arc_c", "arc_p", "l1_c", "l1_p", "l1car_c", "l1car_p")}
            off = {"prop": np.zeros(A.WIN_H, np.int64), "car": np.zeros(A.WIN_H, np.int64)}
            for (code, p, fx, fy, x, y), k in zip(cl, kk):
                if not (-16 < x < 256):
                    continue
                c = L.pens(code, fx, fy)
                rows = c.any(1)
                for r in range(16):
                    ln = y + r - WT
                    if 0 <= ln < A.WIN_H:
                        cnt["arc_c"][ln] += 1
                        cnt["arc_p"][ln] += rows[r]
                        if k != "prop":
                            cnt["l1_c"][ln] += 1
                            cnt["l1_p"][ln] += rows[r]
                        if k not in ("prop", "car", "light"):
                            cnt["l1car_c"][ln] += 1
                            cnt["l1car_p"][ln] += rows[r]
                        if k == "prop":
                            off["prop"][ln] += 1
                        elif k in ("car", "light"):
                            off["car"][ln] += 1
            row = {"s": s}
            for k, v in cnt.items():
                row[k] = int(v.max())
                row[k + "_hud"] = int((v + HUD_LINES).max())
                row[k + "_n"] = int((v > 16).sum())
                row[k + "_hud_n"] = int(((v + HUD_LINES) > 16).sum())
            crowded = cnt["arc_c"] > 16
            row["off_prop_crowded"] = int(off["prop"][crowded].sum())
            row["off_car_crowded"] = int(off["car"][crowded].sum())
            row["off_prop_worst"] = int(off["prop"][int(np.argmax(cnt["arc_c"]))])
            # --- the depth
            arc = np.full((A.WIN_H, 256), SCEN, np.int64)
            arc_prop_now = np.zeros((A.WIN_H, 256), bool)
            masks = []
            for i, ((code, p, fx, fy, x, y), k) in enumerate(zip(cl, kk)):
                c = L.pens(code, fx, fy) > 0
                r0, c0 = y - WT, x
                rs, re = max(0, r0), min(A.WIN_H, r0 + 16)
                cs, ce = max(0, c0), min(256, c0 + 16)
                if rs >= re or cs >= ce:
                    masks.append(None)
                    continue
                sub = c[rs - r0:re - r0, cs - c0:ce - c0]
                lab = PROP if k == "prop" else CAR if k in ("car", "light") else i
                tgt = arc[rs:re, cs:ce]
                tgt[sub] = lab
                if k == "prop":
                    arc_prop_now[rs:re, cs:ce] |= sub
                masks.append((rs, re, cs, ce, sub))
            stat_prop = crop(prop_m, wx, wy)
            stat_car = crop(car_m, wx, wy)
            for i, k in enumerate(kk):
                if k == "light" and masks[i] is not None:
                    rs, re, cs, ce, sub = masks[i]
                    stat_car[rs:re, cs:ce] |= sub
            stat_a4 = crop(a4, wx, wy)
            res_t = {}
            for dn in ("L1", "L4"):
                order = [i for i in range(len(cl)) if kk[i] in ("boom", "help")][::-1] + \
                        [i for i in range(len(cl)) if kk[i] not in ("boom", "help", "prop", "car", "light")][::-1]
                first = np.full((A.WIN_H, 256), -1, np.int64)
                for i in order[::-1]:                        # the first in table order ends on top
                    if masks[i] is None:
                        continue
                    rs, re, cs, ce, sub = masks[i]
                    first[rs:re, cs:ce][sub] = i
                aop = stat_prop | (stat_a4 if dn == "L4" else False)
                alab = np.where(stat_prop, PROP, np.where(stat_car, CAR, SCEN))
                blab = np.where(stat_car, CAR, SCEN)
                if dn == "L1":
                    back = np.array([kk[i] not in ("boom", "help") for i in range(len(cl))] + [False])
                else:
                    bk = []
                    for i, ((code, p, fx, fy, x, y), k) in enumerate(zip(cl, kk)):
                        bxw, byw = cx + x, cy + y
                        meet = any(bx < bxw + 16 and bxw < bx + 16 and by < byw + 16 and byw < by + 16 for bx, by in boxes)
                        bk.append(meet and k not in ("boom", "help"))
                    back = np.array(bk + [False])
                fb = back[first]                             # first == -1 -> the extra False
                shown = np.where(first >= 0, np.where(fb & aop, alab, first), np.where(aop, alab, blab))
                wrong = shown != arc
                charr = (arc >= 0) & np.isin(arc, [i for i in range(len(cl)) if kk[i] == "other"])
                chars = (shown >= 0) & np.isin(shown, [i for i in range(len(cl)) if kk[i] == "other"])
                culled = stat_prop & ~arc_prop_now
                res_t[dn] = {"wrong": int(wrong.sum()),
                             "char_hidden": int((wrong & charr & ~culled).sum()),
                             "char_wrongly_shown": int((wrong & chars & ~culled).sum()),
                             "char_by_culled_prop": int((wrong & (charr | chars) & culled).sum()),
                             "boom_help_vs_prop": int((wrong & np.isin(arc, [i for i in range(len(cl)) if kk[i] in ("boom", "help")])).sum()
                                                      + int((wrong & np.isin(shown, [i for i in range(len(cl)) if kk[i] in ("boom", "help")]) & (arc == PROP)).sum())),
                             "prop_culled_px": int((culled & (arc == SCEN)).sum())}
            row["depth"] = res_t
            per[t] = row
        out = {}
        for sn in "ABCDE":
            rows = [r for r in per.values() if r["s"] == sn]
            if not rows:
                continue
            n = len(rows)
            e = {"ticks": n}
            for k in ("arc_c", "arc_p", "l1_c", "l1_p", "l1car_c", "l1car_p"):
                e[k] = {"over16_pct": round(100 * sum(r[k] > 16 for r in rows) / n, 1), "most": max(r[k] for r in rows),
                        "over16_hud_pct": round(100 * sum(r[k + "_hud"] > 16 for r in rows) / n, 1),
                        "most_hud": max(r[k + "_hud"] for r in rows)}
            crowd = [r for r in rows if r["arc_c"] > 16]
            e["crowded_ticks"] = len(crowd)
            e["fixed_by_props_out_pct"] = round(100 * sum(r["l1_c"] <= 16 for r in crowd) / len(crowd), 1) if crowd else None
            e["fixed_by_props_car_out_pct"] = round(100 * sum(r["l1car_c"] <= 16 for r in crowd) / len(crowd), 1) if crowd else None
            e["prop_cells_off_crowded_lines"] = sum(r["off_prop_crowded"] for r in rows)
            e["car_cells_off_crowded_lines"] = sum(r["off_car_crowded"] for r in rows)
            e["prop_cells_on_worst_line_mean"] = round(float(np.mean([r["off_prop_worst"] for r in crowd])), 2) if crowd else None
            for dn in ("L1", "L4"):
                dd = [r["depth"][dn] for r in rows]
                e[f"depth_{dn}"] = {
                    "ticks_char_wrong": sum((x["char_hidden"] + x["char_wrongly_shown"]) > 0 for x in dd),
                    "char_hidden_px": sum(x["char_hidden"] for x in dd),
                    "char_wrongly_shown_px": sum(x["char_wrongly_shown"] for x in dd),
                    "ticks_char_by_culled_prop": sum(x["char_by_culled_prop"] > 0 for x in dd),
                    "char_by_culled_prop_px": sum(x["char_by_culled_prop"] for x in dd),
                    "ticks_boom_help_vs_prop": sum(x["boom_help_vs_prop"] > 0 for x in dd),
                    "boom_help_vs_prop_px": sum(x["boom_help_vs_prop"] for x in dd),
                    "ticks_prop_culled": sum(x["prop_culled_px"] > 0 for x in dd),
                    "prop_culled_px": sum(x["prop_culled_px"] for x in dd),
                    "wrong_px": sum(x["wrong"] for x in dd)}
            out[sn] = e
        res["runs"][run] = out
        worst[run] = {t: r["depth"] for t, r in per.items() if any(r["depth"][dn]["char_hidden"] + r["depth"][dn]["char_wrongly_shown"]
                                                                   + r["depth"][dn]["char_by_culled_prop"] + r["depth"][dn]["boom_help_vs_prop"] for dn in ("L1", "L4"))}
        L.progress(f"lines: {run} done")
    json.dump(res, open(L.OUT / "lines.json", "w"), indent=1, default=int)
    json.dump(worst, open(L.OUT / "depth_ticks.json", "w"), indent=0, default=int)
    for run, out in res["runs"].items():
        for sn, e in out.items():
            print(run, sn, e["ticks"], "arc", e["arc_c"], e["arc_p"]["over16_pct"], "| L1", e["l1_c"], e["l1_p"]["over16_pct"],
                  "| L1car", e["l1car_c"]["over16_pct"], e["l1car_c"]["over16_hud_pct"], "| fixed", e["fixed_by_props_out_pct"],
                  e["fixed_by_props_car_out_pct"], "| off", e["prop_cells_off_crowded_lines"], e["car_cells_off_crowded_lines"],
                  e["prop_cells_on_worst_line_mean"])
            print("    depth L1", e["depth_L1"])
            print("    depth L4", e["depth_L4"])


if __name__ == "__main__":
    main()
