#!/usr/bin/env python3
"""K3v (2026-12-01): map 1's traffic light as the arcade draws it, K3u's way (c): each of its pixels in the layer whose
bank holds its colour on its line. The user chose it from K3u's previews (build/v9k/previews_k3u/0_index_traffic_light.png,
row 4: "a 4 ficou perfeita"). Called by tools/v9k/mkv9game.py after the lamp.

The light (the front's tiles $00D-$010, $01A-$01C, $01D and $023 in palette 10, world x 800-847, y 291-351, the only one
on map 1; 961 pixels, 11 colours in 5 bits) is layer A's. K3u (build/archive/k3u/k3u.md) measured which entries no other
pixel shows on its lines at its cameras. While the window shows it (camxw 545-847: msx/v9k/v9r.asm obj_lt, lt_cnt counts
its runs in):
- layer A's entries 13 and 10 take two of its colours on lines 0 to IL_LT (the blank's last runs), 7, 14 and 15 three more
  on lines 36 to IL_LT (MID's last runs);
- where layer A is transparent the back shows it (lines 0-43 show only the back's sky at these cameras): bank 0's entries
  1 and 3 on lines 0-30 (the blank's; MID puts them back), 6, 7 and 8 on lines 36-43 (MID's: no pixel of the back shows
  them on lines 28-63 at these cameras, so they go back with layer A's at IL_LT; K3u's (c) had them in 1, 3 and 4);
- the line interrupt at IL_LT runs the blank's first run again (layer A's 3-15, the scene's) and SW_LT (bank 0's 6-8).
The borrowed colours are K3u's greedy choice for way (c) (build/archive/k3u/ways.json, c_each_layer_bound); each pixel
takes its nearest entry usable on its line (v9conv's cost), as there.
The back scrolls at a quarter of the front's speed, so the light's part in it is a block of the back's ring, 6 rows (world
rows 36-41, the window's lines -4 to 43) by 9 columns, that the blank writes each picture where the front's light falls
(msx/v9k/v9r.asm lt_vbl): 8 phases (the light's x in the back, mod 8) of 54 patterns. (M17) The block's edge columns are
sky in every phase: lt_vbl writes them as the back's own sky name 0, so that a column the block leaves holds the stream's
name, and the whole block likewise once when the light leaves the window (K3v's ninth block of sky patterns is gone).
"""
import numpy as np

import v9conv as V
from msxlevel import lab as clab

LT_CODES = {0x00D, 0x00E, 0x00F, 0x010, 0x01A, 0x01B, 0x01C, 0x01D, 0x023}
LT_BOX = (800, 288, 848, 352)       # world x0, y0, x1, y1: the light's 16-px tiles
LT_X = 800                          # the light's left (msx/v9k/v9r.asm obj_lt: its x in the back)
IL_LT = 55                          # the restore's line (its writes by line 58)
MID_END = 36                        # MID's writes span lines 32-35
B_TOP = (0, 31)                     # bank 0's borrowed entries' lines: the blank's
B_MID = (36, 44)                    # and MID's
CAMS = (545, 848)                   # camxw: the light's x 800-847 in the window
A_TOP = {13: (17, 11, 0), 10: (21, 15, 0)}
A_MID = {7: (11, 7, 0), 14: (15, 15, 13), 15: (4, 2, 0)}
B_TOPC = {1: (11, 7, 0), 3: (4, 2, 0)}
B_MIDC = {6: (0, 0, 4), 7: (2, 2, 0), 8: (9, 9, 7)}
SKY = 2
ROW_A, NROW, NCOL, PH = 36, 6, 9, 54


