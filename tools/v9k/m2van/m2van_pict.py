#!/usr/bin/env python3
"""tools/v9k/m2van/m2van_pict.py (m2van, 2026-12-17): for each tick, the first ticks at or after it whose picture
closed (a run's m2c_log.txt T times against its k4i_pics.txt picture times), so that tools/v9k/m2pf3/lane_pic.tcl's
::m2k5_spk_t asks only for ticks that close a picture (a tick of two in a row closes none).

    m2van_pict.py RUN_COURSE_DIR TICK [TICK ...]"""
import bisect
import os
import sys


def main():
    d = sys.argv[1]
    tt = []
    for ln in open(os.path.join(d, "m2c_log.txt")):
        if ln.startswith("T "):
            f = ln.split()
            tt.append((float(f[2]), int(f[1])))
    tt.sort()
    times = [a for a, _ in tt]
    pics = set()
    for ln in open(os.path.join(d, "k4i_pics.txt")):
        f = ln.split()
        if len(f) >= 2:
            i = bisect.bisect_right(times, float(f[0])) - 1
            if i >= 0:
                pics.add(tt[i][1])
    ps = sorted(pics)
    for a in sys.argv[2:]:
        j = bisect.bisect_left(ps, int(a))
        print(a, ps[j:j + 4])


if __name__ == "__main__":
    main()
