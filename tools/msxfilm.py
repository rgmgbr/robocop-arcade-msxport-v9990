#!/usr/bin/env python3
"""The attract's film between PRIME DIRECTIVES and the title's PUSH START (the arcade's frames 1040-1636,
MAME frame by frame: build/mame/attract3, tools/mamestart.lua): RoboCop's holster opening and his hand
drawing the gun, the gun rising and firing, his silhouette before the rising fire, the white flash, then
the title's entrance (its texts typed, its logo rising under them, the background white fading to black).

Our line is the arcade's row less 24 (the title's crop, tools/msxfront.py TITLE_TOP); a VBL is an
arcade frame. The film is a stream of commands for msx/far3.asm fr_film (blob FILM, read at 8000h):

  00                    the end
  01 n                  till n VBLs after the last 01's target (none when late: the film keeps the
                        arcade's time; the inputs read at each VBL: a press ends the film)
  02 + 32 bytes         the palette
  03 a h l n + n bytes  n bytes written to VRAM from A16-A14 = a, A13-A0 = h l
  04 + 15 bytes         a VDP command (R#32-R#46), after the last one is done
  05 r                  R#2 = r at the next VBL (the page shown), after the last command is done
  06                    the next bank, from its start
  07                    till the last VDP command is done (before bytes it would cover)

The phases (docs/ARCADE_ANALYSIS.md, "The attract's film"):
- The holster (1040-1248) on page 1: its picture written while the palette is black; the arcade's fade
  in (1045-1059, a step every 2 frames), its panel opening (1092-1108) and the hand drawing the gun
  (1119-1151) as the bytes that change each frame; the fade out (1190-1246). One palette: the frames'
  colours (26) to 15 by k-means; each fade step's palette is each entry's pixels' colour in that frame.
- The gun (1265-1332): its picture (frame 1289) kept in page 3; it rises 3 rows a frame from behind row
  111: here a step every 2 VBLs, each an HMMM of the rows shown into the page not shown, then shown
  (pages 1 and 2). The shots (1310-1332): the small flash and the big one, 2 frames each, in the two
  pages, shown in turn (the arcade's slide also moves a pixel or two every frame: left out).
- The silhouette (1334-1391): the fire (frame 1352's) kept in page 3, rising from the bottom (the
  arcade's edge rows, a step every 3 frames: an HMMM of its rows into the page not shown, the silhouette
  over it by an LMMM with TIMP, then shown); then each 3 frames a palette as the arcade's brightens to
  cream (each entry's pixels' colour in that frame); black; a white frame (1390-1391).

The story's pictures (pages 2 and 3) are lost: msx/far3.asm loads them again at the start.

usage: msxfilm.py <frames dir (frame 1030 = 0000.png)> <out dir (with msxfront.py's title.bin, front.inc)>
writes <out>/film1.bin and film2.bin (8 KiB banks: blobs FILM1 and FILM2) and <out>/film.inc
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from msxfront import dist, hmmm, hmmv, kmeans_pal, lab, to3  # noqa: E402


def hmmv_c(dx: int, dy: int, w: int, h: int, clr: int) -> bytes:
    return hmmv(dx, dy, w, h)[:12] + bytes([clr, 0, 0xC0])

FIRST = 1030                # the frame of 0000.png
# The film's sounds (MAME from power-on, build/mame/attractsnd): the holster $4A, the gun's shots $07,
# $07 and $24 (command 08 at their frames)
SOUNDS = {1089: 0x4A, 1307: 0x07, 1324: 0x07, 1332: 0x24}
TUNE_STOP = 1332            # the attract's tune stops there (its last note 1327; command 09)
DY = -24                    # our line from the arcade's row
BANK = 8192
FILM1_BANKS = 4            # (the banks free between the far code's and the sound's)
P1, P2, P3 = 256, 512, 768  # pages 1-3's first lines
GUN_Y = P3                  # the gun's picture (66 rows) in page 3
FIRE_Y = P3                 # the fire (128 rows), after the gun's rise
SIL_Y = P3 + 128            # the silhouette (64 rows)


class Film:
    def __init__(self) -> None:
        self.banks = [bytearray()]
        self.frame = 1040       # the arcade frame the stream has reached
        self.busy = None        # the page (its first line) of a VDP command since the last sync
        self.sounds = dict(SOUNDS)
        self.stop = TUNE_STOP

    def emit(self, b: bytes) -> None:
        if len(self.banks[-1]) + len(b) > BANK - 1:
            self.banks[-1] += b"\x06"
            self.banks[-1] += bytes(BANK - len(self.banks[-1]))
            self.banks.append(bytearray())
        self.banks[-1] += b

    def to(self, frame: int) -> None:
        """Wait till the arcade's frame (its sounds on the way at theirs: command 08)."""
        if frame < self.frame:
            raise SystemExit(f"film: frame {frame} before {self.frame}")
        for f in sorted(s for s in self.sounds if self.frame <= s <= frame):
            self.wait(f - self.frame)
            self.frame = f
            if self.stop == f:
                self.emit(bytes([9]))
                self.stop = None
            self.emit(bytes([8, self.sounds.pop(f)]))
        self.wait(frame - self.frame)
        self.frame = frame

    def wait(self, n: int) -> None:
        while n > 0:
            k = min(n, 255)
            self.emit(bytes([1, k]))
            n -= k

    def pal(self, cols: list[tuple[int, int, int]]) -> None:
        cols = list(cols) + [(0, 0, 0)] * (16 - len(cols))
        self.emit(b"\x02" + b"".join(bytes([r << 4 | b, g]) for r, g, b in cols[:16]))

    def cmd(self, rec: bytes) -> None:
        self.emit(b"\x04" + rec)
        self.busy = (rec[6] | rec[7] << 8) // 256          # (its destination's page)

    def show(self, line0: int) -> None:
        self.emit(bytes([5, ((line0 // 256) << 5) | 0x1F]))
        self.busy = None

    def write(self, line: int, col: int, data: bytes) -> None:
        """Bytes to VRAM at a page line (0-1023), byte column (0-127)."""
        at = line * 128 + col
        if self.busy is not None and self.busy == line // 256:
            self.emit(b"\x07")
            self.busy = None
        for i in range(0, len(data), 255):
            a = at + i
            part = data[i:i + 255]
            self.emit(bytes([3, a >> 14, (a >> 8) & 0x3F, a & 0xFF, len(part)]) + part)

    def diff(self, old: np.ndarray, new: np.ndarray, line0: int) -> int:
        """The bytes of new (an n x 128 array of bytes, line 0 at the page line line0) that differ from
        old, in runs (a gap under 6 bytes joins two runs: a run costs 5 bytes); the bytes written."""
        sent = 0
        for y in range(new.shape[0]):
            ch = np.flatnonzero(old[y] != new[y])
            if not ch.size:
                continue
            runs, s, e = [], ch[0], ch[0]
            for c in ch[1:]:
                if c - e < 6:
                    e = c
                else:
                    runs.append((s, e))
                    s = e = c
            runs.append((s, e))
            for s, e in runs:
                self.write(line0 + y, int(s), bytes(new[y, s:e + 1]))
                sent += e - s + 1
        return sent

    def end(self) -> bytes:
        if self.sounds:
            raise SystemExit(f"film: sounds not reached {self.sounds}")
        self.emit(b"\x00")
        out = b"".join(bytes(b) for b in self.banks[:-1]) + bytes(self.banks[-1])
        return out


def frame(d: Path, f: int) -> np.ndarray:
    return np.asarray(Image.open(d / f"{f - FIRST:04d}.png").convert("RGB")).astype(int)


def pack(ent: np.ndarray) -> np.ndarray:
    """Entries (rows x 256) to bytes (rows x 128): the left pixel in the high nibble."""
    return (ent[:, 0::2] << 4 | ent[:, 1::2]).astype(np.uint8)


class Pal:
    """Entries for a set of frames' colours (entry 0 black; from entry `first` the k-means colours), each
    colour's entry by CIELAB nearness."""

    def __init__(self, pix: np.ndarray, first: int = 1) -> None:
        cols = np.unique(pix.reshape(-1, 3), axis=0)
        dark = cols.sum(1) <= 3
        self.first = first
        self.msx = [(0, 0, 0)] * first + kmeans_pal(cols[~dark], min(16 - first, int((~dark).sum())))
        levels = np.array([round(v * 255 / 7) for v in range(8)])
        self.lab = lab(levels[np.array(self.msx)].astype(float))
        self.map: dict[tuple[int, int, int], int] = {}

    @classmethod
    def sets(cls, groups: list[tuple[np.ndarray, int]]) -> "Pal":
        """Entries by quota: each group's colours (not in an earlier group) get its own k entries and
        keep to them (the gun's dark greys apart from its flash's yellows)."""
        self = cls.__new__(cls)
        self.first = 1
        self.msx = [(0, 0, 0)]
        self.map = {}
        levels = np.array([round(v * 255 / 7) for v in range(8)])
        seen: set = set()
        for pix, k in groups:
            cols = [c for c in np.unique(pix.reshape(-1, 3), axis=0) if c.sum() > 3 and tuple(c) not in seen]
            cols = np.array(cols)
            n0 = len(self.msx)
            self.msx += kmeans_pal(cols, min(k, len(cols)))
            gl = lab(levels[np.array(self.msx[n0:])].astype(float))
            for c in cols:
                seen.add(tuple(c))
                self.map[tuple(int(v) for v in c)] = n0 + int(np.argmin(dist(gl, lab(c.astype(float)))))
        self.lab = lab(levels[np.array(self.msx)].astype(float))
        return self

    def entry(self, c: tuple[int, int, int]) -> int:
        if c not in self.map:
            if sum(c) <= 3:
                self.map[c] = 0
            else:
                d = dist(self.lab[self.first:], lab(np.array(c, dtype=float)))
                self.map[c] = self.first + int(np.argmin(d))
        return self.map[c]

    def entries(self, rgb: np.ndarray) -> np.ndarray:
        cols, inv = np.unique(rgb.reshape(-1, 3), axis=0, return_inverse=True)
        ent = np.array([self.entry(tuple(int(v) for v in c)) for c in cols])
        return ent[inv.reshape(-1)].reshape(rgb.shape[:2])

    def step(self, ent: np.ndarray, rgb: np.ndarray, base: list, mask: np.ndarray | None = None
             ) -> list[tuple[int, int, int]]:
        """Each entry's colour in a frame of the same picture (a fade's step): its pixels' commonest
        colour there, in 3 bits; an entry with no pixel keeps base's."""
        out = list(base)
        for e in range(1, 16):
            m = ent == e
            if mask is not None:
                m &= mask
            if not m.any():
                continue
            cols, n = np.unique(rgb[m].reshape(-1, 3), axis=0, return_counts=True)
            c = cols[int(np.argmax(n))]
            out[e] = (to3(c[0]), to3(c[1]), to3(c[2]))
        out[0] = (0, 0, 0)
        return out


def holster(film: Film, d: Path) -> None:
    rows = slice(120, 216)                   # the arcade's rows 120-215: our lines 96-191 of page 1
    y0 = 120 + DY
    frames = {f: frame(d, f)[rows] for f in range(1045, 1249)}
    pal = Pal(np.concatenate([frames[f] for f in (1059, 1100, 1108, 1151)]))
    ref = pal.entries(frames[1059])
    black = [(0, 0, 0)] * 16
    film.to(1040)
    film.pal(black)
    film.cmd(hmmv(0, P1, 256, 212))            # (PRIME DIRECTIVES away)
    film.show(P1)
    shown = pack(ref)
    film.diff(np.zeros_like(shown), shown, P1 + y0)
    last = None
    for f in range(1045, 1058, 2):             # the fade in (its last step the full palette)
        p = pal.step(ref, frames[f], black)
        if p != last:
            film.to(f)
            film.pal(p)
            last = p
    film.to(1059)
    film.pal(pal.msx)
    last = pal.msx
    for f in range(1061, 1190):                 # the panel and the hand
        new = pack(pal.entries(frames[f]))
        if (new != shown).any():
            film.to(f)
            film.diff(shown, new, P1 + y0)
            shown = new
    ent = pal.entries(frames[1189])
    for f in range(1190, 1248, 2):             # the fade out (each entry's colour in that frame)
        p = pal.step(ent, frames[f], black)
        if p != last:
            film.to(f)
            film.pal(p)
            last = p
    film.to(1248)
    film.pal(black)


def gun(film: Film, d: Path, meanwhile: list) -> None:
    """The gun's rise and its shots."""
    top, bot = 38, 104                          # the gun's rows at its place (frame 1289), x 126-255
    x0, w = 126, 130
    f1289, f1310, f1312 = frame(d, 1289), frame(d, 1310), frame(d, 1312)
    pal = Pal.sets([(f1289[24:112], 6), (np.concatenate([f1310[24:112], f1312[24:112]]), 9)])
    gun_ent = pal.entries(f1289[top:bot, x0:x0 + w])
    film.cmd(hmmv(0, P2, 256, 212))
    film.cmd(hmmv(0, P3, 256, 192))
    film.cmd(hmmv(0, P1, 256, 212))
    gun_b = pack(np.pad(gun_ent, ((0, 0), (x0, 256 - x0 - w))))
    film.diff(np.zeros_like(gun_b), gun_b, GUN_Y)
    film.to(1264)
    film.pal(pal.msx)
    # the rise: the gun's top row each frame (3 rows a frame from 108 up), shown to row 111; a step
    # every 2 VBLs into the page not shown, the rows its older place left black
    gh = bot - top
    hidden = P2
    old: dict[int, int | None] = {P1: None, P2: None}
    tops = {}
    for f in range(1265, 1290):
        nz = np.flatnonzero(frame(d, f)[:112, x0:].sum((1, 2)))
        tops[f] = int(nz[0]) if nz.size else 112
    steps = list(range(1266, 1290, 2)) + [1289]
    for f in steps:
        t = tops[f]
        vis = min(gh, 112 - t)
        film.to(f - 1)
        if vis > 0:
            film.cmd(hmmm(x0, GUN_Y, x0, hidden + t + DY, w, vis))
        ot = old[hidden]
        if ot is not None and min(112, ot + gh) > t + vis:
            film.cmd(hmmv(x0, hidden + t + vis + DY, w, min(112, ot + gh) - t - vis))
        old[hidden] = t
        film.show(hidden)
        hidden = P1 if hidden == P2 else P2
    shown = P1 if hidden == P2 else P2        # the gun at its place there
    film.to(1290)
    film.cmd(hmmm(0, shown + top + DY, 0, hidden + top + DY, 256, 112 - top))
    film.cmd(hmmv(0, P3, 256, 192))              # (page 3 black for the fire: the gun's picture done)
    base = pack(pal.entries(f1289[24:112]))      # (our lines 0-87)
    small = pack(pal.entries(f1310[24:112]))
    big = pack(pal.entries(f1312[24:112]))
    hammer = pack(pal.entries(frame(d, 1309)[24:112]))
    film.diff(base, small, hidden)               # the small flash in the page not shown
    film.to(1308)
    film.diff(base, hammer, shown)               # (1309: the hammer)
    film.show(hidden)                            # (1310: the small flash)
    film.to(1310)
    film.diff(hammer, big, shown)                # the big flash in the other page
    small_pg, big_pg = hidden, shown
    per = (len(meanwhile) + 10) // 11            # (the fire's rows meanwhile: page 3 is free now)
    for k in range(6):                           # small 1310-1311, big 1312-1313, ...; 1332 big
        film.to(1311 + 4 * k)
        film.show(big_pg)
        for args in meanwhile[:per]:
            film.diff(*args)
        del meanwhile[:per]
        if k == 5:                               # the black asked for at the gun's last frame: the palette lands in the next
            film.to(1332)                        # blank (msx/far15.asm fisr_rom), a command starts at once: silhouette()'s first
            film.pal([(0, 0, 0)] * 16)           # ones clear and fill page 2, the one shown
        film.to(1313 + 4 * k)
        if k < 5:
            film.show(small_pg)
            for args in meanwhile[:per]:
                film.diff(*args)
            del meanwhile[:per]
    for args in meanwhile:
        film.diff(*args)


def fire_data(d: Path) -> tuple:
    rows = slice(56, 184)                        # the fire's window: our lines 32-159
    y0 = 56 + DY
    f1352 = frame(d, 1352)[rows]
    sil = (f1352 == 1).all(2)
    ys, xs = np.nonzero(sil)
    sx0, sx1 = int(xs.min()) & ~1, (int(xs.max()) + 2) & ~1
    sy0, sy1 = int(ys.min()), int(ys.max()) + 1
    fire = f1352.copy()
    for y, x in zip(ys, xs):                     # (under the silhouette: the texture 48 pixels left)
        fire[y, x] = f1352[y, x - 48] if x >= 48 else f1352[y, x + 48]
    pal = Pal(fire, first=2)                     # (entry 1: the silhouette, black)
    fire_e = pal.entries(fire)
    sil_e = np.zeros((sy1 - sy0, 256), dtype=int)
    sil_e[:, sx0:sx1] = np.where(sil[sy0:sy1, sx0:sx1], 1, 0)
    fb, sb = pack(fire_e), pack(sil_e)
    chunks = [(np.zeros((8, 128), np.uint8), fb[y:y + 8], FIRE_Y + y) for y in range(0, 128, 8)]
    chunks += [(np.zeros((min(8, sy1 - sy0 - y), 128), np.uint8), sb[y:y + 8], SIL_Y + y)
               for y in range(0, sy1 - sy0, 8)]
    return chunks, (rows, y0, f1352, sil, sx0, sx1, sy0, sy1, pal, fire_e)


def silhouette(film: Film, d: Path, data: tuple) -> None:
    rows, y0, f1352, sil, sx0, sx1, sy0, sy1, pal, fire_e = data
    film.to(1333)                                # (black since gun()'s end)
    hidden = P2
    pal_cols = pal.msx[:]
    pal_cols[1] = (0, 0, 0)
    first = True
    # (TM3O) the V9990's P1 commands are slow (openMSX: 25 and 52 UC ticks a pixel for a fill and a copy in the display
    # area, a 128-line copy 40 ms): each step's commands start at the VBL from which its page is hidden (the last
    # step's), its page shown at the arcade's frame all the same. Pages 1 and 2 are cleared only where the gun and its
    # shots drew (lines 0-87; the rest is black since gun()'s clears), each just before its first step: page 2 (shown,
    # the palette black) at 1333, page 1 (hidden from 1332) with step 1337's commands from 1334
    dirty = {P1, P2}
    steps = (1334, 1337, 1340, 1343, 1346, 1349, 1352)
    for i, f in enumerate(steps):
        a = frame(d, f)[rows]
        nz = np.flatnonzero((a.sum(2) > 3).any(1))
        e = int(nz[0]) if nz.size else 128       # the fire's edge: its rows e..127 of the window
        if i:
            film.to(steps[i - 1])
        if hidden in dirty:
            film.cmd(hmmv(0, hidden, 256, 112 + DY))
            dirty.discard(hidden)
        film.cmd(hmmm(0, FIRE_Y, 0, hidden + y0 + e, 256, 128 - e))
        film.cmd(bytes([sx0, 0, SIL_Y & 255, SIL_Y >> 8, sx0, 0, (hidden + y0 + sy0) & 255,
                        (hidden + y0 + sy0) >> 8, sx1 - sx0, 0, sy1 - sy0, 0, 0, 0, 0x98]))
        film.to(f - 1)
        film.show(hidden)
        if first:
            film.to(f)
            film.pal(pal_cols)
            first = False
        hidden = P1 if hidden == P2 else P2
    last = pal_cols
    for f in (1355, 1358, 1361, 1364, 1367, 1370):
        p = pal.step(fire_e, frame(d, f)[rows], pal_cols, ~sil)
        if p != last:
            film.to(f)
            film.pal(p)
            last = p
    film.to(1383)
    film.pal([(0, 0, 0)] * 16)


# The title's entrance (the arcade's 1392-1636): its texts typed a character a frame behind a cursor
# (THE FUTURE OF LAW ENFORCEMENT one every 3 frames), its logo rising from the bottom 4 rows a frame
# under the texts (1420-1464), the background white at 1460 fading to black at 1544, the logo's own
# colours changing meanwhile. Here the display pages 1 and 2 hold it with the background as entry 15
# (the title's own entry 15, 13 pixels of the logo, becomes 13): the shadows of the texts stay black
# while the background is white or grey. The logo (with its background as 15) is kept in page 3; a
# step of it every 3 frames is an HMMM into the page not shown, the rows its older place left as 15,
# then the bytes that still differ (the texts over it, the cursor) and the page shown. The typing goes
# into the page shown as bytes. Each frame's palette: each entry's pixels' commonest colour in the
# arcade's frame. At the end page 0 (the title) is shown with its own palette.
LINES = [(96, 27, 1392, 1, 28), (104, 11, 1394, 1, 19), (120, 4, 1403, 1, 30), (128, 9, 1430, 1, 21),
         (136, 7, 1443, 1, 25), (160, 4, 1463, 1, 26), (168, 10, 1486, 1, 20), (176, 6, 1497, 1, 25),
         (8, 9, 1550, 3, 21), (16, 8, 1592, 3, 22)]   # (our row, first cell, its frame, frames a cell, last)
LOGO_Y0, LOGO_H, LX0, LX1 = 36, 56, 16, 248
LOGO_PAGE = P3
TITLE_END = 1637


def logo_y(k: int) -> int | None:
    if k < 1420:
        return None
    if k <= 1460:
        return 208 - 4 * (k - 1420)
    return {1461: 48, 1462: 44, 1463: 40}.get(k, 36)


def typed(k: int) -> tuple[set, tuple | None]:
    """The cells typed by frame k and the cursor's cell."""
    cells, cur = set(), None
    for row, c0, f0, per, c1 in LINES:
        if k >= f0:
            n = min(c1 - c0 + 1, (k - f0) // per + 1)
            cells.update((row, c0 + i) for i in range(n))
            cur = (row, c0 + n)
        elif per > 1 and k >= f0 - per:
            cur = (row, c0)
    if cur and cur[0] == 176 and k >= 1544:      # (gone with the fade's end, till THE FUTURE's)
        cur = None
    return cells, cur


class Entrance:
    def __init__(self, d: Path, title: bytes) -> None:
        t = np.frombuffer(title, np.uint8).reshape(212, 128)
        self.pix0 = np.stack([t >> 4, t & 15], -1).reshape(212, 256).astype(int)
        bgm = (frame(d, 1528)[24:236] == 56).all(2)
        bgm[:24] = self.pix0[:24] == 0               # (THE FUTURE's rows: typed later on black)
        self.bgm = bgm
        lg = self.pix0[LOGO_Y0:LOGO_Y0 + LOGO_H].copy()
        lg[lg == 15] = 13
        lg[bgm[LOGO_Y0:LOGO_Y0 + LOGO_H]] = 15
        self.logo = lg
        self.d = d

    def picture(self, k: int, y: int | None) -> np.ndarray:
        T = np.full((212, 256), 15)
        if y is not None and y < 212:
            h = min(LOGO_H, 212 - y)
            T[y:y + h, LX0:LX1] = self.logo[:h, LX0:LX1]
        cells, cur = typed(k)
        for row, cx in cells:
            blk = self.pix0[row:row + 8, cx * 8:cx * 8 + 8]
            m = ~self.bgm[row:row + 8, cx * 8:cx * 8 + 8]
            T[row:row + 8, cx * 8:cx * 8 + 8] = np.where(m, np.where(blk == 15, 13, blk),
                                                         T[row:row + 8, cx * 8:cx * 8 + 8])
        if cur and cur[1] < 32:
            T[cur[0] + 5:cur[0] + 7, cur[1] * 8:cur[1] * 8 + 7] = 4
        return T

    def palette(self, k: int, base: list) -> list:
        """Each entry's pixels' commonest colour in the arcade's frame, in 3 bits; the background (15)
        kept apart from the logo's and the texts' colours (white on (230, 230, 230): the logo's light
        faces, (208, 221, 208), would share its 3 bits)."""
        T = self.picture(k, logo_y(k))
        a = frame(self.d, k)[24:236]
        out = list(base)
        arc = {}
        for e in range(16):
            m = T == e
            if not m.any():
                continue
            cols, n = np.unique(a[m].reshape(-1, 3), axis=0, return_counts=True)
            c = cols[int(np.argmax(n))]
            arc[e] = tuple(int(v) for v in c)
            out[e] = (to3(c[0]), to3(c[1]), to3(c[2]))
        if 15 in arc:
            l15 = lab(np.array(arc[15], dtype=float))
            others = {out[e] for e in arc if e != 15
                      and float(dist(lab(np.array(arc[e], dtype=float)), l15)) > 12}
            if out[15] in others:
                levels = np.array([round(v * 255 / 7) for v in range(8)])
                cand = [(r, g, b) for r in range(8) for g in range(8) for b in range(8)]
                d = dist(lab(levels[np.array(cand)].astype(float)), lab(np.array(arc[15], dtype=float)))
                for i in np.argsort(d):
                    if cand[i] not in others:
                        out[15] = cand[i]
                        break
        return out


def title_entrance(film: Film, d: Path, title: bytes, title_pal: list) -> None:
    ent = Entrance(d, title)
    pk = pack(ent.logo)
    film.cmd(hmmv_c(0, P1, 256, 212, 0xFF))
    film.cmd(hmmv_c(0, P2, 256, 212, 0xFF))
    film.diff(np.zeros_like(pk), pk, LOGO_PAGE)   # (page 3 is black there: the fire's top rows... any)
    film.to(1390)
    film.pal([(6, 6, 6)] * 16)
    page = {P1: np.full((212, 256), 15), P2: np.full((212, 256), 15)}
    ly: dict[int, int | None] = {P1: None, P2: None}
    shown = P1
    film.to(1391)
    film.show(P1)
    pal = list(title_pal)
    steps = sorted(set(range(1420, 1464, 3)) | {1464})
    # (TM3O) each step's commands (the logo's copy, the rows its older place left) start at the VBL from which its page
    # is hidden (the last step's; the first step's 3 VBLs before it): P1's commands take up to 20 ms there in openMSX.
    # The bytes that still differ and the page shown at the step's frame as before
    early = {(steps[i - 1] if i else steps[0] - 3): s for i, s in enumerate(steps)}
    for k in range(1392, TITLE_END - 1):
        p = ent.palette(k, pal)
        if k in steps:
            hid = P1 if shown == P2 else P2
            film.to(k - 1)
            T = ent.picture(k, logo_y(k))
            film.diff(pack(page[hid]), pack(T), hid)
            page[hid] = T
            film.show(hid)
            shown = hid
            film.to(k)
            if p != pal:
                film.pal(p)
                pal = p
        else:
            film.to(k)
            if p != pal:
                film.pal(p)
                pal = p
            T = ent.picture(k, ly[shown])
            film.diff(pack(page[shown]), pack(T), shown)
            page[shown] = T
        if k in early:
            hid = P1 if shown == P2 else P2
            y = logo_y(early[k])
            h = min(LOGO_H, 212 - y)
            film.cmd(hmmm(LX0, LOGO_PAGE, LX0, hid + y, LX1 - LX0, h))
            page[hid][y:y + h, LX0:LX1] = ent.logo[:h, LX0:LX1]
            if ly[hid] is not None:
                t0, t1 = y + h, min(212, ly[hid] + LOGO_H)
                if t1 > t0:
                    film.cmd(hmmv_c(LX0, hid + t0, LX1 - LX0, t1 - t0, 0xFF))
                    page[hid][t0:t1, LX0:LX1] = 15
            ly[hid] = y
    film.emit(bytes([5, 0x1F]))                  # page 0: the title, its own palette a VBL later
    film.to(TITLE_END)
    film.pal(title_pal)


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    d, out = Path(argv[1]), Path(argv[2])
    title = (out / "title.bin").read_bytes()
    inc = (out / "front.inc").read_text()
    row = inc[inc.index("title_pal:"):].splitlines()[1]
    tb = [int(v) for v in row.split("db")[1].split(",")]
    title_pal = [(tb[2 * i] >> 4, tb[2 * i + 1], tb[2 * i] & 15) for i in range(16)]
    film = Film()
    chunks, fire = fire_data(d)
    holster(film, d)
    gun(film, d, chunks)
    silhouette(film, d, fire)
    title_entrance(film, d, title, title_pal)
    data = film.end()
    out.mkdir(parents=True, exist_ok=True)
    nb = (len(data) + BANK - 1) // BANK
    n1 = min(nb, FILM1_BANKS)                    # (the first banks under the sound's, the rest after
    (out / "film1.bin").write_bytes(data[:n1 * BANK])    # the effects: blobs FILM1 and FILM2)
    (out / "film2.bin").write_bytes(data[n1 * BANK:] or bytes(1))
    (out / "film.inc").write_text("; generated by tools/msxfilm.py: the attract's film (blobs FILM1, FILM2 at 8000h)\n"
                                  f"FILM_BANKS: equ {nb}\nFILM1_BANKS: equ {n1}\nFILM_END: equ {film.frame}\n")
    print(f"{out}/film1.bin, film2.bin: {len(data)} bytes, {nb} banks ({n1} + {nb - n1}), {film.frame - 1040} VBLs")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
