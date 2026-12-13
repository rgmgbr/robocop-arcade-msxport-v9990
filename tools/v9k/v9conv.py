#!/usr/bin/env python3
"""K3a's shared pieces for map 1 on the V9990 (2026-11-30): the arcade's graphics, MAME's capture, the colour rule.

- The colour rule (the user's: MEMORY "No grotesque colour swaps", "colour NEAREST THE ARCADE"): CIELAB (D65) with
  the hue weighted (tools/msxlevel.py LAB_W: a and b count 1.6 times L) and the lightness guard (tools/msxenemies.py
  LIGHT_TOL and LIGHT_W: a lightness change past 10 costs 3 times its square more), the distance of the MSX2 edition's
  converters. A bank's colours are fitted to the arcade's colours by a weighted k-means under that distance, then
  snapped to the V9990's 5 bits a channel by a local search over the neighbouring 5-bit colours.
- The figures: CIE76 dE (V9K-C's measure) between the arcade's colour and the colour the V9990 shows (v * 255 / 31,
  as tools/v9990screen.py), weighted by pixels: the mean, the 95th percentile and the shares over 15 and 25; and the
  guard's counts: hue turned past 45 degrees (both colours with chroma 10 or more), lightness moved past 20, and a
  chromatic colour (chroma 15 or more) shown grey (chroma under 5): green to black, beige to pink and tan skin to
  dark brown are each one of these.
- K3b's hue guard (2026-11-30): K3a's figures let cool greys go warm (the shops' blue-grey poster and teal TV screens
  of layer A shown beige and olive) and greys go teal (palette 3's glass), because the 45-degree check counted only
  colours of chroma 10 or more. A colour's hue is now kept when: both chromas 4 or more and the hue turned 45 degrees
  or less; a grey (chroma under 4) not shown with chroma 10 or more; a chroma of 15 or more not shown grey (under 5).
  The fits pay HUE_PEN for every break of it (cost()), and the figures count its breaks over dE 5 (hue_swapped_pct).
- MAME's capture (tools/v9k/mamev9k.lua): v9k_sprites.txt, v9k_scroll.txt, v9k_pal_TTTTT.bin, v9k_text_TTTTT.bin.
- The window: the V9990's 212 lines show the arcade's raster lines 36-247 (its visible lines 28-239: MAME's
  picture rows 28-239), the bottom 212 of its 240 (docs/V9990_PLAN.md, K3a).
- The map (m2b, 2026-12-12): V9K_MAP picks it (default 1, map 1; 2, the arcade's round 2), as V9K_WIN picks the window.
  Map 1's layers never scroll vertically (CAM_Y 256, asserted); map 2's camera moves in x and y, so camera() gives the
  y registers and the layers' world y too, and CAM_Y is None there (a map-1-only tool fails at once on map 2).
"""
import os
import struct
import sys
import zipfile
from pathlib import Path

import numpy as np

TOOLS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TOOLS))
from levelmap import REGIONS, TABLES, decode_tiles, palette  # noqa: E402
from msxlevel import LAB_W, lab  # noqa: E402

LIGHT_TOL, LIGHT_W = 10.0, 3.0      # tools/msxenemies.py (the thugs' tan skin went dark brown without it)
HUE_PEN = 1000.0                    # K3b: the cost of a hue break (about a weighted dE of 32): see hue_break()
HUE_C, HUE_GREY, HUE_TURN = 4.0, 10.0, 45.0
LIGHT_BREAK = 20.0                  # K3b: the figures' lightness_moved20 as a break (cost())
VIS0 = 8                            # MAME's dec0 picture: raster lines 8-247 (256 x 240)
WIN_H = 212
# K3b's window layouts (docs/V9990_PLAN.md, K3b): the raster line the V9990's line 0 shows, and the V9990 lines of the
# HUD's top group (text rows 2-5: 32 lines) and bottom group (rows 29-30: 16 lines). The arcade prints row r on its
# visible lines 8(r - 1) to 8(r - 1) + 7. V9K_WIN picks one (default A, K3a's window).
WINDOWS = {
    "A": {"win_top": 36, "hud_top": 0, "hud_bot": 196},     # visible 28-239; the top group 20 lines down on the play
    "B": {"win_top": 36, "hud_top": 8, "hud_bot": 196},     # the same; the top group 8 lines from the top (28 down)
    "C": {"win_top": 22, "hud_top": 8, "hud_bot": 196},     # visible 14-225; both groups 14 lines in on the play
}
WIN = __import__("os").environ.get("V9K_WIN", "A")
WIN_TOP = WINDOWS[WIN]["win_top"]   # A, B: the V9990's line 0 = raster line 36 (visible line 28)
HUD_TOP, HUD_BOT = WINDOWS[WIN]["hud_top"], WINDOWS[WIN]["hud_bot"]
HUD_TOP_ROWS, HUD_BOT_ROWS = (2, 3, 4, 5), (29, 30)
SWAP_MARGIN = 4                     # the lines a swap's write may span past its band (K3b measures them)
# (m2b) the maps: the arcade's stage of each and its layers' fixed y scroll (None: the camera moves vertically). Map 2's
# world is x 256-1535 by y 256-767 (its front's six blocks; build/archive/m2p/arcade.md a.1); its back has no block.
MAPS = {1: {"stage": 1, "cam_y": 256}, 2: {"stage": 2, "cam_y": None}}
MAP = int(os.environ.get("V9K_MAP", "1"))
STAGE = MAPS[MAP]["stage"]
CAM_Y = MAPS[MAP]["cam_y"]          # map 1's layers' y scroll (both, every frame: the capture); None on map 2
PAL_TICK = 400                      # the palette dump the conversion uses (tile palettes: the same in every dump)


