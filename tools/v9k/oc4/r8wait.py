#!/usr/bin/env python3
"""r8wait.py PREFIX [RUN...] [--off] [--jobs N] [--who] [--sprites] (oc4, 2026-12-23): what round 8's crowd gate (msx/v9k/v9gate8.inc) holds, where and how long, and how full the lines are with it. The port
plays by the keys of MAME's runs (tools/v9k/oc4/r8cmp.py, his place put right at every parting, the gate on; --off: everybody at once, as in the arcade).

It tells, by his floor (P the boss point, R the fight): the ticks, those in which somebody waits whose floor is in the window, how many people and robots the window shows, those with a line over
16 sprites of what never gives way (the HUD, RoboCop, the cages, the pickups, the crate, everybody of the crowd, a flame's two sprites apart) and of everything (flames, shots, bombs, explosions), with
the most; then each record that waited: from which tick to which, on which floor (--who; "never": he had gone on). A record that comes in inside the window, but at its door, is a fault: exit 1.

The sprites by line are tools/v9k/oc4/r8rows.py's; --sprites: a build in which POWER is five sprites on every floor (from before step oc7).
As a module: course(prefix, run, gate) -> Wait."""
import collections
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import r8cmp  # noqa: E402
from r8cmp import occom  # noqa: E402
import r8rows  # noqa: E402
from r8rows import FLOORS, bottom, comes_wrong, lines, place  # noqa: E402

RUNS = "n8n n8q n8u n8r n8l n8p n8t n8b n8f n8ka".split()


class Wait:
    """T {n: (his floor, waiting [(record, refusals)], those of them whose floor the window shows, the crowd shown, the lines' most that stays, the most of all)}, R {record: [first tick, last, came]},
    B [faults], log"""

    def __init__(self):
        self.T, self.R, self.B, self.log = {}, {}, [], None


def course(prefix, run, gate=True):
    w, tr = Wait(), {}
    r8cmp.RUN[0] = run
    tr = occom.J.Run(run).trace
    side, last = {}, {}

    def poke(m, n):
        g = m.b.g
        if "recs" not in last:
            at = m.peek("st_sbank") * 8192
            last["recs"] = [m.b.rom[at + 17 * k:at + 17 * k + 17] for k in range(m.peek("st_sn"))]
        a, k = g["W5_L"], m.peek("W7_N")
        side[n] = ([(m.peek(a + i) & 127, m.peek(a + g["W5_M"] + i)) for i in range(k)], [(m.peek(g["LF_RAM"] + g["LF_LEN"] * i + 2, 2), m.peek(g["LF_RAM"] + g["LF_LEN"] * i + 4, 2)) for i in range(6)],
                   m.peek("ED_PH") >= 2, [i for i in range(5) if m.peek(g["H_BLK"] + g["SDO_ST"] + i)])

    w.log = lg = r8cmp.play(prefix, tr, force=True, gate=gate, poke=poke)
    recs = last["recs"]
    here = {}
    for n in sorted(side):
        if n not in lg.T:
            continue
        t, (q, lifts, fight, solids) = lg.T[n], side[n]
        cx, cy = t["cx"] + (0 if t["cx"] >= 256 else 256), t["cy"]
        hud = bottom(cy, fight)
        shots = [(s[3] | s[4] << 8, s[6] | s[7] << 8, s[0] in (2, 3) and s[1]) for s in lg.E[n]]
        stay, both, shown = lines(cx, cy, t["y"], lifts, hud, solids, lg.O[n], shots, [(x, y) for _, x, y in lg.X[n]])
        floor = next((i + 1 for i, y in enumerate(FLOORS) if t["y"] > y - 56), 7)
        seen = [k for k, _ in q if -8 < place(recs[k])[1] - cy - 36 < 260]
        w.T[n] = ("R" if t["ed"] >= 2 else "P" if t["ed"] else f"{floor}F", q, seen, shown, stay, both)
        now = {k for k, _ in q}
        for k in now:
            w.R.setdefault(k, [n, n, None])[1] = n
        for k in set(here) - now:                                           # come: where is he?
            w.R[k][2] = n
            bad = comes_wrong(recs[k], k, [o for o in lg.O[n] if o.type == recs[k][0] and abs(o.y - place(recs[k])[1]) < 30 and o.slot not in here[k]], cx)
            if bad:
                w.B.append(f"{bad} at tick {n}, camera ({cx}, {cy})")
        here = {k: {o.slot for o in lg.O[n]} for k in now}
    w.recs = recs
    return w


def tell(run, w, who=True):
    out = [f"{run}: {len(w.T)} ticks" + (f"; {w.log.end}" if w.log.end else "") + (f"; notes {w.log.notes}" if w.log.notes else "")]
    by = collections.defaultdict(list)
    for n, r in w.T.items():
        by[r[0]].append(r)
        by["all"].append(r)
    for f in [k for k in ("1F", "2F", "3F", "4F", "5F", "6F", "7F", "P", "R", "all") if k in by]:
        r = by[f]
        k = len(r)
        out.append(f"  {f:4s}{k:6d} ticks; somebody waits {sum(1 for q in r if q[2]) / k:6.1%}, the most {max(len(q[2]) for q in r)}; shown {sum(q[3] for q in r) / k:4.2f}; over 16 of what stays {sum(q[4] > 16 for q in r) / k:6.1%}, "
                   f"the most {max(q[4] for q in r)}; of all {sum(q[5] > 16 for q in r) / k:6.1%}, the most {max(q[5] for q in r)}")
    if who:
        for k in sorted(w.R):
            a, b, c = w.R[k]
            r = w.recs[k]
            out.append(f"  record {k + 1}: ${r[0]:02X} of y {r[8] | r[9] << 8}, waits from tick {a} to {c or 'the end, never in'} ({(c or b) - a} ticks)")
    return out + ["  FAULT: " + b for b in w.B]


def main():
    a = sys.argv[1:]
    off, who = "--off" in a, "--who" in a
    if "--sprites" in a:
        r8rows.POWER[:] = 0, 0
    jobs = int(a[a.index("--jobs") + 1]) if "--jobs" in a else 1
    prefix, runs = a[0], [v for v in a[1:] if v[:2] == "n8"] or RUNS
    if len(runs) > 1:
        live, bad = [], 0
        for r in runs + [None] * jobs:
            while live and (r is None or len(live) >= min(3, jobs)):
                p = live.pop(0)
                print(p.communicate()[0], end="", flush=True)
                bad |= p.returncode
            if r:
                live.append(subprocess.Popen([sys.executable, "-I", __file__, prefix, r] + ["--off"] * off + ["--who"] * who + ["--sprites"] * ("--sprites" in a), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True))
        return bad
    w = course(prefix, runs[0], not off)
    print("\n".join(tell(runs[0], w, who)))
    return bool(w.B)


if __name__ == "__main__":
    sys.exit(main())
