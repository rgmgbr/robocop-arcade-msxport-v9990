#!/usr/bin/env python3
"""Step m2b, part "arena" (2026-12-12): previews of the van's arena under the two ways that keep the arcade's order,
beside MAME, and a check of this composite against tools/v9990screen.py's P1 model (openMSX 22's V9990P1Converter).

    V9K_MAP=2 python3 -I tools/v9k/m2b/arena/arena_prev.py OUTDIR REPORT.json

Run from the clone's root. Inputs (read only): build/v9k/mame2/m2n (MAME's lists and snapshots), build/v9k/map2.

The ways (tools/v9k/m2b/arena/arena.py):
- Way B (L1; L4 with the arena's scenery left in B): layer B = the arena's scenery with the door and the van drawn over
  it (bank 0: black, 8 scenery entries and 7 entries of the van's own, which the hit flash rewrites; the door uses any
  entry, it shows only after the last flash); layer A = the rubble (a bank of its own 15 here); every other entry a
  sprite behind A (bit 5) but an explosion that no later-listed rubble cell meets (in front); a back sprite's pixels
  under a later-listed van or door pixel cleared (the mask: arena_more.compose_wb_fx).
- Way A (L1/L4 with the props as sprites in the arena; L2; L3): layer A = the van alone (its 15 codes, which the flash
  rewrites); layer B = the scenery and the door (bank 0: black and 15, fitted with the door's pixels weighted 10 times,
  which keeps the door within K3b's guards); the rubble as sprites in bank 0's colours (SC = 0), first in the table;
  the entries listed before the van's body behind A (bit 5), the others in front (arena.compose "WA").
- Way R (arena.compose "WR"): Way A's picture with the layers swapped, the van in B made the front layer from window
  line 64 down by R#27 = 04h; it has no panel of its own (its picture is Way A's), only the P1 model's check.
The other sprites keep the arcade's colours (their banks are another step's), so the pictures judge the depth and the
layers' colours. All 16 a line are drawn (each preview's line counts are in the report: the gate's job is to keep a
line within 16). The colour rule: tools/v9k/v9conv.py's nearest (CIELAB, the hue weighted, K3b's lightness guard).
"""
import json
import os
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "base"), str(HERE.parents[1]), str(HERE.parents[2])]
os.environ.setdefault("V9K_MAP", "2")
import arena as R  # noqa: E402
import arena_cost as C  # noqa: E402
from arena_more import compose_wb_fx  # noqa: E402

A, V = R.A, R.V
CAP = A.CAPS["m2n"]
TITLES = {"B": "Way B: the van drawn into layer B (L1; L4)",
          "A": "Way A: the van alone in layer A (L1/L4 props as sprites; L2; L3); also Way R's picture"}


# --- the banks (arena_cost.py's fits, with the exclusive van entries kept apart and the door weighted)
def u8(c):
    return tuple(int(v) for v in c)


