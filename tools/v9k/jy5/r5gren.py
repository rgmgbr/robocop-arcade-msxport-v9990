#!/usr/bin/env python3
"""r5gren.py (jy5, 2026-12-18): the bald throwers' grenades of a run of the port by a MAME run's keys (r4sync.tcl) beside MAME's
$1E objects, tick by tick.

Usage: r5gren.py LOG RUN A B          both, tick by tick
       r5gren.py LOG RUN A B --cmp    only the runs of ticks in which a place is in one and not in the other
The port's grenades are enemy bullets of types 64 on (msx/thrower.asm): x, the bullet's y + 7, type; MAME's: slot x,y frame, d dying.
"""
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent.parent / "jy1"), str(Path(__file__).resolve().parent)]
import jycom  # noqa: E402
from r5log import Log  # noqa: E402


def places(lg, tr, n):
    m = {(o["x"], o["y"]) for o in tr[n]["objs"].values() if o["type"] == 0x1E and not o["dying"]}
    p = {(int(e[4]) + 256 * int(e[5]), int(e[7]) + 256 * int(e[8]) + 7) for e in lg.E.get(n, []) if int(e[1]) >= 64}
    return m, p


def cmp(lg, tr, a, b):
    same = off = 0
    shown = 0
    for n in range(a, b + 1):
        if n not in tr or n not in lg.T:
            continue
        m, p = places(lg, tr, n)
        same += len(m & p)
        off += len(m - p)
        if m != p and shown < 24:
            shown += 1
            print(" ", n, "MAME's", sorted(m - p), "the port's", sorted(p - m))
    print("grenade-ticks of MAME's: the same", same, "not", off)


def main(argv):
    lg, tr = Log(argv[1]), jycom.Run(argv[2]).trace
    if "--cmp" in argv:
        return cmp(lg, tr, int(argv[3]), int(argv[4]))
    for n in range(int(argv[3]), int(argv[4]) + 1):
        if n not in tr or n not in lg.T:
            continue
        m = [f"{s}:{o['x']},{o['y']} f{o['frame']}{' d' if o['dying'] else ''}" for s, o in tr[n]["objs"].items() if o["type"] == 0x1E]
        p = []
        for e in lg.E.get(n, []):
            e = [int(a) for a in e]
            if e[1] >= 64:
                p.append(f"{e[0]}:{e[4] + 256 * e[5]},{e[7] + 256 * e[8] + 7} t{e[1]}")
        print(n, "him", tr[n]["x"], tr[n]["y"], "fl", tr[n]["fl"], "| M", "; ".join(m), "| P", "; ".join(p))


if __name__ == "__main__":
    main(sys.argv)
