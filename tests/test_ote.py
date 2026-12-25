"""Step ote (2026-12-23): the arcade's ending on the V9990: RoboCop in his car, the city behind its windows, the credits with the port's own lines, THE END. Every check here is also given a wrong
input, and must refuse it.

- the text (tools/v9k/ote/otecom.py): the thanks behind the port's lines, the testers under their heading, neither heading nor blank without a name; a name longer than 12 characters
  goes on in the next line, 52 lines at the most in all; a character that the arcade's letters do not have stops the build with its name;
- the credits: the arcade's 169 rows as its program has them whatever stands between them and THE END; the port's own at the MSX2 edition's place, a line every two rows;
- the clock: the column a line up and the city a dot on every second frame, no jump but the arcade's own; the arcade's length to the frame with six lines, 32 frames more a line;
- the letters' patterns: a line's six are written before a sprite shows them and stand until none does, for any number of lines;
- the small machine (tools/v9k/sim, tools/v9k/ote/oterun.py): state 1 on a picture of round 9 at several places of the two chips' frames, page 0 given back as it was; by the 0 key every frame of
  states 2 to 6 the model's (which tools/v9k/ote/otecheck.py holds against MAME's), none torn; tune $33 once, $01 at its end; 270,000 points, RD AL, the name entry, BEST PLAYERS, a new game as a
  first one's."""
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools/v9k/ote"), str(ROOT / "tools/v9k/sim")]
from test_eq1w import newest  # noqa: E402

BUILD = Path(os.environ.get("BUILD") or ROOT / "build")
OTE = ROOT / "tools/v9k/ote"
NUMPY = importlib.util.find_spec("numpy")
DATA = NUMPY and all(p.exists() for p in (BUILD / "arcade/maincpu.bin", BUILD / "mame/ending/pal_1200.bin", ROOT / "arcade/robocop.zip"))
if DATA:
    import otecom as C  # noqa: E402
PRE = newest()
if PRE and not (Path(PRE + ".far56.labels").exists() and (BUILD / "v9k/end/end.json").exists()):
    PRE = None                                                              # (a build from before the ending)
CC = shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")


def makefile(name):
    return re.search(rf"^{name} \?=(.*)$", (ROOT / "Makefile").read_text(), re.M)[1].strip()


PORT, THANKS = makefile("ENDING_PORTLINE"), makefile("ENDING_THANKS")
NAMES = "|".join(f"NAME {k + 1}" for k in range(34))                        # (made-up, as many as have room: the testers' own stand in the Makefile's line alone)
LONG = "|".join(f"Somebody {chr(65 + k)} O. d'Example" for k in range(11))      # (names of two lines, as many as have room)


@unittest.skipUnless(DATA, "no numpy, or no arcade set, program and palette")
class Text(unittest.TestCase):
    def test_the_parts(self):
        o = C.own_lines
        self.assertEqual(o("A|B||C", "D|E", "N|M"), ["A", "B", "", "C", "", "D", "E", "", "TESTERS:", "N", "M"])
        for none in ("", " ", "|", " | "):
            self.assertEqual(o("A", "D", none), ["A", "", "D"])
        self.assertEqual(o("", "D", "N"), ["D", "", "TESTERS:", "N"])
        self.assertEqual(o("", "", "Of Two Words Too|N"), ["TESTERS:", "", "Of Two Words", "Too", "", "N"])      # (12 characters fit, the next word does not)
        self.assertEqual(C.name_lines("Of Three Words And More Of Them"), ["Of Three", "Words And", "More Of Them"])
        self.assertEqual(o(), [])
        self.assertEqual(o(PORT, THANKS), ["UNOFFICIAL", "FAN PORT", "", "MSX PORT BY", "RODRIGO", "G. M. GARCIA", "", "Special", "Thanks to", "Facebook", "Community", "MSX BRASIL", "OFICIAL",
                                           "for ROM", "hardware", "testing:"])
        self.assertEqual((len(o(PORT, THANKS, NAMES)), len(o(PORT, THANKS, LONG))), (52, 51))
        with self.assertRaisesRegex(ValueError, "53 lines of the port's own, 52 at the most"):
            o(PORT, THANKS, NAMES + "|ONE MORE")

    def test_the_signs(self):
        """every sign a line may use has a picture of its own in the arcade's letters, and stands for what the arcade's credits use it for"""
        a = C.Arcade()
        seen = {}
        for s, code in C.SIGNS.items():
            g = a.glyph(chr(code))
            self.assertEqual(bool((g > 0).any()), s != " ", s)
            self.assertIsNone(seen.setdefault(g.tobytes(), s if s != seen.get(g.tobytes()) else None) if g.tobytes() in seen else None, s)
        used = {c for t, _ in C.E.credits(a.prog) for c in t}
        self.assertGreater(len(used), 40)
        for s, code in C.SIGNS.items():
            if chr(code) in used:
                self.assertEqual(C.E.show(code), s)
        self.assertEqual(C.coded("Joe-1"), "   " + "J" + chr(0x90 + 14) + chr(0x94) + "-1" + "    ")

    def test_what_stops_the_build(self):
        for bad, says in (("JOSÉ", r"É \(U\+00C9\)"), ("jo\u00e3o", r"ã \(U\+00E3\)"), ("A_B!", r"_ \(U\+005F\) ! \(U\+0021\)"), ("THIRTEENLONGS", "13 characters, the column has room for 12")):
            with self.assertRaisesRegex(ValueError, says):
                C.coded(bad)
            with tempfile.TemporaryDirectory() as d:
                r = subprocess.run([sys.executable, "-I", OTE / "mkv9end.py", "--testers", "NAME ONE|" + bad], env=dict(os.environ, OTE_OUT=d), capture_output=True, text=True, timeout=120)
                self.assertEqual(r.returncode, 1)
                self.assertRegex(r.stderr, "^mkv9end: the ending's line .*" + says)
                self.assertEqual(list(Path(d).iterdir()), [])
        for line in C.own_lines(PORT, THANKS, makefile("ENDING_TESTERS")):  # (what the Makefile has now)
            C.coded(line)
        rule = next(ln for ln in (ROOT / "Makefile").read_text().splitlines() if "mkv9end.py --portline" in ln)
        self.assertIn('--portline "$(ENDING_PORTLINE)" --thanks "$(ENDING_THANKS)" --testers "$(ENDING_TESTERS)" && cp', rule)


