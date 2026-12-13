#!/usr/bin/env python3
"""tools/v9k/m2j3/m2j3_extra.py (m2j3, 2026-12-13): the van's own sprites for map 2's set, for tools/v9k/m2d/mkv9map2.py
(as tools/v9k/m2i2/m2i2_extra.py makes the HELP bubble's): each arcade cell's pens through m2f's penmap of its
palette, into the sprite bank bank_of gives that palette.

draw_0c ($9E42) draws the van's parts through obj_draw ($7ABA) at the van's x, y (tools/vanframes.py): the body and
the wheels (layer A here: msx/v9k/v9van.asm, Way A), then, over them in list 3, the smoke $39996[+$3A - 1] (frames
1-4, from D: msx/van.asm vn_sm), the window gunman $398E8[low nibble of $FFB76D - 1] (frames 1-2: vn_gd) and his muzzle
flash $39930[high nibble - 1] (vn_gd's high nibble). The door ($39978, list 1) goes into layer B (msx/v9k/v9van.asm).
A record's first piece is in front (m2f's order: the arcade's draw order reversed). The hit's flash (the van's +$2B:
every piece palette 15, MAME m2n 1338-1340, the gunman's cells too) is FAR33's green copy (G_ON, d3_green).

records(root, penmap, bank_of) -> {"VGUN": [frame 1, frame 2], "VFLA": [frame 1], "VSMK": [frames 1-4]}: lists of
pieces (pixels 16 x 16 uint8 in the bank's pens, bank 1-3, MXC06 flash, ox, oy), ox and oy from the van's (x, y).
"""
import struct
import sys
from pathlib import Path

GUNMAN, FLASH, SMOKE = 0x398E8, 0x39930, 0x39996     # tools/vanframes.py (draw_0c's tables of frame records)
OBJ_PAL = 1                                          # the van's +$13 (van_spawn $9FDA)


def _long(prog, at):
    return struct.unpack_from(">I", prog, at)[0]


def records(root, penmap, bank_of):
    root = Path(root)
    sys.path.insert(0, str(root / "tools" / "v9k" / "m2i2"))
    import m2i2_extra as X2  # noqa: E402
    MK, sprite_cells = X2._mods(root)
    prog = (root / "build" / "arcade" / "maincpu.bin").read_bytes()
    cells = sprite_cells(root / "arcade" / "robocop.zip")

    def rec(at):
        return X2._record(MK.mxc06_cells(MK.enemy_ents(prog, at, False, OBJ_PAL), 0, 0), cells, penmap, bank_of)
    return {"VGUN": [rec(_long(prog, GUNMAN + 4 * k)) for k in range(2)],
            "VFLA": [rec(_long(prog, FLASH))],
            "VSMK": [rec(_long(prog, SMOKE + 4 * k)) for k in range(4)]}


if __name__ == "__main__":
    import numpy as np
    root = Path(__file__).resolve().parents[3]
    z = np.load(root / "build" / "v9k" / "map2_m2f" / "fit.npz", allow_pickle=True)
    for name, recs in records(root, z["penmap"].astype(np.int64), z["bank_of"]).items():
        for i, r in enumerate(recs):
            print(name, i + 1, [(b, fl, ox, oy, int((px > 0).sum())) for px, b, fl, ox, oy in r])
