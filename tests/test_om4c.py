"""Step om4c (2026-12-23): round 7's HUD with HI's digits in three blocks, a column to the left of the shared head's: its first row is eight sprites from
10,000 points on, not nine from 100,000 on (msx/v9k/v9hud4q.asm, V9R7). Every check here is also given a wrong input, and must refuse it.

- played in the small machine (tools/v9k/sim) by tools/v9k/om2/r7pix.py with the score led over every digit's first showing: each picture is the model's in every
  dot and in every entry of the sprite table, STAGE CLEAR (the head's blocks again) and a new life among them;
- the sprites on the screen's first lines: eight at most below a million points, nine from there on (HI's seventh digit), as msx/v9k/v9gate5.asm counts them."""
import importlib.util
import shutil
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools/v9k/sim"), str(ROOT / "tools/v9k/om2")]
from test_eq1w import labels, newest  # noqa: E402

PRE = newest()
if PRE and "h4q70" not in (labels(PRE + ".far49.labels") if Path(PRE + ".far49.labels").exists() else {}):
    PRE = None                                                              # (a build from before this step)
CLIMB = {60: 9990, 90: 10000, 120: 49900, 150: 50100, 180: 99900, 210: 100000, 240: 123400, 270: 999900, 300: 1000000, 330: 1234500, 360: 0, 390: 234500, 420: 9900}


@unittest.skipUnless(PRE and (ROOT / "build/v9k/r7/v9h.bin").exists(), "no build with round 7's own HUD")
@unittest.skipUnless(shutil.which("cc") or shutil.which("gcc") or shutil.which("clang"), "no C compiler")
@unittest.skipUnless(importlib.util.find_spec("numpy"), "no numpy (the shared venv's python has it)")
class Score(unittest.TestCase):
    def course(self, mode, scores, patch=None, blocks=None, **k):
        """a course with the score set at SCORES' ticks: r7pix.py's Check, its .top the most sprites on the first lines by the score's millions, .clear the
        same under STAGE CLEAR"""
        import r7pix
        c = r7pix.Check(PRE)
        if patch:
            patch(c.build)
        if blocks:
            c.d.blocks[4:7] = blocks
        c.top, c.clear, play, hud = {}, {}, c.poke, c.d.hud

        def poke(m, n):
            if n in scores:
                for i, v in enumerate(bytes.fromhex(f"{scores[n]:08d}")):
                    m.poke(c.L["score"] + i, v)
            play(m, n)

        def count(st):
            out = hud(st)
            if c.d.HI15 or not st["clear"]:                                  # (once a picture)
                hi = sum(w & 15 and 10 ** (20 - q) * (w & 15) for r, q, w in st["text"] if r == 2 and 14 <= q <= 20) // 1000000
                rows = c.clear if st["clear"] else c.top
                rows[hi] = max(rows.get(hi, 0), sum(y == 0 for _, y, _ in out))
            return out
        c.poke, c.d.hud = poke, count
        c.course(mode, **k)
        return c, [q[1] for q in c.res if q[3]], dict(c.err)

    def test_every_digit(self):
        c, bad, err = self.course("clear", {**CLIMB, 1400: 345600}, step=3, noise=21, opl=1, after=14.0)
        self.assertEqual((bad, err), ([], {}))
        self.assertGreater(c.seen["STAGE CLEAR"], 0)
        self.assertEqual(c.top, {0: 8, 1: 9})
        self.assertEqual(c.clear, {0: 9})                                    # (nobody is left there)

    def test_a_million_through_a_death_and_the_clear(self):
        c, bad, err = self.course("die_street", {20: 1234500}, noise=22)
        self.assertEqual((bad, err), ([], {}))
        self.assertGreater(len(set(c.nwin)), 1)
        self.assertEqual(c.top[1], 9)
        c, bad, err = self.course("clear", {1400: 2345600}, step=12, a=1390, after=14.0)
        self.assertEqual((bad, err), ([], {}))
        self.assertEqual(c.clear, {2: 9})

    def test_a_fault_is_told(self):
        def stays(b):                                                        # the table not built again when the score's high digits change
            at = labels(PRE + ".far49.labels")["h4q70"] - 0xA000 + 8192 * b.g["FAR49_BANK"] - 4
            self.assertEqual(b.rom[at:at + 2], bytes((0x3C, 0x32)))
            b.buf[at:at + 4] = bytes(4)
        self.assertTrue(self.course("quiet", CLIMB, stays, b=130)[2])
        c, bad, err = self.course("quiet", CLIMB, blocks=[(0, 16, 128, 0), (0, 18, 144, 0), (0, 20, 160, 0)], b=230)
        self.assertGreater(min(bad), 180)                                    # (the head's blocks: from 100,000 points on, set at 210 or got by a hit after 180, HI's
        self.assertGreaterEqual(len([n for n in bad if n >= 210]), 15)       # first digit is nowhere;
        self.assertEqual(err, {})                                            # as many sprites: the dots tell it)


if __name__ == "__main__":
    unittest.main()
