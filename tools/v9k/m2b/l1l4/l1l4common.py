#!/usr/bin/env python3
"""Step m2b, part l1l4 (2026-12-12): the shared readers of designs L1 and L4 (build/archive/m2b/BRIEF_m2b.md, section 3).

Run from the clone's root with V9K_MAP=2 (m2bapi sets it when unset), in this order:
    V9K_MAP=2 ~/.venvs/msxports/bin/python -I tools/v9k/m2b/l1l4/l1l4common.py       (runs.pkl: the cells and classes)
    ... l1l4_layers.py, l1l4_bands.py, l1l4_lines.py, l1l4_rom.py, l1l4_render.py check, l1l4_prev.py
Outputs go to OUT ($M2B_RUNS/l1l4, default build/v9k/m2b_runs/l1l4); the previews to PREV ($M2B_PREV/l1l4,
default the git-ignored build/v9k/previews_map2/l1l4).

What it reads (read only; tools/v9k/map2.mk made them): build/v9k/mame2/m2n and m2q (MAME runs m2n and m2q),
build/v9k/map2 (the front over its world, its base conversion). What it gives:
- runs(): per run, per logic tick, the camera, the stretch, the shown sprite list cut into 16 x 16 cells, each cell with
  its class (prop, car, light, explosion, HELP, other) and its object's list (1-5) where the trace's positions give it;
- the props' world image (the rubble $0B, palette 13, and the railings $0A, palette 14) and their records' boxes;
- the police car's world image ($19, palette 5, and its light, palette 4).
Coordinates: a cell at raster (x, y) (v9conv.cells_of) lies at world (cam_x + x, cam_y + y): raster line r shows the
front's world line FYW + r (build/v9k/map2/check.json), and the sprites are placed from the tick's camera.
"""
import os
import sys
from pathlib import Path

import numpy as np

os.environ.setdefault("V9K_MAP", "2")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path[:0] = [str(ROOT / "tools" / "v9k" / "m2b" / "base"), str(ROOT / "tools" / "v9k"), str(ROOT / "tools")]
import m2bapi as A  # noqa: E402

V = A.V
RUNS = Path(os.environ.get("M2B_RUNS", ROOT / "build" / "v9k" / "m2b_runs"))   # the step's run folders
OUT = RUNS / "l1l4"
PREVS = Path(os.environ.get("M2B_PREV", ROOT / "build" / "v9k" / "previews_map2"))  # the git-ignored previews
PREV = PREVS / "l1l4"
SNAMES = "ABCDEF"
PROP_PALS = (13, 14)         # arcade.md a.4: $0B rubble 13, $0A railings 14
CAR_PAL, LIGHT_PAL = 5, 4    # the police car $19: body 5, light 4 (arcade.md a.4)
CAR_BOX = (256, 440, 352, 496)   # I: a world box around the car at (295, 479) for its light's palette-4 cells (checked)

_CELLS = None


def cells():
    global _CELLS
    if _CELLS is None:
        from robocop_frames import sprite_cells
        _CELLS = sprite_cells(A.SET)
    return _CELLS


def pens(code, fx, fy):
    return V.cell_pens(cells(), code, fx, fy)


def parse_trace(cap):
    """{tick: {"obj": [(slot, type, x, y, frame, pal, drawn, list)], "cam": (x, y), "R": (x, y)}} from trace.txt."""
    out = {}
    for ln in open(Path(cap) / "trace.txt"):
        if not ln.startswith("T "):
            continue
        parts = ln.rstrip("\n").split(" | ")
        head = parts[0].split()
        t = int(head[1])
        d = {"obj": []}
        for p in parts[1:]:
            w = p.split()
            if not w:
                continue
            if w[0] == "cam":
                d["cam"] = (int(w[1]), int(w[2]))
            elif w[0] == "R":
                d["R"] = (int(w[1]), int(w[2]))
            elif w[0] == "O" and len(w) > 1:
                for o in p[2:].split(";"):
                    f = o.split()
                    if len(f) < 15:
                        continue
                    d["obj"].append((int(f[0]), int(f[1], 16), int(f[3]), int(f[4]), int(f[7], 16), int(f[8], 16),
                                     int(f[13]), int(f[14])))
        out[t] = d
    return out


