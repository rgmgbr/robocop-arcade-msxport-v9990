#!/usr/bin/env python3
"""Step m2b, part "arena" (2026-12-12): the van's ways measured for their colours (each bank against K3b's guards),
their VRAM and their work a picture, from MAME runs m2n and m2q (tools/v9k/m2b/arena/arena.py has the depth and the
lines).

    V9K_MAP=2 python3 -I tools/v9k/m2b/arena/arena_cost.py OUT.json

The van (V, MAME run m2n's lists; arena.py's roles): its body is a left piece (328h, 32Ah: 16 x 48) and 8 columns
(300h-31Ch over 320h-327h: 16 x 80) at dx 0-143 from the left piece's x, raster lines 141-220; its two wheels (32 x 32,
frames 338h/33Ah and 33Ch/33Eh) at dx 9 and 95, lines 197-228; from S the piece 340h (dx 144, lines 189-204) and the
door: closed 32Ch (dx 144, 16 x 64) for 8 ticks, then open 330h + 334h (dx 144-175, 32 x 64), lines 141-204. So the
van's band is raster lines 141-228 (window A's lines 105-192), its box 144 px wide in the fight, 176 with the door.

The costs use K0's openMSX bench (docs/V9990_PLAN.md K0, V for openMSX only; the chip's own rates are not in [AM]):
LMMM 1.117 us a dot during the display, a 16 x 16 LMMM with its 21 register writes and the CE wait 152.5 us, OTIR to
P#0 1.919 us a byte; and K4h's canvas (V, K4h: one LMMM of ED-209's lower picture, at most 128 x 60 dots, a picture;
test ROM 22's 28.92 pictures a second in normal play fell to 24.53 with it).
"""
import json
import os
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "base"), str(HERE.parents[1]), str(HERE.parents[2])]
os.environ.setdefault("V9K_MAP", "2")
import arena as R  # noqa: E402

A, V = R.A, R.V
LMMM_US_DOT, LMMM16_US, OTIR_US_BYTE = 1.117, 152.5, 1.919       # K0 (openMSX 22, the R800)
K4H_DOTS = 128 * 60                                              # K4h's slot, the most it copies a picture
BAND0, BAND1 = 141, 229                                          # the van's raster lines (88)


def van_parts(cells):
    """The van's and the door's cells, the left piece's x (the van's anchor), the state key (without the flash)."""
    van = [c for c in cells if c[1] == "van"]
    door = [c for c in cells if c[1] == "door"]
    if not van:
        return None
    ents = sorted({c[0] for c in van})
    x0 = min(c[4] for c in van)
    key = tuple(sorted((int(c[3].sum()) % 9973, c[4] - x0, c[5]) for c in van + door)) + (x0,)
    return {"van": van, "door": door, "x0": x0, "key": key, "flash": any(c[2] == 15 for c in van),
            "x1": max(c[4] for c in van + door) + 16}


def label_of(cells):
    return R.paint(np.full((240, 256), -1, np.int32), cells, list(range(len(cells))))


def box_w(x0, x1):
    return max(0, min(256, x1) - max(0, x0))


def work_way_b(states):
    """The canvas, double-buffered: the picture drawn goes into the canvas not shown, which holds the state of two
    pictures before. A change there costs the scenery's copy over the old and new boxes (LMMM) and the van's copy with
    TP over the new (LMMM); a lower bound copies only the old van's pixels the new one leaves (their box) and the new
    van's box."""
    out = []
    for i, s in enumerate(states):
        old = states[i - 2] if i >= 2 else None
        if s is None and old is None:
            out.append((0, 0, 0))
            continue
        if s is not None and old is not None and s["key"] == old["key"]:
            out.append((0, 0, 0))
            continue
        nb = (s["x0"], s["x1"]) if s else None
        ob = (old["x0"], old["x1"]) if old else None
        h = BAND1 - BAND0
        if nb and ob:
            u = box_w(min(nb[0], ob[0]), max(nb[1], ob[1]))
        else:
            b = nb or ob
            u = box_w(*b)
        draw = box_w(*nb) if nb else 0
        full = (u + draw) * h
        # the lower bound: the old opaque pixels the new van leaves, as one box; the new van's box
        lo = 0
        if s and old:
            mo = label_of(old["van"] + old["door"]) >= 0
            mn = label_of(s["van"] + s["door"]) >= 0
            left = mo & ~mn
            if left.any():
                ys, xs = np.nonzero(left)
                lo += (xs.max() - xs.min() + 1) * (ys.max() - ys.min() + 1)
            ys, xs = np.nonzero(mn)
            lo += (xs.max() - xs.min() + 1) * (ys.max() - ys.min() + 1)
        else:
            lo = full
        out.append((full, lo, 2 if (s and old) else 1))
    return out


