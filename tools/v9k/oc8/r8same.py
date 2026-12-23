#!/usr/bin/env python3
"""r8same.py NEW OLD RUN... (oc8, 2026-12-23): round 8 by the keys of MAME's runs on two builds, the crowd's gate on: RoboCop, everybody's records, the explosions, both sides'
shots, his hits, the points and the sounds, tick by tick: the first tick that parts. For a step that changes where the rules run, and nothing of what they do.

How many pictures there are may differ: nothing of them is compared. His place is put right as MAME's where it parts (r8cmp.py's force), the same on both. A sound that is asked
for twice in one tick counts once: the second one is dropped while the first waits for its blank (msx/v9k/v9gate5.asm ebf3), so a quicker tick asks for it once.
As a module: play(prefix or Build, run, until, poke) -> a log; parts(a, b) -> {what: its first difference}"""
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
os.environ.setdefault("OC_RUNS", str(Path.home() / "msxports-work/v9k/oc1_runs/mame"))
sys.path[:0] = [str(HERE.parent / n) for n in ("oc4", "oc1", "oc2", "om4", "sim")]
import r8cmp  # noqa: E402
from machine import Build  # noqa: E402


def play(build, run, until=None, poke=None):
    build = build if isinstance(build, Build) else Build(build)
    r8cmp.RUN[0] = run
    return r8cmp.play(build.prefix, r8cmp.occom.J.Run(run).trace, force=True, gate=True, until=until, poke=poke, build=build)


def parts(a, b, until=None):
    """{what: (the first tick that parts, in how many, A's, B's)}; UNTIL: of a longer one only so much"""
    until, first = until or 10 ** 9, {}
    for k in "TOXIESW":                                                     # (by tick: he, the crowd, the explosions, his hits, the enemies' shots, his, who waits)
        x, y = getattr(a, k), getattr(b, k)
        d = [n for n in sorted(set(x) | set(y)) if n <= until and x.get(n) != y.get(n)]
        if d:
            first[k] = (d[0], len(d), x.get(d[0]), y.get(d[0]))
    for k in "YZMJQ":                                                       # (lists: the points, the sounds, ...)
        x, y = ([q for q in (sorted(set(v)) if k == "Z" else v) if not isinstance(q, tuple) or q[0] < until] for v in (getattr(a, k), getattr(b, k)))
        if x != y:
            i = next((i for i, (p, q) in enumerate(zip(x, y)) if p != q), min(len(x), len(y)))
            first[k] = (i, len(x), len(y), x[i:i + 2], y[i:i + 2])
    return first


def main(argv):
    if len(argv) < 4:
        print(__doc__)
        return 2
    bad = 0
    for run in argv[3:]:
        a, b = (play(p, run) for p in argv[1:3])
        d = parts(a, b)
        bad += bool(d) or a.end != b.end
        print(f"{run}: {len(a.T)} / {len(b.T)} ticks, {sum(map(len, a.O.values()))} records, {sum(map(len, a.E.values()))} shots, {len(set(a.Z))} sounds; ends '{a.end}' '{b.end}'; "
              f"notes {a.notes or '-'} {b.notes or '-'}:", "PARTS" if d else "THE SAME", *[f"\n   {k}: {str(v)[:420]}" for k, v in d.items()], flush=True)
    return int(bool(bad))


if __name__ == "__main__":
    sys.exit(main(sys.argv))
