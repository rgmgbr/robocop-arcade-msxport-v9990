"""Step jy8 (2026-12-18): the junk yard's street checked whole. What its mends and its checkers stand on.

- a new life on map 4: the window opens on him standing (msx/v9k/v9map4.asm r4_lcl gives him the pose of his first tick: what
  msx/robocop.asm's standing tick leaves) and always there (msx/v9k/v9r4.asm m4_robo leaves the blink out of the window's picture);
- an end asked while the death's closing runs (F5) is map 4's own, not map 1's (msx/v9k/v9shut4.asm sh_pic);
- the crowd gate lets nobody in where his feet's own line is solid (msx/v9k/v9gate4.asm g4_way: the wall behind the lift);
- the bottom HUD band's colours: each in force before the first line that shows it, though the band's interrupt came a line late
  (tools/v9k/jy3/jy3_hud.py FIRST), and RoboCop's own greys not among them while he may stand lower than the street;
- tools/v9k/jy8/j8win.py's check of a window's frames tells a strange pixel, one that comes back, one that goes again and a black that is
  not black.
What reads pictures needs numpy (the shared venv's python), else it is skipped."""
import importlib.util
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
pictures = unittest.skipUnless(importlib.util.find_spec("numpy"), "no numpy")


def code(path, label, end):
    """The instructions from a label to a pattern's first match after it, without comments and labels."""
    t = (ROOT / path).read_text()
    t = t[t.index(f"\n{label}:") + 1:]
    t = t[:re.search(end, t, re.M).end()]
    out = []
    for ln in t.split("\n"):
        c = re.sub(r"\s+", " ", re.sub(r"^\w+:", "", ln.split(";")[0])).strip()
        if c:
            out.append(c)
    return out


class NewLife(unittest.TestCase):
    def test_he_stands_when_the_window_opens(self):
        c = code("msx/v9k/v9map4.asm", "r4_lcl", r"jp fr_ground")
        shut = c.index("call fx_far")                                   # the closing first: its picture is the death's last one
        had, a = {}, None
        for ins in c[shut + 1:]:
            if ins == "xor a":
                a = 0
            elif m := re.fullmatch(r"ld a,(\d+)", ins):
                a = int(m[1])
            elif m := re.fullmatch(r"ld \((\w+)\),a", ins):
                had[m[1]] = a
        self.assertEqual(had, {"r_walk": 0, "r_walk2": 0, "r_f236": 0, "r_aim": 2, "r_dir": 8})
        # sd_life gives him the same aim and direction after it, and a standing tick (no key) ends by the same routine
        s = code("msx/cold_far.asm", "sd_life", r"^\s+ret$")
        self.assertEqual(s[s.index("ld (r_aim),a") - 1:s.index("ld (r_dir),a") + 1], ["ld a,2", "ld (r_aim),a", "ld a,8", "ld (r_dir),a"])
        self.assertIn("call fr_ground", code("msx/robocop.asm", "sg_c", r"^\s+jp r_jumpcheck"))

    def test_he_is_in_the_window_s_picture(self):
        c = code("msx/v9k/v9r4.asm", "m4_robo", r"^m4r0:")
        self.assertEqual(c[:6], ["ld a,(r_invul)", "or a", "jr z,m4r0", "ld a,(V9_HOLD)", "or a", "jr nz,m4r0"])
        self.assertEqual(c[6:9], ["ld a,(v9_npic)", "rrca", "jp c,X31_orb_hurt"])
        g = (ROOT / "msx/game.asm").read_text()                          # (V9_HOLD stands till that picture is made, and its opening ends it)
        self.assertRegex(g[g.index("\nmn_pic:"):], r"(?s)^\nmn_pic:\s+call picture\s.*?ld a,\(V9_HOLD\).*?\nmn_lq:")

    def test_an_end_asked_in_the_closing_is_this_map_s(self):
        # F5 held through a death's closing: the new life's first picture has both the hold and the flow. msx/game.asm's flow_go is map 1's
        # and 2's closing, so the window's opening goes on to this map's own (it sends the stack's return past it)
        c = code("msx/v9k/v9shut4.asm", "shp1", r"^sh_end:")
        k = c.index("call sh_lopen")
        self.assertEqual(c[k + 1:k + 6], ["ld a,(flow)", "cp FL_OVER", "jp z,sh_over", "or a", "ret z"])
        self.assertNotIn("jp sh_lopen", c)


class Gate(unittest.TestCase):
    def test_nobody_is_let_in_inside_a_wall(self):
        c = code("msx/v9k/v9gate4.asm", "g4_way", r"call g4_gnd")
        self.assertEqual(c, ["ld de,(g4_y)", "push hl", "call gnd_probe", "pop hl", "sub 1", "sbc a,a", "ret z", "call g4_gnd"])