def main(outp):
    world = A.load_world()
    rep = {}
    pal = A.palette(A.CAPS["m2n"])
    van_pix = Counter()          # (normal rgb, flash rgb) -> pixels, each pixel of each distinct van picture once
    door_pix = Counter()
    pictures = {}
    for run, (t0, t1) in R.RUNS.items():
        tk = V.read_ticks(A.CAPS[run])
        states, masked = [], []
        wheel_changes = moves = flash_events = 0
        prev = None
        for t in range(t0, t1 + 1):
            cells, v0 = R.tick_cells(tk[t][2])
            s = van_parts(cells)
            states.append(s)
            if s is not None:
                if s["key"][:-1] not in pictures:
                    pictures[s["key"][:-1]] = (run, t, s)
                if prev is not None:
                    if s["x0"] != prev["x0"]:
                        moves += 1
                    wa = sorted((c[3].sum(), c[4] - s["x0"]) for c in s["van"] if c[5] >= 197 and c[2] in (2, 15) and c[4] - s["x0"] in (9, 25, 95, 111))
                    wb = sorted((c[3].sum(), c[4] - prev["x0"]) for c in prev["van"] if c[5] >= 197 and c[2] in (2, 15) and c[4] - prev["x0"] in (9, 25, 95, 111))
                    if wa != wb:
                        wheel_changes += 1
                    if s["flash"] != prev["flash"]:
                        flash_events += 1
            prev = s
        wb = work_way_b(states)
        n = len(states)
        busy = [w for w in wb if w[0]]
        rep[run] = {
            "ticks": n, "van_ticks": sum(1 for s in states if s),
            "way_b": {"pictures_redrawn": len(busy), "pct_redrawn": round(100 * len(busy) / n, 1),
                      "dots_mean_redrawn": round(float(np.mean([w[0] for w in busy])), 0) if busy else 0,
                      "dots_max": max(w[0] for w in wb), "dots_lower_bound_mean_redrawn":
                      round(float(np.mean([w[1] for w in busy])), 0) if busy else 0,
                      "ms_mean_redrawn": round(float(np.mean([w[0] for w in busy])) * LMMM_US_DOT / 1000, 1) if busy else 0,
                      "ms_max": round(max(w[0] for w in wb) * LMMM_US_DOT / 1000, 1),
                      "ms_lower_bound_mean": round(float(np.mean([w[1] for w in busy])) * LMMM_US_DOT / 1000, 1) if busy else 0,
                      "vs_k4h_dots": round(float(np.mean([w[0] for w in busy])) / K4H_DOTS, 2) if busy else 0},
            "way_a": {"x_scroll_writes": moves, "wheel_frame_changes": wheel_changes, "flash_on_off_events": flash_events},
        }
        print(run, json.dumps(rep[run]))
    # --- the van's pictures and colours (each distinct picture once)
    for key, (run, t, s) in sorted(pictures.items(), key=lambda kv: kv[1][1]):
        for c in s["van"]:
            for pen in c[3][c[3] != 0].ravel():
                n8 = tuple(int(v) for v in pal[256 + 16 * (c[2] if c[2] != 15 else 1) + int(pen)])
                f8 = tuple(int(v) for v in pal[256 + 16 * 15 + int(pen)])
                van_pix[(n8, f8, c[2])] += 1
        for c in s["door"]:
            for pen in c[3][c[3] != 0].ravel():
                door_pix[tuple(int(v) for v in pal[256 + 16 * 1 + int(pen)])] += 1
    # the wheels' normal colour is palette 2's: rebuild the pairs by the cells' own palette (15 = flash: its normal
    # colour is the same cell's palette at a non-flash tick; the flash pictures are skipped as a normal source)
    normal = Counter()
    pairs = Counter()
    for key, (run, t, s) in pictures.items():
        if s["flash"]:
            continue
        for c in s["van"]:
            for pen in c[3][c[3] != 0].ravel():
                n8 = tuple(int(v) for v in pal[256 + 16 * c[2] + int(pen)])
                f8 = tuple(int(v) for v in pal[256 + 16 * 15 + int(pen)])
                normal[n8] += 1
                pairs[(n8, f8)] += 1
    rep["van_pictures"] = {"distinct_without_flash": sum(1 for k, v in pictures.items() if not v[2]["flash"]),
                           "distinct_with_flash": sum(1 for k, v in pictures.items() if v[2]["flash"])}
    rep["van_colours"] = {"normal_colours": len(normal), "normal_flash_pairs": len(pairs),
                          "door_colours": len(door_pix)}
    # --- the banks
    win = A.window(world, *R.CAM)
    opq = A.window(world, *R.CAM, "opaque").astype(bool)
    scen, scen_w = A.colours_of(win[opq])
    rep["scenery"] = {"colours": int(len(scen)), "pixels": int(scen_w.sum())}
    vn = np.array(list(normal.keys()), np.uint8)
    vw = np.array(list(normal.values()), np.float64)
    pk = list(pairs.keys())
    pn = np.array([p[0] for p in pk], np.uint8)
    pf = np.array([p[1] for p in pk], np.uint8)
    pw = np.array([pairs[p] for p in pk], np.float64)
    dn = np.array(list(door_pix.keys()), np.uint8)
    dw = np.array(list(door_pix.values()), np.float64)

    def figs(m):
        return {k: m[k] for k in ("colours_shown", "mean_dE", "p95_dE", "breaks_pct", "hue_pct", "light_pct")}

    def van_codes(k):
        """k codes for the van: normal colours fitted (the rule), each code's flash colour fitted to its pixels."""
        f = A.fit_bank(vn, vw, k=k, fixed5=())
        bank_n = f["bank5"]
        an = V.nearest(pn, bank_n)
        bank_f = np.zeros_like(bank_n)
        for j in range(len(bank_n)):
            sel = an == j
            if sel.any():
                bank_f[j] = A.fit_bank(pf[sel], pw[sel], k=1, fixed5=(), restarts=2)["bank5"][0]
        mn = A.measure(pn, pw, bank_n)
        shown_f = bank_f[an]                # each pixel's flash shown as its own code's flash colour
        ff, bb = V.figures(pf, pw, shown_f), A.breaks(pf, pw, shown_f)
        mf = {"colours_shown": int(len(np.unique(an))), "mean_dE": ff["mean_dE"], "p95_dE": ff["p95_dE"],
              "breaks_pct": bb[0], "hue_pct": bb[1], "light_pct": bb[2]}
        return bank_n, bank_f, figs(mn), mf

    banks = {}
    # the scenery alone in bank 0 (black + k)
    for k in (15, 12, 11, 10, 9, 8, 7):
        f = A.fit_bank(scen, scen_w, k=k)
        banks[f"scenery_black+{k}"] = figs(f)
        if k == 15:
            scen_bank15 = f["bank5"]
    # the van's codes
    vans = {}
    for k in (15, 10, 8, 7, 6, 5, 4):
        bn, bf, mn, mf = van_codes(k)
        vans[k] = (bn, bf)
        banks[f"van_{k}_codes_normal"] = mn
        banks[f"van_{k}_codes_flash"] = mf
    # Way B: bank 0 = black + (15 - k) scenery + k van codes (exclusive: the flash rewrites them, so the scenery is
    # measured over its own entries); the door uses any entry (it shows from S, after the last flash: V, m2n)
    for k in (8, 7, 6, 5, 4):
        fs = A.fit_bank(scen, scen_w, k=15 - k)
        b0 = np.concatenate([fs["bank5"], vans[k][0]])
        banks[f"wayB_bank0_scenery_{15 - k}+van_{k}:scenery"] = figs(A.measure(scen, scen_w, fs["bank5"]))
        banks[f"wayB_bank0_scenery_{15 - k}+van_{k}:door"] = figs(A.measure(dn, dw, b0))
    # Way B with the van sharing bank 0's entries (no exclusive entry: the flash then cannot be a palette rewrite)
    allc = np.concatenate([scen, vn])
    allw = np.concatenate([scen_w, vw])
    fsh = A.fit_bank(allc, allw, k=15)
    banks["wayB_shared_bank0:scenery"] = figs(A.measure(scen, scen_w, fsh["bank5"]))
    banks["wayB_shared_bank0:van"] = figs(A.measure(vn, vw, fsh["bank5"]))
    # Way A: layer A's bank = the van's 15 codes; bank 0 = black + 15 for the scenery and the door together
    sd = np.concatenate([scen, dn])
    sdw = np.concatenate([scen_w, dw])
    fsd = A.fit_bank(sd, sdw, k=15)
    banks["wayA_bank0_scenery+door:scenery"] = figs(A.measure(scen, scen_w, fsd["bank5"]))
    banks["wayA_bank0_scenery+door:door"] = figs(A.measure(dn, dw, fsd["bank5"]))
    # the rubble (palette 13) of the arena: in bank 0 (sprites with SC = 0) or a bank of its own
    rub = Counter()
    tk = V.read_ticks(A.CAPS["m2n"])
    cells, _ = R.tick_cells(tk[1300][2])
    for c in cells:
        if c[1] == "prop":
            for pen in c[3][c[3] != 0].ravel():
                rub[tuple(int(v) for v in pal[256 + 16 * c[2] + int(pen)])] += 1
    rc = np.array(list(rub.keys()), np.uint8)
    rw = np.array(list(rub.values()), np.float64)
    banks["rubble_in_wayA_bank0"] = figs(A.measure(rc, rw, fsd["bank5"]))
    banks["rubble_own_15"] = figs(A.fit_bank(rc, rw, k=15, fixed5=()))
    rep["rubble_colours"] = int(len(rc))
    rep["banks"] = banks
    rep["bank5"] = {"wayA_vanA_normal": vans[15][0].tolist(), "wayA_vanA_flash": vans[15][1].tolist(),
                    "wayA_bank0": fsd["bank5"].tolist(), "scenery15": scen_bank15.tolist()}
    for k, v in banks.items():
        print(f"{k:48s} {v}")
    print(rep["van_colours"], rep["scenery"], "rubble colours", rep["rubble_colours"], rep["van_pictures"])
    json.dump(rep, open(outp, "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
