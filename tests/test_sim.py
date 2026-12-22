"""hw63f (2026-12-22): the small machine of tools/v9k/sim on the newest build: a few moments of what startany.py and chance.py try by the hundred.

- START amid the attract's typed screens: the story's four pictures and the riot's text as after START on the title;
- a short game by chance from two noisy memories, the same keys: the same pictures, samples and FM writes; nothing that a program of ours should not do;
- the machine itself: a store into the cartridge's ROM is told, and noise in the memories does change the first frames (the power-on's own)."""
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

    def test_a_wrong_store_is_told(self):
        m = self.machine.Machine(self.b)
        m.run(3.0)
        m.poke(0xC800, 0x32, 0x00, 0x81)                                    # LD (8100h),A, run in the RAM
        m.L.m_set(m.m, 0, 0xC800)
        with self.assertRaisesRegex(RuntimeError, "a write to the cartridge 8100"):
            m.run(0.5)


if __name__ == "__main__":
    unittest.main()
