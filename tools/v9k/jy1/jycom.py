#!/usr/bin/env python3
"""jycom.py: what step jy1's measuring scripts of map 4 share (the arcade's round 4, the junk yard; 2026-12-18).

- The set's graphics: the sprite cells, the two layers' tiles, the characters; the program (build/arcade/maincpu.bin or
  $JY_PROG) and the map's two worlds as palette numbers (0-1023: text 0-255, sprites 256-511, front 512-767, back
  768-1023; pen 0 transparent but in the back).
- A run (tools/v9k/map4.mk's folders, $JY_RUNS: default ~/msxports-work/v9k/jy1_runs/mame): the sprite entries and
  their owners by tick, the trace's fields, the layers' scroll by frame (unwrapped to world places), the palette, the
  text RAM's dumps.
- picture(): MAME's picture (raster lines 8-247) rebuilt: the back, the front, every sprite (priority register 0 in
  every run: jy_pal.txt, so no sprite is behind a layer), the text.
"""
import os
import re
import struct
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
V9K = HERE.parent
sys.path[:0] = [str(V9K), str(V9K.parent)]
os.environ.setdefault("V9K_MAP", "2")               # v9conv: a camera that moves vertically (its worlds are not used)
import v9conv as V  # noqa: E402
from msxhud import char_ROM  # noqa: E402
from robocop_frames import sprite_cells  # noqa: E402
from v9hud import arcade_pens  # noqa: E402

REPO = V9K.parent.parent
SET = Path(os.environ.get("JY_SET", REPO / "arcade" / "robocop.zip"))
RUNS = Path(os.environ.get("JY_RUNS", Path.home() / "msxports-work/v9k/jy1_runs/mame"))
OUT = Path(os.environ.get("JY_OUT", Path.home() / "msxports-work/v9k/jy1_runs/out"))
STAGE = 4
VIS0, ROWS = 8, 240                 # MAME's picture: raster lines 8-247
WIN0, WINH = V.WIN_TOP, V.WIN_H     # layout A: the V9990's lines 0-211 = raster lines 36-247 = picture rows 28-239
LISTS = ["solids", "list1", "list2", "list3", "list5", "lifts", "robocop", "projectiles", "his shots", "list4"]
TYPES = {0x01: "thug $01", 0x02: "thug $02", 0x03: "hostage taker $03", 0x04: "hostage $04", 0x05: "motorcycle $05",
         0x08: "jet-pack trooper $08", 0x09: "chainsaw man $09", 0x0e: "explosion $0E", 0x0f: "sniper $0F", 0x12: "slab $12",
         0x19: "police car $19", 0x1a: "press $1A", 0x1b: "rollers $1B", 0x1d: "thrower $1D", 0x1e: "grenade $1E",
         0x21: "magnet $21", 0x22: "vehicle $22", 0x23: "arm $23", 0x24: "claw $24", 0x29: "arresting man $29",
         0x2b: "thug $2B"}


def prog():
    return Path(os.environ.get("JY_PROG", REPO / "build/arcade/maincpu.bin")).read_bytes()


_gfx = {}


def cells():
    if "c" not in _gfx:
        _gfx["c"] = sprite_cells(SET)
    return _gfx["c"]


def tiles(which):
    if which not in _gfx:
        _gfx[which] = V.decode_tiles(V.region(SET, V.TABLES[which][2]))
    return _gfx[which]


def rom():
    if "r" not in _gfx:
        _gfx["r"] = char_ROM(str(SET))
    return _gfx["r"]


