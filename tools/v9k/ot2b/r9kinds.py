#!/usr/bin/env python3
"""r9kinds.py PREFIX [MODE...] [--opl 0|1] (ot2b, 2026-12-23): tools/v9k/sim/kinds.py's question (docs/HW_V9990.md rule 21: does the round ask of a chip what no real machine has done for this
game yet?) for round 9's courses (tools/v9k/ot2/r9pilot.py, r9walk.py), which come to the top row, the fight and the rescue; kinds.py's own games by chance stay on the first floors.
Default: row1 clear die_missile. Exit 1: a kind that stands neither in proven.txt nor in proven.py's LISTED."""
import argparse
import collections
import ctypes as C
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "ot2"), str(HERE.parent / "sim")]
import kinds  # noqa: E402
from machine import Build, Machine, enter  # noqa: E402


def course(build, mode, opl=1, start=1):
    """the kinds of one course from its tick START on, as kinds.play gives them"""
    import r9walk
    from r9pilot import Course9
    log, kn = np.zeros(kinds.ROOM, kinds.LG), np.zeros(kinds.ROUNDS, kinds.KN)
    m = Machine(build, opl, 77, 5)
    assert (m.L.m_size(3), m.L.m_size(4)) == (kinds.LG.itemsize, kinds.KN.itemsize)
    m.L.m_log.argtypes = [C.c_void_p, C.c_void_p, C.c_int, C.c_void_p]
    m.L.m_logn.argtypes = [C.c_void_p, C.c_int]
    m.run(until=8.0)
    if start < 2:
        m.L.m_log(m.m, log.ctypes.data, kinds.ROOM, kn.ctypes.data)
    enter(m, 9)
    c = (r9walk.PILOT(mode) if mode.startswith(("loose", "row", "drop")) else Course9)(m, mode)
    keys = c.step

    def tick():
        if c.n == start > 1:
            m.L.m_log(m.m, log.ctypes.data, kinds.ROOM, kn.ctypes.data)
        return keys()
    c.step = tick
    over = c.play()
    n = m.L.m_logn(m.m, 0)
    if n > kinds.ROOM:
        raise RuntimeError(f"{mode}: the log is full ({n})")
    log, out, gap = log[:n], collections.defaultdict(dict), {}
    rounds = kn[:m.L.m_logn(m.m, 1)]
    for k in [kinds.commands(log[log["k"] == ord("C")]), kinds.runs(log[log["k"] == ord("W")], "write"), kinds.runs(log[log["k"] == ord("R")], "read")] + [kinds.sums(q) for q in rounds]:
        for mp, rn, what, ex in k:
            out[what].setdefault(kinds.NAME.get((mp, rn), f"map {mp}"), ex)
    for q in rounds:
        for p in range(3):
            if q["gap"][p]:
                gap[p] = min(gap.get(p, 1e9), q["gap"][p] / 42.95454)
    return out, gap, c, over, n


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("prefix")
    ap.add_argument("modes", nargs="*", default=["row1", "clear", "die_missile"])
    ap.add_argument("--opl", type=int, default=1)
    ap.add_argument("--start", type=int, default=1)
    z = ap.parse_args()
    b, bad = Build(z.prefix), 0
    for mode in z.modes:
        t, gap, c, over, n = course(b, mode, z.opl, z.start)
        new = kinds.unproven(t, gap)
        bad += bool(new) or not over
        print(f"{mode}: {c.n} ticks, {n} accesses in the log: {len(t)} kinds, {len(new)} that stand nowhere" + ("" if over else "; THE COURSE DID NOT COME TO ITS END: " + "; ".join(c.log)[-200:]), flush=True)
        for w, by in new:
            print(f"    no real machine has shown this: {w}" + "".join(f"\n        round {k}: {ex}" for k, ex in sorted(by.items())))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
