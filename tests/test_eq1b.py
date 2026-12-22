"""Step eq1b: the shooting range (round 3) writes the V9990 by round 1's rules (docs/HW_V9990.md): its palette by the line interrupt of line 227, in
the true vertical blank and never where the chip draws, a late frame included; the colours by lines there 3 lines or more before the first line that
shows them; at its end the display off with the frame's interrupt and a whole frame before anything else changes; the system timer's two bytes read
until they agree; the round's clock at every V9958 frame should the V9990's interrupt stop. The routines of the built ROM run in a small Z80 beside a
model of the frame (tools/v9k/eq1b/rangesim.py). EQ1B_BUILD: another build's prefix. The checks of the checks change a byte of the same build."""
import os
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = Path(os.environ.get("BUILD") or ROOT / "build")
sys.path.insert(0, str(ROOT / "tools" / "v9k" / "eq1b"))
import rangesim  # noqa: E402

# the bottom texts' colours (entries 6-14, one a line from line 191 on): the first line of the picture that shows each
FIRST = {6: 200, 7: 200, 8: 200, 9: 201, 10: 202, 11: 201, 12: 203, 13: 201, 14: 201}
AHEAD = 3                                       # as round 1's (tools/v9k/mkv9game.py)


def newest():
    if os.environ.get("EQ1B_BUILD"):
        return os.environ["EQ1B_BUILD"]
    p = [q for q in (BUILD / "rom").glob("game_v9k*.far9.bin") if all(Path(str(q)[:-9] + e).exists() for e in (".rom", ".labels", ".far9.labels", ".far34.labels"))]
    return str(max(p, key=lambda q: q.stat().st_mtime))[:-9] if p else None


PRE = newest()


class Sources(unittest.TestCase):
    def test_timer_reads_hold(self):
        """in the range's files each read of the system timer's low byte (E6h) stands between two of the high one (E7h), which are compared"""
        for f in ("v9k/v9bonus.asm", "v9k/v9bflow.asm"):
            t = re.sub(r";.*", "", (ROOT / "msx" / f).read_text())
            low = [m.start() for m in re.finditer(r"in a,\(0E6h\)", t)]
            good = re.findall(r"(\w+):\s+in a,\(0E7h\)\s+ld h,a\s+in a,\(0E6h\)\s+ld l,a\s+in a,\(0E7h\)\s+cp h\s+jr nz,(\w+)", t)
            self.assertEqual(len(low), len(good), f)
            self.assertTrue(all(a == b for a, b in good), good)


