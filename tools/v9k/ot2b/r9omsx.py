#!/usr/bin/env python3
"""r9omsx.py (ot2b, 2026-12-24): round 9 in openMSX beside the small machine (tools/v9k/sim), by the same keys in the same ticks: tools/v9k/om2/r7omsx.py with
round 9's pilot and check.

    r9omsx.py gen PREFIX OUT.tcl [--every N]     from 1F to the round's end with four deaths on the way (1F, the second lift, at the spike, ED-209's fight)
    r9omsx.py cmp PREFIX IN.tcl OUT [--sheet P]  the frames that the emulator took, each held against the small machine's
The emulator's half is tools/v9k/om2/r7omsx.tcl, with ::r7_map 7 and ::r7_key {1 0x02}."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "om2"), str(HERE.parent / "ot2")]
import r7omsx  # noqa: E402
import r9pix  # noqa: E402
from r9pilot import Course9  # noqa: E402


class Deaths(Course9):
    PLACES = ("1F", "on the second lift", "at the spike", "ED-209's fight")

    def __init__(self, m):
        super().__init__(m, "clear")
        self.rec, self.now = [], []
        poke, stick = m.poke, m.joystick

        def note(a, *v):
            a = m.b.g[a] if isinstance(a, str) else a
            self.now += [(a + i, x) for i, x in enumerate(v)]
            poke(a, *v)

        def keys(j):
            self.rec.append((self.x, self.y, self.st, self.cam, j, self.now))
            self.now = []
            stick(j)
        m.poke, m.joystick = note, keys

    def way(self, mode):
        def die():
            leg, new = self.die(), [True]

            def one(t):
                if new:
                    new.clear()
                    self.seen["back"] = self.seen["dying"] = self.seen["wait"] = 0
                    self.m.poke("lives", 3)
                return leg(t)
            return one
        return ([self.to(400), die(), self.lift(1), self.lift(2, "U", "punch", 1580), die(), self.lift(2), self.lift(3), self.lift(4), self.to(343), die()]
                + [self.lift(n, "U", "shoot") for n in (5, 6, 7)] + [self.to_boss("shoot"), self.stand(200), die(), self.fight, self.rescue])


r7omsx.ROUND, r7omsx.MAP, r7omsx.PIX, r7omsx.Deaths = 9, 7, r9pix, Deaths

if __name__ == "__main__":
    sys.exit(r7omsx.main())
