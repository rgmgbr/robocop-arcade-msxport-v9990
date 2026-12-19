#!/usr/bin/env python3
"""nf3com.py: what step nf3's tools share (the arcade's round 5, the narcotics factory: the code's map 3, as the V9990's data;
2026-12-19).

Round 4's shared module (tools/v9k/jy3/jy3com.py: the arcade's set and program, MAME's captures, the cells' helpers) set to map 3,
the folders, the records that stand on the map for good (the flights, the rail), the camera, and round 4's own data, which round 5
shares: its head (the records, the banks 1 to 3) and its cells.

Cells everywhere here: 16 x 16 arrays of a bank's pens, 0 transparent; a key's flips as on the other maps (bit 1 x, bit 0 y)."""
import os
import struct
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
for _p in (ROOT / "tools/v9k/nf3", ROOT / "tools/v9k/jy3"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import jy3com as C4  # noqa: E402

J, V, MK, RC, zx0 = C4.J, C4.V, C4.MK, C4.RC, C4.zx0
J.STAGE = 3
WORK = Path(os.environ.get("NF_WORK", Path.home() / "msxports-work/v9k"))
J.RUNS = Path(os.environ.get("NF_RUNS", WORK / "nf1_runs/mame"))
J.OUT = Path(os.environ.get("NF_OUT", WORK / "nf1_runs/out"))
B, G1, G2, G4 = C4.B, C4.G1, C4.G2, C4.G4
G3 = Path(os.environ.get("NF3_OUT", B / "game3"))
BANK, OWN4 = C4.BANK, C4.OWN4
flip, pack, unpack, equates, vram_rows, zx, streams = C4.flip, C4.pack, C4.unpack, C4.equates, C4.vram_rows, C4.zx, C4.streams
PAGE_CELLS = 127                                # own cells a page: 16 KB less its first 64 bytes
PAL_DUMP = Path(os.environ.get("NF_PAL", WORK / "nf3_runs/pal"))        # map 3's palette until a run of nf1's is there

# the arcade's spawn records that only draw (tools/spawnlist.py --stage 3): (type, variant, x, y)
FLIGHTS = ((0x0A, 133, 359, 799), (0x0A, 4, 671, 919), (0x0A, 133, 359, 671), (0x0A, 6, 703, 647), (0x0A, 133, 871, 671), (0x0A, 133, 1127, 543))
RAIL = (0x15, 1, 1687, 479)
LATE = FLIGHTS[3]                               # the broken one: the arcade spawns it when the window's right edge passes x 639 two floors up
#                                                 (its trigger), and it does not show on the floor y 880, whose window reaches it
LATE_CAM = (384, 512)                           # so: there once the camera has been at x 384 or more with y 512 or less
CX0, CX1, CY0, CY1 = 256, 1536, 256, 768        # the camera's range
WX0, WY0, COLS, TCOLS = 256, 256, 192, 96       # the world's box: x 256-1791 (names, tiles of 16), y 256-1023
X_HIGH = 1024                                   # from this x on a column holds the world's y 256-767, before it 512-1023
CLEAR = ("n5n", "n5q")                          # nf1's first two runs: the clear walk, the quiet walk
ALL = CLEAR + ("n5x", "n5s", "n5s3", "n5u", "n5w", "n5c", "n5c3", "n5p", "n5kl", "n5kr", "n5ku", "n5d1", "n5d2", "n5d3", "n5d4", "n5d5", "n5d6", "n5d7",
               "n5go", "n5o", "n5r")            # the runs that the records, the colours and the store's order stand on (tools/v9k/map3.mk tells what each shows)
LATER = ("n5b3", "n5f", "n5y", "n5z")          # nf1's last four, made after the records: only the proof and the lines' count take them


def runs(names=None):
    """The runs of nf1's that are there, in the order asked for (default: ALL)."""
    return [n for n in names or ALL if all((J.RUNS / n / f).exists() for f in ("v9k_sprites.txt", "trace.txt"))]


_pal = None


def pal():
    """Map 3's palette (1,024 x 3, 8 bits a channel)."""
    global _pal
    if _pal is None:
        for n in CLEAR:
            f = J.RUNS / n / "v9k_pal_00040.bin"
            if f.exists():
                _pal = V.load_palette(J.RUNS / n, 40).astype(np.int64)
                break
        else:
            from levelmap import palette
            _pal = palette((PAL_DUMP / "frame_pal.bin").read_bytes(), (PAL_DUMP / "frame_palx.bin").read_bytes()).astype(np.int64)
    return _pal


def frame_cells(typ, frame, face=False, obj_pal=14):
    """A type's frame as cells (code, palette, flip x, flip y, dx, dy, blink) from the object's place, the arcade's order (back first)."""
    from enemy_frames import frame_set
    n = len(J.cells())
    cl = MK.mxc06_cells(MK.enemy_ents(J.prog(), frame_set(J.prog(), typ)[frame - 1], bool(face), obj_pal), 0, 0)
    return [(c[0] % n,) + c[1:] for c in cl if (J.cells()[c[0] % n] != 0).any()]


def scenery_cells(rec):
    """A drawing record's cells (type $0A: the variant's low bits its frame, bit 7 mirrored; $15: frame 1) at their world places."""
    typ, v, x, y = rec
    f, m = (v & 0x7F, v >> 7) if typ in (0x0A, 0x0B) else (1, 0)
    return [(c, p, fx, fy, x + dx, y + dy, b) for c, p, fx, fy, dx, dy, b in frame_cells(typ, f, m)]


def box_of(rec):
    """The box of a drawing record's cells in the world: x0, y0, x1, y1."""
    cs = scenery_cells(rec)
    return min(c[4] for c in cs), min(c[5] for c in cs), max(c[4] for c in cs) + 16, max(c[5] for c in cs) + 16


def put(img, cs):
    """Cells drawn into an image of palette numbers (world places), the later ones in front."""
    for c, p, fx, fy, x, y, b in cs:
        q = V.cell_pens(J.cells(), c, fx, fy)
        t = img[y:y + 16, x:x + 16]
        t[q > 0] = 256 + 16 * p + q[q > 0].astype(np.int64)
    return img


_world = {}


def walls(rail=True):
    """The tile layer's world as palette numbers (1024 x 2304; -1: no block), with the rail $15 drawn into it."""
    if ("w", rail) not in _world:
        w = J.world("front")[0].copy()
        _world[("w", rail)] = put(w, scenery_cells(RAIL)) if rail else w
    return _world[("w", rail)]


def flights(late=True):
    """The six flights' world, the same form (-1: nothing); late False: without the broken one."""
    if ("f", late) not in _world:
        w = np.full((1024, 2304), -1, np.int64)
        for r in FLIGHTS:
            if late or r != LATE:
                put(w, scenery_cells(r))
        _world[("f", late)] = w
    return _world[("f", late)]


def ring(img):
    """A world image (1024 x 2304) as the V9990's ring holds it: 512 lines x 1,536: line = y modulo 512, x from WX0; the place a column has
    in the world by its x (X_HIGH)."""
    lo = img[512:1024, WX0:X_HIGH]
    hi = np.concatenate([img[512:768, X_HIGH:WX0 + 8 * COLS], img[256:512, X_HIGH:WX0 + 8 * COLS]])
    return np.concatenate([lo, hi], 1)


class Map4:
    """Round 4's head: its records as pieces (pixels, bank, MXC06's flash, ox, oy), by ENTAB number or record number; its stores."""

    def __init__(self):
        self.E, self.O = equates(G4 / "v9k.inc"), equates(G4 / "v9k4.inc")
        self.h = (G4 / "v9h.bin").read_bytes()
        E = self.E
        self.ent = struct.unpack_from(f"<{BANK // 2}H", self.h, E["V9_ENTAB_B"] * BANK)
        self.keys = struct.unpack_from(f"<{E['V9_NKEY']}H", self.h, E["V9_STK_B"] * BANK)
        self.store = C4.stores()
        own = (G4 / "cells4.bin").read_bytes()
        for k in range(len(own) // 128):
            self.store[OWN4 + k] = own[128 * k:128 * k + 128]
        self.n_own = len(own) // 128
        self.pages = -(-self.n_own // PAGE_CELLS)                  # round 4's streams of cells
        ety = self.h[E["V9_ETYPE"]:E["V9_ETYPE"] + 256]
        self.ety = {t: (ety[4 * t] | ety[4 * t + 1] << 8, ety[4 * t + 2], ety[4 * t + 3]) for t in range(64) if ety[4 * t + 3] & 0x80}

    def banks(self):
        return np.frombuffer(self.h[self.E["V9_PAL"]:self.E["V9_PAL"] + 192], np.uint8).reshape(4, 16, 3).astype(np.int64)

    def rec(self, r):
        b, a = struct.unpack_from("<BH", self.h, self.E["V9_INDEX_B"] * BANK + 3 * r)
        at = b * BANK + a - 0x8000
        out = []
        for i in range(self.h[at]):
            w, ox, oy = struct.unpack_from("<Hbb", self.h, at + 1 + 4 * i)
            k = self.keys[w & 0xFFF]
            out.append((flip(unpack(self.store[k >> 2]), k & 3), {0: 2, 0x1000: 3, 0x4000: 1, 0x5000: 0}[w & 0x5000], bool(w & 0x2000), ox, oy))
        return out

    def table(self, name, n):
        return [None if v == 0xFFFF else v for v in struct.unpack_from(f"<{n}H", self.h, self.E[name])]


PLACES = ("street", "880", "752w", "624w", "752e", "624e", "top", "roof")      # the way's stretches, by the ground he stands on


def place(cx, cy):
    """The stretch of the way that a camera shows."""
    if cx >= 1312 and cy < 320:
        return "roof"
    if cy < 320:
        return "top"
    if cy > 696:
        return "street"
    if cy > 576:
        return "880"
    if cy > 448:
        return "752w" if cx < 386 else "752e"
    return "624w" if cx < 647 else "624e"


def progress(msg):
    import time
    f = WORK / "nf3_runs/progress.txt"
    if f.parent.exists():
        with open(f, "a") as fh:
            fh.write(time.strftime("%H:%M ") + msg + "\n")
