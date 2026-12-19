#!/usr/bin/env python3
"""n4pace.py (nf4, 2026-12-19): round 5's pace by floor: ticks and pictures a second, what a picture costs, the slowest seconds.

    n4pace.py RUN [RUN ...] [--cut S]

RUN: a run with every picture's times (j4.bin, tools/v9k/jy4/j4run.tcl) and the pilot's log (r5_log.txt, tools/v9k/nf2/r5pilot.tcl): the T lines
are the ticks. A picture's cost is the time from its start to the table's being ready, interrupts included. A stretch is a floor or a flight
(his feet), in the order he comes to them; a stretch under S seconds (default 1.5) goes with the one before. "A tick" is what is left of a
stretch's time beside its pictures, a tick: the rules, the interrupts in them and the waiting, so the rules' own cost where fewer than 29
pictures a second come. Then the slowest five seconds of pictures and of ticks, and the ten dearest pictures, with their place. The windows
and the world's stops (flow, his death, any half second without a tick) are left out."""
import collections
import re
import struct
import sys
import zlib
from pathlib import Path

FEET = {992: "street", 880: "floor 880", 752: "floor 752", 624: "floor 624", 496: "top 496", 480: "roof 480"}


def ticks(run):
    """[(tick, time, x, y, state, camera x, y)] of the play"""
    out = []
    for ln in open(Path(run) / "r5_log.txt"):
        w = ln.split()
        if w and w[0] == "T" and len(w) >= 22 and w[21] == "0":
            out.append((int(w[1]), float(w[2]), int(w[5]), int(w[6]), int(w[7]), int(w[10]) + 256, int(w[11])))
    return out


def pictures(run):
    """[(number, start, end)]"""
    d, i, out = (Path(run) / "j4.bin").read_bytes(), 0, []
    while i + 26 <= len(d):
        assert d[i:i + 4] == b"J4P1"
        n, ln, a, b = struct.unpack_from("<hidd", d, i + 4)
        out.append((n, a, b))
        i += 4 + struct.calcsize("<hidd") + ln
    return out


def place(x, y):
    if y in FEET:
        return FEET[y] + (" left" if y in (752, 624) and x < 560 else " right" if y in (752, 624) else "")
    for k, (xa, ya, xb, yb) in enumerate(((592, 848, 752, 992), (272, 720, 448, 880), (272, 592, 448, 752), (592, 592, 752, 752), (800, 592, 960, 752), (1040, 464, 1216, 624)), 1):
        if xa <= x < xb and ya <= y < yb:
            return f"flight {k}"
    return "in the air"


def slowest(ev, w=5.0):
    """(count a second, its start) of the slowest w seconds with no gap over half a second"""
    best, j = None, 0
    runs, cur = [], [ev[0]]
    for a, b in zip(ev, ev[1:]):
        if b - a > 0.5:
            runs.append(cur)
            cur = []
        cur.append(b)
    runs.append(cur)
    for r in runs:
        j = 0
        for i, t in enumerate(r):
            if t + w > r[-1]:
                break
            while r[j] < t + w:
                j += 1
            if best is None or j - i < best[0]:
                best = (j - i, t)
    return (best[0] / w, best[1]) if best else (0, 0)


def main(argv):
    cut = float(argv[argv.index("--cut") + 1]) if "--cut" in argv else 1.5
    runs = [a for i, a in enumerate(argv[1:], 1) if not a.startswith("--") and argv[i - 1] != "--cut"]
    for run in runs:
        T, P = ticks(run), pictures(run)
        ground, seq = None, []
        for t in T:                                     # (in a jump: the place he left)
            p = place(t[2], t[3])
            if p == "in the air" or t[4] == 1:
                p = ground or p
            ground = p
            if not seq or seq[-1][0] != p:
                seq.append([p, t[1], t[1]])
            seq[-1][2] = t[1]
        out = []
        for s in seq:
            if out and (s[2] - s[1] < cut or out[-1][0] == s[0]):
                out[-1][2] = s[2]
            else:
                out.append(s)
        t0, t1 = T[0][1], T[-1][1]
        P = [q for q in P if t0 <= q[1] <= t1]
        print(f"{Path(run).name}: {len(T)} ticks, {len(P)} pictures")
        hold = [(a[1], b[1]) for a, b in zip(T, T[1:]) if b[1] - a[1] > 0.5]
        P = [q for q in P if not any(a <= q[1] < b - 0.1 for a, b in hold)]
        for name, a, b in out:
            tk = sum(1 for t in T if a <= t[1] < b)
            pc = [q for q in P if a <= q[1] < b]
            w = b - a - sum(min(b, d) - max(a, c) for c, d in hold if c < b and d > a)
            if w < 0.2 or not pc:
                continue
            cost = sorted((q[2] - q[1]) * 1000 for q in pc)
            print(f"  {name:16s} {a:6.1f} s + {w:5.1f}  ticks {tk / w:5.1f}/s  pictures {len(pc) / w:5.1f}/s   a tick {(w * 1000 - sum(cost)) / tk:5.1f} ms   a picture "
                  f"{sum(cost) / len(cost):5.1f} ms, half under {cost[len(cost) // 2]:5.1f}, one in twenty over {cost[len(cost) * 19 // 20]:5.1f}, the dearest {cost[-1]:5.1f}")
        for what, ev in (("pictures", [q[1] for q in P]), ("ticks", [t[1] for t in T])):
            r, at = slowest(ev)
            w = next((s[0] for s in out if s[1] <= at <= s[2]), "?")
            print(f"  the slowest five seconds of {what}: {r:.1f}/s from {at:.1f} s ({w})")
        top = sorted(P, key=lambda q: q[1] - q[2])[:10]
        print("  the dearest pictures:", ", ".join(f"{q[0]} {(q[2] - q[1]) * 1000:.1f} ms ({next((s[0] for s in out if s[1] <= q[1] <= s[2]), '?')})" for q in top))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
