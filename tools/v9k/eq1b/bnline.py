#!/usr/bin/env python3
"""The shooting range's palette on the V9990's lines (eq1b, 2026-12-21): reads tools/v9k/eq1b/bnline.tcl's OUT/bnline.txt.

    bnline.py OUT...            a report of each run
    bnline.py --check OUT...    pass or fail (exit 1): no palette byte in the drawn border or on a line being drawn, in any frame of the round

The frame (Yamaha's manual, p. 102-103; docs/V9990_PLAN.md TM2A), in display lines: 0-211 the picture, 212-225 the bottom border (drawn), 226-247
the true vertical blank, 248-261 the top border (drawn). The chip shows a palette byte as a dot where the beam is, in the picture as a player's
photo showed; VR (P#5) is 1 over both borders too, so it does not tell them from the blank.
"""
import sys
from collections import Counter
from pathlib import Path

LO, HI = 226, 247


def load(d):
    v, li, ds, st = [], Counter(), [], None
    for ln in (Path(d) / "bnline.txt").read_text().splitlines():
        p = ln.split()
        if p[0] == "V":
            v.append((int(p[1]), float(p[2]) + 212, float(p[3]) + 212, int(p[4]), float(p[5]) + 212, float(p[6]) + 212 if float(p[6]) >= 0 else None))
        elif p[0] == "L":
            li[int(p[1]), int(p[2])] += int(p[3])
        elif p[0] == "D":
            ds.append(ln[2:])
        elif p[0] == "S":
            st = int(p[1], 16), int(p[2], 16)
    return v, li, ds, st


def report(d):
    v, li, ds, st = load(d)
    w = [q for q in v if q[3]]
    early = [q for q in w if q[1] < LO]
    late = [q for q in w if q[2] >= HI + 1]
    drawn = sum(n for (_, hr), n in li.items() if not hr)
    print(f"{d}: {len(v)} frames, {len(w)} with a palette in the frame's blank")
    if w:
        print(f"  first byte: display line {min(q[1] for q in w):.1f} to {max(q[1] for q in w):.1f}; last byte: {min(q[2] for q in w):.1f} to {max(q[2] for q in w):.1f}")
        print(f"  frames whose palette begins in the drawn bottom border (before line {LO}): {len(early)} ({100 * len(early) / len(w):.1f} %)"
              + (f", from line {min(q[1] for q in early):.1f} on" if early else ""))
        print(f"  frames whose palette ends in the drawn top border (after line {HI}): {len(late)}")
        print(f"  bytes a frame: {dict(sorted(Counter(q[3] for q in w).items()))}")
    print(f"  VI served at line {min(q[4] for q in v):.2f} to {max(q[4] for q in v):.2f}", end="")
    h = [q[5] for q in v if q[5] is not None]
    print(f"; line 227's interrupt at {min(h):.2f} to {max(h):.2f} ({len(h)} frames)" if h else "; no line interrupt for the palette")
    print(f"  amid the picture: {sum(li.values())} bytes, {drawn} while a line is drawn; their lines: {ranges(li)}")
    for x in ds:
        print("  display", x)
    if st:
        print(f"  the stack: {st[0]:04X} at the range's start, {st[1]:04X} at the deepest ({st[0] - st[1]} bytes below; its room begins at CE52)")
    return bool(early or late or drawn or not w)


def ranges(li):
    ls = sorted({ln for ln, _ in li})
    out, a = [], None
    for i, x in enumerate(ls):
        if a is None:
            a = x
        if i + 1 == len(ls) or ls[i + 1] != x + 1:
            out.append(f"{a}-{x}")
            a = None
    return ", ".join(out)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    a = sys.argv[1:]
    bad = [d for d in a if d != "--check" and report(d)]
    if "--check" in a:
        print(f"{len(bad)} runs with a palette byte where the chip draws: " + (", ".join(bad) if bad else "none"))
        raise SystemExit(1 if bad else 0)
