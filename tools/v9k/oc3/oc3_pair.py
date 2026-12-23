#!/usr/bin/env python3
"""oc3_pair.py: pairs "arcade | V9990" of moments of oc1's captures, at a scale (step oc3's previews; round 7's om3_pair.py for round 8).

    oc3_pair.py OUT.png SCALE RUN TICK [RUN TICK ...]      one pair a row

The arcade's side is oc3_proof.py's picture (the layer and the sprite list: oc1's check finds it equal to MAME's snapshots), cut to our 256 x 212
window, its text RAM drawn over: the HUD's top group (rows 2-5) where our window has it, 20 lines lower than in the arcade (layout A), the rest at
its place. The V9990's is v9pic8.py's."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import oc3com as C  # noqa: E402
import oc3_proof as PR  # noqa: E402
import oc3_state as ST  # noqa: E402
import v9pic8 as P  # noqa: E402

_m, _d = {}, []


def two(run, t, data=None, hud=True, change=None):
    """(the arcade's picture, ours), 212 x 256 x 3. change: a function of the state, for a moment that no run has (then the arcade's side is the run's)."""
    if data is not None:
        _d[:] = [data]
        ST.from_data(data)
        _m.clear()
    if not _d:
        _d.append(P.Data())
        ST.from_data(_d[0])
    if run not in _m:
        m = ST.Moments(run)
        _m[run] = (m, PR.Arcade(m, _d[0]))
    m, arc = _m[run]
    st = m.state(t)
    pn = arc.picture(t)[0]
    w = m.run.text(t)
    k = t
    while w is None and k > t - 40:                                     # (the text RAM is kept one tick in 20)
        k -= 1
        w = m.run.text(k)
    if hud:
        tx = C.J.text_rows(w)                                           # raster lines from VIS0
        top = tx[16 - C.J.VIS0:48 - C.J.VIS0]
        pn[:32] = np.where(top >= 0, top, pn[:32])
        rest = tx[48 - C.J.VIS0:248 - C.J.VIS0]                         # raster 48 is the window's line 12
        pn[12:12 + len(rest)] = np.where(rest >= 0, rest, pn[12:12 + len(rest)])[:200]
        st["text"] = [[i // 32, i % 32, int(v)] for i, v in enumerate(w[:1024]) if v & 0xFFF or v >> 12]
    if change:
        st = change(st)
    a = np.where(pn[..., None] >= 0, C.pal()[np.maximum(pn, 0)], 0).astype(np.uint8)
    return a, _d[0].draw(st, hud=hud).rgb


def pair(run, t, data=None, hud=True, change=None):
    a, b = two(run, t, data, hud, change)
    return np.concatenate([a, np.full((a.shape[0], 4, 3), 255, np.uint8), b], 1)


def save(img, k, out):
    from PIL import Image
    Image.fromarray(np.repeat(np.repeat(img, k, 0), k, 1)).save(out)


def main(argv):
    out, k = argv[1], int(argv[2])
    rows = [pair(argv[i], int(argv[i + 1])) for i in range(3, len(argv), 2)]
    sep = np.full((4, rows[0].shape[1], 3), 255, np.uint8)
    save(np.concatenate([x for r in rows for x in (r, sep)][:-1]), k, out)


if __name__ == "__main__":
    main(sys.argv)
