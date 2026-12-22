"""hw63f (2026-12-22): START amid the attract's typed screens leaves no hole in the story's first picture. The story's typing (msx/far3.asm fs_type) blanks the
cell its cursor stands at before it goes to a text's line; after START at PRIME DIRECTIVES, BEST PLAYERS or COMMAND.COM that cell was still theirs, and it lay
in the picture just drawn: a black square of 8 x 8 dots for as long as the picture stood.

- the built story (fr_story, in the small Z80 of tools/v9k/nf0/z80mini.py; its waits, palettes and slides answered here), started with the cursor at every cell
  of the screen: no glyph and no blank ever falls on a line of the four pictures;
- the pictures' lines are read from the built steps themselves, and the same check finds the hole when the cursor is put back where the attract left it."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools/v9k/nf0")]
import z80mini  # noqa: E402
from test_eq1w import labels, newest  # noqa: E402

AT = 0xA000
STORY = {"DIRECTIVES": (20, 138), "BEST PLAYERS": (18, 98), "COMMAND.COM": (4, 194)}                        # (column, line) where a screen may leave the cursor


class Story(z80mini.Z80):
    """fr_story of the built FAR3: every glyph it puts, as (scene, glyph, column, line); 4 the riot's text"""

    def __init__(self, bank, lab, at, spoil=None):
        self.raw = bytearray(65536)
        self.raw[AT:AT + len(bank)] = bank
        super().__init__(self)
        self.lab, self.sp, self.put_at, self.scene = lab, 0xC800, [], -1
        self.X, self.Y = lab["STY_X"], lab["STY_Y"]
        self.raw[self.X], self.raw[self.Y] = at
        nothing = lambda cpu: None                                          # noqa: E731
        for n in ("fs_dark", "fs_waitz", "zj_far", "fs_pal", "fs_flash", "fx_vbl", "fx_waitn"):
            self.traps[lab[n]] = nothing
        self.spoil = spoil
        self.traps[lab["fs_slide"]] = self.slide
        self.traps[lab["fs_glyph"]] = lambda cpu: self.put_at.append((min(self.scene + self.riot(), 4), cpu.r["A"], self.raw[self.X], self.raw[self.Y]))

    def riot(self):
        """1 once the fourth picture's text is over: STY_N has gone past it"""
        return int(self.raw[self.lab["STY_N"]] == 4)

    def slide(self, cpu):
        self.scene += 1
        if self.spoil and self.scene == 0:
            self.raw[self.X], self.raw[self.Y] = self.spoil

    def rd(self, a):
        return self.raw[a & 0xFFFF]

    def wr(self, a, v):
        if AT <= a < AT + 0x2000:
            raise AssertionError(f"a store at {a:04X}h")
        self.raw[a] = v & 255

    def go(self):
        self.call(self.lab["fr_story"])
        return self.put_at


class Hole(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p = newest()
        if not p:
            raise unittest.SkipTest("no build with its label files")
        cls.bank = Path(p + ".far3.bin").read_bytes()
        cls.lab = {**labels(p + ".labels"), **labels(p + ".far3.labels")}
        cls.box = [cls.picture(n) for n in range(4)]

    @classmethod
    def picture(cls, n):
        """the last step's picture of scene n: (x, line, width, lines), from its LMMM (msx/far3.asm fs_slide: a count, then 15 bytes a command)"""
        w = lambda a: cls.bank[a - AT] | cls.bank[a - AT + 1] << 8          # noqa: E731
        a, last = w(cls.lab["st_scenes"] + 4 * n), None
        while cls.bank[a - AT] != 0xFF:
            k = cls.bank[a - AT]
            for i in range(k):
                c = a + 1 + 15 * i
                if cls.bank[c + 14 - AT] >> 4 != 0xC:                       # (a copy, not a fill)
                    last = (w(c + 4), w(c + 6) & 255, w(c + 8), w(c + 10))
            a += 1 + 15 * k
        return last

    def on(self, put):
        """the glyphs and blanks that fall on a picture that stands"""
        out = []
        for s, g, x, y in put:
            if s < 4:
                bx, by, bw, bh = self.box[s]
                if 8 * x + 8 > bx and 8 * x < bx + bw and y + 8 > by and y < by + bh:
                    out.append((s, g, x, y))
        return out

    def test_the_pictures(self):
        self.assertEqual([b[1:] for b in self.box], [(42, 160, 96), (42, 112, 96), (42, 112, 96), (42, 160, 96)])

    def test_no_glyph_on_a_picture(self):
        want = None
        for x in range(32):
            for y in range(2, 208, 8):
                put = Story(self.bank, self.lab, (x, y)).go()
                self.assertEqual(self.on(put), [], (x, y))
                want = want or put
                self.assertEqual(put, want, "the story depends on where the attract left the cursor")
        self.assertEqual({p[0] for p in want}, {0, 1, 2, 3, 4})
        self.assertEqual(want[0][1:], (0, 6, 138))                          # (the first blank: the first text's own first cell)

    def test_the_check_sees_the_hole(self):
        for name, at in STORY.items():
            put = Story(self.bank, self.lab, at, spoil=at).go()
            hit = self.on(put)
            self.assertEqual(hit, [(0, 0, *at)] if name == "BEST PLAYERS" else [], name)


if __name__ == "__main__":
    unittest.main()
