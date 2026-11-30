#!/usr/bin/env python3
"""Map 1's HUD on the V9990 (K3b, 2026-11-30): `make v9map1`.

    v9hud.py SET CAPTURE LAYERS.npz OUTDIR

- What: the arcade's HUD as it prints it on its 8 x 8 text layer (tools/msxhud.py: the characters from ep23/ep22,
  colour = the text layer's palette word >> 12, pen 0 transparent), from the text RAM MAME's capture dumps (every 20
  ticks: tools/v9k/mamev9k.lua): the top group (text rows 2-5: 1UP and the score, HI, TIME, the RoboCop icon and its
  text) and the bottom group (rows 29-30: POWER and ENEMY with their bars). Row r is on the arcade's visible lines
  8(r - 1) to 8(r - 1) + 7, column c on x 8c.
- Where: the window layout's lines (tools/v9k/v9conv.py WINDOWS): the top group from V9990 line HUD_TOP, the bottom
  group from HUD_BOT, x as in the arcade.
- How: as V9990 sprites, 16 x 16 cells of 2 x 2 characters. Each group's rows are paired (2-3, 4-5; 29-30) and each
  pair's occupied 8-pixel columns are covered left to right, a cell starting at the first column not yet covered: the
  fewest sprites a line. Cells are deduplicated over the run.
- Colours: the HUD's own, by raster palette swaps (docs/V9990_PLAN.md, K3b). Banks 0 and 1 are the layers' alone (no
  play sprite uses them: tools/v9k/v9sprites.py SPRITE_BANKS), and map 1's layers never scroll vertically, so which
  of their entries the window shows on a line is fixed: tools/v9k/v9layers.py lists the entries no pixel shows on the
  top band (the top group's 32 lines and SWAP_MARGIN after) or on the bottom band (SWAP_MARGIN before the bottom
  group to the last line), each set one run at the bank's end. The HUD's colours go into those entries: written in
  the vertical blank for the top band, put back by a line interrupt after it, and written again by a line interrupt
  before the bottom band (put back in the next blank). No other pixel shows those entries on those lines, so neither
  the HUD's colours nor a half-written entry can show anywhere else. Each cell takes one bank (a sprite has one).
  The colours are the arcade's snapped to 5 bits when they fit, else fitted by tools/v9k/v9conv.py's rule.
Writes OUTDIR/hud.npz (cells, banks, per-dump sprite lists, the swaps) and hud.json (the figures).
"""
import itertools
import json
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v9conv as V  # noqa: E402
from msxhud import char_ROM, char_pens  # noqa: E402

US_BYTE = 1.94          # K0: an R800 OUT to P#1, us a byte (OTIR)
US_LINE = 2736 / 42.95454e6 * 1e6   # openMSX V9990DisplayTiming: 2736 UC ticks a line (63.69 us)
US_ENTRY = 12.0         # I: the interrupt's entry through the BIOS's 0038h and H.KEYI, and the run's set-up


def arcade_pens(rom, code):
    """A text character's pens as the arcade colours them. tools/msxhud.py's char_pens reads the four planes in
    order; MAME's dec0 charlayout takes them as quarters 0, 2, 1, 3 (K3b: with bits 1 and 2 swapped, 5,818 HUD pixels of
    three snapshots match MAME's colours exactly, against 53 % as read). The MSX2 edition used the shapes only."""
    p = np.array(char_pens(rom, code))
    return (p & 9) | ((p & 4) >> 1) | ((p & 2) << 1)


def hud_picture(rom, words, pal, rows):
    """The text rows' pixels: (8 * len(rows), 256) colour numbers into the palette (-1 transparent)."""
    out = np.full((8 * len(rows), 256), -1, np.int64)
    for i, r in enumerate(rows):
        for c in range(32):
            w = words[r * 32 + c]
            pens = arcade_pens(rom, w & 0xFFF)
            out[8 * i:8 * i + 8, 8 * c:8 * c + 8] = np.where(pens > 0, (w >> 12) * 16 + pens, -1)
    return out


def cover(pic):
    """The 16 x 16 cells over a group's picture (rows paired): [(x, y, (16, 16) colour numbers)]."""
    cells = []
    for y in range(0, pic.shape[0], 16):
        band = pic[y:y + 16]
        if band.shape[0] < 16:
            band = np.concatenate([band, np.full((16 - band.shape[0], 256), -1)])
        occ = [(band[:, 8 * c:8 * c + 8] >= 0).any() for c in range(32)]
        c = 0
        while c < 32:
            if occ[c]:
                cell = np.full((16, 16), -1, np.int64)
                w = band[:, 8 * c:min(256, 8 * c + 16)]
                cell[:, :w.shape[1]] = w
                cells.append((8 * c, y, cell))
                c += 2
            else:
                c += 1
    return cells


