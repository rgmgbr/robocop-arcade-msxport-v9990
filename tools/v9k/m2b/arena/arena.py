#!/usr/bin/env python3
"""Step m2b, part "arena" (2026-12-12): the van's arena (map 2's stretch F, the camera fixed at (1280, 512) from the
boss point T) under the layer designs L1-L4, with each way of drawing the van, measured against MAME runs m2n and m2q
tick by tick.

    V9K_MAP=2 python3 -I tools/v9k/m2b/arena/arena.py check OUT.json     the arcade's composite from MAME's lists (the
                                                                          list order as the depth) against MAME's snapshots
    V9K_MAP=2 python3 -I tools/v9k/m2b/arena/arena.py measure OUT.json   per way: the lines over 16, the pixels at a
                                                                          wrong depth, the masks, the canvas's work

Run from the clone's root. Inputs (read only): build/v9k/mame2/m2n and m2q (MAME runs), build/v9k/map2/layers.npz.

The arcade's depth comes from the list order itself (V, this file's `check`: the composite of the front and the
entries in list order, a later entry over an earlier one, equals MAME's snapshots): the arcade writes its lists 1, 2,
3, 5, RoboCop, the projectiles, his shots and list 4, each in slot order (arcade.md a.3), so an entry listed before the
van's body is behind it, an entry after it in front.

The entries' roles (V: the codes and palettes of the arena's lists, survey.py in the part's scratch):
- the van's body and wheels: codes 300h-32Bh and 338h-33Fh in palettes 1 (body), 2 (wheels) or 15 (the hit flash), and
  340h (the body's piece at dx 144, beside the door, palette 1 or 15: on screen once the van comes left of x 112);
- the door: codes 32Ch (closed, 16 x 64, from S), 330h and 334h (open, 32 x 64, from S + 8), palette 1, in list 1;
- the props: palettes 13 (the rubble $0B) and 14 (the railings $0A), list 4;
- list 4's others: the explosions $0E, palette 4, codes 100h-12Fh (the HELP bubble never shows in the arena);
- "back": every other entry listed before the van's body (lists 1 and 2, and list 3's slots below the van's);
- "front": every other entry listed after it (list 3's window gunman, his flash, the smoke, the riders, list 5,
  RoboCop, the projectiles, his shots).

The ways (the brief's section 3b; V9990 facts from [AM], Yamaha's V9990 Application Manual, through the step's
datasheet part):
- WB (Way B, L1): the scenery and, drawn over it as a canvas, the door and the van in layer B; the props in layer A;
  every other entry a sprite behind A (bit 5) but list 4's explosions (in front); the back entries masked: their pixels
  under a later B-drawn pixel cleared (a copy of their patterns). WB_edge: the same picture with edge sprites (the
  van's own pixels as sprites in front of each back cell that meets the van) instead of the masks.
- WB4 (Way B, L4): as WB, but a sprite cell is in front of A unless its 16 x 16 box meets a prop cell's box.
- WA (Way A, props as sprites; L1/L4 in the arena, and L2, L3): the van alone in layer A; the scenery and the door in
  layer B; every other entry a sprite, the back ones behind A (bit 5), the others in front.
- WAb (Way A, the props drawn into B behind the boots: fallback C's look in the arena).
- WA2 (Way A', L1/L4 keeping the props in A): the van and the props together in layer A, the door in B; the back
  entries behind A; a front cell behind A only if its box meets a prop cell's box (L4's rule), else in front;
  list 4's explosions in front.
- WR (Way R, R#27): the van alone in layer B, made the front layer from window line 64 down by R#27's bottom band
  ([AM] p. 85: R#27 bits 3-2 = 01); the scenery and the door in layer A (the front layer above line 64, where the van
  never is: V, its lines are window lines 105-192); the props as sprites; a back entry behind the front layer (bit 5)
  only when its cell's top is in the band, every other sprite in front. Its picture is WA's with the layers swapped.
The composite follows openMSX's P1 model (tools/v9990screen.py p1_sprites, the [AM] p. 32 rule): at a pixel the first
sprite in the table (the arcade's frontmost) with a dot claims it; a front sprite shows over both layers, a bit-5 one
only where layer A is transparent; else layer A, else layer B, else the backdrop.
"""
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "base"), str(HERE.parents[1]), str(HERE.parents[2])]
os.environ.setdefault("V9K_MAP", "2")
import m2bapi as A  # noqa: E402
from robocop_frames import sprite_cells  # noqa: E402

