#!/usr/bin/env python3
"""tools/v9k/m2d/v9mt.py (m2d, 2026-12-13): maps as data, the map table (MT) in each map's head.

The per-map constants of a map's v9k.inc (tools/v9k/mkv9game.py's, or map 2's from tools/v9k/m2d/mkv9map2.py) become a
table in the map's head blob, read at run time by msx/v9k/v9rset.asm v9_mapset:
- the MT: MT_LEN bytes at MT_AT of the head's bank 0 (free in map 1's head: its fixed tables end at 8,008);
- the scene table (the map's v9k_scenes.inc scn_tab, msx/v9k/v9ovf.asm's format) appended to the head, in one bank.

The MT holds the load's values (the palette, the swap runs, the patterns' banks and sizes, the cell blobs' count, the
store, the scroll, R#13, the scene table's place) and, from MTO_SITE on, the value of each site: an immediate operand in
page 0's code (msx/v9k/v9r.asm, v9ovf.asm, labels mp_*) that v9_mapset writes, so that a picture's code reads no table
(map 1's pictures run the same bytes at the same addresses as before: no cycle moves).

Usage: v9mt.py GAME [GAME2 [GAME4]] -- GAME is map 1's folder (build/v9k/game), GAME2 map 2's (build/v9k/game2), GAME4 map
4's (jy4: build/v9k/game4), each with v9k.inc, v9k_scenes.inc and v9h.bin. Writes the MT into each v9h.bin (idempotent: a head that holds an MT is cut back to
its length before), and GAME/v9mt.inc: the MT's offsets, MP_N, mp_desc (FAR30's: each site's value offset and kind),
mp_sites (page 0's: each site's operand address, at MP_TAB) and V9K_MAP2.
"""
import re
import sys
from pathlib import Path

MT_AT = 0x1F80                  # in the head's bank 0
MT_LEN = 128
BANK = 8192
SWRAM = 0x3A80                  # msx/v9k/v9ram.inc

# the MT's fixed fields: name, offset, size
FIELDS = [("MAGIC", 0, 2), ("MAP", 2, 1), ("HLEN", 3, 3), ("NCBLOB", 6, 1), ("FA_B", 7, 1), ("BA_B", 8, 1),
          ("FA_N", 9, 2), ("BA_N", 11, 2), ("PAL", 13, 2), ("SW_BLANK", 15, 2), ("SW_LEN", 17, 2), ("NSTORE", 19, 2),
          ("STK_B", 21, 1), ("SCN_B", 22, 1), ("SCN_OFF", 23, 2), ("SCN_LEN", 25, 2), ("SCROLL_Y", 27, 2),
          ("SCROLL_YB", 29, 2), ("R13", 31, 1), ("PACK", 32, 1), ("PAD", 33, 4),
          # (m2k) the HUD's palette bank of each group's two cells (top 0, 1, bottom 0, 1: map 2's put_raw2 in
          # msx/v9k/v9ovf.asm), its top group's pen move (m2k's hc_rm: map 2's wadr2)
          ("HUDPB", 37, 4), ("HUDRM", 41, 1), ("PAD2", 42, 6)]
MTO_SITE = 48
MTO_SITE_END = 128              # (m2k2) RM1 left the MT: REMAP1 comes with map 2's scene table (one copy)
SITE_SPANS = [(MTO_SITE, MTO_SITE_END), (42, 48)]   # (m2e) the sites past MTO_SITE_END in PAD2's 6 bytes (mp_desc's offset)
SCN_MAX = 320                   # (m2k) page 0's SCNBUF (msx/v9k/v9ram.inc)

# (m2k2) map 1's page-0 places that map 2's sites replace: 170de76a's (map 1's code never moves: msx/v9k/v9ovf.asm checks
# each, tools/v9k/m2d/m2d_sites.py checks map 1's MT against the assembled operands); map 2's page-0 places
P1 = {"put_s": 0x05E7, "put_raw": 0x0634, "wadr": 0x0148, "scn_check": 0x0F19, "scn_tab": 0x0E29, "camxw": 0x3911,
      "map8": 0x4559,
      # (m2e) the camera's: cols_queue (the set-up's jump table), scroll_w (the blank's), cam_regs and sat_close (v9_pic's)
      "cols_queue": 0x01CB, "scroll_w": 0x0331, "cam_regs": 0x0174, "sat_close": 0x0590,
      "wx_off": 0x0165}         # (EQ1) wadr_x's way with the interrupts off
