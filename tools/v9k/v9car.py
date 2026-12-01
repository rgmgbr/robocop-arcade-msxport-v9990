#!/usr/bin/env python3
"""K3p (2026-12-01): map 1's police car in layer A, for the user's report (map 1's list, item 8: the car vanished and
came back while the first three thugs were punched down beside it). Called by tools/v9k/mkv9game.py.

Before: the car was 13 sprites (K3k), and on a line over 16 the crowds' rule (c) left it out of those pictures whole.
The car ($19, obj_19 $9004: map 1's first spawn record at (295, 479), facing right) never moves, so it becomes layer A's
own patterns (the plan's means 1, "props into layer A"): frame 1's twelve body cells and its roof light ($4DA) drawn
over the scenery's 8 x 8 patterns where the renderer's sprites put them (world x 295 + dx, y 479 + dy, K3k), and the
light's other phases ($4DB, $4DC, $4DB; 4 ticks each, msx/props.asm an_phase) as 16 extra patterns (4 tiles a phase)
whose names the renderer writes in the blank. No sprite of it is left, so it is in every picture.

The colours (the user's rule, "C e b": a prop goes into layer A only where its colours hold in the scene's layer-A bank):
layer A's bank 1 holds the street's colours, all 15 entries shown at the cameras that show the car. On the lines from
CAR_IL to the bottom band (whose swap rewrites entries 3-15 at V9_IL_LOW), the entries no scenery pixel uses at any of
those cameras take the car's heaviest colours that bank 1 lacks, by a raster swap at line CAR_IL (msx/v9k/v9r.asm)
while the window shows the car; its other colours go to their nearest entry of that band's bank (tools/v9k/v9conv.py's
cost). The figures and a preview (the car as sprites, as layer A) go to the report and PREVDIR.
"""
import json

import numpy as np

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import v9conv as V  # noqa: E402
from msxlevel import lab as clab  # noqa: E402

CAR_X, CAR_Y = 295, 479             # obj_car's anchor (msx/v9k/v9r.asm)
WIN_TOP = 292                       # layout A: the window's first world line (tools/v9k/v9scenes.py)
MARGIN = 20                         # the swap's line this many lines above the car's first (the interrupt's latency)
NPH = 4                             # the light's phases (an_phase 0-3: $4DA, $4DB, $4DC, $4DB)


