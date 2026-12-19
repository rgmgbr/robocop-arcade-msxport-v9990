#!/usr/bin/env python3
"""nftimes.py: the key ticks and the pace of map 3's runs (section 9 of step nf1's survey; 2026-12-19).

    nftimes.py RUN [RUN ...]

1. The walk: where each stretch and each floor begins (nfcom.py's stretches; a floor: RoboCop standing on it for the first time
   after another one), with the ticks and the seconds it takes.
2. The marks from the last flight to the round's end (timeline.txt).
3. By spawn record: made, killed, gone (jy1's jytimes.py).
4. The pace: ticks a second, the slow ticks (four frames instead of two: the game's pass was not over in time and the next one runs
   nothing) by stretch and by the objects at once, the longest run of them; the waits that are no lag (his gun's draw, a death)."""
import collections
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nfcom import J, STRETCH, stretch  # noqa: E402
import jytimes  # noqa: E402

jytimes.MARKS[:] = [
    (r"sound\t\$30", "the shutter's sound $30"), (r"sound\t\$4A", "the holster's sound $4A"), (r"sound\t\$33", "the round's tune $33"),
    (r"spawn\trecord 104 ", "the hostage's pair is made"), (r"sound\t\$4D", "a voice ($4D)"),
    (r"the boss point \$FFB3D1 0 to 1", "the boss point"), (r"\$FFB3CD 0 to 1", "the boss sequence 1 (the tune fades)"),
    (r"\$FFB3CD 1 to 2", "the boss sequence 2"), (r"made\t\$16 v1", "the crane is made, its tune $38"), (r"ENEMY bar", "the ENEMY bar"),
    (r"(killed|gone)\t\$01 v5", "the crane's gunman falls or goes"), (r"killed\t\$16 v1", "the cab's energy 0"), (r"gone\t\$14 v1", "the ball gone"),
    (r"gone\t\$16 v1", "the cab gone"), (r"\$FFB235 0 to 1", "the clear: the sounds stop"), (r"\$4C the voice|sound\t\$4C", "the clear's voice"),
    (r"sound\t\$3B", "STAGE CLEAR and its jingle"), (r"\$FFB235 4 to 5", "the window begins to close"),
    (r"his state \d to 6", "he dies")]


def floors(tr):
    """[(tick, the floor's y)]: the ticks from which he stands 6 ticks in a row at one of the map's floors, another than the last."""
    out, run, y0 = [], 0, None
    for t in sorted(tr):
        y = tr[t]["y"]
        run = run + 1 if y == y0 else 1
        y0 = y
        f = {992: 992, 880: 880, 752: 752, 624: 624, 496: 496, 480: 480}.get(y)
        if f and run == 6 and (not out or out[-1][1] != f):
            out.append((t - 5, f))
    return out


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    for name in argv[1:]:
        tr = J.Run(name).trace
        ts = sorted(tr)
        t0 = tr[ts[0]]["time"]
        print(f"\n{name}: the floors he stands on: " + ", ".join(f"y {f} from {t} ({tr[t]['time'] - t0:.1f} s)" for t, f in floors(tr)))
        seg = []
        for t in ts:
            s = stretch(tr[t])
            if not seg or seg[-1][0] != s:
                seg.append([s, t, t])
            seg[-1][2] = t
        seg = [s for s in seg if s[2] - s[1] >= 12]
        print("   the stretches: " + ", ".join(f"{s} {a}-{b} ({(tr[b]['time'] - tr[a]['time']):.1f} s)" for s, a, b in seg))
    jytimes.main(argv)
    print("\nTHE PACE, counted tick by tick (the lines of jytimes.py above count a run of slow ticks as one: its trace's lag is by tick)")
    print("run | ticks, seconds, ticks a second | ticks of 4 frames by stretch (share) | the longest run of them | by the objects at once: the share of slow ticks")
    for name in argv[1:]:
        tr = J.Run(name).trace
        ts = sorted(tr)
        tot, slow, by, alls = (collections.Counter() for _ in range(4))
        runs, cur = [], 0
        other = []
        for a, b in zip(ts, ts[1:]):
            q, d = tr[b], tr[b]["frame"] - tr[a]["frame"]
            n = min(len(q["objs"]) // 4 * 4, 24)
            s = stretch(q)
            tot[s] += 1
            alls[n] += 1
            if d == 4 or 2 < d < 12:
                slow[s] += 1
                by[n] += 1
                cur += 1
                if d != 4:
                    other.append((b, d))
            else:
                if cur:
                    runs.append((cur, b - cur))
                cur = 0
                if d != 2:
                    other.append((b, d))
        sec = tr[ts[-1]]["time"] - tr[ts[0]]["time"]
        best = max(runs, default=(0, 0))
        print(f"{name} | {ts[-1]}, {sec:.1f}, {ts[-1] / sec:.2f} | {sum(slow.values())}: "
              + ", ".join(f"{s} {slow[s]} of {tot[s]} ({100 * slow[s] / tot[s]:.0f} %)" for s, _ in STRETCH if slow[s])
              + f" | {best[0]} ticks from {best[1]} | " + ", ".join(f"{k}-{k + 3}: {100 * by[k] / alls[k]:.0f} %" for k in sorted(alls))
              + (" | other waits (tick: frames): " + ", ".join(f"{t}: {d}" for t, d in other[:8]) if other else ""))


if __name__ == "__main__":
    main(sys.argv)
