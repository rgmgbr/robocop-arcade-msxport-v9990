#!/usr/bin/env python3
"""jy3_press.py: the press $1A by its height: what the gantry, which stands in the front layer, leaves visible of the platform and its
rods (step jy3).

The arcade draws the gantry over its own platform and rods. As sprites with a covering cell each, a press takes ten on a line, two
presses at rest twenty. Cut to what shows, with nothing drawn over: five at most.

    build(bk, L) -> the 86 records of y = 670 (at rest) to 755 (down), bk's numbers

Press 0's gantry stands at x 768-847, press 1's at 880-959: the same pixels (checked)."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jy3com as C  # noqa: E402
import jy3_layers as LY  # noqa: E402

Y0, Y1 = 670, 755                                          # its heights: at rest, down
TOP = 512 + 36                                             # the window's first line while a press is on the screen (camera y 512)
BEAM, HOLES, FEET = 640, 656, 733                          # world lines: the beam's first; the columns' four holes' first cell; the feet


def build(bk, L):
    rec = bk.recs[bk.named["PRESS"][0]]
    masks = [L["gantry"][TOP - LY.FY0 - 32:768 - LY.FY0, x - 39 - LY.FX0:x + 41 - LY.FX0] > 0 for x in C.PRESS_X]
    assert (masks[0] == masks[1]).all(), "the two gantries differ"
    a0 = TOP - 32                                          # the canvas's first world line
    out = []
    for y in range(Y0, Y1 + 1):
        pic = np.zeros((768 - a0, 80), np.uint8)
        for px, bank, fl, ox, oy in rec[::-1]:
            assert bank == 0 and not fl
            r, c = y + oy - a0, ox + 39
            for j in range(max(0, -r), 16):
                if r + j < pic.shape[0]:
                    m = px[j] > 0
                    pic[r + j, c:c + 16][m] = px[j][m]
        see = np.where(masks[0], 0, pic)
        pcs = []

        def piece(wx, wy, clip=None):
            q = see[wy - a0:wy - a0 + 16, wx:wx + 16].copy()
            if clip is not None:
                q[max(0, clip - wy):] = 0
            if q.any():
                pcs.append((q, 0, False, wx - 39, wy - y))
                done[wy - a0:wy - a0 + 16, wx:wx + 16] |= q > 0
        done = np.zeros(see.shape, bool)
        for wx in (16, 32, 48):                            # the platform between the columns
            piece(wx, y - 15)
        for wx in (0, 64):
            for k in range(8):                             # the rod above the beam, from its top down
                wy = y - 127 + 16 * k
                if wy < BEAM and wy + 15 >= TOP:
                    piece(wx, wy, BEAM)
            for k in range(4):                             # through the holes of the column
                piece(wx, HOLES + 16 * k)
            for k in range(2):                             # beside and under its feet
                piece(wx, FEET + 16 * k)
        left = (see > 0) & ~done
        left[:TOP - a0] = False
        assert not left.any(), (y, np.argwhere(left)[:4] + [a0, 0])
        out.append(bk.add(pcs))
    bk.recs[bk.named["PRESS"][0]] = []                     # the whole press's record: no one's any more
    return out


if __name__ == "__main__":
    print(__doc__)
