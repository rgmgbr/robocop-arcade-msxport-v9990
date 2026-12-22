#!/usr/bin/env python3
"""r5gone.py (eq2r, 2026-12-22): who is alive in one game and not in the other, over a whole walk of round 5.

    python3 -I tools/v9k/eq2/r5gone.py RUN:WALK... [--ticks N] [--kinds 01,09]

RUN: a course of tools/v9k/eq2/r5look.tcl by WALK's keys (r5_log.txt); WALK: MAME's trace of it. For every kind of thing (the men $01, the chainsaw man $09, ...)
it counts the living ones a tick in both games (the port's line n = the arcade's tick n) and tells each span of N ticks or more (30: a second) in which the
numbers differ, with the one who makes the difference where the span begins: his place, the camera, how he went (shot, or out of the list), and what the other
game's one does from there. A man who dies a tick later, or stands three dots off, makes no span."""
import argparse
import re
from pathlib import Path

WORK = Path.home() / "msxports-work/v9k"
RUNS = WORK / "eq2r_runs"


def arcade(walk):
    """tick: (camera, {slot: (kind, x, y)}) of the living things"""
    path = next(r / walk / "trace.txt" for r in (RUNS / "mame", WORK / "nf1_runs/mame") if (r / walk / "trace.txt").exists())
    out = {}
    for ln in open(path):
        if not ln.startswith("T "):
            continue
        o, c = re.search(r"\| O ([^|]*)", ln), re.search(r"cam (\d+) (\d+)", ln)
        d = {}
        for x in (o[1].split(";") if o else []):
            f = x.split()
            if len(f) > 6:
                d[int(f[0])] = (int(f[1], 16), int(f[3]), int(f[4]))
        out[int(ln.split()[1])] = ((int(c[1]), int(c[2])), d)
    return out


def port(run):
    """tick: {slot: (kind, x, y)}"""
    out = {}
    for ln in open(run / "r5_log.txt", errors="ignore"):
        f = ln.split()
        if len(f) > 2 and f[0] == "T":
            out.setdefault(int(f[1]), {})
        elif len(f) > 7 and f[0] == "O":
            try:
                out.setdefault(int(f[1]), {})[f[2]] = (int(f[3]), int(f[5]), int(f[6]))
            except ValueError:
                pass
    return out


def lone(mine, other):
    """those of `mine` with nobody of `other` near, the nearest pairs first"""
    left, free = dict(mine), dict(other)
    pairs = sorted((abs(a[1] - b[1]) + abs(a[2] - b[2]), i, j) for i, a in mine.items() for j, b in other.items())
    for _, i, j in pairs:
        if i in left and j in free:
            del left[i], free[j]
    return left


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--ticks", type=int, default=30)
    ap.add_argument("--kinds", default="01,09")
    a = ap.parse_args()
    kinds = [int(k, 16) for k in a.kinds.split(",")]
    total = 0
    for item in a.runs:
        run, walk = item.split(":")
        arc, msx = arcade(walk), port(RUNS / run)
        ticks = [t for t in sorted(arc) if t in msx]
        for kind in kinds:
            spans, start = [], None
            for t in ticks:
                one = {s: v for s, v in arc[t][1].items() if v[0] == kind}
                two = {s: v for s, v in msx[t].items() if v[0] == kind}
                d = len(two) - len(one)
                if d and (start is None or start[1] != d):
                    if start and t - start[0] >= a.ticks:
                        spans.append((*start, t))
                    start = (t, d, lone(two, one) if d > 0 else lone(one, two))
                elif not d and start:
                    if t - start[0] >= a.ticks:
                        spans.append((*start, t))
                    start = None
            if start and ticks and ticks[-1] - start[0] >= a.ticks:
                spans.append((*start, ticks[-1]))
            total += len(spans)
            print(f"{item} ${kind:02X}: {len(spans)} spans of {a.ticks} ticks or more, {sum(s[3] - s[0] for s in spans)} of {len(ticks)} ticks")
            for t, d, who, end in spans[:12]:
                cam = arc[t][0]
                print(f"    {t}-{end} ({end - t}): the {'port' if d > 0 else 'arcade'} has {abs(d)} more; {[(s, v[1], v[2], 'from the view %d,%d' % (v[1] - cam[0], v[2] - cam[1])) for s, v in who.items()][:2]}")
    print(f"{total} spans in all")


if __name__ == "__main__":
    main()
