#!/usr/bin/env python3
"""K3c: map 1's data for the game's V9990 renderer (msx/v9k/v9r.asm, the test ROM): `make v9game`.

    mkv9game.py SET MAINCPU CAPTURE MAP1DIR OUTDIR

The renderer draws what the logic holds (docs/V9990_SPLIT.md, "The render inputs") with the arcade's own pictures:
- the layers: K3b's conversion (MAP1DIR/layers.npz, window A): the patterns' VRAM images (P1: 32 patterns a row of
  8 lines of 128 bytes; layer A at 00000h, layer B at 40000h) and each world column's NROWS name-table entries;
- the palettes: banks 0-1 the layers', 2-3 the sprites' (MAP1DIR/sprites.npz: each arcade palette whole in one bank,
  its pens mapped by penmap);
- the pictures, as the arcade's emitters build them from its own tables (tools/robocop_frames.py,
  tools/enemy_frames.py, tools/msxed209.py): RoboCop's compositions (legs, torso and the muzzle flash, or a whole
  body; player_put_frame), the enemies' frames with their guns (obj_draw, $66F8), ED-209's body and gun (draw_2c),
  the enemies' bullets and his shots (one cell each). A picture is a list of pieces in the V9990's order (the
  arcade's last-drawn piece first: a V9990 sprite listed earlier is in front), each a cell id with its flips, its
  place from the object's anchor and the arcade's flash bit (MXC06's word 2 bit 11: drawn every other frame);
- the cells: each (arcade cell, palette) pair a picture uses, 16 x 16 at 4 bits (P1's nibble order), one facing:
  the renderer mirrors a cell as it uploads it into its VRAM cache;
- the HUD (layout A): the arcade's text characters in K3b's colours (tools/v9k/v9hud.py's assignment, recomputed
  here), each character split by the bank its colours take, and the fixed 2 x 2-character blocks that cover the
  arcade's HUD places; the raster swaps' runs (MAP1DIR/hud.npz).
Writes OUTDIR/v9h.bin (the head: tables, palette, swaps, glyphs, picture index and records), v9p.bin (patterns and
columns), v9c1.bin.. (cells, 512 a blob), v9k.inc (the equates the renderer reads) and v9game.json (counts).
"""
import json
import os
import re
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import v9conv as V  # noqa: E402
import v9recut as RC  # noqa: E402
from mkv9test import pack4  # noqa: E402
from mkv9view import vram_image, ROW0, ROW0_B, NROWS  # noqa: E402
from robocop_frames import frames as robo_frames, sprite_cells  # noqa: E402
from enemy_frames import frame_set, pieces, entries, gun as gun_rec, ARMED  # noqa: E402
from msxhud import char_ROM  # noqa: E402
import msxhud  # noqa: E402
from levelprops import stacks as crate_stacks  # noqa: E402
from v9hud import arcade_pens, hud_picture, cover, assign  # noqa: E402

BANK = 8192
LEGS = list(range(0x0A, 0x15))                          # 0Ah-14h (12h: the legs torso 04h takes)
TORSOS = [0x48, 0x00, 0x01, 0x02, 0x03, 0x04, 0x15, 0x16, 0x17]     # robosprites.asm torso_slots
GUN_TORSOS = (0x00, 0x01, 0x02, 0x03, 0x04)
BODIES = list(range(0x1E, 0x48))                        # r_body 1Eh-47h
ENEMY_TYPES = [0x01, 0x02, 0x05, 0x06, 0x08, 0x0E, 0x1D, 0x2B]   # stage 1's (Makefile enemies) and
                                                        # the field's; palette-15 pieces in +$13 10 or 12
ED_TYPE, ED_PAL = 0x2C, 1
ED_GUNS, ED_GUN_AT, ED_FLASH = 0x3AC0E, 0xBE06, 0x3AC74
EBULLETS = [(0x169, False, False), (0x169, True, False), (0x168, False, False), (0x168, True, False),
            (0x168, True, True), (0x168, False, True), (0x16A, False, False), (0x16A, False, True),
            (0x167, False, False)]                     # tools/msxsprites.py: eb_tab +1 = the kind
SHOTS = [(0x15E, False), (0x15E, True), (0x15F, False), (0x160, False), (0x160, True)]
SHOT_PAL = BULLET_PAL = 4
HUD_SLOT0 = 176                                         # the HUD's pattern slots 176-255 (4 a block: two pairs, one shown, one written); the play's 0-175
TOP_ROWS, BOT_ROWS = (2, 3, 4, 5), (29, 30)
WHEEL_T = 15                                            # (K3f) tools/msxenemies.py: the wheels' pictures a frame
COMP_N = {0x05: 5, 0x06: 2 * WHEEL_T, 0x0E: 6}          # the composites' frames (msxenemies' COMPOSITES)
HOT_BAND = (72, 79)                                     # (K4b) ED-209's fight's crowded lines (K4a's v9lines)
ED_Y, GUNMAN_HI_Y = 479, 359                            # ED-209's y (msx/ed209.asm) and the gunmen's up high (MAME's trace)


def s16(v):
    return v - 65536 if v >= 32768 else v


class Pics:
    def __init__(self, cells):
        self.cells = cells
        self.cell_id = {}                                # (code, pal) -> id
        self.recs = []                                   # records (bytes)
        self.rec_id = {}
        self.raw = []                                    # (K4b) each record's pieces, with their group

    def cell(self, code, pal):
        k = (code & 0x1FFF, pal)
        if k not in self.cell_id:
            self.cell_id[k] = len(self.cell_id)
        return self.cell_id[k]

    def record(self, pcs):
        """pcs: [(code, pal, fx, fy, ox, oy, flash[, group])] in the V9990's order -> the record's number (K4b: the
        group, RoboCop's part, is re-cut on its own: tools/v9k/v9recut.py)."""
        pcs = [tuple(p) + ((0,) if len(p) == 7 else ()) for p in pcs]
        b = bytearray([len(pcs)])
        for code, pal, fx, fy, ox, oy, fl, grp in pcs:
            cid = self.cell(code, pal)
            assert cid < 4096 and -128 <= ox < 128 and -128 <= oy < 128, (code, pal, ox, oy)
            w = cid | (0x8000 if fx else 0) | (0x4000 if fy else 0) | (0x2000 if fl else 0)
            b += struct.pack("<Hbbb", w, ox, oy, grp)
        b = bytes(b)
        if b not in self.rec_id:
            self.rec_id[b] = len(self.recs)
            self.recs.append(b)
            self.raw.append([(code & 0x1FFF, pal, fx, fy, ox, oy, fl, grp) for code, pal, fx, fy, ox, oy, fl, grp in pcs])
        return self.rec_id[b]


def piece_word(key, bank, flash):
    """(K3f; m2f, T12) a record piece's word: the store key (bits 0-11; a cell with its flips is its own key), bit 12
    sprite bank 3, bit 13 MXC06's flash, bit 14 sprite bank 1 (map 2's third bank under design L5; map 1's records hold
    only banks 2 and 3, so they never set it); bank 2 has no bit."""
    assert 0 <= key < 4096 and bank in (1, 2, 3), (key, bank)
    return key | (0x1000 if bank == 3 else 0) | (0x2000 if flash else 0) | (0x4000 if bank == 1 else 0)


def mxc06_cells(ents, X0, Y0):
    """obj_draw's entries (flags, dy, dx', code, pal[, colour]) -> cells (code, pal, fx, fy, x, y, flash) in the arcade's
    draw order, x and y from the object's raster position (MAME's deco_mxc06 as tools/v9k/v9conv.py cells_of)."""
    out = []
    i = 0
    while i < len(ents):
        flags, dy, dx, code, pal, colour = ents[i]
        h = 1 << ((flags & 0x1800) >> 11)
        w = 1 << ((flags & 0x0600) >> 9)
        codes = [code] + [ents[i + k][3] for k in range(1, w) if i + k < len(ents)]
        fx, fy = bool(flags & 0x2000), bool(flags & 0x4000)
        for x, c in enumerate(codes):
            c = (c & 0x1FFF) & ~(h - 1)
            for y in range(h):
                out.append((c + y if fy else c + h - 1 - y, pal, fx, fy, X0 - 15 - dx - 16 * x, Y0 - 15 - dy - 16 * y,
                            bool(colour & 0x0800)))
        i += w
    return out


def enemy_ents(prog, at, facing, obj_pal, gun_at=None):
    pcs = pieces(prog, at) + (pieces(prog, gun_at) if gun_at is not None else [])
    ent = entries(pcs, facing, obj_pal)
    return [(f, dy, dx, code, pal, pcs[k][3]) for k, (f, dy, dx, code, pal) in enumerate(ent)]


def fwd_refs(inc):
    """(C1) Refuse an equate that names one defined further down the include: the assembler takes such a name as 0
    (K4m's G_GND, C1's V9_BL_LT and V9_BL_CAR)."""
    at = {}
    for i, ln in enumerate(inc):
        m = re.match(r"^(\w+):\s+equ\s", ln)
        if m:
            at.setdefault(m.group(1), i)
    bad = []
    for i, ln in enumerate(inc):
        m = re.match(r"^(\w+):\s+equ\s+([^;]*)", ln)
        if m:
            for name in re.findall(r"\b[A-Za-z_]\w*\b", m.group(2)):
                if at.get(name, -1) > i:
                    bad.append(f"{m.group(1)} names {name}, defined further down")
    assert not bad, "v9k.inc: " + "; ".join(bad)


