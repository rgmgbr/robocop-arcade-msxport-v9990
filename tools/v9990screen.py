#!/usr/bin/env python3
"""A V9990 dump as a picture (K0, 2026-11-30): what openMSX 22 would show, read from its debuggables.

    v9990screen.py PREFIX OUT.png [--scale N]      render a dump (tools/openmsx_game.tcl rg_dump9) or a fixture
    v9990screen.py --fixture PREFIX OUT.json.gz    keep only the dump's bytes the picture reads (tests/data/v9k)

A dump is PREFIX.v9vram (the 512 KiB of "Sunrise GFX9000 VRAM" in the chip's own order), PREFIX.v9regs (64
register numbers), PREFIX.v9pal (256 numbers, R, G, B, 0 an entry) and PREFIX.v9 ("time T frame F tick K").
Headless openMSX shows no V9990 picture (renderer none), so this is the gate's eye on the V9990.

It transcribes openMSX 22.0's own code (github.com/openMSX/openMSX, tag RELEASE_22_0, src/video/v9990/):
- P1 (V9990PxConverter.cc: V9990P1Converter::convertLine, line 274; renderPattern 133, renderPattern2 193,
  getPatternAddress 98, renderSprites 212, P1Policy::spritePatOfst 41): both layers with their scroll, the priority region
  (R#27), the backdrop, the layers' palette banks (R#13), and the sprites: the 16-a-line rule (disabled ones count),
  the table's order, the priority bit and a back sprite's mask;
- the bitmap modes B1 (V9990BitmapConverter.cc: rasterBP2 246, rasterBP4 199, rasterBP6 186, rasterBD16 143, the
  cursors 405-418; V9990SDLRasterizer.cc drawBxMode 230; V9990.cc getColorMode 799, calcDisplayMode 827): 2, 4 and 6 bits a pixel from the palette and 16 bits direct; 8 bits direct (BD8),
  YJK and YUV are refused (no table here); the cursors are not drawn: a visible one is reported;
- the registers' meaning from V9990.hh (getPaletteOffset 103, getScrollAX/AY/BX/BY 226-237, getRollMask 250,
  getSpritePatternAddress 299, getPriorityControlX/Y 350-357), the palette from V9990.cc (getPalette 701) and the
  VRAM orders from V9990VRAM.hh (transformBx 39; transformP1 is the identity).
Colours: 5 bits a channel, shown as v * 255 / 31 (openMSX's own gamma setting is left out).
Mid-frame palette changes (K3d): a dump with PREFIX.v9bands (tools/openmsx_game.tcl rg_dump9 on the edition's game
ROM: the HUD's raster palette swaps) gives each band of lines its own palette, "band LINE <256 numbers>" from LINE to
the next band's; its "timing" line (V9990 lines: the VI's work, each HI's entry and swap) is kept in info["timing"].
Without it, one palette for the whole picture.
Not modelled: other mid-frame changes (a dump is one state for the whole picture), interlace, superimpose (YS), and
the display-enable latch (R#8 is taken as the frame saw it).
"""
import gzip
import json
import os
import struct
import sys
import zlib

W, H = 256, 212
SPRITES_A_LINE = 16         # renderSprites' index_max (the negative controls in tests/ change it)
BACK_MASKS = True           # a back sprite's pixel masks the sprites after it (renderSprites: info = 2)


class Dump:
    """A dump: vram (a bytes-like 512 KiB, or a dict of the bytes a fixture kept), regs (64), pal (256), info."""

    def __init__(self, vram, regs, pal, info=None, bands=None):
        self.vram, self.regs, self.pal, self.info = vram, regs, pal, info or {}
        self.bands = bands or []                # [(first line, 256 numbers)], sorted: the raster swaps' palettes
        self.reads = None                       # a set: the addresses read, when a fixture is being made

    def v(self, a):
        a &= 0x7FFFF
        if self.reads is not None:
            self.reads.add(a)
        return self.vram[a]


