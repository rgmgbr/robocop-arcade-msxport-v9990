#!/usr/bin/env python3
"""omtimes.py: the key ticks and the pace of map 5's runs (section g of step om1's survey; 2026-12-22).

    omtimes.py RUN [RUN ...]

1. The stretches by tick and second. 2. The marks from the shutter to the round's end (timeline.txt). 3. By spawn record: made, killed,
gone (jy1's jytimes.py). 4. The pace: ticks a second by 5 s, the slow ticks (four frames instead of two) by stretch and by the objects
at once, the longest run of them."""
import collections
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from omcom import J, STRETCH, stretch  # noqa: E402
import jytimes  # noqa: E402

jytimes.MARKS[:] = [
    (r"sound\t\$30", "the shutter's sound $30"), (r"sound\t\$4A", "the holster's sound $4A"), (r"sound\t\$33", "the round's tune $33"),
    (r"the boss point \$FFB3D1 0 to 1", "the boss point"), (r"\$FFB3CD 0 to 1", "the boss sequence 1 (the tune fades)"),
    (r"\$FFB3CD 1 to 2", "the boss sequence 2"), (r"sound\t\$38", "the boss's tune $38"), (r"made\t\$2D v1", "the boss is made"), (r"ENEMY bar", "the ENEMY bar"),
    (r"fired\tprojectile 8 ", "the boss's first shot (type 8)"), (r"fired\tprojectile 7 ", "its first lob (type 7)"),
    (r"killed\t\$2D v1", "the boss's energy 0"), (r"gone\t\$2D v1", "the boss gone"), (r"\$FFB235 0 to 1", "the clear: the sounds stop"),
    (r"sound\t\$4C", "the clear's voice"), (r"sound\t\$3B", "STAGE CLEAR and its jingle"), (r"\$FFB235 4 to 5", "the window begins to close"),
    (r"his state \d to 6", "he dies")]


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
