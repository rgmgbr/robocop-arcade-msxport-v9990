#!/usr/bin/env python3
"""r9snd.py PREFIX RUN... (ots, 2026-12-24): round 9's sounds in the port beside the arcade's, command by command: tools/v9k/om4/r7snd.py, its options and its columns, on the runs of round 9
(step ot1's: $OT_RUNS, else ~/msxports-work/v9k/ot1_runs/mame). The way to the boss point is played as tools/v9k/ot4/r9cmp.py does it, the fight, the rescue and the talk as tools/v9k/ot5/fight9.py does
(its RUNS: ED-209's energy, the kidnapper's walk and his place as MAME had them), up to the round's end. The runs in which he dies (n9d*, n9go) are played with his death.
Beside r7snd's options:
--jobs N   N processes of a run each (3 at most), a table a run
As a module: heard(prefix, run, rom, ...) as r7snd's."""
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "ot5"), str(HERE.parent / "ot4"), str(HERE.parent / "om4"), str(HERE.parent / "sim")]
import r9cmp  # noqa: E402  (first: it gives r7cmp the runs of round 9)
import fight9  # noqa: E402
import r7snd  # noqa: E402
from r9cmp import r7cmp, r8cmp  # noqa: E402

FIGHTS = set(fight9.RUNS)
r8cmp.Machine = r7snd.Ear
NOW, PLAY = [None], r9cmp.play


def play(prefix, tr, gate=False, opl=1, noise=0, build=None, die=False):
    run, how = NOW[0], dict(gate=gate, opl=opl, noise=noise)
    if run in FIGHTS:
        r9cmp.play = lambda pre, r, t=None, until=None, **k: PLAY(pre, r, t, until=until, **{**k, **how})
        try:
            return fight9.playback(prefix, run, build=build).lg
        finally:
            r9cmp.play = PLAY
    r8cmp.RUN[0] = run
    new = r7cmp.CUT[0] = r9cmp.death(tr)[1] if die else None
    if new:                                                     # (his new life's gun draw, on which the port does not stand still, left out on both sides)
        tr = {r7cmp.at(n): q for n, q in tr.items() if r7cmp.at(n)}
    return PLAY(prefix, run, tr, die=die, build=build, **how)


def heard(prefix, run, *a, **k):
    NOW[0] = run
    return HEARD(prefix, run, *a, **k)


HEARD, r7snd.heard, r7cmp.play = r7snd.heard, heard, play
capture, arcade, Rom = r7snd.capture, r7snd.arcade, r7snd.Rom


def main():
    a = sys.argv[1:]
    if "--jobs" not in a:
        return r7snd.main()
    i = a.index("--jobs")
    n = min(3, int(a[i + 1]))
    del a[i:i + 2]
    runs = [x for x in a if x[:2] == "n9"]
    rest, live, bad = [x for x in a if x not in runs], [], 0
    for r in runs + [None] * n:
        while live and (r is None or len(live) >= n):
            p = live.pop(0)
            print(p.communicate()[0], end="", flush=True)
            bad |= p.returncode != 0
        if r:
            live.append(subprocess.Popen([sys.executable, "-I", os.path.abspath(__file__), rest[0], r, *rest[1:]], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True))
    return bad


if __name__ == "__main__":
    sys.exit(main())