def bake(L, FP, FCOL, BPAT, prog, tiles, pal, lamp, xa, xb):
    """L: layers.npz; FP, FCOL: layer A's patterns and columns (after the car and the lamp); BPAT: layer B's patterns
    (after the car's); prog: the main CPU's program; tiles, pal: the front's tiles and MAME's palette; lamp: the lamp's
    core (a mask over front_idx); xa, xb: the window's left edge's world x over the camera's course.
    Returns (FP, FCOL, BPAT, runs, equates, report)."""
    fidx = L["front_idx"].astype(np.int64)
    bidx = L["back_idx"].astype(np.int64)
    bank1, bank0 = L["bank1"].astype(np.int64), L["bank0"].astype(np.int64)
    fb, bb = [int(v) for v in L["front_box"]], [int(v) for v in L["back_box"]]
    row0 = V.CAM_Y + V.WIN_TOP - fb[1]          # front_idx's row of the window's line 0
    assert row0 == V.CAM_Y + V.WIN_TOP - bb[1] == ROW_A * 8 + 4 - fb[1], "v9light: the window's rows"
    grid, box = V.tile_words(prog, 1, "front")
    assert tuple(box) == tuple(fb), "v9light: the front's box"
    pens, _, rgb = V.world(grid, tiles, pal, V.REGIONS["tiles1"][2], box)
    light = np.zeros(fidx.shape, bool)
    for ty in range(LT_BOX[1] // 16, LT_BOX[3] // 16):
        for tx in range(LT_BOX[0] // 16, LT_BOX[2] // 16):
            w = int(grid[ty, tx])
            if w & 0xFFF in LT_CODES:
                assert w >> 12 == 10, "v9light: a light tile not in palette 10"
                sl = np.s_[ty * 16 - fb[1]:ty * 16 + 16 - fb[1], tx * 16 - fb[0]:tx * 16 + 16 - fb[0]]
                light[sl] = pens[sl] != 0
    assert light.sum() == 961, f"v9light: the light's pixels ({light.sum()})"
    light[:row0] = False                        # (its row above the window is never shown)
    light &= ~lamp
    other = ~light & ~lamp
    # the borrowed entries are no other pixel's: layer A's on their lines over the course (10: at the light's cameras),
    # the back's through layer A's holes at the light's cameras
    allc = slice(xa - fb[0], xb + 256 - fb[0])
    camc = slice(CAMS[0] - fb[0], CAMS[1] - 1 + 256 - fb[0])

    def unused(e, l0, l1, c):
        return not ((fidx[row0 + l0:row0 + l1, c] == e) & other[row0 + l0:row0 + l1, c]).any()
    assert unused(13, 0, 60, allc) and all(unused(e, 32, 60, allc) for e in (7, 14, 15)), "v9light: a borrowed entry is the scenery's"
    assert unused(10, 0, IL_LT + 4, camc), "v9light: entry 10 is shown at the light's cameras"
    seen = set()
    for c in range(*CAMS):
        bl = 256 + (c - 256) // 4
        for ln in range(0, 64):
            h = np.nonzero(fidx[row0 + ln, c - fb[0]:c - fb[0] + 256] == 0)[0]
            for e in np.unique(bidx[row0 + ln, bl - bb[0] + h]):
                seen.add((int(e), ln))
    assert not any(e in B_TOPC and ln < 44 for e, ln in seen), "v9light: bank 0's 1 or 3 is the back's on lines 0-43"
    assert not any(e in B_MIDC and 28 <= ln < IL_LT + 4 for e, ln in seen), "v9light: bank 0's 6-8 are the back's there"
    ys, xs = np.nonzero(light)
    lines = ys - row0
    src8 = rgb[ys, xs]
    lab_src = clab(src8.astype(np.float64))

    def col(ln, e):                            # the colour of entry e (16 + bank 0's) on line ln, or None if not usable
        if e < 16:
            if ln < MID_END and e in (7, 14, 15):
                return None
            if e in A_TOP and ln < IL_LT:
                return A_TOP[e]
            if e in A_MID and MID_END <= ln < IL_LT:
                return A_MID[e]
            return tuple(bank1[e])
        if e - 16 in B_TOPC and B_TOP[0] <= ln < B_TOP[1]:
            return B_TOPC[e - 16]
        if e - 16 in B_MIDC and B_MID[0] <= ln < B_MID[1]:
            return B_MIDC[e - 16]
        return None
    idx = np.zeros(len(ys), np.int64)
    dst = np.zeros((len(ys), 3), np.int64)
    for ln in np.unique(lines):
        k = lines == ln
        us = [e for e in list(range(1, 16)) + [16 + b for b in sorted(B_TOPC) + sorted(B_MIDC)] if col(ln, e) is not None]
        p5 = np.array([col(ln, e) for e in us], np.int64)
        j = V.cost(lab_src[k], clab(V.shown(p5))).argmin(1)
        idx[k] = np.array(us)[j]
        dst[k] = p5[j]
    de = V.de76(src8, V.shown(dst))
    inb = idx >= 16
    assert not (inb & (lines >= 44)).any(), "v9light: a back pixel below line 43"
    # layer A: the light's tiles, its back pixels transparent
    FP = [p for p in FP]
    newidx = fidx.copy()
    newidx[ys, xs] = np.where(inb, 0, idx)
    done, na = {}, 0
    for ty in sorted(set((ys + fb[1]) // 8)):
        for tx in sorted(set((xs + fb[0]) // 8)):
            sl = np.s_[ty * 8 - fb[1]:ty * 8 + 8 - fb[1], tx * 8 - fb[0]:tx * 8 + 8 - fb[0]]
            m = light[sl]
            if not m.any():
                continue
            c, r = tx - fb[0] // 8, ty - fb[1] // 8
            blk = np.asarray(FP[int(FCOL[c, r])], np.uint8).copy()
            blk[m] = newidx[sl][m]
            key = blk.tobytes()
            if key not in done:
                done[key] = len(FP)
                FP.append(blk)
                na += 1
            FCOL[c, r] = done[key]
    # layer B: the block of each phase (M17: no sky one); the back's own pixels it covers are sky at every camera
    xmin = min(256 + (c - 256) // 4 + LT_X - c for c in range(*CAMS)) - 8 - 7
    xmax = max(256 + (c - 256) // 4 + LT_X - c for c in range(*CAMS)) + 8 * NCOL
    yb = ROW_A * 8 - bb[1]
    assert (bidx[max(yb, 0):yb + 8 * NROW, xmin - bb[0]:xmax - bb[0]] == SKY).all(), "v9light: the block covers more than sky"
    ltb = len(BPAT)
    BP = [p for p in BPAT]
    by, bx = ys[inb] + fb[1] - ROW_A * 8, xs[inb] + fb[0] - LT_X
    bv = idx[inb] - 16
    for p in range(8):              # (M17) no ninth block of sky: lt_vbl writes the back's own sky name 0 instead
        img = np.full((8 * NROW, 8 * NCOL), SKY, np.uint8)
        img[by, bx + 8 + p] = bv
        for r in range(NROW):
            for cc in range(NCOL):
                BP.append(img[8 * r:8 * r + 8, 8 * cc:8 * cc + 8].copy())
    runs = {"blank": [[1, 13, [list(A_TOP[13])]], [1, 10, [list(A_TOP[10])]],
                      [0, 1, [list(B_TOPC[1]), bank0[2].tolist(), list(B_TOPC[3])]]],
            "mid": [[1, 14, [list(A_MID[14]), list(A_MID[15])]], [1, 7, [list(A_MID[7])]], [0, 1, bank0[1:4].tolist()],
                    [0, 6, [list(B_MIDC[e]) for e in (6, 7, 8)]]],
            "lt": [[0, 6, bank0[6:9].tolist()]]}
    eq = {"V9_IL_LT": IL_LT, "V9_LTB": ltb, "V9_LT_XW": LT_X, "V9_NLT_B": len(runs["blank"]), "V9_NLT_M": len(runs["mid"]),
          "V9_LTPH": PH, "V9_LT_X0": CAMS[0], "V9_LT_NX": CAMS[1] - CAMS[0]}
    rep = {"pixels": int(len(ys)), "in_back": int(inb.sum()), "back_lines": sorted(set(lines[inb].tolist())),
           "il_lt": IL_LT, "cameras": list(CAMS), "new_a_patterns": na, "back_patterns": 8 * PH, "first_back_pattern": ltb,
           "vs_arcade": {"mean_dE": round(float(de.mean()), 2), "max_dE": round(float(de.max()), 1),
                         "off_dE5": int((de > 5).sum()), "off_dE10": int((de > 10).sum())}}
    return np.array(FP, np.uint8), FCOL, np.array(BP, np.uint8), runs, eq, rep


if __name__ == "__main__":
    print(__doc__.splitlines()[0])
