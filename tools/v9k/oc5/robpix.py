#!/usr/bin/env python3
"""robpix.py (oc5, 2026-12-23): round 8's two big robots for tools/v9k/oc2b/r8pix.py's Check: who stands in layer A by the rules' bytes (msx/boss6_eq.inc), $2A's lob and cannon, ED-209's shells and the
flash at his gun. Each is written here anew from those bytes, not taken from what the engine drew."""


class Robots:
    def robots(self, p):
        """{0 ($2A) or 1 ($2C): [which, x, y, facing, body 1-8, gun 0-2 or -1, bob, flash]}: who has a frame and is not gone. A dying ED-209's body is frame 1, his gun hangs where it did as he fell"""
        f, out = self.build.far(29), {}
        for k, a in enumerate((f["B6O"], f["C6O"])):
            x, y, frame, face, die = p.w(a), p.w(a + 2), p.b(a + 4), p.b(a + 5) & 1, p.b(a + 14)
            if not 1 <= frame <= 8 or die == 0xFF:
                continue
            hit = int(p.b(f["E6O"] + 3 * k) != 0)
            fell = p.b(f["E6O"] + 3 + (f["E5_LF"] + 128 & 255) - 128) if die else frame
            out[k] = [k, x, y, face, frame] + ([max(p.b(f["c6_gf"]), 1) - 1, self.d.bob[fell]] if k else [-1, 0]) + [hit]
        return out

    def big(self, p):
        """those of the picture p, for the model. One that waits (msx/v9k/v9boss8.asm m8_rob: the fourth byte of b8_k) is what it was in the picture before; whether it may: tools/v9k/oc5/fightblank.py"""
        out, at = [], self.build.far(53)["b8_k"] + 3
        for k, name in enumerate(("$2A", "$2C")):
            waits = p.e(at + 4 * k)[0]
            r = (p.had if waits else p.two).get(k)
            if waits:
                self.seen["a robot waits"] += 1
            if r:
                self.seen[name + " dying" * (p.b(self.build.far(29)["B6O"] + 16 * k + 14) != 0) + " green" * r[7]] += 1
                out.append(r)
        return out

    def shell(self, b):
        """a shell's 16 bytes: its place and its step a tick, x and y, in 1/256 dots"""
        return [int.from_bytes(b[q:q + 3], "little") for q in (2, 5)], [int.from_bytes(b[q:q + 2], "little", signed=True) for q in (8, 10)]

    def poke(self, m, n):
        """at every tick's start: where each shell began (its count of moves, eb_tab + 13, is 0 in the tick that made it; it stops at 2)"""
        for i in range(20):
            a = self.L["eb_tab"] + 16 * i
            if m.peek(a) == 5 and not m.peek(a + 13):
                f, v = self.shell(m.peek(a, 16).to_bytes(16, "little"))
                self.made = {**getattr(self, "made", {}), i: [c - w for c, w in zip(f, v)]}
        return super().poke(m, n)

    def births(self, p):
        """(as each picture's drawing starts) the fireballs' as in round 7; both robots; the shells' (type 5): the place each began at and how many times it has moved since. A shell that has struck
        moves no more, and the arcade's flash at the gun stands still with it. (oc7) One that no picture has shown yet tells its age by the way from where it began: its own count stops at two"""
        super().births(p)
        p.had, self.two = getattr(self, "two", {}), self.robots(p)
        p.two = self.two
        was, new = getattr(self, "shells", {}), {}
        for i in range(20):
            a = self.L["eb_tab"] + 16 * i
            if p.b(a) != 5:
                continue
            f, v = self.shell(p.m(a, 16))
            f0, v0, n0 = was.get(i, (f, None, 0))
            moves = lambda f0: max(((c - c0) // w for c, c0, w in zip(f, f0, v) if w), key=abs, default=0)           # noqa: B023, E731
            n = moves(f0)
            if v != v0 or n < n0 or f != [c0 + n * w for c0, w in zip(f0, v)]:             # another shell than the one that had this place: made since
                n = p.b(a + 13) + 1
                if n == 3 and i in getattr(self, "made", {}):
                    n = max(n, moves(self.made[i]))
                f0 = [c - n * w for c, w in zip(f, v)]
            new[i] = f0, v, n
        self.shells = p.shells = new

    def fire(self, p, i, a, t, d, x, y, sp, tk, put):
        """ED-209's shells are those that begin over the top floor's turrets while he is there: the flash stands before one in its first tick (picture 0) and in its third (picture 1)"""
        if t == 5 and i in p.shells and p.b(self.L["ED_PH"]) == 2 and d in (1, 2, 3, 5, 6, 7):
            f0, v, n = p.shells[i]
            if f0[1] >> 8 < 490 and n in (1, 3):
                put("ED-209's flash", self.o["N8_EDFL"] + 2 * (d - 1 if d < 4 else 10 - d) + n // 2, f0[0] >> 8, f0[1] >> 8)
        super().fire(p, i, a, t, d, x, y, sp, tk, put)

    def big_fire(self, p, i, t, d, x, y, sp, tk, put):
        """the olive robot's: round 7's boss's, but the lob's spark is mirrored when it flew to the left (direction 11: MAME's runs)"""
        if sp and t == 7:
            put("lob's spark", self.o["N8_SPARK"] + (d == 11), x, y)
        else:
            self.boss_fire(p, i, t, d, x, y, sp, tk, put)
