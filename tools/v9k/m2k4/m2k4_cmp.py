#!/usr/bin/env python3
"""Map 2's pictures at the stretch boundaries, run beside run (m2k4, 2026-12-13).

    m2k4_cmp.py NAME=COURSE [NAME=COURSE ...]

COURSE: a m2c course folder (m2c_log.txt's T lines: n t keys x y st aim close camx camxw camy ..., k4i_pics.txt). For
each boundary of the course s = camxw + camy - 512 (= camxw + camyw - 548: 192, 512, 768, 1024, 1280), the first
tick at or past it, and the frames (1/59.94 s) of the pictures from 5 before the one that ends after that tick to 5
after; a build without the switches (m2k2's) gives each place's own cost, beside the builds with them.
"""
import bisect
import sys

FR = 1 / 59.94
BOUNDS = [192, 512, 768, 1024, 1280]


def course(d):
    ticks = []
    for line in open(f"{d}/m2c_log.txt"):
        p = line.split()
        if p and p[0] == "T":
            try:
                ticks.append((float(p[2]), int(p[10]) + int(p[11]) - 512))
            except (ValueError, IndexError):
                pass
    pics = [float(line.split()[0]) for line in open(f"{d}/k4i_pics.txt") if line.strip()]
    return ticks, pics


def main():
    runs = [a.split("=", 1) for a in sys.argv[1:]]
    data = {n: course(d) for n, d in runs}
    for b in BOUNDS:
        print(f"s {b}:")
        for n, _ in runs:
            ticks, pics = data[n]
            t = next((t for t, s in ticks if s >= b), None)
            if t is None:
                print(f"  {n:>8}: not reached")
                continue
            i = bisect.bisect_right(pics, t)
            row = [f"{(pics[j] - pics[j - 1]) / FR:.1f}" + ("*" if j == i else "")
                   for j in range(i - 5, i + 6) if 1 <= j < len(pics)]
            win = [(pics[j] - pics[j - 1]) / FR for j in range(i - 5, i + 6) if 1 <= j < len(pics)]
            print(f"  {n:>8}: tick at {t:.3f} s; frames {' '.join(row)}; the 11 pictures' sum {sum(win):.1f}")


if __name__ == "__main__":
    main()
