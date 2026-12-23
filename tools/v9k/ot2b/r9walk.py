"""r9walk.py (ot2b, 2026-12-23): courses of round 9 that put its changes of layers to the test, for tools/v9k/ot2b/r9pix.py, which holds every frame against the model. They stand beside
tools/v9k/ot2/r9pilot.py's, whose legs they use.

looseN: up to floor N % 8 by the lifts, then LONG ticks by chance (the seed is N): on a lift up and down and up at once, off it by a jump or a step at any height, along the floors and over their
edges, jumps wherever he stands, with the crowd, the lasers and the bombs about him (his energy is filled up). On the top row he turns back before the boss point.
rowN: on the top row ten times to the right and back, each turn at another x of the camera about the places where something changes hands (257, the front's first column; 320, layer B from the ring to
the city, the scene, bank 3; 464, the two men), some of them jumping, some with a stop of 1 to 3 ticks there; down lift 7 and up with turns about the camera's y 264, where the row begins; then over the
boss point, running (N % 4 = 0), jumping (1), step by step (2), or hit in that very tick (3), and FIGHT ticks of running and jumping before ED-209.
dropN: N ticks in front of the boss point he stands still, then on: the lock at another tick of everything else.
As a module: PILOT(name) -> the class of a course."""
import collections
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "ot2"), str(HERE.parent / "oc2"), str(HERE.parent / "om2"), str(HERE.parent / "sim")]
from r8pilot import JUMP  # noqa: E402
from r9pilot import LIFT, Course9  # noqa: E402

LONG, FIGHT = 2400, 160
LINES = (257, 258, 264, 300, 318, 319, 320, 321, 322, 323, 324, 326, 340, 463, 464, 465, 480, 500, 508, 510)     # the camera's x at which he turns


class Walk(Course9):
    def __init__(self, m, mode, fill=True, **k):
        self.r, self.keys, self.until, self.goal, self.did, self.was = random.Random(mode), "", 0, None, collections.Counter(), None
        self.walk_t = self.shaft_t = -1
        super().__init__(m, mode, fill, **k)

    def told(self):
        self.log.append("by chance: " + ", ".join(f"{k} {v}" for k, v in sorted(self.did.items())))

    def up(self, a, b, how="punch"):
        return [self.lift(n, "U", how) for n in range(a, b + 1)]


class Loose(Walk):
    def way(self, mode):
        return self.up(1, int(mode[5:]) % 8) + [self.loose] if int(mode[5:]) % 8 else [self.loose]

    def count(self):
        if self.was:
            y, st, riding, keys = self.was
            d = self.y - y
            self.did["the fastest fall"] = max(self.did["the fastest fall"], d)
            self.did["the fastest climb"] = max(self.did["the fastest climb"], -d)
            self.did["ticks on a lift"] += self.riding
            self.did["lift turned"] += self.riding and riding and {"U", "D"} == {keys[:1], self.keys[:1]}
            self.did["jumps"] += bool(self.st and not st)
            self.did["jumps off a lift"] += bool(self.st and not st and riding)
        self.did[f"at height {self.floor() + 1}"] += 1
        self.was = self.y, self.st, self.riding, self.keys

    def loose(self, t):
        self.count()
        if self.n - self.leg_t >= LONG:
            self.told()
            return None
        r = self.r
        if self.y <= 480 and self.x > 600:                                  # (the boss point is not this course's)
            self.goal, self.until = 400, self.n + 200
        if self.goal is not None:                                           # (to a lift)
            if abs(self.x - self.goal) <= 5 or self.n >= self.until:
                self.goal, self.until = None, self.n
            else:
                self.keys = ("R" if self.x < self.goal else "L") + ("J" if self.stuck > 12 and not self.joy & JUMP else "")
                return self.keys
        if self.n < self.until:
            return self.keys
        near = any(abs(self.x - x) <= 6 and top - 6 <= self.y <= foot + 6 for x, foot, top in LIFT)
        w = r.random()
        if near and w < 0.72:                                               # up, down, up at once, or off it
            if w < 0.60:
                self.keys = "D" if self.keys[:1] == "U" else "U" if self.keys[:1] == "D" else r.choice("UUD")
                self.until = self.n + r.choice((1, 2, 3, 5, 8, 13, 21, 34, 55, 80))
            else:
                self.keys = r.choice(("LJ", "RJ", "L", "R", "J"))
                self.until = self.n + r.randint(4, 30)
        elif w < 0.45:
            here = [x for x, foot, top in LIFT if top - 6 <= self.y <= foot + 6]
            self.goal, self.until = r.choice(here or [384]), self.n + 160
            self.keys = ""
        else:
            self.keys = r.choice(("L", "R", "L", "R", "LJ", "RJ", "J", "D", "", "UL", "UR", "LA", "RA"))
            self.until = self.n + r.randint(2, 45)
        return self.keys


