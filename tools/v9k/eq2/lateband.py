"""A band's colours a line late or early for one frame, and what a player sees of it (EQ2, eq2v).

python3 tools/v9k/eq2/lateband.py RUN...     RUN: a folder with a film (ey.bin, tools/v9k/eq2/eyes.tcl)

The HUD's bands write their palette bytes by line interrupts; one that comes a line late leaves that line with the colours of the band above. A line counts when
its palette differs from the one it has in the frame before and in the frame after, and those two agree. Told for each film: the frames with such a line, the
lines, and how many dots stand on them in another colour than the frame beside them would give: 0 is what a player never sees."""
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parent)]
from film import Film  # noqa: E402


def late(before, now, after, idx):
    """the palettes by lines of three frames in a row, the entries of the middle one's dots: [(line, dots in another colour)]"""
    odd = (now != before).any(1) & (before == after).all(1)
    return [(int(y), int((now[y][idx[y]] != before[y][idx[y]]).sum())) for y in np.nonzero(odd)[0]]


def read(run):
    """[(time, [(line, dots)])] of the frames that show a picture"""
    out, l = [], []
    for fr in Film(Path(run) / "ey.bin").frames(30.0, amid=False):
        l.append((fr.t, fr.pals.copy(), fr.idx.copy(), fr.on))
        if len(l) == 3:
            if all(f[3] for f in l):
                got = late(l[0][1], l[1][1], l[2][1], l[1][2])
                if got:
                    out.append((l[1][0], got))
            l.pop(0)
    return out


def main(argv):
    if not argv:
        raise SystemExit(__doc__)
    for run in argv:
        got = read(run)
        lines = Counter(y for _, g in got for y, _ in g)
        seen = [(round(t, 3), sum(n for _, n in g), g[0][0]) for t, g in got if any(n for _, n in g)]
        print(f"{run}: {len(got)} frames with a line in its neighbour band's colours (lines {', '.join(f'{y} x{n}' for y, n in lines.most_common(6))}); with dots that show it: {len(seen)}",
              " ".join(f"{t} s ({n} dots, line {y})" for t, n, y in seen[:8]))


if __name__ == "__main__":
    main(sys.argv[1:])
