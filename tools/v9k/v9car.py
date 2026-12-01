#!/usr/bin/env python3
"""K3p, K3t (2026-12-01): map 1's police car as map items, not sprites. Called by tools/v9k/mkv9game.py.

K3p (the user's map 1 list, item 8: the car vanished and came back while the first three thugs were punched down beside
it): the car became layer A's own patterns, so the crowds' rule (c) never leaves it out. K3t (item 13: "achei o carro bem
mal desenhado com relação ao arcade ... tratar ele como um item do mapa"): its pixels are the arcade's own, every colour.

The car ($19, obj_19 $9004: map 1's first spawn record at (295, 479), facing right) never moves. Its picture is the
arcade's: its cells (the set's sprite ROM) in MAME's palette (the capture), in their draw order: frame 1's body and the
roof light's four phases ($4DA, $4DB, $4DC, $4DB; 4 ticks each, msx/props.asm an_phase). On the car's band (window lines
CAR_IL to the bottom band's swap, while the window shows the car) each colour goes to the layer whose bank holds it:
- layer A's band: the colours its entries hold as they are (black), and the next two by pixel count in the entries no
  scenery pixel uses there at any camera that shows the car (a raster swap at CAR_IL, as K3p);
- layer B: bank 0's 15 entries take the car's 15 most frequent colours that layer A lacks (the same swap; LOW puts them
  back). Layer A is opaque on the band at those cameras (asserted), so layer B is seen there only through the holes left
  for it, and its x scroll on the band is layer A's plus CAR_K: the car's layer-B patterns sit in ring columns CAR_C..,
  which layer B's own view and its column stream do not reach while the window shows the car;
- the colours left (the least frequent) go to their nearest in either bank.
Layer A's tiles over the car: the scenery, its holes (0) and its own colours. The light's four phases are 2 x 2 tiles in
each layer whose names the blank writes (msx/v9k/v9r.asm car_vbl), and so are the body's layer-B names (every picture).
No sprite of it is left: it is in every picture, and no character gives way to it.
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import v9conv as V  # noqa: E402
from msxlevel import lab as clab  # noqa: E402

CAR_X, CAR_Y = 295, 479             # obj_car's anchor (msx/v9k/v9r.asm)
WIN_TOP = 292                       # layout A: the window's first world line (tools/v9k/v9scenes.py)
ROW = WIN_TOP - 256                 # front_idx's row of the window's line 0 (its rows from world line 256)
MARGIN = 20                         # the swap's line this many lines above the car's first (the interrupt's latency)
NPH = 4                             # the light's phases (an_phase 0-3: $4DA, $4DB, $4DC, $4DB)
BACK_C = (33, 39)                   # layer B's world columns that may hold the car's first: in its first fill (back x
                                    # 256 + cam_x / 4: columns 32-66 while the window shows the car), their rows on the
                                    # car's lines never seen through layer A in the whole map (checked below)


def bake(L, S, car, il_low, row0, nt_a, nt_b, cells, pal8, prev=None):
    """L, S: layers.npz, sprites.npz; car: v9game.json's "car" (4 frames of (code, pal, fx, fy, dx, dy)); cells, pal8:
    the arcade's sprite cells and palette (MAME's capture). Returns (front_pat, front_cols, back_pat, back_cols, equates, report,
    swap runs)."""
    fidx, box, bank1 = L["front_idx"], [int(v) for v in L["front_box"]], L["bank1"].astype(np.int64)
    bank0 = L["bank0"].astype(np.int64)
    pats = [p for p in L["front_pat"]]
    cols = L["front_cols"].copy()
    bpats = [p for p in L["back_pat"]]
    bcols = L["back_cols"].copy()
    bbox = [int(v) for v in L["back_box"]]
    pal8 = np.asarray(pal8, np.int64)
    fr = [[(int(c, 16), int(p), bool(fx), bool(fy), int(x), int(y)) for c, p, fx, fy, x, y in f] for f in car]
    body = [e for e in fr[0] if e[1] != 4]
    lights = [[e for e in f if e[1] == 4] for f in fr]
    assert all([e for e in f if e[1] != 4] == body for f in fr), "v9car: the car's body changes between frames"
    assert all(len(lt) == 1 for lt in lights) and len(fr) == NPH, "v9car: one light cell a frame, 4 frames"
    xs = [CAR_X + e[4] for f in fr for e in f]
    ys = [CAR_Y + e[5] for f in fr for e in f]
    X0, Y0 = min(xs) // 8 * 8, min(ys) // 8 * 8
    X1, Y1 = (max(xs) + 16 + 7) // 8 * 8, (max(ys) + 16 + 7) // 8 * 8
    h, w = Y1 - Y0, X1 - X0

    def picture(f):                     # the arcade's colours (8-bit; -1 none), its cells in their draw order
        img = -np.ones((h, w, 3), np.int64)
        for c, p, fx, fy, x, y in f:
            pens = V.cell_pens(cells, c, fx, fy).astype(np.int64)
            m = pens > 0
            oy, ox = CAR_Y + y - Y0, CAR_X + x - X0
            img[oy:oy + 16, ox:ox + 16][m] = pal8[256 + p * 16 + pens[m]]
        return img
    pics = [picture(f) for f in fr]
    top = Y0 - WIN_TOP
    car_il = top - MARGIN
    band_px = fidx[ROW + car_il:ROW + il_low, 0:X1]       # every camera that shows it: window x from 256 to X1 + 255
    assert (band_px > 0).all(), "v9car: layer A is not opaque on the car's band (layer B would show there)"
    # layer B's x scroll is layer A's + CAR_K for the whole picture while the window shows the car: layer A must be opaque
    # over the whole window at those cameras; and the back's rows that hold the car must be dead (never seen) elsewhere
    assert (fidx[ROW:ROW + 212, 0:X1] > 0).all(), "v9car: layer A shows layer B somewhere at the car's cameras"
    seen = set()
    for cam in range(256, fidx.shape[1] + 1):
        bx = 256 + (cam - 256) // 4
        for s in np.nonzero((fidx[ROW + top:ROW + top + h, cam - 256:cam] == 0).any(0))[0]:
            seen.add((bx + int(s)) // 8)
    nbx, nby = w // 8, h // 8
    cb0 = next(c for c in range(*BACK_C) if not any(c + i in seen for i in range(nbx)))
    free = [e for e in range(1, 16) if e not in set(np.unique(band_px).tolist())]
    assert len(free) >= 2, "v9car: fewer than two layer-A entries free on the car's lines"
    cnt = {}
    for img in pics:
        m = img[..., 0] >= 0
        for col in map(tuple, V.to5(img[m]).tolist()):
            cnt[col] = cnt.get(col, 0) + 1
    own = sorted(cnt, key=lambda k: -cnt[k])
    keep_a = [e for e in range(1, 16) if e not in free[:2]]
    choice = {}                         # colour -> ("A", entry) or ("B", entry)
    for k in own:
        for e in keep_a:
            if tuple(int(v) for v in bank1[e]) == k:
                choice[k] = ("A", e)
                break
    rest = [k for k in own if k not in choice]
    b0 = rest[:15]
    bank0c = bank0.copy()
    for i, k in enumerate(b0):
        bank0c[i + 1] = k
        choice[k] = ("B", i + 1)
    band = bank1.copy()
    swaps = []
    for e, k in zip(free[:2], rest[15:17]):
        band[e] = k
        swaps.append((e, k))
        choice[k] = ("A", e)
    pool = [("B", i) for i in range(1, 16)] + [("A", e) for e in range(1, 16)]
    pool_c = np.array([bank0c[i] if ly == "B" else band[i] for ly, i in pool], np.int64)
    left = [k for k in own if k not in choice]
    if left:
        near = V.cost(clab(V.shown(np.array(left, np.int64))), clab(V.shown(pool_c))).argmin(1)
        for k, n in zip(left, near):
            choice[k] = pool[int(n)]

    def split(img):                     # layer A: -1 the scenery, 0 a hole, else its entry; layer B: 0 or bank 0's entry
        a = -np.ones((h, w), np.int64)
        b = np.zeros((h, w), np.int64)
        m = img[..., 0] >= 0
        for yy, xx in zip(*np.nonzero(m)):
            ly, e = choice[tuple(V.to5(img[yy, xx]).tolist())]
            a[yy, xx] = e if ly == "A" else 0
            b[yy, xx] = e if ly == "B" else 0
        return a, b
    sab = [split(img) for img in pics]

    def tiles_a(a):
        out = {}
        for wy in range(Y0, Y1, 8):
            for wx in range(X0, X1, 8):
                sub = a[wy - Y0:wy - Y0 + 8, wx - X0:wx - X0 + 8]
                if (sub >= 0).any():
                    blk = fidx[wy - 256:wy - 248, wx - 256:wx - 248].astype(np.uint8).copy()
                    blk[sub >= 0] = sub[sub >= 0]
                    out[(wx // 8, wy // 8)] = blk
        return out
    t0 = tiles_a(sab[0][0])
    lx, ly = CAR_X + lights[0][0][4], CAR_Y + lights[0][0][5]
    assert all((CAR_X + lt[0][4], CAR_Y + lt[0][5]) == (lx, ly) for lt in lights) and lx % 8 == 0 and ly % 8 == 0, \
        "v9car: the light's cell is not on the 8 x 8 grid (4 tiles a phase)"
    lt_tiles = [(lx // 8, ly // 8), (lx // 8 + 1, ly // 8), (lx // 8, ly // 8 + 1), (lx // 8 + 1, ly // 8 + 1)]
    p0 = len(pats)                      # layer A's light tiles, phase p tile i = p0 + 4 p + i (v9check: not mismatches)
    for a, _ in sab:
        tp = tiles_a(a)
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
    # layer B: the body's tiles (phase 0's picture: the light's are rewritten by phase) into the back's columns cb0..
    pb = len(bpats)
    for r in range(nby):
        for c in range(nbx):
            bpats.append(sab[0][1][r * 8:r * 8 + 8, c * 8:c * 8 + 8].astype(np.uint8))
            bcols[cb0 + c - bbox[0] // 8, Y0 // 8 + r - bbox[1] // 8] = pb + r * nbx + c
    pbl = len(bpats)
    for _, b in sab:
        for tx, ty in lt_tiles:
            c, r = tx - X0 // 8, ty - Y0 // 8
            bpats.append(b[r * 8:r * 8 + 8, c * 8:c * 8 + 8].astype(np.uint8))
    na = [(nt_a + 128 * (cy - row0) + 2 * (cx & 63)) & 0xFFFF for cx, cy in lt_tiles[::2]]
    nbl = [(nt_b + 128 * (cy - row0) + 2 * ((cb0 + cx - X0 // 8) & 63)) & 0xFFFF for cx, cy in lt_tiles[::2]]
    eq = {"CAR_IL": car_il, "CAR_P0": p0, "CAR_NA0": na[0], "CAR_NA1": na[1], "CAR_K8": (cb0 - X0 // 8) % 64,
          "CAR_PBL": pbl, "CAR_NBL0": nbl[0], "CAR_NBL1": nbl[1]}
    # the swaps (tools/v9k/mkv9game.py into the head, then SWRAM): the car's band's at CAR_IL, and bank 0's entries 1-3
    # back at every blank (the blank's and MID's runs rewrite 4-15)
    runs = {"car": [[1, e, [list(map(int, k))]] for e, k in swaps] + [[0, 1, bank0c[1:16].tolist()]],
            "blank": [[0, 1, bank0[1:4].tolist()]]}
    # the figures against the arcade's colours, as the V9990 shows the two layers
    src, dst = [], []
    for img, (a, b) in zip(pics, sab):
        m = img[..., 0] >= 0
        out5 = np.where((a[m] > 0)[:, None], band[np.maximum(a[m], 0)], bank0c[b[m]])
        src.append(img[m])
        dst.append(out5)
    src, dst = np.concatenate(src), np.concatenate(dst)
    key, n = np.unique(np.concatenate([src, dst], 1), axis=0, return_counts=True)
    fig = V.figures(key[:, :3], n, key[:, 3:])
    de = V.de76(src, V.shown(dst))
    fig.update(off_dE5=int((de > 5).sum()), off_dE15=int((de > 15).sum()))
    rep = {"box": [X0, Y0, X1, Y1], "lines": [top, top + h], "car_il": car_il, "free_entries": free,
           "swaps": [[e, list(map(int, k))] for e, k in swaps], "bank0": [list(map(int, k)) for k in bank0c[1:16]],
           "colours": len(own), "left_nearest": [[list(map(int, k)), cnt[k], list(choice[k])] for k in left],
           "map": [[list(map(int, k)), cnt[k], list(choice[k])] for k in own], "figures_vs_arcade": fig,
           "new_patterns_a": len(pats) - len(L["front_pat"]), "new_patterns_b": len(bpats) - len(L["back_pat"]),
           "light_p0": p0, "back_column": cb0, "layer_b_x_scroll_plus": 8 * eq["CAR_K8"]}
    if prev:
        from PIL import Image
        sc = 6
        im = np.zeros((h, 2 * w + 4, 3), np.uint8)
        m = pics[0][..., 0] >= 0
        scen = V.shown(bank1[fidx[Y0 - 256:Y1 - 256, X0 - 256:X1 - 256].astype(np.int64)])
        a = scen.copy()
        a[m] = pics[0][m]
        a0, b0i = sab[0]
        v = scen.copy()
        v[a0 > 0] = V.shown(band[a0[a0 > 0]])
        v[a0 == 0] = V.shown(bank0c[b0i[a0 == 0]])
        im[:, :w] = np.clip(a, 0, 255)
        im[:, w + 4:] = np.clip(np.round(v), 0, 255)
        Image.fromarray(im).resize(((2 * w + 4) * sc, h * sc), Image.NEAREST).save(prev)
    return np.array(pats, np.uint8), cols, np.array(bpats, np.uint8), bcols, eq, rep, runs


if __name__ == "__main__":
    print(json.dumps({"doc": __doc__.splitlines()[0]}))
