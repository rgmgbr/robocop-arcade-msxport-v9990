"""Step fx71 (2026-12-30): what a player saw in test ROM 70. In round 1 ED-209's shells left 9 to 19 dots off his gun's muzzle and the flash at the muzzle was not drawn; in round 2
RoboCop's double shot (weapon 2), above all up to the left, was a quarter of the arcade's picture with weapon 0's bolt on it. In the small machine (tools/v9k/sim), with a build tree.
Every picture is taken twice, with the thing and without it: the dots that differ are the thing's. Each check is also given a wrong input, and must refuse it.

- Double: the shot in its eight aims, rounds 2, 5, 7, 8 and 9: the dots are the arcade's (shot_frames $1583E[2]), each and no other, in two sprites (a slope in
  three in the last four);
- Fight: round 1's fight with a player at both sides of ED-209, near and far: each shell's first place is the arcade's from his (its program's words by his frame and his gun's), the flash is the
  arcade's picture ($BF52: list $3AC74) dot by dot in the shell's first tick and in its third, and there is none in the second; a shell is in front of RoboCop, a gunman's bullet behind him (a
  known difference of rounds 1 and 2); where the flash would be a line's 17th sprite, it alone is left out;
- Tables: the MSX2 edition's 80 % places are still in the converted table's other branch."""
import ctypes
import os
import re
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = Path(os.environ.get("BUILD") or ROOT / "build")
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools/v9k/sim"), str(ROOT / "tools/v9k/fx71"), str(ROOT / "tools/v9k/jy1"), str(ROOT / "tools/v9k"), str(ROOT / "tools")]
from test_eq1w import labels, newest  # noqa: E402

PRE = newest()
if PRE and not (Path(PRE + ".far33.labels").exists() and "de_shl:" in Path(PRE + ".far33.labels").read_text()):
    PRE = None                                                              # (a build from before this step)
SIM = PRE and __import__("machine").library()
PROG = BUILD / "arcade/maincpu.bin"
READY = bool(PRE and SIM and PROG.exists() and (ROOT / "arcade/robocop.zip").exists())
AIMS = "up,up-right,right,down-right,down,down-left,left,up-left".split(",")
GUN_AT, MUZZLE, FLASH = 0xBE06, 0xBE26, 0x3AC74                             # ED-209's gun by his frame 1-8, its muzzle by its frame 1-3 (words dx, dy); his flash's list


def dots(cells, dx=0, dy=0):
    """the opaque dots of the arcade's cells (code, palette, flips, x, y, flash)"""
    import jycom as J
    from v9conv import cell_pens
    out, n = set(), len(J.cells())
    for c, p, fx, fy, x, y, fl in cells:
        v = cell_pens(J.cells(), c % n, fx, fy)
        out |= {(x + dx + i, y + dy + r) for r in range(16) for i in range(16) if v[r, i]}
    return out


def double(aim):
    import fx71_w2
    import mkv9game as MK
    return dots(MK.mxc06_cells(fx71_w2.entries(PROG.read_bytes(), 2 * aim), 0, 0), -1, -1)


def flash(k):
    """picture k: (gun - 1) x 2 + 0 or 1, + 6 facing right's mirror (left)"""
    import mkv9game as MK
    p = PROG.read_bytes()
    cs = MK.mxc06_cells(MK.enemy_ents(p, struct.unpack_from(">I", p, FLASH + 4 * (k % 6))[0], False, 4), 0, 0)
    return dots([(c, q, fx ^ (k >= 6), fy, -14 - x if k >= 6 else x, y, fl) for c, q, fx, fy, x, y, fl in cs])


def table(m):
    """the sprites that the V9990 has now in the picture (one taken out waits below it): (its first line, its cell, its x, its attribute)"""
    s = ctypes.string_at(m.L.m_ptr(m.m, 2) + 0x3FE00, 500)
    q = [s[i:i + 4] for i in range(0, 500, 4)]
    return [(a[0] + 1 & 255, a[1], a[2] | (a[3] & 3) << 8, a[3]) for a in q if not a[3] & 0x10 and not 212 <= a[0] + 1 < 240]


