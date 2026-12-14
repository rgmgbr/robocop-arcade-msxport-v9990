#!/usr/bin/env python3
"""tools/v9k/m2k5/m2k5_pens.py (m2k5, 2026-12-13): which of map 2's sprite pieces use which entries of each sprite bank.
    m2k5_pens.py [V9K]   (V9K = build/v9k; map 1's set in V9K/game, map 2's in V9K/game2)
Every record of map 2's head (its index), every piece: its bank (bit 14 bank 1, bit 12 bank 3, else bank 2; bit 13 the
hit flash), its cell's pens (map 1's blobs below cell 2048, map 2's own past it). Prints, by bank and entry, the
records that use it, and a verdict for the entries the top group takes on map 2 (m2k5: bank 1's 4 and 8 for part 1;
bank 2's 7, 8 and 12, the flash's greens)."""
import struct
import sys
from collections import defaultdict
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools" / "v9k" / "m2d"))
import mkv9map2 as M  # noqa: E402

BANK = 8192


def main(argv):
    v9k = Path(argv[1]) if len(argv) > 1 else ROOT / "build" / "v9k"
    g1, g2 = v9k / "game", v9k / "game2"
    E2 = M.equates(g2 / "v9k.inc")
    h2 = (g2 / "v9h.bin").read_bytes()
    blobs = [(g1 / f"v9c{i}.bin").read_bytes() for i in range(1, 5)]
    blobs += [(g2 / f"v9c{i}.bin").read_bytes() for i in range(5, E2["V9_NCBLOB"] + 1)]
    keys = [struct.unpack_from("<H", h2, E2["V9_STK_B"] * BANK + 2 * k)[0] for k in range(E2["V9_NKEY"])]
    use = defaultdict(set)                   # (bank, entry) -> records
    flash_use = defaultdict(set)
    for r in range(E2["V9_NREC"]):
        b, a = struct.unpack_from("<BH", h2, E2["V9_INDEX_B"] * BANK + 3 * r)
        at = b * BANK + a - 0x8000
        rec = h2[at:at + 1 + 4 * h2[at]]
        for w, ox, oy in M.pieces(rec):
            bank = 1 if w & 0x4000 else 3 if w & 0x1000 else 2
            cid = keys[w & 0xFFF] >> 2
            blob = blobs[cid // 512]
            cb = blob[128 * (cid % 512):128 * (cid % 512) + 128]
            pens = set(np.unique(M.unpack(cb)).tolist()) - {0}
            for p in pens:
                (flash_use if w & 0x2000 else use)[(bank, p)].add(r)
    for bank in (1, 2, 3):
        print(f"bank {bank}: " + ", ".join(f"{e}:{len(use[(bank, e)])}" + (f"+f{len(flash_use[(bank, e)])}"
                                                                          if flash_use[(bank, e)] else "")
                                         for e in range(1, 16)))
    for k in ((1, 4), (1, 8)):
        print(f"bank {k[0]} entry {k[1]}: records {sorted(use[k] | flash_use[k])[:40]}"
              f"{' ...' if len(use[k] | flash_use[k]) > 40 else ''}")
    print("flash pieces' entries:", sorted(k for k in flash_use if flash_use[k]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
