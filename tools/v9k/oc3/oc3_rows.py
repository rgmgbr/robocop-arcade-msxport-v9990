#!/usr/bin/env python3
"""oc3_rows.py [--every N] [--runs a,b,...] [--by] [--jobs N]: how many sprites round 8's picture of each object has on a line, by the line's
distance from its y, the most over oc1's runs (step oc3; for the crowd's gate: msx/v9k/v9gate5.asm g5_tab; tools/v9k/om4/g7rows.py for round 8).

Each tick's objects with the final records (v9pic8.py Data.sprites: the pieces that the program puts out), the living and the dying apart; two
lines at a time, as the gate counts. Told as the gate's table has them: 208 + (line from its y) / 2, the step. Beside the crowd, what else can
stand on a line: RoboCop, the lifts' cages, the solids, the shots by their picture. --by: also by the arcade's frame."""
import collections
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import oc3com as C  # noqa: E402
import oc3_state as ST  # noqa: E402
import v9pic8 as P  # noqa: E402

UP, DOWN = 48, 24                                      # (two lines each) over and under its y
SHOTS = ("BOMB", "SHELL", "LOB", "LOBF", "EDFL", "SPARK", "BLAST", "TURRET", "RFIRE")


def table(n):
    """The gate's rows: (how many places, the places and their steps) of a count by two lines."""
    out, was = [], 0
    for i, v in enumerate(list(n) + [0]):
        if v != was:
            out.append((i - UP, int(v) - was))
            was = int(v)
    return f"db {len(out)}, " + ", ".join(f"208{a:+d},{s}" if s > 0 else f"208{a:+d},0{s & 255:02X}h" for a, s in out)


def names(d):
    """A shot's number -> the kind of picture: the nearest equate at or below it, of those that a shot can have; round 1's numbers: its burst."""
    at = sorted((d.o[k], k) for p in SHOTS for k in ("N8_" + p, "N7_" + p) if k in d.o)

    def of(n):
        k = [v for a, v in at if a <= n]
        return k[-1] if k else "its burst"
    return of


def one(job):
    """A run's part: {kind: the most by two lines}, how many ticks each kind was seen in."""
    name, every = job
    d = P.Data()
    ST.from_data(d)
    of = names(d)
    m = ST.Moments(name)
    most, seen = {}, collections.Counter()
    for t in sorted(m.run.ticks):
        if t not in m.run.trace or t not in m.run.own or t % every:
            continue
        st, tr = m.state(t), m.run.trace[t]
        n, kind = {}, {}
        for sx, sy, place, bank, green, i, behind in d.sprites(st):
            ow, rec = st["owners"][i], st["objs"][i]
            if ow and ow[0] == "o":
                q = tr["objs"].get(int(ow[1:]))
                if q is None:
                    continue
                key, y, k = ow, q["y"], ("$%02X" % q["type"], "dying" if q["dying"] or not q["energy"] else "alive", q["frame"])
            elif ow == "r":
                key, y, k = ow, tr["y"], ("RoboCop", "alive" if tr["en"] else "dying", int(tr["st"]))
            else:                                                # (each its own: two cages are two things)
                key, y = i, rec[2]
                k = {"p": (of(rec[0]) if isinstance(rec[0], int) else "its burst", "a shot", 0), "h": ("his shots", "a shot", 0),
                     "c": ("solid", "stands", 0), "l": ("cage", "stands", 0)}[ow[0]]
            a = sy - (y - st["cam"][1] - 36) + 2 * UP
            v = n.setdefault(key, np.zeros(2 * (UP + DOWN), np.int64))
            v[max(a, 0):max(a + 16, 0)] += 1
            kind[key] = k
        for key, v in n.items():
            two = v.reshape(-1, 2).max(axis=1)
            most[kind[key]] = np.maximum(most.get(kind[key], 0), two)
            seen[kind[key]] += 1
    return name, most, seen


def main(argv):
    every = int(argv[argv.index("--every") + 1]) if "--every" in argv else 1
    runs = argv[argv.index("--runs") + 1].split(",") if "--runs" in argv else C.runs(C.EVERY)
    jobs = int(argv[argv.index("--jobs") + 1]) if "--jobs" in argv else 3
    by, seen = {}, collections.Counter()
    from multiprocessing import Pool
    with Pool(min(jobs, len(runs))) as pool:
        for name, b, s in pool.imap(one, [(n, every) for n in runs], chunksize=1):
            for k, v in b.items():
                by[k] = np.maximum(by.get(k, 0), v)
            seen.update(s)
            print(name, flush=True, file=sys.stderr)
    for k in sorted({k[:2] for k in by}):
        fs = sorted(f for f in by if f[:2] == k)
        v = np.max([by[f] for f in fs], axis=0)
        print(f"{k[0]:12s} {k[1]:7s} {sum(seen[f] for f in fs):7d} times: the most {v.max()}, {table(v)}")
        if "--by" in argv and len(fs) > 1:
            for f in fs:
                print(f"      frame {f[2]:2d} {seen[f]:7d} times: the most {by[f].max()}, {table(by[f])}")


if __name__ == "__main__":
    main(sys.argv)