def most(sprites):
    """the most sprites on a line of the picture"""
    n = [0] * 272
    for y, *_ in sprites:
        for i in range(16):
            n[y + i] += 1
    return max(n[:212])


def shown(*ms):
    """[(the picture that is being made, its sprites)] of copies of one machine: the first whole frame that shows it, as the V9990 draws it, line by line (the HUD's colours change by the line)"""
    import numpy as np
    frame, line, out = lambda m: m.L.m_get(m.m, 7), lambda m: m.L.m_get(m.m, 6), []
    for m in ms:
        p0 = m.b.far(31)
        made, ready, end = p0["v9_npic"], p0["v9_ready"], m.t + 0.3
        n = m.peek(made, 2)
        while (m.peek(made, 2) == n or m.peek(ready)) and m.t < end:       # (made, then handed to the V9990 in the blank before that frame)
            m.run(until=m.t + 1 / 3840)
        n, o = frame(m) + 1, np.zeros((212, 256), "<u2")
        m.L.m_cap(m.m, n, n + 1, o.ctypes.data)
        while frame(m) < n or line(m) < 212:
            m.run(until=m.t + 1 / 3840)
        m.L.m_cap(m.m, 0, 0, None)
        out.append((o, table(m)))
    return out


def differ(p, q):
    return {(int(x), int(y)) for y, x in zip(*(p != q).nonzero())}


def inside(s):
    return {(x, y) for x, y in s if 0 <= x < 256 and 0 <= y < 212}


@unittest.skipUnless(READY, "no build with this step's code, or not the arcade's set")
class Double(unittest.TestCase):
    AT = (150, 90)                                                          # its place in the window, in the open

    @classmethod
    def setUpClass(cls):
        import machine
        cls.M, cls.b, cls.at = machine, machine.Build(PRE), {}

    def round(self, n, build=None):
        """the round as it starts, with weapon 2, as a picture is about to be made"""
        m = self.at.get((n, build))
        if m is None:
            m = self.M.Machine(build or self.b)
            m.run(until=6)
            self.M.enter(m, n)
            end = m.t + 40
            while not m.peek("t_run") and m.t < end:
                m.run(0.05)
            m.run(3.5)
            m.poke("wp_ammo", 0x30)
            m.poke("wp_cur", 2)
            m.run(0.2)
            pic = self.b.far(31)["v9_pic"]                                  # (page 0's, at one place in every round)
            m.stop_at(pic)
            self.assertEqual(m.run(0.2), pic)
            m.go_on(pic)
            self.at[n, build] = m
        return m

    def judge(self, m, aim, at=None, other=None):
        """what is wrong with the shot in AIM, in the picture that M is about to make: '' or how many dots of the arcade's (aim OTHER's) are missing and how many more there are, or its sprites"""
        (x, y), s = at or self.AT, m.b.g["shots"]
        u, v = m.peek("cam_x", 2) + 256 + x, m.peek("cam_y", 2) + 36 + y
        c = [m.clone(), m.clone()]
        for i in range(3):
            for k in c:
                k.poke(s + 8 * i, 0xFF)
        c[0].poke(s, 8 + aim, 0, u & 255, u >> 8, 0, v & 255, v >> 8)
        (p, a), (q, b) = shown(*c)
        want, got = {(x + i, y + j) for i, j in double(aim if other is None else other)}, differ(p, q)
        n = len(a) - len(b)
        return f"{len(want - got)} dots missing, {len(got - want)} more" if want != got else f"{n} sprites" if n != 2 else ""

    def test_round_2(self):
        for i, name in enumerate(AIMS):
            self.assertEqual(self.judge(self.round(2), i), "", name)

    def test_rounds_5_and_7_to_9(self):
        """(their own records, a slope in three sprites; they take round 2's cells where they are equal. In round 5 the crane hides the middle)"""
        for n, at in ((5, (60, 100)), (7, (100, 80)), (8, (100, 80)), (9, (100, 80))):
            bad = {AIMS[i]: self.judge(self.round(n), i, at) for i in range(8)}
            self.assertEqual({k: v for k, v in bad.items() if v and not (v == "3 sprites" and "-" in k)}, {}, f"round {n}")

    def test_another_aim_s_picture_is_refused(self):
        for aim in range(7):
            self.assertIn("missing", self.judge(self.round(2), 7, other=aim))

    def test_weapon_0_s_bolt_on_it_is_told(self):
        """(test ROM 70: msx/v9k/v9r.asm obj_shots drew codes 8 to 15 too)"""
        b = self.M.Build(PRE)
        k = [i.start() for i in re.finditer(re.escape(bytes([0xD6, 16, 0xFE, 0xF8, 0x30])), b.rom)]                          # (SUB 16 / CP 0F8h / JR NC)
        self.assertEqual(len(k), 1)
        b.buf[k[0] + 3] = 0xFF
        self.assertRegex(self.judge(self.round(2, b), 2), "more|3 sprites")


