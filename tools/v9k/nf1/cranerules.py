#!/usr/bin/env python3
"""cranerules.py: the rules of map 3's crane, written out number by number (step nf1, 2026-12-19; no module but the standard library's).

The port's msx/crane.asm (cn_turn, cn_pivot, cr_pump, bl_tick) and the arcade's program ($A25E, $A376, $A048, $A13E) give the same numbers:
nfcrane.py runs this class beside MAME's trace (the cab's x, the ball's place, the sounds $1B and $1C in 6,488 ticks of nine fights; the
chain's links in 3,931). tests/test_nf1.py holds its key ticks. The pendulum's table is the program's ($A496), so a Crane is made with the
program's bytes.

One rule differs. The chain goes out on even and in on odd counts: the arcade's count is its pass counter ($FF800A bit 0, $A376), in which a pass
that comes too late and runs nothing counts too; the port's is the crane's age (cn_age). With no late pass after the crane's coming
the two agree (in every run made so far that tick was an even one). tick(lag=n) tells the model of n late passes before the tick."""

CY = 431                            # the cab's y


class Crane:
    """msx/crane.asm's crane: kr_init, then one tick() a logic tick. 8.8 numbers as the Z80 keeps them."""

    def __init__(self, prog):
        p = prog
        self.sin = [int.from_bytes(p[0xA496 + 2 * i:0xA498 + 2 * i], "big") for i in range(65)]
        self.x, self.vx, self.st, self.pump = 1855 << 8, -0x280, 1, 0
        self.f39, self.f3b, self.f3c, self.age, self.count = 0, 1, 0, 0, 0
        self.ang, self.spd, self.r, self.px, self.py = 64 << 8, 0x280, 88, 1816, 320 - 136
        self.bx, self.by, self.side, self.bage, self.snd = 1816, 320, 0, 0, []

    def turn(self):
        if self.age == 1:
            return
        x = self.x >> 8
        if self.st == 1:
            if x < 1631:
                self.st, self.vx = 2, -self.vx
        elif x >= 1769:
            self.st, self.pump, self.vx = 1, 1, -0x200

    def swing(self):
        if not self.pump:
            return
        a = (self.ang >> 8) & 255
        if not self.f39:
            if self.spd >= 0 and a >= 64:
                if self.f3c:
                    self.f3b = self.f3b + 1 if self.f3b < 4 else 1
                if self.spd >= 0x280:
                    self.spd, self.f3c = 0x200, 1
                self.spd += 0xC0
                self.f39 = 1
        elif self.spd < 0 and a < 64:
            self.f39 = 0
            return
        if a < 64 or self.f3b == 1:
            return
        if self.spd >= 0:
            if self.r < 136 and not self.count & 1:
                if self.r == 96:
                    self.snd.append("$1B")
                self.r += 8
        elif self.r != 88 and self.count & 1:
            self.r -= 8

    def ball(self):
        self.bage += 1
        a = (self.ang >> 8) & 255
        if a >= 64:
            self.spd -= 0x28
            if not self.side & 1:
                self.side = 1
                self.snd.append("$1C")
        else:
            self.spd += 0x28
            if not self.side & 2:
                self.side = 2
                self.snd.append("$1C")
        self.ang = (self.ang + self.spd) & 0xFFFF
        a = self.ang >> 8
        d6 = a if a < 64 else 128 - a
        h = self.r * self.sin[64 - d6]
        self.bx = self.px + (h >> 8 if a < 64 else -((h + 255) >> 8))
        self.by = self.py + (self.r * self.sin[d6] >> 8)

    def links(self):
        """The links' places: from the pivot (d = 0) every 8 px while d < radius - 8, each where the ball would be at radius d."""
        a = self.ang >> 8
        d6 = a if a < 64 else 128 - a
        out = []
        for d in range(0, self.r - 8, 8):
            h = d * self.sin[64 - d6]
            out.append((self.px + (h >> 8 if a < 64 else -((h + 255) >> 8)), self.py + (d * self.sin[d6] >> 8)))
        return out

    def tick(self, alive=True, lag=0):
        self.snd = []
        self.age += 1
        self.count += 1 + lag
        if alive:
            self.turn()
        if self.bage:
            self.px, self.py = (self.x >> 8) + (self.vx >> 8) - 36, CY - 102
        self.swing()
        self.ball()
        if alive:
            self.x += self.vx
