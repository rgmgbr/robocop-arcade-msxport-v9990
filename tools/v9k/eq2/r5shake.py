#!/usr/bin/env python3
"""r5shake.py (eq2r, 2026-12-22): where RoboCop shakes in the port and the arcade's man does not: his x tick by tick in a course of round 5 by the arcade's keys.

    r5shake.py RUN=WALK [RUN=WALK ...] [--state N] [--turns N]

RUN: a course of tools/v9k/eq2/r5look.tcl (r5_log.txt); WALK: the run of MAME's whose keys it has, under $JY_RUNS (trace.txt). A turn: two steps in a row of 2 dots or
more, one to the left and one to the right. Told: stretches in state N (1: in the air) with 4 turns or more in 12 ticks in the port and at most half of them in the
arcade, both counts, and the pilot's own pokes of his place in them ("J" lines: such a stretch says nothing). Test ROM 60: 8 of 22 walks, against the clamps."""
import os
import re
import sys
from pathlib import Path

MAME = Path(os.environ.get("JY_RUNS", Path.home() / "msxports-work/v9k/nf1_runs/mame"))


def arcade(walk):
    out = {}
    for ln in open(MAME / walk / "trace.txt", errors="replace"):
        m = re.search(r"\bT (\d+) f \d+ .*?\| R (\d+) (\d+) st (\w+)", ln)
        if m:
            out[int(m[1])] = int(m[2])
    return out


def port(run):
    at, pokes = {}, set()
    for ln in open(Path(run) / "r5_log.txt"):
        f = ln.split()
        if ln[:2] == "T ":
            at[int(f[1])] = (int(f[5]), int(f[7]))
        elif ln[:2] == "J ":
            pokes.add(int(f[1]))
    return at, pokes


def turns(xs):
    n = last = 0
    for a, b in zip(xs, xs[1:]):
        if abs(b - a) >= 2:
            n += bool(last) and (b > a) != (last > 0)
            last = b - a
    return n


def stretches(P, A, pokes, state, least):
    out, run = [], []
    for t in [t for t in sorted(P) if t in A] + [10 ** 9]:
        inside = t in P and P[t][1] == state
        if inside and (not run or t == run[-1] + 1):
            run.append(t)
            continue
        for i in range(0, len(run) - 5, 6):
            q = run[i:i + 12]
            p, a = turns([P[u][0] for u in q]), turns([A[u] for u in q])
            if p >= least and a <= p // 2:
                e = [q[0], q[-1], p, a, sum(u in pokes for u in q)]
                if out and e[0] <= out[-1][1] + 1:
                    out[-1] = [out[-1][0], e[1]] + [x + y for x, y in zip(out[-1][2:], e[2:])]
                else:
                    out.append(e)
        run = [t] if inside else []
    return out


def main(a):
    if len(a) < 2:
        print(__doc__)
        return 2
    opt = lambda k, d: int(a[a.index(k) + 1]) if k in a else d                                           # noqa: E731
    state, least, hit, n = opt("--state", 1), opt("--turns", 4), 0, 0
    for q in a[1:]:
        if "=" not in q:
            continue
        run, walk = q.rsplit("=", 1)
        P, pokes = port(run)
        got = stretches(P, arcade(walk), pokes, state, least)
        n, hit = n + 1, hit + bool(got)
        print(f"{Path(run).name} by {walk}: " + ("; ".join(f"ticks {s}-{e}: {p} turns, the arcade {k}{f', {j} pokes' if j else ''}" for s, e, p, k, j in got) or "nothing"))
    print(f"{hit} of {n} courses")
    return 1 if hit else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
