#!/usr/bin/env python3
"""m2fin: lim_parts.tcl's Q lines (microseconds a tick by part, summed over the tick's tests) with lim_time.tcl's R lines
(the rule's time, its tests): each part's mean a test, the pairs' mean each, over a course's ticks with tests."""
import sys
seg = "pre room pth1 snc r2a glines shs bkr quick pairs final".split()
for c in sys.argv[1:]:
    q = {}; r = {}
    for ln in open(c + "/lim_probe.txt"):
        f = ln.split()
        if f and f[0] == "Q":
            q[int(f[1])] = [float(x) for x in f[2:2 + len(seg)]] + [int(f[2 + len(seg)])]
        elif f and f[0] == "R":
            r[int(f[1])] = (float(f[2]), int(f[3]))
    tests = sum(v[1] for v in r.values()); tot = sum(v[0] for v in r.values())
    sums = [sum(v[i] for v in q.values()) for i in range(len(seg))]
    pairs = sum(v[-1] for v in q.values())
    print("%s: %d tests, %.2f ms a test; " % (c, tests, tot / max(tests, 1) / 1000) +
          ", ".join("%s %.2f" % (s, x / max(tests, 1) / 1000) for s, x in zip(seg, sums)) +
          "; pairs %d (%.2f ms each)" % (pairs, sums[seg.index("pairs")] / max(pairs, 1) / 1000))
