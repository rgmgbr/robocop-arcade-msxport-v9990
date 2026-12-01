#!/usr/bin/env python3
"""K4c: map 1's scenes for the crowds past 16 sprites a line, the user's choice (b) (docs/V9990_PLAN.md, the crowds).

    v9scenes.py MAP1DIR GAMEDIR [CAPDIR PREVDIR]

The renderer (msx/v9k/v9ovf.asm) draws the objects a line over 16 cannot show into layer A, in layer A's one bank of 15
(bank 1, R#13). Layer A's patterns keep their indices (one conversion for the map), so a scene can only change the
colours of the bank's entries; and it may change only the entries no pixel shows when the scene begins or ends: the
colours change at the blank that shows the scene's first picture, and a pixel the arcade keeps must not change.

- The scenes: the camera's course (the world x of the window's left, camxw, 256-1536) cut where the window shows the
  fewest of the bank's entries (local minima, at most 12 entries, the cuts 256 px apart at least).
- Each scene's fit: the entries shown at its cuts keep today's colour; the others are fitted (a weighted k-means, the
  scenery's pixels fixed to their entry, tools/v9k/v9conv.py's cost with K3b's guard) to the scenery (each entry's
  pixels as the window shows them on average over the scene) and the colours of the objects that can be moved there
  (the enemies' palettes 10, 12, 15 and the props' 5, 6: every drawn cell's pixels, by the capture's counts), the
  objects' weight swept up from one crowd picture's (1,500 pixels) while the scenery stays within the rule below.
- (c): a scene whose scenery would visibly lose colour (a mean dE over 0.5, over 0.5 % of its pixels past dE 15, or
  0.1 % past K3b's breaks: K4c's first fit moved a wall's beige to olive at a mean of 2.3) keeps today's bank and leaves the objects out (flags 0).
- Each sprite colour (banks 2 and 3, 16 each) goes to its nearest entry of the scene's bank (the remap the CPU applies
  to a moved object's cells).
Writes GAMEDIR/v9k_scenes.inc (the scene table and the swap runs' offsets for v9ovf.asm), GAMEDIR/scenes.json (the
figures) and, with CAPDIR, PREVDIR/scenes_worst.png (the worst scene: MAME's picture at its camera, the V9990's layers
today and with the scene's bank, the moved objects' cells as sprites and in layer A) and PREVDIR/scenes_banks.png.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, ".."))
import v9conv as V  # noqa: E402
from msxlevel import lab  # noqa: E402

CAM0, CAM1 = 256, 1536          # camxw over map 1 (K3a: the front's x 256-1536 unwrapped)
WIN_TOP, WIN_H = 292, 212       # layout A: the window's first world line, its lines
CVY, RSY = 1840, 1824           # layer A's lines: the canvases (2 x 96), the remap slots (16 x 16 x 16)
ENEMY_PALS, PROP_PALS = (10, 12, 15), (5, 6)
OBJ_PIX = 1500                  # one crowd picture's moved pixels (K4b's worst: 1,432)
LAMBDAS = (1, 2, 4, 8, 16, 32)
MAX_OVER15, MAX_BREAK, MAX_MEAN = 0.5, 0.1, 0.5
# (K4d, the user's choice of 2026-12-01, "C e b") the characters (the enemies' palettes) are never drawn into layer A:
# only the still props are fitted, and a scene draws them (flags 2) only when their colours hold in its bank (K3b's
# guards: no hue turned, no lightness moved, no colour to grey, and a mean dE as small as the sprites' own conversion's)
FIT_PALS = PROP_PALS
PROP_MAX_MEAN, PROP_MAX_OVER15 = 5.0, 2.0


def breaks(f):
    return f["hue_turned45_pct"] + f["lightness_moved20_pct"] + f["chroma_to_grey_pct"]


def main(argv):
    m1, game = argv[1], argv[2]
    cap = argv[3] if len(argv) > 3 else None
    prev = argv[4] if len(argv) > 4 else None
    L = np.load(os.path.join(m1, "layers.npz"), allow_pickle=True)
    S = np.load(os.path.join(m1, "sprites.npz"))
    fidx = L["front_idx"]                         # (256 lines from world 256, 1536 columns from world 256)
    bank1 = L["bank1"].astype(np.int64)           # layer A's colours (5 bits), entry 0 transparent
    rows = fidx[WIN_TOP - 256:WIN_TOP - 256 + WIN_H]
    colh = np.stack([np.bincount(rows[:, x], minlength=16) for x in range(rows.shape[1])])  # (1536, 16) a pixel column
    cum = np.vstack([np.zeros(16, np.int64), np.cumsum(colh, 0)])

    def win(c):                                   # the window's pixels by entry at camxw c
        x0 = c - 256
        return cum[x0 + 256] - cum[x0]
    cams = list(range(CAM0, CAM1 + 1, 8))
    used = {c: set(int(e) for e in np.nonzero(win(c)[1:])[0] + 1) for c in cams}
    # the cuts: local minima of the entries shown, at most 12, 256 px apart
    cand = []
    for c in cams:
        n = len(used[c])
        near = [len(used[d]) for d in cams if abs(d - c) <= 96]
        if n <= 12 and n == min(near) and CAM0 + 256 <= c <= CAM1 - 128:
            cand.append((n, c))
    cuts = []
    for n, c in sorted(cand):
        if all(abs(c - d) >= 256 for d in cuts) and len(cuts) < 7:
            cuts.append(c)
    cuts.sort()
    bounds = [CAM0] + cuts + [CAM1 + 8]
    # the objects' colours: (bank, index) -> drawn pixels, the enemies' and the props'
    keys, v9, banks, bank_of, drawn = S["keys"], S["v9"], S["banks"].astype(np.int64), S["bank_of"], S["drawn"]
    ow = {}
    for k in range(len(keys)):
        p = int(keys[k, 1])
        if p in FIT_PALS and bank_of[p] >= 2:
            cnt = np.bincount(v9[k].ravel(), minlength=16)
            for i in range(1, 16):
                if cnt[i]:
                    ow[(int(bank_of[p]), i)] = ow.get((int(bank_of[p]), i), 0) + int(cnt[i]) * max(1, int(drawn[k]))
    okeys = sorted(ow)
    o5 = np.array([banks[b][i] for b, i in okeys], np.int64)
    o8 = V.shown(o5)
    ow_n = np.array([ow[k] for k in okeys], np.float64)
    ow_n = ow_n / ow_n.sum() * OBJ_PIX
    today8 = V.shown(bank1)
    scenes = []
    for s in range(len(bounds) - 1):
        a, b = bounds[s], bounds[s + 1]
        sc = [c for c in cams if a <= c < b]
        n_e = np.mean([win(c) for c in sc], 0)
        n_e[0] = 0
        fixed = set()
        if s > 0:
            fixed |= used[a]
        if s < len(bounds) - 2:
            fixed |= used[b]
        var = [e for e in range(1, 16) if e not in fixed]
        best = None
        for lam in LAMBDAS:
            C5 = bank1.copy()
            w_o = ow_n * lam
            for _ in range(30):
                a_k = V.cost(lab(o8), lab(V.shown(C5[1:]))).argmin(1) + 1
                N5 = C5.copy()
                for e in var:
                    m = a_k == e
                    tot = n_e[e] + w_o[m].sum()
                    if tot > 0:
                        N5[e] = V.to5((n_e[e] * today8[e] + (o8[m] * w_o[m, None]).sum(0)) / tot)
                if (N5 == C5).all():
                    break
                C5 = N5
            # then each fitted entry, the scenery's least used first, set to the objects' colour that helps them most
            # while the scenery keeps to the rule (Lloyd's iterations from today's colours stay at the scenery's)
            oc = lab(o8)

            def ocost(c5):
                return float((V.cost(oc, lab(V.shown(c5[1:]))).min(1) * w_o).sum())
            for e in sorted(var, key=lambda e: n_e[e]):
                base = ocost(C5)
                trial = None
                for cand in np.unique(o5, axis=0):
                    T5 = C5.copy()
                    T5[e] = cand
                    v = ocost(T5)
                    if v < base - 1e-9 and (trial is None or v < trial[0]):
                        f = V.figures(today8[1:], n_e[1:] + 1e-9, T5[1:])
                        if f["over15_pct"] <= MAX_OVER15 and breaks(f) <= MAX_BREAK and f["mean_dE"] <= MAX_MEAN:
                            trial = (v, T5)
                if trial:
                    C5 = trial[1]
            a_k = V.cost(lab(o8), lab(V.shown(C5[1:]))).argmin(1) + 1
            scn = V.figures(today8[1:], n_e[1:] + 1e-9, C5[1:])
            obj = V.figures(o8, ow_n, C5[a_k])
            ok = scn["over15_pct"] <= MAX_OVER15 and breaks(scn) <= MAX_BREAK and scn["mean_dE"] <= MAX_MEAN
            if ok and (best is None or obj["mean_dE"] <= best["objects"]["mean_dE"]):
                best = {"lambda": lam, "bank": C5, "assign": a_k, "scenery": scn, "objects": obj}
        if best is None:                          # (c): today's bank, the objects left out
            a_k = V.cost(lab(o8), lab(V.shown(bank1[1:]))).argmin(1) + 1
            best = {"lambda": 0, "bank": bank1.copy(), "assign": a_k,
                    "scenery": V.figures(today8[1:], n_e[1:] + 1e-9, bank1[1:]), "objects": V.figures(o8, ow_n, bank1[a_k])}
            flags = 0
        else:
            flags = 2
        ob = best["objects"]
        if flags and not (breaks(ob) == 0 and ob["mean_dE"] <= PROP_MAX_MEAN and ob["over15_pct"] <= PROP_MAX_OVER15):
            # the props' colours do not hold in the fitted bank: (c) for them too, today's bank kept (no swap)
            a_k = V.cost(lab(o8), lab(V.shown(bank1[1:]))).argmin(1) + 1
            best = {"lambda": 0, "bank": bank1.copy(), "assign": a_k, "fitted_objects": ob,
                    "scenery": V.figures(today8[1:], n_e[1:] + 1e-9, bank1[1:]), "objects": V.figures(o8, ow_n, bank1[a_k])}
            flags = 0
        # the remap: every sprite colour of banks 2, 3 to its nearest entry of the scene's bank
        maps = {}
        for bk in (2, 3):
            near = V.cost(lab(V.shown(banks[bk][1:])), lab(V.shown(best["bank"][1:]))).argmin(1) + 1
            maps[bk] = [0] + [int(v) for v in near]
        scenes.append({"start": a, "end": b - 8, "entries_at_cuts": sorted(fixed), "fitted_entries": var,
                       "case": "b" if flags else "c", "flags": flags, "lambda": best["lambda"],
                       "scenery": best["scenery"], "objects": best["objects"], "fitted_objects": best.get("fitted_objects"),
                       "bank": best["bank"].tolist(), "map2": maps[2], "map3": maps[3],
                       "changed_entries": [e for e in range(1, 16) if (best["bank"][e] != bank1[e]).any()]})
    # the swap runs (K3b): the blank's run of bank 1 from entry 3, the mid line's run of entries 14-15
    inc = open(os.path.join(game, "v9k.inc")).read()
    eq = {ln.split(":")[0]: int(ln.split("equ")[1]) for ln in inc.splitlines() if ": equ " in ln and ln.split("equ")[1].strip().isdigit()}
    h = open(os.path.join(game, "v9h.bin"), "rb").read()
    sw = h[eq["V9_SW_BLANK"]:eq["V9_GLYPH"]]

    def runs(off):
        out, j = [], off + 1
        for _ in range(sw[off]):
            out.append((sw[j] // 4, sw[j + 1] // 3, j + 2))
            j += 2 + sw[j + 1]
        return out
    blank, mid = runs(0), runs(eq["V9_SW_MID"] - eq["V9_SW_BLANK"])
    bk1 = [r for r in blank if 16 < r[0] < 32]
    md1 = [r for r in mid if 16 < r[0] < 32]
    # the blank's first bank-1 run holds the layer's colours put back (its later one, the top band's HUD)
    b0 = bk1[0]
    m0 = md1[0]
    assert b0[0] == 19 and b0[0] + b0[1] == 32, f"v9scenes: the blank's run of bank 1 is not entries 3-15: {bk1}"
    assert m0[0] + m0[1] == 32, f"v9scenes: the mid line's run of bank 1 does not end at entry 15: {md1}"
    lines = ["; build/v9k/game/v9k_scenes.inc: map 1's scenes (tools/v9k/v9scenes.py, K4c) for msx/v9k/v9ovf.asm",
             f"V9_NSCN: equ {len(scenes)}", f"V9_CVY: equ {CVY}", f"V9_RSY: equ {RSY}",
             "SC_DIR0: equ 1", "SC_DIRN: equ 2",
             f"SC_BLK_OFF: equ {b0[2]}", f"SC_BLK_E0: equ {b0[0] - 16}", f"SC_BLK_N: equ {b0[1]}",
             f"SC_MID_OFF: equ {m0[2]}", f"SC_MID_E0: equ {m0[0] - 16}", f"SC_MID_N: equ {m0[1]}", "scn_tab:"]
    for s in scenes:
        rgb = [int(v) for e in range(1, 16) for v in s["bank"][e]]
        lines += [f"        dw {s['start']}", f"        db {s['flags']}",
                  "        db " + ",".join(str(v) for v in s["map2"]), "        db " + ",".join(str(v) for v in s["map3"]),
                  "        db " + ",".join(str(v) for v in rgb[:24]), "        db " + ",".join(str(v) for v in rgb[24:])]
    open(os.path.join(game, "v9k_scenes.inc"), "w").write("\n".join(lines) + "\n")
    rep = {"cuts": cuts, "entries_shown_by_camera": {c: len(used[c]) for c in cams},
           "objects": [{"bank": b, "index": i, "colour5": o5[j].tolist(), "weight": round(float(ow_n[j]), 1)}
                       for j, (b, i) in enumerate(okeys)],
           "scenes": [{k: v for k, v in s.items()} for s in scenes]}
    json.dump(rep, open(os.path.join(game, "scenes.json"), "w"), indent=1)
    for i, s in enumerate(scenes):
        print(f"v9scenes: scene {i} camxw {s['start']}-{s['end']} ({s['case']}, lambda {s['lambda']}): fixed "
              f"{len(s['entries_at_cuts'])}, changed {s['changed_entries']}; scenery {s['scenery']['mean_dE']} / "
              f"{s['scenery']['over15_pct']} % / breaks {round(breaks(s['scenery']), 2)} %; objects "
              f"{s['objects']['mean_dE']} / {s['objects']['over15_pct']} % / breaks {round(breaks(s['objects']), 2)} %"
              + (f"; props in the fitted bank {s['fitted_objects']['mean_dE']} / {s['fitted_objects']['over15_pct']} % / breaks "
                 f"{round(breaks(s['fitted_objects']), 2)} % (hue {s['fitted_objects']['hue_turned45_pct']}, lightness "
                 f"{s['fitted_objects']['lightness_moved20_pct']}, grey {s['fitted_objects']['chroma_to_grey_pct']})" if s.get('fitted_objects') else ""))
    if cap and prev:
        previews(L, S, scenes, cap, prev, o8)


def previews(L, S, scenes, cap, prev, o8):
    from PIL import Image, ImageDraw
    os.makedirs(prev, exist_ok=True)
    fidx, bidx = L["front_idx"], L["back_idx"]
    bank0, bank1 = L["bank0"].astype(np.int64), L["bank1"].astype(np.int64)

    def render(c, b1):
        y0 = WIN_TOP - 256
        f = fidx[y0:y0 + WIN_H, c - 256:c]
        bx = (256 + (c - 256) // 4) - 256
        b = np.take(bidx[y0:y0 + WIN_H], np.arange(bx, bx + 256) % bidx.shape[1], axis=1)
        img = V.shown(bank0)[b]
        img[f > 0] = V.shown(b1)[f[f > 0]]
        return img
    w = max(range(len(scenes)), key=lambda i: (scenes[i]["case"] == "b", scenes[i]["objects"]["mean_dE"]))
    s = scenes[w]
    cams = {}
    for line in open(os.path.join(cap, "v9k_sprites.txt")):
        f = line.split()
        if len(f) > 2 and f[1].isdigit() and int(f[1]) % 20 == 0 and os.path.exists(os.path.join(cap, "snap", f"t{int(f[1]):05d}.png")):
            cams[int(f[1])] = int(f[2])
    mid = (s["start"] + min(s["end"], CAM1)) // 2
    tick = min(cams, key=lambda t: (abs(cams[t] - mid), t))
    cam = max(CAM0, min(CAM1, cams[tick]))
    mame = np.asarray(Image.open(os.path.join(cap, "snap", f"t{tick:05d}.png")).convert("RGB").crop((0, 28, 256, 240)))
    a = render(cam, bank1)
    b = render(cam, np.array(s["bank"]))
    # the moved objects' cells: a sprite's colours, then layer A's in this scene
    keys, v9, banks, bank_of, drawn = S["keys"], S["v9"], S["banks"].astype(np.int64), S["bank_of"], S["drawn"]
    pick = [k for k in np.argsort(-drawn) if int(keys[k, 1]) in ENEMY_PALS + PROP_PALS and bank_of[int(keys[k, 1])] >= 2][:16]
    strip = np.full((40, 16 * 17, 3), 24.0)
    for j, k in enumerate(pick):
        bk = int(bank_of[int(keys[k, 1])])
        mp = np.array(s["map%d" % bk])
        cell = v9[k]
        for r, src in ((0, V.shown(banks[bk])[cell]), (20, V.shown(np.array(s["bank"]))[mp[cell]])):
            blk = strip[r + 2:r + 18, j * 17:j * 17 + 16]
            blk[cell > 0] = src[cell > 0]
    sheet = Image.new("RGB", (3 * 512 + 16, 424 + 14 + 80 + 14), (0, 0, 0))
    dr = ImageDraw.Draw(sheet)
    for i, (t, im) in enumerate(((f"MAME tick {tick} (camera {cams[tick]})", mame),
                                 ("V9990 layers today (layer A bank 1)", a),
                                 (f"V9990 scene {w} ({s['case']}): layer A's bank fitted", b))):
        dr.text((i * 520 + 2, 1), t, fill=(255, 255, 255))
        sheet.paste(Image.fromarray(np.clip(np.round(im), 0, 255).astype(np.uint8)).resize((512, 424), Image.NEAREST), (i * 520, 14))
    dr.text((2, 440), f"the moved objects' cells: top as sprites, below in layer A (scene {w}); scenery {s['scenery']['mean_dE']} dE, "
            f"{s['scenery']['over15_pct']} % over 15; objects {s['objects']['mean_dE']} dE, {s['objects']['over15_pct']} % over 15",
            fill=(255, 255, 255))
    sheet.paste(Image.fromarray(np.clip(np.round(strip), 0, 255).astype(np.uint8)).resize((16 * 17 * 2, 80), Image.NEAREST), (0, 452))
    sheet.save(os.path.join(prev, "scenes_worst.png"))
    # every scene's bank beside today's
    bs = Image.new("RGB", (15 * 20 + 160, (len(scenes) + 1) * 22), (24, 24, 24))
    dr = ImageDraw.Draw(bs)
    for r, (t, bank) in enumerate([("today", bank1)] + [(f"scene {i} {sc['case']}", np.array(sc["bank"])) for i, sc in enumerate(scenes)]):
        dr.text((2, r * 22 + 5), t, fill=(255, 255, 255))
        for e in range(1, 16):
            c = tuple(int(v) for v in np.round(V.shown(bank[e])))
            dr.rectangle((150 + (e - 1) * 20, r * 22 + 2, 150 + (e - 1) * 20 + 17, r * 22 + 19), fill=c)
    bs.save(os.path.join(prev, "scenes_banks.png"))
    print(f"v9scenes: previews {prev} (the worst scene {w}, MAME tick {tick})")


if __name__ == "__main__":
    main(sys.argv)
