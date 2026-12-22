"""kn1 (2026-12-22): no round asks the V9990 or the OPL4 for a kind of access that no real machine has shown right (docs/HW_V9990.md rule 21; tools/v9k/sim/kinds.py).

- the newest build, the front and every round played by chance for a minute: nothing that stands neither in proven.txt nor in proven.py's LISTED;
- the check finds what it is for: a command of another kind, a mask open over both layers, a name read while the picture is drawn in a round... put into a running game from outside;
- proven.txt holds only what test ROM 56 did in the rounds that a real machine ran, and never the open mask."""
import importlib.util
import shutil
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools/v9k/sim")]
import proven  # noqa: E402
from test_eq1w import newest  # noqa: E402


class Table(unittest.TestCase):
    def test_what_is_proven(self):
        k, gap = proven.proven()
        self.assertGreater(len(k), 400)
        self.assertEqual(set().union(*k.values()), {"front", "1", "2", "3", "4"})
        self.assertEqual([w for w in k if "mask" in w or w in proven.LISTED], [])
        self.assertEqual(sorted(gap), [0, 1, 2])
        self.assertTrue({"copy A to A", "copy A to B", "copy B to A", "copy A to B, transparent dots", "fill in B"} <= proven.commands())
        self.assertNotIn("copy A to B, LOP 1Eh", proven.commands())
        for w, why in proven.LISTED.items():
            self.assertGreater(len(why), 40, w)                             # (a kind stands there with its reason)


class Kinds(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = newest()
        if not cls.p or not Path(cls.p + ".rom").exists():
            raise unittest.SkipTest("no build with its label files")
        if not (shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")):
            raise unittest.SkipTest("no C compiler")
        if not importlib.util.find_spec("numpy"):
            raise unittest.SkipTest("no numpy (the shared venv's python has it)")
        import kinds
        import machine
        cls.kinds, cls.machine = kinds, machine

    def test_every_round_does_what_a_real_machine_has_shown(self):
        t, gap = self.kinds.table(self.p, range(8), 60.0)
        self.assertEqual(self.kinds.unproven(t, gap), [])
        by = set().union(*t.values())
        self.assertTrue({"front", "1", "2", "3", "4", "5", "6", "7"} <= by, by)      # (every round came up)
        self.assertGreater(len(t), 380)

    def test_a_new_kind_is_found(self):
        """a game that runs, and from outside: the registers of a copy that no round makes, a mask of the kind that made the stripes, a register of the OPL4's that no tune writes"""
        real, done = self.machine.Machine.run, []

        def run(m, *a, **k):
            r = real(m, *a, **k)
            if m.t > 40 and not done:
                done.append(m.t)
                out = lambda p, v: m.L.m_set(m.m, 14, p << 8 | v)                # noqa: E731
                for i, v in enumerate((0, 0, 0, 1, 3, 2, 0, 1, 9, 0, 8, 0, 0, 0x1E, 0xFF, 0xFF, 0, 0, 0, 0, 0x40)):
                    out(4, 32 + i)
                    out(3, v)
            return r
        self.machine.Machine.run = run
        try:
            t, gap = self.kinds.table(self.p, [2], 60.0)
        finally:
            self.machine.Machine.run = real
        self.assertEqual(len(done), 1)
        bad = [w for w, _ in self.kinds.unproven(t, gap)]
        self.assertIn(proven.WRONG, bad)
        self.assertTrue(any(w.startswith("copy A to B, LOP 1Eh") and "by an odd number of dots" in w for w in bad), bad)


if __name__ == "__main__":
    unittest.main()
