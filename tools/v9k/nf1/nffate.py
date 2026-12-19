#!/usr/bin/env python3
"""nffate.py: what becomes of every record of map 3, run by run, and what the two floors do (step nf1's rules.md; 2026-12-19).

    nffate.py RUN [RUN ...]

1. By record: the runs that made it, its place against RoboCop's floor, the floors (the y of his feet) it stood on, its end: killed,
   or gone and on which side of layout A's window it was then.
2. Those who changed floor: up or down, where (x, y before and after), by a jump, a fall or a flight.
3. The enemies' shots: by type, how many passed a cell of the layer that holds RoboCop up (the ground's bit 7) and went on; how many hit
   him from another floor.
4. The spawner by RoboCop's floor: how many were made on his floor, above and below it, and how many of the others ever came to his.
5. The doorways: every thug $01 that comes out of one (made with the action $FF or $FE), how long he is not drawn, when he walks."""
import collections
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nfcom import J, PEOPLE, stretch  # noqa: E402

FLOORS = (480, 496, 624, 752, 880, 992)
SPAWN = re.compile(r"record (\d+) \(\$\w+\) \$(\w+) v(\d+) at \((-?\d+), (-?\d+)\) trigger \((-?\d+), (-?\d+)\) slot (\d+)")


def floor(y):
    for f in FLOORS:
        if y <= f + 4:
            return 480 if f == 496 else f
    return 992


def timeline(name):
    for line in open(J.RUNS / name / "timeline.txt"):
        if line[0] == "#":
            continue
        p = line.rstrip("\n").split("\t")
        if len(p) >= 5:
            yield int(p[0]), p[3], p[4]


