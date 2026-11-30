#!/usr/bin/env python3
"""Map 1's sprites as V9990 sprite cells (K3a, 2026-11-30): `make v9map1`.

    v9sprites.py SET MAINCPU CAPTURE LAYERS.npz OUTDIR

- The cells: every 16 x 16 cell the arcade drew in MAME's capture of map 1 (tools/v9k/mamev9k.lua over the map 1
  pilot's walk: the street, its thugs, gunmen and bikers, then ED-209 at the boss point), with the palette it was
  drawn with, and RoboCop's whole frame table (tools/robocop_frames.py: every frame he can take, seen or not). An
  arcade cell and a V9990 P1 sprite are both 16 x 16 at 4 bits with pen 0 transparent: each (cell, palette) pair
  becomes one V9990 cell, pixel for pixel, plus its mirrored copy (the V9990 has no flip; a cell drawn flipped in Y
  is a copy the user of the data makes, counted in the JSON).
- The colours: P1 shows a sprite from one of the four banks. Banks 2 and 3 are the sprites' (the main thread's bank
  plan); bank 3's last entries are kept for the HUD's colours (the text layer's characters in the HUD's rows 2-5
  and 29-30 as the capture's text RAM holds them, at most HUD_MAX colours). Each arcade palette goes whole to one bank:
  2 or 3, whose free colours are fitted to their palettes' pixels (tools/v9k/v9conv.py's rule), or the layers'
  banks 0 or 1 (their colours 1-15, fixed) when that costs less; a local search over the palettes' banks keeps the
  lowest total. Weights: the pixels drawn in the capture's ticks 0-TICK_MAX (a pen's pixels in each tick's list),
  RoboCop's palette ROBO_WEIGHT times; the figures count the pixels plainly.
Writes OUTDIR/sprites.npz, sprites.json (counts, sizes, the banks, the figures, the worst cells), sprites_worst.png
and sprites_sheet.png (every cell: the arcade's left, the V9990's right).
"""
import json
import struct
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v9conv as V  # noqa: E402
from v9layers import crops  # noqa: E402
from robocop_frames import frames as robo_frames, sprite_cells  # noqa: E402
from msxhud import char_ROM  # noqa: E402
from v9hud import arcade_pens  # noqa: E402

HUD_MAX = 6
HUD_IN_BANK = 0     # K3b: the HUD's colours leave bank 3 (they come by raster palette swaps: tools/v9k/v9hud.py), so the
                    # sprites have banks 2 and 3 whole; K3a kept HUD_MAX entries of bank 3 for them
SPRITE_BANKS = (2, 3)   # K3b: banks 0 and 1 are the layers' and the HUD's swaps': no sprite uses them
HUD_ROWS = (2, 3, 4, 5, 29, 30)
WORST = 12
TICK_MAX = 1400     # the weights: ticks 0-1400 (the street and ED-209's arrival: the viewer's replay); the pilot's
                    # long boss fight after it would let ED-209's palette outweigh every other
ROBO_WEIGHT = 4     # RoboCop's palette 0 counts four times its pixels in the fit (tools/msxlevel.py ROBO_WEIGHT)


def hud_colours(zip_path, cap, pal):
    rom = char_ROM(zip_path)
    rows, w = Counter(), Counter()
    for f in sorted(Path(cap).glob("v9k_text_*.bin")):
        if int(f.stem[-5:]) < 40:
            continue
        words = struct.unpack(">4096H", f.read_bytes())
        for row in range(32):
            for col in range(32):
                word = words[row * 32 + col]
                pens = arcade_pens(rom, word & 0xFFF)          # K3b: MAME's plane order (tools/v9k/v9hud.py)
                if not pens.any():
                    continue
                rows[row] += 1
                if row in HUD_ROWS:
                    for pen, n in zip(*np.unique(pens[pens > 0], return_counts=True)):
                        w[tuple(int(v) for v in pal[(word >> 12) * 16 + pen])] += int(n)
    u = np.array(sorted(w), np.int64)
    c = np.array([w[tuple(x)] for x in u], np.float64)
    hud5 = np.unique(V.to5(u), axis=0)
    if len(hud5) > HUD_MAX:
        hud5, _ = V.fit_bank(u, c, HUD_MAX, restarts=8)
    return hud5, dict(sorted(rows.items())), u, c


