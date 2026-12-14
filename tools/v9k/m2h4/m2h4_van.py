#!/usr/bin/env python3
"""tools/v9k/m2h4/m2h4_van.py (m2h4, 2026-12-13): the van's hits by tick on m2c's clear courses against MAME m2n's.
From a course's m2c_log.txt T lines ("T n t keys x y st aim close camx camxw camy edph vqset vqt exj von vx vhp ..."; a
line at tk_go n holds tick n - 1's state): each drop of vhp (the van's energy) is a hit in tick n - 1; the van's first
tick is the first tick whose von is 1 (MAME m2n's 1257, T + 63). MAME m2n's hits are m2j3's (its report: 1313, 1338,
1339, 1368, 1369, 1405, 1434, 1490, 1518, 1555, 1582, 1644).
Usage: m2h4_van.py RUNDIR...   (prints each run's hits, from the van's first tick, beside MAME's)"""
import sys
from pathlib import Path

MAME_V0 = 1257
MAME = [1313, 1338, 1339, 1368, 1369, 1405, 1434, 1490, 1518, 1555, 1582, 1644]


def hits(d):
    v0, prev, out = None, None, []
    for ln in (Path(d) / "m2c_log.txt").read_text().splitlines():
        p = ln.split()
        if not p or p[0] != "T" or len(p) < 19:
            continue
        n, von, vhp = int(p[1]), int(p[16]), int(p[18])
        if v0 is None and von == 1:
            v0 = n - 1
        if prev is not None and vhp < prev and v0 is not None:
            out.append((n - 1, prev - vhp, vhp))
        prev = vhp
    return v0, out


def main(argv):
    print("MAME m2n: first tick %d; hits at +%s (%d hits)" % (MAME_V0, ", +".join(str(t - MAME_V0) for t in MAME),
                                                            len(MAME)))
    for d in argv[1:]:
        v0, h = hits(d)
        if v0 is None:
            print(f"{d}: no van")
            continue
        rel = [t - v0 for t, _, _ in h]
        print(f"{d}: first tick {v0}; {len(h)} hits at +" + ", +".join(f"{r}({a})" for r, (t, a, v) in zip(rel, h)))
        if h:
            print(f"   its energy 0 at {h[-1][0]} (+{rel[-1]}; MAME +{MAME[-1] - MAME_V0}: {rel[-1] - (MAME[-1] - MAME_V0):+d})")
        k = min(len(rel), len(MAME))
        print("   port - MAME by hit: " + " ".join(f"{rel[i] - (MAME[i] - MAME_V0):+d}" for i in range(k)))


if __name__ == "__main__":
    main(sys.argv)