@unittest.skipUnless(DATA, "no numpy, or no arcade set, program and palette")
class Rows(unittest.TestCase):
    CASES = ((), (PORT,), (PORT, THANKS), (PORT, THANKS, "NAME 1"), (PORT, THANKS, LONG), (PORT, THANKS, NAMES))

    def held(self, a, n):
        """the arcade's rows of A, whose N lines stand behind them: the program's own"""
        rows, own = list(a.rows), range(a.first, a.first + 2 * n, 2)
        lines = [rows[k] for k in own]
        for k in own:
            rows[k] = " " * C.CW
        more = 2 * max(0, n - C.FREE)
        blank = rows[a.first:a.first + more]
        del rows[a.first:a.first + more]
        want = [t or " " * C.CW for t, _ in C.E.credits(a.prog)]
        return blank == [" " * C.CW] * more and rows == want and [t.strip() for t in lines] == [C.coded(x).strip() for x in a.lines]

    def test_the_arcades_credits(self):
        for case in self.CASES:
            a = C.Arcade(*case)
            n = len(a.lines)
            self.assertTrue(self.held(a, n), n)
            self.assertEqual(len(a.rows), 169 + 2 * max(0, n - 6))
            end = next(k for k, t in enumerate(a.rows) if t.strip() == "THE")
            if n:
                self.assertFalse(a.rows[a.first - 1].strip() or a.rows[a.first + 2 * n - 1].strip())
                self.assertLessEqual(a.first + 2 * n - 1, end - 1)
            if n >= 6:
                self.assertEqual((a.first, end - (a.first + 2 * n - 2)), (C.Arcade(PORT).first, 4))         # (the MSX2 edition's place, and as far before THE END)
            k = next(k for k, t in enumerate(a.rows) if t.strip())
            was, a.rows[k] = a.rows[k], a.rows[k][1:] + "X"                 # (a letter of the arcade's lost)
            self.assertFalse(self.held(a, n))
            a.rows[k] = was

    def test_the_msx2_editions_place(self):
        """tools/msxending.py's own arithmetic, from its source"""
        src = (ROOT / "tools/msxending.py").read_text()
        self.assertIn("at = last + 1 + max(1, (end_row - last - 1 - 2 * len(port_rows) + 1) // 2)", src)
        rows = C.E.credits(C.Arcade().prog)
        end = next(k for k, (t, _) in enumerate(rows) if t.strip() == "THE")
        last = max(k for k, (t, _) in enumerate(rows) if t and k < end)
        n = len(PORT.split("|"))
        self.assertEqual(C.Arcade(PORT).first, last + 1 + max(1, (end - last - 1 - 2 * n + 1) // 2))


@unittest.skipUnless(DATA, "no numpy, or no arcade set, program and palette")
class Clock(unittest.TestCase):
    def steps(self, ext, places=None):
        """the frames at which the column or the city moves by more than a dot, or either goes back"""
        p = [(places or C.places)(f, ext) for f in range(C.S2, C.S0 + ext)]
        return [C.S2 + k + 1 for k, (a, b) in enumerate(zip(p, p[1:])) if not (0 <= b[0] - a[0] <= 1 and 0 <= (b[1] - a[1]) % C.STRIP <= 1)]

    def test_its_places(self):
        for case in Rows.CASES:
            a = C.Arcade(*case)
            ext = a.ext
            self.assertEqual(ext, 32 * max(0, len(a.lines) - 6))
            self.assertEqual(self.steps(ext), [C.S5 + 1 + ext])             # (the arcade's own: two dots as state 5 begins)
            s, x = zip(*(C.places(f, ext) for f in range(C.S2, C.S0 + ext)))
            self.assertEqual((s[0], x[0], s[C.S4 - C.S2 + 1], s[C.S4 - C.S2 + 2], x[C.S4 - C.S2 + 2]), (C.S_FIRST, 0, C.S_FIRST, C.S_FIRST + 1, 1))
            self.assertEqual(s[-1], C.S_FIRST + (C.S5 - 1 - C.S4 + ext) // 2)
        for f in range(C.S4, C.S5):                                         # (the MSX2 edition's, from the same verified dossier)
            self.assertEqual(C.places(f)[0], C.E.col_at(f)[0])
        self.assertTrue(self.steps(0, lambda f, e: (C.places(f)[0], C.places(f)[1] % 511))[1:])              # (a seam a dot short)

    def test_the_end_stands_as_the_arcades(self):
        """THE END's place in the window at the last frame is the same with any number of lines"""
        at = []
        for case in Rows.CASES:
            a = C.Arcade(*case)
            end = next(k for k, t in enumerate(a.rows) if t.strip() == "THE")
            at.append(8 * end - C.places(C.S0 - 1 + a.ext, a.ext)[0])
        self.assertEqual(len(set(at)), 1, at)


@unittest.skipUnless(DATA, "no numpy, or no arcade set, program and palette")
class Letters(unittest.TestCase):
    """the sprites' rows (mkv9end.py letters) with the patterns that take turns, as msx/v9k/v9end.asm ez_cel writes them: one of a line's six halves a picture, frames 2 to 7 of the 32 of a row,
    nine rows below the window's top one"""
    def shown(self, a, own, rows, pats, n, ahead=9):
        """the faults: a sprite in the window with another line's pattern (or one not written yet)"""
        import numpy as np
        col, bad, have = M.inked(a.column()), [], {}
        tiles = [pats[k].copy() for k in range(len(pats))]
        for s in range(C.S_FIRST, C.S_FIRST + (C.S5 - 1 - C.S4 + a.ext) // 2 + 1, 8):
            top = (s + 8) // 16                                             # the column's row of sprites at the window's top (16 q - 8 is row q's first line)
            for q in range(own["row"], min(own["row"] + n, top + ahead + 1)):
                if q not in have:                                           # (written while it is the tenth)
                    have[q] = 1
                    for c in range(6):
                        y = 16 * q - 8
                        t = np.zeros((16, 16), int)
                        for l in range(16):
                            if 0 <= y + l < len(col):
                                t[l] = col[y + l, 16 * c:16 * c + 16]
                        tiles[rows[q][c]] = t
            for q in range(max(0, top), min(len(rows), top + 9)):
                y = 16 * q - 8
                for c in range(6):
                    for l in range(16):
                        if s <= y + l < s + C.PIC_H and 0 <= y + l < len(col) and (tiles[rows[q][c]][l] != col[y + l, 16 * c:16 * c + 16]).any():
                            bad.append((s, q, c, l))
        return bad

    def test_every_line_has_its_letters(self):
        global M
        import mkv9end as M
        for case in Rows.CASES[1:]:
            a = C.Arcade(*case)
            pats, rows, own = M.letters(a)
            n = len(a.lines)
            self.assertEqual((own["lines"], own["base"] % 16), (n, 0))
            self.assertLessEqual(len(pats), 256)
            self.assertLessEqual(own["base"] + 6 * M.TURN, 256)
            self.assertEqual(self.shown(a, own, rows, pats, n), [], n)
        self.assertTrue(self.shown(a, own, rows, pats, n, ahead=10))        # (a line written a row too early: over one that is still shown)
        self.assertTrue(self.shown(a, own, rows, pats, n, ahead=6))         # (too late)


# --- played
@unittest.skipUnless(PRE, "no build with the ending and its label files")
@unittest.skipUnless(CC, "no C compiler")
@unittest.skipUnless(DATA, "no numpy, or no arcade set, program and palette")
class Played(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import machine
        import oterun
        cls.S, cls.R, cls.b = machine, oterun, machine.Build(PRE)
        cls.d = json.loads((BUILD / "v9k/end/end.json").read_text())
        if (BUILD / "v9k/end/end.json").stat().st_mtime > Path(PRE + ".rom").stat().st_mtime:
            raise unittest.SkipTest("the ending's data are newer than the ROM")

    def with_(self, at, *v):
        """the build with these bytes at FAR56's address AT"""
        b = self.S.Build(PRE)
        k = b.g["FAR56_BANK"] * 0x2000 + at - 0xA000
        for i, x in enumerate(v):
            self.assertNotEqual(b.buf[k + i], bytes([x]))
            b.buf[k + i] = x
        return b

    # --- the last round's picture fades out
    def at_end_go(self, b, opl, noise, tick):
        """round 9 in its tick TICK, sent to the ending as its end does (msx/v9k/v9map7.asm r4_end)"""
        m = self.S.Machine(b, opl, noise=noise)
        m.run(until=8.0)
        self.S.enter(m, 9)
        n = []
        m.stop_at("tk_go", fn=lambda q: n.append(1) or len(n) >= tick)
        self.assertIsNotNone(m.run(60.0))
        m.go_on("tk_go")
        for reg, v in ((20, b.g["FAR_AT"] if "FAR_AT" in b.g else 0xA000), (8, b.g["FAR56_BANK"]), (0, b.g["far_go"])):
            m.L.m_set(m.m, reg, v)
        m.stop_at(b.far(56)["end_go"], b.g["FAR56_BANK"])
        self.assertIsNotNone(m.run(1.0))
        m.go_on(b.far(56)["end_go"])
        return m

    def page0(self, m):
        return [m.peek(k) for k in range(0x0040, 0x3E00)]

    def test_state_1(self):
        b = self.b
        m = self.at_end_go(b, 1, 5, 60)
        h0 = b.far(31)["vq_h0"] if "vq_h0" in b.far(31) else None
        self.assertIsNotNone(h0)
        code = bytes(m.peek(h0 - 9 + k) for k in range(9))                  # what msx/v9k/v9end.asm changes: `call nz,swap` behind `ld hl,SWRAM`
        self.assertEqual((code[0], code[3], code[6]), (0x21, 0xC4, 0xC3))
        self.assertEqual(code[4] | code[5] << 8, b.far(31)["swap"])
        was, bad = [m.peek(b.far(31)[k] + 1, 2) for k in ("mp_swm", "mp_swo")] + [m.peek(h0 - 5, 2)], []
        got = self.R.state1(m, bad, step=87)
        self.assertEqual(bad, [])
        self.assertLess(abs(got["state 1, seconds"] - got["the arcade's"]), 0.06)
        self.assertGreater(min(got["dots: the texts', the sprites', the layers'"]), 100)
        self.assertEqual(m.notes(), "")
        self.assertEqual(was[2], b.far(31)["swap"])
        b = self.with_(b.far(56)["ee_out"] + 23, 77)                        # (a wrong level of the sprites')
        bad = []
        self.R.state1(self.at_end_go(b, 0, 6, 60), bad)
        self.assertTrue(any("not the picture's fade" in t for t in bad), bad)

    # --- the picture, the way out
    def test_the_ending(self):
        """by the 0 key, whole: every frame, its sounds, the record, BEST PLAYERS, a new game"""
        m, bad, heard = self.S.Machine(self.b, 1, noise=9), [], []
        m.run(until=30.0)
        self.assertTrue(self.R.in_by_key(m))
        had = self.R.bcd(m, self.b.g["st_carry"]), m.peek(self.b.g["st_carry"] + 4)
        m.stop_at("sfx", fn=lambda q: heard.append((q.t, q.L.m_get(q.m, 9))))
        got = self.R.states26(m, bad)
        self.assertEqual(bad, [])
        self.assertEqual(got["frames unlike the model's"], 0)
        n = C.S0 - C.S2 + self.d["ext"]
        self.assertEqual(got["the arcade's frames seen"], f"{n} of {n}")
        self.assertLess(abs(got["seconds"] - got["the arcade's"]), 0.05)
        self.R.way_out(m, bad, had)
        self.R.new_game(m, bad)
        self.assertEqual((bad, m.notes()), ([], ""))

    def test_what_is_wrong_is_seen(self):
        f = self.b.far(56)
        for what, b, at in (("a letter", self.with_(f["ez_rows"] + 6 * 21 + 2, 9), 600), ("the city's place", None, 40), ("a level", self.with_(f["ez_in"] + 29 + 9, 1), 20)):
            if b is None:
                k = f["ez_lp"]
                raw = self.b.rom[self.b.g["FAR56_BANK"] * 0x2000:][:0x2000]
                j = raw.index(bytes((0x11, 62826 & 255, 62826 >> 8)), k - 0xA000)
                b = self.with_(0xA000 + j + 2, (62826 >> 8) - 4)            # (the clock a little slow)
            m = self.S.Machine(b, 0)
            m.run(until=30.0)
            self.assertTrue(self.R.in_by_key(m))
            self.assertTrue(self.R.sweep(m, 262, parts=((at, 2.0),)), what)


if __name__ == "__main__":
    unittest.main()