V = A.V
RUNS = {"m2n": (1194, 2355), "m2q": (967, 1117)}      # stretch F (API.md: the arena from T)
KEY = {"m2n": {"T": 1194, "van": 1257, "D": 1644, "S": 1724, "C": 2082}, "m2q": {"T": 967, "van": 1030}}
ROW0, ROW1 = V.WIN_TOP - V.VIS0, 240                   # window A on MAME's picture: rows 28-239 (raster 36-247)
CAM = (1280, 512)
WAYS = ("WB", "WB4", "WA", "WAb", "WA2", "WR")
R27_LINE = 64                                          # R#27's bottom band from window line 64 ([AM] p. 85)
_CELLS = None


def cells_rom():
    global _CELLS
    if _CELLS is None:
        _CELLS = sprite_cells(A.SET)
    return _CELLS


# --- the entries' roles
def role_of(w0, w2, codes):
    p, c = w2 >> 12, codes[0] & 0x1FFF
    if p in (13, 14):
        return "prop"
    if p in (1, 15) and c in (0x32C, 0x330, 0x334):
        return "door"
    if (p in (1, 2, 15) and (0x300 <= c <= 0x32B or 0x338 <= c <= 0x33F)) or (p in (1, 15) and c == 0x340):
        return "van"
    if p == 4 and 0x100 <= c <= 0x12F:
        return "fx4"
    return "spr"


def tick_cells(ents):
    """[(entry, role, pal, pens 16 x 16, x, y)] in draw order (raster x, y of the cell's top left), the roles with
    "spr" split into "back" (listed before the van's body) and "front"; and the index of the van's first entry."""
    roles = [role_of(*e) for e in ents]
    vi = [i for i, r in enumerate(roles) if r == "van"]
    v0 = vi[0] if vi else None
    out = []
    rom = cells_rom()
    for i, e in enumerate(ents):
        r = roles[i]
        if r == "spr":
            r = "back" if v0 is not None and i < v0 else "front"
        for code, pal, fx, fy, x, y in V.cells_of([e]):
            out.append((i, r, pal, V.cell_pens(rom, code, fx, fy), x, y))
    return out, v0


def paint(lab, cells, ids, keep=None):
    """Later cells over earlier ones: lab[row, col] = id where the cell is opaque (keep: a per-cell 16 x 16 mask)."""
    for k, (cell, i) in enumerate(zip(cells, ids)):
        pens, x, y = cell[3], cell[4], cell[5]
        r0, c0 = y - V.VIS0, x
        a0, a1, b0, b1 = max(0, r0), min(240, r0 + 16), max(0, c0), min(256, c0 + 16)
        if a0 >= a1 or b0 >= b1:
            continue
        m = pens[a0 - r0:a1 - r0, b0 - c0:b1 - c0] != 0
        if keep is not None and keep[k] is not None:
            m = m & keep[k][a0 - r0:a1 - r0, b0 - c0:b1 - c0]
        lab[a0:a1, b0:b1][m] = i
    return lab


def paint_rgb(pic, cells, pal, colour=None):
    """The cells over pic (240 x 256 x 3) in the arcade's colours (palette RAM 256 + 16 x palette + pen), or
    colour(cell, pens) -> (16, 16, 3) for another colouring; later cells over earlier ones."""
    for c in cells:
        pens, x, y = c[3], c[4], c[5]
        r0, c0 = y - V.VIS0, x
        a0, a1, b0, b1 = max(0, r0), min(240, r0 + 16), max(0, c0), min(256, c0 + 16)
        if a0 >= a1 or b0 >= b1:
            continue
        sub = pens[a0 - r0:a1 - r0, b0 - c0:b1 - c0]
        col = pal[256 + 16 * c[2] + pens.astype(np.int64)] if colour is None else colour(c, pens)
        m = sub != 0
        pic[a0:a1, b0:b1][m] = col[a0 - r0:a1 - r0, b0 - c0:b1 - c0][m]
    return pic