M2JT, SCNBUF, SCN_KEY, REMAP1 = 0x15B0, 0x17C0, 0x17BE, 0x1900   # msx/v9k/v9ram.inc
M2_WXO = 0x1710                 # (EQ1) msx/v9k/v9ram.inc: map 2's own way there (maps 4 and 5's pieces bring theirs)
V9_SCN_REC = 80


M4_RS = 0x1B68                  # (jy4) msx/v9k/v9ovf.asm m4_rs: map 4's round set-up (mp_skj: ovf_round's scene check)
# (jy4) map 4's own values over jy3's v9k.inc: its patterns and store are sent by FAR35's loader (msx/v9k/v9map4.asm), so
# v9_mapset sends no pattern and the store's first key alone; the top HUD group's part 1 in bank 0 (jy3, format.md 16:25)
MAP4 = {"V9_HPB1": 0, "V9_PACK": 0, "V9_FA_N": 0, "V9_BA_N": 0, "_NSTORE": 1}
# (om2b) map 5 (round 7): the same, and its columns hold 32 rows, not 64: the world's y 256-511 on the name rows 32-63 of both layers; rows 0-31
# are not the rings' (layer B's hold the boss's place from the set-up on). Four columns fit in COLQ
MAP5 = dict(MAP4, V9_NROWS=32, V9_CQMAX=4)
MAP5_ROW0 = 32
# (oc2b) map 6 (round 8): the same, but the top HUD group's part 1 is in bank 1, as on map 2 (the weapon's icon's two blues), and layer A in the walk
# is in bank 1 (R#13 bits 0-1; oc3's v9k.inc says 0, its format.md and its model 1). Both layers' names are the round's own way (msx/v9k/v9mach8.asm)
MAP6 = dict(MAP4, V9_HPB1=1, V9_R13=1)
# (ot2b) map 7 (round 9): map 6's, and what only it has: its head's bank (V9H9) is five behind map 6's, whose records and entries it reads where they stand, so the
# banks of its own records' index are counted from there (N9_RECB: build/archive/ot3/format.md 2), and its scenes stand in the head already (SCN: their bank, their offset)
MAP7 = dict(MAP6, _RECB=251, _SCN=(1, 5920))


def m2(E, v2, v1):
    """map 2's own page-0 code (M2JT) for every map but map 1"""
    return v1 if E["_MAP"] == 1 else v2

