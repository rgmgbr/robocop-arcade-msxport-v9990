#!/usr/bin/env python3
"""tools/v9k/fx71/fx71_w2.py (fx71, 2026-12-30): weapon 2's shot, the double one that goes through the enemies, whole, for
map 2's set (tools/v9k/m2d/mkv9map2.py), as tools/v9k/nf3/nf3_sprites.py w2_cells gives it to rounds 5, 7, 8 and 9.

Weapon 2's list (shot_frames $1583E[2], by direction: twice his aim) has a 16 x 32 entry up and down, two 16 x 16 across and
two 16 x 32, 32 x 32 in all, on every slope, where weapons 0 and 1 have one 16 x 16. m2f's set (tools/v9k/m2f/m2f_gen.py) took the
first entry's code as one cell at the shot's place, so test ROMs 53 to 70 showed a quarter of the shot on the slopes and
half of it elsewhere, and that part off its place.

records(root, penmap, bank_of) -> [16 lists of pieces (pixels 16 x 16 uint8 in the bank's pens, bank 1-3, MXC06 flash, ox, oy)],
the front piece first, ox and oy from the shot's place: two pieces, two on a line at most. Up, down and across they are the
arcade's own two halves; a slope (23 x 24 pixels) is cut into the square at its end below and the one at its end above, which
hold all of it, each aim's cut the mirror of the others'. So the eight aims need six cells, flips apart. A shot of his stands
one pixel up and left of the place that mkv9game's mxc06_cells gives (MAME, rounds 1 and 2: every cell of weapons 0, 1 and 2
from (-8, -8) of its shot, where an enemy's projectile stands from (-7, -7)), as in w2_cells.
"""
import struct
import sys
from pathlib import Path

SHOT_FRAMES, WEAPON, SHOT_PAL = 0x1583E, 2, 4
SAME = [d if d % 2 == 0 else d // 4 * 4 + 2 for d in range(16)]  # the even direction with the same picture (the slopes')


def entries(prog, d):
    """The arcade's entries of direction d (flags, dy, dx, code, palette, 0), mirrored as shot_emit does: X from 9 on, Y from 5 to 11."""
    at = SHOT_FRAMES + 4 * WEAPON
    for k in (d, 0):                                               # its list by direction, then its frame 0 (every frame is the same)
        at = struct.unpack_from(">I", prog, at)[0] + 4 * k
    at, out = struct.unpack_from(">I", prog, at)[0], []
    while struct.unpack_from(">H", prog, at)[0] != 0xFFFF:
        w, dy, dx, pal, code = struct.unpack_from(">HhhHH", prog, at)
        out.append((w | (0x2000 if d >= 9 else 0) | (0x4000 if 5 <= d <= 11 else 0), dy, dx, code, pal >> 12, 0))
        at += 12
    return out


def slope(whole, d):
    """WHOLE's pixels (the pieces of one of the four slopes: d 2, 6, 10 or 14) in two squares, the front one first: up to the right (2) the one below left, then what
    is left in the one above right; the mirrors likewise."""
    import numpy as np
    im = np.zeros((96, 96), np.uint8)
    for px, b, fl, ox, oy in whole:
        t = im[48 + oy:64 + oy, 48 + ox:64 + ox]
        t[:] = np.where(t > 0, t, px)
    assert len({(b, fl) for px, b, fl, ox, oy in whole}) == 1, "one bank"
    ys, xs = np.nonzero(im.any(1))[0], np.nonzero(im.any(0))[0]
    x, y = (int(xs[0]), int(xs[-1]) - 15), (int(ys[0]), int(ys[-1]) - 15)
    right, below = {2: (0, 1), 14: (1, 1), 6: (0, 0), 10: (1, 0)}[d]
    out = []
    for r, u in ((right, below), (1 - right, 1 - below)):
        t = im[y[u]:y[u] + 16, x[r]:x[r] + 16]
        out.append((t.copy(), whole[0][1], whole[0][2], x[r] - 48, y[u] - 48))
        t[:] = 0
    assert not im.any(), f"direction {d}: two squares do not hold it"
    return out


def shown(pieces):
    """the picture of a list of pieces, the front one first: {(x, y): (bank, flash, pen)}"""
    out = {}
    for px, b, fl, ox, oy in pieces:
        for r in range(16):
            for c in range(16):
                if px[r, c]:
                    out.setdefault((ox + c, oy + r), (b, bool(fl), int(px[r, c])))
    return out


def records(root, penmap, bank_of):
    root = Path(root)
    sys.path.insert(0, str(root / "tools" / "v9k" / "m2i2"))
    import m2i2_extra as X2  # noqa: E402
    MK, sprite_cells = X2._mods(root)
    prog = (root / "build" / "arcade" / "maincpu.bin").read_bytes()
    cells = sprite_cells(root / "arcade" / "robocop.zip")
    out = []
    for d in range(16):
        es = entries(prog, d)
        assert es and all(e[4] == SHOT_PAL for e in es), (d, es)
        whole = [(px, b, fl, ox - 1, oy - 1) for px, b, fl, ox, oy in
                 X2._record(MK.mxc06_cells(es, 0, 0), cells, penmap, bank_of) if px.any()]
        rec = slope(whole, SAME[d]) if SAME[d] % 4 else whole
        assert len(rec) == 2 and shown(rec) == shown(whole), f"direction {d}"
        out.append(rec)
    for d in range(16):
        assert shown(out[d]) == shown(out[SAME[d]]), f"direction {d} is not {SAME[d]}'s picture"
    return out


if __name__ == "__main__":
    import numpy as np
    root = Path(__file__).resolve().parents[3]
    z = np.load(root / "build" / "v9k" / "map2_m2f" / "fit.npz", allow_pickle=True)
    for d, r in enumerate(records(root, z["penmap"].astype(np.int64), z["bank_of"])):
        print(d, [(b, fl, ox, oy, int((px > 0).sum())) for px, b, fl, ox, oy in r])