def bank_cost(members, src, banks_fixed, hud5, restarts):
    """The cost of a bank's members: fitted (banks 2 and 3) or nearest among fixed colours 1-15 (banks 0, 1)."""
    if not members:
        return 0.0, None
    s = np.concatenate([src[p][0] for p in members])
    w = np.concatenate([src[p][1] for p in members])
    if banks_fixed is not None:
        lf = V.lab(V.shown(banks_fixed))
        return float((V.cost(V.lab(s.astype(np.float64)), lf).min(1) * w).sum()), None
    free, tot = V.fit_bank(s, w, 15 - len(hud5), fixed5=hud5, restarts=restarts)
    return tot, free


def assign_banks(src, fixed01, hud5):
    pals = sorted(src)
    a = {p: 3 for p in pals}
    a[0] = 2 if 0 in a else None

    def total(a, restarts=2):
        t = 0.0
        for b in range(4):
            mem = [p for p in pals if a[p] == b]
            t += bank_cost(mem, src, fixed01[b] if b < 2 else None, hud5 if b == 3 else np.zeros((0, 3)), restarts)[0]
        return t
    best = total(a)
    for _ in range(3):
        changed = False
        for p in pals:
            for b in SPRITE_BANKS:
                if b == a[p]:
                    continue
                t = dict(a)
                t[p] = b
                v = total(t)
                if v < best - 1e-6:
                    a, best, changed = t, v, True
        if not changed:
            break
    return a