def load(path):
    """A dump PREFIX, or a fixture file (.json.gz)."""
    if path.endswith(".json.gz"):
        with gzip.open(path, "rt") as f:
            fx = json.load(f)
        vram = {}
        for start, hexs in fx["ranges"]:
            for i, b in enumerate(bytes.fromhex(hexs)):
                vram[start + i] = b
        return Dump(vram, fx["regs"], fx["pal"], fx["info"], [tuple(b) for b in fx.get("bands", [])])
    with open(path + ".v9vram", "rb") as f:
        vram = f.read()
    with open(path + ".v9regs") as f:
        regs = [int(x) for x in f.read().split()]
    with open(path + ".v9pal") as f:
        pal = [int(x) for x in f.read().split()]
    info = {}
    if os.path.exists(path + ".v9"):
        with open(path + ".v9") as f:
            w = f.read().split()
        info = dict(zip(w[0::2], w[1::2]))
    bands = []
    if os.path.exists(path + ".v9bands"):
        with open(path + ".v9bands") as f:
            for line in f:
                w = line.split()
                if w and w[0] == "band":
                    bands.append((int(w[1]), [int(x) for x in w[2:]]))
                    assert len(bands[-1][1]) == 256, path
                elif w and w[0] == "timing":
                    info["timing"] = " ".join(w[1:])
        bands.sort(key=lambda b: b[0])
    assert len(vram) == 0x80000 and len(regs) == 64 and len(pal) == 256, path
    return Dump(vram, regs, pal, info, bands)


def palette64(d, pal=None):
    """V9990.cc getPalette (line 701): r = R & 1Fh (bit 7 is YS), g, b; as (r, g, b) 5-bit tuples."""
    pal = d.pal if pal is None else pal
    return [(pal[4 * i] & 0x1F, pal[4 * i + 1] & 0x1F, pal[4 * i + 2] & 0x1F) for i in range(64)]


def line_palettes(d):
    """Each line's palette: the dump's bands (each from its first line to the next band's), or d.pal everywhere."""
    if not d.bands:
        return [palette64(d)] * H
    out, cur = [], palette64(d, d.bands[0][1])
    bands = {line: palette64(d, p) for line, p in d.bands}
    for y in range(H):
        cur = bands.get(y, cur)
        out.append(cur)
    return out


def scroll(r):
    """V9990.hh getScrollAX/AY/BX/BY and getRollMask; AY's and BY's high bytes as the frame latched them (V9990.cc
    frameStart, line 717): here the registers as dumped."""
    ax = r[19] + 8 * r[20]
    ay = r[17] + 256 * r[18]
    bx = r[23] + 8 * r[24]
    by = r[21] + 256 * r[22]
    return ax, ay, bx, by


def roll_mask(r, max_mask):
    t = r[18] >> 6
    return {0: max_mask, 1: 0x00FF, 2: 0x01FF, 3: 0x00FF}[t]


def render(d):
    """The picture: H rows of W (r, g, b) 5-bit tuples, and a list of warnings."""
    r = d.regs
    pals = line_palettes(d)
    warn = []
    if not r[8] & 0x80:                         # display off: the backdrop everywhere
        return [[pals[y][r[15] & 63]] * W for y in range(H)], warn
    mode = r[6] & 0xC0
    if mode == 0x00:
        return render_p1(d, pals), warn
    if mode == 0x80 and (r[6] & 0x30) == 0x00:  # B1 (XTAL1 timing: the bench writes P#7 MCS = 0)
        return render_b1(d, pals, warn), warn
    raise ValueError(f"mode R#6={r[6]:02X}h: only P1 and B1 are rendered")


