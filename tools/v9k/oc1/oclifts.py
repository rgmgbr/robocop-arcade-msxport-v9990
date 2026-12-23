#!/usr/bin/env python3
"""oclifts.py: the lifts, the places and the palette of map 6 in play (section a of step oc1's survey, 2026-12-23).

    oclifts.py RUN [RUN ...]

1. The cages in the sprite lists (the owner "l"): their cells, the places (world), how many are on one picture, their steps a tick
   with RoboCop on them and without him; RoboCop's own steps on a lift; how long each ride takes.
2. The camera's largest steps a tick, up and down.
3. The palette's writes after the round's first ticks (jy_pal.txt).
4. The places of every object that stands on the grid, modulo 8 and 16, over all ticks."""
import collections
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from occom import J  # noqa: E402

FLOORS = (1248, 1136, 1008, 880, 752, 624, 480)


COLS = ((721, 0), (737, 0), (273, 1), (289, 1))       # the lifts' two columns of cells at the right and at the left


def cages(run, t, tr):
    """[(x of the left column, y of the top, cells)] of the cages in the list, in the world: two columns of five cells each"""
    by = collections.defaultdict(dict)
    for code, pal, fx, fy, x, y, i, ow in J.spr_cells(run.ticks[t][2], run.own[t][1]):
        if ow == "l":
            dx, side = min(((x + tr["cx"] - c + 256) % 512 - 256, k) for c, k in COLS if (x + tr["cx"] - c) % 512 == 0)
            by[side][(y - 28 + 160) % 512 - 160 + 28 + tr["cy"], x % 512] = code            # (the list's places are modulo 512)
    out = []
    for side, v in by.items():
        v = sorted(v.items())
        while v:
            y0 = v[0][0][0]
            c = [q for q in v if q[0][0] < y0 + 80]
            v = v[len(c):]
            out.append(((721, 273)[side], y0, c))
    return out


def shown(q, tr):
    return -32 < q[0] - tr["cx"] < 256 and -80 < q[1] - tr["cy"] - 28 < 212            # layout A's window: the arcade's lines 28-239


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    n, xs, shape, ride, alone, his, rest = (collections.Counter() for _ in range(7))
    cam, rides, far = collections.Counter(), [], {}
    for name in argv[1:]:
        run = J.Run(name)
        prev, up = None, None
        for t in sorted(run.ticks):
            tr = run.trace.get(t)
            if tr is None or t not in run.own or t < 2:
                continue
            c = cages(run, t, tr)
            on = [q for q in c if shown(q, tr)]
            n[len(on)] += 1
            for x0, y0, v in on:
                xs[x0] += 1
                shape[len(v)] += 1
                rest[x0, y0] += 1
            if prev:
                pt, ptr, pc = prev
                dx, dy = tr["cx"] - ptr["cx"], tr["cy"] - ptr["cy"]
                if t == pt + 1:
                    cam["x", dx] += 1
                    cam["y", dy] += 1
                    riding = tr["y"] not in FLOORS and ptr["st"] == tr["st"] == 0 and min(abs(tr["x"] - 736), abs(tr["x"] - 288)) < 40
                    if riding:
                        his[tr["y"] - ptr["y"]] += 1
                    for q in c:
                        o = min((o for o in pc if o[0] == q[0] and abs(q[1] - o[1]) < 16), key=lambda o: abs(q[1] - o[1]), default=None)
                        if o and q[1] != o[1]:
                            (ride if riding and abs(tr["x"] - q[0] - 15) < 40 else alone)[q[1] - o[1]] += 1
            if tr["y"] in FLOORS and tr["st"] != 1:
                if up and up[1] != tr["y"] and t - up[0] < 200 and abs(tr["x"] - up[2]) < 60 and up[3]:
                    rides.append((name, up[1], tr["y"], up[2], t - up[0], round(tr["time"] - up[4], 2)))
                up = [t, tr["y"], tr["x"], False, tr["time"]]
            elif up and tr["st"] == 0:
                up[3] = True
            prev = (t, tr, c)
        late = [ln.split() for ln in open(run.dir / "jy_pal.txt") if ln.split()[1].lstrip("-").isdigit() and int(ln.split()[1]) > 1]
        far[name] = sorted({int(q[1]) for q in late})
    print("1. the cages on one picture, ticks:", dict(sorted(n.items())))
    print("   the left column's x: ticks", dict(xs.most_common()))
    print("   the cells of a cage: ticks", dict(shape.most_common(4)))
    print("   the places where a cage stands longest (left column's x, top row's y): ticks", dict(rest.most_common(12)))
    print("   a cage's steps a tick with RoboCop on it (down is +):", dict(ride.most_common(8)), "; without him:", dict(alone.most_common(8)))
    print("   RoboCop's own steps a tick between two floors on a lift:", dict(his.most_common(8)))
    print(f"   from floor to floor: {len(rides)}: ticks (seconds):", ", ".join(f"{r[0]} {r[1]}>{r[2]} at x {r[3]}: {r[4]} ({r[5]} s)" for r in rides[:22]))
    for a in "xy":
        print(f"2. the camera's steps a tick, {a}:", {k[1]: v for k, v in sorted(cam.items(), key=lambda q: -q[1]) if k[0] == a and k[1]})
    print("3. palette writes after tick 1, their ticks:", far)
    pl = collections.defaultdict(collections.Counter)
    for name in argv[1:]:
        for tr in J.Run(name).trace.values():
            for o in tr["objs"].values():
                pl[o["type"], o["v"]][o["x"] % 16, o["y"] % 16] += 1
    print("4. the places modulo 16 by type and variant (ticks), the types of at most 3 places:")
    for k, v in sorted(pl.items()):
        if len(v) <= 3:
            print(f"   ${k[0]:02X} v{k[1]}: {dict(v)}")


if __name__ == "__main__":
    main(sys.argv)
