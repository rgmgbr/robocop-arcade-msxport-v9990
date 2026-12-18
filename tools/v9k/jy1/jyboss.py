#!/usr/bin/env python3
"""jyboss.py: the boss's fight of map 4 by tick (sections c and g of step jy1's survey, 2026-12-18).

    jyboss.py RUN [RUN ...]

The two vehicles $22 and their parts from the traces: the places each vehicle takes, the ticks in which each moves, how
often both move in the same tick; each one's actions (+$08..) in order with their ticks; the arms' ($23) and the claws'
($24) range; RoboCop held (his state) by which claw; the energies; every object on the screen in the arena."""
import collections
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jycom as J  # noqa: E402


def spans(ts):
    out = []
    for t in ts:
        if out and t == out[-1][1] + 1:
            out[-1][1] = t
        else:
            out.append([t, t])
    return out


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    for name in argv[1:]:
        r = J.Run(name)
        tr = r.trace
        pos = collections.defaultdict(dict)
        for t in sorted(tr):
            for s, o in tr[t]["objs"].items():
                if o["type"] in (0x22, 0x23, 0x24):
                    pos[o["type"], s][t] = o
        print(f"\n== {name}")
        moved = {}
        for (ty, s), d in sorted(pos.items()):
            ts = sorted(d)
            xs, ys = [d[t]["x"] for t in ts], [d[t]["y"] for t in ts]
            mv = [t for a, t in zip(ts, ts[1:]) if t == a + 1 and (d[t]["x"], d[t]["y"]) != (d[a]["x"], d[a]["y"])]
            acts, prev = [], None
            for t in ts:
                a = d[t]["act"]
                if a != prev:
                    acts.append((t, a, d[t]["x"], d[t]["y"]))
                    prev = a
            print(f"${ty:02X} slot {s}: ticks {ts[0]}-{ts[-1]}, x {min(xs)}..{max(xs)}, y {min(ys)}..{max(ys)}; moves in {len(mv)} ticks; energy "
                  f"{d[ts[0]]['energy']} to {d[ts[-1]]['energy']}; actions {len(acts)}: " + " ".join(f"{t}:{a}@{x},{y}" for t, a, x, y in acts[:40]))
            if ty == 0x22:
                moved[s] = set(mv)
        if len(moved) == 2:
            a, b = moved.values()
            both = spans(sorted(a & b))
            print(f"   both vehicles move in {len(a & b)} ticks, one alone in {len(a ^ b)}; together: " + ", ".join(f"{x}-{y}" for x, y in both[:20]))
        held = spans([t for t in sorted(tr) if tr[t]["cx"] >= 1792 and tr[t]["st"] not in (0, 1, 2, 3)])
        print("   RoboCop in another state than 0-3 in the arena:", ", ".join(f"{a}-{b} state {tr[a]['st']}" for a, b in held[:20]))
        n = collections.Counter(len(tr[t]["objs"]) for t in tr if tr[t]["cx"] >= 1792)
        print("   objects at once in the arena:", dict(sorted(n.items())))


if __name__ == "__main__":
    main(sys.argv)
