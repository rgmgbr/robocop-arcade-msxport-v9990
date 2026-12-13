#!/usr/bin/env python3
"""tools/v9k/m2i2/m2i2_extra.py (m2i2, 2026-12-13): map 2's records that m2f's set does not hold, for
tools/v9k/m2d/mkv9map2.py: the HELP bubble and the ITEM marker, converted as m2f converts a piece (each arcade cell's
pens through m2f's penmap of its palette, into the sprite bank bank_of gives that palette).

- The HELP bubble: draw_04 ($854A) draws the frame record hostage_bubble ($3A3BA, palette 4) at the hostage's x, y,
  in list 4 (+$28 4: in front of every sprite), while her +$38 is set, +$43 < 14 and she is alive.
- The ITEM marker: solid_item_mark ($1A2BC, REA 2026-12-13) puts two entries into the solids' list after the solid's
  own, at the solid's D5 (the y word's place) and D6 (the x word's): cell $165 at y word D5 + 2k, cell $166 at
  D5 - (2k + 16), both at x word D6 - 8 (D6 + 6FF8h: palette 7 for D6 >= 8, flags 0), k its +$B (4 down to 0, a
  step every fourth turn: msx/solids.asm sd_mark, SDO_MK's bits 0-2). The solids' frames use the same words (y word
  D5 + dy, x word D6 + dx: MAME m2n tick 337, the crate type 7 at y 32, x 59 and 43, the marker at 52 and 28, x 51),
  so the marker's records are anchored as the solids' (m2f_gen.py solid_ents: mxc06_cells at 0, 0).

- The solids whose colours a sprite bank loses (m2i2, MAME m2n's palette, constant through round 2): a pen whose fit
  colour (m2f's penmap into bank_of's bank) is more than SOL_FIX (CIELAB dE) from the arcade's gets an overlay piece
  in front of its piece: those pixels in the nearest entry of another bank that every band shows as the fit's (bank 1
  entries 1-2: the bottom band's HUD writes 3-15; banks 2-3 entries 1-15). Weapon 2's pickup (type 1, palette 7): its
  red tip (pen 4, dE 61 as bank 2's brown) in bank 1's red (dE 13); the crate type 6: its green (pen 13, dE 46 as bank
  3's olive) in bank 2's green.
records(root, penmap, bank_of, banks) -> {"HELP": [rec], "MARK": [rec k=0 .. k=4], "SOL1": [rec], ...}; a record is a list of pieces
(pixels 16 x 16 uint8 in the bank's pens, bank 1-3, MXC06 flash, ox, oy), the first piece in front (m2f's order: the
arcade's draw order reversed).
"""
import sys
from pathlib import Path

import struct

import numpy as np

HELP_AT = 0x3A3BA       # hostage_bubble (analysis/robocop.sym)
HELP_PAL = 4
MARK_CODES = (0x165, 0x166)
MARK_PAL = 7
SOL_FIX = 25.0
OVERLAYS = {}           # solid type -> {(palette, pen): (bank, entry, dE before, dE after)} (records() fills it)
SOL_SAFE = {1: (1, 2), 2: tuple(range(1, 16)), 3: tuple(range(1, 16))}


def _mods(root):
    root = Path(root)
    for p in (root / "tools", root / "tools" / "v9k"):
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))
    import mkv9game as MK               # noqa: E402
    from robocop_frames import sprite_cells  # noqa: E402
    return MK, sprite_cells


def _record(pcs, cells, penmap, bank_of):
    out = []
    for code, pal, fx, fy, x, y, fl in pcs[::-1]:
        pens = cells[code % len(cells)]
        v = np.where(pens > 0, penmap[pal][pens], 0).astype(np.uint8)
        if fx:
            v = v[:, ::-1]
        if fy:
            v = v[::-1]
        if not v.any():
            continue
        b = int(bank_of[pal])
        assert b in (1, 2, 3), (code, pal, b)
        out.append((np.ascontiguousarray(v), b, bool(fl), int(x), int(y)))
    return out


def _solid_ents(prog, typ):
    """tools/v9k/m2f/m2f_gen.py solid_ents: solid_frames ($1B16A) type typ's entries (the flags word, dy, dx, code,
    palette, 0)."""
    at = struct.unpack_from(">I", prog, 0x1B16A + 4 * typ)[0]
    mask, palw = struct.unpack_from(">HH", prog, at)
    ents, i = [], 0
    while struct.unpack_from(">H", prog, at + 4 + 4 * i)[0] != 0xFFFF:
        code = struct.unpack_from(">H", prog, at + 4 + 4 * i)[0]
        dy, dx = struct.unpack_from(">bb", prog, at + 6 + 4 * i)
        ents.append((0x8000 | (0x0800 if mask >> i & 1 else 0) | (0x2000 if typ == 0x0F else 0), dy, dx, code,
                     palw >> 12, 0))
        i += 1
    return ents