def region(zip_path, name):
    files, size, _ = REGIONS[name]
    buf = bytearray(size)
    with zipfile.ZipFile(zip_path) as z:
        for f, off in files:
            d = z.read(f)
            buf[off:off + len(d)] = d
    return bytes(buf)


def tile_words(prog, stage, which):
    """The layer's world as a 256 x 256 grid of tile words (16-px tiles; 0 where no block), and the used blocks'
    bounding box in pixels (x0, y0, x1, y1). The format: tools/levelmap.py layer()."""
    map_tab, blk_tab, _ = TABLES[which]
    s = (stage - 1) * 4
    bmap_at = struct.unpack_from(">I", prog, map_tab + s)[0]
    blocks_at = struct.unpack_from(">I", prog, blk_tab + s)[0]
    bmap = np.frombuffer(prog[bmap_at:bmap_at + 256], np.uint8).reshape(16, 16)
    grid = np.zeros((256, 256), np.int64)
    used = np.argwhere(bmap)
    for by, bx in used:
        words = struct.unpack_from(">256H", prog, blocks_at + (int(bmap[by, bx]) - 1) * 0x200)
        grid[by * 16:by * 16 + 16, bx * 16:bx * 16 + 16] = np.array(words).reshape(16, 16)
    y0, x0 = used.min(0) * 256
    y1, x1 = (used.max(0) + 1) * 256
    return grid, (int(x0), int(y0), int(x1), int(y1))


def world(grid, tiles, pal, base, box):
    """Pens, palette numbers and 8-bit colours of a layer's box (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = box
    g = grid[y0 // 16:y1 // 16, x0 // 16:x1 // 16]
    codes = (g & 0xFFF) % len(tiles)
    pens = tiles[codes].transpose(0, 2, 1, 3).reshape(g.shape[0] * 16, g.shape[1] * 16)
    pals = np.repeat(np.repeat(g >> 12, 16, 0), 16, 1)
    rgb = pal[base + pals * 16 + pens]
    return pens, pals, rgb


def to5(rgb8):
    return np.clip(np.round(np.asarray(rgb8, np.float64) * 31 / 255), 0, 31).astype(np.int64)


def shown(c5):
    """A 5-bit colour as the V9990 shows it (tools/v9990screen.py: v * 255 / 31)."""
    return np.asarray(c5, np.float64) * 255 / 31


def hue_break(la, lb):
    """K3b's hue guard, pairwise (la (n, 3), lb (m, 3) -> (n, m) bool): a hue turned past HUE_TURN with both chromas
    HUE_C or more, a grey (chroma under HUE_C) shown with chroma HUE_GREY or more, a chroma of 15 or more shown grey."""
    ca, cb = np.hypot(la[:, 1], la[:, 2])[:, None], np.hypot(lb[:, 1], lb[:, 2])[None, :]
    ha, hb = np.arctan2(la[:, 2], la[:, 1])[:, None], np.arctan2(lb[:, 2], lb[:, 1])[None, :]
    dh = np.degrees(np.abs(np.angle(np.exp(1j * (ha - hb)))))
    return ((ca >= HUE_C) & (cb >= HUE_C) & (dh > HUE_TURN)) | ((ca < HUE_C) & (cb >= HUE_GREY)) | ((ca >= 15) & (cb < 5))


def cost(la, lb):
    d = (((la[:, None, :] - lb[None, :, :]) ** 2) * LAB_W).sum(-1)
    d = d + LIGHT_W * np.maximum(0.0, np.abs(la[:, None, 0] - lb[None, :, 0]) - LIGHT_TOL) ** 2
    if not HUE_PEN:
        return d
    # K3b: a lightness moved past LIGHT_BREAK costs as much as a hue break (palette 4's cream explosion core went tan,
    # 23 darker, when only hues were guarded)
    return d + HUE_PEN * (hue_break(la, lb) | (np.abs(la[:, None, 0] - lb[None, :, 0]) > LIGHT_BREAK))


def nearest(src8, bank5):
    """The index of each source colour's nearest bank colour under the rule."""
    return cost(lab(np.asarray(src8, np.float64)), lab(shown(bank5))).argmin(1)


