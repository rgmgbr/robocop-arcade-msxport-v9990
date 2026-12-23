"""r8walk.py (oc2b, 2026-12-23): courses of round 8 that put layer B's ring of 64 rows to the test: the view goes every way that it can, for tools/v9k/oc2b/r8pix.py, which holds every frame against
the model. They stand beside tools/v9k/oc2/r8pilot.py's, whose legs they use.

looseN: up to floor N % 7 by the lifts, then LONG ticks by chance (the seed is N): on a lift up and down and up at once, off it by a jump or a step at any height, along the floors and over their
edges, jumps wherever he stands, with the crowd, the lasers and the bombs about him (his energy is filled up). What he did is told in counts: falls, turns of a lift, jumps, the floors he was on."""
import collections
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "oc2"), str(HERE.parent / "om2"), str(HERE.parent / "sim")]
from r8pilot import JUMP, LIFT, Course8  # noqa: E402

LONG = 2400


class Loose(Course8):
    def __init__(self, m, mode, fill=True, **k):
        self.r, self.keys, self.until, self.goal, self.did = random.Random(mode), "", 0, None, collections.Counter()
        self.was = None
        super().__init__(m, mode, fill, **k)

    def way(self, mode):
        return [self.lift(n, "U", "punch") for n in range(1, int(mode[5:]) % 7 + 1)] + [self.loose]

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
        self.did[f"on floor {self.floor() + 1}"] += 1
        self.was = self.y, self.st, self.riding, self.keys

    def loose(self, t):
        self.count()
        if self.n - self.leg_t >= LONG:
            self.log.append("by chance: " + ", ".join(f"{k} {v}" for k, v in sorted(self.did.items())))
            return None
        r = self.r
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
            self.goal, self.until = r.choice(here or [512]), self.n + 160
            self.keys = ""
        else:
            self.keys = r.choice(("L", "R", "L", "R", "LJ", "RJ", "J", "D", "", "UL", "UR", "LA", "RA"))
            self.until = self.n + r.randint(2, 45)
        return self.keys
