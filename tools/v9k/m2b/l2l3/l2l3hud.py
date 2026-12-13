#!/usr/bin/env python3
"""Step m2b, part "l2l3": the HUD's colours and the raster swaps under L2 and L3, along the camera's (x, y) course
(2026-12-12).

    V9K_MAP=2 python3 -I tools/v9k/m2b/l2l3/l2l3hud.py        (from the clone's root; after l2l3fit.py)

For each design's layers (the entry each scenery pixel shows: L2 bank 0 = layer B's cells, bank 1 = layer A's; L3 bank
1, layer A alone) and each window position of MAME runs m2n and m2q (window A, every frame), the first and the last
window line on which each entry shows. Per stretch (and, in C, per range of cam_y):
- the entries free on the HUD's bands in every frame (v9hud course2's bands: lines 0-35 and 192-211);
- the swaps one entry a line, each write in a line's true blank (TM2D: 3 bytes an entry in the blank after a line's
  picture): the top group's colours written in the vertical blank and given back from line 32 one a line (entry j back
  from line 32 + j, so the layers must not show it above that line), the bottom group's written one a line before line
  196 (entry j from line 196 - j to 211) and given back in the vertical blank. The most entries such a schedule holds
  (earliest deadline first), with the HUD's top group's 17 colours (5 bits) and the bottom group's 13 fitted into them
  by v9hud.group_fit (the nearest pairs merged while they outnumber the entries).
Writes $M2B_RUNS/l2l3/hud.json.
"""
import json
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from l2l3com import A, V, OUT, ST, positions, progress, HUD_TOP_LAST, HUD_BOT_FIRST  # noqa: E402

NE = 32                     # banks 0 and 1 (the layers' banks), entries 0-31


def entry_maps():
    """{design: (512, 1280) int8 entry 0-31 (bank * 16 + index) of each scenery pixel; -1 the backdrop (black)}."""
    F = np.load(OUT / "fits.npz")
    out = {}
    for name in ("L3i", "L3ii", "L3iic"):
        ix = F[name + "_idx"].astype(np.int16)
        out[name] = np.where(ix > 0, 16 + ix, -1).astype(np.int8)
    for name in ("L2", "L2h", "L2t"):
        if name + "_idxA" not in F:
            continue
        ia, ib = F[name + "_idxA"].astype(np.int16), F[name + "_idxB"].astype(np.int16)
        out[name] = np.where(ia > 0, 16 + ia, np.where(ib > 0, ib, -1)).astype(np.int8)
    return out


def cumul(emap):
    H, W = emap.shape
    oh = np.zeros((H, W + 1, NE), np.int32)
    for e in range(NE):
        oh[:, 1:, e] = np.cumsum(emap == e, 1)
    return oh


def lines_of(oh, pos, box):
    """Per window position: (first, last) window line of each entry (212 = never shown), as (n, 32) arrays."""
    H, W = oh.shape[0], oh.shape[1] - 1
    x0, y0 = box[:2]
    first = np.full((len(pos), NE), 212, np.int16)
    last = np.full((len(pos), NE), -1, np.int16)
    for i, (wx, wy) in enumerate(pos):
        r0, c0 = wy - y0, wx - x0
        rr = np.arange(max(0, r0), min(H, r0 + V.WIN_H))
        a, b = max(0, c0), min(W, c0 + 256)
        on = (oh[rr, b] - oh[rr, a]) > 0                      # (rows, 32)
        L = rr - r0
        anyon = on.any(0)
        first[i, anyon] = L[on.argmax(0)][anyon]
        last[i, anyon] = L[len(L) - 1 - on[::-1].argmax(0)][anyon]
    return first, last


def schedule(first, last, cands):
    """The most entries of cands the swaps hold, one a line (see the module's notes): (top list, bottom list)."""
    f = {e: int(first[:, e].min()) for e in cands}
    l_ = {e: int(last[:, e].max()) for e in cands}
    top, j = [], 0
    for e in sorted(cands, key=lambda e: f[e]):
        if f[e] >= HUD_TOP_LAST + 1 + j:
            top.append(e)
            j += 1
    bot, j = [], 0
    for e in sorted(cands, key=lambda e: -l_[e]):
        if l_[e] <= HUD_BOT_FIRST - 1 - j:
            bot.append(e)
            j += 1
    return top, bot


