#!/usr/bin/env python3
"""booms.py (jy5, 2026-12-18): round 4's explosions of a run of the port, against their script.

Usage: booms.py LOG...   (tools/v9k/jy5/r4crowd.tcl's logs)
Each explosion (a place of EX4, its "X" lines) as "tick (x,y)" with what died there: an enemy (its "O" line's dead byte set
since the last tick, or gone), else the vehicles' script (the offsets from the dying group's x and 607), else "-". Its
pictures must be 1 for its first tick, then 2 to 6 two ticks each, and gone (the arcade's obj_0e $546C with $54B2): BAD else.
"""
import sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from r5log import Log

WANT = [1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6]


def booms(lg):
    """[(tick, x, y, pictures)] of a run"""
    open_, out = {}, []
    for n in sorted(lg.T):
        here = {x[0]: x for x in lg.X.get(n, [])}
        for k in list(open_):
            x = here.get(k)
            b = open_[k]
            if x is None or x[1] == 1:
                out.append(b)
                del open_[k]
        for k, x in here.items():
            if k in open_:
                open_[k][3].append(x[1])
                assert open_[k][1:3] == [x[3], x[4]], (n, k, x, open_[k])
            else:
                open_[k] = [n, x[3], x[4], [x[1]]]
    out += list(open_.values())
    return sorted(out)


def makers(lg):
    """{tick: [(type, x, y)]}: who died (dead byte set, or the slot's enemy gone) in each tick"""
    prev, out = {}, {}
    for n in sorted(lg.T):
        now = {o["slot"]: o for o in lg.O.get(n, [])}
        for s, o in now.items():
            p = prev.get(s)
            if o["dead"] and (p is None or not p["dead"] or p["type"] != o["type"]):
                out.setdefault(n, []).append((o["type"], o["x"], o["y"]))
        prev = now
    return out


def main(argv):
    for a in argv[1:]:
        lg = Log(a)
        mk = makers(lg)
        grp = {}
        last = {}
        bad = 0
        print("==", lg.path.parent.name)
        for n in sorted(lg.T):
            for g in lg.G.get(n, []):
                if int(g[1]) == 2 and last.get(g[0]) != 2:
                    grp[n] = (g[0], int(g[2]))
                last[g[0]] = int(g[1])
        for n, x, y, f in booms(lg):
            ok = f == WANT[:len(f)] and (len(f) == len(WANT) or n + len(f) > max(lg.T))
            bad += not ok
            s = []
            for d in (0, 1, 2, 11):
                for t, mx, my in mk.get(n - d, []):
                    if abs(x - mx) < 60 and abs(y - my) < 60:
                        s.append(f"${t:02X}+{d} ({x - mx},{y - my})")
            for d, (g, gx) in grp.items():
                if d <= n < d + 160 and abs(x - gx) < 70:
                    s.append(f"V{g}+{n - d} ({x - gx},{y - 607})")
            print(f"  {n} ({x},{y}) {'' if ok else 'BAD ' + str(f)} {' '.join(s)}")
        print(f"   {len(booms(lg))} explosions, {bad} with wrong pictures; at once at most "
              f"{max([len(v) for v in lg.X.values()] or [0])}, 3 or more for {sum(len(v) > 2 for v in lg.X.values())} ticks")


if __name__ == "__main__":
    main(sys.argv)
