#!/usr/bin/env python3
"""r8pow.py PREFIX COURSE... [--seed N] [--noise N] [--opl 0|1] [--drift F] [--after S] [--bad OUT.png] (oc7, 2026-12-23): POWER's two hands, layer A and the sprites, put to the test on
round 8's upper floors: courses for tools/v9k/oc2b/r8pix.py, which holds every dot of every frame against the model. "all": every course but the f5s, which ask for a cheat build.

COURSE: edge34 (up to lift 3, then up and down on it at once about the camera's y 648 and 649, where POWER changes hands), edge67 (the same on lift 6 about 280 and 281), fight (the two big robots
called, then down to 3F and up again: the robots' layer to y 511, POWER's from 512, the sprites from 649), tour (the three in one, shorter: openMSX's), left (the fight's way again with ten people more left alive on 4F to 6F as the two robots come:
they wait outside once more and come in by the gate), die4, die5, die6 (he dies on that floor among the crowd, 150 ticks of the new life), diel,
dieu, died, dieu6, died6 (he dies on lift 3, on lift 6, standing, going up or down, about the edge), over5 (his last life, on 5F, to the front), f5_4, f5_5, f5_6, f5_u (a cheat build: F5 ends the
round on that floor, on lift 3 at the edge; what the closing window shows is the last picture and black). In all of them but the deaths his energy is another in every tick, by chance (--seed), so that
POWER's bar is built anew in the very pictures in which it changes hands, and the score in every third tick, so that the HUD's top group has entries behind POWER's in the table.
As a module: Pow(machine, course) for Check.course(..., pilot=Pow)."""
import argparse
import os
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
os.environ.setdefault("OC_RUNS", str(Path.home() / "msxports-work/v9k/oc1_runs/mame"))
sys.path[:0] = [str(HERE.parent / "oc2b"), str(HERE.parent / "oc2"), str(HERE.parent / "om2"), str(HERE.parent / "sim")]
import r8pix  # noqa: E402
from r8pilot import Course8  # noqa: E402

COURSES = ("edge34", "edge67", "fight", "tour", "left", "die4", "die5", "die6", "diel", "dieu", "died", "dieu6", "died6", "over5")
F5 = ("f5_4", "f5_5", "f5_6", "f5_u")
SEED = [1]


class Pow(Course8):
    LONG = 1.0                                                              # (tests/test_oc7.py: a shorter stay about the edge)

    def __init__(self, m, mode, fill=True, **k):
        self.r, self.points, self.key, self.clock = random.Random(f"{mode}{SEED[0]}"), random.Random(SEED[0]), "U", []
        self.live = not mode.startswith(("die", "over"))
        self.check, self.left = None, 0
        super().__init__(m, mode, fill, **k)
        if mode == "left":
            m.stop_at(m.b.far(53)["m8_bck"], m.b.g["FAR53_BANK"], self.leave)

    def leave(self, m):
        """the tick that makes the robots: people alive in the crowd's free slots, on 4F to 6F by chance"""
        g = m.b.g
        for a in [g["XS_BB"] + i * g["SL_LEN"] for i in range(g["XS_N2B"])] + [m.b.far(53)["XS7_B"] + i * g["SL_LEN"] for i in range(4)]:
            if m.peek(a):
                continue
            t, y = self.r.choice(((0x1C, 623), (0x1C, 751), (0x1C, 879), (0x01, 879)))
            for n, *v in (("on", 1), ("type", t), ("y", y & 255, y >> 8), ("dead", 0)):
                m.poke(a + g["en_" + n] - g["en_on"], *v)
            self.left += 1
        self.log.append(f"{self.left} people more alive at tick {self.n}")
        return False

    def turns(self, at, n):
        """on a lift about the camera's y AT for N ticks: up and down, turned at once, after 1 to 9 ticks"""
        def leg(t):
            if self.n - self.leg_t >= n * self.LONG:
                return None
            if self.cy > at + 14:
                self.key = "U"
            elif self.cy < at - 14:
                self.key = "D"
            elif self.r.random() < 0.3:
                self.key = self.r.choice(("U", "D", "U", "D", ""))
            return self.key
        return leg

    def way(self, mode):
        up = lambda a, b: [self.lift(n, "U", "punch") for n in range(a, b + 1)]                          # noqa: E731
        down = lambda a, b: [self.lift(n, "D", "punch") for n in range(a, b - 1, -1)]                    # noqa: E731
        return {
            "edge34": lambda: up(1, 2) + [self.lift(3, "U", "punch", 890), self.turns(649, 700), self.lift(3)],
            "edge67": lambda: up(1, 5) + [self.lift(6, "U", "punch", 520), self.turns(280, 500), self.lift(6)],
            "left": lambda: up(1, 6) + [self.to_boss("punch"), self.stand(30)] + down(6, 4) + [self.stand(120)] + up(4, 6) + [self.stand(30)],
            "fight": lambda: up(1, 6) + [self.to_boss("punch"), self.stand(100)] + down(6, 3) + [self.stand(30)] + up(3, 6) + [self.stand(30)],
            "tour": lambda: up(1, 2) + [self.lift(3, "U", "punch", 890), self.turns(649, 240), self.lift(3)] + up(4, 5) + [self.lift(6, "U", "punch", 520), self.turns(280, 160), self.lift(6),
                                                                                                                       self.to_boss("punch"), self.stand(40)] + down(6, 3) + [self.stand(20)] + up(3, 6) + [self.stand(60)],
            "die4": lambda: up(1, 3) + [self.to(500), self.die()],
            "die5": lambda: up(1, 4) + [self.to(500), self.die()],
            "die6": lambda: up(1, 5) + [self.to(500), self.die()],
            "diel": lambda: up(1, 2) + [self.lift(3, "U", "punch", 888), self.kill(""), self.after, self.lift(3)],
            "dieu": lambda: up(1, 2) + [self.lift(3, "U", "punch", 900), self.kill("U"), self.after, self.lift(3)],
            "died": lambda: up(1, 3) + [self.kill("D"), self.after, self.lift(3, "D")],
            "dieu6": lambda: up(1, 5) + [self.lift(6, "U", "punch", 540), self.kill("U"), self.after, self.lift(6)],
            "died6": lambda: up(1, 6) + [self.kill("D"), self.after, self.lift(6, "D")],
            "over5": lambda: up(1, 4) + [self.to(500), self.last],
            "f5_4": lambda: up(1, 3) + [self.to(500), self.f5],
            "f5_5": lambda: up(1, 4) + [self.to(500), self.f5],
            "f5_6": lambda: up(1, 5) + [self.to(500), self.f5],
            "f5_u": lambda: up(1, 2) + [self.lift(3, "U", "punch", 881 + 2 * self.r.randint(0, 4)), self.f5],
        }[mode]()

    def die(self, what=None):
        """(where nobody kills him, as in an INVULN build, r8pilot.py's course sets the clock to 0:01 after 400 ticks: told() leaves that picture out, as it does kill's)"""
        way = super().die(what)

        def leg(t):
            keys = way(t)
            if self.seen["wait"] == 400:
                self.clock.append(self.n)
            return keys
        return leg

    def kill(self, keys):
        """he goes on by KEYS (on a lift) while the clock runs out: the seed says how long before the edge it is set to 0:01"""
        wait = self.r.randint(0, 24)

        def leg(t):
            self.fill = False
            if self.st == 6:
                self.log.append(f"dies at tick {self.n}: ({self.x}, {self.y}), camera ({self.cam}, {self.cy})")
                return None
            if self.n - self.leg_t == wait:
                self.m.poke("t_min", 0)
                self.m.poke("t_sec", 1)
                self.clock.append(self.n)
            return keys
        return leg

    def after(self, t):
        if self.st == 6 or self.m.peek("flow"):
            return ""
        self.fill = True
        self.log.append(f"back at tick {self.n}: ({self.x}, {self.y}), camera ({self.cam}, {self.cy})")
        return None

    def last(self, t):
        self.m.poke("lives", 0)
        self.fill = False
        if self.st != 6:
            self.m.poke("r_energy", 1)
        return "" if self.n - self.leg_t < 900 else None

    def f5(self, t):
        """a cheat build's F5: the round's end at once"""
        self.m.key(7, 1, True)
        if self.n == self.leg_t:
            self.log.append(f"F5 at tick {self.n}: ({self.x}, {self.y}), camera ({self.cam}, {self.cy})")
        if self.check:
            self.check.closing = True
        return "U"

    def step(self):
        keys = super().step()
        if self.live and self.st != 6 and keys is not None:
            self.m.poke("r_energy", self.r.randint(1, self.m.peek("r_emax")))
        if self.n % 3 == 0 and keys is not None:
            self.m.poke("score", 0, *(int(f"{self.points.randint(0, 99)}", 16) for _ in range(3)))       # (BCD, the high end first)
        return keys


