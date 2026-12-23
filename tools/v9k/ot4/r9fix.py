#!/usr/bin/env python3
"""r9fix.py PREFIX RUN... (ot4, 2026-12-23): round 9's turrets, laser beams and spike (msx/fighters.inc, FAR28) beside a MAME run's of step ot1, played by its keys
(tools/v9k/ot4/r9cmp.py): every tick each one's picture and energy, and the ticks in which it is there on one side alone.
--force        his place put right where it parts (as r9cmp.py)
--show N       so many lines a run (12)
--to N         as far as tick N (the boss point)
--jobs N       runs side by side (3 at most)"""
import subprocess
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent)]
import r9cmp  # noqa: E402
from r9cmp import r8cmp  # noqa: E402

KIND = {0x17: "spike", 0x18: "beam", 0x1F: "turret"}


def main():
    a = sys.argv[1:]
    runs = [v for v in a[1:] if v[:2] == "n9"]
    opt = lambda k, d: int(a[a.index(k) + 1]) if k in a else d
    show, to, jobs = opt("--show", 12), opt("--to", 0), min(3, opt("--jobs", 1))
    if len(runs) > 1:
        live = []
        for r in runs + [None] * jobs:
            while live and (r is None or len(live) >= jobs):
                print(live.pop(0).communicate()[0], end="", flush=True)
            if r:
                rest = [v for i, v in enumerate(a[1:], 1) if v[:2] != "n9" and v != "--jobs" and a[i - 1] != "--jobs"]
                live.append(subprocess.Popen([sys.executable, "-I", __file__, a[0], r, *rest], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True))
        return 0
    for run in runs:
        tr, ours, names = r9cmp.trace(run), {}, {}

        def look(m, n):
            g = m.b.g
            if not names:
                names.update(r8cmp.fighters(m.b))
            row = {}
            for i in range(g["FF_SLOTS"]):
                r = m.peek(g["FF_OWN"] + i)
                if r in names:
                    f = [m.peek(g["FF_S"] + g["FF_LEN"] * i + j) for j in range(g["FF_LEN"])]
                    if not f[0] & 8:                                        # (bit 3: dead)
                        row[r] = f
            ours[n] = row
        lg = r9cmp.play(a[0], run, tr, force="--force" in a, poke=look, until=to or None)
        at = {v: k for k, v in names.items()}
        tot, bad, miss, extra = {}, {}, {}, {}
        for n in sorted(ours):
            if n not in tr or n == min(ours):                               # (what MAME made at its tick 1 is made in the port's first tick)
                continue
            his = {}
            for o in tr[n]["objs"].values():
                if o["type"] in KIND and not o["dying"]:
                    his[at.get((o["type"], o["x"], o["y"]), (o["type"], o["x"], o["y"]))] = o
            for r in sorted(set(his) | set(ours[n]), key=str):
                o, p = his.get(r), ours[n].get(r)
                t = KIND[o["type"] if o else names[r][0]]
                if o:
                    tot[t] = tot.get(t, 0) + 1
                if not p:
                    miss.setdefault((t, r), []).append(n)
                elif not o:
                    extra.setdefault((t, r), []).append(n)
                else:
                    for what, u, v in (("picture", o["frame"], p[3]), ("energy", o["energy"], p[4])):
                        if u != v and not (what == "energy" and t != "turret"):
                            bad.setdefault((t, r, what), []).append((n, u, v))
        n_ = lambda d, t: sum(len(v) for k, v in d.items() if k[0] == t)
        print(f"{run}: {lg.n} ticks" + (f"; ended: {lg.end}" if getattr(lg, "end", None) else "") + "; " + "; ".join(
            f"{t}s {tot.get(t, 0)} object-ticks, picture otherwise {sum(len(v) for k, v in bad.items() if k[0] == t and k[2] == 'picture')}, energy "
            f"{sum(len(v) for k, v in bad.items() if k[0] == t and k[2] == 'energy')}, not here {n_(miss, t)}, not there {n_(extra, t)}" for t in KIND.values()))
        out = [(v[0][0], f"  {k[0]} {k[1]} {names.get(k[1], '')} {k[2]} otherwise in {len(v)} ticks, first (tick, MAME, port) {v[:6]}") for k, v in bad.items()]
        out += [(v[0], f"  {k[0]} {k[1]} {names.get(k[1], '')} {w} in {len(v)} ticks: {v[0]}-{v[-1]}; MAME's table then holds {len(tr[v[0]]['objs'])} of its 30")
                for d, w in ((miss, "not in the port"), (extra, "not in MAME")) for k, v in d.items()]
        for _, s in sorted(out)[:show]:
            print(s)
    return 0


if __name__ == "__main__":
    sys.exit(main())
