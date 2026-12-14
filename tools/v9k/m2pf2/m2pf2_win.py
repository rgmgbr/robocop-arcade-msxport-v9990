#!/usr/bin/env python3
"""tools/v9k/m2pf2/m2pf2_win.py (m2pf2, 2026-12-13): a map 2 course's windows for tools/v9k/m2pf/m2pf_prof.py --win.

    m2pf2_win.py COURSE [--what all|van|auto]

COURSE: a tools/v9k/m2c/m2c_pilot.tcl course folder (m2c_log.txt's B, T and F lines). Prints the emulated-time pairs:
  van:  T (ED_PH 1's first tick) to the van's arrival (ED_PH 2's first tick); the fight's first 5 s (von 1's first
        tick); the passengers' second 5 s (von 3's first tick + 5 s), as m2pf's tables/van_*.txt;
  auto: the round's start (the B line) and the clear (the F line's tick), for --auto5."""
import sys


def spans(course):
    ticks, t_clear, t0 = {}, None, None
    for ln in open(f"{course}/m2c_log.txt"):
        w = ln.split()
        if not w:
            continue
        if w[0] == "B" and t0 is None and len(w) > 2 and w[1] == "t":
            t0 = float(w[2])
        elif w[0] == "T" and len(w) >= 20:
            ticks[int(w[1])] = (float(w[2]), int(w[12]), int(w[16]))
        elif w[0] == "F" and t_clear is None:
            t_clear = int(w[1])
    first = {}
    for n in sorted(ticks):
        t, edph, von = ticks[n]
        first.setdefault(("e", edph), t)
        if edph:
            first.setdefault(("v", von), t)
    tc = ticks[t_clear][0] if t_clear in ticks else max(t for t, _, _ in ticks.values())
    return t0, tc, first


if __name__ == "__main__":
    c = sys.argv[1]
    what = sys.argv[3] if len(sys.argv) > 3 else "van"
    t0, tc, f = spans(c)
    if what == "auto":
        print(f"{t0:.4f} {tc:.4f}")
    else:
        a, b, v1, v3 = f[("e", 1)], f[("e", 2)], f[("v", 1)], f[("v", 3)]
        print(f"{a:.4f} {b:.4f} {v1:.4f} {v1 + 5:.4f} {v3 + 5:.4f} {v3 + 10:.4f}")