@unittest.skipUnless(READY, "no build with this step's code, or not the arcade's set")
class Fight(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """round 1 played to ED-209, held right with shots and a jump where he stands still, his energy kept; then the fight, with the player led to both sides of ED-209: a copy of the
        game at each new kind of shell (his gun's frame, the side) as it is about to be drawn for the first time, and the firsts' places"""
        import machine
        cls.b = machine.Build(PRE)
        cls.f = cls.b.far(33)
        m, g = machine.Machine(cls.b), cls.b.g
        m.run(until=6)
        machine.enter(m, 1)
        end = m.t + 60
        while not m.peek("t_run") and m.t < end:
            m.run(0.05)
        end, k, last, still = m.t + 240, 0, 0, 0
        while m.peek("ED_PH") != 2 and m.t < end:
            x = m.peek("rx", 2)
            still, last = still + 1 if x == last else 0, x
            way = 8 if x < 1660 else 4 if (k // 45) % 2 and x > 1600 else 8 if x < 1720 else 0
            m.poke("r_energy", 40)
            m.joystick(way | (0x10 if k % 6 < 2 else 0) | (0x20 if still > 25 and x < 1600 and k % 20 < 4 else 0))
            m.run(1 / 30)
            k += 1
        cls.ed, cls.first, cls.places = g["tc_slot"], {}, []

        def drawn(q):
            ix = q.L.m_get(q.m, 15)
            if q.peek(ix + 13) == 0 and q.peek(ix + 12) == 0:
                d, w = q.peek(ix + 1), cls.place(q, ix)
                kind = (d if d < 4 else 8 - d, d > 4)
                cls.places.append((kind, w[0] - q.peek(cls.ed, 2), w[1] - q.peek(cls.ed + 2, 2), q.peek(cls.ed + 4)))
                if kind not in cls.first and 60 < w[0] - q.peek("cam_x", 2) - 256 < 196:
                    cls.first[kind] = (q.clone(), ix)
            return False
        m.stop_at(cls.f["esh_x"], g["FAR33_BANK"], drawn)
        end, k = m.t + 90, 0
        while m.t < end and len(cls.first) < 6 and m.peek("ED_PH") == 2:
            m.poke("r_energy", 40)
            m.poke(cls.ed + 15, 22)
            want = m.peek(cls.ed, 2) + (-150, -60, -20, 20, 60, 150)[k // 240 % 6]
            x = m.peek("rx", 2)
            if abs(x - want) > 90:                                          # (past him at once: his legs are in the way)
                m.poke("rx", want & 255, want >> 8)
            m.joystick(0 if abs(x - want) < 8 else 8 if x < want else 4)
            m.run(1 / 60)
            k += 1
        for c, _ in cls.first.values():
            c.go_on(cls.f["esh_x"])

    @staticmethod
    def place(m, ix):
        """a shell's first place: its place less a step for each tick that it has moved and the one of its first (8.8)"""
        u, v = (m.peek(ix + 2, 3) - (n := m.peek(ix + 8, 2)) * (m.peek(ix + 13) + 1) + (n >> 15) * 0x10000 * (m.peek(ix + 13) + 1),
                m.peek(ix + 5, 3) - (n := m.peek(ix + 10, 2)) * (m.peek(ix + 13) + 1) + (n >> 15) * 0x10000 * (m.peek(ix + 13) + 1))
        return u >> 8 & 0xFFFF, v >> 8 & 0xFFFF

    def pair(self, m, ix, age, d=None):
        """the picture with the shell at IX in its tick AGE + 1, and the same without a flash (the tick 5); D: another direction"""
        a, b = m.clone(), m.clone()
        u, v = self.place(m, ix)
        for c in (a, b):
            c.poke(ix + 1, m.peek(ix + 1) if d is None else d)
        a.poke(ix + 13, age)
        if age:                                                             # (its place AGE ticks on, so that its first one stays)
            for o, s in ((2, 8), (5, 10)):
                n = m.peek(ix + s, 2)
                w = m.peek(ix + o, 3) + age * (n - (n >> 15 << 16)) & 0xFFFFFF
                a.poke(ix + o, w & 255, w >> 8 & 255, w >> 16)
                b.poke(ix + o, w & 255, w >> 8 & 255, w >> 16)
            self.assertEqual(self.place(a, ix), (u, v))
        b.poke(ix + 13, 5)
        cx, cy = m.peek("cam_x", 2) + 256, m.peek("cam_y", 2) + 36
        return *shown(a, b), (u - cx, v - cy)

    def judge(self, m, ix, kind, age, k=None):
        """'' or what is wrong with the flash of a shell of KIND (his gun's frame, to the left) at IX in its tick AGE + 1. A dot of the flash that has the colour of what it covers (its own
        shell's) does not tell itself: up to one in twenty"""
        (p, a), (q, b), (x, y) = self.pair(m, ix, age, 8 - kind[0] if kind[1] else kind[0])
        k = (kind[0] - 1) * 2 + (age == 2) + 6 * kind[1] if k is None else k
        want = inside({(x + i, y + j) for i, j in flash(k)}) if age in (0, 2) else set()
        got = differ(p, q)
        return f"{len(want - got)} of {len(want)} dots missing, {len(got - want)} more" if got - want or len(want - got) > len(want) / 20 else ""

    def test_the_first_places(self):
        """(the arcade's: guns 1, 2 and 3 at 53, 72; 44, 52 and 29, 36 from him in his frame 1; MAME, round 1)"""
        p = PROG.read_bytes()
        w = lambda a: struct.unpack_from(">hh", p, a)  # noqa: E731
        want = lambda gun, left, f: tuple(u + v for u, v in zip(w(GUN_AT + 4 * (f - 1)), w(MUZZLE + 4 * (gun - 1))))  # noqa: E731
        self.assertEqual([want(g, True, 1) for g in (1, 2, 3)], [(53, -69), (44, -52), (29, -36)])
        self.assertGreater(len(self.places), 12)
        self.assertEqual(set(self.first), {(g, s) for g in (1, 2, 3) for s in (True, False)} - {(1, False)})                    # (at the street's end he has no room to be far right of him)
        for (gun, left), dx, dy, f in self.places:
            x, y = want(gun, left, f)
            self.assertEqual((dx, dy), (-x if left else x, y), (gun, left, f))

    def test_the_flash(self):
        for kind, (m, ix) in {**self.first, (1, False): self.first[2, False]}.items():
            for age in (0, 1, 2, 3):
                self.assertEqual(self.judge(m, ix, kind, age), "", (kind, "tick", age + 1))

    def test_another_flash_is_refused(self):
        kind, (m, ix) = next(iter(self.first.items()))
        right = (kind[0] - 1) * 2 + 6 * kind[1]
        for k in range(12):
            self.assertEqual(self.judge(m, ix, kind, 0, k) == "", k == right, k)

    def over_him(self, m, ix, typ):
        """how many dots of an enemy's projectile of type TYP, put on RoboCop's chest, are seen, and how many it has"""
        x, y, n, t = m.peek("rx", 2), m.peek("ry", 2) - 32, [], m.b.g["eb_tab"]
        free = next(a for a in range(ix + 16, t + 320, 16) if m.peek(a) == 0)                                                   # (one that this picture has not come to)
        for up in (0, 90):
            c = [m.clone(), m.clone()]
            c[0].poke(free, typ, 4, 0, x & 255, x >> 8, 0, y - up & 255, y - up >> 8, 0, 0, 0, 0, 0, 5)
            (p, _), (q, _) = shown(*c)
            n.append(len(differ(p, q)))
        return n

    def test_the_shells_are_in_front_of_him(self):
        m, ix = self.first[3, True]
        seen, has = self.over_him(m, ix, 5)
        self.assertGreater(has, 20)
        self.assertGreater(seen, 0.9 * has)                                 # (a dot of it may have his colour)
        seen, has = self.over_him(m, ix, 1)                                 # a gunman's bullet: behind him, and the check tells it
        self.assertLess(seen, 0.5 * has)

    def crowded(self, m, ix, n):
        """the sprites with N gunmen's bullets on the flash's lines: (with the flash, without)"""
        x0, (u, v), t, out = m.peek("cam_x", 2) + 256, self.place(m, ix), m.b.g["eb_tab"], []
        for age in (0, 5):
            c, k = m.clone(), 0
            for i in range(20):
                a = t + 16 * i
                if k < n and a != ix and c.peek(a) == 0:
                    x = x0 + 8 + 16 * k
                    c.poke(a, 1, 4, 0, x & 255, x >> 8, 0, v & 255, v >> 8, 0, 0, 0, 0, 0, 5)
                    k += 1
            c.poke(ix + 13, age)
            self.assertEqual(k, n)
            out.append(c)
        return [s for _, s in shown(*out)]

    def give_way(self, m, ix):
        """{bullets on the line: (the most on a line with the flash, without, the flash's sprites shown, the other sprites the same)}, while the others fit"""
        r = {}
        for n in range(4, 16):
            a, b = self.crowded(m, ix, n)
            if most(b) > 16:
                break
            r[n] = most(a), most(b), len(a) - len(b), {s[0:3:2] for s in b} <= {s[0:3:2] for s in a}
        return r

    def test_the_flash_alone_gives_way(self):
        r = self.give_way(*self.first[2, True])
        self.assertTrue(all(v[0] <= 16 and v[3] for v in r.values()), r)
        self.assertEqual({v[2] for v in r.values()}, {0, 3}, r)             # (its three pieces, or none: never a part of it)

    def test_a_flash_that_stays_is_told(self):
        """(its class 0, as every other object that never leaves: 17 sprites on a line)"""
        import machine
        at = self.f["FAR33_BANK"] * 8192 + self.f["esh3"] - 0xA000
        b = machine.Build(PRE)
        k = b.rom.index(bytes([0x3E, 4, 0x32]), at, at + 24)                # (LD A,OC_FLASH / LD (ocls),A)
        m, ix = self.first[2, True]
        old = m.b.buf[k + 1]
        try:
            m.b.buf[k + 1] = 0                                              # (the machines read the build's own bytes)
            r = self.give_way(m, ix)
        finally:
            m.b.buf[k + 1] = old
        self.assertGreater(max(v[0] for v in r.values()), 16, r)


@unittest.skipUnless((BUILD / "conv/ed209_tab.inc").exists() and PROG.exists(), "no build tree")
class Tables(unittest.TestCase):
    def test_both_editions_places(self):
        p, t = PROG.read_bytes(), (BUILD / "conv/ed209_tab.inc").read_text()
        for name, at, n in (("ed_gun_at", GUN_AT, 8), ("ed_muzzle", MUZZLE, 3)):
            part = re.search(name + r":.*?\n\s+if V9K\n(.*?)\n\s+else\n(.*?)\n\s+endif", t, re.S)
            v9, v8 = ([tuple(int(i) for i in ln.split("db")[1].split(",")) for ln in s.splitlines()] for s in part.groups())
            words = [struct.unpack_from(">hh", p, at + 4 * i) for i in range(n)]
            self.assertEqual(v9, words)
            self.assertEqual(len(v8), n)
            self.assertTrue(all(abs(a * 0.8 - b) <= 1 for u, w in zip(words, v8) for a, b in zip(u, w)), (words, v8))
            self.assertNotEqual(v8, words)


if __name__ == "__main__":
    unittest.main()
