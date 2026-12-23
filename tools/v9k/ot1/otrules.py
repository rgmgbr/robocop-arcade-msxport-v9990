#!/usr/bin/env python3
"""otrules.py: the arcade's figures that the port's rules for map 7 are held against (build/archive/ot1/rules.md; step ot1, 2026-12-23).

    otrules.py [RUN ...]            all parts (default: the runs of RUNS)

1. From the program: the map's list of solids, the blocks of its ground (west and east of the picture too), the kidnapper's muzzle.
2. How many of each kind are alive at once: what a table of the port has to hold.
3. The people and dome robots on the picture against the places that the code's map 7 has for them today: one of the street, one up
   high ($01 v4), one dome robot, five falling $02 (msx/enemies.asm sp_slot, msx/far23.asm RB_CAP).
4. The turrets' shells and $25's: the height where they start, their speed.
5. The clock, the shots, the bombs and the missiles left at $25's energy 0; the sound $1D.
6. The kidnapper's shots: where they are first seen, from his place.
7. How far thugs and dome robots walk beside the shaft's picture (x 256 to 511), and how many of those who leave it come back."""
import collections
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import otcom as O  # noqa: E402

J = O.J
RUNS = ("n9n", "n9q", "n9t", "n9u", "n9r", "n9l", "n9f", "n9k", "n9kn", "n9kb")
CROWD = (0x01, 0x02, 0x1C, 0x1D)
FIXED = (0x17, 0x18, 0x1F)
KINDS = [("people and dome robots", CROWD), ("dome robots", (0x1C,)), ("turrets, beams, spike", FIXED), ("explosions", (0x0E,)),
         ("grenades", (0x1E,)), ("missiles", (0x26,))]
KID_MUZZLE, SOLIDS, BLOCKS = 0x6BD6, 0x1B01A, 0x2008C


def longw(a):
    return struct.unpack(">I", J.prog()[a:a + 4])[0]


def sbyte(b):
    return b - 256 if b > 127 else b


def solids(m=7):
    """The map's list ($1B01A, by map): (x, y, type, what it becomes; 80h: nothing)"""
    a, end, out = longw(SOLIDS + 4 * (m - 1)), min(x for x in [longw(SOLIDS + 4 * k) for k in range(7)] + [0x1B168] if x > longw(SOLIDS + 4 * (m - 1))), []
    while a < end:
        r = struct.unpack(">HHBB", J.prog()[a:a + 6])
        if r[0] == 0xFFFF:
            break
        out.append(r)
        a += 6
    return out


def blocks(m=7):
    """{y of the row's top: the ground's block by 256 px across, x 0 first} ($2008C; 0: none)"""
    a = longw(BLOCKS + 4 * (m - 1))
    return {256 * r: list(J.prog()[a + 16 * r:a + 16 * r + 16]) for r in range(16) if any(J.prog()[a + 16 * r:a + 16 * r + 16])}


def muzzle(t=0x27, kind=1):
    """obj_muzzle's records ($6B4A: by projectile, type, frame - 1) of the type: (dx, dy, speed, direction), dx for a face to the right"""
    a = longw(longw(0x6BB6 + 4 * (kind - 1)) + 4 * (t - 1))
    p = J.prog()
    return [(sbyte(p[a + 4 * f]), sbyte(p[a + 4 * f + 1]), p[a + 4 * f + 2], p[a + 4 * f + 3]) for f in range(4)]


def raw(run):
    """[(tick, the clock as mamewalk prints it, the sounds)]"""
    out = []
    for ln in open(run.dir / "trace.txt"):
        if ln.startswith("T "):
            c = re.search(r"\bck (\S+)", ln)
            out.append((int(ln.split()[1]), c[1] if c else "", re.search(r"\| S (.*?) \| E", ln)[1].split()))
    return out


def shells(run):
    """[(owner, y, speed)] of every shell (type 5) in its first tick: "$25" while it is there (proj_spawn makes none out of the picture, and no
    turret is on the picture of the fight), else a turret; the speed as proj_spawn wrote it (+$17)"""
    out, tr, seen = [], run.trace, set()
    for t in sorted(tr):
        now = {(p[0], int(p[1], 16)): p for p in tr[t]["projs"]}
        for k, p in now.items():
            if k[1] == 5 and k not in seen:
                out.append(("$25" if any(o["type"] == 0x25 for o in tr[t]["objs"].values()) else "a turret", int(p[4]), int(p[6])))
        seen = set(now)
    return out