# the sites: label (page 0), kind (0 byte, 1 byte + the head's bank, 2 byte + the patterns' bank, 3 word), value
SITES = [
    ("mp_fcn", 3, lambda E: E["V9_FC_C0"] * 256 + E["V9_FC_N"]),
    ("mp_fcb", 2, lambda E: E["V9_FC_B"]),
    ("mp_bcn", 3, lambda E: E["V9_BC_C0"] * 256 + E["V9_BC_N"]),
    ("mp_bcb", 2, lambda E: E["V9_BC_B"]),
    ("mp_nr1", 3, lambda E: 1 + 2 * E["V9_NROWS"]),
    ("mp_bci", 0, lambda E: E["V9_BC_I0"]),
    ("mp_cp1", 0, lambda E: (256 - E["V9_COLS_PB"]) & 255),
    ("mp_cp2", 0, lambda E: E["V9_COLS_PB"]),
    ("mp_cp3", 0, lambda E: E["V9_COLS_PB"]),
    ("mp_nr2", 3, lambda E: E.get("V9_CSTRIDE", 2 * E["V9_NROWS"])),   # (m2g) a column's stride in the ROM
    ("mp_nr3", 3, lambda E: 2 * E["V9_NROWS"]),
    ("mp_nta", 0, lambda E: (E["V9_NT_A"] >> 8) & 255),
    ("mp_ntb", 0, lambda E: (E["V9_NT_B"] >> 8) & 255),
    ("mp_nr4", 0, lambda E: E["V9_NROWS"]),
    ("mp_swl", 3, lambda E: SWRAM + E["V9_SW_MIDL"] - E["V9_SW_BLANK"]),
    ("mp_swm", 3, lambda E: SWRAM + E["V9_SW_MID"] - E["V9_SW_BLANK"]),
    ("mp_swt", 3, lambda E: SWRAM + E["V9_SW_LT"] - E["V9_SW_BLANK"]),
    ("mp_swc", 3, lambda E: SWRAM + E["V9_SW_CAR"] - E["V9_SW_BLANK"]),
    ("mp_swo", 3, lambda E: SWRAM + E["V9_SW_LOW"] - E["V9_SW_BLANK"]),
    ("mp_nst", 3, lambda E: E["V9_NSTORE"]),
    ("mp_stk", 1, lambda E: E["V9_STK_B"]),
    ("mp_sr1", 0, lambda E: E["V9_ST_R1"]),
    ("mp_sr2", 0, lambda E: E["V9_ST_R1"]),
    ("mp_sy1", 3, lambda E: E["V9_ST_Y1"]),
    ("mp_idx", 1, lambda E: E["V9_INDEX_B"]),
    ("mp_rcb", 1, lambda E: E.get("_RECB", 0)),
    ("mp_hd1", 1, lambda E: E.get("_RECB", 0)),
    ("mp_bdy", 3, lambda E: 0x8000 + E["V9_BODY"]),
    ("mp_rbo", 3, lambda E: 0x8000 + E["V9_ROBO"]),
    ("mp_ety", 3, lambda E: 0x8000 + E["V9_ETYPE"]),
    ("mp_hd2", 1, lambda E: 0),
    ("mp_ent", 1, lambda E: E["V9_ENTAB_B"]),
    ("mp_nsc", 0, lambda E: E["V9_NSCN"] - 1),
    ("mp_dir", 3, lambda E: SWRAM + E["V9_SW_DIRD"] - E["V9_SW_BLANK"]),
    ("mp_cof", 3, lambda E: 0x8000 + E.get("V9_COFF", 0)),  # (m2g) the window's first entry in a column (map 1: 0)
    ("mp_b14", 0, lambda E: E.get("V9_PWMASK", 1)),        # (m2k) pic_rec: map 2's bit 14 (bank 1) with bit 12
    ("mp_nbl", 0, lambda E: E["V9_NBLANK"]),               # (m2k) lt_cnt: the blank's counted runs
    # (m2k2) map 2's page-0 code through M2JT (msx/v9k/v9ovf.asm), map 1's operands as assembled
    ("mp_pts", 3, lambda E: m2(E, M2JT + 0, P1["put_s"])),          # pic_rec's put_s: put_s2 (bit 14: bank 1)
    ("mp_om8", 3, lambda E: m2(E, M2JT + 3, P1["map8"])),           # os_one's map8: m2_om8 (T10's pv 3)
    ("mp_skc", 3, lambda E: m2(E, M2JT + 6, P1["scn_check"])),      # v9_pic's scn_check: scn_chk2 (camxw + camyw)
    ("mp_skj", 3, lambda E: M4_RS if E["_MAP"] in (3, 4, 5, 6, 7) else m2(E, M2JT + 6, P1["scn_check"])),  # the jump table's (ovf_round's)
    ("mp_jpr", 3, lambda E: m2(E, M2JT + 9, P1["put_raw"])),        # the HUD's put_raw: put_raw2 (HUDPB)
    ("mp_jwa", 3, lambda E: m2(E, M2JT + 12, P1["wadr"])),          # cell_vram's wadr: wadr2 (hc_rm)
    ("mp_sk1", 3, lambda E: m2(E, SCNBUF, P1["scn_tab"]) + V9_SCN_REC),  # scn_check: the scene table
    ("mp_skk", 3, lambda E: m2(E, SCN_KEY, P1["camxw"])),           # scn_check's key
    ("mp_sk2", 3, lambda E: m2(E, SCNBUF, P1["scn_tab"])),
    ("mp_scd", 3, lambda E: m2(E, SCNBUF, P1["scn_tab"])),          # v9_mapset's copy of the scene table (and REMAP1)
    ("mp_blm", 0, lambda E: m2(E, E["V9_BL_MIDM"], E["V9_BL_MID"])),  # MID's line: the HUD's top group's last + 1
    # (m2e) map 2's camera through M2JT (msx/v9k/v9ovf.asm): 64-row columns two a picture, layer B at the camera's x, the Y
    # scrolls at the blank, the play's sprites behind layer A
    ("mp_cqc", 0, lambda E: E.get("V9_CQMAX", 5)),                     # cq_layer: COLQ's columns a picture
    ("mp_jcq", 3, lambda E: m2(E, M2JT + 15, P1["cols_queue"])),       # the set-up's cols_queue: cq_set2
    ("mp_scw", 3, lambda E: m2(E, M2JT + 18, P1["scroll_w"])),         # the blank's scroll_w: scroll_w2 (the Y scrolls)
    ("mp_cam", 3, lambda E: m2(E, M2JT + 21, P1["cam_regs"])),         # v9_pic's cam_regs: cam_regs2 (B at camxw)
    ("mp_scl", 3, lambda E: m2(E, M2JT + 24, P1["sat_close"])),        # v9_pic's sat_close: sat_close2 (bit 5)
    ("mp_wxo", 3, lambda E: M2_WXO if E["_MAP"] == 2 else P1["wx_off"]),    # (EQ1) wadr_x with the interrupts off: line 227 amid 64-row columns
]


