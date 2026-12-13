#!/usr/bin/env python3
"""Step m2b's shared functions for map 2 (2026-12-12): the world, window A at any camera, the stretches, MAME's
capture, and the bank fits with K3b's guards. $M2B_RUNS/base/API.md documents them for the step's parts.

    V9K_MAP=2 python3 -I tools/v9k/m2b/base/m2bapi.py example      (from the clone's root: runs every example)

The inputs are made by tools/v9k/map2.mk: `v9cap2` and `v9cap2q` (MAME runs m2n and m2q in build/v9k/mame2/),
`v9map2` (build/v9k/map2: the front over its whole world, its base conversion, the snapshot check).
Import it with tools/v9k and tools/v9k/m2b/base on sys.path; V9K_MAP must be 2 before v9conv is imported (this module
sets it when it is unset).
"""
import json
import os
import sys
from pathlib import Path

import numpy as np

os.environ.setdefault("V9K_MAP", "2")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]                                  # the clone
sys.path.insert(0, str(ROOT / "tools" / "v9k"))
sys.path.insert(0, str(ROOT / "tools"))
import v9conv as V  # noqa: E402
from msxlevel import lab  # noqa: E402

assert V.MAP == 2, "m2bapi: V9K_MAP must be 2 (set it before importing v9conv)"
BUILD = ROOT / "build"
CAPS = {"m2n": BUILD / "v9k" / "mame2" / "m2n", "m2q": BUILD / "v9k" / "mame2" / "m2q"}
MAP2 = BUILD / "v9k" / "map2"
SET = ROOT / "arcade" / "robocop.zip"
WIN_TOP, WIN_H, VIS0 = V.WIN_TOP, V.WIN_H, V.VIS0      # window A: raster lines 36-247; MAME's picture: raster 8-247
STRETCHES = {"A": "the upper street west, cam x 256-447 (y 256)", "B": "the upper street east, cam x 448-767 (y 256)",
             "C": "the walkway and the way down, cam x >= 768, y 256-511", "D": "the lower street west, cam x 768-1023 (y 512)",
             "E": "the lower street east, cam x 1024-1279 (y 512)", "F": "the van's arena, cam x 1280 (y 512), T on"}


def stretch_of(cx, cy):
    """The stretch of a tick's camera (arcade.md c; build/archive/m2p/runs/arcade/m2lines.py's rule)."""
    from v9layers import stretch_of as so
    return so(cx, cy)


# --- the world and the window
def load_world(d=MAP2):
    """Map 2's front over its whole world (the box x 256-1535, y 256-767; arrays [world y - 256, world x - 256]):
    rgb (512, 1280, 3) uint8 the arcade's colours (MAME's palette; transparent pixels black, the empty back's pen 0),
    opaque, pens, pals (the tile palette numbers 0-15; colour = palette RAM 512 + 16 * pal + pen), seen (window A shows
    it in some frame of m2n or m2q), idx (the base conversion's indices: 0 black, 1-15 fitted) and bank (16 x 3, 5-bit)."""
    L = np.load(Path(d) / "layers.npz", allow_pickle=True)
    return {"rgb": L["front_rgb"], "opaque": L["front_opaque"], "pens": L["front_pens"], "pals": L["front_pals"],
            "seen": L["seen"], "idx": L["front_idx"], "bank": L["bank1"].astype(np.int64),
            "box": tuple(int(v) for v in L["front_box"])}


def crop(world, key, wx, wy, h, w):
    """Rows wy..wy+h-1 by columns wx..wx+w-1 of the world (world coordinates) of world[key]; outside the box: 0."""
    a = world[key]
    x0, y0, x1, y1 = world["box"]
    out = np.zeros((h, w) + a.shape[2:], a.dtype)
    r0, r1, c0, c1 = max(wy, y0), min(wy + h, y1), max(wx, x0), min(wx + w, x1)
    if r0 < r1 and c0 < c1:
        out[r0 - wy:r1 - wy, c0 - wx:c1 - wx] = a[r0 - y0:r1 - y0, c0 - x0:c1 - x0]
    return out


