#!/usr/bin/env python3
"""r7odd.py PREFIX MOMENT... [--noise N] [--opl 0|1] [--after S] [--bad OUT.png] (om5b, 2026-12-23): round 7's boss at the moments that a plain course does not meet, played in the small machine
by r7pilot.py's clear course and every picture held against the model (r7pix.py).

MOMENT: what happens, and when:
    die_ / over_ / f5_ (the cheat build's F5) ... new (the tick after the one that makes him), walk (he walks), green (his flash stands), fire (a shot of his is in the air), dying (his
        explosions), end (their last ticks), gone (the tick that finds nothing of him), clear (STAGE CLEAR stands)
    die_: RoboCop dies there, lives on and the course goes on to its end; over_: with his last life: GAME OVER, then a new game at round 7 by its key, played to the boss's end
    time_: the clock stands at 0:01 there: TIME 0:00
    kill_: the boss's energy is 0 there, with whoever is about him: his death and the clear among them
    again: the course to its end twice in one machine, a game after the other
    wild_N: from the boss's making on the keys by chance (N the seed), 1500 ticks; with an even N RoboCop's energy is kept, with an odd one he dies when he dies
Told: the course's log, the pictures, those that are not the model's, what the program or the machine notes; exit 1 with a fault."""
import argparse
import random
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent)]
import r7pix  # noqa: E402
from machine import enter  # noqa: E402
from r7pilot import Course  # noqa: E402

F5 = (7, 1)
WHEN = ("new", "walk", "green", "fire", "dying", "end", "gone", "clear")
CHANCE = ("R", "L", "RA", "LA", "UA", "URA", "ULA", "DA", "D", "A", "J", "RJ", "LJ", "JA", "")


class Odd(Course):
    what, when = "", ""

    def at(self):
        """whether this tick is the moment"""
        g, b = self.m.b.g, self.boss
        o, ph = g["tc_slot"] + 448, self.ed
        p = self.m.peek
        if ph < 2:
            return False
        f, fl, die, w = p(o + 4), p(o + 19), p(o + 59), self.when
        shots = [i for i in range(20) if p(g["eb_tab"] + 16 * i) in (7, 8)]
        self.seen["there"] += 1 <= f <= 8 and not die
        return {"new": f == 1 and self.seen["there"] == 1, "walk": 2 <= f and not die and self.seen["there"] > 90, "green": fl > 0 and not die, "fire": bool(shots) and not die,
                "dying": 0 < die < 255 and self.count("dying", 0 < die < 255) > 20, "end": 0 < die < 255 and self.count("end", 0 < die < 255) > 95, "gone": die == 255, "clear": False}[w]

    def count(self, k, on):
        self.seen[k] = self.seen[k] + 1 if on else 0
        return self.seen[k]

    def act(self):
        """the moment's deed"""
        m = self.m
        self.seen["done"] = 1
        self.log.append(f"{self.what} at tick {self.n}: phase {self.ed}, ({self.x}, {self.y}), the boss {tuple(self.boss) if self.boss else None}, {m.peek('lives')} lives")
        if self.what == "f5":
            m.key(*F5, True)
            self.seen["key"] = 6
        elif self.what == "kill":
            m.poke(m.b.g["tc_slot"] + 448 + 15, 0)              # (msx/boss5.asm b5_hp)
        elif self.what == "time":
            m.poke("t_min", 0)
            m.poke("t_sec", 1)
        else:
            if self.what == "over":
                m.poke("lives", 1)
            self.fill = False
            m.poke("r_energy", 0)

    def play(self, limit=9000):
        over = super().play(limit)
        if over and self.when == "clear" and self.ed == 3:      # (the course ends as STAGE CLEAR comes)
            self.m.run(1.5)
            self.act()
            self.m.run(0.3)
            self.m.key(*F5, False)
        return over

    def wild(self, t):
        if not self.seen["wild"]:
            self.rnd, self.fill, self.way, self.until = random.Random(int(self.when)), int(self.when) % 2 == 0, "", 0
        self.seen["wild"] += 1
        if self.seen["wild"] > 1500:
            return None
        if t >= self.until:
            self.way, self.until = self.rnd.choice(CHANCE), t + self.rnd.choice((2, 3, 5, 8, 14))
        return self.way

    def step(self):
        m, t = self.m, self.n
        if self.what == "wild" and (self.ed >= 2 or self.seen["wild"]):
            return self.wild(t)
        if self.seen["key"]:
            self.seen["key"] -= 1
            if not self.seen["key"]:
                m.key(*F5, False)
        if self.what != "wild" and not self.seen["done"] and self.at():
            self.act()
        if self.seen["done"] and not self.seen["back"]:
            if self.st == 6 and not self.seen["dead"]:
                self.seen["dead"] = 1
                self.log.append(f"he dies at tick {t}")
            if self.seen["dead"] and self.st != 6 and not m.peek("flow"):
                self.seen["back"], self.fill = 1, True
                self.log.append(f"back at tick {t}: ({self.x}, {self.y}), phase {self.ed}, {m.peek('lives')} lives")
        return self.fight(t) if self.ed else self.go_to(t, 3000, "shoot")


def pilot(moment):
    what, when = moment.split("_")
    return type("Odd_" + moment, (Odd,), {"what": what, "when": when})


def play(prefix, moment, noise=0, opl=0, after=8.0, bad=0):
    """-> [the check of each game played]"""
    if moment != "again":
        c = r7pix.Check(prefix)
        c.closing = moment[:2] == "f5"                          # (F5 closes the round's window at any picture)
        c.course("clear", noise=noise, opl=opl, after=after, pilot=pilot(moment), bad=bad)
        if moment.split("_")[0] != "over":
            return [c]
        first = c
    else:
        first = r7pix.Check(prefix).course("clear", noise=noise, opl=opl, after=after, bad=bad)
    m, title = first.lg.m, 0                                    # the front again (the name entry, if it comes, by the button), then a game after it
    end = m.t + 150
    while title < 6 and m.t < end:
        m.run(0.5)
        title = title + 1 if not m.peek("st_round") and not m.peek("front_mode") else 0
        if not title and int(m.t) % 4 == 0:
            m.joystick(0x10)
            m.run(0.1)
            m.joystick(0)
    m.joystick(0)
    return [first, r7pix.Check(prefix).course("clear", after=after, bad=bad, machine=m)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prefix")
    ap.add_argument("moments", nargs="+")
    ap.add_argument("--noise", type=int, default=0)
    ap.add_argument("--opl", type=int, default=0)
    ap.add_argument("--after", type=float, default=8.0)
    ap.add_argument("--bad", type=Path)
    z, fail = ap.parse_args(), 0
    for q in z.moments:
        for k, c in enumerate(play(z.prefix, q, z.noise, z.opl, z.after, 8 if z.bad else 0)):
            bad = [r for r in c.res if r[3]]
            faults = {k: v for k, v in c.err.items()}
            print(f"{q}{' (the game after)' if k else ''}: {c.lg.n} ticks, {len(c.res)} pictures, {len(bad)} not the model's, {len(c.nwin)} frames of windows; faults {faults}; {c.lg.end}"
                  + (f"; notes: {c.lg.notes[:200]}" if c.lg.notes else ""), flush=True)
            for r in bad[:4]:
                print(f"    tick {r[1]} camera {r[2]}: {r[3]} dots")
            fail += bool(bad or faults or c.lg.notes)
            if z.bad and c.sheet:
                r7pix.sheet(c.sheet, z.bad.with_name(f"{z.bad.stem}_{q}{k or ''}.png"))
    return bool(fail)


if __name__ == "__main__":
    sys.exit(main())