def shots(names):
    """The enemies' shots, by type: how many flew over a solid cell of the ground (bit 7, tools/ground.py's probe) and went on, where
    they ended (in layout A's window or out of it, in a solid cell or not), and those that hit him fired from another floor."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    import ground as G
    prog = J.prog()
    n = collections.defaultdict(collections.Counter)
    ex = collections.defaultdict(list)
    for name in names:
        tr = J.Run(name).trace
        live = {}
        for t in sorted(tr):
            q = tr[t]
            now = {}
            for p in q["projs"]:
                s, typ, x, y = int(p[0]), int(p[1], 16), int(p[3]), int(p[4])
                now[s] = (typ, x, y, int(p[7]))
            for s in list(live):
                w = live[s]
                if s not in now or now[s][0] != w["t"] or now[s][3] < w["age"]:
                    c = n[w["t"]]
                    c["fired"] += 1
                    c["through a solid cell and out of it"] += w["thru"]
                    x, y = w["p"]
                    inw = q["cx"] - 8 <= x <= q["cx"] + 263 and q["cy"] + 28 <= y <= q["cy"] + 255
                    c["ended in the window" if inw else "ended out of the window"] += 1
                    if inw and G.probe(prog, J.STAGE, x, y) & 0x80:
                        c["ended in a solid cell"] += 1
                    near = abs(x - q["x"]) < 40 and q["y"] - 80 < y < q["y"] + 16
                    if inw and near:
                        c["ended on him"] += 1
                        if w["thru"]:
                            c["ended on him through a floor"] += 1
                            ex[w["t"]].append((name, t, w["from"], (x, y)))
                    del live[s]
            for s, (typ, x, y, age) in now.items():
                w = live.setdefault(s, {"t": typ, "from": (x, y), "in": False, "thru": False, "p": (x, y), "age": age})
                x0, y0 = w["p"]
                for k in range(1, 5):               # (four points a tick: 22 px at most)
                    xx, yy = x0 + (x - x0) * k // 4, y0 + (y - y0) * k // 4
                    b = bool(G.probe(prog, J.STAGE, xx, yy) & 0x80)
                    if w["in"] and not b:
                        w["thru"] = True
                    w["in"] = b
                w["p"], w["age"] = (x, y), age
    return n, ex


def removed(names):
    """By type and side: how far out of the camera's 256 x 256 view (world cx, cy) the living ones were in their last tick, and the
    farthest at which one was still there."""
    least, most = {}, {}
    for name in names:
        tr = J.Run(name).trace
        ts = sorted(tr)
        for a, b in zip(ts, ts[1:]):
            if b != a + 1:
                continue
            q, r = tr[a], tr[b]
            for s, o in q["objs"].items():
                if o["dying"]:
                    continue
                d = {"left": q["cx"] - o["x"], "right": o["x"] - q["cx"] - 256, "up": q["cy"] - o["y"], "down": o["y"] - q["cy"] - 256}
                e = r["objs"].get(s)
                gone = e is None or e["type"] != o["type"]
                for k, v in d.items():
                    if v > 0:
                        key = (o["type"], k)
                        if not gone:
                            most[key] = max(most.get(key, (0,)), (v, name, a))
                        elif v > 40 and all(v >= w for w in d.values()):
                            least.setdefault(key, []).append((v, name, a))
    return least, most


def doors(names):
    """The thugs of the doorways: record -> {(ticks not drawn, ticks to his first step, his place, his variant, frame in the doorway)}."""
    out = collections.defaultdict(collections.Counter)
    for name in names:
        tr = J.Run(name).trace
        for t, kind, text in timeline(name):
            m = SPAWN.search(text)
            if not m or m.group(2) != "01" or t not in tr:
                continue
            rec, slot = int(m.group(1)), int(m.group(8))
            o = tr[t]["objs"].get(slot)
            if not o or o["act"] not in ("ff", "fe"):
                continue
            unseen = step = frame = None
            for k in range(t, t + 200):
                o = tr[k]["objs"].get(slot) if k in tr else None
                if not o or o["type"] != 1 or o["dying"]:
                    break
                if unseen is None and o["drawn"]:
                    unseen, frame = k - t, o["frame"]
                if o["act"] not in ("ff", "fe"):
                    step = k - t
                    break
            out[rec][(unseen, step, (o or {}).get("x"), int(m.group(3)), frame, int(m.group(4)), int(m.group(5)))] += 1
    return out


def stand(tr, s, t):
    """True when the object s stands: its y the same on the tick before and after."""
    o = tr[t]["objs"].get(s)
    a = tr.get(t - 1, {}).get("objs", {}).get(s)
    b = tr.get(t + 1, {}).get("objs", {}).get(s)
    return bool(o and a and b and a["type"] == o["type"] == b["type"] and a["y"] == o["y"] == b["y"])


def side(q, o):
    """Where a place lies against layout A's window (world cx .. cx + 255, cy + 36 .. cy + 247; its feet, its head 64 over them)."""
    w = []
    if o["x"] < q["cx"]:
        w.append(f"left {q['cx'] - o['x']}")
    if o["x"] > q["cx"] + 255:
        w.append(f"right {o['x'] - q['cx'] - 255}")
    if o["y"] < q["cy"] + 36:
        w.append(f"above {q['cy'] + 36 - o['y']}")
    if o["y"] - 64 > q["cy"] + 247:
        w.append(f"below {o['y'] - 64 - q['cy'] - 247}")
    return " ".join(w) or "in the window"


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    recs = collections.defaultdict(list)
    moves = collections.defaultdict(list)
    made = collections.Counter()
    for name in argv[1:]:
        run = J.Run(name)
        tr = run.trace
        for tick, kind, text in timeline(name):
            if kind != "spawn":
                continue
            m = SPAWN.search(text)
            if not m:
                continue
            rec, typ, v, x, y, _, _, slot = m.groups()
            rec, typ, v, x, y, slot = int(rec), int(typ, 16), int(v), int(x), int(y), int(slot)
            if typ not in PEOPLE and typ not in (0x12, 0x13):
                continue
            q0 = tr.get(tick)
            if q0 is None:
                continue
            rf = floor(q0["y"])
            # follow the slot
            t, floors, types, last, end, dead = tick, [], [typ], None, None, None
            while t in tr:
                o = tr[t]["objs"].get(slot)
                if o is None:
                    if t > tick:
                        break
                    t += 1
                    continue
                if o["type"] != types[-1]:
                    if o["type"] in (0x02,) and types[-1] == 0x01:
                        types.append(0x02)
                    elif last is not None:
                        break
                if o["dying"] and dead is None:
                    dead = (t, o["x"], o["y"])
                if dead is None and stand(tr, slot, t):
                    f = o["y"]
                    if not floors or floors[-1][0] != f:
                        if floors:
                            moves[typ].append((name, rec, floors[-1][0], f, floors[-1][2], o["x"], t))
                        floors.append([f, t, o["x"]])
                    floors[-1][2] = o["x"]
                last = (t, o, tr[t])
                t += 1
            if last is None:
                continue
            lt, lo, lq = last
            if dead:
                end = f"killed {dead[0]} at ({dead[1]}, {dead[2]}), RoboCop ({tr[dead[0]]['x']}, {tr[dead[0]]['y']})"
            elif t not in tr:
                end = f"there at the run's end, {side(lq, lo)}"
            else:
                end = f"gone {lt} at ({lo['x']}, {lo['y']}), {side(lq, lo)}"
            rel = "his floor" if floor(y) == rf else ("above" if floor(y) < rf else "below")
            came = any(floor(f[0]) == floor(tr[min(max(f[1], tick), lt)]["y"]) for f in floors)
            made[(stretch(q0), rel, "reached his floor" if came else "never on his floor", "killed" if dead else "gone")] += 1
            recs[rec].append((name, tick, typ, v, x, y, rel, [f[0] for f in floors], end, side(q0, {"x": x, "y": y})))
    print("record | type | place | run: tick, against RoboCop's floor, against the window | the y's it stood on | its end")
    for rec in sorted(recs):
        for i, (name, tick, typ, v, x, y, rel, fl, end, sd) in enumerate(recs[rec]):
            head = f"{rec} | ${typ:02X} v{v} | ({x}, {y})" if i == 0 else " | | "
            print(f"{head} | {name}: {tick}, {rel}, {sd} | {' '.join(map(str, fl[:12]))}{' ...' if len(fl) > 12 else ''} | {end}")
    print("\nwho changed floor (more than 24 px between two places where they stood)")
    print("type | from y | to y | how many | the x's left and landed (first ones)")
    for typ in sorted(moves):
        c = collections.defaultdict(list)
        for name, rec, a, b, xa, xb, t in moves[typ]:
            if abs(a - b) > 24:
                c[(floor(a), floor(b))].append((name, rec, a, b, xa, xb, t))
        for (a, b), lst in sorted(c.items()):
            print(f"${typ:02X} | {a} | {b} | {len(lst)} | " + "; ".join(f"{n} rec {r} {t}: ({xa}, {ya}) to ({xb}, {yb})" for n, r, ya, yb, xa, xb, t in lst[:6]))
    print("\nsteps of 8 to 24 px (the roof's edge, 495 to 479; a landing beside the floor's line)")
    for typ in sorted(moves):
        if typ in (0x12, 0x13):
            continue
        c = collections.defaultdict(list)
        for name, rec, a, b, xa, xb, t in moves[typ]:
            if 8 <= abs(a - b) <= 24:
                c[(a, b)].append((name, rec, xa, xb, t))
        for (a, b), lst in sorted(c.items()):
            print(f"${typ:02X} | {a} | {b} | {len(lst)} | " + "; ".join(f"{n} rec {r} {t}: x {xa} to {xb}" for n, r, xa, xb, t in lst[:6]))
    n, ex = shots(argv[1:])
    print("\nthe enemies' shots")
    for typ in sorted(n):
        print(f"type {typ:02X} | " + ", ".join(f"{k} {v}" for k, v in n[typ].items()))
        for e in ex[typ][:6]:
            print("   ", *e)
    least, most = removed(argv[1:])
    print("\nout of the camera's 256 x 256 view when the game let them go (the living): type | side | in their last tick, px out: least to most, how many | the farthest still there the tick after")
    for k in sorted(set(least) | set(most)):
        lst = sorted(least.get(k, []))
        a = f"{lst[0][0]} to {lst[-1][0]}, {len(lst)}" if lst else "none"
        print(f"{J.TYPES.get(k[0], hex(k[0]))} | {k[1]} | {a} | {most.get(k, ('none',))[0]}")
    print("\nmade (people, slabs, clamps), by stretch: where against RoboCop's floor, whether it ever stood on his, its end")
    for k in sorted(made):
        print(" | ".join(k) + f" | {made[k]}")

    print("\nthe doorways' thugs: record | variant | doorway | ticks not drawn, the tick of his first step (x then), the frame in the doorway: runs")
    d = doors(argv[1:])
    for rec in sorted(d):
        rows = collections.Counter()
        for (unseen, step, x, v, frame, x0, y0), n in d[rec].items():
            rows[f"unseen {unseen}, steps at {step} ({x}), frame {frame}"] += n
        print(f"{rec} | v{v} | ({x0}, {y0}) | " + "; ".join(f"{k}: {n}" for k, n in rows.most_common()))
    print(f"{len(d)} records")


if __name__ == "__main__":
    main(sys.argv)