def world(which):
    """The layer's world, 4096 x 4096 palette numbers (-1 where the front's pen is 0 or no block), and its box."""
    if ("w", which) not in _gfx:
        grid, box = V.tile_words(prog(), STAGE, which)
        base = V.REGIONS[V.TABLES[which][2]][2]
        x0, y0, x1, y1 = box
        g = grid[y0 // 16:y1 // 16, x0 // 16:x1 // 16]
        t = tiles(which)
        pens = t[(g & 0xFFF) % len(t)].transpose(0, 2, 1, 3).reshape(g.shape[0] * 16, g.shape[1] * 16).astype(np.int64)
        pals = np.repeat(np.repeat(g >> 12, 16, 0), 16, 1)
        w = np.full((1024, 2304), -1, np.int64)
        num = base + pals * 16 + pens
        if which == "front":
            num = np.where(pens > 0, num, -1)
        w[y0:y1, x0:x1] = num
        blk = np.repeat(np.repeat(grid[:64, :144], 16, 0), 16, 1)
        _gfx[("w", which)] = (w, box, blk)
    return _gfx[("w", which)]


class Run:
    def __init__(self, name):
        self.name, self.dir = name, RUNS / name
        self.ticks = V.read_ticks(self.dir)
        self.pal = V.load_palette(self.dir, 40)
        s = V.read_scroll(self.dir)
        cam0x, cam0y = self.ticks[int(s[0, 1])][:2]
        d = lambda a, b: ((int(a) - int(b) + 256) % 512) - 256          # noqa: E731
        self.frames = s[:, 0]
        self.ftick = s[:, 1]
        self.fx = V.unwrap(s[:, 2], cam0x + d(s[0, 2], cam0x))
        self.fy = V.unwrap(s[:, 3], cam0y + d(s[0, 3], cam0y))
        self.bx = V.unwrap(s[:, 4], cam0x + d(s[0, 4], cam0x))
        self.by = V.unwrap(s[:, 5], cam0y + d(s[0, 5], cam0y))
        self._own = self._trace = None

    def first_frame(self, tick):
        i = np.nonzero(self.ftick == tick)[0]
        return int(i[0]) if len(i) else None

    @property
    def own(self):
        """{tick: ([the ten lists' counts], [the owner of each 8-byte entry, in the sprite RAM's order])}"""
        if self._own is None:
            o = {}
            for ln in open(self.dir / "jy_own.txt"):
                p = ln.split()
                ent = []
                for r in p[3:]:
                    w, n = r.split("*")
                    ent += [w] * int(n)
                o[int(p[1])] = ([int(x) for x in p[2].split(",")], ent)
            self._own = o
        return self._own

    @property
    def trace(self):
        """{tick: {...}}: the trace's fields used here."""
        if self._trace is None:
            tr = {}
            for ln in open(self.dir / "trace.txt"):
                if not ln.startswith("T "):
                    continue
                t = int(ln.split()[1])
                m = re.search(r"f (\d+) t ([\d.]+) lg (\d+) .*? k (\S+) j .*?cam (\d+) (\d+) lk (\w+) (\w+) \| R (-?\d+) (-?\d+) st (\d+) "
                              r"d (\d+) a (\d+) en (\d+)/(\d+) wp (\d+) am (\w+) sh (\d+) fl (\w+) h (\w+)", ln)
                g = re.search(r"G st (\d+) dd (\d+) bs (\d+) (\d+) bp (\d+)", ln)
                objs = {}
                for e in re.search(r"\| O (.*?) \| P", ln)[1].split(";"):
                    f = e.split()
                    if f:
                        objs[int(f[0])] = {"type": int(f[1], 16), "v": int(f[2]), "x": int(f[3]), "y": int(f[4]), "act": f[5],
                                           "frame": int(f[7]), "pal": int(f[8], 16), "energy": int(f[9]), "face": int(f[10]),
                                           "dying": int(f[11]), "hit": f[12], "drawn": int(f[13]), "list": int(f[14]), "st": f[15],
                                           "flash": f[18]}
                pr = [p.split() for p in re.search(r"\| P (.*?) \| H", ln)[1].split(";") if p.strip()]
                tr[t] = {"frame": int(m[1]), "time": float(m[2]), "lag": int(m[3]), "k": m[4], "cx": int(m[5]), "cy": int(m[6]),
                         "lk": m[7], "lk2": m[8], "x": int(m[9]), "y": int(m[10]), "st": int(m[11]), "d": int(m[12]), "aim": int(m[13]),
                         "en": int(m[14]), "wp": int(m[16]), "ammo": m[17], "fl": m[19], "h": m[20], "t02": int(g[1]), "boss": int(g[3]),
                         "bseq": int(g[4]), "bp": int(g[5]), "objs": objs, "projs": pr}
            self._trace = tr
        return self._trace

    def text(self, tick):
        f = self.dir / f"v9k_text_{tick:05d}.bin"
        return struct.unpack(">4096H", f.read_bytes()) if f.exists() else None


def entries(e):
    """The 8-byte entries a tick's parsed entries took (a wide one takes the codes of the entries after it)."""
    return [len(c) for _, _, c in e]


def spr_cells(ent, owners=None, skip_flash=None):
    """[(code, palette, flip x, flip y, x, y (raster), entry number, owner)] in the draw order."""
    out, k = [], 0
    for i, e in enumerate(ent):
        ow = owners[k] if owners and k < len(owners) else None
        k += len(e[2])
        for c in V.cells_of([e]):
            out.append(c + (i, ow))
    return out


def layer_rows(which, wx, wy, r0=VIS0, rows=ROWS):
    """The layer's palette numbers on raster lines r0 .. r0 + rows - 1 by x 0-255 at the world place (wx, wy) of raster
    line 0."""
    w = world(which)[0]
    y = np.clip(np.arange(wy + r0, wy + r0 + rows), 0, w.shape[0] - 1)
    x = np.clip(np.arange(wx, wx + 256), 0, w.shape[1] - 1)
    return w[np.ix_(y, x)]


def text_rows(words):
    """The text layer's palette numbers on raster lines 8-247 (-1 transparent)."""
    out = np.full((ROWS, 256), -1, np.int64)
    if words is None:
        return out
    r = rom()
    for row in range(1, 31):
        for c in range(32):
            w = words[row * 32 + c]
            if w & 0xFFF or w >> 12:
                p = arcade_pens(r, w & 0xFFF)
                out[8 * row - VIS0:8 * row - VIS0 + 8, 8 * c:8 * c + 8] = np.where(p > 0, (w >> 12) * 16 + p, -1)
    return out


def put_cells(pic, lst, origin=None, mark=2, r0=VIS0, ent=None, flash=True):
    """flash: whether the entries with bit 11 of word 2 are drawn (MAME's deco_mxc06 shows them on every other frame)."""
    c = cells()
    h = pic.shape[0]
    for code, pal, fx, fy, x, y, *more in lst:
        if not flash and ent is not None and ent[more[0]][1] & 0x0800:
            continue
        p = V.cell_pens(c, code, fx, fy)
        ry = y - r0
        a0, a1, b0, b1 = max(0, ry), min(h, ry + 16), max(0, x), min(256, x + 16)
        if a0 >= a1 or b0 >= b1:
            continue
        q = p[a0 - ry:a1 - ry, b0 - x:b1 - x]
        m = q > 0
        pic[a0:a1, b0:b1][m] = 256 + pal * 16 + q[m].astype(np.int64)
        if origin is not None:
            origin[a0:a1, b0:b1][m] = mark


def picture(run, fi, sprite_tick, words, flash=True):
    """The palette numbers of MAME's picture and what each pixel is (0 back, 1 front, 2 sprite, 3 text) with the layers
    of frame index fi, the sprite list of a tick and the text words."""
    pic = layer_rows("back", int(run.bx[fi]), int(run.by[fi]))
    org = np.zeros_like(pic)
    f = layer_rows("front", int(run.fx[fi]), int(run.fy[fi]))
    m = f >= 0
    pic = np.where(m, f, pic)
    org[m] = 1
    if sprite_tick in run.ticks:
        ent = run.ticks[sprite_tick][2]
        put_cells(pic, spr_cells(ent), org, 2, ent=ent, flash=flash)
    t = text_rows(words)
    m = t >= 0
    pic = np.where(m, t, pic)
    org[m] = 3
    return pic, org


def rgb(pic, pal):
    return np.where((pic >= 0)[..., None], pal[np.maximum(pic, 0)], 0).astype(np.uint8)