def num(v):
    v = v.strip()
    m = re.fullmatch(r"(-?)0?([0-9A-Fa-f]+)h", v)
    if m:
        return int(m.group(1) + m.group(2), 16)
    return int(v)


def equates(*paths):
    E = {}
    for p in paths:
        for ln in Path(p).read_text().splitlines():
            m = re.match(r"^([A-Za-z_0-9]+):\s*equ\s+(\S+)", ln)
            if m:
                try:
                    E[m.group(1)] = num(m.group(2))
                except ValueError:
                    pass
    return E


def scn_bytes(path):
    """scn_tab's data lines (dw / db) as bytes"""
    out, on = bytearray(), False
    for ln in Path(path).read_text().splitlines():
        if ln.startswith("scn_tab:"):
            on = True
            continue
        if not on:
            continue
        m = re.match(r"^\s+(dw|db)\s+(.*)$", ln)
        if not m:
            break
        for v in m.group(2).split(","):
            n = num(v)
            out += n.to_bytes(2, "little", signed=n < 0) if m.group(1) == "dw" else bytes([n & 255])
    return bytes(out)


def hud_top(game1):
    """(m2k2) the HUD's top group (text rows 0-3: map 1's head's blocks, shared by every map): its blocks' count (the
    first ones) and the line past its last (cells of 16 lines)"""
    E = equates(Path(game1) / "v9k.inc")
    h = (Path(game1) / "v9h.bin").read_bytes()
    bl = [tuple(h[E["V9_BLOCKS"] + 1 + 4 * k:E["V9_BLOCKS"] + 5 + 4 * k]) for k in range(E["V9_NBLK"])]
    top = [b for b in bl if b[0] < 4]
    assert bl[:len(top)] == top, "the HUD's top blocks are not the first"
    return len(top), max(b[3] for b in top) + 16


