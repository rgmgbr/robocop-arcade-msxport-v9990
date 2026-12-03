#!/usr/bin/env python3
"""TM3A (2026-12-03): the OPL4's writes in a time window of a run (tools/v9k/tm3a/tm3a_io.tcl's io.txt), by port, with the
number of status reads (C4h) made since the previous write (0, 1, 2, 3 or more), and the gaps between FM address writes.

    oplpoll.py IO.TXT T0 T1
"""
import collections
import sys

OPL = (0xC4, 0xC5, 0xC6, 0xC7, 0x7E, 0x7F)


def run(path, t0, t1):
    pend, last = 0, None
    byport = collections.defaultdict(collections.Counter)
    gaps = collections.Counter()
    for ln in open(path):
        p = ln.split()
        if len(p) < 11 or p[0] != "A":
            continue
        t = float(p[1])
        if t < t0 or t >= t1:
            continue
        port, d, n = int(p[5]), p[4], int(p[3])
        if port not in OPL:
            continue
        if d == "r" and port == 0xC4:
            pend += n
            continue
        if d == "w":
            byport[port][min(pend, 3)] += 1
            byport[port][0] += n - 1
            if port in (0xC4, 0xC6):
                if last is not None:
                    g = (t - last) * 1e6
                    gaps["<10us" if g < 10 else "10-50us" if g < 50 else "50-500us" if g < 500 else ">500us"] += 1
                last = t
            pend = 0
    return byport, gaps


if __name__ == "__main__":
    bp, g = run(sys.argv[1], float(sys.argv[2]), float(sys.argv[3]))
    print({f"{k:02X}h": dict(sorted(v.items())) for k, v in sorted(bp.items())}, "FM address gaps:", dict(g))
