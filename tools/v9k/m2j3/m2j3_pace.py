#!/usr/bin/env python3
"""tools/v9k/m2j3/m2j3_pace.py (m2j3, 2026-12-13): map 2's van arena, pictures a second by 5 s window.

    m2j3_pace.py COURSE [COURSE ...]

COURSE: a course folder of tools/v9k/m2c/m2c_pilot.tcl (k4i_pics.txt "t tick ..." at each picture's sat_close;
m2c_log.txt "T n t ... edph(12) ... von(16)" a line a tick). The van's phases by von as tools/v9k/m2j2/m2j2_rate.py
(1 the fight, 2 the van moving, D to S, 3 stopped, the passengers to FL_CLEAR); each phase cut into 5 s windows of
emulated time from its first tick (the last one shorter), each with its pictures and pictures a second."""
import sys


def run(course):
    ticks, t_clear = {}, None
    for ln in open(f"{course}/m2c_log.txt"):
        w = ln.split()
        if w and w[0] == "T" and len(w) >= 20:
            ticks[int(w[1])] = (float(w[2]), int(w[12]), int(w[16]))
        elif w and w[0] == "F" and t_clear is None:
            t_clear = int(w[1])
    pics = [float(ln.split()[0]) for ln in open(f"{course}/k4i_pics.txt") if ln[:1].isdigit()]
    names = {1: "fight", 2: "van moving", 3: "passengers"}
    span = {}
    for n in sorted(ticks):
        t, edph, von = ticks[n]
        if (t_clear is not None and n > t_clear) or edph == 0 or von not in names:
            continue
        s = span.setdefault(von, [t, t])
        s[1] = t
    print(course)
    for von in (1, 2, 3):
        if von not in span:
            continue
        t0, t1 = span[von]
        a = t0
        while a < t1:
            b = min(a + 5.0, t1)
            k = sum(1 for p in pics if a <= p < b)
            print(f"  {names[von]:10s} {a:8.2f}-{b:8.2f} s  {k:4d} pictures  {k / (b - a) if b > a else 0:6.2f}/s")
            a = b


for c in sys.argv[1:]:
    run(c)
