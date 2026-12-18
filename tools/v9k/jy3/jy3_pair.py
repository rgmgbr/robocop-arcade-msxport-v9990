#!/usr/bin/env python3
"""jy3_pair.py: pairs "arcade | V9990" of moments of jy1's captures, at a scale (step jy3's previews).

    jy3_pair.py OUT.png SCALE RUN TICK [RUN TICK ...]      one pair a row
The arcade's side is jycom's picture of the sprite list and the layers (jyproof.py: equal to MAME's snapshots), cut to the same 256 x
212 window, its text RAM drawn over; the V9990's is v9pic4.py's."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jy3com as C  # noqa: E402
import jy3_proof as PR  # noqa: E402
import jy3_state as ST  # noqa: E402
import v9pic4 as P  # noqa: E402

_m, _d = {}, []


def pair(run, t, data=None):
    if not _d:
        _d.append(data or P.Data())
    if run not in _m:
        m = ST.Moments(run)
        _m[run] = (m, PR.Arcade(m, _d[0]))
    m, arc = _m[run]
    pn = arc.picture(t)[0]
    a = m.run.pal[pn].astype(np.uint8)
    b = _d[0].draw(m.state(t)).rgb
    return np.concatenate([a, np.full((a.shape[0], 4, 3), 255, np.uint8), b], 1)


def main(argv):
    out, k = argv[1], int(argv[2])
    rows = [pair(argv[i], int(argv[i + 1])) for i in range(3, len(argv), 2)]
    sep = np.full((4, rows[0].shape[1], 3), 255, np.uint8)
    img = np.concatenate([x for r in rows for x in (r, sep)][:-1])
    Image.fromarray(np.repeat(np.repeat(img, k, 0), k, 1)).save(out)


if __name__ == "__main__":
    main(sys.argv)
