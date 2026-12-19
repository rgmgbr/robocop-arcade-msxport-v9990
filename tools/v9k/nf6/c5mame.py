#!/usr/bin/env python3
"""c5mame.py (nf6, 2026-12-19): MAME's pictures of a run beside the port's of the same ticks (a run by its keys), for the eyes.

    c5mame.py RUN ROM MAMERUN T0 OUT.png TICK [TICK ...]

T0: the tick of MAME's in which the crane is made. MAME's snapshots are its walk's (every 20 ticks: snap/tNNNNN.png): the window's 212 lines of
them (layout A: the arcade's visible lines 28-239; the HUD's top group stands 20 lines higher in the arcade), the port's picture at their right."""
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image

K = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(K / "tools/v9k" / d) for d in ("jy8", "nf4", "nf6")]
sys.path[:0] = [str(K / "tools/v9k" / d) for d in ("bn1", "bn2", "jy4", "")]
import c5win  # noqa: E402
from p1model import layout  # noqa: E402

RUNS = Path(os.environ.get("JY_RUNS", Path.home() / "msxports-work/v9k/nf1_runs/mame"))


def main(a):
    if len(a) < 7:
        print(__doc__)
        return 2
    model = c5win.Model(a[1], a[2])
    L = model.c.L
    v, at = L["tc_slot"] + 64, {}
    for n, (p, *_) in model.c.done.items():
        if p.b(L["ED_PH"]) >= 2:
            at[int(a[4]) + p.w(v + 11)] = n
    cells = []
    for t in map(int, a[6:]):
        f = RUNS / a[3] / "snap" / f"t{t:05d}.png"
        if not f.exists() or t not in at:
            print("not there:", t, f.exists(), t in at)
            continue
        m = (layout(np.array(Image.open(f).convert("RGB"))).astype(int) + 4) * 31 // 255
        q = model(at[t])
        print(f"tick {t}: picture {at[t]}: {int((m != q).any(2).sum())} pixels differ, {int((np.abs(m - q).max(2) > 3).sum())} by more than 3 of 31")
        cells += [(m, f"MAME {a[3]} tick {t}"), (q, f"the port, picture {at[t]}")]
    c5win.W.F.sheet([p for p, _ in cells], [x for _, x in cells], 4, a[5])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
