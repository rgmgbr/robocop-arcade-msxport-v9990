#!/usr/bin/env python3
"""Step bn1: the arcade's shooting bonus round from tools/v9k/bn1/bn1.lua's runs, and a model of MAME's picture.

Run(folder): the records of bn1.bin and bn1.txt (a record a frame: the text layer's RAM, the sprite buffer, the tile
layer's RAM, the palette, the bonus round's variables and objects) and the snapshots beside them.
picture(rec, ...): MAME's dec0 picture (256 x 240; raster lines 8-247) drawn from a record: the tile layer opaque, the
sprites in the buffer's order (later ones over earlier ones), the text layer's pens 1-15 on top.
"""
import re
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

TOOLS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(TOOLS))
sys.path.insert(0, str(TOOLS / "v9k"))
from levelmap import REGIONS, decode_tiles, palette  # noqa: E402
from msxhud import char_ROM, char_pens  # noqa: E402
from robocop_frames import sprite_cells  # noqa: E402
import v9conv as V  # noqa: E402

REC = 5 * 0x800 + 0x40 + 0x300 + 0x20
OBJ0 = 0xFF8FC0
VAR0 = 0xFFB4C0


class Gfx:
    """The arcade's characters, 16 x 16 tiles (tiles1) and sprite cells as pens."""

    def __init__(self, zip_path):
        rom = char_ROM(str(zip_path))
        n = len(rom) // 32
        q = len(rom) // 4
        p = np.frombuffer(rom, np.uint8).reshape(4, n, 8)
        self.chars = np.zeros((n, 8, 8), np.uint8)
        for k, bit in enumerate((3, 1, 2, 0)):     # (MAME's charlayout: planes 0/4, 2/4, 1/4, 3/4 from the high bit down;
            self.chars |= np.unpackbits(p[k][:, :, None], axis=2) << bit     # tools/msxhud.py char_pens has 1 and 2 swapped)
        assert q == n * 8
        self.tiles = decode_tiles(V.region(zip_path, "tiles1"))
        self.cells = sprite_cells(Path(zip_path))


class Run:
    def __init__(self, folder):
        self.dir = Path(folder)
        self.raw = np.memmap(self.dir / "bn1.bin", np.uint8, "r")
        self.n = len(self.raw) // REC
        self.raw = self.raw[:self.n * REC].reshape(self.n, REC)
        self.lines, self.snaps, self.snd, self.b0 = [], {}, [], None
        for ln in open(self.dir / "bn1.txt"):
            p = ln.split()
            if p[0] == "r":
                self.lines.append(p)
            elif p[0] == "snap" and len(p) == 4:
                self.snaps[int(p[3])] = int(p[1])
            elif p[0] == "snd":
                self.snd.append((int(p[2]), int(p[3], 16)))
            elif p[0] == "b0":
                self.b0 = int(p[2])
        self.f0 = int(self.lines[0][3])
        self.n = min(self.n, len(self.lines))

    def idx(self, frame):
        return frame - self.f0

    def frame(self, i):
        return self.f0 + i

    def words(self, i, at, n):
        return np.frombuffer(self.raw[i, at:at + 2 * n].tobytes(), ">u2").astype(np.int64)

    def text(self, i):
        return self.words(i, 0, 0x400).reshape(32, 32)

    def sprites(self, i):
        return self.words(i, 0x800, 0x400).reshape(-1, 4)

    def tilemap(self, i):
        return self.words(i, 0x1000, 0x400)

    def pal(self, i):
        return palette(self.raw[i, 0x1800:0x2000].tobytes(), self.raw[i, 0x2000:0x2800].tobytes())

    def var(self, i, a):
        o = 0x2800 + a - VAR0
        return int(self.raw[i, o]) << 8 | int(self.raw[i, o + 1])

    def byte(self, i, a):
        if a >= VAR0:
            return int(self.raw[i, 0x2800 + a - VAR0])
        if a >= OBJ0 and a < OBJ0 + 0x300:
            return int(self.raw[i, 0x2840 + a - OBJ0])
        return int(self.raw[i, 0x2B40 + a - 0xFFB210])

    def obj(self, i, a):
        o = 0x2840 + a - OBJ0
        return int(self.raw[i, o]) << 8 | int(self.raw[i, o + 1])

    def line(self, i):
        p = self.lines[i]
        return dict(zip(p[2::2], p[3::2]))

    def snap(self, frame):
        return np.array(Image.open(self.dir / "snap" / "robocop" / f"{self.snaps[frame]:04d}.png").convert("RGB"))


def entries(words):
    """The sprite buffer's entries on (MAME's deco_mxc06 draw_sprites: an entry w columns wide takes w slots)."""
    out, i = [], 0
    while i < len(words):
        w0, code, w2 = int(words[i, 0]), int(words[i, 1]), int(words[i, 2])
        w = 1 << ((w0 >> 9) & 3)
        if w0 & 0x8000:
            out.append((w0, w2, [int(words[i + k, 1]) if i + k < len(words) else code for k in range(w)]))
        i += w
    return out


def cells_of(words):
    """[(code, colour, fx, fy, x, y)] in draw order, x and y in MAME's picture (its line 0 = raster line 8)."""
    out = []
    for c, p, fx, fy, x, y in V.cells_of(entries(words)):
        out.append((int(c), int(p), fx, fy, int(x), int(y) - 8))
    return out


def draw_cells(img, own, cells, gfx, pal, tag=None):
    for n, (code, p, fx, fy, x, y) in enumerate(cells):
        c = V.cell_pens(gfx.cells, code, fx, fy)
        for dx in (0, ) if -16 < x < 256 else ():
            y0, y1, x0, x1 = max(0, y), min(240, y + 16), max(0, x), min(256, x + 16)
            if y0 >= y1 or x0 >= x1:
                continue
            sub = c[y0 - y:y1 - y, x0 - x:x1 - x]
            m = sub > 0
            img[y0:y1, x0:x1][m] = pal[256 + p * 16 + sub[m].astype(np.int64)]
            if own is not None:
                own[y0:y1, x0:x1][m] = n if tag is None else tag[n]


def text_image(tm, gfx, pal):
    """The text layer: rgb and a mask, MAME's 240 lines (row r at 8 r - 8)."""
    codes, pals = tm & 0xFFF, tm >> 12
    pens = gfx.chars[codes].transpose(0, 2, 1, 3).reshape(256, 256)
    pp = np.repeat(np.repeat(pals, 8, 0), 8, 1)
    rgb = pal[pp * 16 + pens.astype(np.int64)]
    return rgb[8:248], pens[8:248] > 0


def tile_image(words, gfx, pal):
    g = words[:256].reshape(16, 16)
    pens = gfx.tiles[(g & 0xFFF) % len(gfx.tiles)].transpose(0, 2, 1, 3).reshape(256, 256)
    pp = np.repeat(np.repeat(g >> 12, 16, 0), 16, 1)
    return pal[512 + pp * 16 + pens.astype(np.int64)][8:248]


def picture(run, i, gfx, pal=None, with_sprites=True, words=None):
    pal = run.pal(i) if pal is None else pal
    img = tile_image(run.tilemap(i), gfx, pal).copy()
    if with_sprites:
        draw_cells(img, None, cells_of(run.sprites(i) if words is None else words), gfx, pal)
    t, m = text_image(run.text(i), gfx, pal)
    img[m] = t[m]
    return img
