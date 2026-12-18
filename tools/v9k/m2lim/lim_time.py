#!/usr/bin/env python3
"""tools/v9k/m2lim/lim_time.py (m2lim, 2026-12-18): the bullet rule's time on a course (tools/v9k/m2lim/lim_time.tcl's R
lines in lim_probe.txt) by stretch of ticks, and the course's tick lengths (m2c_log.txt's T lines: tick, time) beside a
reference course's (main's, the same pilot).

    lim_time.py COURSE [REFCOURSE] [--stretch A-B ...]"""
import argparse
import os
import statistics


def rlines(course):
    r = {}
    for ln in open(os.path.join(course, "lim_probe.txt")):
        f = ln.split()
        if f and f[0] == "R":
            r[int(f[1])] = (float(f[2]), int(f[3]))
    return r


def gaps(course):
    t = {}
    for ln in open(os.path.join(course, "m2c_log.txt")):
        f = ln.split()
        if f and f[0] == "T":
            t[int(f[1])] = float(f[2])
    return {k: (t[k] - t[k - 1]) * 1000 for k in t if k - 1 in t}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("course")
    ap.add_argument("ref", nargs="?")
    ap.add_argument("--stretch", nargs="*", default=["1-1100", "1100-2600", "2600-3000", "3000-3500", "3500-3900"])
    a = ap.parse_args()
    r = rlines(a.course)
    g = gaps(a.course)
    gr = gaps(a.ref) if a.ref else {}
    print("%s: %d ticks timed; over 17 ms %d, over 34 ms %d" % (a.course, len(r), sum(1 for v in r.values() if v[0] > 17000),
                                                            sum(1 for v in r.values() if v[0] > 34000)))
    for s in a.stretch:
        lo, hi = [int(x) for x in s.split("-")]
        v = sorted(x for k, (x, n) in r.items() if lo <= k < hi)
        n = [n for k, (x, n) in r.items() if lo <= k < hi]
        if not v:
            print("%s: none" % s)
            continue
        line = "%s: the rule mean %.0f us, p95 %.0f, max %.0f; tests a tick mean %.2f, max %d" % (
            s, statistics.mean(v), v[max(0, int(0.95 * len(v)) - 1)], v[-1], statistics.mean(n), max(n))
        gl = [x for k, x in g.items() if lo <= k < hi]
        if gl:
            line += "; ticks over 60 ms %d" % sum(1 for x in gl if x > 60)
        if gr:
            line += " (reference %d)" % sum(1 for k, x in gr.items() if lo <= k < hi and x > 60)
        print(line)
    top = sorted(r.items(), key=lambda kv: -kv[1][0])[:8]
    print("longest: " + ", ".join("%d %.0f us (%d tests)" % (k, x, n) for k, (x, n) in top))


if __name__ == "__main__":
    main()