def bake(L, S, car, il_low, row0, nt_a, prev=None):
    """L, S: layers.npz, sprites.npz; car: v9game.json's "car" (4 frames of (code, pal, fx, fy, dx, dy)).
    Returns (front_pat, front_cols, equates, report)."""
    keys, v9, banks, bank_of = S["keys"], S["v9"], S["banks"].astype(np.int64), S["bank_of"]
    kix = {(int(keys[i, 0]), int(keys[i, 1])): i for i in range(len(keys))}
    fidx, box, bank1 = L["front_idx"], [int(v) for v in L["front_box"]], L["bank1"].astype(np.int64)
    pats = [p for p in L["front_pat"]]
    cols = L["front_cols"].copy()
    fr = [[(int(c, 16), int(p), bool(fx), bool(fy), int(x), int(y)) for c, p, fx, fy, x, y in f] for f in car]
    body = [e for e in fr[0] if e[1] != 4]
    lights = [[e for e in f if e[1] == 4] for f in fr]
    assert all([e for e in f if e[1] != 4] == body for f in fr), "v9car: the car's body changes between frames"
    assert all(len(lt) == 1 for lt in lights) and len(fr) == NPH, "v9car: one light cell a frame, 4 frames"

    def cell(e):
        c, p, fx, fy, x, y = e
        pix = v9[kix[(c, p)]].astype(np.int64)
        if fx:
            pix = pix[:, ::-1]
        if fy:
            pix = pix[::-1]
        return pix, int(bank_of[p]), CAR_X + x, CAR_Y + y
    xs = [CAR_X + e[4] for f in fr for e in f]
    ys = [CAR_Y + e[5] for f in fr for e in f]
    X0, Y0 = min(xs) // 8 * 8, min(ys) // 8 * 8
    X1, Y1 = (max(xs) + 16 + 7) // 8 * 8, (max(ys) + 16 + 7) // 8 * 8

    def picture(light):                 # the car's colours (5-bit; -1 none) over [Y0, Y1) x [X0, X1), the light in front
        img = -np.ones((Y1 - Y0, X1 - X0, 3), np.int64)
        for e in body + [light]:
            pix, b, wx, wy = cell(e)
            m = pix > 0
            img[wy - Y0:wy - Y0 + 16, wx - X0:wx - X0 + 16][m] = banks[b][pix[m]]
        return img
    pics = [picture(lt[0]) for lt in lights]
    # the band: lines CAR_IL .. il_low - 1; the entries no scenery pixel uses there at any camera that shows the car
    top = Y0 - WIN_TOP
    car_il = top - MARGIN
    cam1 = X1                           # the window [camxw, camxw + 256) shows the car while camxw < its right end
    used = set()
    for c in range(256, cam1 + 1):
        used |= set(np.unique(fidx[WIN_TOP - 256 + car_il:WIN_TOP - 256 + il_low, c - 256:c]).tolist())
    free = [e for e in range(1, 16) if e not in used]
    cnt = {}
    for img in pics:
        m = img[..., 0] >= 0
        for col in map(tuple, img[m]):
            cnt[col] = cnt.get(col, 0) + 1
    own = sorted(cnt, key=lambda k: -cnt[k])
    missing = [k for k in own if not any((bank1[1:] == np.array(k)).all(1))]
    band = bank1.copy()
    swaps = []
    for e, k in zip(free[:2], missing):    # (msx/v9k/v9r.asm's car_sw: two runs at most)
        band[e] = k
        swaps.append((e, k))
    assert swaps, "v9car: no layer-A entry free on the car's lines"
    cols5 = np.array(own, np.int64)
    near = V.cost(clab(V.shown(cols5)), clab(V.shown(band[1:]))).argmin(1) + 1
    to_e = {own[i]: int(near[i]) for i in range(len(own))}
    w = np.array([cnt[k] for k in own], np.float64)
    fig = V.figures(V.shown(cols5), w, band[near])

    # the tiles: the scenery's indices with the car's entries over them
    def tiles(img):
        out = {}
        for wy in range(Y0, Y1, 8):
            for wx in range(X0, X1, 8):
                blk = fidx[wy - 256:wy - 248, wx - 256:wx - 248].astype(np.uint8).copy()
                sub = img[wy - Y0:wy - Y0 + 8, wx - X0:wx - X0 + 8]
                m = sub[..., 0] >= 0
                if m.any():
                    for yy, xx in zip(*np.nonzero(m)):
                        blk[yy, xx] = to_e[tuple(sub[yy, xx])]
                    out[(wx // 8, wy // 8)] = blk
        return out
    t0 = tiles(pics[0])
    lx, ly = CAR_X + lights[0][0][4], CAR_Y + lights[0][0][5]
    assert all((CAR_X + lt[0][4], CAR_Y + lt[0][5]) == (lx, ly) for lt in lights) and lx % 8 == 0 and ly % 8 == 0, \
        "v9car: the light's cell is not on the 8 x 8 grid (4 tiles a phase)"
    lt_tiles = [(lx // 8, ly // 8), (lx // 8 + 1, ly // 8), (lx // 8, ly // 8 + 1), (lx // 8 + 1, ly // 8 + 1)]
    p0 = len(pats)                      # the light's tiles, phase p tile i = p0 + 4 p + i (v9check: not mismatches)
    for img in pics:
        tp = tiles(img)
        for t in lt_tiles:
            pats.append(tp[t] if t in tp else fidx[t[1] * 8 - 256:t[1] * 8 - 248, t[0] * 8 - 256:t[0] * 8 - 248].astype(np.uint8))
    seen = {}
    for (cx, cy), blk in sorted(t0.items()):
        c, r = cx - box[0] // 8, cy - box[1] // 8
        if (cx, cy) in lt_tiles:
            cols[c, r] = p0 + lt_tiles.index((cx, cy))
            continue
        key = blk.tobytes()
        if key not in seen:
            seen[key] = len(pats)
            pats.append(blk)
        cols[c, r] = seen[key]
    na = [(nt_a + 128 * (cy - row0) + 2 * (cx & 63)) & 0xFFFF for cx, cy in lt_tiles[::2]]
    eq = {"CAR_IL": car_il, "CAR_P0": p0, "CAR_NA0": na[0], "CAR_NA1": na[1], "CAR_NSW": len(swaps)}
    for i, (e, k) in enumerate(swaps):
        eq[f"CAR_E{i}"] = e
        eq[f"CAR_R{i}"], eq[f"CAR_G{i}"], eq[f"CAR_B{i}"] = (int(v) for v in k)
    rep = {"box": [X0, Y0, X1, Y1], "lines": [top, top + Y1 - Y0], "car_il": car_il, "free_entries": free,
           "swaps": [[e, list(map(int, k))] for e, k in swaps], "colours": len(own),
           "map": [[list(map(int, k)), cnt[k], to_e[k]] for k in own], "figures": fig,
           "new_patterns": len(pats) - len(L["front_pat"]), "light_p0": p0}
    if prev:
        from PIL import Image
        sc = 6
        h, wd = Y1 - Y0, X1 - X0
        im = np.zeros((h, 2 * wd + 4, 3), np.uint8)
        sh = np.array([[V.shown(band[e]) if e else (0, 0, 0) for e in row] for row in
                       np.vstack([np.hstack([t0.get((cx, cy), fidx[cy * 8 - 256:cy * 8 - 248, cx * 8 - 256:cx * 8 - 248])
                                             for cx in range(X0 // 8, X1 // 8)]) for cy in range(Y0 // 8, Y1 // 8)])])
        scen = np.array([[V.shown(bank1[e]) if e else (0, 0, 0) for e in row] for row in fidx[Y0 - 256:Y1 - 256, X0 - 256:X1 - 256]])
        m = pics[0][..., 0] >= 0
        a = scen.copy()
        a[m] = V.shown(pics[0][m])
        im[:, :wd] = np.clip(a, 0, 255)
        im[:, wd + 4:] = np.clip(sh, 0, 255)
        Image.fromarray(im).resize(((2 * wd + 4) * sc, h * sc), Image.NEAREST).save(prev)
    return np.array(pats, np.uint8), cols, eq, rep


if __name__ == "__main__":
    print(json.dumps({"doc": __doc__.splitlines()[0]}))
