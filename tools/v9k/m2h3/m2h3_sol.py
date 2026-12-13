#!/usr/bin/env python3
"""m2h3's solids against MAME (m2h3, 2026-12-13): when each crate, drum or bar breaks, port and MAME, by tick.

    m2h3_sol.py COURSE MAME_TRACE

COURSE: a course folder with tools/v9k/m2h3/m2h3_obs.tcl's m2h3_obs.txt (C lines: an object's state; its st going from
non-zero to 0 is its break); MAME_TRACE: tools/mamewalk.lua's trace.txt (C field: a solid's slot at (x, y) whose type
changes or that goes). Prints by place: MAME's break tick, the port's, and the difference.
"""
import sys


def port(path):
    st = {}
    out = {}
    for ln in open(path):
        f = ln.split()
        if f[0] != "C":
            continue
        n, i = int(f[1]), int(f[2])
        d = dict(zip(f[3::2], f[4::2]))
        key = (int(d["x"]), int(d["y"]))
        s = int(d["st"])
        kind = int(d["kind"])
        if kind in (0, 2) and i in st and st[i][1] and s == 0 and key not in out:
            out[key] = (n, d["type"])
        st[i] = (key, s)
    return out


def mame(path):
    last = {}
    out = {}
    for ln in open(path):
        if not ln.startswith("T "):
            continue
        parts = ln.rstrip("\n").split(" | ")
        t = int(parts[0].split()[1])
        c = ""
        for p in parts[1:]:
            if p.startswith("C"):
                c = p[1:].strip()
        cur = {}
        for o in c.split(";"):
            f = o.split()
            if len(f) >= 5:
                cur[int(f[0])] = (f[2], int(f[3]), int(f[4]))
        for s, (ty, x, y) in last.items():
            if int(ty, 16) >= 6 and (s not in cur or cur[s][0] != ty) and (x, y) not in out:
                out[(x, y)] = (t, ty)
        last = cur
    return out


def main():
    p = port(sys.argv[1] + "/m2h3_obs.txt")
    m = mame(sys.argv[2])
    keys = sorted(set(p) | set(m), key=lambda k: (m.get(k, p.get(k))[0]))
    print("place        MAME (type)   port (type)   port-MAME")
    for k in keys:
        a = m.get(k)
        b = p.get(k)
        d = (b[0] - a[0]) if a and b else ""
        print("%-12s %-13s %-13s %s" % ("%d,%d" % k, "%d (%s)" % a if a else "-", "%d (%s)" % b if b else "-", d))


main()