def main(argv):
    if len(argv) != 6:
        sys.exit(__doc__)
    zip_path, prog, cap, layers, out = argv[1], Path(argv[2]).read_bytes(), Path(argv[3]), np.load(argv[4]), Path(argv[5])
    out.mkdir(parents=True, exist_ok=True)
    cells = sprite_cells(Path(zip_path))
    n = len(cells)
    pal = V.load_palette(cap)
    ticks = V.read_ticks(cap)
    drawn = Counter()                       # (code, palette) -> ticks drawn
    variants = Counter()                    # (code, palette, flipx, flipy) -> ticks drawn
    penw = defaultdict(lambda: np.zeros(16))  # palette -> pixels a pen
    hist = [np.bincount(c.ravel(), minlength=16) for c in cells]
    for t, (_, _, ents) in ticks.items():
        for code, p, fx, fy, x, y in V.cells_of(ents):
            code %= n
            drawn[(code, p)] += 1
            variants[(code, p, fx, fy)] += 1
            if t <= TICK_MAX:
                penw[p] += hist[code]
    table = set()
    for fr in robo_frames(prog):
        p = (fr["w2"] >> 12) & 15
        for code, dx, dy, tall in fr["pieces"]:
            for c in ((code & ~1, (code & ~1) + 1) if tall else (code,)):
                table.add((c % n, p))
    keys = sorted(set(drawn) | table, key=lambda k: (k[1], k[0]))
    for code, p in keys:                    # pens only the frame table's cells use still need a colour
        h = hist[code]
        penw[p] = np.where((penw[p] == 0) & (h > 0), 1.0, penw[p])
    src = {}
    for p, w in penw.items():
        pens = [i for i in range(1, 16) if w[i] > 0]
        src[p] = (pal[256 + p * 16 + np.array(pens)].astype(np.int64), w[pens].astype(np.float64) * (ROBO_WEIGHT if p == 0 else 1), pens)
    hud5, rows, hud_u, hud_c = hud_colours(zip_path, cap, pal)
    hud_k3a = hud5
    hud5 = hud5[:HUD_IN_BANK]
    fixed01 = {0: layers["bank0"][1:], 1: layers["bank1"][1:]}
    a = assign_banks(src, fixed01, hud5)
    banks = np.zeros((4, 16, 3), np.int64)
    banks[0], banks[1] = layers["bank0"], layers["bank1"]
    for b in (2, 3):
        mem = [p for p in src if a[p] == b]
        h = hud5 if b == 3 else np.zeros((0, 3), np.int64)
        free = bank_cost(mem, src, None, h, 8)[1] if mem else np.zeros((15 - len(h), 3), np.int64)
        banks[b, 1:16 - len(h)] = free
        banks[b, 16 - len(h):] = h
    penmap = np.zeros((16, 16), np.int64)
    bank_of = np.full(16, -1)
    fig_src, fig_w, fig_dst, per_pal = [], [], [], {}
    for p, (cols, w, pens) in src.items():
        b = a[p]
        bank_of[p] = b
        near = V.nearest(cols, banks[b, 1:]) + 1
        penmap[p, pens] = near
        fig_src += list(cols)
        w = w / (ROBO_WEIGHT if p == 0 else 1)
        fig_w += list(w)
        per_pal[int(p)] = V.figures(cols, w, banks[b, near])
        fig_dst += list(banks[b, near])
    figs = V.figures(np.array(fig_src), np.array(fig_w), np.array(fig_dst))
    v9 = np.array([penmap[p][cells[code]] for code, p in keys], np.uint8)
    arc = np.array([pal[256 + p * 16 + cells[code].astype(np.int64)] for code, p in keys], np.uint8)
    opq = np.array([cells[code] > 0 for code, p in keys])
    shown = np.round(V.shown(np.array([banks[bank_of[p]][v] for (code, p), v in zip(keys, v9)]))).astype(np.uint8)
    de = V.de76(arc, shown)
    mean_de = np.array([de[i][opq[i]].mean() if opq[i].any() else 0 for i in range(len(keys))])
    order = [i for i in np.argsort(-mean_de) if drawn.get(keys[i], 0)][:WORST]
    crops([(arc[i] * opq[i][..., None], shown[i] * opq[i][..., None]) for i in order], out / "sprites_worst.png", 6)
    # the sheet: every cell, the arcade's left and the V9990's right, on grey (the transparent pen)
    per = 32
    rws = (len(keys) + per - 1) // per
    sheet = Image.new("RGB", ((2 * per * 17 + 16) * 2, rws * 17 * 2), (96, 96, 96))
    for i in range(len(keys)):
        r, c = divmod(i, per)
        for k, img in enumerate((arc[i], shown[i])):
            t = np.where(opq[i][..., None], img, 96).astype(np.uint8)
            sheet.paste(Image.fromarray(t).resize((32, 32), Image.NEAREST),
                        (((k * (per * 17 + 16)) + c * 17) * 2, r * 17 * 2))
    sheet.save(out / "sprites_sheet.png")
    flips = Counter((fx, fy) for (_, _, fx, fy) in variants)
    info = {"cells": len(keys), "cells_drawn": len(drawn), "cells_table_only": len(set(table) - set(drawn)),
            "variants_drawn": len(variants), "variants_by_flip": {f"{int(k[0])}{int(k[1])}": v for k, v in flips.items()},
            "flipy_cells": sorted({(c, p) for (c, p, fx, fy) in variants if fy}),
            "bytes_one_facing": 128 * len(keys), "bytes_with_mirrors": 256 * len(keys),
            "palettes": {int(p): {"bank": int(a[p]), "pixels": int(src[p][1].sum()), "pens": src[p][2]} for p in sorted(src)},
            "banks": banks.tolist(), "hud5": hud5.tolist(), "hud_colours8": hud_u.tolist(), "text_rows_with_chars": rows,
            "figures": figs, "figures_by_palette": per_pal, "palette_tick": V.PAL_TICK, "tick_max": TICK_MAX,
            "hud_figures_k3a": V.figures(hud_u, hud_c, hud_k3a[V.nearest(hud_u, hud_k3a)]),
            "worst_cells": [{"cell": int(keys[i][0]), "palette": int(keys[i][1]), "mean_dE": round(float(mean_de[i]), 1),
                             "ticks_drawn": drawn[keys[i]]} for i in order]}
    np.savez_compressed(out / "sprites.npz", keys=np.array(keys), v9=v9, banks=banks, bank_of=bank_of, penmap=penmap,
                        hud5=hud5, drawn=np.array([drawn.get(k, 0) for k in keys]))
    with open(out / "sprites.json", "w") as fh:
        json.dump(info, fh, indent=1, default=int)
    print(f"v9sprites: {len(keys)} cells ({len(drawn)} drawn, {info['cells_table_only']} from RoboCop's table only), "
          f"{len(variants)} drawn variants {dict(info['variants_by_flip'])}; banks {{p: bank}} "
          f"{ {int(p): int(a[p]) for p in sorted(src)} }; HUD {len(hud5)} colours; text rows {rows}; colours {figs}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