def build_mt(game, mapn, game1=None):
    game = Path(game)
    E = equates(game / "v9k.inc", game / "v9k_scenes.inc")
    E["_MAP"] = mapn
    if mapn in (3, 4):                              # (nf2) map 3 by map 4's way: its loader sends its patterns and its store
        E.update(MAP4)
    if mapn == 5:                                   # (om2b)
        E.update(MAP5)
        for k in ("V9_NT_A", "V9_NT_B"):
            E[k] += 128 * MAP5_ROW0
    if mapn == 6:                                   # (oc2b)
        E.update(MAP6)
    if mapn == 7:                                   # (ot2b)
        E.update(MAP7)
    E["V9_NBTOP"], E["V9_BL_MIDM"] = hud_top(game1 or game)
    head = bytearray((game / "v9h.bin").read_bytes())
    if head[MT_AT:MT_AT + 2] == b"MT":                  # made before: back to the head's own length
        head = head[:int.from_bytes(head[MT_AT + 3:MT_AT + 6], "little")]
        head[MT_AT:MT_AT + MT_LEN] = bytes(MT_LEN)
    assert len(head) > BANK and not any(head[MT_AT:MT_AT + MT_LEN]), f"{game}: the head's bank 0 tail is not free"
    hlen = len(head)
    scn = scn_bytes(game / "v9k_scenes.inc")
    assert len(scn) == 80 * E["V9_NSCN"] and len(scn) <= SCN_MAX, f"{game}: scn_tab {len(scn)} B for {E['V9_NSCN']} scenes"
    if mapn == 1:
        assert len(scn) == 240, "map 1's scene table is page 0's scn_tab (240 B at 0E29h)"
    elif mapn == 4:                                 # (jy4) no object goes into layer A on map 4: no REMAP1
        assert len(scn) == SCN_MAX, "map 4's scene table is SCNBUF's"
    elif mapn in (3, 5, 6, 7):                      # (nf2; om2b; oc2b; ot2b) the same
        pass
    else:                                           # (m2k2) SCNBUF, then REMAP1: RM1(v / 16) x 16 + RM1(v mod 16)
        rm1 = [E.get(f"V9_RM1_{i}", 0) & 15 for i in range(16)]
        scn = scn + bytes(SCN_MAX - len(scn)) + bytes(rm1[v >> 4] * 16 + rm1[v & 15] for v in range(256))
        assert SCNBUF + SCN_MAX == REMAP1 and len(scn) == SCN_MAX + 256
    if mapn in (3, 5, 6):                           # (nf2) in the store's keys' table, over the 128 places that this map has not (layer B's
        scn_at = E["V9_STK_B"] * BANK + 2 * E["V9_KB2"]     # rows 18-25, the windows': no one asks for them, the loader passes over them): no bank more
        scn_at += 2 * (E["V9_KA2"] - E["V9_KB2"]) if mapn == 5 else 0       # (om2b) map 5: over its 368 (1088-1455)
        assert len(scn) <= 256 and not any(b != 0xFF for b in head[scn_at:scn_at + 256]), f"map {mapn}'s keys' table has no room for the scenes"
        head[scn_at:scn_at + len(scn)] = scn
    elif mapn == 7:                                 # (ot2b) where they stand
        scn_at = E["_SCN"][0] * BANK + E["_SCN"][1]
        assert head[scn_at:scn_at + len(scn)] == scn, "map 7's scenes are not in its head"
    else:
        if hlen // BANK != (hlen + len(scn) - 1) // BANK:
            head += bytes((-hlen) % BANK)
        scn_at = len(head)
        head += scn
    mt = bytearray(MT_LEN)

    def put(name, v):
        off, n = {f[0]: (f[1], f[2]) for f in FIELDS}[name]
        mt[off:off + n] = int(v).to_bytes(n, "little", signed=v < 0)
    put("MAGIC", ord("M") + 256 * ord("T"))
    put("MAP", mapn)
    put("HLEN", hlen)
    put("NCBLOB", E["V9_NCBLOB"])
    for k in ("FA_B", "BA_B", "FA_N", "BA_N", "PAL", "SW_BLANK", "NSTORE", "STK_B", "SCROLL_Y", "SCROLL_YB"):
        put(k, E.get("_" + k, E["V9_" + k]))
    put("SW_LEN", E["V9_GLYPH"] - E["V9_SW_BLANK"])
    put("SCN_B", scn_at // BANK)
    put("SCN_OFF", 0x8000 + scn_at % BANK)
    put("SCN_LEN", len(scn))
    put("R13", E.get("V9_R13", 1))
    put("PACK", E.get("V9_PACK", 0))
    for i, v in enumerate(E.get(k, d) for k, d in (("V9_HPB0", 0), ("V9_HPB1", 1), ("V9_HPB2", 0), ("V9_HPB3", 1))):
        mt[37 + i] = v
    put("HUDRM", E.get("V9_HUDRM", 0))
    assert E["V9_GLYPH"] - E["V9_SW_BLANK"] <= 0x3C00 - SWRAM, "the swap runs pass SWRAM"
    desc, span = [], 0
    at = SITE_SPANS[0][0]
    for label, kind, f in SITES:
        v = f(E)
        n = 2 if kind == 3 else 1
        assert 0 <= v < (65536 if n == 2 else 256), (label, v)
        while at + n > SITE_SPANS[span][1]:             # (m2e) on into the next span (the old sites keep their offsets)
            span += 1
            assert span < len(SITE_SPANS), f"the MT's sites need more than its {SITE_SPANS} B"
            at = SITE_SPANS[span][0]
        mt[at:at + n] = v.to_bytes(n, "little")
        desc.append((label, kind, at))
        at += n
    head[MT_AT:MT_AT + MT_LEN] = mt
    (game / "v9h.bin").write_bytes(bytes(head))
    return E, desc, sum(2 if k == 3 else 1 for _, k, _ in desc), len(scn), scn_at, len(head)


def main(argv):
    if len(argv) < 2:
        print(__doc__.strip().splitlines()[-6], file=sys.stderr)
        return 2
    E1, desc, used, nscn, sat, hl = build_mt(argv[1], 1)
    nbtop, blm = E1["V9_NBTOP"], E1["V9_BL_MIDM"]
    print(f"v9mt: map 1's MT, its sites {used} B, at {MT_AT:04X}h, its scene table {nscn} B at {sat}, head {hl} B")
    map2 = len(argv) > 2 and (Path(argv[2]) / "v9h.bin").exists()
    if map2:
        E2, desc2, used2, nscn2, sat2, hl2 = build_mt(argv[2], 2, argv[1])
        assert desc2 == desc
        print(f"v9mt: map 2's MT {used2} B, its scene table {nscn2} B at {sat2}, head {hl2} B")
    if len(argv) > 3:                                   # (jy4) map 4: its head is a blob of its own (V9H4)
        E4, desc4, used4, nscn4, sat4, hl4 = build_mt(argv[3], 4, argv[1])
        assert desc4 == desc
        print(f"v9mt: map 4's MT {used4} B, its scene table {nscn4} B at {sat4}, head {hl4} B")
    if len(argv) > 2:                                   # ED's old banks 16-22 (the Makefile's V9H2 after ED's one-bank
        lo = Path(argv[2]) / "lo7.bin"                  # stub): map 2's head, padded to 7 banks (zeros with no map 2)
        lo.parent.mkdir(parents=True, exist_ok=True)
        h2 = (Path(argv[2]) / "v9h.bin").read_bytes() if map2 else b""
        assert len(h2) <= 7 * BANK, f"map 2's head is {len(h2)} B: past ED's 7 banks"
        h2 += bytes(7 * BANK - len(h2))
        z6 = Path(argv[2]) / "zxh6.bin"                 # (m2g) a ZX0 stream of map 2's layer B in the last bank (22):
        if map2 and z6.exists():                        # tools/v9k/m2g/mkv9p2.py, msx/v9k/v9rset.asm mp_zl
            z = z6.read_bytes()
            assert not any(h2[6 * BANK:]) and len(z) <= BANK, f"map 2's head reaches its bank 6 ({len(z)} B to place)"
            h2 = h2[:6 * BANK] + z + bytes(BANK - len(z))
        lo.write_bytes(h2)
    inc = ["; build/v9k/game/v9mt.inc: generated by tools/v9k/m2d/v9mt.py (m2d), the map table (MT) in each map's head",
           f"MT_AT: equ {MT_AT}", f"MT_LEN: equ {MT_LEN}", f"MTO_SITE: equ {MTO_SITE}", f"MP_N: equ {len(SITES)}",
           f"V9K_MAP2: equ {1 if map2 else 0}",
           f"V9K_M2P: equ {1 if map2 and (Path(argv[2]) / 'v9p.bin').exists() else 0}",
           f"V9K_M2NC: equ {E2['V9_NCBLOB'] - 4 if map2 else 0}",
           f"V9_NBTOP: equ {nbtop}", f"V9_BLMID2: equ {blm}"]
    inc += [f"MTO_{name}: equ {off}" for name, off, n in FIELDS]
    inc += [f"MTV_{label}: equ {at}" for label, kind, at in desc]
    (Path(argv[1]) / "v9mt.inc").write_text("\n".join(inc) + "\n")
    (Path(argv[1]) / "v9mtd.inc").write_text(
        "; build/v9k/game/v9mtd.inc: generated by tools/v9k/m2d/v9mt.py: mp_desc, each site's value offset and kind\n"
        "mp_desc:\n" + "".join(f"        db {at},{kind}          ; {label}\n" for label, kind, at in desc))
    (Path(argv[1]) / "v9mts.inc").write_text(
        "; build/v9k/game/v9mts.inc: generated by tools/v9k/m2d/v9mt.py: mp_sites, each site's operand (page 0)\n"
        + "".join(f"        dw {label}+1\n" for label, kind, at in desc))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