def layer_index(d, name_base, pattern_base, x, y):
    """getPatternAddress (PxConverter.cc 102-116) and draw1/draw2: the colour index at image pixel (x, y)."""
    name = name_base + ((y // 8) * 64 + (x // 8)) * 2
    num = (d.v(name) + d.v(name + 1) * 256) & 0x1FFF
    addr = pattern_base + (num // 32) * 1024 + (y & 7) * 128 + (num % 32) * 4 + (x & 7) // 2
    data = d.v(addr)
    return data >> 4 if not x & 1 else data & 0x0F


def render_p1(d, pals):
    r = d.regs
    ax, ay, bx, by = scroll(r)
    t = r[27] & 0x03
    prio_x0 = 256 if t == 0 else t << 6         # getPriorityControlX
    t = r[27] & 0x0C
    prio_y = 256 if t == 0 else t << 4          # getPriorityControlY
    off = r[13] & 0x0F                          # getPaletteOffset
    pal_a = (off & 0x03) << 4
    pal_b = (off & 0x0C) << 2
    rmask = roll_mask(r, 0x1FF)
    sprites_on = not r[8] & 0x40
    window = (r[25] & 0x0E) << 14               # getSpritePatternAddress(P1)
    out = []
    for y in range(H):
        pal = pals[y]
        backdrop = pal[r[15] & 63]
        prio_x = 0 if y >= prio_y else prio_x0
        end1 = max(0, min(prio_x, W))
        day = (ay & ~rmask & 0x1FF) + ((y + ay) & rmask)
        dby = (y + by) & 0x1FF
        line, info = [], []
        for x in range(W):
            pa = layer_index(d, 0x7C000, 0x00000, (x + ax) & 511, day)
            pb = layer_index(d, 0x7E000, 0x40000, (x + bx) & 511, dby)
            if x < end1:                        # renderPattern2: B behind, A in front
                back, bpal, front, fpal = pb, pal_b, pa, pal_a
            else:                               # past the priority switch: A behind, B in front
                back, bpal, front, fpal = pa, pal_a, pb, pal_b
            c = backdrop if back == 0 else pal[bpal + back]      # P1BackgroundPolicy, DRAW_BACKDROP
            if front:                                            # P1ForegroundPolicy
                c = pal[fpal + front]
            line.append(c)
            info.append(1 if front else 0)
        if sprites_on:
            p1_sprites(d, pal, window, y, line, info)
        out.append(line)
    return out


def p1_sprites(d, pal, window, y, line, info):
    """renderSprites (PxConverter.cc 230-289): the first 16 on the line (disabled ones count), lower numbers
    first; a sprite pixel shows over info < level (front 2, back 1), and every sprite pixel sets info to 2."""
    table = 0x3FE00
    visible = []
    index_max = SPRITES_A_LINE
    for s in range(125):
        a = table + 4 * s
        sy = (d.v(a) + 1) & 0xFF
        if ((y - sy) & 0xFF) < 16:
            if d.v(a + 3) & 0x10:
                index_max -= 1
            else:
                visible.append(s)
            if len(visible) == index_max:
                break
    for s in visible:
        a = table + 4 * s
        attr = d.v(a + 3)
        level = 2 if not attr & 0x20 else 1
        sx = d.v(a + 2) + 256 * (attr & 0x03)
        if sx > 1008:
            sx -= 1024
        row = (y - (d.v(a) + 1)) & 0xFF
        n = d.v(a + 1)
        pat = window + 128 * ((n & 0xF0) + row) + 8 * (n & 0x0F)    # P1Policy::spritePatOfst
        bank = (attr >> 2) & 0x30
        for k in range(8):
            data = d.v(pat + k)
            for x, p in ((sx + 2 * k, data >> 4), (sx + 2 * k + 1, data & 0x0F)):
                if 0 <= x < W and p:
                    if info[x] < level:
                        line[x] = pal[bank + p]
                    if BACK_MASKS or level == 2:
                        info[x] = 2


def bx(d, a):
    """V9990VRAM.hh transformBx: the bitmap modes' even bytes in VRAM0 (00000h-3FFFFh), odd ones in VRAM1."""
    return d.v(((a & 1) << 18) | ((a & 0x7FFFE) >> 1))


def render_b1(d, pals, warn):
    r = d.regs
    clrm = r[6] & 0x03
    width = 256 << ((r[6] & 0x0C) >> 2)         # getImageWidth (Bx)
    if clrm == 2 and (r[13] & 0xC0) != 0x00:
        raise ValueError(f"B1 at 8 bits with R#13={r[13]:02X}h (BD8, YJK or YUV): not rendered")
    if not r[8] & 0x40:                         # the cursors (drawn when SPD = 0; BitmapConverter.cc 418)
        for c, base in ((0, 0x7FE00), (1, 0x7FE08)):
            attr = bx(d, base + 6)
            if not ((attr & 0x10) or (attr & 0xE0) == 0):
                warn.append(f"cursor {c} visible: not drawn")
    ax = r[19] + 8 * r[20]
    ay = r[17] + 256 * r[18]
    rmask = roll_mask(r, 0x1FFF)                # drawBxMode (V9990SDLRasterizer.cc 248)
    off = r[13] & 0x0F
    out = []
    for y in range(H):
        pal = pals[y]
        iy = (ay & ~rmask & 0x1FFF) + ((y + ay) & rmask)
        line = []
        for x in range(W):
            px = x + ax + iy * width
            if clrm == 1:                       # rasterBP4: the bank from PLTO5-4
                b = bx(d, px // 2)
                line.append(pal[((off & 0x0C) << 2) + (b >> 4 if not px & 1 else b & 0x0F)])
            elif clrm == 0:                     # rasterBP2
                b = bx(d, px // 4)
                line.append(pal[(off << 2) + ((b >> (6 - 2 * (px & 3))) & 3)])
            elif clrm == 2:                     # rasterBP6
                line.append(pal[bx(d, px) & 0x3F])
            else:                               # rasterBD16: G 14-10, R 9-5, B 4-0
                v = bx(d, 2 * px) + 256 * bx(d, 2 * px + 1)
                line.append(((v >> 5) & 31, (v >> 10) & 31, v & 31))
        out.append(line)
    return out


def write_png(path, pic, scale=1):
    def ch(v):
        return (v * 255 + 15) // 31
    raw = b""
    for row in pic:
        line = b"".join(bytes((ch(r), ch(g), ch(b))) * scale for r, g, b in row)
        raw += (b"\x00" + line) * scale
    h, w = len(pic) * scale, len(pic[0]) * scale

    def chunk(t, data):
        return struct.pack(">I", len(data)) + t + data + struct.pack(">I", zlib.crc32(t + data) & 0xFFFFFFFF)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def fixture(prefix, out):
    """The dump's registers, palette and the VRAM bytes its picture reads (the rest cannot change the picture)."""
    d = load(prefix)
    d.reads = set()
    render(d)
    ranges, run = [], []
    for a in sorted(d.reads):
        if run and a == run[-1] + 1:
            run.append(a)
        else:
            if run:
                ranges.append(run)
            run = [a]
    if run:
        ranges.append(run)
    fx = {"regs": d.regs, "pal": d.pal, "info": d.info, "bands": [list(b) for b in d.bands],
          "ranges": [[r[0], bytes(d.vram[a] for a in r).hex()] for r in ranges]}
    with gzip.open(out, "wt") as f:
        json.dump(fx, f)
    return len(d.reads)


def main(argv):
    if len(argv) >= 3 and argv[0] == "--fixture":
        n = fixture(argv[1], argv[2])
        print(f"v9990screen: {argv[2]}: {n} VRAM bytes kept")
        return 0
    if len(argv) < 2:
        print(__doc__)
        return 2
    scale = int(argv[argv.index("--scale") + 1]) if "--scale" in argv else 1
    pic, warn = render(load(argv[0]))
    write_png(argv[1], pic, scale)
    for w in warn:
        print(f"v9990screen: {w}")
    d = load(argv[0])
    if d.bands:
        print(f"v9990screen: bands at lines {[b[0] for b in d.bands]}; timing {d.info.get('timing', '-')}")
    print(f"v9990screen: {argv[1]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
