#!/usr/bin/env python3
"""r8omsx.py (oc2b, 2026-12-23): round 8 in openMSX beside the small machine (tools/v9k/sim), by the same keys in the same ticks: tools/v9k/om2/r7omsx.py with
round 8's pilot and check.

    r8omsx.py gen PREFIX OUT.tcl [--every N]     from the hall to STAGE CLEAR with three deaths on the way (the hall, under the laser, on the second lift)
    r8omsx.py cmp PREFIX IN.tcl OUT [--sheet P]  the frames that the emulator took, each held against the small machine's
The emulator's half is tools/v9k/om2/r7omsx.tcl, with ::r7_map 6 and ::r7_key {1 0x01}."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "om2"), str(HERE.parent / "oc2")]
import r7omsx  # noqa: E402
import r8pix  # noqa: E402
from r8pilot import Course8  # noqa: E402


class Deaths(Course8):
    PLACES = ("the hall", "under the laser", "on the second lift")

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
        return ([self.to(440), die(), self.lift(1), self.to(599), die(), self.lift(2, "U", "punch", 1080), die()]
                + [self.lift(n, "U", "shoot") for n in range(2, 7)] + [self.to_boss("shoot"), self.fight])


r7omsx.ROUND, r7omsx.MAP, r7omsx.PIX, r7omsx.Deaths = 8, 6, r8pix, Deaths

if __name__ == "__main__":
    sys.exit(r7omsx.main())
