#!/usr/bin/env python3
"""Step m2g: map 2's layers (design L5c, step d2s) as the V9990 renderer's data: the patterns packed with ZX0 for
v9_mapset's unpacker (msx/v9k/v9rset.asm zx_v9: offsets of at most 256, a ring of 256 bytes), the name-table columns
raw for the renderer's column reader (msx/v9k/v9r.asm cq_layer), the store's place from layer A's size.

    mkv9p2.py V9K D2S      (~/.venvs/msxports python; after tools/v9k/m2d/mkv9map2.py: make v9game2 runs both)

V9K is build/v9k: reads V9K/map2/layers.npz (`seen`: the world cells window A shows in MAME's runs m2n and m2q) and
V9K/game2/v9h.bin and v9k.inc (map 2's head, tools/v9k/m2d/mkv9map2.py); D2S is step d2s's run folder: bank0.npz (L5c's
index images idxB_c and idxA_c and its scene banks banks_c), carry.json (the figures d2s measured, checked here).

The layers, as d2s measured them (tools/v9k/m2b/d2s/d2s_carry.py rom(), tools/v9k/m2b/l1l4/l1l4_rom.py):
- layer B (the scenery): the unique 8 x 8 index patterns over the cells window A shows, pattern 0 empty; layer A (the
  props, rubble $0B and railings $0A): over the cells with a prop pixel (none is index 0: A's 0 is clear);
- a pattern as the VRAM's image: rows of 32 patterns, 1 KiB a row (8 lines of 128 bytes, the left pixel high);
- the world: x 256-1535, y 256-767 (the arrays' [y - 256, x - 256]); world column 32 + c, world row 32 + r.

The columns (map 1's format, msx/v9k/v9r.asm cq_layer: one stream, layer A's columns then B's from BC_I0, COLS_PB a
bank, none across a bank): 64 entries a column, 2 bytes each (the pattern number, low byte first), in the name table's
ring order: entry j is name row j, world y = 8 j (mod 512) in 256-767, so that map 2's 512 lines fill the 64-row ring
(docs/V9990_MAP2_PLAN.md m2e: "columns of 64 rows"). Until m2e, the renderer reads 27 entries of each (V9_NROWS, map 1's
window rows 36-62 at its fixed Y scroll: the upper street, cam_y 256) from entry 36 (V9_COFF = 72 bytes; the site
mp_cof), at a stride of 128 bytes (V9_CSTRIDE; the site mp_nr2).

Both layers' columns cover the box's 160 world columns (32-191), layer A's empty ones too: the renderer skips a column
outside a layer's span and the name table keeps what it held (map 1's names: m2g's first build, with A's used span
64-189, showed map 1's props at camera 262). Map 1's precedent: its layer A spans its whole course (FC_C0 32, FC_N 192).

The ROM (8 KiB banks; the room m2d left: banks 22 and 248-252): one ZX0 stream per bank region, never across a bank
(v9_mapset's list mp_zl):
- V9P2 (v9p.bin, banks 248-252): the 320 columns, 40,960 bytes, the 5 banks whole;
- zxh6.bin: B's first VRAM rows, bank 6 of map 2's head blob V9H2 (bank 22: lo7.bin's padding, tools/v9k/m2d/v9mt.py);
- zxtit.bin: B's next rows, after the title's last 2,560 bytes in its last bank (126: msx/far3.asm fr_title reads only
  its 27,136 bytes; tools/mkrom.py --blobtail);
- zxfar.bin: zx_v9's image, layer A's stream and B's last rows, at the end of far bank FAR32 (msx/v9k/v9front.asm's
  tail; tools/mkrom.py --fartail).
Writes V9K/game2/v9p.bin, zxh6.bin, zxtit.bin, zxfar.bin, v9zx.inc (mp_zl's entries), v9p2.json (the figures and the
checks), and map 2's layer equates into V9K/game2/v9k.inc.
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import zx0  # noqa: E402

H, W = 512, 1280                # the world's box: x 256-1535, y 256-767
C0W = 32                        # world column of the box's left (x 256)
BANK = 8192
NR = 64                         # entries a column (the ring's rows)
STRIDE = 2 * NR
CPB = BANK // STRIDE            # columns a bank
WIN_ROW0, WIN_NROWS = 36, 27    # the renderer's window rows until m2e (map 1's ROW0, NROWS)
MAXOFF = 256                    # zx_v9's ring
V9P2_BANKS = 5                  # banks 248-252
FAR_ROOM = 6144                 # FAR32's tail: at most this (its code 1,019 B: 1 KiB kept for it)
TIT_ROOM = BANK - (27136 - 3 * BANK)    # the title's last bank after its 2,560 bytes (tools/mkrom.py checks it)


def patterns(idx, keep):
    """d2s's (l1l4_rom.py patterns): the unique patterns over the kept cells (0 = empty, first) and the name grid."""
    cells = idx.reshape(H // 8, 8, W // 8, 8).transpose(0, 2, 1, 3)
    pats = {bytes(64): 0}
    names = np.zeros((H // 8, W // 8), np.int64)
    for r in range(H // 8):
        for c in range(W // 8):
            if keep[r, c]:
                names[r, c] = pats.setdefault(cells[r, c].astype(np.uint8).tobytes(), len(pats))
    return [np.frombuffer(b, np.uint8).reshape(8, 8) for b in pats], names


def vram_rows(pats):
    """d2s's (l1l4_rom.py vram_rows): pattern n at row n // 32, line y: 128 y + 4 (n % 32), the left pixel high."""
    out = bytearray(((len(pats) + 31) // 32) * 1024)
    for i, p in enumerate(pats):
        base = (i // 32) * 1024 + (i % 32) * 4
        for y in range(8):
            for k in range(4):
                out[base + 128 * y + k] = (int(p[y, 2 * k]) << 4) | int(p[y, 2 * k + 1])
    return bytes(out)


def ring_column(names, c):
    """Column c (the box's) in ring order: entry j = name row j = world row 32 + ((j - 32) mod 64)."""
    return b"".join(int(names[(j + 32) % NR, c]).to_bytes(2, "little") for j in range(NR))


def pack(data):
    z = zx0.pack(data, max_offset=MAXOFF)
    assert zx0.unpack(z) == data
    return z


def split(data, room, row=1024):
    """The most whole VRAM rows from data's start whose stream fits room bytes: (stream, bytes taken)."""
    lo, hi, best = 1, len(data) // row, None
    while lo <= hi:
        mid = (lo + hi) // 2
        z = pack(data[:mid * row])
        if len(z) <= room:
            best, lo = (z, mid * row), mid + 1
        else:
            hi = mid - 1
    assert best, f"no row of {len(data)} B fits {room} B"
    return best


def set_equates(path, vals):
    text = path.read_text()
    for k, v in vals.items():
        line = f"V9_{k}: equ {v}"
        text, n = re.subn(rf"^V9_{k}: equ .*$", line, text, flags=re.M)
        if not n:
            text += line + "\n"
    path.write_text(text)


def main(argv):
    if len(argv) < 3:
        print(__doc__.strip().splitlines()[3], file=sys.stderr)
        return 2
    v9k, d2s = Path(argv[1]), Path(argv[2])
    g2 = v9k / "game2"
    b0 = np.load(d2s / "bank0.npz")
    carry = json.load(open(d2s / "carry.json"))["rom"]
    seen = np.load(v9k / "map2" / "layers.npz", allow_pickle=True)["seen"]
    idxB, idxA = b0["idxB_c"], b0["idxA_c"]
    keepB = seen.reshape(H // 8, 8, W // 8, 8).any((1, 3))
    keepA = (idxA > 0).reshape(H // 8, 8, W // 8, 8).any((1, 3))
    pB, nB = patterns(idxB, keepB)
    pA, nA = patterns(idxA, keepA)
    bB, bA = vram_rows(pB), vram_rows(pA)

    # --- the check against d2s: the counts, the images' bytes (their unbounded ZX0 sizes are d2s's), every pixel
    zB, zA = len(zx0.pack(bB)), len(zx0.pack(bA))
    rebuiltB = np.stack([pB[n] for n in nB.ravel()]).reshape(H // 8, W // 8, 8, 8).transpose(0, 2, 1, 3).reshape(H, W)
    rebuiltA = np.stack([pA[n] for n in nA.ravel()]).reshape(H // 8, W // 8, 8, 8).transpose(0, 2, 1, 3).reshape(H, W)
    pixB = np.repeat(np.repeat(keepB, 8, 0), 8, 1)
    used_cols = [c for c in range(W // 8) if nA[:, c].any()]
    chk = {"B_patterns": [len(pB), carry["layer_B"]["patterns"]],
           "B_pattern_bytes": [len(bB), carry["layer_B"]["pattern_bytes"]],
           "B_pattern_zx0_unbounded": [zB, carry["layer_B"]["pattern_zx0"]],
           "A_patterns": [len(pA), carry["layer_A"]["patterns"]],
           "A_pattern_bytes": [len(bA), carry["layer_A"]["pattern_bytes"]],
           "A_pattern_zx0_unbounded": [zA, carry["layer_A"]["pattern_zx0"]],
           "A_cells": [int(keepA.sum()), carry["layer_A"]["cells"]],
           "A_used_columns": [len(used_cols), carry["layer_A"]["used_columns"]],
           "A_names_nonzero": [int((nA > 0).sum()), carry["layer_A"]["names_nonzero"]],
           "B_column_bytes_all_160": [STRIDE * (W // 8), carry["layer_B"]["column_bytes"]]}
    bad = {k: v for k, v in chk.items() if v[0] != v[1]}
    pix = {"B_pixels_differing_on_shown_cells": int((rebuiltB != idxB)[pixB].sum()),
           "A_pixels_differing": int((rebuiltA != idxA).sum()),
           "B_names_outside_shown_cells": int((nB[~keepB] != 0).sum())}
    assert not bad and not any(pix.values()), (bad, pix)

    # --- the columns: A's 160 (its empty ones too: names 0, A's pattern 0 clear), then B's 160
    assert not any(bA[y * 128 + i] for y in range(8) for i in range(4)), "layer A's pattern 0 is not clear"
    cols = [ring_column(nA, c) for c in range(W // 8)] + [ring_column(nB, c) for c in range(W // 8)]
    na, nb = W // 8, W // 8
    assert all(len(c) == STRIDE for c in cols)
    ncol_banks = -(-len(cols) // CPB)
    assert ncol_banks <= V9P2_BANKS, f"the columns take {ncol_banks} banks"
    cblob = b"".join(cols)
    v9p = bytes(cblob) + bytes((-len(cblob)) % BANK)
    assert len(v9p) == V9P2_BANKS * BANK
    last = V9P2_BANKS - 1

    # --- the streams: A's whole, B's in parts (VRAM rows of 1 KiB): bank 22, the title's last bank, FAR32's tail
    sA = pack(bA)
    sB1, nB1 = split(bB, BANK)
    sB2, nB2 = split(bB[nB1:], TIT_ROOM)
    sB3 = pack(bB[nB1 + nB2:])
    unz = (g2 / "zxunz.bin").read_bytes()                      # msx/v9k/v9unz.asm, assembled by map2.mk's v9p2
    far = unz + sA + sB3
    assert len(far) <= FAR_ROOM, f"zx_v9, A's stream and B's last part take {len(far)} B, over FAR32's {FAR_ROOM}"
    (g2 / "v9p.bin").write_bytes(v9p)
    (g2 / "zxh6.bin").write_bytes(sB1)
    (g2 / "zxtit.bin").write_bytes(sB2)
    (g2 / "zxfar.bin").write_bytes(far)                # FAR32's tail: zx_v9's image, then the streams
    streams = [("layer A's patterns", "V9ZF_BANK", "V9ZF_AT+V9ZX_LEN", 0x00000, len(bA), sA),
               (f"layer B's VRAM rows 0-{nB1 // 1024 - 1}", "V9H2_BANK+6", 0x8000, 0x40000, nB1, sB1),
               (f"layer B's rows {nB1 // 1024}-{(nB1 + nB2) // 1024 - 1}", "V9ZT_BANK", "V9ZT_AT",
                0x40000 + nB1, nB2, sB2),
               (f"layer B's rows {(nB1 + nB2) // 1024}-{len(bB) // 1024 - 1}", "V9ZF_BANK",
                f"V9ZF_AT+V9ZX_LEN+{len(sA)}", 0x40000 + nB1 + nB2, len(bB) - nB1 - nB2, sB3)]
    inc = ["; build/v9k/game2/v9zx.inc: generated by tools/v9k/m2g/mkv9p2.py (m2g), map 2's ZX0 streams for v9_mapset",
           "; (msx/v9k/v9rset.asm mp_zl): their number, then each the VRAM's A18-16 and A15-0, its bank, its address at 8000h",
           f"V9ZX_LEN: equ {len(unz)}          ; zx_v9's image at FAR32's end (V9ZF_AT), the last stream after it",
           "mp_zl:", f"        db {len(streams)}"]
    for what, bank, at, va, raw, z in streams:
        at_s = at if isinstance(at, str) else f"0{at:04X}h"
        inc.append(f"        db {va >> 16}\n        dw 0{va & 0xFFFF:04X}h\n        db {bank}\n        dw {at_s}"
                   f"          ; {what}: {raw} B, {len(z)} B packed")
    (g2 / "v9zx.inc").write_text("\n".join(inc) + "\n")

    # --- the store's place from layer A's size (tools/v9k/mkv9game.py's rule), the head's palette against L5c's banks
    head = (g2 / "v9h.bin").read_bytes()
    E = dict(re.findall(r"^V9_(\w+): equ (\S+)", (g2 / "v9k.inc").read_text(), flags=re.M))
    nkey = int(E["NKEY"])
    st_y1 = -(-len(bA) // (128 * 16)) * 16
    st_r1 = (1536 - st_y1) // 16
    nstore = min(nkey, 16 * (st_r1 + (1824 - 1792) // 16))
    pal = np.frombuffer(head[int(E["PAL"]):int(E["PAL"]) + 192], np.uint8).reshape(64, 3).astype(np.int64)
    banks_c = b0["banks_c"].astype(np.int64)
    pal_vs = {f"scene {s}": int((pal[:16] != banks_c[s]).any(1).sum()) for s in range(len(banks_c))}
    # palette bank 0 (both layers' under L5, R#13 00h) is left black by m2f's fit: L5c's first scene's bank into it, as
    # map 1's head carries its first scene's colours (its cuts' rewrites are m2k's scene table)
    at = int(E["PAL"])
    head = head[:at] + bytes(banks_c[0].astype(np.uint8).ravel()) + head[at + 48:]
    (g2 / "v9h.bin").write_bytes(head)
    eq = {"FA_B": last, "FA_N": len(bA), "BA_B": last, "BA_N": len(bB), "FC_B": 0, "FC_C0": C0W, "FC_N": na,
          "FC_I0": 0, "BC_B": 0, "BC_C0": C0W, "BC_N": nb, "BC_I0": na, "COLS_PB": CPB, "CSTRIDE": STRIDE,
          "COFF": 0, "ST_Y1": st_y1, "ST_R1": st_r1, "NSTORE": nstore, "PACK": 1,
          # (m2e) map 2's camera: the columns read whole (64 rows, from entry 0) onto name rows 0-63 of both layers, two a
          # picture (msx/v9k/v9ovf.asm V9_CQ2), both Y scrolls from camyw (the set-up's: camyw at cam_y 256)
          "NROWS": NR, "NT_A": "0C000h", "NT_B": "0E000h", "SCROLL_Y": 292, "SCROLL_YB": 292, "CQMAX": 2}
    assert int(E["NROWS"]) in (WIN_NROWS, NR)
    set_equates(g2 / "v9k.inc", eq)

    # --- the renderer's read (cq_layer): window rows 36-62 of each column, at the stride from the column's bank
    def read(idx):                                              # the stream index -> its 27 entries
        bank, slot = divmod(idx, CPB)
        at = bank * BANK + slot * STRIDE + 2 * WIN_ROW0
        return np.frombuffer(v9p[at:at + 2 * WIN_NROWS], "<u2")
    rd_bad = sum(int((read(na + c) != nB[(np.arange(WIN_ROW0, WIN_ROW0 + WIN_NROWS) + 32) % NR, c]).sum())
                 for c in range(nb)) + sum(int((read(c) != nA[(np.arange(WIN_ROW0, WIN_ROW0 + WIN_NROWS) + 32) % NR, c]).sum())
                                         for c in range(na))
    assert rd_bad == 0

    def read64(idx):                                            # (m2e) the renderer's read on map 2: all 64 entries
        bank, slot = divmod(idx, CPB)
        at = bank * BANK + slot * STRIDE
        return np.frombuffer(v9p[at:at + 2 * NR], "<u2")
    rows = (np.arange(NR) + 32) % NR                            # entry j: world y 8 j mod 512 (name row j)
    rd_bad += sum(int((read64(na + c) != nB[rows, c]).sum()) for c in range(nb)) + \
        sum(int((read64(c) != nA[rows, c]).sum()) for c in range(na))
    assert rd_bad == 0
    res = {"check_against_d2s": chk, "pixels": pix, "renderer_read_differing_entries": rd_bad,
           "columns": {"A": [C0W, na], "A_used": [C0W + used_cols[0], C0W + used_cols[-1]], "B": [C0W, nb], "bytes": len(cblob), "banks": ncol_banks,
                       "per_bank": CPB, "stride": STRIDE, "window_offset": 2 * WIN_ROW0},
           "streams": [{"what": w, "bank": b, "at": a if isinstance(a, str) else f"{a:04X}h", "vram": f"{va:05X}h",
                        "raw": r, "packed": len(z)} for w, b, a, va, r, z in streams],
           "packed_bytes": sum(len(s[5]) for s in streams), "raw_pattern_bytes": len(bA) + len(bB),
           "v9p_bytes": len(v9p), "v9p_banks": len(v9p) // BANK, "v9p_free": len(v9p) - len(cblob),
           "bank22_free": BANK - len(sB1), "title_bank_tail": len(sB2), "title_bank_free": TIT_ROOM - len(sB2),
           "far32_tail": len(far), "zx_v9_bytes": len(unz),
           "store": {"ST_Y1": st_y1, "ST_R1": st_r1, "NSTORE": nstore, "NKEY": nkey},
           "head_palette_bank0_before_differing_from_L5c": pal_vs, "head_palette_bank0": "L5c scene 0", "equates": eq}
    (g2 / "v9p2.json").write_text(json.dumps(res, indent=1) + "\n")
    print(f"mkv9p2: L5c's layers: B {len(pB)} patterns, A {len(pA)} (d2s's figures and pixels equal); columns "
          f"A {na} + B {nb} in {ncol_banks} banks; ZX0 (offsets <= {MAXOFF}) "
          + ", ".join(f"{len(s[5])}" for s in streams) + f" = {res['packed_bytes']} B; v9p.bin {len(v9p)} B; "
          f"store from line {st_y1}, {nstore} of {nkey} keys; head palette bank 0 = L5c scene 0 (it differed in {pal_vs['scene 0']} entries)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
