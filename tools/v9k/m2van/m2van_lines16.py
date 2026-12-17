#!/usr/bin/env python3
"""tools/v9k/m2van/m2van_lines16.py (m2van, 2026-12-17): the sprite entries on each window line of picture dumps
(tools/v9k/m2pf3/lane_pic.tcl's spkNNNNN), by renderSprites' rule (tools/v9990screen.py p1_sprites: the first 16 on a
line in table order, disabled ones count): the fullest line, the lines over 16 and the visible entries lost there
(SAT index, x, y, pattern, lines).

    m2van_lines16.py DUMPDIR PIC [PIC ...]"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import v9990screen as V  # noqa: E402

SAT = 0x3FE00


def ranges(v):
    out, a = [], None
    for i, y in enumerate(v):
        if a is None:
            a = y
        if i + 1 == len(v) or v[i + 1] != y + 1:
            out.append("%d-%d" % (a, y) if a != y else "%d" % a)
            a = None
    return ",".join(out)


def main():
    dd = sys.argv[1]
    for p in sys.argv[2:]:
        d = V.load(os.path.join(dd, p))
        worst, over, lost = 0, [], {}
        for y in range(V.H):
            ents = [s for s in range(125) if ((y - ((d.v(SAT + 4 * s) + 1) & 0xFF)) & 0xFF) < 16]
            worst = max(worst, len(ents))
            if len(ents) > 16:
                over.append(y)
                for s in ents[16:]:
                    if not d.v(SAT + 4 * s + 3) & 0x10:
                        lost.setdefault(s, []).append(y)
        ls = " ".join("e%d(x%d,y%d,n%02X,lines %s)" % (
            s, d.v(SAT + 4 * s + 2) + 256 * (d.v(SAT + 4 * s + 3) & 3), (d.v(SAT + 4 * s) + 1) & 0xFF,
            d.v(SAT + 4 * s + 1), ranges(v)) for s, v in sorted(lost.items()))
        print("%s max %d over16 [%s] lost %s" % (p, worst, ranges(over), ls or "-"))


if __name__ == "__main__":
    main()
