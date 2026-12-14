#!/usr/bin/env python3
"""tools/v9k/m2k5/m2k5_shades.py (m2k5, 2026-12-13): the colours inside a box of MAME's frames and the V9990's dumps.
    m2k5_shades.py X0 Y0 X1 Y1 ITEM...      (~/.venvs/msxports python; from the clone's root)
ITEM: a MAME snapshot (.png; its window, the arcade's lines 28-239, as tools/v9k/m2k5/m2k5_sheet.py crops it) or an
rg_dump9 prefix (drawn on its true raster when PREFIX.v9pw exists, tools/v9k/m2j4/m2j4_raster.py). For each item, the
box's colours by count, the greens (red and blue 0) first: item 2's crate flash (MAME's four shades against the port's).
"""
import sys
from collections import Counter

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import m2k5_sheet as S  # noqa: E402


def main(argv):
    if len(argv) < 5:
        print(__doc__)
        return 2
    x0, y0, x1, y1 = (int(v) for v in argv[:4])
    for spec in argv[4:]:
        a = S.item(spec)[y0:y1, x0:x1].reshape(-1, 3)
        c = Counter(tuple(int(v) for v in p) for p in a)
        g = sorted(((n, k) for k, n in c.items() if k[0] == 0 and k[2] == 0 and k[1] > 0), reverse=True)
        o = sorted(((n, k) for k, n in c.items() if not (k[0] == 0 and k[2] == 0 and k[1] > 0)), reverse=True)
        print(f"{spec.rsplit('/', 2)[-2]}/{spec.rsplit('/', 1)[-1]}: greens {sum(n for n, _ in g)} px: "
              + ", ".join(f"{k} {n}" for n, k in g[:8]) + f"; others {sum(n for n, _ in o)} px: "
              + ", ".join(f"{k} {n}" for n, k in o[:5]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