def beside(run, ends, count):
    """The least and the greatest x by (type, y) into ends; by type, who left the shaft's columns and who was in them again, into count"""
    path, prev = {}, {}
    for t, s in sorted(run.trace.items()):
        now = {k: (o["type"], o["v"]) for k, o in s["objs"].items()
               if o["type"] in (0x01, 0x1C) and s["cx"] == 256 and not o["dying"] and o["act"] not in ("fe", "ff")}
        for k, who in now.items():
            if prev.get(k) != who:
                path[k] = []
            path[k].append(s["objs"][k]["x"])
            e = ends.setdefault((who[0], s["objs"][k]["y"]), [9999, -9999, 0])
            e[0], e[1], e[2] = min(e[0], path[k][-1]), max(e[1], path[k][-1]), e[2] + 1
        for k in set(prev) - set(now):
            out = next((i for i, x in enumerate(path[k]) if not 256 <= x <= 511), None)
            if out is not None:
                count[(prev[k][0], "left")] += 1
                count[(prev[k][0], "back")] += any(256 <= x <= 511 for x in path[k][out:])
        prev = now


def main(argv):
    names = [a for a in argv[1:]] or list(RUNS)
    out = []

    def say(s=""):
        print(s)
        out.append(s)

    say("1. the program")
    say("   the solids' list ($1B01A, map 7): " + ", ".join(f"${t:X} ({x}, {y})" + (f" with ${b:X}" if b < 128 else "") for x, y, t, b in solids()))
    for m in (6, 7):
        say(f"   the ground's blocks, map {m}: " + "; ".join(f"y {y}: {' '.join(str(v) for v in r[:5])}" for y, r in blocks(m).items()))
    say("   the kidnapper's muzzle ($6CAE), frames 1 to 4: " + ", ".join(f"({a}, {b}) speed {c}" for a, b, c, _ in muzzle()))
    most = collections.defaultdict(lambda: (0, "", 0))
    tables = collections.Counter()
    miss, ticks, worst, short = collections.Counter(), collections.Counter(), (0, "", 0), collections.Counter()
    speeds = collections.defaultdict(list)
    kid = collections.Counter()
    for n in names:
        r = J.Run(n)
        tr = r.trace
        for t, s in tr.items():
            by = collections.Counter(o["type"] for o in s["objs"].values())
            for nm, types in KINDS:
                k = sum(by[x] for x in types)
                if k > most[nm][0]:
                    most[nm] = (k, n, t)
            pr = collections.Counter(int(p[1], 16) for p in s["projs"])
            for nm, k in (("shots of every kind", sum(pr.values())), ("bombs (type 4)", pr[4]), ("shells (type 5)", pr[5])):
                if k > most[nm][0]:
                    most[nm] = (k, n, t)
            st = O.stretch(s)
            if st in ("F1", "F2", "F3", "F4", "F5", "LL", "F6", "F7", "TR"):
                on = [o for o in s["objs"].values() if o["drawn"] and o["type"] in CROWD and s["cx"] - 16 < o["x"] < s["cx"] + 272 and s["cy"] + 20 < o["y"] < s["cy"] + 280]
                k = dict(street=sum(o["type"] in (1, 0x1D) and not (o["type"] == 1 and o["v"] == 4) for o in on), high=sum(o["type"] == 1 and o["v"] == 4 for o in on),
                         robot=sum(o["type"] == 0x1C for o in on), fall=sum(o["type"] == 2 for o in on))
                lost = max(0, k["street"] - 1) + max(0, k["high"] - 1) + max(0, k["robot"] - 1) + max(0, k["fall"] - 5)
                for key in (st, "all"):
                    ticks[key] += 1
                    miss[key] += lost > 0
                    short[key] += lost
                if lost > worst[0]:
                    worst = (lost, n, t)
        for o, y, v in shells(r):
            speeds[o].append((y, v))
        first = {}
        for t in sorted(tr):
            ks = [o for o in tr[t]["objs"].values() if o["type"] == 0x27]
            if ks:
                for p in tr[t]["projs"]:
                    if int(p[1], 16) == 1 and p[0] not in first:
                        kid[(ks[0]["frame"], int(p[3]) - ks[0]["x"], int(p[4]) - ks[0]["y"])] += 1
            first = {p[0] for p in tr[t]["projs"] if int(p[1], 16) == 1}
    say()
    say(f"2. the most alive at once in {' '.join(names)} (run, tick)")
    for nm, (k, n, t) in most.items():
        say(f"   {nm:26s} {k:3d}   {n} {t}")
    say()
    say("3. people and dome robots on the picture beyond the places of the port's map 7: ticks with one or more too many, their mean number, by floor")
    for st in ("F1", "F2", "F3", "F4", "F5", "LL", "F6", "F7", "TR", "all"):
        if ticks[st]:
            say(f"   {st:4s} {ticks[st]:6d} ticks, {100 * miss[st] / ticks[st]:5.1f} %, {short[st] / max(1, miss[st]):4.1f} too many")
    say(f"   the most: {worst[0]} too many ({worst[1]} {worst[2]})")
    say()
    say("4. shells (type 5): the height at which they are first seen, the speed they are made with")
    for o, v in sorted(speeds.items()):
        top = [y for y, _ in v if y < 512]
        say(f"   {o}: {len(v)} shells, y {min(y for y, _ in v)} to {max(y for y, _ in v)}, speed {', '.join(str(k) for k in sorted({q for _, q in v}))}; on the top row {len(top)}"
            + (f", y {min(top)} to {max(top)}" if top else ""))
    say()
    say("5. at $25's energy 0")
    for n in names:
        r = J.Run(n)
        tr = r.trace
        dead = next((t for t in sorted(tr) if any(o["type"] == 0x25 and o["energy"] <= 0 for o in tr[t]["objs"].values())), None)
        if dead is None:
            continue
        rw = {t: (c, s) for t, c, s in raw(r)}
        left = {(p[0], int(p[1], 16)) for p in tr[dead]["projs"]}
        gone = {}
        for k in left:
            t = dead
            while t + 1 in tr and any((p[0], int(p[1], 16)) == k for p in tr[t + 1]["projs"]):
                t += 1
            gone[k] = t
        mis = [k for k, o in tr[dead]["objs"].items() if o["type"] == 0x26]
        mend = {}
        for k in mis:
            t = dead
            while t + 1 in tr and tr[t + 1]["objs"].get(k, {}).get("type") == 0x26:
                t += 1
            mend[k] = t
        kend = next((t for t in sorted(tr) if t > dead and any(o["type"] == 0x27 and o["dying"] for o in tr[t]["objs"].values())), None)
        last = max(tr)
        still = last
        while still - 1 in rw and rw[still - 1][0] == rw[last][0]:
            still -= 1
        say(f"   {n}: energy 0 at {dead}, the clock there {rw[dead][0]}; at + 100 {rw.get(dead + 100, ('-',))[0]}; still from {still} ({rw[last][0]}; the kidnapper hit at {kend}); shots in the air: "
            + (", ".join(f"type {k[1]} to {v}" for k, v in sorted(gone.items())) or "none") + "; missiles: " + (", ".join(f"to {v}" for v in mend.values()) or "none"))
    n1d = {n: sum(s.count("1D") + s.count("$1D") for _, _, s in raw(J.Run(n))) for n in names}
    say(f"   the sound $1D: {sum(n1d.values())} times in {len(names)} runs")
    say()
    say("6. the kidnapper's shots as first seen, from his place (one tick's way, 4.1 px, beyond the muzzle): frame, dx, dy: times")
    for (f, dx, dy), k in sorted(kid.items()):
        say(f"   frame {f}: ({dx}, {dy}) x {k}")
    say()
    say("7. thugs and dome robots on the shaft's floors: their least and greatest x (the picture is 256 to 511)")
    ends, count = {}, collections.Counter()
    for n in names:
        beside(J.Run(n), ends, count)
    for (t, y), (a, b, k) in sorted(ends.items(), key=lambda e: (e[0][0], -e[0][1])):
        if k > 100:
            say(f"   {J.TYPES[t]:12s} y {y}: x {a} to {b}")
    for t in (0x01, 0x1C):
        say(f"   {J.TYPES[t]}: {count[(t, 'left')]} left the picture's columns, {count[(t, 'back')]} of them came back")
    J.OUT.mkdir(parents=True, exist_ok=True)
    (J.OUT / "rules.txt").write_text("\n".join(out) + "\n")


if __name__ == "__main__":
    main(sys.argv)
