#!/usr/bin/env python3
"""om3com.py: what step om3's tools share (the arcade's round 7, the OMNI headquarters: the code's map 5, as the V9990's data; 2026-12-22).

Round 5's shared module (tools/v9k/nf3/nf3com.py, and round 4's behind it) set to round 7: the folders, om1's runs, the palette, the records
that stand on the map for good (the two stair flights), the camera, the stretches, the worlds of the two layers.

Cells everywhere here: 16 x 16 arrays of a bank's pens, 0 transparent; a key's flips as on the other maps (bit 1 x, bit 0 y)."""
import os
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
for _p in (ROOT / "tools/v9k/om3", ROOT / "tools/v9k/nf3", ROOT / "tools/v9k/jy3", ROOT / "tools/v9k/m2d"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import nf3com as C3  # noqa: E402

C4 = C3.C4
J, V, MK, RC, zx0 = C4.J, C4.V, C4.MK, C4.RC, C4.zx0
WORK = Path(os.environ.get("OM_WORK", Path.home() / "msxports-work/v9k"))
J.STAGE = 5                                     # (nf3com has set round 5's)
J.RUNS = Path(os.environ.get("OM_RUNS", WORK / "om1_runs/mame"))
J.OUT = Path(os.environ.get("OM_OUT", WORK / "om1_runs/out"))
B, G1, G2, G3, G4 = C4.B, C4.G1, C4.G2, C4.B / "game3", C4.G4
G7 = Path(os.environ.get("OM3_OUT", B / "r7"))
BANK, OWN4 = C4.BANK, C4.OWN4
flip, pack, unpack, equates, vram_rows, zx, streams = C4.flip, C4.pack, C4.unpack, C4.equates, C4.vram_rows, C4.zx, C4.streams
PAGE_CELLS = C3.PAGE_CELLS                      # own cells a page: 16 KB less its first 64 bytes
OWN5 = OWN4 + 5 * PAGE_CELLS                    # round 5's own cells: pages 5 and 6 (cells3_0, cells3_1), after round 4's five
OWN7 = OWN4 + 7 * PAGE_CELLS                    # round 7's: from page 7 on (cells7_0 ...)

FLIGHTS = ((0x0A, 7, 983, 431), (0x0A, 135, 1495, 431))        # the arcade's records that only draw: (type, variant, x, y); bit 7: mirrored
CX0, CX1, CY = 256, 1536, 256                   # the camera: x from .. to, y always
WX0, WY0, COLS, ROWS = 256, 256, 192, 32        # the front's box: 192 columns of 8, world y 256-511
BWY = 256                                       # the back's world y (its scroll never changes)
BOSS_X, BOSS_Y = (1632, 1856), 479              # the boss's places: x by steps of 16, y
R0, R1 = J.WIN0, J.WIN0 + J.WINH                # the window's raster lines
CLEAR = ("n7n", "n7q")                          # om1's first two runs
ALL = CLEAR + ("n7t", "n7s", "n7f", "n7r", "n7p", "n7x", "n7kr", "n7w2", "n7w3", "n7rf", "n7d1", "n7d2", "n7d3", "n7d4", "n7d5", "n7d6", "n7go", "n7o")
STRETCH = "ABCDEFG"
J.TYPES.clear()
J.TYPES.update({0x01: "thug $01", 0x02: "gunman $02", 0x08: "trooper $08", 0x0A: "flight $0A", 0x0E: "explosion $0E", 0x0F: "sniper $0F",
                0x17: "spike $17", 0x19: "police car $19", 0x1B: "scenery $1B", 0x1C: "robot $1C", 0x1D: "thrower $1D", 0x1E: "grenade $1E",
                0x1F: "turret $1F", 0x2B: "thug $2B", 0x2D: "boss $2D"})
BOSS = 0x2D


def runs(names=None):
    """The runs of om1's that are there, in the order asked for (default: ALL)."""
    return [n for n in names or ALL if all((J.RUNS / n / f).exists() for f in ("v9k_sprites.txt", "trace.txt"))]


_pal = None


def pal():
    """Map 5's palette (1,024 x 3, 8 bits a channel)."""
    global _pal
    if _pal is None:
        _pal = V.load_palette(J.RUNS / CLEAR[0], 40).astype(np.int64)
    return _pal


C3.pal, C3.runs = pal, runs                     # (round 5's modules that are used here ask theirs)


def back_x(cx):
    """The back's x register from the front's (arcade.md, a)."""
    return (cx >> 2) + 192


def stretch(tr):
    """om1's letter for a tick of a trace."""
    cx = tr["cx"]
    if cx >= CX1:
        b = [o for o in tr["objs"].values() if o["type"] == BOSS]
        return "F" if b and not b[0]["dying"] else "G" if b or tr["boss"] or tr["t02"] else "E"
    return "A" if cx < 608 else "B" if cx < 832 else "C" if cx < 1392 else "D"


def frame_cells(typ, frame, face=False, obj_pal=0):
    """A type's frame as cells (code, palette, flip x, flip y, dx, dy, blink) from the object's place, the arcade's order (back first)."""
    return C3.frame_cells(typ, frame, face, obj_pal)


def flight_cells(rec):
    """A stair flight's cells at their world places, the arcade's order."""
    typ, v, x, y = rec
    return [(c, p, fx, fy, x + dx, y + dy, b) for c, p, fx, fy, dx, dy, b in frame_cells(typ, v & 0x7F, v >> 7, 0)]


_world = {}


def front(flights=True):
    """The front's world as palette numbers (1024 x 2304; -1: transparent), with the two flights drawn into it."""
    if ("f", flights) not in _world:
        w = J.world("front")[0].copy()
        for r in FLIGHTS if flights else ():
            C3.put(w, flight_cells(r))
        _world[("f", flights)] = w
    return _world[("f", flights)]


def flights_alone():
    """The flights' own pixels, the same form (-1: none)."""
    if "a" not in _world:
        w = np.full((1024, 2304), -1, np.int64)
        for r in FLIGHTS:
            C3.put(w, flight_cells(r))
        _world["a"] = w
    return _world["a"]


def back():
    return J.world("back")[0]


def arena():
    """The boss's place, front over back, as the camera shows it from (1536, 256): 256 x 256 palette numbers from world y 256 on."""
    f, bx = front()[WY0:WY0 + 256, CX1:CX1 + 256], back_x(CX1)
    return np.where(f >= 0, f, back()[BWY:BWY + 256, bx:bx + 256])


def progress(msg):
    import time
    f = WORK / "om3_runs/progress.txt"
    if f.parent.exists():
        with open(f, "a") as fh:
            fh.write(time.strftime("%H:%M ") + msg + "\n")
