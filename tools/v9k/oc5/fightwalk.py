"""fightwalk.py (oc5, 2026-12-23): round 8's last fight by chance, for tools/v9k/oc2b/r8pix.py (course "meleeN") and fightblank.py: what no recording holds. It stands beside tools/v9k/oc2/r8pilot.py's
courses, whose legs it uses.

meleeN: up to the top floor, and from the robots' first tick on LONG ticks by chance (the seed is N): he runs through them, jumps, crouches, shoots every way, strikes, rides lift 6 down through
their layer and back up; their energy is filled up until LAST ticks before the end, then he fights as r8pilot.py's course `clear`. What he did is told in counts."""
import collections
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "oc2"), str(HERE.parent / "om2"), str(HERE.parent / "sim")]
from r8pilot import B6O, LIFT, Course8  # noqa: E402

LONG = 1200
AIM = ("LA", "RA", "UA", "ULA", "URA", "DA", "DLA", "DRA")


class Melee(Course8):
    def __init__(self, m, mode, fill=True, **k):
        self.r, self.keys, self.until, self.did, self.down = random.Random(mode), "", 0, collections.Counter(), 0
        super().__init__(m, mode, fill, **k)

    def way(self, mode):
        return [self.lift(n, "U", "punch") for n in range(1, 7)] + [self.to_boss("punch"), self.melee, self.fight]

    def melee(self, t):
        m = self.m
        if self.ed != 2:
            return ""
        self.did["ticks"] += 1
        for k, full in ((0, 50), (1, 30)):
            q = self.robots[k]
            self.did[f"robot {k} green or hit"] += q.hp < full
            if q.hp < 8 and not q.die:
                m.poke(self.at(k), full)
        if self.did["ticks"] >= LONG:
            self.log.append("by chance: " + ", ".join(f"{k} {v}" for k, v in sorted(self.did.items())))
            return None
        self.did["jumping"] += bool(self.st)
        self.did["on the lift"] += self.riding
        self.did["under their floor"] += self.cy > 256
        r = self.r
        if self.down:                                                       # (down by lift 6 and up again)
            self.down -= 1
            return "D" if self.down > 120 else "U"
        if self.n < self.until:
            return self.keys if "A" not in self.keys or self.n % 4 < 2 else self.keys.replace("A", "")
        x = LIFT[5][0]
        if abs(self.x - x) <= 6 and not self.st and r.random() < 0.5:
            self.down = 120 + r.randint(10, 60)
            return "D"
        w = r.random()
        if w < 0.5:
            self.keys, k = r.choice(AIM), r.randint(8, 40)
        elif w < 0.62:                                                      # to the lift, or into one of them
            to = r.choice((x, self.robots[0].x, self.robots[1].x))
            self.keys, k = "R" if self.x < to else "L", min(90, abs(self.x - to) // 2 + 1)
        else:
            self.keys, k = r.choice(("L", "R", "LJ", "RJ", "J", "D", "")), r.randint(2, 40)
        self.until = self.n + k
        return self.keys

    def at(self, k):
        """the address of a robot's energy"""
        return self.g["tc_slot"] + B6O + 16 * k + 12
