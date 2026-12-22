#!/usr/bin/env python3
"""tools/v9k/nf2/mkv9p5.py (nf2, 2026-12-19): map 3's (round 5's) data for the ROM's banks and the includes of msx/v9k/v9map5.asm (FAR41).

    mkv9p5.py GAME GAME4 GAME3 OUT

GAME is map 1's folder (build/v9k/game, v9mt.py's outputs in it), GAME4 map 4's (build/v9k/game4, after tools/v9k/jy4/mkv9p4.py: round 5
shares round 4's cells, records' numbers and HUD), GAME3 map 3's pictures (tools/v9k/nf3/mkv9map3.py: build/v9k/game3, its form in
build/archive/nf3/format.md). OUT (build/v9k/game5) gets

what the ROM holds (the Makefile's V9R5BANKS, V9R5BANK0, V9R5TAILS):
- v9h.bin: the head with its map table and its scene table (tools/v9k/m2d/v9mt.py build_mt), five banks side by side: V9H3;
- v5m.bin: both layers' tile maps and tiles, raw (msx/v9k/v9r5.asm m4_col reads them in play), in one bank after 64 zero bytes: V5M. Layer A's
  map only as far as its last flight (past V5_FCOL the columns are empty), then the columns of the flight that comes later, from V5_FLATE on;
- cel5.zx0 (and cel6.zx0 past 127 cells), fro0.zx0, bac0.zx0, bac1.zx0: round 5's own cells, layer A's patterns, layer B's in two (15 KB a segment), over the
  ends of the effects' banks: V5CEL, V5FRO, V5BA0, V5BA1;

and what the sources include, under the names that FAR41's shared ones read (msx/v9k/v9load4.asm, v9pic4.asm, v9hud4.asm with V9R5 1):
- v9p5.inc: each item's bank and address (V4_, V5_), map 3's values of the equates that the engine knows by map 1's (P4_), the objects' numbers
  (M4_ as round 4's; N3_: nf3's);
- T5_ld_zt.inc: the loader's streams; T5_low.inc: the HUD's stretches under round 4's names; T5_lownib.inc: their nibble tables, for FAR37's quick
  HUD; T5_M4_GMAP1-3, T5_r4_gt0, T5_r4_gtt: the hit flash's; T5_m4_lift: round 4's; T5_pens: the windows' black pen; T5_cab3: the cab's names;
  T5_n3: nf3's numbers alone, for the bank that has round 4's includes too (FAR37: msx/v9k/v9mach5.asm), and the roof's crate's (N3_RK_: nf9)."""
import hashlib
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1] / "m2d"))
sys.path.insert(0, str(HERE.parents[2]))
import v9mt  # noqa: E402
import zx0  # noqa: E402

BANK = 8192
SEG = 15 * 1024             # what a segment holds in whole KB: from its 0080h on (msx/v9k/v9ram4.inc R4_WIN)
ROOF = (11, 1568, 463)      # (nf9) the crate on the roof: its type among the solids, its x, y (msx/v9k/v9crate5.asm; tests/test_nf9.py: the map's list)
SHARED = ("ROBO3", "BLAST", "SPARK", "SOL", "HELP", "MARK", "HELD", "SLAB", "W3", "FB", "FBF", "EXPL", "BL_MID")


def packed(out, name, data):
    """data as a ZX0 stream, kept in out/zc for the next run"""
    c = out / "zc" / f"{name}_{hashlib.sha1(data).hexdigest()[:16]}.zx0"
    if not c.exists():
        c.parent.mkdir(exist_ok=True)
        for o in c.parent.glob(f"{name}_*.zx0"):
            o.unlink()
        z = zx0.pack(data)
        assert zx0.unpack(z) == data, name
        c.write_bytes(z)
    return c.read_bytes()


def tables(path):
    """an include's equates (its lines) and its tables ({label: lines})"""
    eq, tab, cur = [], {}, None
    for ln in path.read_text().splitlines():
        m = re.match(r"^([A-Za-z_0-9]+):\s*(equ\b)?(.*)$", ln)
        if m and m.group(2):
            eq.append(ln)
            cur = None
        elif m:
            cur = m.group(1)
            tab[cur] = [ln]
        elif cur and ln.strip() and not ln.startswith(";"):
            tab[cur].append(ln)
    return eq, tab