def banks(world, pal):
    pictures = {}
    for run, (t0, t1) in R.RUNS.items():
        tk = V.read_ticks(A.CAPS[run])
        for t in range(t0, t1 + 1):
            cells, _ = R.tick_cells(tk[t][2])
            s = C.van_parts(cells)
            if s is not None and s["key"][:-1] not in pictures:
                pictures[s["key"][:-1]] = (run, t, s)
    door, normal, pairs = Counter(), Counter(), Counter()
    for key, (run, t, s) in sorted(pictures.items(), key=lambda kv: kv[1][1]):
        for c in s["door"]:
            for pen in c[3][c[3] != 0].ravel():
                door[u8(pal[256 + 16 + int(pen)])] += 1
    for key, (run, t, s) in pictures.items():
        if s["flash"]:
            continue
        for c in s["van"]:
            for pen in c[3][c[3] != 0].ravel():
                n8, f8 = u8(pal[256 + 16 * c[2] + int(pen)]), u8(pal[256 + 240 + int(pen)])
                normal[n8] += 1
                pairs[(n8, f8)] += 1
    vn = np.array(list(normal), np.uint8)
    vw = np.array(list(normal.values()), np.float64)
    pk = list(pairs)
    pn = np.array([p[0] for p in pk], np.uint8)
    pf = np.array([p[1] for p in pk], np.uint8)
    pw = np.array([pairs[p] for p in pk], np.float64)

    def van_codes(k):
        bank_n = A.fit_bank(vn, vw, k=k, fixed5=())["bank5"]
        an = V.nearest(pn, bank_n)
        bank_f = np.zeros_like(bank_n)
        for j in range(len(bank_n)):
            sel = an == j
            if sel.any():
                bank_f[j] = A.fit_bank(pf[sel], pw[sel], k=1, fixed5=(), restarts=2)["bank5"][0]
        mf = V.figures(pf, pw, bank_f[an])
        bf = A.breaks(pf, pw, bank_f[an])
        return bank_n, bank_f, A.measure(pn, pw, bank_n), {"mean_dE": mf["mean_dE"], "p95_dE": mf["p95_dE"],
                                                           "breaks_pct": bf[0]}

    win = A.window(world, *R.CAM)
    opq = A.window(world, *R.CAM, "opaque").astype(bool)
    scen, sw = A.colours_of(win[opq])
    dn, dw = np.array(list(door), np.uint8), np.array(list(door.values()), np.float64)
    rub = Counter()
    cells, _ = R.tick_cells(V.read_ticks(CAP)[1300][2])
    for c in cells:
        if c[1] == "prop":
            for pen in c[3][c[3] != 0].ravel():
                rub[u8(pal[256 + 16 * c[2] + int(pen)])] += 1
    rn, rw = np.array(list(rub), np.uint8), np.array(list(rub.values()), np.float64)

    def figs(m):
        return {k: m[k] for k in ("mean_dE", "p95_dE", "breaks_pct", "hue_pct", "light_pct")}

    b, f = {}, {}
    s8 = A.fit_bank(scen, sw, k=8)["bank5"]                       # black + 8
    vn7, vf7, m7n, m7f = van_codes(7)
    b["B0"], b["B0_flash"] = np.concatenate([s8, vn7]), np.concatenate([s8, vf7])
    b["BA"] = np.concatenate([[[0, 0, 0]], A.fit_bank(rn, rw, k=15, fixed5=())["bank5"]])
    f["wayB_scenery_in_its_9"] = figs(A.measure(scen, sw, s8))
    f["wayB_door_in_bank0"] = figs(A.measure(dn, dw, b["B0"]))
    f["wayB_van_7_normal"], f["wayB_van_7_flash"] = figs(m7n), m7f
    f["wayB_rubble_own_15"] = figs(A.measure(rn, rw, b["BA"][1:]))
    vn15, vf15, m15n, m15f = van_codes(15)
    b["AA"], b["AA_flash"] = np.concatenate([[[0, 0, 0]], vn15]), np.concatenate([[[0, 0, 0]], vf15])
    b["A0"] = A.fit_bank(np.concatenate([scen, dn]), np.concatenate([sw, 10 * dw]), k=15)["bank5"]
    f["wayA_van_15_normal"], f["wayA_van_15_flash"] = figs(m15n), m15f
    f["wayA_scenery_in_bank0"] = figs(A.measure(scen, sw, b["A0"]))
    f["wayA_door_in_bank0"] = figs(A.measure(dn, dw, b["A0"]))
    f["wayA_rubble_in_bank0"] = figs(A.measure(rn, rw, b["A0"]))
    return b, f


# --- a tick's picture under a way
def layers(cells, way):
    """Each cell's place under the way: (cells in A, cells in B, sprite cells, the front flags, the masks), as indices
    into cells, by the same rules as arena.compose("WA") and arena_more.compose_wb_fx (checked against them)."""
    n = len(cells)
    props = [c for c in cells if c[1] == "prop"]
    if way == "B":
        la = [k for k in range(n) if cells[k][1] == "prop"]
        lb = [k for k in range(n) if cells[k][1] in ("door", "van")]
    else:
        la = [k for k in range(n) if cells[k][1] == "van"]
        lb = [k for k in range(n) if cells[k][1] == "door"]
    inl = set(la) | set(lb)
    spr = [k for k in range(n) if k not in inl]
    front = np.zeros(n + 1, bool)                   # index -1 (no sprite) reads the pad
    keep = {}
    if way == "B":
        for k in spr:
            c = cells[k]
            front[k] = c[1] == "fx4" and not R.boxes_meet(c, [p for p in props if p[0] > c[0]])
        _, spr0, keep0, _ = R.compose(cells, "WB")      # the masks, as arena.compose makes them
        ids = {id(c): k for k, c in enumerate(cells)}
        keep = {ids[id(c)]: m for c, m in zip(spr0, keep0) if m is not None}
    elif way == "R":
        for k in spr:
            front[k] = cells[k][1] != "back" or cells[k][5] - V.WIN_TOP < R.R27_LINE
    else:
        for k in spr:
            front[k] = cells[k][1] != "back"
    return la, lb, spr, front, keep


