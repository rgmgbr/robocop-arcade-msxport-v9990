"""hw63f (2026-12-22): the small machine of tools/v9k/sim on the newest build: a few moments of what startany.py and chance.py try by the hundred.

- START amid the attract's typed screens: the story's four pictures and the riot's text as after START on the title;
- a short game by chance from two noisy memories, the same keys: the same pictures, samples and FM writes; nothing that a program of ours should not do;
- what is written into the picture shown while it is drawn is told with its lines and its writer, what is written in the blank is not;
- (om0) two builds of one play: the test's number is made equal, any other difference is told;
- the machine itself: a store into the cartridge's ROM is told, and noise in the memories does change the first frames (the power-on's own)."""
import ctypes as C
import importlib.util
import shutil
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools/v9k/sim")]
from test_eq1w import newest  # noqa: E402


class Sim(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p = newest()
        if not p or not Path(p + ".rom").exists():
            raise unittest.SkipTest("no build with its label files")
        if not (shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")):
            raise unittest.SkipTest("no C compiler")
        if not importlib.util.find_spec("numpy"):
            raise unittest.SkipTest("no numpy (the shared venv's python has it)")
        import chance
        import machine
        import startany
        cls.chance, cls.machine, cls.startany = chance, machine, startany
        cls.b = machine.Build(p)

    def test_start_amid_the_typed_screens(self):
        got, _ = self.startany.sweep(self.b, [10.8, 14.0, 18.0, 20.5, 42.0])
        self.assertEqual([(t, k) for t, k, _ in got], [(t, [0] * 5) for t in (10.8, 14.0, 18.0, 20.5, 42.0)])

    def test_noisy_memories(self):
        a, c = (self.chance.game(self.b, 7, 45.0, n) for n in (8, 1008))
        self.assertEqual(a[1] + c[1], [])
        self.assertEqual(self.chance.unlike(a, c), [])
        self.assertGreater(len(a[2]), 3000)
        self.assertTrue((a[2]["h"][:120] != c[2]["h"][:120]).any(), "the noise never showed")

    def test_two_builds_of_one_play(self):
        """(om0) chance.py --as: the same build under another test number plays the same game once the number is made equal, and not before"""
        c, at = self.machine.Build(self.b.prefix), 0
        for bank, how in self.chance.NUMBER:
            for q in [self.chance.re.search(how, c.rom[c.g[bank] * 8192:][:8192], self.chance.re.S)]:
                if q:
                    at, c.buf[c.g[bank] * 8192 + q.start("b")] = at + 1, bytes([q["b"][0] ^ 1])
        if not at:
            self.skipTest("the newest build has no test number")
        self.assertEqual(at, 2)
        c.rom = c.buf.raw[:len(c.rom)]
        one, other = (self.chance.game(b, 1, 24.0, 2, rounds=[5]) for b in (self.b, c))
        self.assertTrue(self.chance.unlike(one, other)[0].endswith(" s"))
        self.assertEqual(self.chance.unlike(one, self.chance.game(self.chance.numbered(c, self.b), 1, 24.0, 2, rounds=[5])), [])

    def test_a_picture_written_while_it_is_drawn(self):
        m = self.machine.Machine(self.b)
        m.run(34.0)                                                         # (the title stands)
        m.torn()
        m.run(0.2)
        self.assertEqual(int(m.frames()["tn"][-12:].sum()), 0)
        vram, reg = (C.cast(m.L.m_ptr(m.m, k), C.POINTER(C.c_uint8)) for k in (2, 4))
        y = 120 + reg[17] + 256 * (reg[18] & 31) & 511                      # layer A's row on line 120, its cells under the title's middle
        row = 0x7C000 + (y >> 3) * 128 + 2 * ((reg[20] + 12) & 63)
        lines = 120 - (y & 7), 127 - (y & 7)

        def put(line, add):
            """eight cells of that row other ones, from the outside, as the frame's LINE is drawn"""
            while m.L.m_get(m.m, 6) != line:
                m.run(3e-5)
            for a in range(row, row + 16, 2):
                for p, v in ((4, 0), (3, a & 255), (3, a >> 8 & 255), (3, a >> 16), (0, vram[a] + add & 255)):
                    m.L.m_set(m.m, 14, p << 8 | v)
        put(20, 3)                                                          # while line 20 is drawn, far above them
        m.run(0.05)
        told = [(int(r["t0"]), int(r["t1"]), int(r["tad"]) & ~15) for r in m.frames()[-4:] if r["tn"]]
        self.assertEqual(len(told), 1)
        self.assertTrue(lines[0] <= told[0][0] <= told[0][1] <= lines[1] and row & ~15 <= told[0][2] < row + 16, (told, lines, hex(row)))
        self.assertEqual(len(m.torn_pictures()), 1)
        n = len(m.frames())
        put(180, -3)                                                        # below them: this frame has them whole, the next one the others
        put(230, 3)                                                         # and in the blank
        m.run(0.05)
        self.assertEqual(int(m.frames()["tn"][n:].sum()), 0)

    def test_a_wrong_store_is_told(self):
        m = self.machine.Machine(self.b)
        m.run(3.0)
        m.poke(0xC800, 0x32, 0x00, 0x81)                                    # LD (8100h),A, run in the RAM
        m.L.m_set(m.m, 0, 0xC800)
        with self.assertRaisesRegex(RuntimeError, "a write to the cartridge 8100"):
            m.run(0.5)


if __name__ == "__main__":
    unittest.main()