def _arcade_rgb(root):
    """MAME m2n's sprite palettes at tick 400 (the same at ticks 40-1600), 5-bit: [palette][pen] = (r, g, b)."""
    run = Path(root) / "build" / "v9k" / "mame2" / "m2n"
    m = struct.unpack(">1024H", (run / "v9k_pal_00400.bin").read_bytes())
    e = struct.unpack(">1024H", (run / "v9k_palx_00400.bin").read_bytes())
    rgb = np.array([(a & 0xFF, a >> 8, b & 0xFF) for a, b in zip(m, e)], np.int64) >> 3
    return rgb[256:512].reshape(16, 16, 3)


def _solid_fixed(pcs, cells, penmap, bank_of, banks, rgb, lab):
    """A solid's record (as _record) with the overlay pieces; None when no pen of it needs one."""
    L = lambda c: lab((np.asarray(c, np.float64) * 255 / 31).reshape(-1, 3))     # noqa: E731
    over = {}
    for code, pal, fx, fy, x, y, fl in pcs:
        for p in np.unique(cells[code % len(cells)]):
            p = int(p)
            if not p or (pal, p) in over:
                continue
            b0 = int(bank_of[pal])
            d0 = float(np.sqrt(((L(rgb[pal][p]) - L(banks[b0][penmap[pal][p]])) ** 2).sum()))
            if d0 <= SOL_FIX:
                continue
            best = min(((float(np.sqrt(((L(rgb[pal][p]) - L(banks[b][e])) ** 2).sum())), b, e)
                        for b, es in SOL_SAFE.items() if b != b0 for e in es))
            if best[0] < d0:
                over[(pal, p)] = (best[1], best[2], round(d0, 1), round(best[0], 1))
    if not over:
        return None, {}
    out = []
    for code, pal, fx, fy, x, y, fl in pcs[::-1]:
        pens = cells[code % len(cells)]
        for b in sorted({v[0] for (pl, p), v in over.items() if pl == pal}):
            v = np.zeros_like(pens, dtype=np.uint8)
            for (pl, p), (bb, e, _, _) in over.items():
                if pl == pal and bb == b:
                    v[pens == p] = e
            if fx:
                v = v[:, ::-1]
            if fy:
                v = v[::-1]
            if v.any():
                out.append((np.ascontiguousarray(v), b, bool(fl), int(x), int(y)))
        out += _record([(code, pal, fx, fy, x, y, fl)], cells, penmap, bank_of)
    return out, over


def records(root, penmap, bank_of, banks=None):
    MK, sprite_cells = _mods(root)
    root = Path(root)
    prog = (root / "build" / "arcade" / "maincpu.bin").read_bytes()
    cells = sprite_cells(root / "arcade" / "robocop.zip")
    fixed = {}
    if banks is not None:
        from msxlevel import lab
        rgb = _arcade_rgb(root)
        for typ in (0, 1, 6, 7, 0x0B, 0x0C, 0x0E, 0x0F):
            rec_, over = _solid_fixed(MK.mxc06_cells(_solid_ents(prog, typ), 0, 0), cells, penmap, bank_of, banks,
                                      rgb, lab)
            if rec_:
                fixed[f"SOL{typ:X}"] = [rec_]
                OVERLAYS[typ] = over
    help_ = _record(MK.mxc06_cells(MK.enemy_ents(prog, HELP_AT, False, HELP_PAL), 0, 0), cells, penmap, bank_of)
    marks = []
    for k in range(5):
        ents = [(0x8000, 2 * k, -8, MARK_CODES[0], MARK_PAL, 0), (0x8000, -(2 * k + 16), -8, MARK_CODES[1], MARK_PAL, 0)]
        marks.append(_record(MK.mxc06_cells(ents, 0, 0), cells, penmap, bank_of))
    return {"HELP": [help_], "MARK": marks, **fixed}


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[3]
    z = np.load(root / "build" / "v9k" / "map2_m2f" / "fit.npz", allow_pickle=True)
    r = records(root, z["penmap"].astype(np.int64), z["bank_of"], z["banks"].astype(np.int64))
    print("overlays", OVERLAYS)
    for name, recs in r.items():
        for i, rec in enumerate(recs):
            print(name, i, [(b, fl, ox, oy, int((px > 0).sum())) for px, b, fl, ox, oy in rec])
