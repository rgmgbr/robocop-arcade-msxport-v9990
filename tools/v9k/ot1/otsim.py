#!/usr/bin/env python3
"""otsim.py: the port's model of map 7's last fight (tools/ed25sim.py: $25 and its missile $26) run against MAME's ticks (section j of step
ot1's survey, 2026-12-23).

    otsim.py RUN [RUN ...]

The model gets, tick by tick, what the arcade's $25 sees: RoboCop's place, the camera, whether he crouches, the energy it loses. Compared
in every tick: $25's x, y, frame, facing, action, timer and the gun's picture; every shell (type 5), lob (type 7) and missile it makes, by tick, place
and direction; every missile's place and frame in every tick of its life, and its age at its end; the sound $21; the 32 explosions of its death.
Runs without a death of his (a new life holds everything still for some 34 ticks, which the model does not know)."""
import collections
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import otcom as O  # noqa: E402

J = O.J
sys.path.insert(0, str(J.REPO / "tools"))
import ed25sim as S  # noqa: E402

SHELL, LOB = 22, 24                 # proj_spawn's speeds
HIGH = False


def after(x, y, d, speed):
    """A shot's place one tick after proj_spawn made it"""
    ux, uy = S.DIRS[d & 15]
    return ((x << 16) + ux * speed) >> 16, ((y << 16) + uy * speed) >> 16


def guns(name):
    """{tick: the gun's picture} as otboss.py found it in the sprite lists"""
    p = J.OUT / f"boss_{name}.csv"
    if not p.exists():
        return {}
    head = None
    out = {}
    for ln in open(p):
        f = ln.rstrip("\n").split(",")
        if head is None:
            head = f
            continue
        if f[head.index("gun")]:
            out[int(f[0])] = int(f[head.index("gun")])
    return out


def sounds(r):
    """{tick: its sound commands}"""
    out = {}
    for ln in open(r.dir / "trace.txt"):
        if ln.startswith("T "):
            out[int(ln.split()[1])] = re.search(r"\| S (.*?) \| E", ln)[1].split()
    return out


def run(name, ahead=1, change=None):
    """(ahead 1: RoboCop's task runs before the objects', so the model sees this tick's place; 0: the tick's before) -> counts, misses"""
    r = J.Run(name)
    tr, snd, gun = r.trace, sounds(r), guns(name)
    ts = sorted(tr)
    get = lambda t, ty: {s: o for s, o in tr[t]["objs"].items() if o["type"] == ty} if t in tr else {}     # noqa: E731
    t0 = next((t for t in ts if get(t, 0x25)), None)
    n, bad = collections.Counter(), []
    if t0 is None:
        return n, bad, []
    b = S.Boss()
    if change:
        change(b)
    ms, ends = {}, []                       # slot: the model's missile; [(its age, how)]
    hp = 60
    for t in ts[ts.index(t0):]:
        o = next(iter(get(t, 0x25).values()), None)
        if o is None:
            n["gone after ticks of dying"] = t - n["death at"]
            break
        q = tr[t] if ahead else tr[t - 1]
        if o["energy"] < hp:
            b.hit(hp - o["energy"])
            hp = o["energy"]
            if hp == 0:
                n["death at"] = t
        was = b.dying
        ev = b.tick(q["x"], q["y"], (tr[t]["cx"], tr[t]["cy"]))
        # $25 itself
        if not was:
            n["ticks of $25"] += 1
            want = (b.x, b.y, b.f, int(b.face != 0), b.act)
            got = (o["x"], o["y"], o["frame"], int(o["face"] != 0), int(o["act"], 16))
            if want != got:
                bad.append((t, "$25", want, got))
            else:
                n["$25 exact"] += 1
            gx = o["x"] + (-35 if o["face"] else 35) - tr[t]["cx"]          # the gun's place in the picture: past its edge its three pictures look alike
            if t in gun and gx < 250:
                n["gun pictures"] += 1
                if gun[t] != b.gf:
                    bad.append((t, "gun", b.gf, gun[t]))
        booms = sum(d == 0x25 for k, d in ev if k == "snd")
        if was or b.dying:
            n["explosions, model"] += booms
        # what it makes
        prev = {p[0]: p for p in tr[t - 1]["projs"]} if t - 1 in tr else {}
        new = [p for p in tr[t]["projs"] if p[0] not in prev or (int(p[3]), int(p[4])) != (int(prev[p[0]][3]), int(prev[p[0]][4])) and p[1] != prev[p[0]][1] or p[0] in prev and p[5:7] != prev[p[0]][5:7]]
        places = [(int(p[1], 16), int(p[3]), int(p[4])) for p in new]
        mine = [(5, *after(*d, SHELL)) for k, d in ev if k == "shell"] + [(7, *after(*d, LOB)) for k, d in ev if k == "lob"]
        for m in mine:
            n["shells" if m[0] == 5 else "lobs"] += 1
            if m not in places and m not in [(int(p[1], 16), int(p[3]), int(p[4])) for p in tr[t]["projs"]]:
                bad.append((t, "shot", m, places))
        for p in places:
            if p[0] == 7 and p not in mine:
                bad.append((t, "a lob the model does not make", p))
        made = [d for k, d in ev if k == "m26"]
        now, before = get(t, 0x26), get(t - 1, 0x26)
        for s, m in now.items():
            if s not in before or (before[s]["dying"] and not m["dying"]):
                n["missiles"] += 1
                if not made:
                    bad.append((t, "missile", "none", (m["x"], m["y"])))
                    continue
                ms[s] = S.Missile(*made.pop(), 1, t, q["x"], q["y"])
                ms[s].slot = s
        if made:
            bad.append((t, "missile", made, "none"))
        # the missiles
        for s, m in list(ms.items()):
            g = now.get(s)
            if g is None or g["dying"] or g["energy"] == 0:
                ends.append((m.age, t))
                del ms[s]
                continue
            fresh = m.first
            if fresh:
                m.par = (t + (g["frame"] > 16)) & 1             # (the flame alternates with the arcade's own tick counter $FF800B, which the trace has not: its phase from the first tick)
            sn = m.tick(q["x"], q["y"], (t + m.par + 1) & 1, crouch(q))
            if fresh and (0x21 in sn) != ("21" in snd.get(t, [])):
                bad.append((t, "sound $21", sn, snd.get(t)))
            n["ticks of missiles"] += 1
            if (*m.pos, m.frame) != (g["x"], g["y"], g["frame"]):
                bad.append((t, f"missile {s}, age {m.age}", (*m.pos, m.frame), (g["x"], g["y"], g["frame"])))
                m.x, m.y = g["x"] << 16 | m.x & 0xFFFF, g["y"] << 16 | m.y & 0xFFFF
            else:
                n["missiles exact"] += 1
    return n, bad, ends


def crouch(q):
    """The higher aim (y - 48) asks $FFB249, the count of his shots in the air, to be 4 (REA obj_26 $C24C); it is never over 3, so it never comes.
    (HIGH: the older reading, he crouches: otfail.py.)"""
    return HIGH and q["d"] == 4


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    for name in argv[1:]:
        n, bad, ends = run(name)
        if not n:
            print(f"{name}: no $25")
            continue
        kinds = collections.Counter(b[1].split(",")[0].rstrip("0123456789 ") for b in bad)
        print(f"{name}: " + ", ".join(f"{k} {v}" for k, v in n.items()) + f"; misses {len(bad)} {dict(kinds)}")
        for b in bad[:6]:
            print("   ", *b)
        if ends:
            print(f"    ages at the missiles' ends: {sorted(a for a, _ in ends)}")


if __name__ == "__main__":
    main(sys.argv)
