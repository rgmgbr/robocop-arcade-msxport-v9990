#!/usr/bin/env python3
"""jy3_pair.py: pairs "arcade | V9990" of moments of jy1's captures, at a scale (step jy3's previews).

    jy3_pair.py OUT.png SCALE RUN TICK [RUN TICK ...]      one pair a row
The arcade's side is jycom's picture of the sprite list and the layers (jyproof.py: equal to MAME's snapshots), cut to the same 256 x
212 window, its text RAM drawn over: the HUD's top group (rows 2-5) where our window has it, 20 lines lower than in the arcade (layout
A), the rest at its place. The V9990's is v9pic4.py's."""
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
    w = m.run.text(t)
    if w is None:
        w = m.run.text(t // 20 * 20)                                   # (the text RAM is kept one tick in 20)
    tx = C.J.text_rows(w)                                              # raster lines from VIS0
    top = tx[16 - C.J.VIS0:48 - C.J.VIS0]
    pn[:32] = np.where(top >= 0, top, pn[:32])
    rest = tx[48 - C.J.VIS0:248 - C.J.VIS0]                            # raster 48 is the window's line 12
    pn[12:12 + len(rest)] = np.where(rest >= 0, rest, pn[12:12 + len(rest)])[:200]
    a = m.run.pal[pn].astype(np.uint8)
    st = m.state(t)
    st["text"] = [[i // 32, i % 32, int(v)] for i, v in enumerate(w[:1024]) if v & 0xFFF or v >> 12]
    b = _d[0].draw(st).rgb
    return np.concatenate([a, np.full((a.shape[0], 4, 3), 255, np.uint8), b], 1)


def main(argv):
    out, k = argv[1], int(argv[2])
    rows = [pair(argv[i], int(argv[i + 1])) for i in range(3, len(argv), 2)]
    sep = np.full((4, rows[0].shape[1], 3), 255, np.uint8)
    img = np.concatenate([x for r in rows for x in (r, sep)][:-1])
    Image.fromarray(np.repeat(np.repeat(img, k, 0), k, 1)).save(out)


if __name__ == "__main__":
    main(sys.argv)