def cell_mask(cell):
    """The cell's opaque pixels on MAME's picture (240 x 256 bool)."""
    m = np.zeros((240, 256), bool)
    paint_ids = np.full((240, 256), -1, np.int32)
    paint(paint_ids, [cell], [0])
    m[paint_ids == 0] = True
    return m


def boxes_meet(c, props):
    x, y = c[4], c[5]
    return any(x < p[4] + 16 and p[4] < x + 16 and y < p[5] + 16 and p[5] < y + 16 for p in props)


def arcade_label(cells):
    return paint(np.full((240, 256), -1, np.int32), cells, [c[0] for c in cells])


def compose(cells, way):
    """The port's picture under a way, as each pixel's source: the entry's index, or -1 (the scenery or backdrop).
    Also the sprite cells (with their per-cell masks) and the masked back cells' count."""
    props = [c for c in cells if c[1] == "prop"]
    if way in ("WB", "WB4"):
        la = [c for c in cells if c[1] == "prop"]
        lb = [c for c in cells if c[1] in ("door", "van")]
    elif way in ("WA", "WR"):
        la = [c for c in cells if c[1] == "van"]       # WR: the van, in B, is the front layer in R#27's band
        lb = [c for c in cells if c[1] == "door"]
        if way == "WR":
            assert all(c[5] - V.WIN_TOP >= R27_LINE for c in la), "the van above R#27's band"

    elif way == "WAb":
        la = [c for c in cells if c[1] == "van"]
        lb = [c for c in cells if c[1] in ("door", "prop")]
    elif way == "WA2":
        la = [c for c in cells if c[1] in ("van", "prop")]
        lb = [c for c in cells if c[1] == "door"]
    else:
        raise ValueError(way)
    in_layer = {id(c) for c in la + lb}
    spr = [c for c in cells if id(c) not in in_layer]
    front = []
    for c in spr:
        if way == "WB":
            front.append(c[1] == "fx4")
        elif way == "WB4":
            front.append(c[1] == "fx4" or not boxes_meet(c, props))
        elif way in ("WA", "WAb"):
            front.append(c[1] != "back")
        elif way == "WR":
            front.append(c[1] != "back" or c[5] - V.WIN_TOP < R27_LINE)
        else:  # WA2
            front.append(c[1] == "fx4" or (c[1] != "back" and not boxes_meet(c, props)))
    keep = [None] * len(spr)
    masked = 0
    if way in ("WB", "WB4") and lb:
        # a back cell's pixels under a later B-drawn pixel are cleared (the mask); thresholds by the entry's index
        cache = {}
        for k, c in enumerate(spr):
            if c[1] != "back":
                continue
            later = tuple(id(b) for b in lb if b[0] > c[0])
            if not later:
                continue
            if later not in cache:
                m = np.full((240, 256), -1, np.int32)
                paint(m, [b for b in lb if b[0] > c[0]], [0] * len(later))
                cache[later] = m >= 0
            under = cache[later]
            r0, c0 = c[5] - V.VIS0, c[4]
            sub = np.zeros((16, 16), bool)
            a0, a1, b0, b1 = max(0, r0), min(240, r0 + 16), max(0, c0), min(256, c0 + 16)
            if a0 < a1 and b0 < b1:
                sub[a0 - r0:a1 - r0, b0 - c0:b1 - c0] = under[a0:a1, b0:b1]
            hit = sub & (c[3] != 0)
            if hit.any():
                masked += 1
                keep[k] = ~sub
    LA = paint(np.full((240, 256), -1, np.int32), la, [c[0] for c in la])
    LB = paint(np.full((240, 256), -1, np.int32), lb, [c[0] for c in lb])
    S = paint(np.full((240, 256), -1, np.int32), spr, list(range(len(spr))), keep)
    sent = np.array([c[0] for c in spr] + [-1], np.int32)
    sfront = np.array(front + [False], bool)
    se, sf = sent[S], sfront[S]
    out = np.where((S >= 0) & sf, se, np.where(LA >= 0, LA, np.where(S >= 0, se, LB)))
    return out, spr, keep, masked


