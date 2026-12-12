#!/usr/bin/env python3
"""Step m2b, part "l2l3": the ROM's banks and the VRAM images of L2 and L3 (2026-12-12).

    V9K_MAP=2 python3 -I tools/v9k/m2b/l2l3/l2l3rom.py        (from the clone's root; after l2l3fit.py)

Each design's layers as the ROM would hold them (rom.md (b)-(c)'s formats, map 1's V9P):
- the patterns as a VRAM image: rows of 32 patterns, 1 KiB a row (pattern n's line y at (n // 32) * 1024 + y * 128 +
  (n % 32) * 4; two pixels a byte, the left one in the high nibble: [AM] p. 31 (PDF 37)), pattern 0 empty;
- the columns: 160 world columns (x 256 + 8c) of 64 name-table entries (2 bytes, low byte first: [AM] p. 30-31), in the
  ring's row order (ring row = world y / 8 mod 64: the 64 x 64 ring holds the world's 512 lines), 64 columns an 8 KiB bank;
- raw, and packed with tools/zx0.py (each blob alone; the patterns with a stride of one 128-byte line).
Also the VRAM image of a camera (both layers' patterns and names, the palette, P1's registers as rg_p1 sets them) for
tools/v9990screen.py's P1 model (l2l3prev.py). Writes $M2B_RUNS/l2l3/rom.json and layers_<design>.npz.
"""
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from l2l3com import A, V, OUT, ROOT, progress  # noqa: E402

sys.path.insert(0, str(ROOT / "tools"))
import zx0  # noqa: E402

BANK = 8192
DESIGNS = {   # name: (layer A's index key, layer B's index key, bank 0 key, bank 1 key)
    "L2t": ("L2t_idxA", "L2t_idxB", "L2t_bank0", "L2t_bank1"),
    "L2": ("L2_idxA", "L2_idxB", "L2_bank0", "L2_bank1"),
    "L3i": ("L3i_idx", None, None, "L3i_bank"),
    "L3ii": ("L3ii_idx", None, None, "L3ii_bank"),
    "L3iic": ("L3iic_idx", None, None, "L3iic_bank"),
}


