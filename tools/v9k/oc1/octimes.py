#!/usr/bin/env python3
"""octimes.py: the key ticks and the pace of map 6's runs (section g of step oc1's survey; 2026-12-23), after om1's omtimes.py.

    octimes.py RUN [RUN ...]

1. The stretches (the floors) by tick and second. 2. The marks from the round's start to its end (timeline.txt). 3. By spawn record: made,
killed, gone (jy1's jytimes.py). 4. The lifts: each ride's first and last tick. 5. The pace: ticks a second by 5 s, the slow ticks (four
frames instead of two) by stretch and by the objects at once, the longest run of them."""
import collections
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from occom import J, STRETCH, stretch  # noqa: E402
import jytimes  # noqa: E402

jytimes.MARKS[:] = [
    (r"sound\t\$30", "the shutter's sound $30"), (r"sound\t\$4A", "the holster's sound $4A"), (r"sound\t\$35", "the round's tune $35"),
    (r"the boss point \$FFB3D1 0 to 1", "the boss point"), (r"\$FFB3CD 0 to 1", "the boss sequence 1 (the tune fades)"),
    (r"\$FFB3CD 1 to 2", "the boss sequence 2"), (r"sound\t\$36", "the tune $36"), (r"sound\t\$38", "the tune $38"), (r"made\t\$2A v2", "$2A is made"), (r"made\t\$2C v2", "$2C is made"), (r"ENEMY bar", "the ENEMY bar"),
    (r"fired\tprojectile 8 ", "$2A's first cannon (type 8)"), (r"fired\tprojectile 7 ", "its first lob (type 7)"),
    (r"killed\t\$2C v2", "$2C's energy 0"), (r"gone\t\$2C v2", "$2C gone"), (r"killed\t\$2A v2", "$2A's energy 0"), (r"gone\t\$2A v2", "$2A gone"),
    (r"\$FFB235 0 to 1", "the clear: the sounds stop"),
    (r"sound\t\$4C", "the clear's voice"), (r"sound\t\$3B", "STAGE CLEAR and its jingle"), (r"\$FFB235 4 to 5", "the window begins to close"),
    (r"his state \d to 6", "he dies")]
LIFTS = (736, 288)
FLOORS = (1248, 1136, 1008, 880, 752, 624, 480)


def rides(tr):
    """[(first tick, last tick, from y, to y, x)] of his ways on a lift"""
    out, cur = [], None
    ts = sorted(tr)
    for a, b in zip(ts, ts[1:]):
        p, q = tr[a], tr[b]
        on = p["st"] == q["st"] == 0 and abs(q["y"] - p["y"]) == 2 and min(abs(q["x"] - v) for v in LIFTS) < 32
        if on:
            if cur and b - cur[1] <= 2 and (q["y"] - p["y"] > 0) == cur[5]:
                cur[1], cur[3] = b, q["y"]
            else:
                cur = [b, b, p["y"], q["y"], q["x"], q["y"] > p["y"]]
                out.append(cur)
    return [c[:5] for c in out if abs(c[3] - c[2]) > 8]


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    for name in argv[1:]:
        tr = J.Run(name).trace
        seg = []
        for t in sorted(tr):
            s = stretch(tr[t])
            if not seg or seg[-1][0] != s:
                seg.append([s, t, t])
            seg[-1][2] = t
        print(f"{name}: " + ", ".join(f"{s} {a}-{b} ({(tr[b]['time'] - tr[a]['time']):.1f} s)" for s, a, b in seg if b - a >= 12))
    print("\nthe lifts: run | first tick-last tick: his y from > to (his x)")
    for name in argv[1:]:
        print(f"{name} | " + "; ".join(f"{a}-{b}: {y0} > {y1} ({x})" for a, b, y0, y1, x in rides(J.Run(name).trace)))
    print()
    jytimes.main(argv)
    print("\nTHE PACE: run | ticks, seconds, ticks a second | ticks of 4 frames by stretch (share) | the longest run of them | by the objects at once: the share of slow ticks")
    for name in argv[1:]:
        tr = J.Run(name).trace
        ts = sorted(tr)
        tot, slow, by, alls = (collections.Counter() for _ in range(4))
        best, cur, other = (0, 0), 0, []
        for a, b in zip(ts, ts[1:]):
            q, d = tr[b], tr[b]["frame"] - tr[a]["frame"]
            n, s = min(len(q["objs"]) // 4 * 4, 28), stretch(q)
            tot[s] += 1
            alls[n] += 1
            if 2 < d < 12:
                slow[s] += 1
                by[n] += 1
                cur += 1
                best = max(best, (cur, b - cur + 1))
            else:
                cur = 0
                if d != 2:
                    other.append((b, d))
        sec = tr[ts[-1]]["time"] - tr[ts[0]]["time"]
        print(f"{name} | {ts[-1]}, {sec:.1f}, {ts[-1] / sec:.2f} | {sum(slow.values())}: "
              + ", ".join(f"{s} {slow[s]} of {tot[s]} ({100 * slow[s] / tot[s]:.0f} %)" for s, _ in STRETCH if slow[s])
              + f" | {best[0]} ticks from {best[1]} | " + ", ".join(f"{k}-{k + 3}: {100 * by[k] / alls[k]:.0f} %" for k in sorted(alls))
              + (" | other waits (tick: frames): " + ", ".join(f"{t}: {d}" for t, d in other[:6]) if other else ""))


if __name__ == "__main__":
    main(sys.argv)