def write_cr4_reserves(out, info, ety, en_tab, envs, rec_lines, robo_tab, body_tab, crs):
    """(CR4) The crowd gate's reserves for map 1 (msx/v9k/v9gate.asm, CR4; docs/V9990_PLAN.md, CR4): for each object, the
    most cells it can put on each line for the rest of its life, from its pictures' cells (rec_lines) and its motion as
    the code bounds it. A list: (anchor, dy, change) entries, anchor 0 the object's y, 1 the street's ground (G_GND, 479),
    2 the window's line 0; the changes summed from the window's top give the most a line (the gate's GWORK differences).
    Its first entry is its first line and its last one past its last (g_cspan). Written as out/v9cls.inc, the gate's data
    in FAR24 (a build file: the cells come from the arcade's set)."""
    G = 479

    def frame_env(typ, frames):                 # the given frames' most a line (every kind and facing), from its y
        base, nf, own = ety[typ]
        e = {}
        for kind in range(3 if own else 1):
            for f in frames:
                for s in range(6):
                    i = base + kind * 6 * nf + (f - 1) * 6 + s
                    if i < len(en_tab) and en_tab[i] not in (None, 0xFFFF):
                        for y, v in rec_lines(en_tab[i], 8 if typ == 0x0E else 0).items():
                            e[y] = max(e.get(y, 0), v)
        return e

    def shift(e, d):
        return {y + d: v for y, v in e.items()}

    def smear(e, h):                            # its pictures anywhere from its place to h px above it
        o = {}
        for y, v in e.items():
            for k in range(h + 1):
                o[y - k] = max(o.get(y - k, 0), v)
        return o

    def emax(*es):
        o = {}
        for e in es:
            for y, v in e.items():
                o[y] = max(o.get(y, 0), v)
        return o

    def eadd(*es):
        o = {}
        for e in es:
            for y, v in e.items():
                o[y] = o.get(y, 0) + v
        return o

    def band(a, b, n):
        return {y: n for y in range(a, b + 1)}

    def gp(e):                                  # a room from the ground: its exact changes
        o, prev = [], 0
        for y in range(min(e), max(e) + 2):
            v = e.get(y, 0)
            if v != prev:
                o.append((1, y, v - prev))
                prev = v
        return o
    # the motions (the code's own numbers): a killed thug's, thrower's or street $01's hop (msx/thrower.asm x_hop: vy
    # -10, en_fall's gravity 1 px a tick: 55 px up), its first death pose held in the air (en_death); $01's jump (v3,
    # msx/obj01.asm o1_jump vy -12, o1_phys +1 a tick: 78 px); a $01 killed off the street (the ledge, a jump's air) a
    # falling $02 at y - 32 with the gunman's death (frames 3-5: msx/cold_far.asm o1_dies), or (another slot) its own
    # death falling to the street; a killed gunman's fall from his y to the street (hop_gm vy 0, en_fall); the
    # motorcycle's jump (msx/bike.asm b5_jump vy -9: 45 px); RoboCop's jump (msx/robocop.asm st_air: 42 px at most) from
    # the street or a crate's top (the crates' boxes, msx/crates.asm cr_in: 32 and 64 px up: 106 px)
    e01, e02, e1d, e2b = envs[0x01], envs[0x02], envs[0x1D], envs[0x2B]
    f345 = frame_env(0x02, [3, 4, 5])
    f10 = frame_env(0x01, [10])
    b2b = emax(e2b, smear(frame_env(0x2B, [6]), 55))
    b1d = emax(e1d, smear(frame_env(0x1D, [9]), 55))
    gren = band(-136, 8, 2)                     # its two grenades at most in flight (thrown from y - 55, vy -5, gravity
    #                                             48/256: 70 px up; rolling on the street at y 472; a cell centred)
    b01 = {1: emax(e01, smear(f10, 55), smear(f345, 32)),
           3: emax(e01, smear(frame_env(0x01, [9]), 78), smear(f10, 78), smear(f345, 110)),
           4: emax(e01, shift(e01, 383 - G), smear(f345, G - (383 - 32)), smear(f10, G - 383))}
    # the shooters' bullets to come (a cell each, centred on the bullet's y; its muzzle flash a cell for its first two
    # pictures): type $01's burst of 4 three ticks apart (msx/obj01.asm o1_fire) across from y - 48, or down from y - 25
    # to the street's spark (y 480 on, its cell to 492): 4 + the flash across, 2 + the flash a line down (11.6-16.5 px
    # apart); the pistol's one shot and its flash; the ledge's (v4) every 47 ticks: across 2 in flight + the flash
    # (the flash a cell at its first place, the muzzle: the down muzzles at y - 25 to y - 10, far23.asm s1_m1, s1_m2)
    fl01 = band(-25 - 8, -10 + 7, 1)
    gun01 = {1: eadd(band(-56, -41, 2), band(-33, 16, 1), fl01), 2: eadd(band(-56, -41, 5), band(-33, 16, 2), fl01)}
    gun01v4 = eadd(band(383 - G - 56, 383 - G - 41, 3), band(383 - G - 33, 16, 1), shift(fl01, 383 - G))
    gun01any = emax(gun01[2], eadd(band(383 - G - 56, 383 - G - 41, 9), band(383 - G - 33, 16, 2), shift(fl01, 383 - G)))
    # the gunman ($02, msx/enemies.asm gm_*): down only, from y + 7 (pistol: one shot, 41 ticks apart) or y + 10 (bursts
    # of 4, 3 ticks apart, every 61): 1 a line, or 2, and the flash about the muzzle (y + 7 to y + 22, or y + 10 to y + 19)
    b02 = {y: emax(shift(e02, y - G), smear(f345, G - y)) for y in (359, 327)}
    gun02 = {1: (-1, 1, 7 - 8, 22 + 7), 2: (2, 2, 10 - 8, 19 + 7)}
    lo3, hi3 = min(f345), max(f345)
    top3 = max(v for y, v in f345.items() if y <= 0)
    low3 = max([v for y, v in f345.items() if y > 0] + [0])
    c02d = [(0, lo3, top3), (1, 1, low3 - top3), (1, hi3 + 1, -low3)]
    assert hi3 > 0 and low3 <= top3, (lo3, hi3, top3, low3)
    e02y = gp(e02)
    c02any = sorted([(0, d, c) for _a, d, c in e02y] + [(0, lo3, top3)] + [(0, 2, 3)]) + \
        [(1, 1, low3 - top3), (1, 17, -3), (1, hi3 + 1, -low3)]
    def rmax(rids):
        o = {}
        for rid in rids:
            if rid != 0xFFFF:
                for y, v in rec_lines(rid, 0).items():
                    o[y] = max(o.get(y, 0), v)
        return o
    robo = rmax(robo_tab + body_tab)            # every picture of his, on the ground
    nl = len(robo_tab) // len(LEGS)
    k14 = LEGS.index(0x14) * nl
    air = rmax(robo_tab[k14:k14 + nl] + body_tab)   # in the air: legs 14h (msx/shots.asm sa8) with any torso, or a body
    TOP = -400
    cls = {
        "c2b": gp(b2b), "c1d": gp(eadd(b1d, gren)), "c1dd": gp(b1d),
        "c01v4g1": gp(eadd(b01[4], gun01v4)), "c01v4d": gp(b01[4]),
        "c01any": gp(eadd(emax(*b01.values()), gun01any)), "c01anyd": gp(emax(*b01.values())),
        "c02d": c02d, "c02any": c02any,
        "c05": gp(smear(envs[0x05], 45)),
        "cr0": gp(emax(robo, shift(robo, 1), smear(air, 42))),
        "crc": gp(emax(robo, shift(robo, 1), shift(robo, -32), shift(robo, -64), smear(air, 106))),
        # his shots (msx/shots.asm, weapons.asm; NSHOTS 3) and the spark (one): weapon 0 across from y - 44 (crouched
        # y - 33) to 42 px up in a jump, 12 px a tick; up and diagonal shots never two on a line (one shot 4 ticks
        # apart at least: 45 px and more between them); weapon 1's fan (3 at once, none on the screen before it): 3
        # rising together, one 22.5 degrees down to the street and its spark there
        "cs0": gp(eadd(band(TOP, -25, 3), band(-94, -25, 1))), "cs1": gp(eadd(band(TOP, -25, 4), band(-24, 17, 2))),
        "chud": [(2, 0, 2), (2, 32, -2), (2, 196, 2), (2, 212, -2)],   # G_HUDM: the HUD's growth (not proven)
        "cbac": [(0, -8, 1), (0, 8, -1)], "cbdn": [(0, -8, 1), (1, 17, -1)], "cbup": [(2, TOP, 1), (0, 8, -1)],
        "cbfl": [(0, -19, 1), (0, 20, -1)], "cgfl": [(0, -78, 1), (1, 9, -1)], "cgrl": [(1, -16, 1), (1, 9, -1)],
    }
    for v in (1, 3):
        for g in (1, 2):
            cls[f"c01v{v}g{g}"] = gp(eadd(b01[v], gun01[g]))
        cls[f"c01v{v}d"] = gp(b01[v])
    for y in (359, 327):
        for g in (1, 2):
            a0, n0, f0, f1 = gun02[g]
            cls[f"c02_{y}_{g}"] = gp(eadd(b02[y], band(y - G + a0, 16, n0), band(y - G + f0, y - G + f1, 1)))
    for t, n in ((0x0E, "c0e"), (0x06, "c06")):
        if t in envs and envs[t]:
            cls[n] = gp(smear(envs[t], 45 if t == 0x0E else 64))   # the motorcycle's explosion and its pieces
    # the play field's explosion (msx/boom.asm, one at a time, ED_PH 0 only): $0E's frames, 3 a line at most, from 47
    # lines over its place to 8 under; a crate's at its y + 24, a grenade's at its y + 7 (472 rolling, 70 px up in flight)
    cy = [c[0] for _x, cr in crs for c in cr]
    assert cy and all(400 <= y <= 480 for y in cy), cy
    bc0, bc1 = min(cy) + 24 - 47 - G, max(cy) + 24 + 8 - G
    bg0, bg1 = (G - 55 - 70 + 7) - 47 - G, (472 + 7) + 8 - G
    cls["cbmc"] = [(1, bc0, 3), (1, bc1 + 1, -3)]
    cls["cbmg"] = [(1, bg0, 3), (1, bg1 + 1, -3)]
    cls["cbmb"] = [(1, min(bc0, bg0), 3), (1, max(bc1, bg1) + 1, -3)]
    xs = [x for x, _cr in crs]
    cz0, cz1 = min(xs) - 16 - 256 - 320, max(xs) + 16       # (camxw) a crate on the window from min - 272 to max + 16
    ANY, ANYW = 0xFF, 0xFFFF
    ctab = [(0x2B, ANY, ANY, ANY, ANYW, "c2b"), (0x1D, ANY, ANY, 0, ANYW, "c1d"), (0x1D, ANY, ANY, 1, ANYW, "c1dd"),
            (0x01, 4, 1, 0, 383, "c01v4g1"), (0x01, 4, ANY, 1, ANYW, "c01v4d"),
            (0x01, 1, 1, 0, ANYW, "c01v1g1"), (0x01, 1, 2, 0, ANYW, "c01v1g2"), (0x01, 1, ANY, 1, ANYW, "c01v1d"),
            (0x01, 3, 1, 0, ANYW, "c01v3g1"), (0x01, 3, 2, 0, ANYW, "c01v3g2"), (0x01, 3, ANY, 1, ANYW, "c01v3d"),
            (0x01, ANY, ANY, 0, ANYW, "c01any"), (0x01, ANY, ANY, 1, ANYW, "c01anyd"),
            (0x02, ANY, ANY, 1, ANYW, "c02d")] + \
           [(0x02, ANY, g, 0, y, f"c02_{y}_{g}") for y in (359, 327) for g in (1, 2)] + \
           [(0x02, ANY, ANY, 0, ANYW, "c02any"), (0x05, ANY, ANY, ANY, ANYW, "c05")] + \
           [(t, ANY, ANY, ANY, ANYW, n) for t, n in ((0x0E, "c0e"), (0x06, "c06")) if n in cls]
    lines = ["; (CR4) the crowd gate's reserves, map 1 (tools/v9k/mkv9game.py write_cr4_reserves; V9_CZ0, V9_CZ1 in v9k.inc:",
             "; no equate here, z80asm reads a forward one as 0)"]
    for n, pr in cls.items():
        assert 0 < len(pr) < 64 and sum(c for _a, _d, c in pr) == 0, (n, pr)
        assert all(-128 <= c < 128 and -32768 <= d < 32768 for _a, d, c in pr), (n, pr)
        lines.append(f"gc_{n}: db {len(pr)}")
        lines += [f"        dw 0{d & 0xFFFF:04X}h\n        db {a},0{c & 255:02X}h" for a, d, c in pr]
    lines.append("g_ctab:")
    lines += [f"        db 0{t:02X}h,0{v:02X}h,0{g:02X}h,0{s:02X}h\n        dw 0{y:04X}h,gc_{n}" for t, v, g, s, y, n in ctab]
    lines.append("        db 0")
    (out / "v9cls.inc").write_text("\n".join(lines) + "\n")

    def most(pr):                               # the counts a line, from the first entry's line (G-anchored lists)
        c, m = 0, {}
        for _a, d, ch in sorted(pr, key=lambda e: e[1]):
            c += ch
            m[d] = c
        return m
    info["cr4"] = {"cz": [cz0, cz1], "cls": {n: pr for n, pr in cls.items()},
                   "most": {n: max(most(pr).values()) for n, pr in cls.items() if all(a == 1 for a, _d, _c in pr)}}
    write_cr4_reserves2(out, info, robo, air, cls)
    return cz0, cz1


# (m2tg) map 2's grounds (world y): the upper street and the lower one; the walkway between (559-623) has no record on it
M2_G1, M2_G2, M2_GT = 479, 735, 511
# (m2tg) map 2's records up high (type, variant, y), from its spawn list (tools/v9k/m2c's R lines: records 2, 5, 26, 28-29,
# 44, 47, 49, 56, 60, 65, 66): their whole-life reserves by y, the fall to their ground included
M2_UP = [(0x01, 4, 319), (0x01, 4, 335), (0x01, 4, 351), (0x01, 4, 623), (0x02, 1, 367), (0x02, 1, 559), (0x02, 1, 623),
         (0x02, 2, 607), (0x02, 1, 607), (0x02, 2, 623), (0x1D, 2, 591)]
# (m2tg) the HUD's sprites by window line on map 2 (m2tg_rooms.py over m2tg's baseline courses: 8 on 0-15, 6 on 16-31,
# 8 on 196-211), one more on each (not proven: the HUD's growth); the van's parts (its riders, the window gunman, his
# flash, the smoke and the fire: class 0 objects of the van's RAM) by window line from T, the most CLR and CLS showed
# (5 on 0-85, 2 on 86-115, 4 on 116-187, 1 on 188-200), one more on each (not proven)
M2_HUD = [(2, 0, 9), (2, 16, -2), (2, 32, -7), (2, 196, 9), (2, 212, -9)]
M2_VAN = [(2, 0, 6), (2, 86, -3), (2, 116, 2), (2, 188, -3), (2, 201, -2)]


