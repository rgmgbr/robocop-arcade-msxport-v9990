#!/usr/bin/env python3
"""tools/v9k/m2van/m2van_ps.py (m2van, 2026-12-17): the van's passengers (records 70-77) made, against MAME m2n and a
base run, with S (the van stopped) and C (STAGE CLEAR) from each run's COURSE.ana.txt (tools/v9k/m2c/m2c_ana.py).

    m2van_ps.py BASE_RUN AFTER_RUN COURSE [COURSE ...]

Prints per course: S and C (MAME, base, after) and per passenger its tick after S in MAME (S + 40 + 33 n), base and
after, and the after run's lag behind MAME's and behind base's (ticks)."""
import os
import re
import sys


def ana(path):
    ev, made = {}, {}
    for ln in open(path):
        m = re.match(r"^\| (T|D|S|C) \| (\S+) \| (\S+) \|", ln)
        if m:
            ev[m.group(1)] = (m.group(2), m.group(3))
        m = re.match(r"^\| (7[0-7]) \| \$\w+ \| (\d+) \| \S+ \| (\d+) \|", ln)
        if m:
            made[int(m.group(1))] = (int(m.group(2)), int(m.group(3)))
    return ev, made


def main():
    base, after = sys.argv[1], sys.argv[2]
    for k in sys.argv[3:]:
        eb, mb = ana(os.path.join(base, k + ".ana.txt"))
        ea, ma = ana(os.path.join(after, k + ".ana.txt"))
        sm, sb, sa = int(eb["S"][0]), int(eb["S"][1]), int(ea["S"][1])
        cm, cb, ca = int(eb["C"][0]), int(eb["C"][1]), int(ea["C"][1])
        print(f"== {k}: S MAME {sm} base {sb} after {sa}; C MAME {cm} (S+{cm - sm}) base {cb} (S+{cb - sb}) after {ca} "
              f"(S+{ca - sa}): after's C {ca - sa - (cm - sm):+d} on MAME's, {ca - sa - (cb - sb):+d} on base's")
        print("   rec  MAME  base  after (ticks after S)  after-MAME  after-base")
        for r in range(70, 78):
            m = mb[r][0] - sm
            b = mb[r][1] - sb
            a = ma[r][1] - sa
            print(f"   {r}   {m:4d}  {b:4d}  {a:4d}                  {a - m:+5d}      {a - b:+5d}")


if __name__ == "__main__":
    main()
