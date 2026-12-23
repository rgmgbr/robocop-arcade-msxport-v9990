#!/usr/bin/env python3
"""ot3_pair.py: pairs "arcade | V9990" of moments of ot1's captures, at a scale (step ot3's previews; round 8's oc3_pair.py for round 9).

    ot3_pair.py OUT.png SCALE RUN TICK [RUN TICK ...]              one pair a row
    ot3_pair.py --real OUT.png SCALE RUN TICK [RUN TICK ...]       the arcade's side is MAME's own snapshot, all its 240 lines (ticks that have one: each twentieth)

The arcade's side is ot3_proof.py's picture (the layers and the sprite list: ot1's check finds it equal to MAME's snapshots), cut to our 256 x 212
window, its text RAM drawn over: the HUD's top group (rows 2-5) where our window has it, 20 lines lower than in the arcade (layout A), the rest at
its place, but for the talk's letters (N9_TROW rows lower, as ours). In the fight both sides stand at camera x 515. The V9990's is v9pic9.py's.
--real shows the arcade as it is, everything at its own place, and our window beside it at the same lines."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ot3com as C  # noqa: E402
import ot3_proof as PR  # noqa: E402
import ot3_state as ST  # noqa: E402
import v9pic9 as P  # noqa: E402

_m, _d = {}, []
TOP = 28                                                                # our window's first line in the arcade's 240


def moment(run, t, data=None):
    """(the state, the arcade's reader, our data)"""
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
    return m.state(t), m, arc, _d[0]


def two(run, t, data=None, hud=True, change=None):
    """(the arcade's picture, ours), 212 x 256 x 3. change: a function of the state, for a moment that no run has (then the arcade's side is the run's)."""
    st, m, arc, d = moment(run, t, data)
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
        first = 128 if st["box"] else 48                                # (the talk's letters stand in Arcade.picture)
        rest = tx[first - C.J.VIS0:248 - C.J.VIS0]                      # raster 36 is the window's line 0
        a = first - 36
        pn[a:a + len(rest)] = np.where(rest >= 0, rest, pn[a:a + len(rest)])
        st["text"] = [[i // 32, i % 32, int(v)] for i, v in enumerate(w[:1024]) if v & 0xFFF or v >> 12]
    if change:
        st = change(st)
    a = np.where(pn[..., None] >= 0, C.pal()[np.maximum(pn, 0)], 0).astype(np.uint8)
    return a, d.draw(st, hud=hud).rgb


def real(run, t):
    """(MAME's snapshot, ours at the same lines), 240 x 256 x 3."""
    from PIL import Image
    st, m, _, d = moment(run, t)
    f = C.J.RUNS / run / f"snap/t{t:05d}.png"
    a = np.array(Image.open(f).convert("RGB"))
    assert a.shape == (240, 256, 3), a.shape
    w = m.run.text(t)
    assert w is not None, "no text RAM at this tick"
    st["text"] = [[i // 32, i % 32, int(v)] for i, v in enumerate(w[:1024]) if v & 0xFFF or v >> 12]
    b = np.zeros_like(a)
    b[TOP:TOP + 212] = d.draw(st).rgb
    return a, b


def pair(run, t, data=None, hud=True, change=None, whole=False):
    a, b = real(run, t) if whole else two(run, t, data, hud, change)
    return np.concatenate([a, np.full((a.shape[0], 4, 3), 255, np.uint8), b], 1)


def save(img, k, out):
    from PIL import Image
    Image.fromarray(np.repeat(np.repeat(img, k, 0), k, 1)).save(out)


def main(argv):
    whole = "--real" in argv
    argv = [a for a in argv if a != "--real"]
    out, k = argv[1], int(argv[2])
    rows = [pair(argv[i], int(argv[i + 1]), whole=whole) for i in range(3, len(argv), 2)]
    sep = np.full((4, rows[0].shape[1], 3), 255, np.uint8)
    save(np.concatenate([x for r in rows for x in (r, sep)][:-1]), k, out)


if __name__ == "__main__":
    main(sys.argv)