# --- the lines over 16 (as the V9990 counts a sprite: every cell on its 16 lines; "pix": its opaque lines only)
def line_counts(cells):
    n_cell = np.zeros(240, np.int32)
    n_pix = np.zeros(240, np.int32)
    for c in cells:
        pens, x, y = c[3], c[4], c[5]
        if x < -15 or x > 255:
            continue
        r0 = y - V.VIS0
        b0, b1 = max(0, -x), min(16, 256 - x)
        rows = (pens[:, b0:b1] != 0).any(1)
        for r in range(16):
            rr = r0 + r
            if 0 <= rr < 240:
                n_cell[rr] += 1
                n_pix[rr] += int(rows[r])
    return n_cell[ROW0:ROW1], n_pix[ROW0:ROW1]


def edge_cells(cells, spr, keep):
    """Way B's edge sprites: one 16 x 16 sprite of the van's pixels in front of each back cell that meets the van."""
    return [c for c, k in zip(spr, keep) if k is not None]


def lines_summary(per_tick):
    """per_tick: [(tick, n_cell (212,), n_pix (212,))]."""
    out = {}
    for kind, j in (("cells", 1), ("pix", 2)):
        rows = [r[j] for r in per_tick]
        ticks_over = [i for i, a in enumerate(rows) if (a > 16).any()]
        lines = [int((a > 16).sum()) for a in rows if (a > 16).any()]
        hist = Counter()
        for a in rows:
            for L in np.nonzero(a > 16)[0]:
                hist[int(L)] += 1
        win_lines = sorted(hist)
        out[kind] = {"ticks": len(rows), "ticks_over16": len(ticks_over),
                     "pct_over16": round(100 * len(ticks_over) / max(1, len(rows)), 1),
                     "most": int(max(int(a.max()) for a in rows)) if rows else 0,
                     "lines_over_mean": round(float(np.mean(lines)), 1) if lines else 0.0,
                     "lines_over_max": max(lines) if lines else 0,
                     "window_lines_over16": [win_lines[0], win_lines[-1]] if win_lines else None,
                     "most_17plus_line": max(hist, key=hist.get) if hist else None}
    return out


def van_state(cells):
    """(body left x, wheel codes, flash, body piece 340h shown, door code) of the van on this tick (None: no van)."""
    v = [c for c in cells if c[1] == "van"]
    if not v:
        return None
    xs = [c[4] for c in v]
    flash = any(c[2] == 15 for c in v)
    return min(xs), max(xs) + 16, flash


def main_check(out):
    """The arcade's composite from the lists in order, against every snapshot of the arena (m2bcheck.py's masks of the
    text layer)."""
    import struct
    from PIL import Image
    from msxhud import char_ROM
    from v9hud import hud_picture
    world = A.load_world()
    rom = char_ROM(A.SET)
    rep = {}
    for run, (t0, t1) in RUNS.items():
        cap = A.CAPS[run]
        pal = A.palette(cap)
        tk = V.read_ticks(cap)
        texts = {int(f.stem[-5:]): hud_picture(rom, struct.unpack(">4096H", f.read_bytes()), pal, range(1, 31)) >= 0
                 for f in sorted(cap.glob("v9k_text_*.bin"))}
        rows = []
        for t in range(t0, t1 + 1):
            p = cap / "snap" / f"t{t:05d}.png"
            if not p.exists():
                continue
            snap = np.asarray(Image.open(p).convert("RGB"))
            tmask = np.zeros((240, 256), bool)
            for u in (t - 20, t, t + 20):
                if u in texts:
                    tmask |= texts[u]
            best = None
            for u in (t - 1, t, t + 1):
                if u not in tk:
                    continue
                cx, cy, ents0 = tk[u]
                for drop in (False, True):     # the flash bit (w2 & 800h): MAME draws such an entry every other frame
                    ents = [e for e in ents0 if not (drop and e[1] & 0x800)]
                    if drop and len(ents) == len(ents0):
                        continue
                    cells, _ = tick_cells(ents)
                    lab = arcade_label(cells)
                    pic = A.mame_picture(world, cx, cy).copy()
                    paint_rgb(pic, cells, pal)
                    bad = (pic != snap).any(-1) & ~tmask
                    n = int(bad[ROW0:].sum())
                    if best is None or n < best[0]:
                        best = (n, u - t, int(bad.sum()), int((lab >= 0)[ROW0:].sum()), drop)
            rows.append({"tick": t, "window_mismatch": best[0], "list_offset": best[1], "all_rows_mismatch": best[2],
                         "sprite_pixels_window": best[3], "flash_bit_entries_hidden": best[4]})
        rep[run] = {"snapshots": len(rows), "exact_in_window": sum(1 for r in rows if r["window_mismatch"] == 0),
                    "offsets": dict(Counter(r["list_offset"] for r in rows)),
                    "flash_hidden": [r["tick"] for r in rows if r["flash_bit_entries_hidden"]],
                    "sprite_pixels_compared": sum(r["sprite_pixels_window"] for r in rows), "rows": rows}
        print(run, rep[run]["snapshots"], "snapshots;", rep[run]["exact_in_window"], "exact in window A;",
              "list offsets", rep[run]["offsets"], "; flash-bit entries hidden at", rep[run]["flash_hidden"],
              "; sprite pixels compared", rep[run]["sprite_pixels_compared"], "; mismatching:",
              [(r["tick"], r["window_mismatch"]) for r in rows if r["window_mismatch"]])
    json.dump(rep, open(out, "w"), indent=1)