def run(prefix, mode, patch=(), long=1.0, **k):
    """the course's Check; PATCH: (place in the ROM, byte) put into it first; LONG: how much of the stay about an edge"""
    c = r8pix.Check(prefix)
    c.drift = k.pop("drift", 0.0)
    for at, v in patch:
        c.build.buf[at] = v

    def pilot(m, mode, **q):
        c.course8 = Pow(m, mode, **q)
        c.course8.LONG = long
        c.course8.check = c
        return c.course8
    return c.course(mode, pilot=pilot, **k)


def told(c):
    """(the pictures that are not the model's, but for those in which the course itself has set the clock; how many times POWER has changed hands)"""
    lo, hi = r8pix.v9pic8.POWER
    return ([q for q, r in zip(c.res, c.res[1:] + c.res[-1:]) if q[3] and not any(q[1] <= k <= r[1] + 1 for k in c.course8.clock)],
            sum((lo <= x[2][1] <= hi) != (lo <= y[2][1] <= hi) for x, y in zip(c.res, c.res[1:])))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prefix")
    ap.add_argument("courses", nargs="+")
    for n, t, d in (("seed", int, 1), ("noise", int, 0), ("opl", int, 0), ("drift", float, 0.0), ("after", float, 0.0)):
        ap.add_argument("--" + n, type=t, default=d)
    ap.add_argument("--bad", type=Path)
    a = ap.parse_args()
    SEED[0], rc = a.seed, 0
    for mode in COURSES if a.courses == ["all"] else a.courses:
        c = run(a.prefix, mode, noise=a.noise, opl=a.opl, drift=a.drift, after=a.after, bad=6 if a.bad else 0)
        off, turns = told(c)
        pw, ys = c.seen["POWER in layer A"], sorted({q[2][1] for q in c.res})
        print(f"{mode}: {len(c.res)} pictures, {pw} with POWER in layer A, {turns} times across an edge, camera y {ys[0]}-{ys[-1]}; not equal to the model: {len(off)} {off[:3]}; faults {dict(c.err)}"
              f" {list(c.first.values())[:2]}{f'; {len(c.nwin)} frames of windows' * bool(c.nwin)}; notes {c.lg.notes}; {c.lg.end[-260:]}")
        rc |= bool(off or c.err)
        if a.bad and c.sheet:
            r8pix.r7pix.sheet(c.sheet, a.bad)
    return rc


if __name__ == "__main__":
    sys.exit(main())