def _total(ls, w, c5, lf):
    lc = np.concatenate([lf, lab(shown(c5))]) if len(c5) else lf
    return float((cost(ls, lc).min(1) * w).sum())


def _refine(ls, w, c5, lf):
    steps = np.array([(a, b, c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1) if a or b or c])
    best = _total(ls, w, c5, lf)
    for _ in range(12):
        better = False
        for j in range(len(c5)):
            for s in steps:
                t = c5.copy()
                t[j] = np.clip(t[j] + s, 0, 31)
                v = _total(ls, w, t, lf)
                if v < best - 1e-9:
                    best, c5, better = v, t, True
        if not better:
            break
    return c5, best


def fit_bank(src8, w, k, fixed5=(), restarts=6, seed=1):
    """k free 5-bit colours for the unique 8-bit colours src8 (weights w) beside the fixed 5-bit ones: a weighted
    k-means under the rule, its centres snapped to 5 bits and refined. Returns (colours (k, 3), the total cost)."""
    src = np.asarray(src8, np.float64).reshape(-1, 3)
    w = np.asarray(w, np.float64)
    ls = lab(src)
    fixed5 = np.asarray(fixed5, np.int64).reshape(-1, 3)
    lf = lab(shown(fixed5)) if len(fixed5) else np.zeros((0, 3))
    u = len(src)
    if u <= k:
        c5 = to5(src)
        c5 = np.concatenate([c5, np.repeat(c5[:1], k - u, 0)]) if u else np.zeros((k, 3), np.int64)
        return c5, _total(ls, w, c5, lf)
    rng = np.random.default_rng(seed)
    best = None
    for r in range(restarts):
        idx = [int(np.argmax(w))] if r == 0 else [int(rng.choice(u, p=w / w.sum()))]
        while len(idx) < k:
            d = cost(ls, np.concatenate([lf, ls[idx]])).min(1) * w
            if d.sum() <= 0:
                break
            idx.append(int(rng.choice(u, p=d / d.sum())))
        C = src[idx].copy()
        for _ in range(40):
            a = cost(ls, np.concatenate([lf, lab(C)])).argmin(1) - len(lf)
            nc = C.copy()
            for j in range(len(C)):
                m = a == j
                if m.any():
                    nc[j] = (src[m] * w[m, None]).sum(0) / w[m].sum()
            if np.allclose(nc, C):
                break
            C = nc
        c5, tot = _refine(ls, w, to5(C), lf)
        if len(c5) < k:
            c5 = np.concatenate([c5, np.repeat(c5[:1], k - len(c5), 0)])
        if best is None or tot < best[1]:
            best = (c5, tot)
    return best


def figures(src8, w, dst5):
    """The figures of source colours (weights w) shown as dst5 (one 5-bit colour each)."""
    w = np.asarray(w, np.float64)
    la, lb = lab(np.asarray(src8, np.float64)), lab(shown(dst5))
    de = np.sqrt(((la - lb) ** 2).sum(1))
    ca, cb = np.hypot(la[:, 1], la[:, 2]), np.hypot(lb[:, 1], lb[:, 2])
    dh = np.degrees(np.abs(np.angle(np.exp(1j * (np.arctan2(la[:, 2], la[:, 1]) - np.arctan2(lb[:, 2], lb[:, 1]))))))
    W = w.sum()
    o = np.argsort(de)
    p95 = float(de[o][min(len(o) - 1, int(np.searchsorted(np.cumsum(w[o]) / W, 0.95)))])
    share = lambda m: round(100 * float(w[m].sum() / W), 2)  # noqa: E731
    return {"pixels": int(W), "colours": int(len(w)), "mean_dE": round(float((de * w).sum() / W), 2), "p95_dE": round(p95, 1),
            "over15_pct": share(de > 15), "over25_pct": share(de > 25),
            "hue_turned45_pct": share((ca >= 10) & (cb >= 10) & (dh > 45)),
            "lightness_moved20_pct": share(np.abs(la[:, 0] - lb[:, 0]) > 20),
            "chroma_to_grey_pct": share((ca >= 15) & (cb < 5)), "max_dE": round(float(de.max()), 1),
            "hue_swapped_pct": share(np.diagonal(hue_break(la, lb)) & (de > 5)) if len(la) < 4096 else
            share(np.array([hue_break(la[i:i + 1], lb[i:i + 1])[0, 0] for i in range(len(la))]) & (de > 5))}


