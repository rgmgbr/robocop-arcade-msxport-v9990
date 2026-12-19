#!/usr/bin/env python3
"""c5mame.py (nf6, 2026-12-19): MAME's pictures of a run beside the port's of the same ticks (a run by its keys), for the eyes.

    c5mame.py RUN ROM MAMERUN T0 OUT.png TICK [TICK ...]

T0: the tick of MAME's in which the crane is made. The arcade's picture is step nf3's (tools/v9k/nf3/nf3_pair.py: the layer, the sprite list and the
text RAM of the tick, equal to MAME's own snapshots), cut to the port's window (layout A); the port's of the same tick stands at its right."""
import os
import sys
from pathlib import Path

import numpy as np

K = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(K / "tools/v9k" / d) for d in ("jy8", "nf4", "nf6")]
sys.path[:0] = [str(K / "tools/v9k/nf3")]
os.environ.setdefault("JY_RUNS", str(Path.home() / "msxports-work/v9k/nf1_runs/mame"))
import c5win  # noqa: E402
import nf3_pair  # noqa: E402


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
        if t not in at:
            print("not in the run:", t)
            continue
        m = (nf3_pair.two(a[3], t, data=model.c.d if not nf3_pair._d else None)[0].astype(int) + 4) * 31 // 255
        q = model(at[t])
        print(f"tick {t}: picture {at[t]}: {int((m != q).any(2).sum())} pixels differ, {int((np.abs(m - q).max(2) > 3).sum())} by more than 3 of 31")
        cells += [(m, f"MAME {a[3]} tick {t}"), (q, f"the port, picture {at[t]}")]
    c5win.W.F.sheet([p for p, _ in cells], [x for _, x in cells], 4, a[5])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