def window(world, cx, cy, what="arcade"):
    """Window A's picture at camera (cx, cy) (the front's world x and y scroll, v9conv.camera()'s FXW and FYW; a tick's
    cam_x and cam_y): 212 x 256, world lines cy + 36 to cy + 247 (the arcade's raster lines 36-247, visible 28-239).
    what: "arcade" (rgb uint8), "v9" (the base conversion as the V9990 shows it, rgb uint8), "idx", "opaque"."""
    if what == "arcade":
        return crop(world, "rgb", cx, cy + WIN_TOP, WIN_H, 256)
    i = crop(world, "idx", cx, cy + WIN_TOP, WIN_H, 256)
    if what == "idx":
        return i
    if what == "opaque":
        return crop(world, "opaque", cx, cy + WIN_TOP, WIN_H, 256)
    return np.round(V.shown(world["bank"][i])).astype(np.uint8)


def mame_picture(world, cx, cy):
    """The front as MAME's whole picture shows it (240 x 256: raster lines 8-247) at camera (cx, cy), the back black."""
    return crop(world, "rgb", cx, cy + VIS0, 240, 256)


# --- MAME's capture
def ticks(cap):
    """{tick: (cam_x, cam_y, stretch, entries)} from v9k_sprites.txt (the game's camera at the tick; the entries as
    v9conv.read_ticks gives them: (w0, w2, [codes])). v9conv.cells_of(entries) cuts them into cells."""
    return {t: (cx, cy, stretch_of(cx, cy), e) for t, (cx, cy, e) in V.read_ticks(cap).items()}


def frames(cap_name, d=MAP2):
    """window.npz's table of a capture ("m2n" or "m2q"): (frame, tick, fx, fy, wx, wy, scroll_x, scroll_y, stretch
    number 0-5 = A-F) a frame of play, wx/wy window A's top left in the world; and per frame (colours the front shows
    in the window, their mean dE under the base bank)."""
    W = np.load(Path(d) / "window.npz")
    return W[f"tab_{cap_name}"], W[f"stats_{cap_name}"]


def stretch_table(cap_name):
    """Per stretch: the ticks (first, last, count) and the cameras (x and y ranges) of a capture."""
    tk = ticks(CAPS[cap_name])
    out = {}
    for t in sorted(tk):
        cx, cy, s, _ = tk[t]
        e = out.setdefault(s, {"first": t, "last": t, "ticks": 0, "x": [cx, cx], "y": [cy, cy]})
        e["last"], e["ticks"] = t, e["ticks"] + 1
        e["x"] = [min(e["x"][0], cx), max(e["x"][1], cx)]
        e["y"] = [min(e["y"][0], cy), max(e["y"][1], cy)]
    return dict(sorted(out.items()))


def palette(cap, tick=V.PAL_TICK):
    """MAME's palette RAM as 8-bit colours (1024, 3): text 0-255, sprites 256-511, front 512-767, back 768-1023
    (colour = base + 16 * palette + pen). Map 2's never changes in play (checked by v9layers.py)."""
    return V.load_palette(cap, tick)


def snapshot(cap_name, tick, d=MAP2):
    """MAME's snapshot of a tick (snap/tTTTTT.png: 240 x 256 rgb, raster lines 8-247; every 20 ticks) and the camera
    (FXW, FYW) whose front reproduces it (build/v9k/map2/check.json: every snapshot but tick 0's black one, exactly)."""
    from PIL import Image
    img = np.asarray(Image.open(CAPS[cap_name] / "snap" / f"t{tick:05d}.png").convert("RGB"))
    chk = json.load(open(Path(d) / "check.json"))
    row = next(r for r in chk["snapshots"][cap_name] if r["tick"] == tick)
    return img, (row["fxw"], row["fyw"])


