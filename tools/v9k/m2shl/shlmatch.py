#!/usr/bin/env python3
"""tools/v9k/m2shl/shlmatch.py (m2shl, 2026-12-17): two runs' dense dump series matched picture by picture, for a run
whose timeline is shifted against the base's (the base's late shutter frames: the after shows each step on time).

    shlmatch.py BASE_PICS AFTER_PICS [--re REGEX] [--win A B]   (~/.venvs/msxports python)

Each dump is rendered as tools/v9k/m2dth2/dthcmp.py renders it (the true raster; a switch frame as the beam shows it).
For the k-th dump of a tag in the after run, the base dumps of the same tag k + A .. k + B (default -2 .. 8) with the
same picture; the offset taken is the one nearest the last dump's (the shift grows as the base loses frames). One line
a tag: the offsets' histogram, then each after dump with no equal base dump in the window, with the fewest pixels it
differs by there, the base dump that gives them and the picture's rows that differ (as ranges)."""
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools" / "v9k" / "m2dth2"))
import dthcmp as C  # noqa: E402


def main(argv):
    db, da = Path(argv[1]), Path(argv[2])
    rx = re.compile(argv[argv.index("--re") + 1] if "--re" in argv else ".")
    w0, w1 = (-2, 8)
    if "--win" in argv:
        w0, w1 = (int(x) for x in argv[argv.index("--win") + 1:argv.index("--win") + 3])
    sb, sa = C.series(db), C.series(da)
    swb, swa = C.switches(db), C.switches(da)
    for tag in sorted(set(sb) & set(sa)):
        if not rx.search(tag):
            continue
        nb, na = sb[tag], sa[tag]
        pb = [C.render(db, nb, i, swb)[0] for i in range(len(nb))]
        hb = [p.tobytes() for p in pb]
        hist, miss, last = {}, [], 0
        for k in range(len(na)):
            pa = C.render(da, na, k, swa)[0]
            h = pa.tobytes()
            js = [j for j in range(max(0, k + w0), min(len(nb), k + w1 + 1)) if hb[j] == h]
            if js:
                j = min(js, key=lambda j: abs((j - k) - last))
                last = j - k
                hist[last] = hist.get(last, 0) + 1
            else:
                best = None
                for j in range(max(0, k + w0), min(len(nb), k + w1 + 1)):
                    px = int((pb[j] != pa).any(axis=2).sum())
                    if best is None or px < best[0]:
                        best = (px, j)
                if best:
                    ys = np.nonzero((pb[best[1]] != pa).any(axis=2).any(axis=1))[0].tolist()
                    rr, r0 = [], None
                    for y in ys:
                        if r0 is not None and y == rr[-1][1] + 1:
                            rr[-1][1] = y
                        else:
                            rr.append([y, y])
                        r0 = y
                    best = best + (" ".join(f"{a}" if a == b else f"{a}-{b}" for a, b in rr),)
                miss.append((k, na[k], best))
        hs = " ".join(f"{o:+d}:{n}" for o, n in sorted(hist.items()))
        print(f"{tag}: after {len(na)}, base {len(nb)}; matched by offset {hs}; unmatched {len(miss)}")
        for k, n, best in miss:
            print(f"   {k} {n}: nearest base " + (f"{nb[best[1]]} (offset {best[1] - k:+d}) {best[0]} px, rows {best[2]}" if best else "none"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