def paint_k(cells, ks, keep=None):
    return R.paint(np.full((240, 256), -1, np.int32), [cells[k] for k in ks], ks,
                   None if keep is None else [keep.get(k) for k in ks])


def nearest_img(rgb, bank5):
    u, inv = np.unique(np.asarray(rgb).reshape(-1, 3), axis=0, return_inverse=True)
    return V.nearest(u, bank5)[inv.ravel()]


def shown8(b5):
    return np.round(V.shown(np.asarray(b5))).astype(np.uint8)


def render(world, ents, cells, way, bk, pal):
    """The port's picture under the way (MAME's 240 x 256 rows; window A is rows 28-239) and the sources."""
    la, lb, spr, front, keep = layers(cells, way)
    LA, LB, S = paint_k(cells, la), paint_k(cells, lb), paint_k(cells, spr, keep)
    kind = np.where((S >= 0) & front[S], 3, np.where(LA >= 0, 1, np.where(S >= 0, 3, np.where(LB >= 0, 2, 0))))
    cellk = np.where(kind == 3, S, np.where(kind == 1, LA, np.where(kind == 2, LB, -1)))
    ent = np.array([c[0] for c in cells] + [-1], np.int32)[cellk]
    ref = compose_wb_fx(cells) if way == "B" else R.compose(cells, "W" + way)[0]
    arc = R.arcade_label(cells)
    flash = any(c[2] == 15 for c in cells if c[1] == "van")
    codes = [e[2][0] & 0x1FFF for e in ents]
    b0 = bk["B0"] if way == "B" else bk["A0"]
    # the scenery's indices in layer B (Way B: its own 9 entries; Way A: bank 0)
    rgb = A.mame_picture(world, *R.CAM)
    opq = A.crop(world, "opaque", R.CAM[0], R.CAM[1] + V.VIS0, 240, 256).astype(bool)
    b_idx = np.zeros((240, 256), np.int64)
    b_idx[opq] = nearest_img(rgb[opq], b0[:9] if way == "B" else b0)
    a_idx = np.zeros((240, 256), np.int64)
    spr_rgb = np.zeros((240, 256, 3), np.uint8)
    las, lbs = set(la), set(lb)
    for k, c in enumerate(cells):
        pens, x, y = c[3], c[4], c[5]
        r0 = y - V.VIS0
        a0, a1, x0, x1 = max(0, r0), min(240, r0 + 16), max(0, x), min(256, x + 16)
        if a0 >= a1 or x0 >= x1:
            continue
        sub = pens[a0 - r0:a1 - r0, x0 - x:x1 - x].astype(np.int64)
        p = c[2]
        if c[1] == "van" and p == 15:               # the flash: the code is the pixel's normal colour's
            p = 2 if 0x338 <= codes[c[0]] <= 0x33F else 1
        col = pal[256 + 16 * p + sub]
        win = (slice(a0, a1), slice(x0, x1))
        if k in las:
            if way == "B":                          # the rubble in A's own 15
                code = 1 + nearest_img(col, bk["BA"][1:]).reshape(sub.shape)
            else:                                   # the van's 15 codes in A
                code = 1 + nearest_img(col, bk["AA"][1:]).reshape(sub.shape)
            m = LA[win] == k
            a_idx[win][m] = code[m]
        elif k in lbs:
            if way == "B" and c[1] == "van":        # the van's 7 entries of bank 0 (9-15)
                code = 9 + nearest_img(col, bk["B0"][9:]).reshape(sub.shape)
            else:                                   # the door: any entry of bank 0
                code = nearest_img(col, b0).reshape(sub.shape)
            m = LB[win] == k
            b_idx[win][m] = code[m]
        else:
            m = S[win] == k
            if c[1] == "prop":                      # Way A: the rubble as sprites in bank 0's colours
                col = shown8(b0)[nearest_img(col, b0).reshape(sub.shape)]
            spr_rgb[win][m] = col[m]
    if way == "B":
        bshow, ashow = shown8(bk["B0_flash"] if flash else bk["B0"]), shown8(bk["BA"])
    else:
        bshow, ashow = shown8(bk["A0"]), shown8(bk["AA_flash"] if flash else bk["AA"])
    out = bshow[b_idx]
    out[kind == 1] = ashow[a_idx[kind == 1]]
    out[kind == 3] = spr_rgb[kind == 3]
    n_cell, n_pix = R.line_counts([cells[k] for k in spr])
    info = {"label_equals_compose": bool((ent == ref).all()),
            "wrong_depth_px_window": int((ent != arc)[R.ROW0:R.ROW1].sum()),
            "flash": flash, "sprite_cells": len(spr), "masked_cells": len(keep),
            "front_cells": int(sum(bool(front[k]) for k in spr)), "behind_cells": int(sum(not front[k] for k in spr)),
            "lines_over16_cells": int((n_cell > 16).sum()), "most_on_a_line_cells": int(n_cell.max()),
            "lines_over16_pix": int((n_pix > 16).sum()), "most_on_a_line_pix": int(n_pix.max())}
    return out, (kind, cellk, spr, front, keep, a_idx, b_idx), info


