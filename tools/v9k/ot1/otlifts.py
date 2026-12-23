#!/usr/bin/env python3
"""otlifts.py: the lifts, the camera, the places and the palette of map 7 in play (section a of step ot1's survey, 2026-12-23),
after oc1's oclifts.py.

    otlifts.py RUN [RUN ...]

1. The cages in the sprite lists (the owner "l"): their cells, the places (world), how many are on one picture, their steps a tick
   with RoboCop on them and without him; RoboCop's own steps on a lift; how long each ride takes, the long lift's stops.
2. The camera: its steps a tick, the locks ($FF8FA9), its places at the boss point, in the fight and after it, how many ticks it takes
   to x 768; the back layer's place against the camera's (the skyline).
3. The palette's writes after the round's first ticks (jy_pal.txt).
4. The places of every object that stands on the grid, modulo 8 and 16, over all ticks; $25's modulo 16 and the camera's then."""
import collections
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from otcom import J, stretch  # noqa: E402

FLOORS = (1760, 1648, 1520, 1392, 1264, 1136, 1008, 880, 752, 624, 480)
LIFTS = (480, 288, 384)                 # the lifts' x: a cage is two columns of five cells, from x - 15 and x + 1


def cages(run, t, tr):
    """[(the lift's x, y of the top, cells)] of the cages in the list, in the world"""
    by = collections.defaultdict(dict)
    for code, pal, fx, fy, x, y, i, ow in J.spr_cells(run.ticks[t][2], run.own[t][1]):
        if ow == "l":
            for c in LIFTS:
                for k in (0, 1):
                    if (x + tr["cx"] - (c - 15 + 16 * k)) % 512 == 0:       # (the list's places are modulo 512)
                        by[c][(y - 28 + 160) % 512 - 160 + 28 + tr["cy"], k] = (code, pal)
    out = []
    for c, v in by.items():
        v = sorted(v.items())
        while v:
            y0 = v[0][0][0]
            q = [e for e in v if e[0][0] < y0 + 80]
            v = v[len(q):]
            out.append((c, y0, q))
    return out


def shown(q, tr):
    return -32 < q[0] - 15 - tr["cx"] < 256 and -80 < q[1] - tr["cy"] - 28 < 212      # layout A's window: the arcade's lines 28-239


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    n, xs, shape, ride, alone, his, rest = (collections.Counter() for _ in range(7))
    cam, rides, far, locks, fight, after, sky, stops, b25 = collections.Counter(), [], {}, collections.defaultdict(list), {}, {}, collections.Counter(), collections.Counter(), collections.Counter()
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
                shape[tuple(sorted({hex(e[1][0]) for e in v}))[0::9], len(v)] += 1
                rest[x0, y0] += 1
            if prev:
                pt, ptr, pc = prev
                dx, dy = tr["cx"] - ptr["cx"], tr["cy"] - ptr["cy"]
                if t == pt + 1:
                    cam["x", dx] += 1
                    cam["y", dy] += 1
                    riding = ptr["st"] == tr["st"] == 0 and tr["y"] != ptr["y"] and min(abs(tr["x"] - x) for x in LIFTS) < 40
                    if riding:
                        his[tr["y"] - ptr["y"]] += 1
                    for q in c:
                        o = min((o for o in pc if o[0] == q[0] and abs(q[1] - o[1]) < 16), key=lambda o: abs(q[1] - o[1]), default=None)
                        if o and q[1] != o[1]:
                            (ride if riding and abs(tr["x"] - q[0]) < 40 else alone)[q[1] - o[1]] += 1
                k = (tr["lk"], tr["lk2"])
                if not locks[name] or locks[name][-1][1] != k:
                    locks[name].append((t, k, tr["cx"], tr["cy"], tr["x"], tr["y"]))
            if tr["y"] in FLOORS and tr["st"] != 1:
                if up and up[1] != tr["y"] and t - up[0] < 260 and abs(tr["x"] - up[2]) < 60 and up[3]:
                    rides.append((name, up[1], tr["y"], up[2], t - up[0], round(tr["time"] - up[4], 2)))
                if up and up[1] == tr["y"]:
                    stops[tr["y"]] += 1
                up = [t, tr["y"], tr["x"], False, tr["time"]]
            elif up and tr["st"] == 0:
                up[3] = True
            s = stretch(tr)
            if tr["bp"]:
                b = [o for o in tr["objs"].values() if o["type"] == 0x25]
                if b:
                    b25[b[0]["x"] % 16, b[0]["y"] % 16, b[0]["face"], tr["cx"] % 8] += 1
                    fight.setdefault(name, collections.Counter())[tr["cx"], tr["cy"]] += 1
                elif tr["bseq"] >= 5 and tr["t02"] == 0:
                    after.setdefault(name, []).append((t, tr["cx"], tr["x"]))
            if s in ("TR", "P", "E", "X", "K", "T"):
                f = run.first_frame(t)
                if f is not None:
                    sky[int(run.bx[f]) - 256 - (int(run.fx[f]) - 256) / 4, int(run.by[f]) - int(run.fy[f])] += 1
            prev = (t, tr, c)
        late = [ln.split() for ln in open(run.dir / "jy_pal.txt") if ln.split()[1].lstrip("-").isdigit() and int(ln.split()[1]) > 1]
        far[name] = sorted({int(q[1]) for q in late})
    print("1. the cages on one picture, ticks:", dict(sorted(n.items())))
    print("   the lift's x: ticks", dict(xs.most_common()))
    print("   the cells of a cage (first and last codes, how many): ticks", dict(shape.most_common(4)))
    print("   the places where a cage stands longest (the lift's x, its top row's y): ticks", dict(rest.most_common(16)))
    print("   a cage's steps a tick with RoboCop on it (down is +):", dict(ride.most_common(8)), "; without him:", dict(alone.most_common(8)))
    print("   RoboCop's own steps a tick on a lift:", dict(his.most_common(8)))
    by = collections.defaultdict(collections.Counter)
    for r in rides:
        by[r[1], r[2]][r[4], r[5]] += 1
    print(f"   from floor to floor ({len(rides)}): from > to: (ticks, seconds): how often:", "; ".join(f"{a} > {b}: {dict(c.most_common(3))}" for (a, b), c in sorted(by.items(), reverse=True)))
    for a in "xy":
        print(f"2. the camera's steps a tick, {a}:", {k[1]: v for k, v in sorted(cam.items(), key=lambda q: -q[1]) if k[0] == a and k[1]})
    for name in list(locks)[:3]:
        print(f"   {name}: the locks ($FF8FA9 $FF8FAB): tick, locks, camera, RoboCop:", locks[name])
    print("   the camera in the fight (x, y): ticks:", {k: dict(v) for k, v in fight.items()})
    print("   after $25's end: free at tick, camera; the tick it stands at 768:", {k: (v[0], next(((t, x) for t, c, x in v if c >= 768), None)) for k, v in after.items()})
    print("   the back layer against the front's on the top row (back x - 256 - (front x - 256) / 4, back y - front y): ticks:", dict(sky.most_common(8)))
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
    print("   $25 (x mod 16, y mod 16, facing, camera x mod 8): ticks:", dict(b25.most_common(40)))


if __name__ == "__main__":
    main(sys.argv)