@unittest.skipUnless(PRE, "no build with its label files")
class Built(unittest.TestCase):
    def frames(self, r, n, **kw):
        c = r.run(n, **kw)
        return c, {f for f, k, clk, e in c.log if rangesim.drawn(k, clk)}

    def test_the_palette_in_the_true_blank(self):
        """600 frames, pictures of 1 to 4 rows, every 9th with all 64 colours: each frame's palette in display lines 227-247, none in the borders"""
        r = rangesim.Range(PRE)
        colours = [31 & i for i in range(192)]
        c, bad = self.frames(r, 600, new=lambda i: (1 + i % 4, colours if i % 9 == 0 else None) if i % 23 else 0)
        self.assertEqual(bad, set())
        blank = [k for f, k, clk, e in c.log if k < 50]
        self.assertGreater(len({f for f, k, clk, e in c.log if k < 50}), 590)
        self.assertGreaterEqual(min(blank), 15)
        self.assertLessEqual(max(blank), 15 + 12)

    def test_the_check_tells_a_line_too_early(self):
        """the check of the check: line 217 in place of 227"""
        r = rangesim.Range(PRE)
        a = r.l["b9v6"] - r.l["b9r_rom"] + r.l["B9R_AT"] if r.l["b9v6"] >= 0xA000 else r.l["b9v6"]
        i = r.m.raw.index(bytes((6, 227)), a, a + 16)
        r.m.raw[i + 1] = 217
        self.assertTrue(self.frames(r, 20)[1])

    def test_a_late_frame(self):
        """the interrupts held for 1 to 100 lines from before the picture's end: no byte where the chip draws, and the next frame as ever"""
        for play in (1, 0):
            for late in (1, 4, 9, 14, 17, 18, 22, 30, 37, 39, 45, 60, 100):
                r = rangesim.Range(PRE, play)
                c, bad = self.frames(r, 12, new=lambda i: (1, [i] * 192), hold=lambda i: late if i in (4, 9) else 0)
                self.assertEqual(bad, set(), f"{late} lines late")
                blank = {}
                for f, k, clk, e in c.log:
                    if k < 50:
                        blank.setdefault(f, k)
                self.assertGreaterEqual(len(blank), 9)
                self.assertEqual({k for f, k in blank.items() if f not in (5, 10)}, {15}, f"{late} lines late: {blank}")
                self.assertEqual(c.pal[50], [11] * 3, "the last picture's colours are there (an entry of no change by lines)")

    def test_a_vr_that_rises_after_the_flag(self):
        """a chip whose VR comes up to 2 lines after its frame interrupt's flag: the palette waits for line 227 all the same, with a new picture or none"""
        for lag in (0, 0.5, 0.9, 1.3, 2):
            r = rangesim.Range(PRE)
            r.c.late = lag
            c, bad = self.frames(r, 60, new=lambda i: i % 3)
            self.assertEqual(bad, set(), f"VR {lag} lines late")
            first = {}
            for f, k, clk, e in c.log:
                if k < 50:
                    first.setdefault(f, k)
            self.assertEqual(set(first.values()), {15}, f"VR {lag} lines late: {first}")

    def test_with_the_v9958s_interrupts(self):
        """both chips' interrupts, the V9958's at 14 phases to the V9990's frame: the palette where no dot is drawn, every picture shown, the main program
        and the routine's state as they were, the interrupts off for no longer than the gun's band (15 lines); and the check of the check: the frame let into
        a refill (test ROM 60's gate, mask 3) and a wait for line 227 without its EI keep them off for the rest of that refill"""
        for phase in range(5, 262, 19):
            r = rangesim.Range(PRE, machine=rangesim.Both)
            worst, kept, shown = r.both(phase)
            self.assertFalse({f for f, k, clk, e in r.c.log if rangesim.drawn(k, clk)}, f"phase {phase}")
            self.assertEqual((kept, shown), (True, 6), f"phase {phase}")
            self.assertLess(worst, 17, f"phase {phase}")
        r = rangesim.Range(PRE, machine=rangesim.Both)
        r.c.LINES = (2, 50, 100, 150, 198)          # (test ROM 60's refills: the last ran into the blank, 14 lines on; the new ones never meet it)
        a, g = (r.l[k] - r.l["b9r_rom"] + r.l["B9R_AT"] for k in ("b9p1", "b9_gt"))
        self.assertEqual((r.m.raw[a], bytes(r.m.raw[g:g + 5])), (0xFB, b"\xF5\xDB\x66\xE6\x02"))
        r.m.raw[a], r.m.raw[g + 4] = 0, 3
        self.assertGreater(r.both(62)[0], 17)

    def test_the_colours_by_lines_are_ahead(self):
        """the bottom texts' nine colours: each there AHEAD lines before the first line that shows it, and not before the band's line"""
        r = rangesim.Range(PRE)
        r.c.want = tuple({v - AHEAD for v in FIRST.values()} | {190, 211})
        r.run(4)
        f = max(k for k, line in r.c.lines if line == 211)
        for e, line in FIRST.items():
            self.assertEqual(r.c.lines[f, line - AHEAD][e], r.c.lines[f, 211][e], f"entry {e}, shown from line {line}")
        self.assertNotEqual([r.c.lines[f, 190][e] for e in FIRST], [r.c.lines[f, 211][e] for e in FIRST])

    def test_the_way_in(self):
        """b9_in with the text page's fill taking 5 to 25 ms: no name, colour or register changes for a whole frame after the text's display-off; the
        display on within 2 lines of frame 2's interrupt (the score alone for two whole frames), the range's colours, all of them, in frame 4's blank"""
        for fill in (5, 12, 17, 21, 25):
            first, on, own = rangesim.Range(PRE).way_in(fill)
            self.assertGreaterEqual(first, 1, f"a fill of {fill} ms: {(first, on, own)}")
            self.assertTrue(2 <= on < 2 + 2 / 262, f"a fill of {fill} ms: {(first, on, own)}")
            self.assertEqual(own, 4, f"a fill of {fill} ms: {(first, on, own)}")

    def test_the_end_of_the_range(self):
        """b9_black from 16 places of the frame: the display off within 3 lines of a frame's interrupt; then a whole picture's time in which nothing is
        written but the colours by lines (R#10, 11, 13, 14 and the palette), before b9_tnm"""
        for i in range(16):
            r = rangesim.Range(PRE)
            r.run(3)
            r.c.passing(i * 16.4 * rangesim.LINE)
            n = len(r.c.regs)
            self.assertTrue(r.go("b9_black", "b9_tnm"))
            end = r.c.lt()
            off = [t for t, g, v in r.c.regs[n:] if g == 8]
            self.assertEqual({v for t, g, v in r.c.regs[n:] if g == 8}, {2}, "the display off, with a frame's interrupt")
            self.assertLess(off[0] % 262, 3)
            self.assertGreaterEqual(end, (off[0] // 262 + 1) * 262, "the frame's picture passes first")
            self.assertLessEqual({g for t, g, v in r.c.regs[n:] if t > off[0]}, {8, 10, 11, 13, 14})
            self.assertFalse([1 for t in r.c.vram if t > off[0]])

    def test_the_timer_reads(self):
        """the two places that read the system timer, at 512 phases around a carry between its bytes: 2 counts out at the most"""
        self.assertLessEqual(rangesim.timer(PRE, "far9", "b9_tw", 3, b"\xED\x5B"), 2)       # to LD DE,(b9_t0)
        self.assertLessEqual(rangesim.timer(PRE, "far34", "fb_go", 0, b"\x22"), 2)          # to LD (FB_T0),HL

    def test_no_frame_interrupt(self):
        """a V9990 that raises no flag: from the third V9958 frame on the round's clock goes on at each"""
        r = rangesim.Range(PRE)
        n = r.dead(12)
        self.assertEqual([(v - n[0]) & 255 for v in n], [0, 0] + list(range(1, 11)))


if __name__ == "__main__":
    unittest.main()
