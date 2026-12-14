#!/usr/bin/env python3
"""tools/v9k/m2tg/g2p_why.py G2P [--every N] (m2tg, 2026-12-14): tools/v9k/m2tg/g2_probe.tcl's refusals, each with its
worst line's count by contributor (the head's room, the last picture's counts, its characters out, the live characters'
rooms now, the van's, the ones about to come), one line a queue and type every N ticks (default 30), and the totals:
how often each contributor was on a refused line and its mean there."""
import re
import sys
from collections import defaultdict

RX = re.compile(r"R (\d+) q (\d+) type (\w+) top (\d+) n (\d+) most (\d+) at (\d+) ry (\d+) camyw (\d+) \| (.*)")


def at_line(runs, line):
    v = 0
    for r in runs.split(","):
        if r:
            a, c = r.split(":")
            lo, hi = map(int, a.split("-"))
            if lo <= line <= hi:
                v = int(c)
    return v


def main():
    path = sys.argv[1]
    every = int(sys.argv[sys.argv.index("--every") + 1]) if "--every" in sys.argv else 30
    seen = set()
    tot = defaultdict(list)
    n = 0
    for line in open(path):
        m = RX.match(line)
        if not m:
            continue
        t, q, ty, _top, _n, most, at, ry, cam = m.group(1, 2, 3, 4, 5, 6, 7, 8, 9)
        at = int(at)
        parts = []
        for p in m.group(10).split(" | "):
            nm, _, runs = p.partition(" ")
            v = at_line(runs, at)
            if v and nm != "-":
                parts.append((nm, v))
                tot[nm].append(v)
        n += 1
        key = (q, ty, int(t) // every)
        if key not in seen:
            seen.add(key)
            print(f"t{t} q{q} ${ty} most {most} on window line {at} (world {at + int(cam)}; RoboCop's y {ry}): "
                  + " ".join(f"{a}={b:+d}" for a, b in parts))
    print(f"{n} refusals; on their worst lines: " + ", ".join(
        f"{k} {len(v)}x mean {sum(v) / len(v):+.1f}" for k, v in sorted(tot.items())))


if __name__ == "__main__":
    main()
