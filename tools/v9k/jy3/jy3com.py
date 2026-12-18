#!/usr/bin/env python3
"""jy3com.py: what step jy3's tools share (map 4, the junk yard, as the V9990's data; 2026-12-18).

Imports jy1's reader of the arcade (tools/v9k/jy1/jycom.py: the set, the program, the map's worlds, MAME's captures), map
1's emitters (tools/v9k/mkv9game.py) and the re-cut (tools/v9k/v9recut.py), and holds the folders, the cells' helpers
and the stores of maps 1 and 2.

Cells everywhere here: 16 x 16 arrays of a bank's pens, 0 transparent; a key's flips as maps 1 and 2 have them (bit 1 x,
bit 0 y)."""
import os
import re
import struct
import sys
from pathlib import Path

import numpy as np

os.environ["V9K_MAP"] = "2"                     # v9conv: a camera that moves in y (its own worlds are not used here)
ROOT = Path(__file__).resolve().parents[3]
for _p in (ROOT / "tools/v9k/jy3", ROOT / "tools/v9k/jy1", ROOT / "tools/v9k", ROOT / "tools"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import jycom as J  # noqa: E402

V = J.V
_keep = V.CAM_Y                                 # (m2fcommon.mkv9game) map 1's generator reads CAM_Y while it is imported
V.CAM_Y = 0 if _keep is None else _keep
import mkv9game as MK  # noqa: E402
V.CAM_Y = _keep
import v9recut as RC  # noqa: E402
import zx0  # noqa: E402

B = ROOT / "build" / "v9k"
G1, G2, M2F = B / "game", B / "game2", B / "map2_m2f"
G4 = Path(os.environ.get("JY3_OUT", B / "game4"))
OWN2, OWN4 = 2048, 4096                         # the first own cell of map 2 and of map 4
BANK = 8192
GANTRY = set(range(0x4DD, 0x4E3))               # the press's fixed part (arcade.md, section 4); $4E3-$4E7 move
PRESS_X = (807, 919)                            # the two presses' anchors
CX0, CX1, CY0, CY1 = 256, 1792, 368, 512        # the camera's range
RUNS = ("j4n", "j4q", "j4h", "j4s", "j4c", "j4x", "j4w")
MORE = ("j4b", "j4p", "j4f", "j4d1", "j4d2", "j4d3", "j4d4", "j4d5", "j4go")       # the boss's other order, the slab, the fist, five deaths, the game over


def flip(px, f):
    if f & 2:
        px = px[:, ::-1]
    if f & 1:
        px = px[::-1, :]
    return np.ascontiguousarray(px)


def unpack(cb):
    a = np.frombuffer(cb, np.uint8)
    return np.stack([a >> 4, a & 15], 1).reshape(16, 16)


def pack(px):
    p = np.asarray(px, np.uint8).reshape(-1, 2)
    return bytes((p[:, 0] << 4 | p[:, 1]).astype(np.uint8))


def equates(path):
    e = {}
    for ln in Path(path).read_text().splitlines():
        m = re.match(r"^(\w+):\s*equ\s+(.+?)\s*(;.*)?$", ln)
        if m:
            v = m.group(2)
            try:
                e[m.group(1)] = int(v[:-1], 16) if v.lower().endswith("h") else int(v, 0)
            except ValueError:
                pass
    return e


def stores():
    """{cell id: 128 bytes} of maps 1 and 2 (build/v9k/game's v9c1-4.bin from 0, game2's v9c5-7.bin from 2048)."""
    out = {}
    for base, d, first, n in ((0, G1, 1, 4), (OWN2, G2, 5, 3)):
        at = base
        for i in range(first, first + n):
            f = d / f"v9c{i}.bin"
            if f.exists():
                b = f.read_bytes()
                for k in range(len(b) // 128):
                    out[at + k] = b[128 * k:128 * k + 128]
                at += len(b) // 128
    return out


def by_pixels(store):
    """{a cell's shown pixels: (id, flips)} for every flip, the lowest id first."""
    out = {}
    for cid in sorted(store):
        px = unpack(store[cid])
        for f in range(4):
            out.setdefault(flip(px, f).tobytes(), (cid, f))
    return out


def vram_rows(pats):
    """Patterns (8 x 8 pens) as P1's image: pattern n at row n // 32 (1 KiB), line y: 128 y + 4 (n % 32), the left
    pixel high."""
    out = bytearray(((len(pats) + 31) // 32) * 1024)
    for i, p in enumerate(pats):
        base = (i // 32) * 1024 + (i % 32) * 4
        for y in range(8):
            for k in range(4):
                out[base + 128 * y + k] = int(p[y, 2 * k]) << 4 | int(p[y, 2 * k + 1])
    return bytes(out)


def zx(data):
    z = zx0.pack(data, max_offset=16384)
    assert zx0.unpack(z) == data
    return z


def streams(data, room=BANK, row=1024):
    """data as ZX0 streams of at most room bytes packed, each of whole VRAM rows: [(stream, raw bytes)]."""
    out, at = [], 0
    while at < len(data):
        n = min(len(data) - at, 32 * row)
        z = zx(data[at:at + n])
        while len(z) > room:
            n = max(row, (int(n * room / len(z) * 0.98) // row) * row) if n > row else 0
            assert n, "one row past the room"
            z = zx(data[at:at + n])
        out.append((z, n))
        at += n
    return out


def progress(msg):
    import time
    f = Path.home() / "msxports-work/v9k/jy3_runs/progress.txt"
    if f.parent.exists():
        with open(f, "a") as fh:
            fh.write(time.strftime("%m-%d %H:%M ") + msg + "\n")
