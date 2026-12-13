#!/usr/bin/env python3
"""tools/v9k/m2r5/sclr_lines.py (m2r5, 2026-12-13): STAGE CLEAR's lines in V9990 dumps.

Usage: sclr_lines.py [--from L] [--to L] DUMP_PREFIX ...
For each dump (tools/openmsx_game.tcl rg_dump9: .v9vram, .v9regs, .v9pal, .v9bands): the sprite table's entries
(3FE00h, 125 x 4) that cover each line from L to L' (default 84-107: STAGE CLEAR's six sprites at y 92 or 84 cover 16
lines), as the V9990 counts them (disabled ones too), the most on one line, and the palette's sprite banks on those
lines (the bands) with the entries nearest the arcade's STAGE CLEAR green (34, 195, 90) and edge (0, 123, 34).
Prints "sclr_lines: DUMP most M on line Y (entries ...)" and the nearest entries.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import v9990screen as V  # noqa: E402

GREEN, EDGE = (34, 195, 90), (0, 123, 34)


def five(c):
    return tuple((v * 255 + 15) // 31 for v in c)


def dist(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5


def main(argv):
    lo, hi = 84, 107
    args = []
    i = 0
    while i < len(argv):
        if argv[i] == "--from":
            lo = int(argv[i + 1]); i += 2
        elif argv[i] == "--to":
            hi = int(argv[i + 1]); i += 2
        else:
            args.append(argv[i]); i += 1
    for pre in args:
        d = V.load(pre)
        cnt = {y: [] for y in range(lo, hi + 1)}
        for s in range(125):
            a = 0x3FE00 + 4 * s
            sy = (d.v(a) + 1) & 0xFF
            for y in range(lo, hi + 1):
                if ((y - sy) & 0xFF) < 16:
                    cnt[y].append((s, d.v(a + 1), (d.v(a + 3) >> 6) & 3, d.v(a + 2) + 256 * (d.v(a + 3) & 3),
                                   (d.v(a + 3) >> 4) & 1))
        most = max(len(v) for v in cnt.values())
        ym = [y for y in cnt if len(cnt[y]) == most][0]
        per = " ".join(f"{y}:{len(cnt[y])}" for y in range(lo, hi + 1))
        print(f"sclr_lines: {os.path.basename(pre)} {d.info.get('time', '')} tick {d.info.get('tick', '')}: most {most} "
              f"on line {ym}; per line {per}")
        print("   entries on line", ym, ":", " ".join(f"#{s}(p{n},b{b},x{x}{',off' if o else ''})" for s, n, b, x, o in cnt[ym]))
        pals = V.line_palettes(d)
        for y in (lo, 92, 99, hi):
            p = pals[y]
            best = []
            for want in (GREEN, EDGE):
                e = min(range(64), key=lambda k: dist(five(p[k]), want))
                best.append(f"{e} {five(p[e])} d{dist(five(p[e]), want):.0f}")
            print(f"   line {y}: nearest green {best[0]}; edge {best[1]}; bank3 {[five(p[k]) for k in range(48, 64)][:16]}")


if __name__ == "__main__":
    main(sys.argv[1:])


def used_pens(d):
    """Every (palette bank, pen) a shown sprite pixel uses, on lines 0-211 (V9990's 16 a line, disabled ones count)."""
    win = (d.regs[25] & 0xFE) << 14 if False else 0x30000
    used = {}
    for y in range(212):
        vis, imax = [], 16
        for s in range(125):
            a = 0x3FE00 + 4 * s
            sy = (d.v(a) + 1) & 0xFF
            if ((y - sy) & 0xFF) < 16:
                if d.v(a + 3) & 0x10:
                    imax -= 1
                else:
                    vis.append(s)
                if len(vis) == imax:
                    break
        for s in vis:
            a = 0x3FE00 + 4 * s
            n, attr = d.v(a + 1), d.v(a + 3)
            row = (y - (d.v(a) + 1)) & 0xFF
            pat = win + 128 * ((n & 0xF0) + row) + 8 * (n & 0x0F)
            for k in range(8):
                b = d.v(pat + k)
                for p in (b >> 4, b & 15):
                    if p:
                        used.setdefault(((attr >> 6) & 3, p), set()).add(s)
    return used


if __name__ == "__main__" and os.environ.get("SCLR_USED"):
    for pre in sys.argv[1:]:
        u = used_pens(V.load(pre))
        for b in range(4):
            free = [p for p in range(1, 16) if (b, p) not in u]
            print(f"   {os.path.basename(pre)} bank {b}: pens used {sorted(p for (bb, p) in u if bb == b)}; free {free}")
