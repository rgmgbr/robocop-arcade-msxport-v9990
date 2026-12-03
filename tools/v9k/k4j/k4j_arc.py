#!/usr/bin/env python3
"""tools/v9k/k4j/k4j_arc.py (K4j, 2026-12-03): what the arcade does with given spawn records, from a mamewalk trace.

    k4j_arc.py MAMEDIR REC [REC ...]

MAMEDIR/trace.txt (tools/mamewalk.lua: "T tick ... | cam X Y | ... | O slot type variant x y ...;... | ... | E
+slot:type.variant@x,y/recN"). For each record: its spawn tick, slot, type, x, y and the camera then; the ticks its
object is on the screen (any part of its anchor within the 256 x 240 view: x - camX in -16..271, y - camY in 0..271);
the tick its slot is free or taken by another object (gone). Also the tick the camera first reaches the fight
(1536: msx/equ.inc CAM_MAX 1280 + 256) and the objects alive then.
"""
import re
import sys


def main(argv):
    mdir, recs = argv[1], {int(r) for r in argv[2:]}
    live = {}      # slot -> rec being followed
    info = {}
    fight = None
    for line in open(mdir + "/trace.txt"):
        if not line.startswith("T "):
            continue
        tick = int(line.split()[1])
        m = re.search(r"\| cam (\d+) (\d+) ", line)
        cx, cy = (int(m.group(1)), int(m.group(2))) if m else (0, 0)
        om = re.search(r"\| O ([^|]*)\|", line)
        objs = {}
        if om:
            for o in om.group(1).split(";"):
                p = o.split()
                if len(p) >= 5:
                    objs[int(p[0])] = (p[1], int(p[3]), int(p[4]))
        if fight is None and cx >= 1536:
            fight = (tick, sorted((s, v[0], v[1], v[2]) for s, v in objs.items()))
        for slot, ty, var, x, y, rec in re.findall(r"\+(\d+):([0-9a-f]{2})\.(\d+)@(-?\d+),(-?\d+)/rec(\d+)", line):
            slot, rec = int(slot), int(rec)
            for s, r in list(live.items()):
                if s == slot:
                    info[r]["gone"] = tick
                    del live[s]
            if rec in recs and rec not in info:
                info[rec] = dict(t=tick, slot=slot, ty=ty, var=var, x=x, y=y, cam=(cx, cy), on=None, off=None, gone=None)
                live[slot] = rec
        for s, r in list(live.items()):
            d = info[r]
            if s not in objs or objs[s][0] != d["ty"]:
                if tick > d["t"]:
                    d["gone"] = tick
                    del live[s]
                continue
            _, x, y = objs[s]
            if -16 <= x - cx < 272 and 0 <= y - cy < 272:
                d["on"] = d["on"] if d["on"] is not None else tick
                d["off"] = tick
    for r in sorted(recs):
        d = info.get(r)
        if d is None:
            print(f"rec{r}: never spawned in the trace")
            continue
        print(f"rec{r} ${d['ty']}.{d['var']} spawn tick {d['t']} slot {d['slot']} at {d['x']},{d['y']} cam {d['cam'][0]},"
              f"{d['cam'][1]}; on the screen {d['on']}-{d['off']}; gone {d['gone']}")
    if fight:
        print(f"the camera at its end (1536) at tick {fight[0]}; alive then: " +
              " ".join(f"{s}:${t}@{x},{y}" for s, t, x, y in fight[1]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