def patterns(idx):
    """Deduplicated 8 x 8 patterns (pattern 0 empty) of a (512, 1280) index picture and the (160, 64) table of their
    numbers [world column, world row] (v9layers.patterns' rule)."""
    H, W = idx.shape
    blocks = idx.reshape(H // 8, 8, W // 8, 8).transpose(2, 0, 1, 3)
    seen = {bytes(64): 0}
    pats = [np.zeros((8, 8), np.uint8)]
    cols = np.zeros(blocks.shape[:2], np.int64)
    for c in range(blocks.shape[0]):
        for r in range(blocks.shape[1]):
            k = blocks[c, r].tobytes()
            if k not in seen:
                seen[k] = len(pats)
                pats.append(blocks[c, r].copy())
            cols[c, r] = seen[k]
    return np.array(pats, np.uint8), cols


def pattern_image(pats):
    """The VRAM image of the patterns: rows of 32, 1 KiB a row."""
    rows = math.ceil(len(pats) / 32)
    img = np.zeros((rows * 8, 128), np.uint8)
    for n, p in enumerate(pats):
        r, k = divmod(n, 32)
        img[r * 8:r * 8 + 8, k * 4:k * 4 + 4] = (p[:, 0::2] << 4) | p[:, 1::2]
    return img.tobytes()


def column_blob(cols, y0=256):
    """160 columns of 64 entries in ring order (2 bytes, low byte first)."""
    nc, nr = cols.shape
    ring = np.zeros((nc, 64), np.uint16)
    for r in range(nr):
        ring[:, ((y0 // 8) + r) % 64] = cols[:, r]
    return ring.astype("<u2").tobytes()


def packed(data, stride=0):
    t = time.time()
    z = zx0.pack(data, stride=stride)
    assert zx0.unpack(z) == data
    return len(z), round(time.time() - t, 1)


def load_design(name):
    F = np.load(OUT / "fits.npz")
    ka, kb, k0, k1 = DESIGNS[name]
    ia = F[ka]
    ib = F[kb] if kb else np.zeros_like(ia)
    bank0 = F[k0] if k0 else np.zeros((16, 3), np.int64)
    bank1 = F[k1]
    return ia, ib, bank0.astype(np.int64), bank1.astype(np.int64)


def vram_image(design, cx, cy):
    """(vram bytearray 512 KiB, regs (64), pal (256 numbers)) of a design at camera (cx, cy): layer A's patterns at
    00000h, layer B's at 40000h, the name tables at 7C000h (A) and 7E000h (B) holding the columns the 64-column ring
    holds around the camera, P1 (R#6 05h), R#13 = 01h (A bank 1, B bank 0), R#15 = 0, the sprites off (R#8 bit 6),
    the scroll x = cx mod 512, y = (cy + 36) mod 512 (window A: API.md 3)."""
    d = np.load(OUT / f"layers_{design}.npz")
    vram = bytearray(512 * 1024)
    pa, pb = d["imgA"].tobytes(), d["imgB"].tobytes()
    vram[0:len(pa)] = pa
    vram[0x40000:0x40000 + len(pb)] = pb
    ca, cb = d["colsA"], d["colsB"]
    x0 = 256
    c_first = (cx - x0) // 8 - 16
    for c in range(c_first, c_first + 64):
        if not 0 <= c < ca.shape[0]:
            continue
        rc = ((x0 // 8) + c) % 64
        for r in range(64):
            rr = (32 + r) % 64
            for base, cols in ((0x7C000, ca), (0x7E000, cb)):
                v = int(cols[c, r])
                a = base + (rr * 64 + rc) * 2
                vram[a], vram[a + 1] = v & 0xFF, v >> 8
    regs = [0] * 64
    regs[6], regs[7] = 0x05, 0x00
    regs[8] = 0x80 | 0x40
    regs[13] = 0x01
    regs[15] = 0
    sx, sy = cx % 512, (cy + V.WIN_TOP) % 512
    regs[17], regs[18] = sy & 0xFF, (sy >> 8) & 0x1F
    regs[19], regs[20] = sx & 7, sx >> 3
    regs[21], regs[22] = sy & 0xFF, (sy >> 8) & 1
    regs[23], regs[24] = sx & 7, sx >> 3
    regs[25] = 0x0C
    pal = [0] * 256
    for b, bank in ((0, d["bank0"]), (1, d["bank1"])):
        for e in range(16):
            for ch in range(3):
                pal[4 * (16 * b + e) + ch] = int(bank[e][ch])
    return vram, regs, pal


def main():
    progress("rom: started")
    res = {}
    for name in DESIGNS:
        try:
            ia, ib, bank0, bank1 = load_design(name)
        except KeyError:
            continue
        pa, ca = patterns(ia)
        pb, cb = patterns(ib)
        imgA, imgB = pattern_image(pa), (pattern_image(pb) if len(pb) > 1 else b"")
        colA, colB = column_blob(ca), (column_blob(cb) if len(pb) > 1 else b"")
        np.savez_compressed(OUT / f"layers_{name}.npz", imgA=np.frombuffer(imgA, np.uint8),
                            imgB=np.frombuffer(imgB, np.uint8), colsA=ca, colsB=cb, bank0=bank0, bank1=bank1,
                            patsA=pa, patsB=pb)
        r = {"patterns_A": int(len(pa)), "patterns_B": int(len(pb)) if len(pb) > 1 else 0,
             "image_A_bytes": len(imgA), "image_B_bytes": len(imgB), "columns_A_bytes": len(colA),
             "columns_B_bytes": len(colB)}
        for k, data, stride in (("image_A", imgA, 128), ("image_B", imgB, 128), ("columns_A", colA, 0),
                                ("columns_B", colB, 0)):
            if data:
                n, secs = packed(data, stride)
                r[k + "_zx0"] = n
                r[k + "_zx0_s"] = secs
        raw = len(imgA) + len(imgB) + len(colA) + len(colB)
        pk = sum(r.get(k + "_zx0", 0) for k in ("image_A", "image_B", "columns_A", "columns_B"))
        # banks: each blob from a bank's start (mkrom: a blob never straddles), as map 1's V9P (one blob, in order)
        r["raw_bytes"], r["zx0_bytes"] = raw, pk
        r["raw_banks"] = math.ceil(raw / BANK)
        r["zx0_banks"] = math.ceil(pk / BANK)
        r["raw_banks_by_part"] = {k: math.ceil(len(d) / BANK) for k, d in (("image_A", imgA), ("image_B", imgB),
                                                                         ("columns_A", colA), ("columns_B", colB)) if d}
        res[name] = r
        print(name, r)
        progress(f"rom: {name} done")
    with open(OUT / "rom.json", "w") as f:
        json.dump(res, f, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
