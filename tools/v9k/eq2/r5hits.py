#!/usr/bin/env python3
"""r5hits.py (eq2r, 2026-12-22): round 5's blows laid side by side, the arcade's and the port's: to which side each knock-back throws him, and on which tick
the crane loses how much energy.

    r5hits.py RUN:WALK... [--all]

RUN: a course of tools/v9k/eq2/r5look.tcl (r5_log.txt); WALK: the arcade's run whose keys it plays (NF_RUNS/WALK/trace.txt; default ~/msxports-work/v9k/eq2r_runs/mame,
then nf1_runs/mame). --all prints every knock, not only those that differ or have falling slabs (type $12) on both sides of him.
A knock differs when he has gone another way two ticks behind it than the arcade's man (by more than 2 dots); where the two games
stood more than 24 dots apart before the knock it is told apart ("parted before"). The crane: every loss of the cab's energy; a loss of more than 6 that the arcade alone has
is the hand's (r5hand.lua shortens fights so). A hand that gave the arcade's crowd nine lives (its kinds crowd and freed) parts the two crowds from there on: a knock by a man
who is dead in the port is no fault. Exit 1 when a knock or a blow on the crane differs."""
import os
import re
import sys
from pathlib import Path

W = Path.home() / "msxports-work/v9k"
RUNS = [Path(p) for p in (os.environ.get("NF_RUNS"), W / "eq2r_runs/mame", W / "nf1_runs/mame") if p]


def arcade(walk):
    p = next(r / walk / "trace.txt" for r in RUNS if (r / walk / "trace.txt").exists())
    him, things, cab = {}, {}, {}
    for ln in open(p, errors="ignore"):
        m = re.search(r"\| R (-?\d+) (-?\d+) st (\S+)", ln) if ln.startswith("T ") else None
        if not m:
            continue
        t = int(ln.split()[1])
        him[t] = (int(m[1]), int(m[2]), int(m[3], 16))
        q = re.search(r"\| O ([^|]*)", ln)
        things[t] = [o for o in (w.split() for w in q[1].split(";")) if len(o) > 9] if q else []
        for o in things[t]:
            if o[1] == "16":
                cab[t] = int(o[9])
    return him, things, cab


def port(run):
    him, cab = {}, {}
    for ln in open(Path(run) / "r5_log.txt", errors="ignore"):
        f = ln.split()
        if ln.startswith("T "):
            him[int(f[1])] = (int(f[5]), int(f[6]), int(f[7]))
        elif ln.startswith("C ") and f[2] == "2":
            cab[int(f[1])] = int(f[9])
    return him, cab


def losses(cab):
    ts = sorted(cab)
    return {b: cab[a] - cab[b] for a, b in zip(ts, ts[1:]) if cab[b] < cab[a]}


def way(him, t):
    """(his way in dots from the tick before the knock to two ticks behind it, still in its grip a tick later)"""
    if any(q not in him for q in (t - 1, t + 1, t + 2)):
        return None
    return him[t + 2][0] - him[t - 1][0], him[t + 1][2] == 4


def main(a):
    if len(a) < 2:
        print(__doc__)
        return 2
    say = lambda w: "?" if w is None else f"{w[0]:+d}" + ("" if w[1] else " and lets go at once")             # noqa: E731
    knocks = same = both = parted = 0
    bad = 0
    blows = blows_same = 0
    for arg in [x for x in a[1:] if not x.startswith("--")]:
        run, walk = arg.split(":")
        A, O, ca = arcade(walk)
        P, cp = port(run)
        for t in sorted(A):
            if A[t][2] != 4 or t - 1 not in A or A[t - 1][2] == 4 or way(P, t) is None or way(A, t) is None:
                continue
            x, y = A[t - 1][:2]
            knocks += 1
            slabs = [int(o[3]) - x for o in O[t] if o[1] == "12" and abs(int(o[3]) - x) < 45 and -75 < int(o[4]) - y < 30]
            two = any(s <= 0 for s in slabs) and any(s > 0 for s in slabs)
            both += two
            wa, wp = way(A, t), way(P, t)
            off = abs(P[t - 1][0] - x) > 24 if t - 1 in P else True
            parted += off
            ok = abs(wa[0] - wp[0]) <= 2
            same += ok
            bad += not ok and not off
            if not ok or two or "--all" in a:
                print(f"{walk} {t}: he at {x},{y}: the arcade {say(wa)}, the port {say(wp)}" + (f"; slabs at {', '.join(f'{s:+d}' for s in slabs)}" if slabs else "")
                      + ("" if ok else "  <-- parted before" if off else "  <-- DIFFERS"))
        la, lp = losses(ca), losses(cp)
        ts = [t for t in sorted(la) if min(cp, default=1 << 30) <= t <= max(cp, default=0)]
        for t in ts:
            hand = la[t] > 6 and la[t] - lp.get(t, 0) > 3
            if hand and t not in lp:
                continue
            blows += 1
            good = t in lp and (la[t] == lp[t] or hand or not ca[t])                    # (the last blow takes what is left)
            blows_same += good
            if not good:
                bad += 1
                print(f"{walk} {t}: the crane loses {la[t]} in the arcade, {lp.get(t, 0)} in the port  <-- DIFFERS")
    print(f"{knocks} knock-backs, {same} to the arcade's side ({both} with slabs on both sides of him, {parted} where the games had parted before); "
          f"{blows} blows on the crane, {blows_same} on the arcade's tick")
    return int(bad > 0)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