_CELLS = None


def sprite_layer(cap, tick, pal=None):
    """The tick's sprites as MAME draws them, in the arcade's colours: (rgb (240, 256, 3) uint8, mask (240, 256) bool,
    the palette number of each pixel (-1 none)), raster lines 8-247, later entries over earlier ones. The flash bit
    (w2 & 0x800: word 2 bit 11, docs/ARCADE_ANALYSIS.md; w0 & 0x1000 is the height's high bit) is ignored: every
    listed entry is drawn."""
    global _CELLS
    from robocop_frames import sprite_cells
    if _CELLS is None:
        _CELLS = sprite_cells(SET)
    pal = palette(cap) if pal is None else pal
    rgb = np.zeros((240, 256, 3), np.uint8)
    pn = np.full((240, 256), -1, np.int64)
    for code, p, fx, fy, x, y in V.cells_of(V.read_ticks(cap)[tick][2]):
        c = V.cell_pens(_CELLS, code, fx, fy)
        r0, c0 = y - VIS0, x
        for r in range(16):
            for k in range(16):
                rr, cc = r0 + r, c0 + k
                if c[r, k] and 0 <= rr < 240 and 0 <= cc < 256:
                    rgb[rr, cc] = pal[256 + 16 * p + int(c[r, k])]
                    pn[rr, cc] = p
    return rgb, pn >= 0, pn


# --- colours: the bank fits with K3b's guards (tools/v9k/v9conv.py)
def colours_of(pixels):
    """The unique 8-bit colours of an (..., 3) array of pixels and their counts (each pixel once)."""
    u, cnt = np.unique(np.asarray(pixels).reshape(-1, 3), axis=0, return_counts=True)
    return u, cnt


def breaks(src8, w, dst5):
    """K3b's guard, as a share of the pixels (%): a hue turned past 45 degrees with both chromas 4 or more, a grey
    (chroma under 4) shown with chroma 10 or more, or chroma 15 or more shown grey (each over dE 5), or a lightness
    moved past 20. Returns (union %, hue part %, lightness part %)."""
    w = np.asarray(w, np.float64)
    la, lb = lab(np.asarray(src8, np.float64)), lab(V.shown(np.asarray(dst5)))
    de = np.sqrt(((la - lb) ** 2).sum(1))
    hue = np.array([V.hue_break(la[i:i + 1], lb[i:i + 1])[0, 0] for i in range(len(la))]) & (de > 5)
    light = np.abs(la[:, 0] - lb[:, 0]) > 20
    tot = w.sum()
    return (round(100 * float(w[hue | light].sum() / tot), 3), round(100 * float(w[hue].sum() / tot), 3),
            round(100 * float(w[light].sum() / tot), 3))


def measure(src8, w, bank5):
    """The source colours (weights w) shown by their nearest entries of bank5 (5-bit, any length) under the rule:
    {"assign", "shown5", "shown8", "figures" (v9conv.figures: mean_dE, p95_dE, ...), "breaks_pct", "hue_pct",
    "light_pct", "mean_dE", "p95_dE", "colours_shown"}."""
    src8 = np.asarray(src8).reshape(-1, 3)
    bank5 = np.asarray(bank5, np.int64).reshape(-1, 3)
    a = V.nearest(src8, bank5)
    f = V.figures(src8, w, bank5[a])
    b = breaks(src8, w, bank5[a])
    return {"assign": a, "shown5": bank5[a], "shown8": np.round(V.shown(bank5[a])).astype(np.uint8), "figures": f,
            "breaks_pct": b[0], "hue_pct": b[1], "light_pct": b[2], "mean_dE": f["mean_dE"], "p95_dE": f["p95_dE"],
            "colours_shown": int(len(np.unique(a)))}