def assign(cells, free, k):
    """The HUD's k colours (numbers 0..k-1) into the banks' free entries: each colour to one bank. A cell whose colours
    fall in two banks becomes two sprites (one a bank) at its place, so the split is chosen for the fewest such cells
    (counted over every dump). Returns {colour: bank} or None when the colours outnumber the free entries."""
    banks = sorted(free, key=lambda b: -len(free[b]))
    big = banks[0]
    small = banks[1] if len(banks) > 1 else None
    if k > sum(len(v) for v in free.values()):
        return None
    sets = [frozenset(int(v) for v in np.unique(c[c >= 0])) for c in cells]
    best = None
    lo = max(0, k - len(free[big]))
    hi = min(k, len(free[small])) if small is not None else 0
    for n in range(lo, hi + 1):
        for s in itertools.combinations(range(k), n):
            s = set(s)
            split = sum(1 for st in sets if st & s and st - s)
            if best is None or split < best[0]:
                best = (split, s)
    return {c: (small if c in best[1] else big) for c in range(k)}


def main(argv):
    if len(argv) != 5:
        sys.exit(__doc__)
    zip_path, cap, layers, out = argv[1], Path(argv[2]), np.load(argv[3], allow_pickle=True), Path(argv[4])
    out.mkdir(parents=True, exist_ok=True)
    rom = char_ROM(zip_path)
    pal = V.load_palette(cap)
    banks = {0: layers["bank0"].copy(), 1: layers["bank1"].copy()}
    free = {"top": {1: list(layers["free_top"][0]), 0: list(layers["free_top"][1])},
            "bot": {1: list(layers["free_bot"][0]), 0: list(layers["free_bot"][1])}}
    dumps = sorted(int(f.stem[-5:]) for f in cap.glob("v9k_text_*.bin") if int(f.stem[-5:]) >= 40)
    groups = {"top": (V.HUD_TOP_ROWS, V.HUD_TOP), "bot": (V.HUD_BOT_ROWS, V.HUD_BOT)}
    per = {g: {} for g in groups}
    weight = {g: {} for g in groups}
    for t in dumps:
        words = struct.unpack(">4096H", (cap / f"v9k_text_{t:05d}.bin").read_bytes())
        for g, (rows, _) in groups.items():
            pic = hud_picture(rom, words, pal, rows)
            per[g][t] = cover(pic)
            for v, n in zip(*np.unique(pic[pic >= 0], return_counts=True)):
                weight[g][int(v)] = weight[g].get(int(v), 0) + int(n)
    info = {"window": V.WIN, "hud_top_line": V.HUD_TOP, "hud_bot_line": V.HUD_BOT, "dumps": len(dumps), "groups": {}}
    cell_ids, cells, cell_bank, swaps = {}, [], [], {}
    banks = {0: layers["bank0"], 1: layers["bank1"]}
    sprites = {t: [] for t in dumps}
    for g, (rows, y0) in groups.items():
        allc = [c for t in dumps for (_, _, c) in per[g][t]]
        cols = sorted(weight[g])
        rgb8 = {v: pal[v].astype(np.int64) for v in cols}
        uniq5 = {}
        for v in cols:
            uniq5.setdefault(tuple(int(x) for x in V.to5(rgb8[v])), []).append(v)
        fr = {b: e for b, e in free[g].items() if e}
        src = np.array([rgb8[v] for v in cols])
        w = np.array([weight[g][v] for v in cols], np.float64)
        five = sorted({tuple(int(x) for x in V.to5(rgb8[v])) for v in cols})
        num = {v: five.index(tuple(int(x) for x in V.to5(rgb8[v]))) for v in cols}
        merged = []
        while len(five) > sum(len(e) for e in fr.values()):
            # more colours than free entries: the nearest two (CIE76 as shown) become the heavier one, so the worst
            # colour moves the least (a weighted fit let a rare colour go 17 away)
            lab5 = V.lab(V.shown(np.array(five)))
            dd = np.sqrt(((lab5[:, None] - lab5[None]) ** 2).sum(-1)) + np.eye(len(five)) * 1e9
            i, j = np.unravel_index(np.argmin(dd), dd.shape)
            wt = [sum(weight[g][v] for v in cols if num[v] == q) for q in range(len(five))]
            keep, drop = (i, j) if wt[i] >= wt[j] else (j, i)
            merged.append((five[drop], five[keep], round(float(dd[i, j]), 1)))
            num = {v: (keep if q == drop else q) for v, q in num.items()}
            used5 = sorted(set(num.values()))
            five = [five[q] for q in used5]
            num = {v: used5.index(q) for v, q in num.items()}
        allc = [np.where(c >= 0, np.vectorize(lambda v: num.get(int(v), -1))(c), -1) for t in dumps for (_, _, c) in per[g][t]]
        bank_of = assign(allc, fr, len(five))
        entry = {}
        for b in fr:
            mine = [i for i in range(len(five)) if bank_of[i] == b]
            ents = fr[b][len(fr[b]) - len(mine):]              # the run's last entries
            for i, e in zip(mine, ents):
                entry[i] = (b, e)
            if mine:
                swaps.setdefault(g, []).append((b, ents[0], [five[i] for i in mine],
                                                [tuple(int(x) for x in banks[b][e]) for e in ents]))
        shown = {v: five[num[v]] for v in cols}
        src = np.array([rgb8[v] for v in cols])
        figs = V.figures(src, w, np.array([shown[v] for v in cols]))
        nspr = {}
        for t in dumps:
            for x, y, c in per[g][t]:
                cn = np.where(c >= 0, np.vectorize(lambda v: num.get(int(v), -1))(c), -1)
                for b in sorted({entry[int(i)][0] for i in np.unique(cn[cn >= 0])}):
                    img = np.zeros((16, 16), np.uint8)
                    for i in np.unique(cn[cn >= 0]):
                        if entry[int(i)][0] == b:
                            img[cn == i] = entry[int(i)][1]
                    key = (b, img.tobytes())
                    if key not in cell_ids:
                        cell_ids[key] = len(cells)
                        cells.append(img)
                        cell_bank.append(b)
                    sprites[t].append((cell_ids[key], x, y0 + y, b))
                    nspr.setdefault(t, []).append(y)
        lines = np.zeros(16 * ((len(rows) + 1) // 2), np.int64)
        worst = 0
        for t in dumps:
            cnt = np.zeros_like(lines)
            for y in nspr.get(t, []):
                cnt[y:y + 16] += 1
            lines = np.maximum(lines, cnt)
            worst = max(worst, int(cnt.max()))
        info["groups"][g] = {"rows": list(rows), "first_line": y0, "colours8": len(cols), "colours5": len(uniq5),
                             "free_entries": {int(b): [int(e) for e in v] for b, v in fr.items()},
                             "banks_used": {int(b): sum(1 for i in bank_of if bank_of[i] == b) for b in fr},
                             "merged": merged, "split_cells": sum(1 for c in allc if len({bank_of[int(i)] for i in np.unique(c[c >= 0])}) > 1),
                             "figures": figs, "sprites_a_line_max": worst,
                             "sprites_a_line": [int(v) for v in lines]}
    # the swaps: (bank, first entry, [5-bit colours]) runs. The blank: the bottom band's entries back (the layers'
    # colours), then the top band's HUD colours over them; mid: the top's back; low: the bottom's HUD colours.
    def runs(lst, hud):
        return [(b, e0, [list(c) for c in (h if hud else p)]) for b, e0, h, p in lst]
    sw = {"blank": runs(swaps.get("bot", []), False) + runs(swaps.get("top", []), True),
          "mid": runs(swaps.get("top", []), False), "low": runs(swaps.get("bot", []), True)}
    t_us = {k: round(sum(3 * len(c) for _, _, c in v) * US_BYTE + US_ENTRY + 4 * len(v) * US_BYTE, 1) for k, v in sw.items()}
    il_mid = V.HUD_TOP + 32
    span = {k: round(t_us[k] / US_LINE, 2) for k in t_us}
    il_low = V.HUD_BOT - V.SWAP_MARGIN     # K3b's run: the write ends about 2.9 lines after its interrupt
    info["swaps"] = {k: {"runs": [(b, e0, len(c)) for b, e0, c in v], "bytes": sum(3 * len(c) for _, _, c in v),
                         "us": t_us[k], "lines": span[k]} for k, v in sw.items()}
    info["line_interrupts"] = {"mid": il_mid, "low": il_low,
                               "mid_spans_lines": [il_mid, il_mid + int(np.ceil(span["mid"]))],
                               "low_spans_lines": [il_low, il_low + int(np.ceil(span["low"]))]}
    info["cells"] = len(cells)
    info["bytes_cells"] = 128 * len(cells)
    np.savez_compressed(out / "hud.npz", cells=np.array(cells, np.uint8), cell_bank=np.array(cell_bank),
                        dumps=np.array(dumps), il=np.array([il_mid, il_low]),
                        sprites=np.array([np.array(sprites[t], np.int64).reshape(-1, 4) for t in dumps], dtype=object),
                        swaps=np.array([json.dumps(sw)]))
    with open(out / "hud.json", "w") as fh:
        json.dump(info, fh, indent=1, default=int)
    for g, d in info["groups"].items():
        print(f"v9hud: {g}: {d['colours8']} colours ({d['colours5']} at 5 bits), banks {d['banks_used']} of free "
              f"{ {b: len(v) for b, v in d['free_entries'].items()} }, merged {d['merged']}, mean dE {d['figures']['mean_dE']}, "
              f"max {d['figures']['max_dE']}; sprites a line max {d['sprites_a_line_max']}")
    print(f"v9hud: {len(cells)} cells; swaps {info['swaps']}; line interrupts {info['line_interrupts']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