def pens(lines):
    v = [int(x) for x in re.findall(r"\d+", " ".join(x.split(";")[0] for x in lines).split("db", 1)[1])]
    assert len(v) == 16, lines
    return v


def roof_crate(g3, first):
    """The roof's crate for layer A (msx/v9k/v9crate5.asm): its record's cells, all of them in the sprites' bank 3, cut by the names' grid into 8 x 8 patterns, row by row,
    the first one number `first`: (the patterns as whole rows of 32, the equates)."""
    sys.path.insert(0, str(HERE.parents[1] / "nf3"))
    import numpy as np
    import nf3com
    import v9pic5
    d = v9pic5.Data(g3)
    typ, x, y = ROOF
    rec = d.rec(d.number(d.o["N3_SOL"] + typ))
    assert rec and all(bank == 3 and not flash for _, bank, flash, _, _ in rec), "the roof's crate is not in the sprites' bank 3 alone"
    x0, y0 = ((v + min(q[k] for q in rec)) // 8 * 8 for v, k in ((x, 3), (y, 4)))
    x1, y1 = ((v + max(q[k] for q in rec) + 16 + 7) // 8 * 8 for v, k in ((x, 3), (y, 4)))
    img = np.zeros((y1 - y0, x1 - x0), np.uint8)
    for place, _, _, ox, oy in rec[::-1]:
        at = img[y + oy - y0:y + oy - y0 + 16, x + ox - x0:x + ox - x0 + 16]
        q = d.cell(place)
        at[q > 0] = q[q > 0]
    h, w = img.shape[0] // 8, img.shape[1] // 8
    pats = [img[8 * r:8 * r + 8, 8 * c:8 * c + 8] for r in range(h) for c in range(w)]
    return nf3com.C4.vram_rows(pats), [f"N3_RK_{k}: equ {v}" for k, v in (("PAT", first), ("W", w), ("H", h), ("X", x), ("Y", y), ("X0", x0), ("Y0", y0))]


def main(argv):
    g1, g4, g3, out = (Path(a) for a in argv[1:5])
    out.mkdir(parents=True, exist_ok=True)

    def inc(name, lines):
        (out / name).write_text(f"; build/v9k/game5/{name}: generated by tools/v9k/nf2/mkv9p5.py\n" + "\n".join(lines) + "\n")

    # --- the head: nf3's, with its map table and its scenes (in a folder of its own: OUT is an include folder of mkrom's, and the engine's
    # v9k.inc is map 1's)
    mt = out / "mt"
    mt.mkdir(exist_ok=True)
    for n in ("v9h.bin", "v9k.inc", "v9k_scenes.inc"):
        shutil.copy(g3 / n, mt / n)
    E, desc, _, nscn, _, hl = v9mt.build_mt(mt, 3, g1)
    assert [f"MTV_{lb}: equ {at}" for lb, _, at in desc] == re.findall(r"^MTV_\w+: equ \d+", (g1 / "v9mt.inc").read_text(), re.M), "the map tables' sites differ"
    assert hl <= 5 * BANK, f"round 5's head is {hl} B: five banks side by side are free"
    h = (mt / "v9h.bin").read_bytes()
    (out / "v9h.bin").write_bytes(h.ljust(5 * BANK, b"\0"))
    stk = h[E["V9_STK_B"] * BANK:]
    assert int.from_bytes(stk[:2], "little") >> 2 < 4096, "the store's first key is an own cell (v9_mapset sends it)"
    assert (E["V9_KA1"], E["V9_KA2"], E["V9_KB2"], E["V9_KB1"]) == (0, 1104, 1328, 1456), "the store's groups moved"
    assert (E["V9_ST_AROW"], E["V9_ST_BROW"], E["V9_ST_R1"], E["V9_ST_Y1"]) == (28, 18, 68, 448), "the store's rows moved"
    assert E["V9_NKEY"] <= 2960, "the store's keys"
    assert (E["V9_FC_C0"], E["V9_FC_N"], E["V9_BC_C0"], E["V9_BC_N"]) == (32, 192, 32, 192), "the maps' columns"
    assert (E["SC_MID_OFF"], E["SC_BLK_OFF"], E["SC_DIR0"], E["SC_DIRN"]) == (159, 3, 1, 2), "the scenes' form"

    # --- the tile maps and the tiles, raw in one bank
    f = {n: (g3 / f"{n}.bin").read_bytes() for n in ("front3map", "front3tile", "back3map", "back3tile", "front3", "back3", "cells3", "cab3")}
    assert len(f["front3map"]) == len(f["back3map"]) == 96 * 32
    eq3, tab3 = tables(g3 / "v9k3.inc")
    N = {m.group(1): v9mt.num(m.group(2)) for m in (re.match(r"^(N3_\w+):\s*equ\s+(\S+)", ln) for ln in eq3) if m}
    M4 = v9mt.equates(g4 / "v9k4.inc")
    for n in SHARED:
        assert N[f"N3_{n}"] == M4[f"M4_{n}"], f"N3_{n} is not round 4's number"
    col = max(k for k in range(96) if any(f["front3map"][32 * k:32 * k + 32])) + 2     # (the last one kept is empty)
    if "N3_LATE_C" in N:
        col = max(col, N["N3_LATE_C"] + N["N3_LATE_CN"] + 1)
    late = b""                                          # the columns of the flight that comes later, whole, after the map's
    if "n3_late" in tab3:
        c0, cn, r0, rn = (N[f"N3_LATE_{k}"] for k in ("C", "CN", "R", "RN"))
        rows = [[int(v) for v in ln.split("db")[1].split(";")[0].split(",")] for ln in tab3["n3_late"] if "db" in ln]
        assert len(rows) == cn and all(len(r) == rn for r in rows) and r0 + rn <= 32 and c0 + cn < col
        whole = bytearray(f["front3map"])               # (nf3's map has the flight: it stays only in the late columns)
        for k, r in enumerate(rows):
            at0 = 32 * (c0 + k)
            assert bytes(r) == bytes(whole[at0 + r0:at0 + r0 + rn]), "n3_late is not the map's"
            late += bytes(whole[at0:at0 + 32])
            whole[at0 + r0:at0 + r0 + rn] = bytes(rn)
        f["front3map"] = bytes(whole)
    m5, at = bytearray(64), {}
    for n, d in (("BMAP", f["back3map"]), ("BTIL", f["back3tile"]), ("FTIL", f["front3tile"]), ("FMAP", f["front3map"][:32 * col] + late)):
        at[n] = 0x8000 + len(m5)
        m5 += d
    assert len(m5) <= BANK, f"the tile maps take {len(m5)} B: over a bank"
    (out / "v5m.bin").write_bytes(bytes(m5).ljust(BANK, b"\0"))

    # --- the streams, one a segment
    fr = f["front3"].ljust(-(-len(f["front3"]) // 1024) * 1024, b"\0")
    crate, rk = roof_crate(g3, len(fr) // 32)           # (nf9) behind the flights' and the cab's, from a row of its own on
    fr += crate
    assert len(fr) <= 896 * 32, "layer A's patterns reach the windows' lines"
    ba = f["back3"].ljust(-(-len(f["back3"]) // 1024) * 1024, b"\0")
    ncell = len(f["cells3"]) // 128
    assert len(fr) <= SEG and SEG < len(ba) <= 2 * SEG and 127 < ncell <= 254, (len(fr), len(ba), ncell)
    (out / "cel5.zx0").write_bytes(packed(out, "cel5", f["cells3"][:127 * 128]))        # a page of own cells: 127, as round 4's
    (out / "cel6.zx0").write_bytes(packed(out, "cel6", f["cells3"][127 * 128:]))
    (out / "fro0.zx0").write_bytes(packed(out, "fro0", fr))
    (out / "bac0.zx0").write_bytes(packed(out, "bac0", ba[:SEG]))
    (out / "bac1.zx0").write_bytes(packed(out, "bac1", ba[SEG:]))
    zt = [("R4_CSEG0", "V4_CEL0_B", "V4_CEL0_A"), ("R4_CSEG1", "V4_CEL1_B", "V4_CEL1_A"), ("R4_CSEG2", "V4_CEL2_B", "V4_CEL2_A"),
          ("R4_CSEG3", "V4_CEL3_B", "V4_CEL3_A"), ("R5_CSEG5", "V5CEL_BANK", "V5CEL_AT"), ("R5_CSEG6", "V5CE6_BANK", "V5CE6_AT"), ("R4_FSEG0", "V5FRO_BANK", "V5FRO_AT"),
          ("R4_BSEG", "V5BA0_BANK", "V5BA0_AT"), ("R5_BSEG1", "V5BA1_BANK", "V5BA1_AT")]
    z, lab = [], "ld_zt:  "
    for s, b, a in zt:
        z += [f"{lab}db {s}, {b}", f"        dw {a}"]
        lab = "        "
    inc("T5_ld_zt.inc", z + [f"LD_ZN:  equ {len(zt)}", "ld_segs: db R4_CSEG0, R4_CSEG1, R4_CSEG2, R4_CSEG3, R4_CSEG4, R5_CSEG5, R5_CSEG6"])

    # --- the HUD's stretches under round 4's names, the nibble tables again for FAR37
    low = re.sub(r"\bn3low_", "jy3low_", (g3 / "n3low.inc").read_text()).replace("N3LOW_N:", "JY3LOW_N:")
    (out / "T5_low.inc").write_text(low)
    ll = low.splitlines()
    frm = [int(v) for v in ll[ll.index("jy3low_from:") + 1].split("dw")[1].split(",")]
    k0 = next(k for k, ln in enumerate(ll) if ln.startswith("jy3low_nib:")) + 1
    nib = [ln for ln in ll[k0:] if ln.strip().startswith("db")]
    nst, red = len(nib) // 4, int(re.search(r"^N3LOW_RED:\s*equ (\d+)", low, re.M).group(1))
    assert len(frm) == 2 and nst == 3 and red == 2, "the stretches: the floors, the roof, the floors' with the red bar"
    # (hw61) the stretches with a part 1, the red bar's bank beside the others' (the roof's): round 5's m4_np2 has their bits turned against M4_LOWP2's
    two = [s for s in range(nst) if any(int(v) for ln in nib[4 * s + 2:4 * s + 4] for v in ln.split("db")[1].split(","))]
    assert two == [1], "another stretch than the roof's has a part 1, or none"
    assert nib[:4] == nib[4 * red:4 * red + 4], "the red bar's cells are not the blue one's"
    inc("T5_lownib.inc", ["n5low_nib:                      ; per stretch 64 B (msx/v9k/v9hud4.asm h4_rm)"] + nib)
    p2 = int(re.search(r"^M4_LOWP2: equ (\d+)", (g4 / "T4_m4_hudq.inc").read_text(), re.M).group(1)) ^ sum(1 << s for s in two)

    # --- the tables
    for k in (1, 2, 3):
        inc(f"T5_M4_GMAP{k}.inc", [f"M4_GMAP{k}: db " + ", ".join(map(str, pens(tab3[f"N3_GMAP{k}"])))])
    for lb, src in (("r4_gt0", "N3_GMAP0"), ("r4_gtt", "N3_TMAP")):     # (msx/v9k/v9pic4.asm q4g_0: 16 pens for a byte's two at once)
        m = pens(tab3[src])
        t = [m[b >> 4] << 4 | m[b & 15] for b in range(256)]
        inc(f"T5_{lb}.inc", [f"{lb}:"] + ["        db " + ", ".join(map(str, t[i:i + 16])) for i in range(0, 256, 16)])
    shutil.copy(g4 / "T4_m4_lift.inc", out / "T5_m4_lift.inc")
    cab = f["cab3"]
    inc("T5_cab3.inc", ["n3_cab:                         ; 14 rows of 12 names (words), then N3_CAB_GRN on the same in the flash's greens"]
        + ["        dw " + ", ".join(str(int.from_bytes(cab[i + 2 * k:i + 2 * k + 2], "little")) for k in range(12)) for i in range(0, len(cab), 24)])

    # --- the windows' black pen by the scene (msx/v9k/v9shut4.asm s4_pen): the entry of bank 0 nearest black
    scn = v9mt.scn_bytes(mt / "v9k_scenes.inc")
    pen = []
    for k in range(E["V9_NSCN"]):
        rgb = [tuple(scn[80 * k + 35 + 3 * i:80 * k + 38 + 3 * i]) for i in range(13)]     # (14 and 15: the top HUD's, a band's)
        pen.append(1 + min(range(13), key=lambda i: (2 * rgb[i][0] + 4 * rgb[i][1] + rgb[i][2], i)))
    inc("T5_pens.inc", ["n5_pens: db " + ", ".join(map(str, pen))])

    # --- the equates
    p4 = (g4 / "v9p4.inc").read_text()
    o = ["; round 4's cells' streams, shared: pages 0-3 of the own cells"]
    for k in range(4):
        o += [re.search(rf"^V4_CEL{k}_{c}: equ .*$", p4, re.M).group(0) for c in "BA"]
    o += ["; both layers", "V5_HEAD: equ V9H3_BANK"]
    o += [f"V5_{n}_A: equ {at[n]}" for n in ("FMAP", "FTIL", "BMAP", "BTIL")] + ["V5_FMAP_B: equ V5M_BANK", "V5_BMAP_B: equ V5M_BANK",
          f"V5_FCOL: equ {col}                 ; layer A's columns of tiles kept: the last one is empty, as all past it",
          f"V5_FLATE: equ {col if late else 0}                ; the first of the late flight's columns in the same table (0: none)",
          f"V4_FRO0_N: equ {len(fr)}", "V4_FRO1_N: equ 0", f"V4_BAC0_N: equ {SEG}", f"V4_BAC1_N: equ {len(ba) - SEG}"]
    o += [f"V5_NSCN: equ {E['V9_NSCN']}                  ; the scenes", f"V5_HROOF: equ {frm[1]}             ; the camera's x (camxw) where the roof's HUD stretch begins",
          f"V5_HRED: equ {red}                  ; the floors' stretch with the red bar (POWER under 8)", f"V4_NLOW: equ {len(frm)}",
          f"V5_LOWP2: equ {p2}                ; round 4's M4_LOWP2, the bit of the roof's stretch, which has a part 1, turned (msx/v9k/v9hud4q.asm)", f"V5_NLOW4: equ {M4LOW(g4)}                 ; round 4's stretches"]
    o += [f"P4_{k[3:]}: equ {v}" for k, v in E.items() if k.startswith("V9_") and v >= 0
          and not re.match(r"V9_(RM1|LT|BL_|IL_|BAND|GLYPH|SM|ED|ENV|CZ|NBTOP)", k)]
    o += ["; the objects' numbers (round 4's under M4_; round 5's own and the layers' places under N3_)", '        include "v9k4e.inc"'] + eq3
    inc("v9p5.inc", o)
    inc("T5_n3.inc", [ln for ln in eq3 if ln.startswith("N3_")] + ["; --- the roof's crate in layer A: its first pattern, its names across and down, the solid's place, its names' top left"] + rk)
    print(f"mkv9p5: round 5's head {hl} B in 5 banks, its tile maps {len(m5)} B of one (layer A's {col} columns), streams "
          + ", ".join(f"{n} {(out / (n + '.zx0')).stat().st_size}" for n in ("cel5", "cel6", "fro0", "bac0", "bac1")) + " B")
    return 0


def M4LOW(g4):
    return int(re.search(r"^JY3LOW_N: equ (\d+)", (g4 / "jy3low.inc").read_text(), re.M).group(1))


if __name__ == "__main__":
    sys.exit(main(sys.argv))