def fit_bank(src8, w, k=15, fixed5=((0, 0, 0),), restarts=8):
    """k free 5-bit colours fitted to the source colours (weights w) beside the fixed ones (default: black, the
    backdrop; pass () for a sprite bank or layer A's own 15 with index 0 transparent), by v9conv.fit_bank (weighted
    k-means under the rule, K3b's hue and lightness guards as costs, snapped to 5 bits and refined). Returns
    measure()'s dict for the bank fixed5 + free, with "bank5" (len(fixed5) + k, 3)."""
    fixed5 = np.asarray(fixed5, np.int64).reshape(-1, 3)
    free, _ = V.fit_bank(np.asarray(src8).reshape(-1, 3), w, k, fixed5=fixed5, restarts=restarts)
    bank5 = np.concatenate([fixed5, free])
    r = measure(src8, w, bank5)
    r["bank5"] = bank5
    return r


def example():
    """Every example of API.md, run once (prints what they give)."""
    world = load_world()
    print("load_world: box", world["box"], "rgb", world["rgb"].shape, "transparent %",
          round(100 * float((~world["opaque"]).mean()), 2), "seen %", round(100 * float(world["seen"].mean()), 2))
    a = window(world, 512, 256)
    v = window(world, 512, 256, "v9")
    op = window(world, 512, 256, "opaque")
    print("window(world, 512, 256):", a.shape, "colours", len(colours_of(a[op])[0]), "; as the base conversion shows it:",
          len(colours_of(v[op])[0]))
    for name in CAPS:
        print(f"stretch_table('{name}'):")
        for s, e in stretch_table(name).items():
            print(f"  {s}: ticks {e['first']}-{e['last']} ({e['ticks']}), cam x {e['x'][0]}-{e['x'][1]}, y {e['y'][0]}-{e['y'][1]}")
    tab, st = frames("m2n")
    worst = int(np.argmax(st[:, 0]))
    print("frames('m2n'):", tab.shape, "the most front colours in window A:", int(st[worst, 0]), "at tick",
          int(tab[worst, 1]), "camera", (int(tab[worst, 4]), int(tab[worst, 5]) - WIN_TOP))
    img, (fxw, fyw) = snapshot("m2n", 400)
    pic = mame_picture(world, fxw, fyw)
    spr, smask, _ = sprite_layer(CAPS["m2n"], 400)
    diff = int(((pic != img).any(-1) & ~smask).sum())
    print(f"snapshot('m2n', 400): camera ({fxw}, {fyw}); front vs MAME off the sprites: {diff} pixels differ "
          "(the HUD's text is not masked here)")
    # a bank of 15 + black for stretch B's scenery (each world pixel window A shows in B's frames once)
    m = np.zeros(world["rgb"].shape[:2], bool)
    for wx, wy in np.unique(tab[tab[:, 8] == 1][:, 4:6], axis=0):
        x0, y0 = world["box"][:2]
        m[max(0, wy - y0):wy - y0 + WIN_H, max(0, wx - x0):wx - x0 + 256] = True
    src, w = colours_of(world["rgb"][m & world["opaque"]])
    r = fit_bank(src, w, 15)
    print(f"fit_bank(stretch B, 15 + black): {len(src)} colours -> {r['colours_shown']} shown; mean dE {r['mean_dE']}, "
          f"p95 {r['p95_dE']}, past K3b's guards {r['breaks_pct']} % (hue {r['hue_pct']} %, lightness {r['light_pct']} %)")
    b = measure(src, w, world["bank"])
    print(f"measure(stretch B, the base bank): mean dE {b['mean_dE']}, p95 {b['p95_dE']}, past the guards {b['breaks_pct']} %")
    r7 = fit_bank(src, w, 7)
    print(f"fit_bank(stretch B, 7 + black): mean dE {r7['mean_dE']}, p95 {r7['p95_dE']}, past the guards {r7['breaks_pct']} %")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "example":
        example()
    else:
        sys.exit(__doc__)
