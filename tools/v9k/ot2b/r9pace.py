#!/usr/bin/env python3
"""r9pace.py PREFIX RUN... [--opl] [--slow P] (ot2b, 2026-12-24): how many pictures a second round 9 shows, by floor: tools/v9k/oc8/r8pace.py for the last round. RUN: a MAME run of step
ot1's (n9q ...; the crowd's gate on), or a course of tools/v9k/ot2/r9pilot.py. Over every thirty ticks, a second of the game, whose ticks keep their own pace.
The small machine (tools/v9k/sim) counts the R800's fetches from the cartridge and its RAM by the turbo R's own figures; no real machine has been measured on this round."""
import collections
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "oc8")]
import r9pix  # noqa: E402
import r8pace  # noqa: E402

# (the camera's y with him on that floor is the first number; a lift ride counts for the floor above)
FLOORS = (("top row", 256), ("7F", 384), ("6F", 512), ("the long lift", 1016), ("5F", 1024), ("4F", 1152), ("3F", 1280), ("2F", 1408), ("1F", 9999))
ORDER = [n for n, _ in FLOORS][::-1]


class Pace(r9pix.Check):
    def look(self, p, frames):
        cam = (p.w(self.L["cam_x"]) + 256, p.w(self.L["cam_y"]))
        part = p.e(self.S["m9_pt"])[0]
        self.at.append((p.tick, "the fight" if part == 2 else "the end" if part == 3 else next(n for n, y in FLOORS if cam[1] <= y), False))
        self.res.append((p.n, p.tick, cam, 0, None, len(frames), 0, 0, ""))


def pace(prefix, run, opl=0, slow=0):
    """({place: [pictures in each second]}, {place: {ticks between two pictures: how often}})"""
    c = Pace(prefix)
    c.at, c.slow = [], slow
    c.play(run, gate=True, opl=opl) if run.startswith("n9") else c.course(run, opl=opl)
    n, where = collections.Counter(q[0] // 30 for q in c.at), {q[0] // 30: q[1] for q in c.at}
    sec, gaps = collections.defaultdict(list), collections.defaultdict(collections.Counter)
    for k in sorted(n)[1:-1]:                                               # (the first and the last second are cut)
        sec[where[k]].append(n[k])
    for a, b in zip(c.at, c.at[1:]):
        gaps[b[1]][b[0] - a[0]] += 1
    return sec, gaps


def main(argv):
    slow = int(argv[argv.index("--slow") + 1]) if "--slow" in argv else 0
    runs = [a for a in argv[2:] if a[0] != "-" and not a.isdigit()]
    if not runs:
        print(__doc__)
        return 2
    sec, gaps = collections.defaultdict(list), collections.defaultdict(collections.Counter)
    for run in runs:
        s, g = pace(argv[1], run, int("--opl" in argv), slow)
        print(run, {f: f"{min(v)}..{sum(v) / len(v):.1f}" for f, v in sorted(s.items())}, flush=True)
        for k in s:
            sec[k] += s[k]
        for k in g:
            gaps[k] += g[k]
    print("all:")
    for f in sorted(sec, key=lambda f: ORDER.index(f) if f in ORDER else 99):
        v = sorted(sec[f])
        print(f"  {f:14s} seconds {len(v):4d}: pictures a second: least {v[0]}, a tenth under {v[len(v) // 10]}, half under {v[len(v) // 2]}, mean {sum(v) / len(v):.1f} "
              f"| ticks between two pictures {dict(sorted(gaps[f].items()))}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