class Row(Walk):
    def way(self, mode):
        n = int(mode[3:])
        return self.up(1, 7) + [self.walk, self.shaft, self.walk, self.boss_point(n % 4), self.dance]

    def turns(self, right):
        """one way of the walk: right until the camera is at a line or past it, left until it is under one"""
        r = self.r
        line = r.choice(LINES)
        jump, stop, till = r.random() < 0.3, r.choice((0, 0, 0, 1, 2, 3)), None
        n = 0

        def go():
            nonlocal till, n
            n += 1
            if till is None and ((self.cam >= line if right else self.cam <= line) or self.st == 0 and n > 260 or right and self.x > 632 or not right and self.x < 300):
                till = self.n + stop
                self.did[f"turned at {line}"] += 1
            if till is not None and self.n >= till:
                return None
            if till is not None:
                return ""
            k = "R" if right else "L"
            if self.stuck > 5 or self.punching:                             # (what blocks him he punches: the bar)
                return self.go_to(self.n, 900 if right else 200, "punch")
            return k + "J" if jump and self.r.random() < 0.2 and not self.joy & JUMP else k
        return go

    def walk(self, t):
        if self.walk_t != self.leg_t:
            self.walk_t, self.k, self.one = self.leg_t, 0, self.turns(True)
        if self.ed:                                                         # (over the boss point by a jump)
            return None
        while (keys := self.one()) is None:
            self.k += 1
            if self.k >= 20:
                return None
            self.one = self.turns(self.k % 2 == 0)
        self.did["ticks on the row, city" if self.cam >= 320 else "ticks on the row, no city"] += 1
        return keys

    def shaft(self, t):
        """lift 7 down, the camera's y about 264 passed twelve times, once to its foot, and up"""
        if self.shaft_t != self.leg_t:
            self.shaft_t, self.k, self.keys, self.until = self.leg_t, 0, "", 0
        if self.ed:
            return None
        if self.riding or abs(self.x - 288) <= 6:
            if self.st:
                return ""
            if self.n >= self.until:
                self.k += 1
                if self.k > 26:
                    return None if self.y <= 480 else "U"
                self.keys = "D" if self.k % 2 else "U"
                self.until = self.n + (90 if self.k == 13 else self.r.randint(1, 9))
                self.did["lift 7 turned"] += 1
            self.did["ticks on lift 7 with the camera at 256 to 272"] += self.cy <= 272
            return self.keys
        return self.go_to(t, 288, "walk") or ""

    def boss_point(self, how):
        def leg(t):
            if self.cam >= 515:
                self.log.append(f"the boss point at tick {self.n}: ({self.x}, {self.y}), state {self.st}, way {how}")
                return None
            if how == 1 and self.x > 560 and not self.joy & JUMP and not self.st and self.r.random() < 0.3:
                return "RJ"
            if how == 2 and self.x > 560:
                return "R" if self.n % 3 == 0 else ""
            if how == 3 and self.cam >= 505:
                self.fill = False                                           # (a hit taken as he comes there: his own bytes, as msx/robo.asm's r_hurt leaves them, are the ROM's work)
                self.m.poke("r_hurt", 1) if "r_hurt" in self.m.b.g else None
            return "R" if self.stuck <= 5 and not self.punching else self.go_to(self.n, 900, "punch")
        return leg

    def dance(self, t):
        if self.n - self.leg_t >= FIGHT:
            self.told()
            return None
        if self.n >= self.until:
            self.keys = self.r.choice(("L", "R", "LJ", "RJ", "J", "D", "", "UR", "RA", "DA"))
            self.until = self.n + self.r.randint(3, 25)
        return self.keys


class Drop(Walk):
    def way(self, mode):
        return self.up(1, 7) + [self.to(640), self.stand(int(mode[4:])), self.to_boss("walk"), self.stand(80)]


def PILOT(name):
    return {"l": Loose, "r": Row, "d": Drop}[name[0]]
