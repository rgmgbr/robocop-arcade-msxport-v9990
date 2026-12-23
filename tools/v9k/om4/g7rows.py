#!/usr/bin/env python3
"""g7rows.py [--every N] [--runs a,b,..] [--by] (om5a, 2026-12-22): how many sprites the V9990's picture of each enemy of round 7 has on a line, by the line's distance from his
feet (his y), the most over om1's runs of MAME, for the crowd's gate (msx/v9k/v9gate5.asm g5_tab). Each tick's objects with their records of step om3
(tools/v9k/om3: Data.sprites, the sprites that the program puts out), the living and the dying apart; two lines at a time, as the gate counts.

--by: also by the arcade's frame, how many ticks each was seen. A type's rows are told as the gate's table has them: 208 + (line from his y) / 2, the step."""
import collections
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "om3"))
import om3com as C  # noqa: E402
import om3_state as ST  # noqa: E402
import v9pic7 as P  # noqa: E402

UP, DOWN = 48, 24                                      # (two lines each) over and under his y


def table(n):
    """the gate's rows: (number, places and steps) of a count by two lines"""
    out, was = [], 0
    for i, v in enumerate(list(n) + [0]):
        if v != was:
            out.append((i - UP, int(v) - was))
            was = int(v)
    return f"db {len(out)}, " + ", ".join(f"208{a:+d},{s}" if s > 0 else f"208{a:+d},0{s & 255:02X}h" for a, s in out)


def main(argv):
    every = int(argv[argv.index("--every") + 1]) if "--every" in argv else 1
    runs = argv[argv.index("--runs") + 1].split(",") if "--runs" in argv else C.runs()
    d = P.Data()
    ST.from_data(d)
    most = collections.defaultdict(lambda: np.zeros(UP + DOWN, np.int64))
    by, seen = collections.defaultdict(lambda: np.zeros(UP + DOWN, np.int64)), collections.Counter()
    for name in runs:
        m = ST.Moments(name)
        for t in sorted(m.run.ticks):
            if t not in m.run.trace or t not in m.run.own or t % every:
                continue
            st, tr = m.state(t), m.run.trace[t]
            n = collections.defaultdict(lambda: np.zeros(2 * (UP + DOWN), np.int64))
            for sx, sy, place, bank, green, i, behind in d.sprites(st):
                ow = st["owners"][i]
                q = tr["objs"].get(int(ow[1:])) if ow and ow[0] == "o" else None
                if q is None:
                    continue
                a = sy - (q["y"] - st["cam"][1] - 36) + 2 * UP
                n[int(ow[1:])][max(a, 0):max(a + 16, 0)] += 1
            for s, v in n.items():
                q = tr["objs"][s]
                k = (q["type"], bool(q["dying"]) or not q["energy"])
                two = v.reshape(-1, 2).max(axis=1)
                most[k] = np.maximum(most[k], two)
                f = k + (q["frame"],)
                by[f] = np.maximum(by[f], two)
                seen[f] += 1
        print(name, flush=True, file=sys.stderr)
    for k in sorted(most):
        print(f"${k[0]:02X} {'dying' if k[1] else 'alive'}: the most {most[k].max()}, {table(most[k])}")
        if "--by" in argv:
            for f in sorted(f for f in by if f[:2] == k):
                print(f"      frame {f[2]:2d} {seen[f]:6d} ticks: the most {by[f].max()}, {table(by[f])}")


if __name__ == "__main__":
    main(sys.argv)