def write_cr4_reserves2(out, info, robo, air, cls1):
    """(m2tg) The crowd gate's reserves for map 2 (msx/v9k/v9gate.asm g2_*; docs/V9990_PLAN.md, M2TG): CR4's whole-life
    reserves from map 2's own pictures (m2f's sprites2.npz beside out), every list from the object's y (anchor 0) or
    from the ground under it (anchor 1: M2_G1 at or above it, else M2_G2) or the window's line 0 (anchor 2), at most a
    few pieces each (an upper bound: the gate's cost). Appended to out/v9cls.inc, after map 1's tables in FAR24."""
    p = out.parent / "map2_m2f" / "sprites2.npz"
    z = np.load(p, allow_pickle=True)
    recs2 = [bytes(r) for r in z["recs"]]
    index2 = json.loads(str(z["index"]))
    lines_of = {}

    def rl(rec):
        if rec not in lines_of:
            c, r = {}, recs2[rec]
            for i in range(r[0]):
                _k, _ox, oy = struct.unpack_from("<Hbb", r, 1 + 4 * i)
                for y in range(oy, oy + 16):
                    c[y] = c.get(y, 0) + 1
            lines_of[rec] = c
        return lines_of[rec]

    def fenv(typ, frames=None):                 # its pictures' most a line (every palette, kind and facing), from its y
        e = {}
        for g, t, _pal, fr, _kind, _face, rec in index2:
            if g == "enemies" and t == typ and (frames is None or int(fr) in frames):
                for y, v in rl(rec).items():
                    e[y] = max(e.get(y, 0), v)
        return e

    def shift(e, d):
        return {y + d: v for y, v in e.items()}

    def smear(e, h):
        o = {}
        for y, v in e.items():
            for k in range(h + 1):
                o[y - k] = max(o.get(y - k, 0), v)
        return o

    def drop(e, h):                             # its pictures anywhere from its place down to h px under it
        return smear(shift(e, h), h)

    def emax(*es):
        o = {}
        for e in es:
            for y, v in e.items():
                o[y] = max(o.get(y, 0), v)
        return o

    def eadd(*es):
        o = {}
        for e in es:
            for y, v in e.items():
                o[y] = o.get(y, 0) + v
        return o

    def band(a, b, n):
        return {y: n for y in range(a, b + 1)}

    PIECES = 6

    def pieces(e, anchor=0):                    # (dy, change) entries from its first line: the least excess in PIECES
        lo, hi = min(e), max(e)
        v = [e.get(d, 0) for d in range(lo, hi + 1)]
        n = len(v)
        pre = [0]
        for x in v:
            pre.append(pre[-1] + x)
        inf = 1 << 40
        best = [[inf] * (n + 1) for _ in range(PIECES + 1)]
        cut = [[0] * (n + 1) for _ in range(PIECES + 1)]
        best[0][0] = 0
        mx = {}
        for a in range(n):
            m = 0
            for b in range(a + 1, n + 1):
                m = max(m, v[b - 1])
                mx[a, b] = m
        for k in range(1, PIECES + 1):
            for b in range(1, n + 1):
                for a in range(b):
                    if best[k - 1][a] == inf:
                        continue
                    c = best[k - 1][a] + mx[a, b] * (b - a) - (pre[b] - pre[a])
                    if c < best[k][b]:
                        best[k][b], cut[k][b] = c, a
        k = min(range(1, PIECES + 1), key=lambda k: best[k][n])
        segs, b = [], n
        while k:
            a = cut[k][b]
            segs.append((a, b))
            b, k = a, k - 1
        o, prev = [], 0
        for a, b in reversed(segs):
            val = mx[a, b]
            if val != prev:
                o.append((anchor, lo + a, val - prev))
                prev = val
        o.append((anchor, lo + n, -prev))
        return o

    def flat(top, top_a, bot, bot_a, n):        # a band of n from top (anchor top_a) to past bot (anchor bot_a)
        return [(top_a, top, n), (bot_a, bot, -n)]

    def gnd(y):                                 # (msx/v9k/v9gate.asm g2_base: M2_GT) RoboCop stands at 480 on the street
        return M2_G1 if y <= M2_GT else M2_G2

    env = {t: fenv(t) for t in {e[1] for e in index2 if e[0] == "enemies"}}
    for t in env:
        assert env[t], t
    e01, e02, e1d, e2b, e09 = env[0x01], env[0x02], env[0x1D], env[0x2B], env[0x09]
    f345, f10, f9 = fenv(0x02, {3, 4, 5}), fenv(0x01, {10}), fenv(0x01, {9})
    d2b, d1d, d01 = fenv(0x2B, {6, 7, 8}), fenv(0x1D, {9, 10, 11, 12}), fenv(0x01, {10, 11, 12})
    # the motions as map 1's (write_cr4_reserves: the code's own numbers, the same objects' code on map 2): a death's hop
    # 55 px, $01 v3's jump 78, a $01 killed off the street falls with the gunman's frames from y - 32, a killed gunman
    # falls to his ground; the thrower's grenades (two in flight, from 70 px over y - 55 to the ground's roll); the
    # chainsaw thug $09's leap (158 px up, 234 across: m2h's MAME runs) with every picture of his; the bike's jump 45
    b2b = emax(e2b, smear(fenv(0x2B, {6}), 55))
    b1d = emax(e1d, smear(fenv(0x1D, {9}), 55))
    gren = band(-136, 8, 2)
    b09 = smear(e09, 158)
    b01 = {1: emax(e01, smear(f10, 55), smear(f345, 32)),
           3: emax(e01, smear(f9, 78), smear(f10, 78), smear(f345, 110))}
    b01[2] = emax(b01[1], b01[3])
    fl01 = band(-25 - 8, -10 + 7, 1)
    gun01 = {1: eadd(band(-56, -41, 2), band(-33, 16, 1), fl01), 2: eadd(band(-56, -41, 5), band(-33, 16, 2), fl01)}
    cls = {}
    # living street objects (their y is their ground: anchor 0 throughout)
    cls["c2b"] = pieces(b2b)
    cls["c09"] = pieces(b09)
    cls["c1d"] = pieces(eadd(b1d, gren))
    for v in (1, 2, 3):
        for g in (1, 2):
            cls[f"c01v{v}g{g}"] = pieces(eadd(b01[v], gun01[g]))
    cls["c01any"] = pieces(eadd(emax(*b01.values()), gun01[2]))
    # the pair (the taker $03 and his hostage $04 on one place: msx/ramx.asm x_tk_now), each with a death's hop; the
    # motorcycle with its explosions and debris, its jump
    b03, b04 = smear(env[0x03], 55), smear(env[0x04], 55)
    cls["c03"], cls["c04"] = pieces(b03), pieces(b04)
    cls["cpair"] = pieces(eadd(b03, b04))
    e05 = emax(env[0x05], env.get(0x0E, {}), env.get(0x06, {}))
    cls["c05"] = pieces(smear(e05, 45))
    for t, n in ((0x0E, "c0e"), (0x06, "c06")):
        if t in env:
            cls[n] = pieces(smear(env[t], 45 if t == 0x0E else 64))
    # the objects up high, by their y (anchor 0: their ground's distance is the record's): standing and firing, then
    # falling to their ground when killed; a $01 on its ledge fires across every 47 ticks (2 in flight and the flash)
    up = []
    for t, v, y in M2_UP:
        dg = gnd(y) - y
        if t == 0x01:
            e = emax(e01, smear(shift(f345, dg), dg + 32), smear(shift(f10, dg), dg))
            gun = eadd(band(-56, -41, 3), band(-33, dg + 16, 1), fl01)
            for g in (1, 2):
                n = f"c01v4_{y}_{g}"
                cls[n] = pieces(eadd(e, gun))
                up.append((t, v, g, 0, y, n))
        elif t == 0x02:
            e = emax(e02, smear(shift(f345, dg), dg))
            for g, (a0, n0, f0, f1) in ((1, (-1, 1, 7 - 8, 22 + 7)), (2, (2, 2, 10 - 8, 19 + 7))):
                n = f"c02_{y}_{g}"
                if n not in cls:
                    cls[n] = pieces(eadd(e, band(a0, dg + 16, n0), band(f0, f1, 1)))
                    up.append((t, 0xFF, g, 0, y, n))
        else:
            n = f"c1d_{y}"
            cls[n] = pieces(eadd(emax(e1d, smear(shift(d1d, dg), dg + 55)), band(-136, dg + 8, 2)))
            up.append((t, v, 0xFF, 0, y, n))
    # the dying and the unlisted (any y): one band from its pictures' top over y to its ground's last line, the most of
    # its pictures (and its bullets to come while it lives) on every line between (mixed anchors: y and the ground)
    def band_any(e, extra_top=0, add=0):
        return flat(min(e) - extra_top, 0, max(e) + 1, 1, max(e.values()) + add)
    cls["c01d"] = band_any(emax(e01, d01, f345), 55)
    cls["c02d"] = band_any(emax(e02, f345))
    cls["c1dd"] = band_any(emax(e1d, d1d), 55)
    cls["c2bd"] = band_any(emax(e2b, d2b), 55)
    cls["c01upany"] = band_any(emax(e01, f345, f10), 56, 3)
    cls["c02any"] = band_any(emax(e02, f345), 0, 2)
    cls["c1dupany"] = flat(min(e1d) - 136, 0, 9, 1, max(e1d.values()) + 2)
    # RoboCop (his pictures are map 1's: m2d), his shots (weapon 1's fan, the worst; weapon 2's one shot), the bullets
    # (map 1's lists, anchor 1 the ground under the bullet), the HUD and the van (window lines)
    # RoboCop's room now (map 1's cr0: every picture of his at his y, his jump's 42 px; from his y, ry: 480 on the
    # street, map 1's ground 479 + 1) and his shots (map 1's cs0, weapon 0's, and cs1, weapon 1's fan: msx/v9k/v9gate.asm
    # g2_wp picks one as map 1's g_zone does), from his y
    cls["crob"] = pieces(emax(robo, shift(robo, 1), smear(air, 42)))
    for n in ("cs0", "cs1"):
        assert all(a == 1 for a, _d, _c in cls1[n]), n
        cls[n] = [(0, d - 1, c) for _a, d, c in cls1[n]]
    cls["cvan"] = list(M2_VAN)
    # (m2tg) the live characters' room now (map 1's V9_ENVT and gl_one: every picture of the type at its y, its death's
    # frames with them; the bike's with its explosions'; the explosion's 8 lower, as msx/v9k/v9r.asm obj_slots draws it):
    # g2e_XX, by type in g2_etab (msx/v9k/v9gate.asm g2l_one; where it lands too, by gl_one's rule)
    now = {t: dict(e) for t, e in env.items()}
    if 0x0E in now:
        now[0x0E] = shift(now[0x0E], 8)
    if 0x05 in now:
        now[0x05] = emax(now[0x05], now.get(0x0E, {}), now.get(0x06, {}))
    for t in sorted(now):
        cls["e%02x" % t] = pieces(now[t])
    etab = sorted(now)
    ANY, ANYW = 0xFF, 0xFFFF
    ctab = [(0x2B, ANY, ANY, 0, ANYW, "c2b"), (0x2B, ANY, ANY, 1, ANYW, "c2bd"),
            (0x09, ANY, ANY, ANY, ANYW, "c09")]
    ctab += [(t, v, g, s, y, n) for t, v, g, s, y, n in up]
    ctab += [(0x1D, 1, ANY, 0, ANYW, "c1d"), (0x1D, 2, ANY, 0, ANYW, "c1dupany"), (0x1D, ANY, ANY, 1, ANYW, "c1dd"),
             (0x1D, ANY, ANY, 0, ANYW, "c1d")]
    ctab += [(0x01, v, g, 0, ANYW, f"c01v{v}g{g}") for v in (1, 2, 3) for g in (1, 2)]
    ctab += [(0x01, 4, ANY, 0, ANYW, "c01upany"), (0x01, ANY, ANY, 1, ANYW, "c01d"), (0x01, ANY, ANY, 0, ANYW, "c01any"),
             (0x02, ANY, ANY, 1, ANYW, "c02d"), (0x02, ANY, ANY, 0, ANYW, "c02any"),
             (0x03, ANY, ANY, ANY, ANYW, "c03"), (0x04, ANY, ANY, ANY, ANYW, "c04"), (0x05, ANY, ANY, ANY, ANYW, "c05")]
    ctab += [(t, ANY, ANY, ANY, ANYW, n) for t, n in ((0x0E, "c0e"), (0x06, "c06")) if n in cls]
    lines = ["; (m2tg) the crowd gate's reserves, map 2 (tools/v9k/mkv9game.py write_cr4_reserves2; msx/v9k/v9gate.asm",
             "; g2_*): entries of dy (word), anchor (0 the object's y, 1 the ground under it, 2 the window's line 0), change"]
    for n, pr in cls.items():
        assert 0 < len(pr) < 64 and sum(c for _a, _d, c in pr) == 0, (n, pr)
        assert all(-128 <= c < 128 and -32768 <= d < 32768 for _a, d, c in pr), (n, pr)
        lines.append(f"g2c_{n}: db {len(pr)}")
        lines += [f"        dw 0{d & 0xFFFF:04X}h\n        db {a},0{c & 255:02X}h" for a, d, c in pr]
    lines.append("g2_etab:")
    lines += [f"        db 0{t:02X}h\n        dw g2c_e{t:02x}" for t in etab]
    lines.append("        db 0")
    lines.append("g2_ctab:")
    lines += [f"        db 0{t:02X}h,0{v:02X}h,0{g:02X}h,0{s:02X}h\n        dw 0{y:04X}h,g2c_{n}" for t, v, g, s, y, n in ctab]
    lines.append("        db 0")
    with (out / "v9cls.inc").open("a") as f:      # after map 1's tables (write_cr4_reserves): FAR24's map 1 bytes stay
        f.write("\n".join(lines) + "\n")

    def most(pr, y=0):                          # the most a line of a list placed at world y (ground by gnd)
        c, m = 0, {}
        for a, d, ch in sorted(pr, key=lambda e: (e[1] + (y if e[0] == 0 else gnd(y) if e[0] == 1 else 0))):
            c += ch
            m[d] = c
        return max(m.values())
    info["cr4_2"] = {"cls": {n: pr for n, pr in cls.items()}, "most": {n: most(pr) for n, pr in cls.items()},
                     "entries": sum(len(pr) for pr in cls.values()), "ctab": len(ctab), "etab": etab}


