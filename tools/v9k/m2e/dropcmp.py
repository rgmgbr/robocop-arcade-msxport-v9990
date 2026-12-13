#!/usr/bin/env python3
"""tools/v9k/m2e/dropcmp.py (m2e, 2026-12-13): the vertical camera on map 2's drops, the port against MAME.

Usage: dropcmp.py PORT_LOG MAME_TRACE [T0 T1]
PORT_LOG: tools/v9k/m2c/m2c_pilot.tcl's m2c_log.txt ("T n time keys rx ry r_state r_aim close cam_x camxw cam_y ... cyn"),
MAME_TRACE: build/v9k/mame2/m2n/trace.txt ("T tick ... | cam x y ... | R x y ...").
Prints, for the ticks where either camera's y moves, the port's and MAME's (ry, cam_y, ay = cam_y + 256 - ry), and a
verdict: the ticks where cam_y differs, and where it differs at the same RoboCop y (the camera's own rule)."""
import re
import sys


def port(p):
    d = {}
    for ln in open(p):
        f = ln.split()
        if len(f) > 12 and f[0] == "T":
            d[int(f[1])] = (int(f[4]), int(f[5]), int(f[9]), int(f[11]), int(f[-3]) if len(f) > 24 else 0)
    return d


def mame(p):
    d = {}
    for ln in open(p):
        m = re.match(r"T (\d+) .*\| cam (\d+) (\d+) .*\| R (\d+) (\d+)", ln)
        if m:
            t, cx, cy, rx, ry = map(int, m.groups())
            d[t] = (rx, ry, cx, cy)
    return d


def main(a):
    P, M = port(a[1]), mame(a[2])
    t0, t1 = (int(a[3]), int(a[4])) if len(a) > 4 else (0, max(P))
    diff = same_r = moved = 0
    first = {}
    for t in range(t0, t1 + 1):
        if t not in P or t not in M:
            continue
        prx, pry, pcx, pcy, cyn = P[t]
        mrx, mry, mcx, mcy = M[t]
        for k, v in (("port", pcy), ("mame", mcy)):
            if v != 256 and k not in first:
                first[k] = t
        if pcy != mcy:
            diff += 1
            if pry == mry:
                same_r += 1
        if (pcy != 256 or mcy != 256) and moved < 400 and (t % 5 == 0 or pcy != mcy and pry == mry):
            print(f"t {t}: port ry {pry} cam_y {pcy} ay {pcy + 256 - pry} | mame ry {mry} cam_y {mcy} ay {mcy + 256 - mry}"
                  f"{' cyn ' + str(cyn) if cyn else ''}")
            moved += 1
    print(f"dropcmp: ticks {t0}-{t1}: cam_y differs on {diff}, of them {same_r} at the same RoboCop y; "
          f"cam_y leaves 256 at port {first.get('port')} mame {first.get('mame')}")


if __name__ == "__main__":
    main(sys.argv)