def hud_weights():
    import v9hud
    cap = A.CAPS["m2n"]
    rom = v9hud.char_ROM(A.SET)
    pal = V.load_palette(cap)
    weight = {"top": {}, "bot": {}}
    for f in sorted(cap.glob("v9k_text_*.bin")):
        t = int(f.stem[-5:])
        if t < 40:
            continue
        words = struct.unpack(">4096H", f.read_bytes())
        for g, rows in (("top", V.HUD_TOP_ROWS), ("bot", V.HUD_BOT_ROWS)):
            pic = v9hud.hud_picture(rom, words, pal, rows)
            for v, n in zip(*np.unique(pic[pic >= 0], return_counts=True)):
                weight[g][int(v)] = weight[g].get(int(v), 0) + int(n)
    return weight, pal, v9hud


def main():
    progress("hud: started")
    world = A.load_world()
    box = world["box"]
    maps = entry_maps()
    pos = positions()
    weight, pal, v9hud = hud_weights()
    res = {"bands": {"top": [0, 35], "bottom": [192, 211]}, "hud_colours5": {}, "designs": {}}
    for g in ("top", "bot"):
        res["hud_colours5"][g] = v9hud.group_fit(weight[g], pal, {0: list(range(64))})["colours5"]
    # sub-ranges of the way down (stretch C) by the camera's y
    tabs = [A.frames(r)[0] for r in ("m2n", "m2q")]
    cpos = np.unique(np.concatenate([t[t[:, 8] == 2][:, 4:6] for t in tabs]), axis=0)
    sub = {f"C y{lo}-{lo + 63}": cpos[(cpos[:, 1] - V.WIN_TOP >= lo) & (cpos[:, 1] - V.WIN_TOP < lo + 64)]
           for lo in (256, 320, 384, 448)}
    groups = dict(pos)
    groups.update({k: v for k, v in sub.items() if len(v)})
    for d, em in maps.items():
        R = res["designs"][d] = {}
        oh = cumul(em)
        for gname, P in groups.items():
            if not len(P):
                continue
            first, last = lines_of(oh, P, box)
            shown = (last >= 0).any(0)
            banks = (0, 1) if d.startswith("L2") else (1,)
            cands = [b * 16 + e for b in banks for e in range(1, 16)]
            free_top = [e for e in cands if first[:, e].min() >= 36]
            free_bot = [e for e in cands if last[:, e].max() < 192]
            never = [e for e in cands if not shown[e]]
            top, bot = schedule(first, last, cands)
            R[gname] = {"positions": int(len(P)), "entries_shown": int(shown[[e for e in cands]].sum()),
                        "never_shown": never, "free_top_band": free_top, "free_bottom_band": free_bot,
                        "swap_top": top, "swap_bottom": bot,
                        "hud_top": v9hud.group_fit(weight["top"], pal, {0: top}) if top else None,
                        "hud_bot": v9hud.group_fit(weight["bot"], pal, {0: bot}) if bot else None}
        progress(f"hud: {d} done")
    with open(OUT / "hud.json", "w") as f:
        json.dump(res, f, indent=1)
    print("HUD colours (5 bits):", res["hud_colours5"])
    for d, R in res["designs"].items():
        for gname, r in R.items():
            ht, hb = r["hud_top"] or {}, r["hud_bot"] or {}
            print(f"{d:5s} {gname:10s} shown {r['entries_shown']:2d} never {len(r['never_shown']):2d} free top {len(r['free_top_band']):2d} "
                  f"bot {len(r['free_bottom_band']):2d} | swaps top {len(r['swap_top']):2d} bot {len(r['swap_bottom']):2d} | "
                  f"HUD top dE {ht.get('mean_dE')} max {ht.get('max_dE')} merged {len(ht.get('merged', []))} | "
                  f"bot dE {hb.get('mean_dE')} max {hb.get('max_dE')} merged {len(hb.get('merged', []))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
