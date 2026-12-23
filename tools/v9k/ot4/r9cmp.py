#!/usr/bin/env python3
"""r9cmp.py PREFIX RUN... (ot4, 2026-12-23): round 9 of the port with its whole crowd, played in the small machine (tools/v9k/sim) by the keys of a MAME run (step ot1's: $OT_RUNS, else
~/msxports-work/v9k/ot1_runs/mame), against that run, tick by tick: tools/v9k/oc4/r8cmp.py with round 9's map, types and places (that script says how it is done; its options are
tools/v9k/om4/r7cmp.py's: --force, --ep, --loss, --shots, --his, --sounds, --score, --expl, --die, --gate, --from, --to, --types, --show; and --no-slip).

It goes to the boss point (the camera held at 515): what comes after it is msx/ed25.asm's and msx/kid27.asm's (step ot5). --to N goes on. The crowd's gate is off (W8_OFF 1:
everybody at once, as in MAME) unless --gate.
--jobs N       runs side by side (3 at most)
--sum          a line a run, no more: the ticks, his place, the camera, the object-ticks the same in per cent
As a module: play(prefix, run, ...) -> r7cmp.Log; trace(run) -> MAME's ticks; boss(tr) -> the boss point's tick."""
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
os.environ["JY_RUNS"] = os.environ.get("OT_RUNS", str(Path.home() / "msxports-work/v9k/ot1_runs/mame"))
sys.path[:0] = [str(HERE.parent / "oc4")]
import r8cmp  # noqa: E402
from r8cmp import occom, r7cmp  # noqa: E402
from r8pilot import Course8  # noqa: E402
from r7pilot import Course  # noqa: E402

TYPES = {0x01, 0x02, 0x1C, 0x1D}


class Read9(Course8):
    """what the comparison reads: the crowd's places, the camera, his lift; no boss (step ot5's)"""

    def __init__(self, m, mode="idle", fill=False, shots=(), out=None):
        Course.__init__(self, m, mode, fill, shots, out)
        self.robots = []

    def read(self):
        Course.read(self)
        self.cy, self.riding, self.boss, self.robots = self.w("cam_y"), bool(self.m.peek("r_f236") & 0x10), None, []


r8cmp.ROUND[:], r8cmp.READER[0] = [9, 7], Read9


def trace(run):
    return occom.J.Run(run).trace


def boss(tr):
    """the first tick of the boss point ($FF8FB1): None, the run ends before it"""
    return next((n for n in sorted(tr) if tr[n]["bp"]), None)


def death(tr):
    """r7cmp.death with the deaths by TIME: (the tick that kills him, his new life's first tick)"""
    a = next((k for k in sorted(tr) if not int(str(tr[k]["en"]), 16) or tr[k]["st"] == 6), None)
    r8cmp.TIMEUP[0] = bool(a) and int(str(tr[a]["en"]), 16) > 0
    return a, a and next((k for k in sorted(tr) if k > a and int(str(tr[k]["en"]), 16) and tr[k]["st"] != 6), None)


r8cmp.death = r7cmp.death = death


def play(prefix, run, tr=None, until=None, **k):
    r8cmp.RUN[0] = run
    tr = tr or trace(run)
    b = boss(tr)
    return r8cmp.play(prefix, tr, until=until or (b - 1 if b else None), **k)


def main():
    a = sys.argv[1:]
    runs = [v for v in a[1:] if v[:2] == "n9" and "=" not in v]
    if "--jobs" in a:                                                       # (each run a process of its own, told in their order)
        i = a.index("--jobs")
        k, opts = min(3, int(a[i + 1])), [v for v in a[1:i] + a[i + 2:] if v not in runs]
        live = []
        for r in runs + [None] * k:
            while live and (r is None or len(live) >= k):
                print(live.pop(0).communicate()[0], end="", flush=True)
            if r:
                live.append(subprocess.Popen([sys.executable, "-I", __file__, a[0], r, *opts], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True))
        return 0
    if not runs:
        print(__doc__)
        return 2
    if "--no-slip" in a:
        a.remove("--no-slip")
        r8cmp.SLIP[0] = False
    tr = trace(runs[0])                                                     # (one run a process: --jobs)
    r8cmp.RUN[0] = runs[0]
    if "--sum" in a:
        g = [x for x in ("force", "gate", "die") if "--" + x in a]
        lg = play(a[0], runs[0], tr, **{x: True for x in g})
        ks = [n for n in sorted(lg.T) if n in tr]
        him = [n for n in ks if (lg.T[n]["x"], lg.T[n]["y"], lg.T[n]["st"]) != (tr[n]["x"], tr[n]["y"], tr[n]["st"])]
        cam = [n for n in ks if (lg.T[n]["cx"], lg.T[n]["cy"]) != (tr[n]["cx"], tr[n]["cy"])]
        s = r7cmp.compare(lg, tr, ks, TYPES)
        n, same, miss, extra = (sum(v[k] for v in s.values()) for k in ("ticks", "same", "missing", "extra"))
        print(f"{runs[0]:6s} {len(ks):5d} ticks; he or the camera otherwise in {len(set(him) | set(cam)):4d}, put right {len(lg.J):3d} times; {n:6d} object-ticks, the same {100 * same / max(1, n):5.1f} %, missing {miss}, extra {extra}; "
              f"{len(lg.H)} slips" + (f"; {lg.end}" if lg.end else "") + (f"; notes {lg.notes[:200]}" if lg.notes else ""))
        return 0
    if "--to" not in a:
        b = boss(tr)
        if b:
            a += ["--to", str(b - 1)]
    sys.argv[1:] = a
    r7cmp.play, r7cmp.TYPES = r8cmp.play, TYPES
    return r7cmp.main()


if __name__ == "__main__":
    sys.exit(main())