def main(argv):
    if len(argv) != 6:
        sys.exit(__doc__)
    zip_path, prog, cap, m1, out = argv[1], Path(argv[2]).read_bytes(), Path(argv[3]), Path(argv[4]), Path(argv[5])
    out.mkdir(parents=True, exist_ok=True)
    L = np.load(m1 / "layers.npz", allow_pickle=True)
    S = np.load(m1 / "sprites.npz")
    H = np.load(m1 / "hud.npz", allow_pickle=True)
    cells = sprite_cells(Path(zip_path))
    penmap, bank_of = S["penmap"].copy(), S["bank_of"].copy()
    pal8s = V.load_palette(cap)
    for p in range(16):                     # palettes the capture never drew (bank -1): their pens' nearest entries
        if bank_of[p] in (2, 3):            # in bank 2 or 3, whichever costs less (v9conv's rule)
            continue
        src = pal8s[256 + 16 * p:256 + 16 * p + 16].astype(np.float64)
        best = None
        for b in (2, 3):
            bk = np.asarray(S["banks"][b])
            near = V.nearest(src[1:], bk[1:]) + 1
            c = float(V.cost(V.lab(src[1:]), V.lab(V.shown(bk[near]))).trace())
            if best is None or c < best[0]:
                best = (c, b, near)
        bank_of[p] = best[1]
        penmap[p, 1:] = best[2]
        penmap[p, 0] = 0
    P = Pics(cells)
    info = {}

    # --- RoboCop: compositions (legs, torso, flash, left) and bodies (player_put_frame; tools/msxsprites.py's rules)
    frs = robo_frames(prog)

    def robo_pieces(parts):
        drawn = []
        for part, (fr, lf, mirror) in enumerate(parts):
            m = mirror and not fr["flags"] & 0x8000
            pal = fr["w2"] >> 12
            one = []
            for code, dx, dy, tall in fr["pieces"]:
                h = 2 if tall else 1
                dxe = -16 - dx if m else dx
                x0, ylow = -16 - dxe, -16 - dy - lf
                base = code & ~(h - 1) if tall else code
                for r in range(h):          # the upper cell holds the lower code
                    one.append((base + r, pal, m, False, x0, ylow - 16 * (h - 1) + 16 * r, False, part))
            drawn.append(one)
        pcs = [p for one in drawn for p in one]      # the arcade's order: later over earlier
        return pcs[::-1]

    def lift(legs):
        return -11 if legs == 0x13 else 0 if legs == 0x14 else (-1 if (legs - 0x0A) & 2 else 0)

    robo_tab, robo_g = [], []
    green = lambda pcs: [(p[0], 15) + tuple(p[2:]) for p in pcs]     # noqa: E731 (K3o) palette 15: his hit's flash
    for legs in LEGS:
        for t in TORSOS:
            for fl in (0, 1):
                for left in (0, 1):
                    lg = 0x12 if t == 0x04 and legs != 0x14 else legs
                    if legs == 0x12:
                        robo_tab.append(0xFFFF)
                        robo_g.append(0xFFFF)
                        continue
                    parts = [(frs[lg], 0, left), (frs[t], lift(legs), left)]
                    if fl and t in GUN_TORSOS:
                        parts.append((frs[t + 5], lift(legs), False))
                    robo_tab.append(P.record(robo_pieces(parts)))
                    robo_g.append(P.record(green(robo_pieces(parts))))
    body_tab = [P.record(robo_pieces([(frs[b], 0, left)])) for b in BODIES for left in (0, 1)]
    # (K3o) RoboCop's hit flash (player_put_frame: every piece in palette 15 while $FFB25C): the same compositions and
    # bodies, green; their numbers in ENTAB after everything else (V9_ROBOG, V9_BODYG), their keys last
    body_g = [P.record(green(robo_pieces([(frs[b], 0, left)]))) for b in BODIES for left in (0, 1)]

    # --- the enemies (obj_draw; armed types with their gun by +$1E), in +$13 10 and 12
    L32 = lambda a: struct.unpack_from(">I", prog, a)[0]      # noqa: E731
    conv = out.parent.parent / "conv"
    wheel_dx = int(re.search(r"WHEEL_DX:\s*equ\s*(-?\d+)", (conv / "enemies_spr.inc").read_text()).group(1))
    boom_inc = (conv / "boom.inc").read_text()
    bm_dx, bm_dy = (int(re.search(n + r":\s*equ\s*(-?\d+)", boom_inc).group(1)) for n in ("BM_DX", "BM_DY"))

    def comp_cells(typ, f, face, flash=False):
        """(K3f) the types drawn by a routine of their own (tools/msxenemies.py COMPOSITES), at 1:1: the motorcycle
        (draw_05 $8B54: three records by +$39, +$12, +$3A, later on top), the bike's wheels (draw_06 $8BE8: $39182 by
        frame, two wheels 8t px either side of the slot's middle, the slot at the arcade's x - 16 + WHEEL_DX), the
        explosions (draw_0e $54BA: $39716 by type - $0D, then +$12; palette 4)."""
        if typ == 0x05:
            ents = []
            for table, i in zip((0x3900A, 0x39086, 0x390E6), ((1, 1, 1), (2, 1, 2), (3, 2, 3), (4, 2, 4), (5, 3, 5))[f - 1]):
                ents += enemy_ents(prog, L32(table + 4 * (i - 1)), face, 0)
            if flash:       # (K3m) obj_draw $7ABA: every piece in palette 15 while +$2B (a hit's 2-tick flash: MAME 310)
                ents = [(fl, dy, dx, code, 15, cb) for fl, dy, dx, code, pal, cb in ents]
            return mxc06_cells(ents, 0, 0)
        if typ == 0x06:
            rot, t = 1 + (f - 1) // WHEEL_T, (f - 1) % WHEEL_T
            one = mxc06_cells(enemy_ents(prog, L32(0x39182 + 4 * (rot - 1)), False, 0), 0, 0)
            return [(c, p, fx, fy, x - wheel_dx + d, y, fl) for d in (-8 * t, 8 * t) for c, p, fx, fy, x, y, fl in one]
        return mxc06_cells(enemy_ents(prog, L32(L32(0x39716 + 4 * (typ - 0x0D)) + 4 * (f - 1)), face, 4), 0, 0)

    # (fx71) the +$13s that map 1's own list ($DB28, 24 bytes a record: tools/spawnlist.py) gives each type. The street thug's
    # ($2B) is 10 in every record, and only a record makes one (msx/cold_far.asm x_en_spawn: +$13 has no other writer on map 1):
    # its pictures in palette 12 never show, so their numbers have palette 10's and their 30 cells are not stored. (The
    # gunman's, $02, stay: a $01 in palette 12 that dies off the street falls as a $02 with its palette, o1_dies.)
    list_pals, at = {}, 0xDB28
    while struct.unpack_from(">H", prog, at + 2)[0] != 0xFFFF:
        list_pals.setdefault(prog[at], set()).add(prog[at + 12])
        at += 24
    assert list_pals[0x2B] == {10} and list_pals[0x01] == {10, 12}, list_pals
    ety = {}
    en_tab = []
    for typ in ENEMY_TYPES:
        comp = typ in COMP_N
        fs = [None] * COMP_N[typ] if comp else frame_set(prog, typ)
        own = (not comp and any(pc[5] == 15 for at in fs for pc in pieces(prog, at))) or typ == 0x05
        # (K3m) the motorcycle's pieces are palettes 3 and 10, but obj_draw draws every piece in 15 during the flash
        base = len(en_tab)
        for pv, opal in enumerate((10, 12, 15) if own else (10,)):     # (K3f) 15: a hit's flash (+$2B)
            if typ == 0x2B and opal == 12:
                en_tab += en_tab[base:base + len(fs) * 6]
                continue
            for f, at in enumerate(fs, 1):
                for kind in range(3):
                    for face in (0, 1):
                        if comp:
                            cl = comp_cells(typ, f, bool(face), opal == 15)
                        else:
                            g = gun_rec(prog, typ, f, kind) if (typ in ARMED and kind) else None
                            cl = mxc06_cells(enemy_ents(prog, at, bool(face), opal, g), 0, 0)
                        en_tab.append(P.record(cl[::-1]))
        ety[typ] = (base, len(fs), 1 if own else 0)
    # ED-209: its body (frames 1-8) and its gun (1-3) apart; the gun's place by body frame
    ed_fs = frame_set(prog, ED_TYPE)[:8]
    for f, at in enumerate(ed_fs, 1):
        for face in (0, 1):
            en_tab.append(P.record(mxc06_cells(enemy_ents(prog, at, bool(face), ED_PAL), 0, 0)[::-1]))
    ed_base = len(en_tab) - 16
    gun_base = len(en_tab)
    for k in range(3):
        for face in (0, 1):
            en_tab.append(P.record(mxc06_cells(enemy_ents(prog, L32(ED_GUNS + 4 * k), bool(face), ED_PAL), 0, 0)[::-1]))
    gun_at = [(s16(struct.unpack_from(">H", prog, ED_GUN_AT + 4 * f)[0]),
               s16(struct.unpack_from(">H", prog, ED_GUN_AT + 4 * f + 2)[0])) for f in range(8)]
    # bullets and shots: one cell each, centred on their place
    eb_base = len(en_tab)
    for code, fx, fy in EBULLETS:
        en_tab.append(P.record([(code, BULLET_PAL, fx, fy, -8, -8, False)]))
    sh_base = len(en_tab)
    for code, fx in SHOTS:
        en_tab.append(P.record([(code, SHOT_PAL, fx, False, -8, -8, False)]))
    gr_base = len(en_tab)                           # (K3f) the grenades: eb_tab kinds 14-17, type $1E's frames 1-4
    assert gr_base == eb_base + 14
    for at in frame_set(prog, 0x1E)[:4]:
        en_tab.append(P.record(mxc06_cells(enemy_ents(prog, at, False, 10), 0, 0)[::-1]))
    sm_base = len(en_tab)                           # (K3f) ED-209's smoke (draw_2c: $3BB9E by +$43 - 1, palette 4)
    for k in range(4):
        for face in (0, 1):
            en_tab.append(P.record(mxc06_cells(enemy_ents(prog, L32(0x3BB9E + 4 * k), bool(face), 4), 0, 0)[::-1]))
    sm_dy = [s16(struct.unpack_from(">H", prog, 0xBF40 + 2 * (f + 1))[0]) for f in range(8)]   # by body frame 1-8
    # (K3v) ED-209's hit flash (draw_2c: every piece in palette 15 while +$2B, two ticks a hit; K3s's REA): its body, gun
    # and smoke green, laid out as ENTAB's ED_BASE to SM_BASE + 8 (the records between them repeated), so that a flash's
    # record is the normal one + EDFL - ED_BASE (msx/v9k/v9r.asm obj_ed while ex_fl); in ENTAB after everything else
    assert gun_base == ed_base + 16 and eb_base == gun_base + 6
    ed_g = []
    for f, at in enumerate(ed_fs, 1):
        for face in (0, 1):
            ed_g.append(P.record(green(mxc06_cells(enemy_ents(prog, at, bool(face), ED_PAL), 0, 0)[::-1])))
    for k in range(3):
        for face in (0, 1):
            ed_g.append(P.record(green(mxc06_cells(enemy_ents(prog, L32(ED_GUNS + 4 * k), bool(face), ED_PAL), 0, 0)[::-1])))
    ed_g += en_tab[eb_base:sm_base]
    for k in range(4):
        for face in (0, 1):
            ed_g.append(P.record(green(mxc06_cells(enemy_ents(prog, L32(0x3BB9E + 4 * k), bool(face), 4), 0, 0)[::-1])))
    assert len(ed_g) == sm_base + 8 - ed_base
    # (K3k) the enemies' bullets by their direction (task_14 $73A2: $3893E by type, then by proj_dirs' picture +$12
    # ($70D2 + 12d + 8: 1 across, 2-4 the slopes, 5 down), flips +$14 X, +$15 Y; one cell, palette 4, centred):
    # types 0-2 (the gunmen's: $169, $168, $16A) and type 5 (ED-209's shells: $6A8, $6A6, $6A7, $6A5), 16 each
    def proj_cell(typ, d):
        frame, fx, fy = prog[0x70D2 + 12 * d + 8], prog[0x70D2 + 12 * d + 10], prog[0x70D2 + 12 * d + 11]
        at = L32(L32(0x3893E + 4 * typ) + 4 * frame)
        assert struct.unpack_from(">H", prog, at)[0] == 1, f"type {typ} direction {d}: one piece"
        return struct.unpack_from(">H", prog, at + 4)[0], bool(fx), bool(fy)
    ebd_base = len(en_tab)
    for typ in (1, 5):
        for d in range(16):
            code, fx, fy = proj_cell(typ, d)     # (K3n) FUN_74BA: +$14 flips X; +$15 only mirrors the piece's dy
            en_tab.append(P.record([(code, BULLET_PAL, fx, False, -8, -8, False)]))   # (-16 - dy: centred, no change)
    # (K3n) the bullets' muzzle flash: task_14's second FUN_74BA while +$1E, for types 0-4, 7, 8 ($389CE by type, then by
    # proj_dirs' picture; one cell, palette 4, centred on the first place +$18/+$1A, flipped in X as the bullet): types
    # 0-2's ($16C across, $16B the slopes, $16D down), by direction 0-15
    ebf_base = len(en_tab)
    for d in range(16):
        frame, fx = prog[0x70D2 + 12 * d + 8], prog[0x70D2 + 12 * d + 10]
        at = L32(L32(0x389CE + 4) + 4 * frame)
        assert struct.unpack_from(">H", prog, at)[0] == 1, f"flash direction {d}: one piece"
        en_tab.append(P.record([(struct.unpack_from(">H", prog, at + 4)[0], BULLET_PAL, bool(fx), False, -8, -8, False)]))
    # (K3k) weapon 1's shots (the three-way gun, map 1's pickup) by direction 0-15 (0 up, clockwise): shot_frames
    # $1583E[1][d] frame 0 (cells $150-$154), mirrored as task_0d's shot_emit does (MAME: $151 X at 15, $153 Y at 5):
    # X for the left half (9-15), Y for the lower (5-11)
    w1_base = len(en_tab)
    for d in range(16):
        at = L32(L32(L32(0x1583E + 4) + 4 * d))
        code = struct.unpack_from(">H", prog, at + 8)[0]
        en_tab.append(P.record([(code, SHOT_PAL, 9 <= d <= 15, 5 <= d <= 11, -8, -8, False)]))
    # (K3k) the police car ($19, obj_19 $9004; map 1's first spawn record at (295, 479), facing right): frames 1-4,
    # its roof light the last piece ($4DA, $4DB, $4DC, $4DB, 4 ticks each: msx/props.asm an_phase 0-3)
    car_base = len(en_tab)
    car_fs = frame_set(prog, 0x19)[:4]
    for at in car_fs:
        en_tab.append(P.record(mxc06_cells(enemy_ents(prog, at, False, 5), 0, 0)[::-1]))
    car_x0 = min(x for c, p, fx, fy, x, y, fl in mxc06_cells(enemy_ents(prog, car_fs[0], False, 5), 0, 0))
    car_x1 = max(x for c, p, fx, fy, x, y, fl in mxc06_cells(enemy_ents(prog, car_fs[0], False, 5), 0, 0)) + 16
    info["car"] = [[(f"{c:03X}", p, fx, fy, x, y) for c, p, fx, fy, x, y, fl in
                    mxc06_cells(enemy_ents(prog, at, False, 5), 0, 0)] for at in car_fs]

    def solid_ents(typ):
        """(K3f) a solid's picture (FUN_19fae: $1B16A by type: a mask, bit i entry i two cells high, the palette word,
        then code, dy, dx until $FFFF), as tools/levelprops.py draw_solid reads it."""
        at = L32(0x1B16A + 4 * typ)
        mask, palw = struct.unpack_from(">HH", prog, at)
        ents, i = [], 0
        while struct.unpack_from(">H", prog, at + 4 + 4 * i)[0] != 0xFFFF:
            code = struct.unpack_from(">H", prog, at + 4 + 4 * i)[0]
            dy, dx = struct.unpack_from(">bb", prog, at + 6 + 4 * i)
            ents.append((0x8000 | (0x0800 if mask >> i & 1 else 0) | (0x2000 if typ == 0x0F else 0), dy, dx, code,
                         palw >> 12, 0))
            i += 1
        return ents
    cr_tab, cr_recs = bytearray(), []               # (K3f) stage 1's crates (task_18's solids, msx/crates.asm): each
    crs = crate_stacks(prog, 1)                     # stack's top crate (bit 0), lower (bit 1), pickup (bit 2): record, x, y
    assert len(crs) <= 4, f"{len(crs)} stacks of crates"
    for x, crates in crs:
        objs = {}
        for k, (y, t, b) in enumerate(crates):
            objs[1 << (k if len(crates) == 2 else 1)] = (t, x, y)
            if k == len(crates) - 1 and b < 6:
                objs[4] = (b, x, y + 8)
        for bit in (1, 2, 4):
            if bit in objs:
                t, ox, oy = objs[bit]
                r = P.record(mxc06_cells(solid_ents(t), 0, 0)[::-1])
                cr_recs.append(r)
                cr_tab += struct.pack("<Hhh", r, ox, oy)
            else:
                cr_tab += struct.pack("<Hhh", 0xFFFF, 0, 0)

    # (fx71) the flash at ED-209's gun ($BF52, which task_14 $74AC calls for its shells: list $3AC74 by the gun's frame and
    # the picture, 0 in the shell's first tick and 1 in its third; palette 4; at the shell's first place, mirrored with the
    # shell): the gun's frames 1-3 facing right, two pictures each, then facing left (k = (gun - 1) x 2 + the picture, + 6
    # facing left, as tools/v9k/oc3/oc3_sprites.py's for round 8). The last records, keys and cells, and their ENTAB numbers
    # (V9_EDMF) are free ones of ed_g's (below): nothing else moves
    ed_fl = []
    for k in range(12):
        cs = mxc06_cells(enemy_ents(prog, L32(ED_FLASH + 4 * (k % 6)), False, 4), 0, 0)
        ed_fl.append(P.record([(c, pl, fx ^ (k >= 6), fy, -14 - x if k >= 6 else x, y, fl)
                               for c, pl, fx, fy, x, y, fl in cs][::-1]))

    # --- (K4b) the cells: each record's pictures re-cut to its pixels (tools/v9k/v9recut.py; V9K_RECUT=0: the arcade's
    # cells as they are), each new cell in one orientation with its bank (2 or 3); a piece's word: the cell id, bit 12
    # bank 3, 13 MXC06's flash, 14-15 its flips
    def piece_img(code, pal, fx, fy):
        pens = cells[code % len(cells)]
        v = np.where(pens > 0, penmap[pal][pens], 0).astype(np.uint8)
        v = v[:, ::-1] if fx else v
        return np.ascontiguousarray(v[::-1] if fy else v)
    # the crowded band of ED-209's fight (K4a: lines 72-79, camera fixed: ED-209 at y 479, the gunmen up high at 359)
    # as rows of its records, weighed first by the cut: its body, its smoke (at SMDY by frame), its gun (at the gun's
    # place by frame) and the gunmen's ($02) pictures
    hot = {}
    band = range(HOT_BAND[0], HOT_BAND[1] + 1)
    ed_line = ED_Y - V.CAM_Y - V.WIN_TOP

    def add_hot(rids, dys):
        for rid in rids:
            hot.setdefault(rid, set()).update(ln - dy for ln in band for dy in dys)
    add_hot(en_tab[ed_base:ed_base + 16], [ed_line])
    add_hot(en_tab[sm_base:sm_base + 8], [ed_line + d for d in set(sm_dy)])
    add_hot(en_tab[gun_base:gun_base + 6], [ed_line + gy for gx, gy in set(gun_at)])
    b02, n02, own02 = ety[0x02]
    add_hot(en_tab[b02:b02 + n02 * 6 * (1 + own02)], [GUNMAN_HI_Y - V.CAM_Y - V.WIN_TOP])
    new, NC, rstats = RC.recut_all(P.raw, piece_img, bank_of, enabled=os.environ.get("V9K_RECUT", "1") != "0", hot=hot)
    cell_bank = [int(b) for b in NC.banks]
    assert all(b in (2, 3) for b in cell_bank), "a sprite cell outside banks 2-3"
    cell_bytes = [bytes(b for row in img for b in pack4([int(x) for x in row])) for img in NC.imgs]
    ncell = len(cell_bytes)
    recs = []
    for pcs_new in new:
        b = bytearray([len(pcs_new)])
        for cid, fx, fy, fl, ox, oy in pcs_new:
            assert cid < 4096 and -128 <= ox < 128 and -128 <= oy < 128, (cid, ox, oy)
            b += struct.pack("<Hbb", cid | (0x8000 if fx else 0) | (0x4000 if fy else 0) | (0x2000 if fl else 0) |
                             (0x1000 if cell_bank[cid] == 3 else 0), ox, oy)
        recs.append(bytes(b))
    sb = np.array([s[0] for s in rstats]).reshape(-1, 4)
    sa = np.array([s[1] for s in rstats]).reshape(-1, 4)
    info["recut"] = {"layers": len(rstats), "kept": sum(1 for s in rstats if s[2]), "sprites_before": int(sb[:, 2].sum()),
                     "sprites_after": int(sa[:, 2].sum()), "fullest_line_before": int(sb[:, 1].sum()),
                     "fullest_line_after": int(sa[:, 1].sum()), "fight_band_before": int(sb[:, 0].sum()),
                     "fight_band_after": int(sa[:, 0].sum()), "waste_before": int(sb[:, 3].sum()),
                     "waste_after": int(sa[:, 3].sum()), "pieces_before": sum(len(r) for r in P.raw),
                     "pieces_after": sum(len(r) for r in new)}
    print("mkv9game: the re-cut", info["recut"])
    # (K3f) the store: every (cell, flips) the records use, uploaded once at power-on into VRAM lines no table shows
    # (layer A's space); a picture's new cells are then copied into the sprite cache by the command engine (LMMM)
    # in place of the CPU's flipping upload. A piece's word: its key (the store index, 12 bits), bit 12 bank 3,
    # bit 13 MXC06's flash.
    # The store holds what fits in layer A's free lines; the keys past it (V9_NSTORE on) are uploaded by the CPU as
    # before. The keys are numbered by the pictures' groups, the bursts' first: the shots and bullets, the enemies
    # (their own palettes first), ED-209, RoboCop's compositions, then his whole bodies.
    keys, key_id, groups = [], {}, []
    own_pv = [base + i for typ, (base, nf, own) in ety.items() for i in range(nf * 6 * (1 + own))
              if i < nf * 6]
    robo_v = [v for v in robo_tab if v != 0xFFFF]
    order = (cr_recs + [en_tab[i] for i in range(eb_base, len(en_tab))] + [en_tab[i] for i in own_pv] + robo_v +
             [en_tab[i] for i in range(ed_base, eb_base)] + list(en_tab[:ed_base]) + body_tab +
             [v for v in robo_g if v != 0xFFFF] + body_g + ed_g + ed_fl)    # (K3v) ED-209's flash's keys last, (fx71) then its gun's
    names = ["crates"] * len(cr_recs) + ["bullets+shots"] * (len(en_tab) - eb_base) + ["enemies"] * len(own_pv) + ["RoboCop"] * len(robo_v) + \
        ["ED-209"] * (eb_base - ed_base) + ["enemies (other palette)"] * ed_base + ["bodies"] * len(body_tab) + \
        ["his flash"] * (len(robo_v) + len(body_g)) + ["ED-209's flash"] * len(ed_g) + ["the flash at ED-209's gun"] * len(ed_fl)
    for rid, nm in zip(order, names):
        r = recs[rid]
        for k in range(r[0]):
            w = struct.unpack_from("<H", r, 1 + 4 * k)[0]
            kk = 4 * (w & 0x0FFF) + (2 if w & 0x8000 else 0) + (1 if w & 0x4000 else 0)
            if kk not in key_id:
                key_id[kk] = len(keys)
                keys.append(kk)
        if not groups or groups[-1][0] != nm:
            groups.append([nm, 0])
        groups[-1][1] = len(keys)
    for i, r in enumerate(recs):
        b = bytearray(r)
        for k in range(r[0]):
            w = struct.unpack_from("<H", b, 1 + 4 * k)[0]
            kk = 4 * (w & 0x0FFF) + (2 if w & 0x8000 else 0) + (1 if w & 0x4000 else 0)
            struct.pack_into("<H", b, 1 + 4 * k, piece_word(key_id[kk], cell_bank[w & 0x0FFF], w & 0x2000))
        recs[i] = bytes(b)
    assert len(keys) < 4096, f"{len(keys)} keys"
    info["key_groups"] = groups
    print("mkv9game: keys by group (cumulative):", groups)

    # --- the HUD: K3b's colours (v9hud.py's assignment), the glyphs by group, the blocks
    rom = char_ROM(zip_path)
    pal8 = V.load_palette(cap)
    free = {"top": {1: list(L["free_top"][0]), 0: list(L["free_top"][1])},
            "bot": {1: list(L["free_bot"][0]), 0: list(L["free_bot"][1])}}
    dumps = sorted(int(f.stem[-5:]) for f in cap.glob("v9k_text_*.bin") if int(f.stem[-5:]) >= 40)
    words_t = {t: struct.unpack(">4096H", (cap / f"v9k_text_{t:05d}.bin").read_bytes()) for t in dumps}
    groups = {"top": TOP_ROWS, "bot": BOT_ROWS}
    glyph_words = {
        "top": [0x0082, 0x0080, 0x0081] + [0x30 + d for d in range(10)] + [0x6100, 0x6101, 0x6102] +
               [0x6030 + d for d in range(11)] + [0x1000 + c for c in range(0xC4, 0xC8)] +
               [0x7000 + c for c in range(0x70, 0x74)] + [0x2000 + c for c in range(0xAA, 0xC4)],
        "bot": [0x5084, 0x5085, 0x5086, 0x5087] + [0x4064 + k for k in range(8)] + [0x408F] +
               [0x2045, 0x204E, 0x204D, 0x2059] + [0x2064 + k for k in range(8)] + [0x208F]}
    # (K3f) the bars: $64 full, $64 + 8 - the points (1-7); (K3m) an empty cell is $8F, the grey ticks (hud_power $1FF2),
    # the ninth glyph of each bar (K3f took $6C, a char the arcade never shows there)
    glyphs, gl_index, blocks = [], {}, []
    life_glyph = 0
    for g, rows in groups.items():
        weight = {}
        per = []
        for t in dumps:
            pic = hud_picture(rom, words_t[t], pal8, rows)
            per.append(pic)
            for v, n in zip(*np.unique(pic[pic >= 0], return_counts=True)):
                weight[int(v)] = weight.get(int(v), 0) + int(n)
        cols = sorted(weight)
        five = sorted({tuple(int(x) for x in V.to5(pal8[v].astype(np.int64))) for v in cols})
        num = {v: five.index(tuple(int(x) for x in V.to5(pal8[v].astype(np.int64)))) for v in cols}
        fr = {b: e for b, e in free[g].items() if e}
        while len(five) > sum(len(e) for e in fr.values()):          # v9hud.py's merge, the same order
            lab5 = V.lab(V.shown(np.array(five)))
            dd = np.sqrt(((lab5[:, None] - lab5[None]) ** 2).sum(-1)) + np.eye(len(five)) * 1e9
            i, j = np.unravel_index(np.argmin(dd), dd.shape)
            wt = [sum(weight[v] for v in cols if num[v] == q) for q in range(len(five))]
            keep, drop = (i, j) if wt[i] >= wt[j] else (j, i)
            num = {v: (keep if q == drop else q) for v, q in num.items()}
            used5 = sorted(set(num.values()))
            five = [five[q] for q in used5]
            num = {v: used5.index(q) for v, q in num.items()}
        allc = []
        for pic in per:
            for _, _, c in cover(pic):
                allc.append(np.where(c >= 0, np.vectorize(lambda v: num.get(int(v), -1))(c), -1))
        bank_of_c = assign(allc, fr, len(five))
        entry = {}
        for b in fr:
            mine = [i for i in range(len(five)) if bank_of_c[i] == b]
            for i, e in zip(mine, fr[b][len(fr[b]) - len(mine):]):
                entry[i] = (b, e)
        lab_cols = V.lab(V.shown(np.array(five)))
        for w in glyph_words[g]:
            pens = arcade_pens(rom, w & 0xFFF)
            img = {0: np.zeros((8, 8), np.uint8), 1: np.zeros((8, 8), np.uint8)}
            for (yy, xx) in zip(*np.nonzero(pens)):
                v = (w >> 12) * 16 + int(pens[yy, xx])
                if v in num:
                    ci = num[v]
                else:                                   # a colour the capture never showed here: the nearest
                    lv = V.lab(V.shown(np.array([V.to5(pal8[v].astype(np.int64))])))[0]
                    ci = int(np.argmin(((lab_cols - lv) ** 2).sum(-1)))
                b, e = entry[ci]
                img[b][yy, xx] = e
            mask = (1 if img[0].any() else 0) | (2 if img[1].any() else 0)
            gl_index[(g, w)] = len(glyphs) + 1
            glyphs.append(bytes([mask]) + bytes(b for r in img[0] for b in pack4([int(x) for x in r])) +
                          bytes(b for r in img[1] for b in pack4([int(x) for x in r])))
        if g == "top":      # (K3w) his lives' icon: the MSX2 edition's helmet (tools/msxhud.py LIFE_ICON, the user's choice
            # of 2026-11-11), each of its colours as this group's nearest (CIELAB); the visor's black inside the helmet,
            # the cell's other pixels clear (the play shows there, as round the arcade's characters)
            near = {}
            for ch, rgb in (("W", (255, 255, 255)), ("G", (146, 146, 146)), ("S", (224, 160, 112)), (".", (0, 0, 0))):
                lv = V.lab(V.shown(np.array([[round(c * 31 / 255) for c in rgb]])))[0]
                near[ch] = int(np.argmin(((lab_cols - lv) ** 2).sum(-1)))
            img = {0: np.zeros((8, 8), np.uint8), 1: np.zeros((8, 8), np.uint8)}
            for yy, line in enumerate(msxhud.LIFE_ICON):
                xs = [x for x, ch in enumerate(line) if ch != "."]
                for xx, ch in enumerate(line):
                    if ch == "." and not (xs and xs[0] < xx < xs[-1]):
                        continue
                    b, e = entry[near[ch]]
                    img[b][yy, xx] = e
            mask = (1 if img[0].any() else 0) | (2 if img[1].any() else 0)
            life_glyph = len(glyphs) + 1
            glyphs.append(bytes([mask]) + bytes(b for r in img[0] for b in pack4([int(x) for x in r])) +
                          bytes(b for r in img[1] for b in pack4([int(x) for x in r])))
            print("mkv9game: the life icon's colours (5 bits):", {ch: five[i] for ch, i in near.items()})
            # (jytime) TIME's one pen: the arcade draws its label and digits in palette 6, and in palette 2 under 0:30 (hud_time
            # $2292). Pen 1 of the two (87 % of the letters' coloured pixels; pen 5, the rest, is its darker shade, which the
            # merge above gave the same entry): msx/v9k/v9hud.asm hud_build writes the other palette's G and B over the pen's
            # in the blank's runs. So no glyph of the group but TIME's may have it
            tcol_e = entry[num[6 * 16 + 1]]
            tcol = [[int(x) for x in V.to5(pal8[q * 16 + 1].astype(np.int64))] for q in (6, 2)]
            assert tcol[0] == list(five[num[6 * 16 + 1]]) and tcol[0][0] == tcol[1][0], ("TIME's yellow and red", tcol)
            for w2, i2 in [(w2, i2) for (_, w2), i2 in gl_index.items()] + [(0, life_glyph)]:
                cell = glyphs[i2 - 1][1 + 32 * tcol_e[0]:][:32]
                has = any(tcol_e[1] in (b >> 4, b & 15) for b in cell)
                assert has == (w2 >> 12 == 6), ("TIME's pen in another glyph, or a glyph of TIME's without it", hex(w2))
        # the blocks: the union of the run's occupied columns, covered left to right (v9hud.py cover)
        y0 = V.HUD_TOP if g == "top" else V.HUD_BOT
        for pr in range(0, len(rows), 2):
            occ = [any(words_t[t][rows[pr + k] * 32 + c] & 0xFFF for t in dumps for k in (0, 1)) for c in range(32)]
            if g == "bot":      # (K3m) the bars' whole reach, seen or not: POWER (col 9) and its 10 cells at most
                for c in range(8, 23):      # (cols 13-22: r_emax 80), ENEMY (col 8) and its 8 (13-20); an empty
                    occ[c] = True           # block takes no sprite (HUDM 0)
            c = 0
            while c < 32:
                if occ[c]:
                    blocks.append((rows[pr], c, 8 * c, y0 + 8 * pr))
                    c += 2
                else:
                    c += 1
    assert 4 * len(blocks) <= 256 - HUD_SLOT0, f"{len(blocks)} HUD blocks"
    swaps = json.loads(str(H["swaps"][0]))
    # (K3t) map 1's police car: every colour of the arcade's, each pixel in the layer whose bank holds it on its band
    # (tools/v9k/v9car.py: layer B's patterns and columns too, and the swaps' runs it adds)
    import v9car
    FP, FCOL, BPAT, BCOL, car_eq, car_rep, car_runs = v9car.bake(
        L, S, info["car"], int(H["il"][1]), ROW0, (0x7C000 + ROW0 * 128) & 0xFFFF, (0x7E000 + ROW0_B * 128) & 0xFFFF,
        sprite_cells(Path(zip_path)), V.load_palette(cap), str(out / "car_layers.png"))
    info["car_layer_a"] = car_rep
    swaps["blank"] = swaps["blank"] + car_runs["blank"]
    swaps["car"] = car_runs["car"]
    # (K3t) map 1's traffic light (the user's map 1 item 14): the arcade's red lamp is an object ($07, obj_07 $8C0A, spawn
    # record $DC48, trigger (815, 304)) whose frame toggles every 16 ticks from its spawn: frame 1 the cell $8B (palette 4,
    # flipped) at world (829, 289), frame 2 none. All 32 of its pixels lie on the light's black (layer A's entry 1), so
    # here its bright core (16 pixels; its dark-red rim stays black) is layer A's entry 7 (no scenery pixel uses it on the top band's lines in the whole map): the blank's
    # last run sets it in the top band, black, and obj_lmp writes its red byte while lit; MID's last run puts its play
    # colour back. Its scenery pixels on lines 32-39 (16, the light's foot, world x 830-833) leave entry 7 for their
    # nearest, so that no pixel of it is on the lines MID's runs are written in.
    LMP_X, LMP_Y, LMP_E = 829, 289, 7
    from msxlevel import lab as cielab
    fl = L["front_idx"]
    assert not (fl[V.WIN_TOP - 256:V.WIN_TOP - 256 + 32] == LMP_E).any(), "the lamp's entry is used on the top band"
    lpal = V.load_palette(cap).astype(np.int64)
    lpen = V.cell_pens(sprite_cells(Path(zip_path)), 0x8B, True, False).astype(np.int64)
    lrgb = lpal[256 + 4 * 16 + lpen[lpen > 0]]
    lamp_r = int(V.to5(lrgb).max(0)[0])                       # the brightest red's R (G, B 0): one byte to write
    lfp = [p for p in FP]
    fb = [int(v) for v in L["front_box"]]
    lm = np.zeros((L["front_idx"].shape), bool)
    lm[LMP_Y - 256:LMP_Y - 240, LMP_X - 256:LMP_X - 240] = lpen > 0
    assert (fl[lm] == 1).all(), "the lamp's pixels are not all on the light's black"
    lr5 = np.zeros(lpen.shape, np.int64)
    lr5[lpen > 0] = V.to5(lrgb)[:, 0]
    lm[LMP_Y - 256:LMP_Y - 240, LMP_X - 256:LMP_X - 240] = lr5 >= 15  # its bright core (16 of 32): the dark rim stays black
    near7 = int(np.array([e for e in range(1, 14) if e != LMP_E])[
        V.cost(cielab(V.shown(L["bank1"][LMP_E:LMP_E + 1].astype(np.int64))),
               cielab(V.shown(L["bank1"][[e for e in range(1, 14) if e != LMP_E]].astype(np.int64)))).argmin(1)[0]])
    foot = np.zeros_like(lm)
    foot[V.WIN_TOP - 256 + 32:V.WIN_TOP - 256 + 40] = fl[V.WIN_TOP - 256 + 32:V.WIN_TOP - 256 + 40] == LMP_E
    for ty in range(32, 64):
        for tx in range(32, fl.shape[1] // 8 + 32):
            blk = fl[ty * 8 - 256:ty * 8 - 248, tx * 8 - 256:tx * 8 - 248]
            ml, mf = lm[ty * 8 - 256:ty * 8 - 248, tx * 8 - 256:tx * 8 - 248], foot[ty * 8 - 256:ty * 8 - 248, tx * 8 - 256:tx * 8 - 248]
            if ml.any() or mf.any():
                c, r = tx - fb[0] // 8, ty - fb[1] // 8
                nb = np.asarray(lfp[int(FCOL[c, r])], np.uint8).copy()
                nb[ml] = LMP_E
                nb[mf] = near7
                FCOL[c, r] = len(lfp)
                lfp.append(nb)
    FP = np.array(lfp, np.uint8)
    swaps["blank"] = swaps["blank"] + [[1, LMP_E, [[0, 0, 0]]]]
    swaps["mid"] = swaps["mid"] + [[1, LMP_E, [L["bank1"][LMP_E].tolist()]]]   # (last: v9scenes reads the first)
    info["lamp"] = {"red_R": lamp_r, "core_px": int(lm.sum()), "entry": LMP_E, "foot_px": int(foot.sum()), "foot_to": near7,
                    "foot_colour": L["bank1"][near7].tolist(), "arcade_reds": [list(map(int, c)) for c in V.to5(lrgb)]}
    lmp_run = len(swaps["blank"]) - 1             # (K3u) the lamp's run: its R byte is SW_LMPR
    # (K3v) the traffic light as the arcade draws it, K3u's way (c) (the user's map 1 item 15, the user's choice):
    # tools/v9k/v9light.py; its runs follow the counted ones (msx/v9k/v9r.asm lt_cnt counts them in at its cameras)
    import v9light
    cam_lt = V.camera(cap)
    FP, FCOL, BPAT, lt_runs, lt_eq, lt_rep = v9light.bake(L, FP, FCOL, BPAT, prog, V.decode_tiles(V.region(zip_path, "tiles1")),
                                                          lpal, lm, int(cam_lt[:, 4].min()), int(cam_lt[:, 4].max()))
    ncount = {"blank": len(swaps["blank"]), "mid": len(swaps["mid"])}
    swaps["blank"] = swaps["blank"] + lt_runs["blank"]
    swaps["mid"] = swaps["mid"] + lt_runs["mid"]
    swaps["lt"] = lt_runs["lt"]
    info["light"] = lt_rep

    # (TM2A) no palette write while the V9990 draws (the real chip shows a write as a dot where the beam is; docs/
    # V9990_PLAN.md, TM2A): the blank's runs go into the vertical blank (msx/v9k/v9r.asm, the line interrupt at
    # V9_IL_BLK), the bands' into the lines' horizontal blanks (bandw: V9_BANDN bytes a line, each run from a new line;
    # 3: the R800's OTIR to P#1 is 2.0 us a byte in openMSX, with a 3.3-us stall about every 32 us (TM2A's run A2)).
    # Each band's entries keep their final colours; its runs are ordered so that each entry changes on lines that show
    # neither its old nor its new colour (tools/v9k/v9win.py --plan checks it at every camera of the map):
    # (TM2E) Each order leaves every entry at least 3 lines of slack for a band that starts late (the line interrupt held
    # back by another interrupt's routine; tools/v9k/v9win.py --plan --late N, tools/v9k/v9slack.py's exact search), and
    # no entry is rewritten with the colour it already has:
    # - MID (line V9_BL_MID, 27): bank 0's 9-15, layer A's 14-15 (v9scenes.py's run: the first of layer A's), the lamp's
    #   7, bank 0's 4-8 (7 lines of slack); MIDL, the light's cameras' own from the same line: layer A's 7, bank 0's 7-8
    #   and 6, layer A's 14-15, bank 0's 1, 9-15 and 3-5 (3 lines); bank 0's 2 left out (the blank's light run writes it
    #   with the play's colour);
    # - LT (line V9_BL_LT): the light's layer-A colours out (10, then 13-14: the scene's, copied from the blank's first
    #   run by msx/v9k/v9ovf.asm scn_apply; 11-12, which nothing changed, left out; 7 and 15 show no more at its
    #   cameras), then bank 0's 6-8 (3 lines);
    # - LOW (line V9_BL_LOW): layer A's 7-11, 13-15, 3-6 (3's last scenery line 190), 12 (3 lines, the bottom HUD's bars
    #   counted: tools/v9k/v9win.py BARS); CAR (line V9_BL_CAR) as before (4 lines).
    def finals(runs):
        f = {}
        for b, e0, c in runs:
            for i, rgb in enumerate(c):
                f[(b, e0 + i)] = list(rgb)
        return f

    def regroup(f, order):
        assert set(f) == {(b, e0 + i) for b, e0, n in order for i in range(n)}, (sorted(f), order)
        return [[b, e0, [f[(b, e0 + i)] for i in range(n)]] for b, e0, n in order]
    assert swaps["blank"][0][:2] == [1, 3] and len(swaps["blank"][0][2]) == 13, "the blank's first run: layer A's 3-15"
    assert [r[:2] for r in swaps["lt"]] == [[0, 6]] and len(swaps["lt"][0][2]) == 3, swaps["lt"]
    f_blank0 = finals(swaps["blank"][:1])
    f_midl = finals(swaps["mid"])
    assert finals(swaps["blank"])[(0, 2)] == f_midl[(0, 2)], "MIDL's bank 0 entry 2 changes: keep it in the band"
    del f_midl[(0, 2)]
    swaps["midl"] = regroup(f_midl, [(1, 7, 1), (0, 7, 2), (0, 6, 1), (1, 14, 2), (0, 1, 1), (0, 9, 7), (0, 3, 3)])
    swaps["mid"] = regroup(finals(swaps["mid"][:ncount["mid"]]), [(0, 9, 7), (1, 14, 2), (1, 7, 1), (0, 4, 5)])
    swaps["low"] = regroup(finals(swaps["low"]), [(1, 7, 5), (1, 13, 3), (1, 3, 4), (1, 12, 1)])
    swaps["lt"] = regroup({(1, e): f_blank0[(1, e)] for e in (10, 13, 14)}, [(1, 10, 1), (1, 13, 2)]) + swaps["lt"]
    # the scene's direct entries (layer A's 1-2, msx/v9k/v9ovf.asm scn_apply) a run of the blank's, past its counted ones
    dir_run = ncount["blank"]
    swaps["blank"].insert(dir_run, [1, 1, [L["bank1"][1].tolist(), L["bank1"][2].tolist()]])
    ncount["blank"] += 1

    # --- the head blob v9h: fixed tables first (bank 0), then the picture index and the records
    head = bytearray()

    def put(label, data):
        nonlocal head
        at = len(head)
        head += data
        return at
    lab = {}
    put("palrun", bytes([0, 192]))                  # (TM2A) the palette as a run (v9_init's bw_run)
    lab["PAL"] = put("pal", bytes(int(v) for b in (L["bank0"], L["bank1"], S["banks"][2], S["banks"][3]) for rgb in b
                                  for v in rgb))
    for name in ("blank", "mid", "midl", "low", "car", "lt"):
        rs = swaps[name]
        d = bytearray([ncount["blank"] if name == "blank" else len(rs)])      # (K3v) the light's runs past the count (lt_cnt adds them)
        for i, (b, e0, c) in enumerate(rs):
            if name == "blank" and i == dir_run:
                lab["SW_DIRD"] = len(head) + len(d) + 2     # (TM2A) the scene's direct entries' bytes
            if name == "blank" and i == lmp_run:
                lab["SW_LMPR"] = len(head) + len(d) + 2     # (K3t) the lamp's run's R byte
            d += bytes([((b * 16 + e0) * 4) & 0xFF, 3 * len(c)]) + bytes(int(v) for rgb in c for v in rgb)
        lab["SW_" + name.upper()] = put(name, bytes(d))
    at = 1                                        # (jytime) where the blank's runs (from SWRAM on) hold the G of TIME's pen
    for b, e0, c in swaps["blank"]:
        if b == tcol_e[0] and e0 <= tcol_e[1] < e0 + len(c):
            assert c[tcol_e[1] - e0] == tcol[0] and "TCOL" not in lab, ("TIME's pen in the blank's runs", b, e0, c)
            lab["TCOL"] = at + 2 + 3 * (tcol_e[1] - e0) + 1
        at += 2 + 3 * len(c)
    lab["TYEL"], lab["TRED"] = (c[1] + 256 * c[2] for c in tcol)
    lab["GLYPH"] = put("glyphs", b"".join(glyphs))
    lt0 = lab["SW_LT"] - lab["SW_BLANK"]          # (TM2A) LT's layer-A runs' bytes: the blank's first run's (scn_apply)
    # (TM2E) scn_apply copies entry 10 (V9_LT_N1 bytes) to LT's first run, then entries 13-14 (6 bytes: the source 6
    # bytes on, the run's 2 head bytes skipped) to its second
    assert [r[:2] + [len(r[2])] for r in swaps["lt"][:2]] == [[1, 10, 1], [1, 13, 2]], swaps["lt"]
    tm2a_eq = [f"V9_LT_S1: equ {3 + 3 * (10 - 3)}", f"V9_LT_D1: equ {lt0 + 3}", "V9_LT_N1: equ 3",
               "V9_BANDN: equ 3", "V9_BANDD: equ 3", "V9_BANDW: equ 64", "V9_IL_BLK: equ 227", "V9_BL_MID: equ 27",
               f"V9_BL_LT: equ {int(lt_eq['V9_IL_LT'])}", f"V9_BL_CAR: equ {int(car_eq['CAR_IL']) - 1}",
               "V9_BL_LOW: equ 183"]
    # (C1) the light's and the car's band lines as numbers: TM2A's "V9_BL_LT: equ V9_IL_LT" and "V9_BL_CAR: equ
    # V9_CAR_IL-1" named equates defined further down this include, and the assembler took them as 0 (test ROMs 23-28:
    # the light's and the car's line interrupts at line 0, so neither band nor the bottom band ran at their cameras)
    assert lab["GLYPH"] - lab["SW_BLANK"] <= 0x3C00 - 0x3A80, "the swaps' runs pass SWRAM (3A80h-3BFFh)"
    blk = bytearray([len(blocks)])
    for row, col, x, y in blocks:
        gi = TOP_ROWS.index(row) if row in TOP_ROWS else 4 + BOT_ROWS.index(row)
        blk += bytes([gi, col, x, y])
    lab["BLOCKS"] = put("blocks", bytes(blk))
    lab["ROBO"] = put("robo", b"".join(struct.pack("<H", v) for v in robo_tab))
    lab["BODY"] = put("body", b"".join(struct.pack("<H", v) for v in body_tab))
    et = bytearray(4 * 64)
    for typ, (base, nf, own) in ety.items():
        struct.pack_into("<HBB", et, 4 * typ, base, nf, own | 0x80)
    lab["ETYPE"] = put("etype", bytes(et))
    lab["EDGUN"] = put("edgun", bytes(v & 0xFF for gx, gy in gun_at for v in (gx, gy)))
    lab["SMDY"] = put("smdy", bytes(v & 0xFF for v in sm_dy))
    # (K4g) ED-209's room on each line, for the crowd gate (msx/v9k/v9gate.asm g_ed): the most sprites its picture puts
    # on a line, by the line's dy from its feet (its anchor's y), over its body's frames 1-8 and facings, with its gun's
    # frames 1-3 (at gun_at by body frame) or none and its smoke's frames 1-4 (at sm_dy) or none, normal or flashing
    # (ed_g): the re-cut cells (new), each on its 16 lines
    def rec_lines(rid, dy0):
        c = {}
        for _cid, _fx, _fy, _fl, _ox, oy in new[rid]:
            for y in range(dy0 + oy, dy0 + oy + 16):
                c[y] = c.get(y, 0) + 1
        return c
    ed_env = {}
    for tab in (en_tab[ed_base:sm_base + 8], ed_g):
        for k in range(8):
            for face in (0, 1):
                body = rec_lines(tab[2 * k + face], 0)
                guns = [rec_lines(tab[16 + 2 * g + face], gun_at[k][1]) for g in range(3)] + [{}]
                sms = [rec_lines(tab[sm_base - ed_base + 2 * s + face], sm_dy[k]) for s in range(4)] + [{}]
                for gl in guns:
                    for sl in sms:
                        for y in set(body) | set(gl) | set(sl):
                            ed_env[y] = max(ed_env.get(y, 0), body.get(y, 0) + gl.get(y, 0) + sl.get(y, 0))
    env_dy, env_n = min(ed_env), max(ed_env) + 1 - min(ed_env)
    assert -128 <= env_dy < 0 and env_n < 256, (env_dy, env_n)
    lab["EDENV"] = put("edenv", bytes(ed_env.get(env_dy + i, 0) for i in range(env_n)))
    lab["EDENV_DY"], lab["EDENV_N"] = env_dy, env_n
    # (K4l) its leftmost cell facing left (its arrival's facing), from its feet: any body frame, gun frame (at gun_at's x,
    # negated as msx/v9k/v9r.asm obj_ed does facing left) and smoke frame, normal or flashing (msx/v9k/v9gate.asm v9g_edin:
    # an arrival picture wholly right of the window puts no cell on it)
    ed_lx = []
    for tab in (en_tab[ed_base:sm_base + 8], ed_g):
        for k in range(8):
            ed_lx += [c[4] for c in new[tab[2 * k + 1]]]
            for g in range(3):
                ed_lx += [c[4] - gun_at[k][0] for c in new[tab[16 + 2 * g + 1]]]
            for s_ in range(4):
                ed_lx += [c[4] for c in new[tab[sm_base - ed_base + 2 * s_ + 1]]]
    lab["EDLX"] = min(ed_lx)
    info["ed_env"] = {"dy": env_dy, "n": env_n, "most": max(ed_env.values())}
    # (K4m) each type's room, for the crowd gate (msx/v9k/v9gate.asm g_env, g_espan): by the line's dy from its y, the most
    # cells any of its pictures puts on that line (ENTAB from its base: every frame, kind and facing, palette 12's and the
    # flash's pictures when it has them: g_pic's numbers); $0E's 8 lower (msx/v9k/v9r.asm obj_slots draws it so); the
    # motorcycle's ($05) with its explosions' (its slot becomes each). As an upper bound in ENV_P pieces at most (the least
    # excess, summed over its lines): (dy, change) pairs from its first line, the last one past its last line. V9_ENVT: a
    # word a type (0: none), the address at 8000h of its pairs' count and pairs.
    ENV_P = 6

    def type_env(typ):
        base, nf, own = ety[typ]
        e = {}
        for i in range(base, base + 6 * nf * (3 if own else 1)):
            if i < len(en_tab) and en_tab[i] not in (None, 0xFFFF):
                for y, v in rec_lines(en_tab[i], 8 if typ == 0x0E else 0).items():
                    e[y] = max(e.get(y, 0), v)
        return e

    def env_pieces(e):
        lo, hi = min(e), max(e)
        v = [e.get(d, 0) for d in range(lo, hi + 1)]
        n = len(v)
        cost = [[0] * (n + 1) for _ in range(n + 1)]
        for a in range(n):
            m = t = 0
            for b in range(a + 1, n + 1):
                m, t = max(m, v[b - 1]), t + v[b - 1]
                cost[a][b] = m * (b - a) - t
        inf = 1 << 30
        best = [[inf] * (n + 1) for _ in range(ENV_P + 1)]
        cut = [[0] * (n + 1) for _ in range(ENV_P + 1)]
        best[0][0] = 0
        for k in range(1, ENV_P + 1):
            for b in range(1, n + 1):
                for a in range(b):
                    c = best[k - 1][a] + cost[a][b]
                    if c < best[k][b]:
                        best[k][b], cut[k][b] = c, a
        k = min(range(1, ENV_P + 1), key=lambda k: best[k][n])
        segs, b = [], n
        while k:
            a = cut[k][b]
            segs.append((a, b))
            b, k = a, k - 1
        pairs, prev = [], 0
        for a, b in reversed(segs):
            val = max(v[a:b])
            if val != prev:
                pairs.append((lo + a, val - prev))
                prev = val
        pairs.append((lo + n, -prev))
        assert all(-128 <= d < 128 and -128 <= c < 128 for d, c in pairs), pairs
        return pairs
    envs = {t: type_env(t) for t in ety}
    for y, v in envs.get(0x0E, {}).items():
        if 0x05 in envs:
            envs[0x05][y] = max(envs[0x05].get(y, 0), v)
    lab["ENVT"] = put("envt", bytes(2 * 64))
    info["env"] = {}
    for t in sorted(envs):
        if envs[t]:
            pr = env_pieces(envs[t])
            at = put("env%02x" % t, bytes([len(pr)]) + b"".join(struct.pack("<bb", d, c) for d, c in pr))
            struct.pack_into("<H", head, lab["ENVT"] + 2 * t, 0x8000 + at)
            info["env"]["%02X" % t] = {"pieces": pr, "most": max(envs[t].values()), "lines": [min(envs[t]), max(envs[t])]}
    lab["CZ0"], lab["CZ1"] = write_cr4_reserves(out, info, ety, en_tab, envs, rec_lines, robo_tab, body_tab, crs)
    lab["CRT"] = put("crt", bytes(cr_tab))
    lab["NCR"] = len(crs)
    assert len(head) <= BANK, f"the head's tables take {len(head)} bytes"
    head += bytes(BANK - len(head))
    lab["ROBOG"] = len(en_tab)                                    # (K3o) his hit's flash: ENTAB numbers
    en_tab += robo_g
    lab["BODYG"] = len(en_tab)
    en_tab += body_g
    # (K3v) ED-209's hit flash (draw_2c: every piece in palette 15 while +$2B, two ticks a hit; K3s's REA): its body, gun
    # and smoke green, laid out as ENTAB's ED_BASE to SM_BASE + 8 (the records between them repeated), so that a flash's
    # record is the normal one + EDFL - ED_BASE (msx/v9k/v9r.asm obj_ed while ex_fl); their keys last
    lab["EDFL"] = len(en_tab)                                     # (K3v) ED-209's flash (ed_g)
    en_tab += ed_g
    # (fx71) ed_g repeats the records from EB_BASE to SM_BASE, 18 numbers that nothing reads: the flash at its gun has them
    lab["EDMF"] = lab["EDFL"] + eb_base - ed_base
    assert len(ed_fl) == 12 <= sm_base - eb_base and en_tab[lab["EDMF"]] == en_tab[eb_base]
    en_tab[lab["EDMF"]:lab["EDMF"] + 12] = ed_fl
    ent = b"".join(struct.pack("<H", v) for v in en_tab)          # the enemies' pictures: bank 1 on, whole banks
    assert len(ent) <= 2 * BANK, f"ENTAB {len(ent)} bytes"
    lab["ENTAB_B"] = 1
    head += ent
    e_banks = 0
    # the records from bank 1 (none crossing a bank) and their index: record -> bank (from the blob's first), offset
    index = []
    for r in recs:                                  # no record across a bank
        if len(head) // BANK != (len(head) + len(r) - 1) // BANK:
            head += bytes((-len(head)) % BANK)
        index.append((len(head) // BANK, 0x8000 + len(head) % BANK))
        head += r
    head += bytes((-len(head)) % BANK)              # the index from a bank's start
    lab["INDEX_B"] = len(head) // BANK
    head += b"".join(struct.pack("<BH", b, a) for b, a in index)
    head += bytes((-len(head)) % BANK)              # (K3f) the store's keys (cell id x 4 + flips) from a bank's start
    lab["STK_B"] = len(head) // BANK
    head += b"".join(struct.pack("<H", k) for k in keys)
    v9h = bytes(head)
    # (TM2A) the layers' final patterns and columns, the cameras and the palette: tools/v9k/v9win.py finds from them the
    # window lines on which each palette entry shows, at every camera (the raster swaps' windows)
    cam_w = V.camera(cap)
    np.savez_compressed(out / "layers_final.npz", FP=np.asarray(FP, np.uint8), FCOL=np.asarray(FCOL), BPAT=np.asarray(BPAT, np.uint8),
                        BCOL=np.asarray(BCOL), front_box=np.asarray(L["front_box"]), back_box=np.asarray(L["back_box"]),
                        camf=cam_w[:, 4], camb=cam_w[:, 5], row0=ROW0, nrows=NROWS, scroll_y=V.CAM_Y + V.WIN_TOP)

    # --- v9p: the patterns' images and the columns
    fa = vram_image(FP)
    ba = vram_image(BPAT)                           # (K3t) the back's patterns and the car's
    pblob = bytearray()

    def bank_align():
        nonlocal pblob
        if len(pblob) % BANK:
            pblob += bytes(BANK - len(pblob) % BANK)
    lab["FA_B"], lab["FA_N"] = 0, len(fa)
    pblob += fa
    bank_align()
    lab["BA_B"], lab["BA_N"] = len(pblob) // BANK, len(ba)
    pblob += ba
    bank_align()
    per_bank = BANK // (2 * NROWS)
    colinfo = {}
    k = 0                                           # one stream: layer A's columns, then B's (index from BC_I0)
    c_bank0 = len(pblob) // BANK
    for layer, cols, box in (("FC", FCOL, L["front_box"]), ("BC", BCOL, L["back_box"])):
        c0 = int(box[0]) // 8
        r0 = ROW0 - int(box[1]) // 8
        lab[layer + "_B"], lab[layer + "_C0"], lab[layer + "_N"], lab[layer + "_I0"] = c_bank0, c0, cols.shape[0], k
        for c in range(cols.shape[0]):
            if k and k % per_bank == 0:
                bank_align()
            pblob += b"".join(int(cols[c, r0 + i]).to_bytes(2, "little") for i in range(NROWS))
            k += 1
        colinfo[layer] = (c0, cols.shape[0])
    bank_align()
    lab["COLS_PB"] = per_bank
    v9p = bytes(pblob)
    # (K3f) the store's rows of 16 cells (16 lines each, layer A's space): from layer A's patterns' end to the sprite
    # cache (line 1536, 30000h), then lines 1792-2031 (38000h on; the sprite table at 3FE00h, line 2044)
    st_y1 = -(-len(fa) // (128 * 16)) * 16
    st_r1 = (1536 - st_y1) // 16
    st_cap = 16 * (st_r1 + (1824 - 1792) // 16)   # (K4c) lines 1824-1839 the remap slots, 1840-2031 the canvases (msx/v9k/v9ovf.asm)
    lab["ST_Y1"], lab["ST_R1"], lab["NKEY"], lab["NSTORE"] = st_y1, st_r1, len(keys), min(len(keys), st_cap)
    info.update(keys=len(keys), store_room=st_cap, store_y1=st_y1)
    print(f"mkv9game: the store holds {min(len(keys), st_cap)} of {len(keys)} keys")

    # --- cells: 64 a bank, 512 a blob
    cblobs = [b"".join(cell_bytes[i:i + 512]) for i in range(0, ncell, 512)]
    inc = ["; build/v9k/game/v9k.inc: generated by tools/v9k/mkv9game.py (K3c), the V9990 renderer's data"]
    for k, v in lab.items():
        inc.append(f"V9_{k}: equ {v}")
    inc += [f"V9_NROWS: equ {NROWS}", f"V9_NT_A: equ 0{(0x7C000 + ROW0 * 128) & 0xFFFF:04X}h",
            f"V9_NT_B: equ 0{(0x7E000 + ROW0_B * 128) & 0xFFFF:04X}h", f"V9_SCROLL_Y: equ {V.CAM_Y + V.WIN_TOP}",
            f"V9_SCROLL_YB: equ {V.CAM_Y + V.WIN_TOP - 256}",
            f"V9_IL_MID: equ {int(H['il'][0])}", f"V9_IL_LOW: equ {int(H['il'][1])}", f"V9_HUD_SLOT0: equ {HUD_SLOT0}",
            f"V9_NBLK: equ {len(blocks)}", f"V9_NCELL: equ {ncell}", f"V9_NCBLOB: equ {len(cblobs)}",
            f"V9_ED_BASE: equ {ed_base}", f"V9_EDG_BASE: equ {gun_base}", f"V9_EB_BASE: equ {eb_base}",
            f"V9_SH_BASE: equ {sh_base}", f"V9_GR_BASE: equ {gr_base}", f"V9_SM_BASE: equ {sm_base}",
            f"V9_EBD_BASE: equ {ebd_base}", f"V9_EBF_BASE: equ {ebf_base}", f"V9_W1_BASE: equ {w1_base}", f"V9_CAR_BASE: equ {car_base}",
            f"V9_CAR_X0: equ {car_x0}", f"V9_CAR_X1: equ {car_x1}", f"V9_LMP_RED: equ {info['lamp']['red_R']}",
            f"V9_NBLANK: equ {ncount['blank']}", f"V9_NMID: equ {ncount['mid']}", *tm2a_eq,
            f"V9_EXPL_BASE: equ {ety[0x0E][0]}", f"V9_BM_DX: equ {bm_dx}", f"V9_BM_DY: equ {bm_dy}", f"V9_NREC: equ {len(recs)}", f"V9_NGLYPH: equ {len(glyphs)}"]
    inc += [f"V9_{k}: equ {v}" for k, v in car_eq.items()]
    inc += [f"{k}: equ {v}" for k, v in lt_eq.items()]
    for (g, w), i in gl_index.items():
        inc.append(f"GL_{g.upper()}_{w:04X}: equ {i}")
    inc.append(f"GL_TOP_LIFE: equ {life_glyph}")
    (out / "v9h.bin").write_bytes(v9h)
    (out / "v9p.bin").write_bytes(v9p)
    for i, b in enumerate(cblobs):
        (out / f"v9c{i + 1}.bin").write_bytes(b)
    for st in out.glob("v9c*.bin"):                # (K3p) no stale blob past this build's
        if int(st.stem[3:]) > len(cblobs):
            st.unlink()
    fwd_refs(inc)
    (out / "v9k.inc").write_text("\n".join(inc) + "\n")
    info.update(cells=ncell, records=len(recs), pictures=len(en_tab) + len(robo_tab) + len(body_tab),
                head_bytes=len(v9h), patterns_cols_bytes=len(v9p), cell_bytes=128 * ncell, blocks=blocks,
                glyphs=len(glyphs), gun_at=gun_at, types={f"{t:02x}": v for t, v in ety.items()},
                banks=(len(v9h) + BANK - 1) // BANK + (len(v9p) + BANK - 1) // BANK + sum((len(b) + BANK - 1) // BANK for b in cblobs))
    (out / "v9game.json").write_text(json.dumps(info, indent=1, default=int))
    print(f"mkv9game: {ncell} cells ({len(cblobs)} blobs), {len(recs)} records, head {len(v9h)} B, "
          f"patterns+columns {len(v9p)} B, {len(blocks)} HUD blocks, {len(glyphs)} glyphs, {info['banks']} banks")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
