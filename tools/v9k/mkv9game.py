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
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import v9conv as V  # noqa: E402
from mkv9test import pack4  # noqa: E402
from mkv9view import vram_image, ROW0, NROWS  # noqa: E402
from robocop_frames import frames as robo_frames, sprite_cells  # noqa: E402
from enemy_frames import frame_set, pieces, entries, gun as gun_rec, ARMED  # noqa: E402
from msxhud import char_ROM  # noqa: E402
from v9hud import arcade_pens, hud_picture, cover, assign  # noqa: E402

BANK = 8192
LEGS = list(range(0x0A, 0x15))                          # 0Ah-14h (12h: the legs torso 04h takes)
TORSOS = [0x48, 0x00, 0x01, 0x02, 0x03, 0x04, 0x15, 0x16, 0x17]     # robosprites.asm torso_slots
GUN_TORSOS = (0x00, 0x01, 0x02, 0x03, 0x04)
BODIES = list(range(0x1E, 0x48))                        # r_body 1Eh-47h
ENEMY_TYPES = [0x01, 0x02, 0x05, 0x06, 0x08, 0x0E, 0x1D, 0x2B]   # stage 1's (Makefile enemies) and
                                                        # the field's; palette-15 pieces in +$13 10 or 12
ED_TYPE, ED_PAL = 0x2C, 1
ED_GUNS, ED_GUN_AT = 0x3AC0E, 0xBE06
EBULLETS = [(0x169, False, False), (0x169, True, False), (0x168, False, False), (0x168, True, False),
            (0x168, True, True), (0x168, False, True), (0x16A, False, False), (0x16A, False, True),
            (0x167, False, False)]                     # tools/msxsprites.py: eb_tab +1 = the kind
SHOTS = [(0x15E, False), (0x15E, True), (0x15F, False), (0x160, False), (0x160, True)]
SHOT_PAL = BULLET_PAL = 4
HUD_SLOT0 = 176                                         # the HUD's pattern slots 176-255 (4 a block: two pairs, one shown, one written); the play's 0-175
TOP_ROWS, BOT_ROWS = (2, 3, 4, 5), (29, 30)


def s16(v):
    return v - 65536 if v >= 32768 else v


