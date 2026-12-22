"""Step r6 (2026-12-22): round 6, the second shooting range: round 3's code and data (the arcade's $12B2E reads no round byte).

Without a build: the 6 key at START is in the test builds alone; round 5's end comes back to fl_go, whose last jump is the range's way in; the range's end goes by its round.
On the newest build, in the small machine of tools/v9k/sim (tools/v9k/r6/r6sim.py):
- round 5's end gives its 40,000 points and leads into the range with the score, the energy and its maximum; after the range's rating round 7 with them
  (om2; until test ROM 64 the game ended here);
- POWER's bar after two perfect ranges (a maximum of 80: ten cells, columns 13-22, as MAME shows it: tools/v9k/r6/max80.lua) and TIME, which stands on the same line here, never share a
  cell: TIME is a column to the right for the whole round when he brings 60, and where it always was otherwise."""
import importlib.util
import json
import os
import shutil
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools/v9k/sim"), str(ROOT / "tools/v9k/r6")]
from test_bn2 import code  # noqa: E402
from test_eq1w import newest  # noqa: E402

BUILD = Path(os.environ.get("BUILD") or ROOT / "build")


def part(name, first, last, env):
    """the lines of a source from the label FIRST to the label LAST, as an assembly with ENV takes them"""
    src = [ln.strip() for ln in code((ROOT / "msx" / name).read_text(), env)]
    a = next(i for i, ln in enumerate(src) if ln.startswith(first + ":"))
    z = next(i for i, ln in enumerate(src) if i > a and ln.startswith(last + ":"))
    return src[a:z]


class Source(unittest.TestCase):
    def test_the_6_key(self):
        src = (ROOT / "msx" / "gameinit_far.asm").read_text()
        with_, without = ("\n".join(code(src, {"V9K": 1, "D4_ON": k})) for k in (1, 0))
        self.assertIn("bit 6,a", with_)
        self.assertNotIn("bit 6,a", without)

    def test_round_5s_end(self):
        """map 3's r4_end returns: FAR34's fl_go goes on to fb_go, as after map 2"""
        src = part("v9k/v9map5.asm", "r4_end", "r4_set", {"V9K": 1})
        self.assertEqual(src[-1], "ret")
        self.assertFalse([ln for ln in src if "m2_rec" in ln or ln.startswith("jp")])
        fl = (ROOT / "msx/v9k/v9text.asm").read_text()
        at = fl.index("ld hl,r4_end35")
        self.assertRegex(fl[at:at + 400], r"(?s)call f35 .*?\n\s+jp fb_go")

    def test_the_ranges_end(self):
        """round 3's to round 4, round 6's to round 7 (om2), by the same entry of each round's own bank"""
        src = part("v9k/v9bflow.asm", "fb_end", "f35", {"V9K": 1})
        self.assertEqual(src, ["fb_end: ld hl,r4_in35", "ld a,(st_round)", "cp 6", "jr nz,f35a", "f35c:   ld a,FAR45_BANK", "jr f35b"])


class Played(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p = newest()
        if not p or not Path(p + ".rom").exists() or not (BUILD / "v9k/bonus/v9bonus.json").exists():
            raise unittest.SkipTest("no build with its label files")
        if not (shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")):
            raise unittest.SkipTest("no C compiler")
        if not importlib.util.find_spec("numpy"):
            raise unittest.SkipTest("no numpy (the shared venv's python has it)")
        import machine
        import r6sim
        cls.sim, cls.b = r6sim, machine.Build(p)
        if not cls.b.g.get("D4_ON"):
            raise unittest.SkipTest("the newest build has no keys of the rounds")
        cls.e = json.loads((BUILD / "v9k/bonus/v9bonus.json").read_text())["eq"]
        t = (BUILD / "v9k/bonus/v9bt.bin").read_bytes()
        cls.row = list(t[cls.e["V9B_NA"] + 25 * 32:][:32])                  # the range's bottom line without a value

    def bar(self, energy, most):
        """POWER's cells: the points eight a cell, the maximum's cells"""
        return [self.e["V9B_BAR"] + min(8, max(0, energy - 8 * k)) for k in range(most // 8)]

    def time(self, t):
        return [self.e["V9B_DIG5"] + t // 10, self.e["V9B_DIG5"] + t % 10]

    def check_row(self, note, at):
        """a note of r6sim.py's: the bottom line's TIME at column AT, the bar's cells, nothing of one on the other's"""
        _, what, t, en, mx, _, row = note
        label = self.row[22:27]
        self.assertEqual(row[at:at + 7], label + self.time(t & 0x7F if t < 128 else 0), what)
        return row[13:at]

    def test_from_round_5(self):
        r = self.sim.Range(self.b, from5=True)
        self.assertEqual((r.m.peek("st_map"), r.m.peek(self.b.g["st_carry"] + 5)), (0xFF, 6))
        r.play()
        at = dict((n[1], n) for n in r.log)
        self.assertEqual(at["1.0"][5], 40000)
        self.assertEqual(at["1.0"][3:5], (40, 40))
        self.assertEqual(self.check_row(at["1.0"], 22), self.bar(40, 40) + [0] * 4)
        self.assertEqual(r.m.peek("st_round"), 6)
        r.m.run(30.0)                                                       # (om2) round 7, the points kept
        self.assertEqual((r.m.peek("st_map"), r.m.peek("st_round")), (5, 7))
        self.assertGreaterEqual(int(bytes(r.m.peek(self.b.g["score"] + k) for k in range(4)).hex()), 40000)
        self.assertEqual(r.m.notes(), "")

    def test_two_perfect_ranges(self):
        r = self.sim.Range(self.b, emax=60, energy=24, hit_all=True).play()
        for n in r.log:
            if n[1][0] not in "12":
                continue
            bar = self.check_row(n, 23)
            self.assertEqual(len(bar), 10)
            if n[1] == "2.9":
                self.assertEqual((n[3], n[4]), (80, 80))
                self.assertEqual(bar, self.bar(80, 80))
            elif n[1] == "1.0":
                self.assertEqual(bar, self.bar(24, 60) + [0] * 3)
        self.assertIn("2.9", [n[1] for n in r.log])

    def test_a_perfect_one_from_40(self):
        r = self.sim.Range(self.b, energy=24, hit_all=True).play()
        n = next(n for n in r.log if n[1] == "2.9")
        self.assertEqual((n[3], n[4]), (60, 60))
        self.assertEqual(self.check_row(n, 22), self.bar(60, 60) + [0] * 2)


if __name__ == "__main__":
    unittest.main()