def de76(src8, dst8):
    return np.sqrt(((lab(np.asarray(src8, np.float64)) - lab(np.asarray(dst8, np.float64))) ** 2).sum(-1))


# --- MAME's capture (tools/v9k/mamev9k.lua)
def load_palette(cap, tick=PAL_TICK):
    cap = Path(cap)
    return palette((cap / f"v9k_pal_{tick:05d}.bin").read_bytes(), (cap / f"v9k_palx_{tick:05d}.bin").read_bytes())


def read_scroll(cap):
    """(frame, tick, fx, fy, bx, by) rows, the frames of play only (tick >= 0, the registers written)."""
    rows = [[int(x) for x in ln.split()] for ln in open(Path(cap) / "v9k_scroll.txt") if not ln.startswith("#")]
    a = np.array(rows, np.int64)
    return a[(a[:, 1] >= 0) & (a[:, 2] >= 0) & (a[:, 4] >= 0)]


def unwrap(v, start):
    """A 9-bit scroll register's frames as a world position from start (start = v[0] modulo 512)."""
    assert (start - v[0]) % 512 == 0, (start, v[0])
    d = ((np.diff(v) + 256) % 512) - 256
    return start + np.concatenate([[0], np.cumsum(d)])


def read_ticks(cap):
    """{tick: (cam_x, cam_y, entries)}; an entry (w0, w2, [codes])."""
    out = {}
    for ln in open(Path(cap) / "v9k_sprites.txt"):
        p = ln.split()
        ents = []
        for e in p[4:]:
            a, b, c = e.split(":")
            ents.append((int(a, 16), int(b, 16), [int(x, 16) for x in c.split(",")]))
        out[int(p[1])] = (int(p[2]), int(p[3]), ents)
    return out


def cells_of(entries):
    """MAME's deco_mxc06 draw_sprites: [(code, colour, flipx, flipy, x, y)] in draw order (later ones over earlier
    ones), x and y the cell's top left in raster coordinates."""
    out = []
    for w0, w2, codes in entries:
        fx, fy = bool(w0 & 0x2000), bool(w0 & 0x4000)
        h = 1 << ((w0 & 0x1800) >> 11)
        sx, sy = w2 & 0x1FF, w0 & 0x1FF
        sx, sy = 240 - (sx - 512 if sx >= 256 else sx), 240 - (sy - 512 if sy >= 256 else sy)
        for x, code in enumerate(codes):
            code = (code & 0x1FFF) & ~(h - 1)
            for y in range(h):
                out.append((code + y if fy else code + h - 1 - y, w2 >> 12, fx, fy, sx - 16 * x, sy - 16 * y))
    return out


def cell_pens(cells, code, fx=False, fy=False):
    c = cells[code % len(cells)]
    if fx:
        c = c[:, ::-1]
    if fy:
        c = c[::-1, :]
    return c


def camera(cap):
    """Per frame of play: (frame, tick, fx, bx, FXW, BXW): the registers and the layers' world x (the front's from
    the camera's x at the first frame; the back's from the same place: it starts at the front's scroll and moves a
    quarter of the camera's moves, tools/levelmap.py).
    (m2b) On a map whose camera moves vertically (map 2) four columns follow: (fy, by, FYW, BYW), the y registers and
    the layers' world y, unwrapped as x from the camera's y at the first frame (the window's line 0 shows world line
    FYW + WIN_TOP). Map 2's back has no block and its registers follow the front's (MAME run m2n: bx = fx, by = fy in
    every frame)."""
    s = read_scroll(cap)
    ticks = read_ticks(cap)
    if CAM_Y is not None:
        assert (s[:, 3] == CAM_Y).all() and (s[:, 5] == CAM_Y).all(), "map 1's layers do not scroll vertically"
    cam0 = ticks[int(s[0, 1])][0]
    fxw = unwrap(s[:, 2], cam0)
    bxw = unwrap(s[:, 4], cam0 + ((s[0, 4] - s[0, 2] + 256) % 512) - 256)
    if CAM_Y is not None:
        return np.stack([s[:, 0], s[:, 1], s[:, 2], s[:, 4], fxw, bxw], 1)
    camy0 = ticks[int(s[0, 1])][1]
    fyw = unwrap(s[:, 3], camy0)
    byw = unwrap(s[:, 5], camy0 + ((s[0, 5] - s[0, 3] + 256) % 512) - 256)
    return np.stack([s[:, 0], s[:, 1], s[:, 2], s[:, 4], fxw, bxw, s[:, 3], s[:, 5], fyw, byw], 1)