class Band(unittest.TestCase):
    """The bottom group's colours (tools/v9k/jy3/jy3_hud.py): a palette entry a line, in the horizontal blanks from line 184 on."""
    LATE = 186                          # entry k in force from line 186 + k when the band's interrupt came a line late (jy8's measure)

    def setUp(self):
        self.t = (ROOT / "tools/v9k/jy3/jy3_hud.py").read_text()
        self.first = eval(re.search(r"^FIRST = (\{.*\})$", self.t, re.M)[1], {})                 # noqa: S307

    @pictures
    def test_the_first_lines_are_the_glyphs(self):
        sys.path[:0] = [str(ROOT / d) for d in ("tools/v9k/jy3", "tools/v9k/jy4", "tools/v9k")]
        import v9pic4
        if not (ROOT / "build/v9k/game4/jy3low.json").exists():
            self.skipTest("no build")
        d, seen = v9pic4.Data(), {}
        for name in (n for n in d.e1 if n.startswith("GL_BOT_")):
            g = d.glyph(name)
            row = 8 if int(name[7:], 16) & 0xFFF in (0x045, 0x04D, 0x04E, 0x059) else 0             # (E, M, N, Y: ENEMY, text row 30)
            for y in range(8):
                for p in set(g[:, y].ravel().tolist()) - {0}:
                    seen[p] = min(seen.get(p, 999), 196 + row + y)
        self.assertEqual(set(seen), set(self.first))
        self.assertEqual({p: y for p, y in self.first.items() if y > seen[p]}, {})

    def test_a_late_band_shows_nothing(self):
        import json
        f = ROOT / "build/v9k/game4/jy3low.json"
        if not f.exists():
            self.skipTest("no build")
        for s, r in json.loads(f.read_text()).items():
            for pen, (b, e) in r["ent"].items():
                k = [tuple(w[:2]) for w in r["writes"]].index((b, e))
                if r.get("black") and int(pen) == 3:
                    continue
                self.assertLessEqual(self.LATE + k, self.first[int(pen)], (s, pen))

    def test_his_greys_where_he_stands_low(self):
        at = eval(re.search(r"^S_FROM = (\{.*?\})", self.t, re.M)[1], {})                         # noqa: S307
        self.assertGreaterEqual(at["C"], 1023 - 120)                    # the pit's right edge, knocked back; the camera 120 px behind him


@pictures
class Window(unittest.TestCase):
    def setUp(self):
        import numpy as np
        sys.path.insert(0, str(ROOT / "tools/v9k/jy8"))
        import j8win
        self.np, self.j = np, j8win
        a, b = np.full((8, 8, 3), 9), np.full((8, 8, 3), 5)             # the death's picture and the new life's
        self.pics = [[a.copy()] for _ in range(2)]                      # two frames of the play, the closing, the black, the opening, the play
        for k in (2, 5, 8):
            p = a.copy()
            p[:k] = 0
            self.pics.append([p])
        self.pics += [[np.zeros_like(a)], [np.zeros_like(a)]]
        for k in (6, 3, 0):
            p = b.copy()
            p[:k] = 0
            self.pics.append([p])
        self.pics.append([b.copy()])

    def faults(self):
        b0, b1, f, part = self.j.check(self.pics, 1, 9)
        self.assertEqual((b0, b1), (4, 6))
        return [x[0] for x in f]

    def test_a_right_window(self):
        self.assertEqual(self.faults(), [])

    def test_a_strange_pixel(self):
        self.pics[3][0][7, 7] = (1, 2, 3)
        self.assertEqual(self.faults(), ["closing: neither the picture's nor black"])

    def test_the_old_picture_in_the_opening(self):
        self.pics[7][0][7, 7] = (9, 9, 9)
        self.assertEqual(self.faults(), ["opening: neither the picture's nor black"])

    def test_a_pixel_that_comes_back(self):
        self.pics[3][0][0, 0] = (9, 9, 9)
        self.assertEqual(self.faults(), ["closing: come back"])

    def test_a_pixel_that_goes_again(self):
        self.pics[8][0][7, 7] = 0
        self.assertEqual(self.faults(), ["opening: gone again"])

    def test_a_black_that_is_not(self):
        self.pics[5].append(self.pics[5][0].copy())                     # (the memory at the frame's last line)
        self.pics[5][1][3, 3] = (5, 5, 5)
        b0, b1, f, _ = self.j.check(self.pics, 1, 9)
        self.assertTrue(f)


if __name__ == "__main__":
    unittest.main()