BOOM_CODES = range(0x100, 0x12E)    # the explosion $0E's cells (palette 4; checked on a contact sheet of every palette-4
HELP_CODES = range(0x81E, 0x824)    # code on A-E): the fireball 0x100-0x12D, the HELP bubble 0x81E-0x823 (6 cells), the
LIGHT_CODES = range(0x4DA, 0x4DD)   # car's light 0x4DA-0x4DC; the rest of palette 4 are shots, flashes and sparks
                                    # (0x146-0x16D: drawn before list 4) and the drum (0x4AC-0x4B1, 0xAA8-0xAAD: a solid)


def classify(cx, cy, cl, objs):
    """Each cell's class: 'prop' (palettes 13, 14), 'car' (palette 5), 'light' (palette 4, the light's codes, inside
    CAR_BOX while a $19 lives), 'boom' (palette 4, the explosion $0E's codes), 'help' (palette 4, the bubble's codes),
    'other'. The first draft placed 'boom' and 'help' by their distance to a $0E or $04 anchor: it took RoboCop's shots
    and muzzle flashes near a hostage for the bubble and missed the bubble's left column (m2n tick 123)."""
    car = any(ty == 0x19 for (_, ty, *_r) in objs)
    out = []
    for i, (code, p, fx, fy, x, y) in enumerate(cl):
        wx, wy = cx + x + 8, cy + y + 8          # the cell's centre in the world
        k = "other"
        if p in PROP_PALS:
            k = "prop"
        elif p == CAR_PAL:
            k = "car"
        elif p == 4:
            if code in LIGHT_CODES and car and CAR_BOX[0] <= wx < CAR_BOX[2] and CAR_BOX[1] <= wy < CAR_BOX[3]:
                k = "light"
            elif code in BOOM_CODES:
                k = "boom"
            elif code in HELP_CODES:
                k = "help"
        out.append(k)
    return out


def runs(names=("m2n", "m2q")):
    """{run: {tick: (cam_x, cam_y, stretch letter, cells [(code, pal, fx, fy, x, y)], classes)}}."""
    res = {}
    for r in names:
        cap = A.CAPS[r]
        tk = V.read_ticks(cap)
        tr = parse_trace(cap)
        d = {}
        for t, (cx, cy, ents) in tk.items():
            cl = V.cells_of(ents)
            objs = tr.get(t, {}).get("obj", [])
            d[t] = (cx, cy, A.stretch_of(cx, cy), cl, classify(cx, cy, cl, objs))
        res[r] = d
    return res


def stamp(img_rgb, img_mask, code, pal, fx, fy, x, y, palette, ox=0, oy=0):
    """Draw a cell into (rgb, mask) arrays whose origin is (ox, oy) in the cell's coordinates."""
    c = pens(code, fx, fy)
    h, w = img_mask.shape
    for r in range(16):
        rr = y + r - oy
        if not 0 <= rr < h:
            continue
        for k in range(16):
            cc = x + k - ox
            if c[r, k] and 0 <= cc < w:
                img_rgb[rr, cc] = palette[256 + 16 * pal + int(c[r, k])]
                img_mask[rr, cc] = True


def progress(msg):
    import time
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "progress.txt", "a") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + "l1l4: " + msg + "\n")


if __name__ == "__main__":
    import collections
    import pickle
    R = runs()
    OUT.mkdir(parents=True, exist_ok=True)
    pickle.dump(R, open(OUT / "runs.pkl", "wb"))
    for r, d in R.items():
        print(r, dict(collections.Counter(k for t in d.values() for k in t[4])))
    progress("runs.pkl written")
