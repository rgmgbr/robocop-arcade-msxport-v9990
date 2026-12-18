#!/usr/bin/env python3
"""jy3_press.py: the press $1A by its height: what the gantry, which stands in the front layer, leaves visible of the platform and its
rods (step jy3).

The arcade draws the gantry over its own platform and rods. As sprites with a covering cell each, a press takes ten on a line, two
presses at rest twenty. Cut to what shows, with nothing drawn over: five at most.

    build(bk, L) -> {"PMID": the platform between the columns (2: 0; 1 at rest, its top line behind the beam),
                     "PCAP": the rods' top ends (21: 0 whole; + (y - 735) cut by the beam),
                     "PROD": the rods above the beam in whole cells from it up (0-5 a side: (751 - y) / 16),
                     "PCOL": what shows through the columns' holes and beside their feet, by height}, bk's numbers

A press at (x, y) is PMID + (y = 670) and PCAP + max(0, y - 735) from (x, y), PROD + max(0, (751 - y) >> 4) and PCOL + (y - 670)
from (x, 670). Press 0's gantry stands at x 768-847, press 1's at
880-959: the same pixels (checked)."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jy3com as C  # noqa: E402
import jy3_layers as LY  # noqa: E402

Y0, Y1 = 670, 755                                          # its heights: at rest, down
TOP = 512 + 36                                             # the window's first line while a press is on the screen (camera y 512)
BEAM, HOLES, FEET = 640, 656, 733                          # world lines: the beam's first; the columns' four holes' first cell; the feet
A0 = TOP - 32                                              # the canvas's first world line


def build(bk, L):
    rec = bk.recs[bk.named["PRESS"][0]]
    masks = [L["gantry"][A0 - LY.FY0:768 - LY.FY0, x - 39 - LY.FX0:x + 41 - LY.FX0] > 0 for x in C.PRESS_X]
    assert (masks[0] == masks[1]).all(), "the two gantries differ"
    out = {"PMID": [None, None], "PCAP": [], "PROD": [], "PCOL": []}
    rod = [p[0] for p in rec if p[3:5] == (-39, -95)][0]
    assert (rod == rod[0]).all(), "the rods are not even"

    def sight(y):
        """What shows of the press at y: the canvas (world lines from A0, 80 wide)."""
        pic = np.zeros((768 - A0, 80), np.uint8)
        for px, bank, fl, ox, oy in rec[::-1]:
            assert bank == 0 and not fl
            r, c = y + oy - A0, ox + 39
            for j in range(max(0, -r), 16):
                if r + j < pic.shape[0]:
                    m = px[j] > 0
                    pic[r + j, c:c + 16][m] = px[j][m]
        return np.where(masks[0], 0, pic)
    for y in range(Y0, Y1 + 1):
        see = sight(y)
        mine = np.zeros(see.shape, np.uint8)

        def put(name, i, pcs, at):
            """The pieces [(cell, wx, wy)] as the table's record i, from line `at`; the same record must come out every time."""
            r = bk.add([(q, 0, False, wx - 39, wy - at) for q, wx, wy in pcs])
            t = out[name]
            while len(t) <= i:
                t.append(None)
            assert t[i] in (None, r), (name, i, y)
            t[i] = r
            for q, wx, wy in pcs:
                for j in range(16):
                    if 0 <= wy + j - A0 < mine.shape[0]:
                        m = q[j] > 0
                        mine[wy + j - A0, wx:wx + 16][m] = q[j][m]
        cell = lambda wx, wy: see[wy - A0:wy - A0 + 16, wx:wx + 16].copy()                 # noqa: E731
        put("PMID", int(y == Y0), [(cell(wx, y - 15), wx, y - 15) for wx in (16, 32, 48)], y)
        ends = []                                           # the rods' top ends (y - 127) and the cell under them, cut by the beam
        for wx in (0, 64):
            for wy, q in ((y - 127, [p[0] for p in rec if p[3:5] == (wx - 39, -127)][0]), (y - 111, rod)):
                q = q.copy()
                q[max(0, BEAM - wy):] = 0
                ends.append((q, wx, wy))
        put("PCAP", max(0, y - 735), ends, y)
        n = max(0, (751 - y) >> 4)
        put("PROD", n, [(rod, wx, BEAM - 16 * (k + 1)) for wx in (0, 64) for k in range(n)], Y0)
        col = []
        for wx in (0, 64):
            for wy in [HOLES + 16 * k for k in range(4)] + [FEET, FEET + 16]:
                q = cell(wx, wy)
                if q.any():
                    col.append((q, wx, wy))
        put("PCOL", y - Y0, col, Y0)
        a = TOP - A0
        assert (mine[a:] == see[a:]).all(), (y, np.argwhere(mine[a:] != see[a:])[:3])
    bk.recs[bk.named["PRESS"][0]] = []                     # the whole press's record: no one's any more
    return out


if __name__ == "__main__":
    print(__doc__)
