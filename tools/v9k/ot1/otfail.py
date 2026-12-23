#!/usr/bin/env python3
"""otfail.py: step ot1's checks made to fail on purpose (they read the runs of tools/v9k/map7.mk).

Each check runs as it is, then with one fault put in. A check that finds nothing in both is worth nothing: the exit code says so.
1. the pixel proof (otcom.py jyproof): twelve snapshots of n9q on the climb and the top row: the layer one pixel aside; one tile of it
   another; one colour one step off; one sprite of RoboCop left out; the skyline one pixel aside; those of the talk without its box;
2. $25 against its tables (otboss.py), n9q: one pixel of a body; the guns one pixel lower;
3. the port's model of the fight (otsim.py), n9q: a walk of 192 px; the gun one pixel higher; the missile turning every fourth tick; aimed at his
   y - 48;
4. the kidnapper's shots (every run of otrules.py): the muzzle that the port guessed.

    otfail.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import otcom as O  # noqa: E402  (first: round 9's stage and runs)
import numpy as np  # noqa: E402
import jyproof  # noqa: E402
import otboss  # noqa: E402
import otrules  # noqa: E402
import otsim  # noqa: E402

J, S = O.J, otsim.S
bad = 0


def say(what, clean, broken, whole):
    global bad
    ok = clean == whole > 0 and broken < whole
    bad += not ok
    print(f"{'ok ' if ok else 'NOT'} {what}: {clean} of {whole} right as it is, {broken} with the fault")


def right(run, want, n=12):
    """n of the snapshots that are right, spread over those whose tick `want` takes"""
    ticks = [int(p.stem[1:]) for p in sorted((run.dir / "snap").glob("t*.png"))]
    ticks = [t for t in ticks if t in run.trace and want(run.trace[t]) and (r := jyproof.check(run, t)) and r[0] == 0]
    return ticks[::max(1, len(ticks) // n)][:n]


def pixels():
    run = J.Run("n9q")
    ticks = right(run, lambda tr: not tr["bp"])
    count = lambda ts=ticks: sum(jyproof.check(run, t)[0] == 0 for t in ts)                 # noqa: E731
    clean = count()
    rows = J.layer_rows
    J.layer_rows = lambda which, x, y: rows(which, x + (which == "front"), y)
    say("the layer one pixel to the left", clean, count(), len(ticks))
    J.layer_rows = rows
    world = J.world("front")[0]
    t = ticks[5]
    fi = int(np.nonzero(run.ftick == t)[0][0])
    x, y = (int(run.fx[fi]) + 128) // 16 * 16, (int(run.fy[fi]) + 120) // 16 * 16
    keep = world[y:y + 16, x:x + 16].copy()
    world[y:y + 16, x:x + 16] = np.roll(keep, 1, 1) if (np.roll(keep, 1, 1) != keep).any() else keep ^ 1
    say(f"one tile of it at ({x}, {y})", clean, count(), len(ticks))
    world[y:y + 16, x:x + 16] = keep
    pic, org = J.picture(run, fi, t, run.text(t))
    pen = int(np.bincount(pic[org == 1]).argmax())                                          # the colour most seen in the layer
    keep = run.pal[pen].copy()
    run.pal[pen] = keep ^ [0, 0, 8]
    say(f"colour {pen} one step off", clean, count(), len(ticks))
    run.pal[pen] = keep
    lists = {}
    for t in {u for t in ticks for u in (t - 1, t, t + 1)} & set(run.ticks):
        lists[t] = run.ticks[t]
        ent, own = run.ticks[t][2], run.own.get(t, [])
        i = next((i for i, o in enumerate(own) if o == "r"), 0)
        run.ticks[t] = (*lists[t][:2], [e for j, e in enumerate(ent) if j != i] if isinstance(ent, list) else np.delete(np.asarray(ent), i, 0), *lists[t][3:])
    say("one sprite of RoboCop left out", clean, count(), len(ticks))
    run.ticks.update(lists)
    panes = right(run, lambda tr: tr["bp"] and not tr["t02"])
    clean = count(panes)
    J.layer_rows = lambda which, x, y: rows(which, x + (which == "back"), y)
    say("the skyline behind the panes one pixel to the left", clean, count(panes), len(panes))
    J.layer_rows = rows
    talk = [(r, int(p.stem[1:])) for r in map(J.Run, ("n9n", "n9k", "n9kn", "n9kb")) for p in sorted((r.dir / "snap").glob("t*.png"))
            if r.trace.get(int(p.stem[1:]), {}).get("t02", 0) >= 6]
    count = lambda: sum(jyproof.check(r, t)[0] < 120 for r, t in talk)                      # noqa: E731  (the letter being typed: under two characters)
    clean = count()
    box = O.talk_tick
    O.talk_tick = lambda run: None
    say("the talk without its black box (n9n, n9k, n9kn, n9kb; but for the letters being typed)", clean, count(), len(talk))
    O.talk_tick = box


def robot():
    run = J.Run("n9q")
    body, gun, at = otboss.BO.frames()

    def count():
        as2c = {(0x2C, f, k): v for (_, f, k), v in body.items()}
        arms = otboss.BO.armed(as2c, gun, at, (1, 1), True)
        for f in range(1, 9):
            for k in (0, 1):
                for f2 in range(1, 9):
                    for g in (1, 2, 3):
                        q = otboss.BO.shift(gun[g, k], *at[f2, k])
                        otboss.KEPT[f, f2, g, k] = np.where(q > 0, q, as2c[0x2C, f, k])
        c, _, _ = otboss.proof(arms, [run])
        return c["equal"], c["equal"] + c["differs"]

    clean, whole = count()
    key = (0x25, 1, 1)
    ys, xs = np.nonzero(body[key] > 0)
    i = len(ys) // 2
    was = body[key][ys[i], xs[i]]
    body[key][ys[i], xs[i]] = was ^ 1
    say("one pixel of $25's frame 1", clean, count()[0], whole)
    body[key][ys[i], xs[i]] = was
    old = dict(at)
    for k in at:
        at[k] = (at[k][0], at[k][1] + 1)
    say("$25's guns one pixel lower", clean, count()[0], whole)
    at.update(old)


def model():
    def count():
        n, misses, _ = otsim.run("n9q")
        shots = n["shells"] + n["lobs"]
        return n["$25 exact"] + n["missiles exact"] + shots - sum(b[1] == "shot" for b in misses), n["ticks of $25"] + n["ticks of missiles"] + shots

    def fault(what, on, off):
        on()
        try:
            say(what, clean, count()[0], whole)
        finally:
            off()

    clean, whole = count()
    boss, missile, guns, high = S.Boss.tick, S.Missile.tick, list(S.GUN_AT), otsim.crouch

    def walk(self, *a, **k):
        """208 px of walk are 192: as if it had begun a stride further on"""
        if self.act and self.tk and not self.stop and not self.dying and 191 < abs(self.x - self.x0) < 208:
            self.x0 += -16 if self.x > self.x0 else 16
        return boss(self, *a, **k)

    def turns(self, *a, **k):
        ev = missile(self, *a, **k)
        if self.cnt == 4:
            self.cnt = 3
        return ev

    fault("$25 turns 16 px sooner", lambda: setattr(S.Boss, "tick", walk), lambda: setattr(S.Boss, "tick", boss))
    fault("its guns one pixel higher", lambda: S.GUN_AT.__setitem__(slice(None), [(x, y - 1) for x, y in guns]), lambda: S.GUN_AT.__setitem__(slice(None), guns))
    fault("its missile turns every fourth tick", lambda: setattr(S.Missile, "tick", turns), lambda: setattr(S.Missile, "tick", missile))
    fault("its missile aims at his y - 48", lambda: setattr(otsim, "crouch", lambda q: True), lambda: setattr(otsim, "crouch", high))


def pistol():
    """The kidnapper's shots as first seen: the muzzle by his frame, then one tick's way"""
    shots = []
    for name in otrules.RUNS:
        tr, first = J.Run(name).trace, set()
        for t in sorted(tr):
            ks = [o for o in tr[t]["objs"].values() if o["type"] == 0x27]
            now = {p[0]: p for p in tr[t]["projs"] if int(p[1], 16) == 1}
            for k in set(now) - first if ks else ():
                shots.append((ks[0], int(now[k][3]), int(now[k][4]), int(now[k][5])))
            first = set(now)

    def count(table):
        n = 0
        for o, x, y, d in shots:
            dx, dy, speed = table[min(o["frame"], 4) - 1][:3]
            n += otsim.after(o["x"] + (dx if d == 0 else -dx), o["y"] + dy, d, speed) == (x, y)
        return n

    say("the kidnapper's muzzle, $6CAE (the fault: the port's, msx/kid27.asm)", count(otrules.muzzle()), count([(30, -47, 22)] * 3 + [(46, -42, 22)]), len(shots))


if __name__ == "__main__":
    pixels()
    robot()
    model()
    pistol()
    sys.exit(bool(bad))
