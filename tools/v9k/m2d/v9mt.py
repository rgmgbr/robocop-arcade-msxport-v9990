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

Usage: v9mt.py GAME [GAME2] -- GAME is map 1's folder (build/v9k/game), GAME2 map 2's (build/v9k/game2), each with
v9k.inc, v9k_scenes.inc and v9h.bin. Writes the MT into each v9h.bin (idempotent: a head that holds an MT is cut back to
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
          # (m2k) the HUD's palette bank of each group's two cells (top 0, 1, bottom 0, 1: msx/v9k/v9hud.asm hud_put),
          # its top group's pen move (hc_rm), and RM1 (REMAP1's 16 entries, v9_mapset), past the sites
          ("HUDPB", 37, 4), ("HUDRM", 41, 1), ("PAD2", 42, 6), ("RM1", 112, 16)]
MTO_SITE = 48
MTO_SITE_END = 112              # (m2k) the sites' values end below RM1
SCN_MAX = 320                   # (m2k) page 0's SCNBUF (msx/v9k/v9ram.inc)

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
    ("mp_rcb", 1, lambda E: 0),
    ("mp_hd1", 1, lambda E: 0),
    ("mp_bdy", 3, lambda E: 0x8000 + E["V9_BODY"]),
    ("mp_rbo", 3, lambda E: 0x8000 + E["V9_ROBO"]),
    ("mp_ety", 3, lambda E: 0x8000 + E["V9_ETYPE"]),
    ("mp_hd2", 1, lambda E: 0),
    ("mp_ent", 1, lambda E: E["V9_ENTAB_B"]),
    ("mp_nsc", 0, lambda E: E["V9_NSCN"] - 1),
    ("mp_dir", 3, lambda E: SWRAM + E["V9_SW_DIRD"] - E["V9_SW_BLANK"]),
    ("mp_cof", 3, lambda E: 0x8000 + E.get("V9_COFF", 0)),  # (m2g) the window's first entry in a column (map 1: 0)
    ("mp_b14", 0, lambda E: E.get("V9_PWMASK", 1)),        # (m2k) pic_rec: map 2's bit 14 (bank 1) with bit 12
    ("mp_scy", 0, lambda E: E.get("V9_SCY", 5)),           # (m2k) scn_check: map 1 jumps over camyw (5), map 2 0
    ("mp_nbl", 0, lambda E: E["V9_NBLANK"]),               # (m2k) lt_cnt: the blank's counted runs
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


def build_mt(game, mapn):
    game = Path(game)
    E = equates(game / "v9k.inc", game / "v9k_scenes.inc")
    head = bytearray((game / "v9h.bin").read_bytes())
    if head[MT_AT:MT_AT + 2] == b"MT":                  # made before: back to the head's own length
        head = head[:int.from_bytes(head[MT_AT + 3:MT_AT + 6], "little")]
        head[MT_AT:MT_AT + MT_LEN] = bytes(MT_LEN)
    assert len(head) > BANK and not any(head[MT_AT:MT_AT + MT_LEN]), f"{game}: the head's bank 0 tail is not free"
    hlen = len(head)
    scn = scn_bytes(game / "v9k_scenes.inc")
    assert len(scn) == 80 * E["V9_NSCN"] and len(scn) <= SCN_MAX, f"{game}: scn_tab {len(scn)} B for {E['V9_NSCN']} scenes"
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
        put(k, E["V9_" + k])
    put("SW_LEN", E["V9_GLYPH"] - E["V9_SW_BLANK"])
    put("SCN_B", scn_at // BANK)
    put("SCN_OFF", 0x8000 + scn_at % BANK)
    put("SCN_LEN", len(scn))
    put("R13", E.get("V9_R13", 1))
    put("PACK", E.get("V9_PACK", 0))
    for i, v in enumerate(E.get(k, d) for k, d in (("V9_HPB0", 0), ("V9_HPB1", 1), ("V9_HPB2", 0), ("V9_HPB3", 1))):
        mt[37 + i] = v
    put("HUDRM", E.get("V9_HUDRM", 0))
    for i in range(16):
        mt[112 + i] = E.get(f"V9_RM1_{i}", 0)
    assert E["V9_GLYPH"] - E["V9_SW_BLANK"] <= 0x3C00 - SWRAM, "the swap runs pass SWRAM"
    desc, at = [], MTO_SITE
    for label, kind, f in SITES:
        v = f(E)
        n = 2 if kind == 3 else 1
        assert 0 <= v < (65536 if n == 2 else 256), (label, v)
        mt[at:at + n] = v.to_bytes(n, "little")
        desc.append((label, kind, at))
        at += n
    assert at <= MTO_SITE_END, f"the MT's sites take {at} B (RM1 from {MTO_SITE_END})"
    head[MT_AT:MT_AT + MT_LEN] = mt
    (game / "v9h.bin").write_bytes(bytes(head))
    return E, desc, at, len(scn), scn_at, len(head)


def main(argv):
    if len(argv) < 2:
        print(__doc__.strip().splitlines()[-6], file=sys.stderr)
        return 2
    E1, desc, used, nscn, sat, hl = build_mt(argv[1], 1)
    print(f"v9mt: map 1's MT {used} B at {MT_AT:04X}h, its scene table {nscn} B at {sat}, head {hl} B")
    map2 = len(argv) > 2 and (Path(argv[2]) / "v9h.bin").exists()
    if map2:
        E2, desc2, used2, nscn2, sat2, hl2 = build_mt(argv[2], 2)
        assert desc2 == desc
        print(f"v9mt: map 2's MT {used2} B, its scene table {nscn2} B at {sat2}, head {hl2} B")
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
           f"V9K_M2NC: equ {E2['V9_NCBLOB'] - 4 if map2 else 0}"]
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
