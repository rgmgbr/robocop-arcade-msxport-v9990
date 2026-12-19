#!/usr/bin/env python3
"""nfbar.py: his shots at the bar $11 of map 3's top floor, weapon by weapon, and the crates and drums weapon 3 strikes past the
view's edge (what step nf1's survey left open at first; 2026-12-19).

    nfbar.py RUN [RUN ...]

1. Every shot he fires to the right at the bar, on its floor: its weapon, where it began and where it was seen last, whether it passed the bar,
   the bar's frame (0 and 1: up, 5: down) and energy in the tick before and the least after it, whether the armour's sound $1D came.
2. Every crate or drum whose hit bit (+0 bit 5) outlasts the tick that set it: its place against the camera when it is struck and when it goes,
   the ticks between, the points of those ticks. $1A59C pays a struck solid's points every tick, and $19FAE breaks it only from 16 px left of
   the view to 273 px right of its left edge, so one struck outside that range goes on paying."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nfcom import J  # noqa: E402

BAR, LEFT, RIGHT = 0x11, -16, 0x111     # solid_draw $19FAE: camera - 16 <= x < camera + 273


def raw(run):
    """{tick: (his shots {slot: (x, y, weapon)}, the solids {slot: (flags, type, x, y)}, the sounds, the score)} from trace.txt"""
    out, score = {}, 0
    for ln in open(run.dir / "trace.txt"):
        if not ln.startswith("T "):
            continue
        t = int(ln.split()[1])
        shots = {int(p[0]): (int(p[1]), int(p[2]), int(p[3][2:4], 16)) for p in
                 (e.split() for e in re.search(r"\| H (.*?) \| C", ln)[1].split(";")) if p}
        solids = {int(p[0]): (int(p[1], 16), int(p[2], 16), int(p[3]), int(p[4])) for p in
                  (e.split() for e in re.search(r"\| C (.*?) \| S", ln)[1].split(";")) if p}
        out[t] = (shots, solids, re.search(r"\| S (.*?) \| E", ln)[1].split())
    return out


def points(run):
    """{tick: the points won in it}, from timeline.txt"""
    p = {}
    for ln in open(run.dir / "timeline.txt"):
        c = ln.rstrip("\n").split("\t")
        if len(c) > 4 and c[3] == "score":
            m = re.match(r"\+(\d+)", c[4])
            if m:
                p[int(c[0])] = p.get(int(c[0]), 0) + int(m[1])
    return p


def bar_of(q):
    return next((o for o in q["objs"].values() if o["type"] == BAR), None)


def main(names):
    if not names:
        sys.exit(__doc__)
    for name in names:
        run = J.Run(name)
        tr, rw, pt = run.trace, raw(run), points(run)
        ticks = sorted(rw)
        print(f"{name}: his shots at the bar")
        live, done = {}, []
        for t in ticks:
            q, b = tr[t], bar_of(tr[max(t - 1, ticks[0])])          # (the trace is read at the tick's end: the bar before it)
            for s, (x, y, w) in rw[t][0].items():
                v = live.get(s)
                if v is None or x < v["x"]:
                    if v:
                        done.append(v)
                    live[s] = v = {"w": w, "from": (t, x, y), "e0": b and b["energy"], "bar": b and (b["x"], b["y"]), "floor": abs(q["y"] - 496) < 8,
                                   "frame": b and b["frame"], "right": x > q["x"]}
                v.update(x=x, y=y, t=t)
            for s in [s for s in live if s not in rw[t][0]]:
                done.append(live.pop(s))
        n = 0
        for v in sorted(done + list(live.values()), key=lambda v: v["from"]):
            t0, x0, _ = v["from"]
            if not v["bar"] or not v["floor"] or not v["right"] or not v["bar"][0] - 144 < x0 < v["bar"][0] + 16:
                continue
            n += 1
            last = v["t"] + 1
            at = [bar_of(tr[t]) for t in range(t0, min(last + 2, ticks[-1]) + 1)]
            e1 = min((b["energy"] for b in at if b), default=0)
            d1 = any("1d" in rw[t][2] for t in range(t0, last + 1) if t in rw)
            print(f"   tick {t0}: weapon {v['w']} from x {x0}, last seen at x {v['x']} (tick {v['t']}): {'past' if v['x'] > v['bar'][0] + 16 else 'stopped at'} the bar at {v['bar']}, "
                  f"frame {v['frame']}; its energy {v['e0']} to {e1}; $1D {'yes' if d1 else 'no'}")
        if not n:
            print("   none")
        print(f"{name}: crates and drums struck and not broken in the same tick")
        struck, n = {}, 0
        for t in ticks:
            now = {s: c for s, c in rw[t][1].items() if c[0] & 0x20}
            for s, c in now.items():
                if s not in struck or struck[s][1][1:] != c[1:]:
                    struck[s] = (t, c, tr[t]["cx"])
            for s in [s for s in struck if s not in now]:
                t0, c, cx = struck.pop(s)
                out = not LEFT <= c[2] - cx < RIGHT
                n += 1
                print(f"   type ${c[1]:X} at ({c[2]}, {c[3]}): struck at tick {t0}, {c[2] - cx} px from the view's left edge ({'outside' if out else 'inside'} the range that breaks), gone at {t}, "
                      f"{c[2] - tr[t]['cx']} px from it: {t - t0} ticks; all the points of those ticks: {sum(pt.get(k, 0) for k in range(t0, t + 1))}")
        for s, (t0, c, cx) in struck.items():
            n += 1
            print(f"   type ${c[1]:X} at ({c[2]}, {c[3]}): struck at tick {t0}, still there at the run's end")
        if not n:
            print("   none")


if __name__ == "__main__":
    main(sys.argv[1:])