class Pics:
    def __init__(self, cells):
        self.cells = cells
        self.cell_id = {}                                # (code, pal) -> id
        self.recs = []                                   # records (bytes)
        self.rec_id = {}

    def cell(self, code, pal):
        k = (code & 0x1FFF, pal)
        if k not in self.cell_id:
            self.cell_id[k] = len(self.cell_id)
        return self.cell_id[k]

    def record(self, pcs):
        """pcs: [(code, pal, fx, fy, ox, oy, flash)] in the V9990's order -> the record's number."""
        b = bytearray([len(pcs)])
        for code, pal, fx, fy, ox, oy, fl in pcs:
            cid = self.cell(code, pal)
            assert cid < 4096 and -128 <= ox < 128 and -128 <= oy < 128, (code, pal, ox, oy)
            w = cid | (0x8000 if fx else 0) | (0x4000 if fy else 0) | (0x2000 if fl else 0)
            b += struct.pack("<Hbb", w, ox, oy)
        b = bytes(b)
        if b not in self.rec_id:
            self.rec_id[b] = len(self.recs)
            self.recs.append(b)
        return self.rec_id[b]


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
        for fr, lf, mirror in parts:
            m = mirror and not fr["flags"] & 0x8000
            pal = fr["w2"] >> 12
            one = []
            for code, dx, dy, tall in fr["pieces"]:
                h = 2 if tall else 1
                dxe = -16 - dx if m else dx
                x0, ylow = -16 - dxe, -16 - dy - lf
                base = code & ~(h - 1) if tall else code
                for r in range(h):          # the upper cell holds the lower code
                    one.append((base + r, pal, m, False, x0, ylow - 16 * (h - 1) + 16 * r, False))
            drawn.append(one)
        pcs = [p for one in drawn for p in one]      # the arcade's order: later over earlier
        return pcs[::-1]

    def lift(legs):
        return -11 if legs == 0x13 else 0 if legs == 0x14 else (-1 if (legs - 0x0A) & 2 else 0)

    robo_tab = []
    for legs in LEGS:
        for t in TORSOS:
            for fl in (0, 1):
                for left in (0, 1):
                    lg = 0x12 if t == 0x04 and legs != 0x14 else legs
                    if legs == 0x12:
                        robo_tab.append(0xFFFF)
                        continue
                    parts = [(frs[lg], 0, left), (frs[t], lift(legs), left)]
                    if fl and t in GUN_TORSOS:
                        parts.append((frs[t + 5], lift(legs), False))
                    robo_tab.append(P.record(robo_pieces(parts)))
    body_tab = [P.record(robo_pieces([(frs[b], 0, left)])) for b in BODIES for left in (0, 1)]

    # --- the enemies (obj_draw; armed types with their gun by +$1E), in +$13 10 and 12
    ety = {}
    en_tab = []
    for typ in ENEMY_TYPES:
        fs = frame_set(prog, typ)
        own = any(pc[5] == 15 for at in fs for pc in pieces(prog, at))
        base = len(en_tab)
        for pv, opal in enumerate((10, 12) if own else (10,)):
            for f, at in enumerate(fs, 1):
                for kind in range(3):
                    for face in (0, 1):
                        g = gun_rec(prog, typ, f, kind) if (typ in ARMED and kind) else None
                        ents = enemy_ents(prog, at, bool(face), opal, g)
                        en_tab.append(P.record(mxc06_cells(ents, 0, 0)[::-1]))
        ety[typ] = (base, len(fs), 1 if own else 0)
    # ED-209: its body (frames 1-8) and its gun (1-3) apart; the gun's place by body frame
    ed_fs = frame_set(prog, ED_TYPE)[:8]
    for f, at in enumerate(ed_fs, 1):
        for face in (0, 1):
            en_tab.append(P.record(mxc06_cells(enemy_ents(prog, at, bool(face), ED_PAL), 0, 0)[::-1]))
    ed_base = len(en_tab) - 16
    L32 = lambda a: struct.unpack_from(">I", prog, a)[0]      # noqa: E731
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

    # --- the cells: each (code, palette) pair, converted to its bank's entries
    cid = sorted(P.cell_id.items(), key=lambda kv: kv[1])
    cell_bytes, cell_bank = [], []
    for (code, pal), i in cid:
        pens = cells[code % len(cells)]
        v = penmap[pal][pens]
        v = np.where(pens > 0, v, 0)
        cell_bytes.append(bytes(b for row in v for b in pack4([int(x) for x in row])))
        cell_bank.append(int(bank_of[pal]))
    assert all(b in (2, 3) for b in cell_bank), "a sprite cell outside banks 2-3"
    ncell = len(cell_bytes)
    # each record's cell ids get their bank (2 or 3) in bit 12
    recs = []
    for r in P.recs:
        b = bytearray(r)
        for k in range(r[0]):
            w = struct.unpack_from("<H", b, 1 + 4 * k)[0]
            if cell_bank[w & 0x0FFF] == 3:
                w |= 0x1000
            struct.pack_into("<H", b, 1 + 4 * k, w)
        recs.append(bytes(b))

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
        "bot": [0x5084, 0x5085, 0x5086, 0x5087] + [0x4060 + k for k in range(5)] + [0x2045, 0x204E, 0x204D, 0x2059] +
               [0x2060 + k for k in range(5)]}
    glyphs, gl_index, blocks = [], {}, []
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
        # the blocks: the union of the run's occupied columns, covered left to right (v9hud.py cover)
        y0 = V.HUD_TOP if g == "top" else V.HUD_BOT
        for pr in range(0, len(rows), 2):
            occ = [any(words_t[t][rows[pr + k] * 32 + c] & 0xFFF for t in dumps for k in (0, 1)) for c in range(32)]
            c = 0
            while c < 32:
                if occ[c]:
                    blocks.append((rows[pr], c, 8 * c, y0 + 8 * pr))
                    c += 2
                else:
                    c += 1
    assert 4 * len(blocks) <= 256 - HUD_SLOT0, f"{len(blocks)} HUD blocks"
    swaps = json.loads(str(H["swaps"][0]))

    # --- the head blob v9h: fixed tables first (bank 0), then the picture index and the records
    head = bytearray()

    def put(label, data):
        nonlocal head
        at = len(head)
        head += data
        return at
    lab = {}
    lab["PAL"] = put("pal", bytes(int(v) for b in (L["bank0"], L["bank1"], S["banks"][2], S["banks"][3]) for rgb in b
                                  for v in rgb))
    for name in ("blank", "mid", "low"):
        rs = swaps[name]
        d = bytearray([len(rs)])
        for b, e0, c in rs:
            d += bytes([((b * 16 + e0) * 4) & 0xFF, 3 * len(c)]) + bytes(int(v) for rgb in c for v in rgb)
        lab["SW_" + name.upper()] = put(name, bytes(d))
    lab["GLYPH"] = put("glyphs", b"".join(glyphs))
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
    assert len(head) <= BANK, f"the head's tables take {len(head)} bytes"
    head += bytes(BANK - len(head))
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
    v9h = bytes(head)

    # --- v9p: the patterns' images and the columns
    fa = vram_image(L["front_pat"])
    ba = vram_image(L["back_pat"])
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
    for layer, cols, box in (("FC", L["front_cols"], L["front_box"]), ("BC", L["back_cols"], L["back_box"])):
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

    # --- cells: 64 a bank, 512 a blob
    cblobs = [b"".join(cell_bytes[i:i + 512]) for i in range(0, ncell, 512)]
    inc = ["; build/v9k/game/v9k.inc: generated by tools/v9k/mkv9game.py (K3c), the V9990 renderer's data"]
    for k, v in lab.items():
        inc.append(f"V9_{k}: equ {v}")
    inc += [f"V9_NROWS: equ {NROWS}", f"V9_NT_A: equ 0{(0x7C000 + ROW0 * 128) & 0xFFFF:04X}h",
            f"V9_NT_B: equ 0{(0x7E000 + ROW0 * 128) & 0xFFFF:04X}h", f"V9_SCROLL_Y: equ {V.CAM_Y + V.WIN_TOP}",
            f"V9_IL_MID: equ {int(H['il'][0])}", f"V9_IL_LOW: equ {int(H['il'][1])}", f"V9_HUD_SLOT0: equ {HUD_SLOT0}",
            f"V9_NBLK: equ {len(blocks)}", f"V9_NCELL: equ {ncell}", f"V9_NCBLOB: equ {len(cblobs)}",
            f"V9_ED_BASE: equ {ed_base}", f"V9_EDG_BASE: equ {gun_base}", f"V9_EB_BASE: equ {eb_base}",
            f"V9_SH_BASE: equ {sh_base}", f"V9_NREC: equ {len(recs)}", f"V9_NGLYPH: equ {len(glyphs)}"]
    for (g, w), i in gl_index.items():
        inc.append(f"GL_{g.upper()}_{w:04X}: equ {i}")
    (out / "v9h.bin").write_bytes(v9h)
    (out / "v9p.bin").write_bytes(v9p)
    for i, b in enumerate(cblobs):
        (out / f"v9c{i + 1}.bin").write_bytes(b)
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
