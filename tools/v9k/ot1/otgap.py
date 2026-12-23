#!/usr/bin/env python3
"""otgap.py: who of $25, $27 and $28 has a pixel in the picture, tick by tick, round the boss point and round $25's end (sections b and j of
step ot1's survey, 2026-12-23): how many ticks lie between the kidnapper's and the president's last pixel at the right edge and $25's first, and
between $25's last and theirs.

    otgap.py RUN [RUN ...]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from otcom import J  # noqa: E402

NAMES = {0x25: "$25", 0x26: "$26", 0x27: "$27", 0x28: "$28"}


def pixels(run, t, tr):
    """{type: opaque pixels inside the window of layout A (256 x 212)} of the types of NAMES at the tick"""
    out = dict.fromkeys(NAMES, 0)
    cells = J.cells()
    for code, pal, fx, fy, x, y, i, ow in J.spr_cells(run.ticks[t][2], run.own[t][1]):
        o = tr["objs"].get(int(ow[1:])) if ow and ow[0] == "o" else None
        if not o or o["type"] not in NAMES:
            continue
        x, y = (x + 128) % 512 - 128, (y + 128) % 512 - 128
        c = cells[code]
        c = c[::-1] if fy else c
        c = c[:, ::-1] if fx else c
        ys, xs = np.nonzero(c)
        ys, xs = ys + y, xs + x
        out[o["type"]] += int(((xs >= 0) & (xs < 256) & (ys >= J.WIN0) & (ys < J.WIN0 + 212)).sum())
    return out


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    for name in argv[1:]:
        run = J.Run(name)
        tr = run.trace
        bp = next((t for t in sorted(tr) if tr[t]["bp"]), None)
        if bp is None:
            print(f"{name}: no boss point")
            continue
        seen = {k: [] for k in NAMES}
        for t in sorted(run.ticks):
            if t in run.own and t in tr and t >= bp - 60:
                for k, n in pixels(run, t, tr[t]).items():
                    if n:
                        seen[k].append(t)
        first = seen[0x25][0] if seen[0x25] else None
        before = {NAMES[k]: max((t for t in seen[k] if first is None or t < first), default=None) for k in (0x27, 0x28)}
        both = [t for t in seen[0x25] if t in set(seen[0x27]) | set(seen[0x28])]
        last = seen[0x25][-1] if seen[0x25] else None
        after = {NAMES[k]: min((t for t in seen[k] if last is not None and t > last), default=None) for k in (0x27, 0x28)}
        print(f"{name}: the boss point {bp}; the last tick with a pixel in the window: {before}; $25's first {first}, last {last}; the first of the two after it {after}; ticks with $25 and one of them: {len(both)}")


if __name__ == "__main__":
    main(sys.argv)
