#!/usr/bin/env python3
"""m2h3's MAME trace reader (m2h3, 2026-12-13): one object type's fields by tick from a tools/mamewalk.lua trace.txt.

    mtrace.py TRACE TYPE T0 T1 [solids]

Prints "tick slot type var x y act timer frame pal energy face dying hit drawn list st gun b23 flash air vx vy" for each
object of TYPE (hex; 'all' for every one) in ticks T0-T1, with RoboCop's x y st and energy; 'solids' adds the C field.
"""
import sys


def ticks(path):
    for ln in open(path):
        if not ln.startswith("T "):
            continue
        parts = ln.rstrip("\n").split(" | ")
        h = parts[0].split()
        t = int(h[1])
        sec = {p.split(" ", 1)[0]: (p.split(" ", 1)[1] if " " in p else "") for p in parts[1:]}
        yield t, sec


def main():
    path, ty, t0, t1 = sys.argv[1], sys.argv[2].lower(), int(sys.argv[3]), int(sys.argv[4])
    sol = len(sys.argv) > 5 and sys.argv[5] == "solids"
    for t, sec in ticks(path):
        if t < t0:
            continue
        if t > t1:
            break
        r = sec.get("R", "").split()
        out = []
        for o in sec.get("O", "").split(";"):
            f = o.split()
            if len(f) > 2 and (ty == "all" or f[1] == ty):
                out.append(" ".join(f))
        line = "%d R %s | %s" % (t, " ".join(r[0:2] + r[3:4] + r[9:10] + r[11:12]), " ; ".join(out))
        if sol:
            line += " | C " + sec.get("C", "")
        print(line)


main()
