#!/usr/bin/env python3
"""Where the arcade's explosions $0E stand on round 8, by who died: python3 -I tools/v9k/oc1/ocbooms.py RUN...

An explosion's first tick (its slot held none, or an older one, in the tick before) is matched with the thing whose energy
is gone in that tick, or that left the list in it, at the same x. Printed: type, (dx, dy), how often, one example.
"""
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
RUNS = "/Users/rodrigogarcia/msxports-work/v9k/oc1_runs/mame"


def objects(line):
    """slot -> (type, x, y, act, frame, energy) of a trace line's part "O"."""
    out = {}
    for part in line.split(" | "):
        if not part.startswith("O "):
            continue
        for o in part[2:].split(";"):
            f = o.split()
            if len(f) > 11:
                out[int(f[0])] = (int(f[1], 16), int(f[3]), int(f[4]), int(f[5], 16), int(f[7], 16) if len(f[7]) < 3 else 0,
                                  int(f[9]) if f[9].lstrip("-").isdigit() else 0)
    return out


def main():
    seen = collections.Counter()
    first = {}
    lost = 0
    for run in sys.argv[1:]:
        before = {}
        for line in open(f"{RUNS}/{run}/trace.txt"):
            if not line.startswith("T "):
                continue
            now = objects(line)
            tick = int(line.split()[1])
            for slot, o in now.items():
                if o[0] != 0x0E or (slot in before and before[slot][0] == 0x0E and before[slot][1:3] == o[1:3]):
                    continue
                best = None
                for s, b in before.items():
                    if b[0] in (0x0E, 0x1E) and b[0] == 0x0E:
                        continue
                    gone = s not in now or now[s][0] != b[0] or (now[s][5] <= 0 < b[5])
                    if gone and abs(b[1] - o[1]) <= 12 and abs(b[2] - o[2]) <= 100:
                        d = (abs(b[1] - o[1]) + abs(b[2] - o[2]), b[0], o[1] - b[1], o[2] - b[2])
                        best = min(best, d) if best else d
                if best is None:
                    lost += 1
                    continue
                key = best[1:]
                seen[key] += 1
                first.setdefault(key, f"{run} {tick}")
            before = now
    by = collections.defaultdict(list)
    for (t, dx, dy), n in seen.items():
        by[t].append((n, dx, dy, first[(t, dx, dy)]))
    for t in sorted(by):
        rows = sorted(by[t], reverse=True)
        print(f"${t:02X}: {sum(r[0] for r in rows)}: " + ", ".join(f"({dx}, {dy}) x {n} [{e}]" for n, dx, dy, e in rows[:5]))
    print("without a dead one beside them (crates, the robots' own ends):", lost)


if __name__ == "__main__":
    main()
