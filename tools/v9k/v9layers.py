#!/usr/bin/env python3
"""Map 1's two tile layers as V9990 P1 data (K3a, 2026-11-30): `make v9map1`.

    v9layers.py SET MAINCPU CAPTURE OUTDIR

- The arcade's layers (docs/ARCADE_ANALYSIS.md "Level maps"; tools/levelmap.py): the front (tiles1, pen 0
  transparent) becomes P1's layer A, the back (tiles2, drawn opaque) layer B, both over the used blocks' box, from the
  program's block maps and the palette RAM of MAME's capture (tools/v9k/mamev9k.lua, tick 400; v9conv.PAL_TICK).
- One 16-colour bank a layer (the main thread's bank plan): B = bank 0, its 16 colours all usable (R#15 = 0: the
  backdrop is entry 0, which layer B's index 0 shows; K10b: entry 0 is black, the arcade's border, and layer B's other
  15 are fitted beside it); A = bank 1, index 0 transparent, 15 colours. Each bank is
  fitted by tools/v9k/v9conv.py's rule to the pixels the V9990's window shows over the camera's whole course
  (world x as the capture's scroll registers moved, the window's lines 292-503), each world pixel once.
- Patterns: 8 x 8 at 4 bits, deduplicated (layer A's pattern 0 is the empty one), against the budgets: 8,160 for A
  (00000h-3FBFFh; the sprite windows and the map's sprite cells share it) and 7,680 for B (40000h-7BFFFh).
- Name-table columns: each world column of 8 pixels, its 8 x 8 pattern numbers from the box's top (front_cols,
  back_cols: [column, row]); the camera streams a column into the 64 x 64 table at (world column mod 64), the row at
  (world row mod 64): the tables wrap at 512 as the arcade's rings do, so the scroll registers take the arcade's
  9-bit values unchanged.
Writes OUTDIR/layers.npz, layers.json (counts, sizes, the colour figures, the worst tiles) and front_worst.png,
back_worst.png (the worst tiles: the arcade's left, the V9990's right, 8x).
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v9conv as V  # noqa: E402

BUDGET = {"front": 8160, "back": 7680}
WORST = 8


def crops(pairs, path, scale=8, labels=None):
    """Pairs (arcade rgb (h, w, 3), V9990 rgb) in a row: each the arcade's above the V9990's."""
    h = max(a.shape[0] for a, _ in pairs)
    w = max(a.shape[1] for a, _ in pairs)
    im = Image.new("RGB", ((w + 2) * len(pairs) * scale, (2 * h + 3) * scale), (40, 40, 40))
    for i, (a, b) in enumerate(pairs):
        for k, p in enumerate((a, b)):
            t = Image.fromarray(np.asarray(p, np.uint8)).resize((p.shape[1] * scale, p.shape[0] * scale), Image.NEAREST)
            im.paste(t, (i * (w + 2) * scale, (k * (h + 1) + (1 if k else 0)) * scale))
    im.save(path)


def patterns(idx, empty_first):
    """Deduplicated 8 x 8 patterns of an index picture and the [column, row] table of their numbers."""
    H, W = idx.shape
    blocks = idx.reshape(H // 8, 8, W // 8, 8).transpose(2, 0, 1, 3)       # [col, row, 8, 8]
    seen, pats = {}, []
    if empty_first:
        seen[bytes(64)] = 0
        pats.append(np.zeros((8, 8), np.uint8))
    cols = np.zeros(blocks.shape[:2], np.int64)
    for c in range(blocks.shape[0]):
        for r in range(blocks.shape[1]):
            key = blocks[c, r].tobytes()
            if key not in seen:
                seen[key] = len(pats)
                pats.append(blocks[c, r].copy())
            cols[c, r] = seen[key]
    return np.array(pats, np.uint8), cols


def convert(which, prog, tiles, pal, cam, k, transparent):
    grid, box = V.tile_words(prog, 1, which)
    base = V.REGIONS["tiles1" if which == "front" else "tiles2"][2]
    pens, pals, rgb = V.world(grid, tiles, pal, base, box)
    x0, y0, x1, y1 = box
    wx = cam[:, 4] if which == "front" else cam[:, 5]
    sx0, sx1 = max(x0, int(wx.min())), min(x1, int(wx.max()) + 256)
    sy0, sy1 = V.CAM_Y + V.WIN_TOP, V.CAM_Y + V.WIN_TOP + V.WIN_H
    seen = np.zeros(pens.shape, bool)
    seen[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = True
    opaque = pens != 0 if transparent else np.ones(pens.shape, bool)
    m = seen & opaque
    u, cnt = np.unique(rgb[m], axis=0, return_counts=True)
    # (K10b) layer B's entry 0 is the backdrop (R#15 0), which the border shows too: black, the arcade's border (the main
    # thread's decision); its pixels' colours fitted to the other 15 beside it (black among the candidates)
    free, _ = V.fit_bank(u, cnt, k if transparent else k - 1, fixed5=() if transparent else [(0, 0, 0)], restarts=8)
    bank = np.concatenate([np.zeros((1, 3), np.int64), free])
    cand, off = (free, 1) if transparent else (bank, 0)
    allu, inv = np.unique(rgb.reshape(-1, 3), axis=0, return_inverse=True)
    near = V.nearest(allu, cand) + off
    idx = near[inv.reshape(-1)].reshape(pens.shape).astype(np.uint8)
    if transparent:
        idx[~opaque] = 0
    fig = V.figures(u, cnt, bank[V.nearest(u, cand) + off])
    shown = np.round(V.shown(bank[idx])).astype(np.uint8)
    de = V.de76(rgb, shown)
    worst = {}
    for ty in range((sy0 - y0) // 16, (sy1 - y0 + 15) // 16):
        for tx in range((sx0 - x0) // 16, (sx1 - x0 + 15) // 16):
            sl = np.s_[ty * 16:ty * 16 + 16, tx * 16:tx * 16 + 16]
            om = opaque[sl]
            if not om.any():
                continue
            w = int(grid[y0 // 16 + ty, x0 // 16 + tx])
            key = ((w & 0xFFF) % len(tiles), w >> 12)
            e = worst.setdefault(key, [float(de[sl][om].mean()), 0, sl])
            e[1] += 1
    ranked = sorted(worst.items(), key=lambda kv: -kv[1][0])[:WORST]
    # K3b: the bank's entries in the order the HUD's palette swaps want (docs/V9990_PLAN.md, K3b): an entry no pixel of
    # the window shows on the top band's lines (the HUD's top group and its restore's span) or on the bottom band's
    # (the swap-in's span and the bottom group) can hold the HUD's colours there. Map 1 never scrolls vertically, so
    # which window lines show an entry is fixed: entries free on the bottom band only, then on both, then on the top
    # only go last, so that each band's free entries are one run (one R#14 write and a run of bytes)
    lines = np.zeros((16, V.WIN_H), bool)
    for ln in range(V.WIN_H):
        r = V.CAM_Y + V.WIN_TOP + ln - y0
        if 0 <= r < idx.shape[0]:
            row = idx[r, sx0 - x0:sx1 - x0][(opaque[r, sx0 - x0:sx1 - x0]) if transparent else slice(None)]
            lines[np.unique(row), ln] = True
    top = slice(0, V.HUD_TOP + 32 + V.SWAP_MARGIN)          # the top swap is written in the blank: from line 0
    bot = slice(V.HUD_BOT - V.SWAP_MARGIN, V.WIN_H)
    ft, fb = ~lines[:, top].any(1), ~lines[:, bot].any(1)
    key = lambda e: (0 if not (ft[e] or fb[e]) else 1 if fb[e] and not ft[e] else 2 if ft[e] and fb[e] else 3, e)  # noqa: E731
    order = [0] + sorted(range(1, 16), key=key)
    inv = np.argsort(order)
    bank, idx, lines = bank[order], inv[idx].astype(np.uint8), lines[order]
    ft, fb = ft[order], fb[order]
    info_swap = {"free_top": [int(e) for e in range(1, 16) if ft[e]], "free_bot": [int(e) for e in range(1, 16) if fb[e]],
                 "lines_used": {int(e): [int(a) for a in np.nonzero(lines[e])[0][[0, -1]]] if lines[e].any() else None
                                for e in range(16)}}
    pats, cols = patterns(idx, transparent)
    info = {"box": box, "seen_box": (sx0, sy0, sx1, sy1), "figures": fig, "patterns": len(pats),
            "budget": BUDGET[which], "pattern_bytes": 32 * len(pats), "columns": int(cols.shape[0]),
            "rows": int(cols.shape[1]), "name_bytes_full": int(cols.size * 2), "tile_pal_pairs_seen": len(worst),
            "bank": bank.tolist(), "hud_swap": info_swap, "window": V.WIN,
            "worst_tiles": [{"tile": c, "palette": p, "mean_dE": round(e[0], 1), "placements": e[1]}
                            for (c, p), e in ranked]}
    pairs = [(rgb[e[2]] * (opaque[e[2]][..., None]), shown[e[2]] * (opaque[e[2]][..., None])) for _, e in ranked]
    return idx, pats, cols, bank, info, pairs


def main(argv):
    if len(argv) != 5:
        sys.exit(__doc__)
    zip_path, prog_path, cap, out = argv[1], argv[2], Path(argv[3]), Path(argv[4])
    out.mkdir(parents=True, exist_ok=True)
    prog = Path(prog_path).read_bytes()
    pal = V.load_palette(cap)
    for f in sorted(cap.glob("v9k_pal_*.bin")):          # the tile palettes hold through the map
        t = int(f.stem[-5:])
        if t >= 40:
            assert (V.load_palette(cap, t)[512:] == pal[512:]).all(), f"the tile palettes change at tick {t}"
    cam = V.camera(cap)
    res = {}
    for which, region, k, tr in (("front", "tiles1", 15, True), ("back", "tiles2", 16, False)):
        tiles = V.decode_tiles(V.region(zip_path, region))
        idx, pats, cols, bank, info, pairs = convert(which, prog, tiles, pal, cam, k, tr)
        res[which] = (idx, pats, cols, bank, info)
        crops(pairs, out / f"{which}_worst.png")
        print(f"v9layers: {which}: {info['patterns']} patterns of {info['budget']} ({info['pattern_bytes']} bytes), "
              f"{info['columns']} x {info['rows']} name-table columns; colours {info['figures']}")
    f, b = res["front"], res["back"]
    np.savez_compressed(out / "layers.npz", front_idx=f[0], back_idx=b[0], front_pat=f[1], back_pat=b[1],
                        front_cols=f[2], back_cols=b[2], bank1=f[3], bank0=b[3],
                        front_box=np.array(f[4]["box"]), back_box=np.array(b[4]["box"]),
                        free_top=np.array([f[4]["hud_swap"]["free_top"], b[4]["hud_swap"]["free_top"]], dtype=object),
                        free_bot=np.array([f[4]["hud_swap"]["free_bot"], b[4]["hud_swap"]["free_bot"]], dtype=object))
    with open(out / "layers.json", "w") as fh:
        json.dump({"front": f[4], "back": b[4], "palette_tick": V.PAL_TICK,
                   "window": {"raster": [V.WIN_TOP, V.WIN_TOP + V.WIN_H - 1],
                              "visible": [V.WIN_TOP - V.VIS0, V.WIN_TOP - V.VIS0 + V.WIN_H - 1]},
                   "camera": {"frames": int(len(cam)), "front_x": [int(cam[:, 4].min()), int(cam[:, 4].max())],
                              "back_x": [int(cam[:, 5].min()), int(cam[:, 5].max())]}}, fh, indent=1, default=str)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