def main_measure(out):
    world = A.load_world()
    rep = {}
    for run, (t0, t1) in RUNS.items():
        tk = V.read_ticks(A.CAPS[run])
        lines = defaultdict(list)
        wrong = defaultdict(list)
        wrong_kind = defaultdict(Counter)
        masked_cells = []
        edge_n = []
        states = []
        l4_scenery_hits = []
        for t in range(t0, t1 + 1):
            cx, cy, ents = tk[t]
            assert (cx, cy) == CAM, (run, t, cx, cy)
            cells, v0 = tick_cells(ents)
            arc = arcade_label(cells)
            roles = {c[0]: c[1] for c in cells}
            lines["arcade"].append((t,) + line_counts(cells))
            for way in WAYS:
                lab, spr, keep, masked = compose(cells, way)
                d = (lab != arc)[ROW0:ROW1]
                n = int(d.sum())
                wrong[way].append(n)
                if n:
                    a_src = arc[ROW0:ROW1][d]
                    p_src = lab[ROW0:ROW1][d]
                    for a_, p_ in zip(a_src.tolist(), p_src.tolist()):
                        wrong_kind[way][(roles.get(a_, "scenery"), roles.get(p_, "scenery"))] += 1
                if way == "WB":
                    masked_cells.append(masked)
                    edges = edge_cells(cells, spr, keep)
                    edge_n.append(len(edges))
                    lines["WB"].append((t,) + line_counts(spr))
                    lines["WB_edge"].append((t,) + line_counts(spr + edges))
                elif way in ("WA", "WR"):
                    lines[way].append((t,) + line_counts(spr))
                elif way == "WAb":
                    lines["WAb"].append((t,) + line_counts(spr))
                elif way == "WA2":
                    lines["WA2"].append((t,) + line_counts(spr))
            states.append((t, van_state(cells)))
        r = {"ticks": [t0, t1], "lines": {k: lines_summary(v) for k, v in lines.items()}}
        r["wrong_depth"] = {}
        for way in WAYS:
            w = wrong[way]
            r["wrong_depth"][way] = {"ticks_with_any": int(sum(1 for n in w if n)), "pixels_total": int(sum(w)),
                                     "max_in_a_tick": int(max(w)),
                                     "by_kind": {f"{a}->{b}": n for (a, b), n in wrong_kind[way].most_common()}}
        r["masks"] = {"ticks_with_masked_cells": int(sum(1 for m in masked_cells if m)),
                      "masked_cells_total": int(sum(masked_cells)), "masked_cells_max": int(max(masked_cells)),
                      "edge_cells_max": int(max(edge_n))}
        r["van_states"] = [(t, s) for t, s in states]
        rep[run] = r
        print(run, json.dumps({k: v for k, v in r.items() if k != "van_states"}, indent=None)[:3000])
    json.dump(rep, open(out, "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "check":
        main_check(sys.argv[2])
    elif cmd == "measure":
        main_measure(sys.argv[2])
    else:
        sys.exit(__doc__)