# --- the P1 model's check
def p1_check(cells, src, mapping, r27=False):
    """The composite's source at each window pixel against tools/v9990screen.py's render on a VRAM built from the
    same layers and sprites: layer A in bank 0 with its indices, B in bank 1 with its indices, the sprite table in the
    arcade's reverse order (its frontmost first) with each sprite's opaque pixels written as one pen that names it
    (mapping 0: pen 1 + s mod 15 and bank 2 + (s div 15) mod 2; mapping 1: pen 1 + 7s mod 15 and bank 2 + (s div 3)
    mod 2), every palette entry a colour of its own, the 16-a-line rule lifted. r27: Way R, the layers swapped (the van
    in B, the scenery and the door in A) and R#27 = 04h (B in front of A from line 64). Returns the pixels that differ."""
    import v9990screen as S
    kind, cellk, spr, front, keep, a_idx, b_idx = src
    S.SPRITES_A_LINE = 1000
    rows = slice(R.ROW0, R.ROW1)
    vram = bytearray(0x80000)
    la_img, lb_img = (b_idx[rows], a_idx[rows]) if r27 else (a_idx[rows], b_idx[rows])
    for base, names, img in ((0x00000, 0x7C000, la_img), (0x40000, 0x7E000, lb_img)):
        img = np.vstack([img, np.zeros((216 - img.shape[0], 256), np.int64)])
        for r in range(27):
            for c in range(32):
                n = 1 + r * 32 + c
                vram[names + (r * 64 + c) * 2] = n & 255
                vram[names + (r * 64 + c) * 2 + 1] = n >> 8
                blk = img[r * 8:r * 8 + 8, c * 8:c * 8 + 8]
                for y in range(8):
                    a = base + (n // 32) * 1024 + y * 128 + (n % 32) * 4
                    for x in range(0, 8, 2):
                        vram[a + x // 2] = (int(blk[y, x]) << 4) | int(blk[y, x + 1])
    # the table: the cells with a line in the window (one wholly above or below would wrap: the port leaves it out)
    order = [k for k in sorted(spr, reverse=True) if -16 < cells[k][5] - V.WIN_TOP < 212 and -16 < cells[k][4] < 256]
    assert len(order) <= 125, len(order)
    pen_of, bank_of = {}, {}
    for s, k in enumerate(order):
        if mapping == 0:
            pen_of[k], bank_of[k] = 1 + s % 15, 2 + (s // 15) % 2
        else:
            pen_of[k], bank_of[k] = 1 + (7 * s) % 15, 2 + (s // 3) % 2
        c = cells[k]
        m = c[3] != 0
        if k in keep:
            m = m & keep[k]
        for row in range(16):
            for x in range(0, 16, 2):
                hi = pen_of[k] if m[row, x] else 0
                lo = pen_of[k] if m[row, x + 1] else 0
                vram[0x30000 + 128 * ((s & 0xF0) + row) + 8 * (s & 0x0F) + x // 2] = (hi << 4) | lo
        top = c[5] - V.WIN_TOP
        sx = c[4] & 1023
        vram[0x3FE00 + 4 * s] = (top - 1) & 0xFF
        vram[0x3FE00 + 4 * s + 1] = s
        vram[0x3FE00 + 4 * s + 2] = sx & 0xFF
        vram[0x3FE00 + 4 * s + 3] = (bank_of[k] << 6) | (0 if front[k] else 0x20) | (sx >> 8)
    for s in range(len(order), 125):
        vram[0x3FE00 + 4 * s] = 0xEF                     # shown on lines 240-255: none of the window's
        vram[0x3FE00 + 4 * s + 3] = 0x10
    pal = []
    for i in range(64):
        pal += [i & 31, i >> 5, 9, 0]
    regs = [0] * 64
    regs[8], regs[13], regs[25] = 0x80, 0x04, 0x0C          # display on, sprites on; A bank 0, B bank 1; sprites 30000h
    regs[27] = 0x04 if r27 else 0x00                        # R#27: B in front of A from line 64 down
    pic, warn = S.render(S.Dump(bytes(vram), regs, pal))
    got = np.array([[p[0] + 32 * p[1] for p in line] for line in pic], np.int64)
    kk, ck = kind[rows], cellk[rows]
    if r27:     # the van (the front layer's objects) in B's bank; the scenery and the door in A's
        exp = np.where(kk == 1, 16 + a_idx[rows], b_idx[rows])
    else:
        exp = np.where(kk == 1, a_idx[rows], np.where(b_idx[rows] > 0, 16 + b_idx[rows], 0))
    for k in order:
        m = (kk == 3) & (ck == k)
        exp[m] = 16 * bank_of[k] + pen_of[k]
    assert not ((kk == 3) & ~np.isin(ck, order)).any()
    return int((got != exp).sum()), warn


# --- the moments
def snap_list(world, tk, t, pal):
    """MAME's snapshot of tick t and the list that reproduces it (t - 1, t or t + 1; the flash-bit entries drawn or
    not: MAME draws them every other frame), as arena.py's check picks it (the fewest differing pixels in window A)."""
    snap = np.asarray(Image.open(CAP / "snap" / f"t{t:05d}.png").convert("RGB"))
    best = None
    for u in (t - 1, t, t + 1):
        cx, cy, ents0 = tk[u]
        for drop in (False, True):
            ents = [e for e in ents0 if not (drop and e[1] & 0x800)]
            if drop and len(ents) == len(ents0):
                continue
            cells, _ = R.tick_cells(ents)
            pic = R.paint_rgb(A.mame_picture(world, cx, cy).copy(), cells, pal)
            n = int((pic != snap).any(-1)[R.ROW0:R.ROW1].sum())
            if best is None or n < best[0]:
                best = (n, u, drop, ents, cells)
    return snap, best


def passenger_tick(tk):
    """The snapshot tick from S (1724) to C (2082) with a back entry (listed before the van's body) the most both seen
    and hidden by the van: max over entries of min(pixels shown, pixels under the van's)."""
    best = None
    for t in range(1740, 2081, 20):
        ents = tk[t][2]
        cells, _ = R.tick_cells(ents)
        arc = R.arcade_label(cells)[R.ROW0:R.ROW1]
        van = np.isin(arc, sorted({c[0] for c in cells if c[1] == "van"}))
        for e in sorted({c[0] for c in cells if c[1] == "back"}):
            m = (paint_k(cells, [k for k, c in enumerate(cells) if c[0] == e]) >= 0)[R.ROW0:R.ROW1]
            shown, under = int((m & (arc == e)).sum()), int((m & van).sum())
            if best is None or min(shown, under) > best[0]:
                best = (min(shown, under), t, e, shown, under, ents[e][2][0] & 0x1FFF, ents[e][1] >> 12)
    return best


def robocop_tick(tk):
    """The snapshot tick (every 20 ticks) with RoboCop's pixels nearest the van's on a shared line, neither flashing;
    RoboCop = the cells listed after the van's body with codes under 100h in palette 0."""
    best = None
    for t in range(1260, 2341, 20):
        ents = tk[t][2]
        cells, _ = R.tick_cells(ents)
        vk = [k for k, c in enumerate(cells) if c[1] == "van"]
        rk = [k for k, c in enumerate(cells) if c[1] == "front" and c[2] == 0 and (ents[c[0]][2][0] & 0x1FFF) < 0x100]
        if not vk or not rk or any(cells[k][2] == 15 for k in vk):
            continue
        vm, rm = paint_k(cells, vk) >= 0, paint_k(cells, rk) >= 0
        gap = None
        for r in range(240):
            if vm[r].any() and rm[r].any():
                g = int(np.nonzero(vm[r])[0].min()) - int(np.nonzero(rm[r])[0].max()) - 1
                gap = g if gap is None else min(gap, g)
        if gap is not None and (best is None or gap < best[0]):
            best = (gap, t)
    return best


def label(img, text, scale=2):
    im = Image.fromarray(img).resize((img.shape[1] * scale, img.shape[0] * scale), Image.NEAREST)
    out = Image.new("RGB", (im.width, im.height + 18), (24, 24, 24))
    out.paste(im, (0, 18))
    ImageDraw.Draw(out).text((4, 3), text, fill=(235, 235, 235))
    return out


def main(outdir, repp):
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    world = A.load_world()
    pal = A.palette(CAP)
    tk = V.read_ticks(CAP)
    bk, bank_figs = banks(world, pal)
    for k, v in bank_figs.items():
        print(f"{k:28s} {v}")
    gap, t_rob = robocop_tick(tk)
    _, t_pas, e_pas, shown, under, code, ppal = passenger_tick(tk)
    moments = [("passenger", t_pas, f"a passenger on his way out (entry {e_pas}, code {code:03X}h palette {ppal}): "
                f"{shown} px shown, {under} px behind the van's body"),
               ("robocop", t_rob, f"RoboCop beside the van ({gap} px between his pixels and the van's on a line)"),
               ("flash", 1340, "the van's hit flash (RoboCop flashes too: his own hit, ticks 1329-1341)")]
    rep = {"banks5": {k: v.tolist() for k, v in bk.items()}, "bank_figures": bank_figs, "moments": []}
    rows = []
    for name, t, what in moments:
        snap, (n_off, u, drop, ents, cells) = snap_list(world, tk, t, pal)
        panels = [label(snap[R.ROW0:R.ROW1], f"MAME t{t} (its snapshot, window A)")]
        mrep = {"name": name, "tick": t, "what": what, "list_tick": u, "flash_bit_entries_hidden": drop,
                "arcade_composite_vs_snapshot_px": n_off, "ways": {}}
        for way in ("B", "A"):
            img, src, info = render(world, ents, cells, way, bk, pal)
            info["p1_check_px_differing"] = [p1_check(cells, src, m)[0] for m in (0, 1)]
            mrep["ways"][way] = info
            note = " (the flash: the van's entries rewritten)" if info["flash"] else ""
            panels.append(label(img[R.ROW0:R.ROW1], f"Way {way}, t{t}{note}"))
            print(name, t, way, info)
        img, src, info = render(world, ents, cells, "R", bk, pal)     # Way R: Way A's picture, checked with R#27
        info["p1_check_px_differing"] = [p1_check(cells, src, m, r27=True)[0] for m in (0, 1)]
        mrep["ways"]["R"] = info
        print(name, t, "R", info)
        w = sum(p.width for p in panels) + 8 * (len(panels) - 1)
        row = Image.new("RGB", (w, panels[0].height + 22), (24, 24, 24))
        x = 0
        for p in panels:
            row.paste(p, (x, 22))
            x += p.width + 8
        ImageDraw.Draw(row).text((4, 5), f"t{t}: {what}.   Left: MAME.   Middle: {TITLES['B']}.   Right: {TITLES['A']}.",
                                 fill=(255, 220, 120))
        f = outdir / f"arena_{name}_t{t}.png"
        row.save(f)
        mrep["file"] = str(f)
        rep["moments"].append(mrep)
        rows.append(row)
    head = ["Map 2, the van's arena (stretch F), MAME run m2n: the ways that keep the arcade's order (0 pixels at a "
            "wrong depth on every tick of m2n and m2q). Way R (the van in B, in front of A from line 64 by R#27) shows "
            "Way A's picture.",
            "Layers in each way's banks (CIELAB with the hue weighted, K3b's guards); the other sprites in the arcade's "
            "colours (their banks are another step's); every sprite drawn (no 16-a-line cut)."]
    idx = Image.new("RGB", (max(r.width for r in rows), sum(r.height for r in rows) + 44), (16, 16, 16))
    d = ImageDraw.Draw(idx)
    for i, line in enumerate(head):
        d.text((4, 6 + 16 * i), line, fill=(255, 255, 255))
    y = 44
    for r in rows:
        idx.paste(r, (0, y))
        y += r.height
    idx.save(outdir / "arena_index.png")
    rep["index"] = str(outdir / "arena_index.png")
    json.dump(rep, open(repp, "w"), indent=1)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
