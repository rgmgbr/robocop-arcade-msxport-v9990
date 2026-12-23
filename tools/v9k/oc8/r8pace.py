#!/usr/bin/env python3
"""r8pace.py PREFIX RUN... [--opl] (oc8, 2026-12-23): how many pictures a second round 8 shows, by floor: over every thirty ticks (a second of the game, whose ticks keep their own
pace), the crowd's gate on; and how many ticks go by between two pictures. RUN: a MAME run of step oc1's (n8q ...), or a course of tools/v9k/oc2/r8pilot.py.
The small machine (tools/v9k/sim) counts the R800's fetches from the cartridge and its RAM by the turbo R's own figures; no real machine has been measured on this round."""
import collections
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "oc2b"))
import r8pix  # noqa: E402

TOPS = ((7, 260), (6, 390), (5, 520), (4, 648), (3, 776), (2, 904), (1, 9999))              # (a floor, the camera's y under it)


class Pace(r8pix.Check):
    def look(self, p, frames):
        cam = (p.w(self.L["cam_x"]) + 256, p.w(self.L["cam_y"]))
        self.at.append((p.tick, next(k for k, t in TOPS if cam[1] <= t), bool(p.e(self.S["M4_AR"])[0])))
        self.res.append((p.n, p.tick, cam, 0, None, len(frames), 0, 0, ""))


def pace(prefix, run, opl=0):
    """({(floor, in the fight): [pictures in each second]}, {the same: {ticks between two pictures: how often}})"""
    c = Pace(prefix)
    c.at = []
    c.play(run, gate=True, opl=opl) if run.startswith("n8") else c.course(run, opl=opl)
    n, where = collections.Counter(q[0] // 30 for q in c.at), {q[0] // 30: q[1:] for q in c.at}
    sec, gaps = collections.defaultdict(list), collections.defaultdict(collections.Counter)
    for k in sorted(n)[1:-1]:                                               # (the first and the last second are cut)
        sec[where[k]].append(n[k])
    for a, b in zip(c.at, c.at[1:]):
        gaps[b[1:]][b[0] - a[0]] += 1
    return sec, gaps


def main(argv):
    runs = [a for a in argv[2:] if a[0] != "-"]
    if not runs:
        print(__doc__)
        return 2
    sec, gaps = collections.defaultdict(list), collections.defaultdict(collections.Counter)
    for run in runs:
        s, g = pace(argv[1], run, int("--opl" in argv))
        print(run, {f"{f}F{' fight' if r else ''}": f"{min(v)}..{sum(v) / len(v):.1f}" for (f, r), v in sorted(s.items())}, flush=True)
        for k in s:
            sec[k] += s[k]
        for k in g:
            gaps[k] += g[k]
    print("all:")
    for (f, r), v in sorted(sec.items()):
        v.sort()
        print(f"  {f}F{' fight' if r else '':6s} seconds {len(v):4d}: pictures a second: least {v[0]}, a tenth under {v[len(v) // 10]}, half under {v[len(v) // 2]}, mean {sum(v) / len(v):.1f} "
              f"| ticks between two pictures {dict(sorted(gaps[f, r].items()))}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
