#!/usr/bin/env python3
"""tools/v9k/m2h/m2h_down.py (m2h, 2026-12-13): map 2's way down, RoboCop's own timing, the port against MAME.

Usage: m2h_down.py PORT_LOG MAME_TRACE [T1]
PORT_LOG: tools/v9k/m2c/m2c_pilot.tcl's m2c_log.txt ("T n time keys rx ry r_state ... cam_x camxw cam_y ...");
MAME_TRACE: build/v9k/mame2/m2n's trace.txt ("T tick ... k KEYS ... | cam x y ... | R x y st S ...").
Prints, up to tick T1 (default 600):
- the walking step: RoboCop's x step a tick while he walks (state 0, a right or left key held), each side's counts;
- where the x gap (port - MAME) changes, with both sides' keys there: the pilot's (the keys differ) or the logic's;
- the drop: the first tick RoboCop's y leaves 480 and cam_y leaves 256 on each side, his x there, and his y from the
  drop's start tick by tick (the fall's curve), each side's.
"""
import re
import sys
from collections import Counter


def port(p):
    d = {}
    for ln in open(p):
        f = ln.split()
        if len(f) > 12 and f[0] == "T":
            d[int(f[1])] = (f[3], int(f[4]), int(f[5]), int(f[6]), int(f[11]))
    return d


def mame(p):
    d = {}
    for ln in open(p):
        m = re.match(r"T (\d+) .* k (\S+) .*\| cam (\d+) (\d+) .*\| R (\d+) (\d+) st (\d+)", ln)
        if m:
            t, k, cx, cy, rx, ry, st = m.groups()
            d[int(t)] = (k, int(rx), int(ry), int(st), int(cy))
    return d


def steps(d, t1):
    c = Counter()
    for t in range(1, t1):
        if t in d and t - 1 in d and d[t - 1][3] == 0 and d[t][3] == 0 and ("R" in d[t - 1][0] or "L" in d[t - 1][0]):
            c[d[t][1] - d[t - 1][1]] += 1
    return dict(sorted(c.items()))


def first(d, t1, f):
    for t in range(0, t1):
        if t in d and f(d[t]):
            return t
    return None


def main(argv):
    p, m = port(argv[1]), mame(argv[2])
    t1 = int(argv[3]) if len(argv) > 3 else 600
    global T0
    T0 = int(argv[4]) if len(argv) > 4 else t1
    print("walking x steps a tick (state 0, R or L held): port", steps(p, t1), "MAME", steps(m, t1))
    print("x gap (port - MAME) changes: tick gap | port keys x | MAME keys x")
    last, n = None, 0
    for t in range(0, t1):
        if t in p and t in m:
            g = p[t][1] - m[t][1]
            if g != last:
                n += 1
                if n <= 40 or t >= T0:
                    print("  %4d %+4d | %-4s %4d | %-4s %4d" % (t, g, p[t][0], p[t][1], m[t][0], m[t][1]))
                last = g
    print("  (%d changes)" % n)
    for name, d in (("port", p), ("MAME", m)):
        ty = first(d, t1, lambda v: v[2] > 480)
        tc = first(d, t1, lambda v: v[4] != 256)
        if ty is None:
            print(name, "never leaves y 480 before", t1)
            continue
        curve = [d[t][2] - d[ty - 1][2] for t in range(ty, min(ty + 24, t1)) if t in d]
        print("%s: y leaves 480 at tick %d (x %d, keys %s), cam_y leaves 256 at %s; y from the drop's start: %s" % (
            name, ty, d[ty][1], d[ty - 1][0], tc, " ".join(map(str, curve))))


if __name__ == "__main__":
    sys.exit(main(sys.argv))
