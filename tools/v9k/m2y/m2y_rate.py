#!/usr/bin/env python3
"""tools/v9k/m2y/m2y_rate.py (m2y, 2026-12-13): map 2's picture rate by 5 s window of two courses (tools/v9k/m2c's:
m2c_lines.txt's Y lines, a line a picture at sat_close with its tick; m2c_log.txt's T lines give each tick's emulated
time), from the round's first tick to the course's last; the ticks a second beside it.

    m2y_rate.py COURSE_A COURSE_B [--win 5]"""
import sys


def load(c):
    tt = {}
    for ln in open(f"{c}/m2c_log.txt"):
        w = ln.split()
        if w and w[0] == "T":
            tt[int(w[1])] = float(w[2])
    pics = [int(ln.split()[1]) for ln in open(f"{c}/m2c_lines.txt") if ln.startswith("Y ")]
    return tt, pics


def windows(tt, pics, win):
    t0 = tt[min(tt)]
    nw = int((tt[max(tt)] - t0) // win) + 1
    p = [0] * nw
    k = [0] * nw
    for n, t in tt.items():
        k[int((t - t0) // win)] += 1
    for n in pics:
        if n in tt:
            p[int((tt[n] - t0) // win)] += 1
    return p, k


def main():
    a, b = sys.argv[1], sys.argv[2]
    win = float(sys.argv[sys.argv.index("--win") + 1]) if "--win" in sys.argv else 5.0
    (ta, pa), (tb, pb) = load(a), load(b)
    wa, ka = windows(ta, pa, win)
    wb, kb = windows(tb, pb, win)
    print(f"A {a}: {len(pa)} pictures, {len(ta)} ticks; B {b}: {len(pb)} pictures, {len(tb)} ticks")
    print("window  A pics/s ticks/s   B pics/s ticks/s   B-A pics/s")
    for i in range(max(len(wa), len(wb))):
        x = wa[i] / win if i < len(wa) else 0
        y = wb[i] / win if i < len(wb) else 0
        print(f"{i * win:5.0f}s  {x:7.2f} {ka[i] / win if i < len(ka) else 0:7.2f}   {y:7.2f} {kb[i] / win if i < len(kb) else 0:7.2f}   {y - x:+6.2f}")


if __name__ == "__main__":
    main()
