#!/usr/bin/env python3
"""oc3com.py: what step oc3's tools share (the arcade's round 8, OMNI's own building: the code's map 6, as the V9990's data; 2026-12-23).

Round 7's shared module (tools/v9k/om3/om3com.py, and rounds 5's and 4's behind it) set to round 8: the folders, oc1's runs, the palette, the
world (512 x 1,024 from (256, 256) on), the camera, the stretches, the places of what stands on the grid.

Cells everywhere here: 16 x 16 arrays of a bank's pens, 0 transparent; a key's flips as on the other maps (bit 1 x, bit 0 y)."""
import os
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
for _p in (ROOT / "tools/v9k/oc3", ROOT / "tools/v9k/om3", ROOT / "tools/v9k/nf3", ROOT / "tools/v9k/jy3", ROOT / "tools/v9k/m2d"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import om3com as C7  # noqa: E402

C3, C4 = C7.C3, C7.C4
J, V, MK, RC, zx0 = C7.J, C7.V, C7.MK, C7.RC, C7.zx0
WORK = Path(os.environ.get("OC_WORK", Path.home() / "msxports-work/v9k"))
J.STAGE = 6                                     # (om3com has set round 7's)
J.RUNS = Path(os.environ.get("OC_RUNS", WORK / "oc1_runs/mame"))
J.OUT = Path(os.environ.get("OC_OUT", WORK / "oc1_runs/out"))
B, G1, G2, G3, G4, G7 = C7.B, C7.G1, C7.G2, C7.G3, C7.G4, C7.G7
G8 = Path(os.environ.get("OC3_OUT", B / "r8"))
BANK, OWN4, OWN5, OWN7, PAGE_CELLS = C7.BANK, C7.OWN4, C7.OWN5, C7.OWN7, C7.PAGE_CELLS
flip, pack, unpack, equates, vram_rows, zx, streams = C7.flip, C7.pack, C7.unpack, C7.equates, C7.vram_rows, C7.zx, C7.streams
OWN8 = OWN4 + 9 * PAGE_CELLS                    # round 8's own cells: from page 9 on (round 7's are pages 7 and 8)

CX0, CX1, CY0, CY1 = 256, 512, 256, 1008        # the camera's range
WX0, WY0, COLS, ROWS = 256, 256, 64, 128        # the world's box: 64 names by 128 rows of 8
BOSS_CX = 384                                   # the boss point: camera y 256 and x 384 or more
FLOORS = tuple(range(1152, 383, -128))          # the floors' tops (world y) from 1F's ceiling up: a floor is 128 px
CLEAR = ("n8n", "n8q")                          # oc1's first two runs
ALL = CLEAR + ("n8t", "n8f", "n8r", "n8p", "n8x", "n8b", "n8l", "n8u", "n8ka", "n8kb")        # what the maker measures (its choices follow them)
EVERY = ("n8f", "n8n", "n8l", "n8r", "n8t", "n8p", "n8q", "n8ka", "n8u", "n8w", "n8x", "n8w3", "n8kb", "n8b", "n8d5", "n8d4", "n8d1", "n8d2", "n8d6", "n8d3",
         "n8go", "n8o")                         # what the checks look at: all of oc1's but n8e and n8i, which play through rounds 9 and 7 too
J.TYPES.clear()
J.TYPES.update({0x01: "thug $01", 0x0E: "explosion $0E", 0x0F: "sniper $0F", 0x11: "bar $11", 0x17: "spike $17", 0x18: "laser $18",
                0x1C: "robot $1C", 0x1D: "thrower $1D", 0x1E: "grenade $1E", 0x1F: "turret $1F", 0x2A: "robot $2A", 0x2B: "thug $2B",
                0x2C: "ED-209 $2C"})
OLIVE, ED = 0x2A, 0x2C
BOSSES = (OLIVE, ED)


def runs(names=None):
    """The runs of oc1's that are there, in the order asked for (default: ALL)."""
    return [n for n in names or ALL if all((J.RUNS / n / f).exists() for f in ("v9k_sprites.txt", "trace.txt", "jy_own.txt"))]


_pal = None


def pal():
    """Map 6's palette (1,024 x 3, 8 bits a channel)."""
    global _pal
    if _pal is None:
        _pal = V.load_palette(J.RUNS / CLEAR[0], 40).astype(np.int64)
    return _pal


def world(which):
    """jycom.world for a map that reaches down to y 1280 (jycom's own array ends at 1024): 1,536 x 1,024 palette numbers."""
    if ("w", which) not in J._gfx:
        grid, box = V.tile_words(J.prog(), J.STAGE, which)
        base = V.REGIONS[V.TABLES[which][2]][2]
        x0, y0, x1, y1 = box
        g = grid[y0 // 16:y1 // 16, x0 // 16:x1 // 16]
        t = J.tiles(which)
        pens = t[(g & 0xFFF) % len(t)].transpose(0, 2, 1, 3).reshape(g.shape[0] * 16, g.shape[1] * 16).astype(np.int64)
        pals = np.repeat(np.repeat(g >> 12, 16, 0), 16, 1)
        w = np.full((1536, 1024), -1, np.int64)
        num = base + pals * 16 + pens
        w[y0:y1, x0:x1] = np.where(pens > 0, num, -1) if which == "front" else num
        blk = np.repeat(np.repeat(grid[:96, :64], 16, 0), 16, 1)
        J._gfx[("w", which)] = (w, box, blk)
    return J._gfx[("w", which)]


J.world = world
for _m in (C7, C3):                             # (the modules of rounds 7 and 5 that are used here ask theirs)
    _m.pal, _m.runs = pal, runs


def stretch(tr):
    """oc1's name for a tick of a trace (the floors by his height, then the fight)."""
    b = [o for o in tr["objs"].values() if o["type"] in BOSSES]
    if b:
        return "R" if any(not o["dying"] for o in b) else "G"
    if tr["t02"]:
        return "G"
    if tr["bp"] or tr["boss"]:
        return "P"
    y = tr["y"]
    return "1F" if y > 1144 else "2F" if y > 1016 else "3F" if y > 888 else "4F" if y > 760 else "5F" if y > 632 else "6F" if y > 488 else "7F"


def frame_cells(typ, frame, face=False, obj_pal=0):
    """A type's frame as cells (code, palette, flip x, flip y, dx, dy, blink) from the object's place, the arcade's order (back first)."""
    return C3.frame_cells(typ, frame, face, obj_pal)


def progress(msg):
    import time
    f = WORK / "oc3_runs/progress.txt"
    if f.parent.exists():
        with open(f, "a") as fh:
            fh.write(time.strftime("%H:%M ") + msg + "\n")
