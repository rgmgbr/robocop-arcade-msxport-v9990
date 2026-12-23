#!/usr/bin/env python3
"""ot3com.py: what step ot3's tools share (the arcade's round 9, the OMNI tower: the code's map 7, as the V9990's data; 2026-12-23).

Round 8's shared module (tools/v9k/oc3/oc3com.py, and rounds 7's, 5's and 4's behind it) set to round 9: the folders, ot1's runs, the palette, the
world, the camera, the stretches.

The world is an L: the shaft (x 256-511, y 512-1791, 32 x 160 names) and the top row over it (x 256-1023, y 256-511, 96 x 32 names).

Cells everywhere here: 16 x 16 arrays of a bank's pens, 0 transparent; a key's flips as on the other maps (bit 1 x, bit 0 y)."""
import os
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
for _p in (ROOT / "tools/v9k/ot3", ROOT / "tools/v9k/oc3", ROOT / "tools/v9k/om3", ROOT / "tools/v9k/nf3", ROOT / "tools/v9k/jy3", ROOT / "tools/v9k/m2d"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import oc3com as C8  # noqa: E402

C7, C3, C4 = C8.C7, C8.C3, C8.C4
J, V, MK, RC, zx0 = C8.J, C8.V, C8.MK, C8.RC, C8.zx0
WORK = Path(os.environ.get("OT_WORK", Path.home() / "msxports-work/v9k"))
J.STAGE = 7                                     # (oc3com has set round 8's)
J.RUNS = Path(os.environ.get("OT_RUNS", WORK / "ot1_runs/mame"))
J.OUT = Path(os.environ.get("OT_OUT", WORK / "ot1_runs/out"))


def world(which):
    """jycom.world for this map, which reaches down to y 1792: 1,792 x 1,280 palette numbers."""
    if ("w", which) not in J._gfx:
        grid, box = V.tile_words(J.prog(), J.STAGE, which)
        base = V.REGIONS[V.TABLES[which][2]][2]
        x0, y0, x1, y1 = box
        g = grid[y0 // 16:y1 // 16, x0 // 16:x1 // 16]
        t = J.tiles(which)
        pens = t[(g & 0xFFF) % len(t)].transpose(0, 2, 1, 3).reshape(g.shape[0] * 16, g.shape[1] * 16).astype(np.int64)
        pals = np.repeat(np.repeat(g >> 12, 16, 0), 16, 1)
        w = np.full((1792, 1280), -1, np.int64)
        num = base + pals * 16 + pens
        w[y0:y1, x0:x1] = np.where(pens > 0, num, -1) if which == "front" else num
        blk = np.repeat(np.repeat(grid[:112, :80], 16, 0), 16, 1)
        J._gfx[("w", which)] = (w, box, blk)
    return J._gfx[("w", which)]


J.world = world
B, G1, G2, G3, G4, G7, G8 = C8.B, C8.G1, C8.G2, C8.G3, C8.G4, C8.G7, C8.G8
G9 = Path(os.environ.get("OT3_OUT", B / "r9"))
BANK, OWN4, OWN5, OWN7, OWN8, PAGE_CELLS = C8.BANK, C8.OWN4, C8.OWN5, C8.OWN7, C8.OWN8, C8.PAGE_CELLS
flip, pack, unpack, equates, vram_rows, zx, streams = C8.flip, C8.pack, C8.unpack, C8.equates, C8.vram_rows, C8.zx, C8.streams
OWN9 = OWN4 + 11 * PAGE_CELLS                   # round 9's own cells: from page 11 on (round 8's are pages 9 and 10)

CX0, CX1, CY0, CY1 = 256, 768, 256, 1520        # the camera's range: x over 256 on the top row alone; it begins at y 1520
WX0, WY0 = 256, 256                             # the world's box: the shaft 32 names by 192 rows of 8 (y 256-1791), the row 96 names by 32 rows
SHAFT_COLS, ROWS, ROW_COLS, ROW_ROWS = 32, 192, 96, 32
ROW_CY = 256                                    # the camera's y on the top row
BOSS_CX = 512                                   # the boss point: the first tick with the camera's x here or over it stops the camera
LOCK_CX = 515                                   # the one place where it stops in this edition (the arcade: 515 in 20 of ot1's 21 walks, 514 in one, n9n)
MEN_CX = 320                                    # the camera's x on the top row from which banks 3 and 1 have the two men's colours (they come at 464)
MEN_GONE = 40                                   # ticks after the lock: the men's last pixel has gone at 32, the robot's first comes at 49: bank 3 changes between them
CLEAR = ("n9n", "n9q")                          # ot1's first two runs
ALL = CLEAR + ("n9t", "n9u", "n9r", "n9l", "n9f", "n9k", "n9kn", "n9kb")        # what the maker measures (its choices follow them)
EVERY = ("n9f", "n9l", "n9n", "n9q", "n9k", "n9t", "n9u", "n9r", "n9kn", "n9kb", *(f"n9d{k}" for k in range(1, 11)), "n9go", "n9o")
#                                                 what the checks look at: all of ot1's but n9e and n9i, which play into the ending and through round 8
J.TYPES.clear()
J.TYPES.update({0x01: "thug $01", 0x0E: "explosion $0E", 0x11: "bar $11", 0x17: "spike $17", 0x18: "laser $18", 0x1C: "robot $1C", 0x1D: "thrower $1D",
                0x1E: "grenade $1E", 0x1F: "turret $1F", 0x25: "ED-209 $25", 0x26: "missile $26", 0x27: "kidnapper $27", 0x28: "president $28"})
BIG, MISSILE, KID, PRES = 0x25, 0x26, 0x27, 0x28
_pal = None


def runs(names=None):
    """The runs of ot1's that are there, in the order asked for (default: ALL)."""
    return [n for n in names or ALL if all((J.RUNS / n / f).exists() for f in ("v9k_sprites.txt", "trace.txt", "jy_own.txt", "keys.txt"))]


def pal():
    """Map 7's palette (1,024 x 3, 8 bits a channel)."""
    global _pal
    if _pal is None:
        _pal = V.load_palette(J.RUNS / CLEAR[0], 40).astype(np.int64)
    return _pal


for _m in (C8, C7, C3):                         # (the modules of rounds 8, 7 and 5 that are used here ask theirs)
    _m.pal, _m.runs = pal, runs
frame_cells = C8.frame_cells


def stretch(tr):
    """A tick's place in the round: the shaft by floors of 128 px from the ground up (S0-S8), the top row before the boss point (W), the fight (B), after it (E)."""
    if tr["y"] > 520:
        return f"S{min(9, (1664 - tr['y']) // 128 + 1)}" if tr["y"] <= 1664 else "S0"
    if any(o["type"] == BIG for o in tr["objs"].values()):
        return "B"
    return "E" if tr.get("t02") else "W"


def progress(msg):
    import time
    f = WORK / "ot3_runs/progress.txt"
    if f.parent.exists():
        with open(f, "a") as fh:
            fh.write(time.strftime("%H:%M ") + msg + "\n")
