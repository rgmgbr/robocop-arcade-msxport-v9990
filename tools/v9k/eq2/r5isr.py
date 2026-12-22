#!/usr/bin/env python3
"""r5isr.py (eq2r, 2026-12-22): what the interrupts take of round 5's play, from the runs of tools/v9k/eq2/r5isr.tcl.

    r5isr.py RUN [RUN ...] [--ticks 780:920,140:300]      RUN: a folder with isr.txt and r5_log.txt (OUT/NAME/h04); the first one is what the others are held against

For each stretch of ticks: the interrupts a frame and their time a frame in ms, by what had asked for them (the blank before the line where both flags stand). An interrupt that came within another one is counted on its own and
its time is taken off the outer one's. The times go from the entry to the program's next instruction, so that the interrupt's own acceptance (some 2 us) is not in them."""
import argparse
import collections
import sys
from pathlib import Path

KIND = ((2, "V9958 blank"), (1, "V9958 line"), (4, "V9990 blank"), (8, "V9990 line"), (16, "V9990 command"))


def kind(k):
    return next((n for b, n in KIND if k & b), "gone")


def load(run):
    t = {int(f[1]): float(f[2]) for f in (l.split() for l in open(run / "r5_log.txt") if l.startswith("T "))}
    rows = [l.split() for l in open(run / "isr.txt") if not l.startswith("#")]
    return t, sorted((float(f[0]), float(f[1]), int(f[2])) for f in rows if len(f) == 4)


def stretch(rows, t0, t1):
    """kind -> the own times (s) of the interrupts that came from t0 on and before t1"""
    q = [r for r in rows if t0 <= r[0] < t1]
    own, stack = [e - s for s, e, _ in q], []
    for i, (s, e, _) in enumerate(q):
        while stack and q[stack[-1]][1] <= s:
            stack.pop()
        if stack:
            own[stack[-1]] -= e - s
        stack.append(i)
    out = collections.defaultdict(list)
    for (_, _, k), o in zip(q, own):
        out[kind(k)].append(o)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("runs", nargs="+", type=Path)
    ap.add_argument("--ticks", default="780:920,140:300")
    a = ap.parse_args()
    data = [(r, *load(r)) for r in a.runs]
    for s in a.ticks.split(","):
        lo, hi = map(int, s.split(":"))
        base = None
        for run, t, rows in data:
            if lo not in t or hi not in t:
                print(f"{run}: ticks {s} not reached")
                continue
            fr = (t[hi] - t[lo]) * 59.94
            by = stretch(rows, t[lo], t[hi])
            ms = {k: sum(v) / fr * 1000 for k, v in by.items()}
            tot = sum(ms.values())
            base = base or (ms, tot)
            print(f"{run}: ticks {lo}-{hi}, {fr:.0f} frames: {tot:.2f} ms a frame ({tot - base[1]:+.2f}), {sum(map(len, by.values())) / fr:.2f} interrupts a frame")
            for k in sorted(by, key=lambda k: -ms[k]):
                v = sorted(by[k])
                print(f"    {k:13s} {len(v) / fr:5.2f} a frame x {sum(v) / len(v) * 1e6:4.0f} us = {ms[k]:.2f} ms ({ms[k] - base[0].get(k, 0):+.2f}); half under {v[len(v) // 2] * 1e6:.0f} us,"
                      f" nine in ten under {v[len(v) * 9 // 10] * 1e6:.0f}, the longest {v[-1] * 1e6:.0f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
