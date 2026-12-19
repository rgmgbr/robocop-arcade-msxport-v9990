"""Step jy8 (2026-12-18): the junk yard's street checked whole. What its mends and its checkers stand on.

- a new life on map 4: the window opens on him standing (msx/v9k/v9map4.asm r4_lcl gives him the pose of his first tick: what
  msx/robocop.asm's standing tick leaves) and always there (msx/v9k/v9r4.asm m4_robo leaves the blink out of the window's picture);
- an end asked while the death's closing runs (F5) is map 4's own, not map 1's (msx/v9k/v9shut4.asm sh_pic);
- the crowd gate lets nobody in where his feet's own line is solid (msx/v9k/v9gate4.asm g4_way: the wall behind the lift);
- the bottom HUD band's colours: each in force before the first line that shows it, though the band's interrupt came a line late
  (tools/v9k/jy3/jy3_hud.py FIRST), and neither RoboCop's own greys among them while he may stand lower than the street nor the browns
  of the slabs that fall through the pit's floor (PIT_SLAB);
- on a line over 16 sprites the enemies' bullets are the ones that go, not the men behind them (msx/v9k/v9pic4.asm r4_solb); two dead
  men in the same picture at the same place take the line's sprites once (msx/v9k/v9r4.asm m4_vis);
- a crate, a drum or a pickup stays while its lines lose less than one column of it (msx/v9k/v9gate4.asm g4_sol, the same rule in
  tools/v9k/jy8/j8sol.py), and the ammunition crate's symbol takes one sprite a line (tools/v9k/jy3/jy3_sprites.py overlay);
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


class Bullets(unittest.TestCase):
    def test_they_go_to_the_table_s_end_on_a_full_line(self):
        self.assertRegex((ROOT / "msx/v9k/v9map4.asm").read_text(), r"\nr4_jt2: jp r4_rs[^\n]*\n\s+jp r4_solb\n")
        c = code("msx/v9k/v9pic4.asm", "r4_solb", r"^r4_ent:")
        self.assertEqual(c[:8], ["call r4_sol", "ld a,(M4_AR)", "or a", "ret nz", "ld hl,(g_ebs)", "ld a,h", "sub l", "ret z"])
        k = c.index("cp 17")                                            # a line with more than 16, four looked at in each of them, 5 apart
        self.assertEqual(c[k - 2:k + 6], ["ld c,4", "ld a,(de)", "cp 17", "jr nc,r4b3", "ld a,e", "add a,5", "ld e,a", "dec c"])
        k = c.index("cp 126")                                           # the table's 125 entries hold the copy made past the last
        self.assertEqual(c[k - 2:k + 2], ["ld a,(nsat)", "add a,b", "cp 126", "ret nc"])
        k = len(c) - 1 - c[::-1].index("ldir")                          # their marks (the gate and the covers read them) go with them
        self.assertEqual(c[k + 1:k + 7], ["pop bc", "ld a,(nsat)", "ld (g_ebe),a", "sub b", "ld (g_ebs),a", "ret"])


class StillThings(unittest.TestCase):
    def setUp(self):
        s = importlib.util.spec_from_file_location("j8sol", ROOT / "tools/v9k/jy8/j8sol.py")
        self.m = importlib.util.module_from_spec(s)
        s.loader.exec_module(self.m)

    def test_the_code(self):
        t = code("msx/v9k/v9gate4.asm", "t4_16", r"^t4_e:")
        self.assertEqual(t[t.index("or a"):t.index("or a") + 2], ["or a", "jr nz,t4sx"])                # (out: map 2's rule has it)
        self.assertEqual(t[t.index("ld hl,g4_sol") - 1:], ["pop bc", "ld hl,g4_sol", "ld a,FAR36_BANK", "jr t4s9", "ld hl,S16_SOL",
                                                           "ld a,FAR24_BANK", "pop de", "ld e,d", "jp fx_far"])
        self.assertEqual([x for x in t if x.startswith("jr ")], ["jr nz,t4sx", "jr nc,t4sz", "jr c,t4sy", "jr t4s9"])
        c = code("msx/v9k/v9gate4.asm", "g4_sol", r"^g4_sob:")
        n = [k for k, x in enumerate(c) if x == "call g4_sob"]          # the bullets' lines off the count, and on it again, on every way out
        self.assertEqual([c[k - 1] for k in n], ["ld d,0FFh", "ld d,1"])
        self.assertFalse([x for x in c[n[0]:n[1]] if x.startswith(("ret", "jp"))])
        k = c.index("dec c")                                            # its lines less one: what they may have past 16; each takes its own off it
        self.assertEqual(c[k - 2:k + 1], ["ld b,a", "ld c,a", "dec c"])
        k = c.index("sub (hl)")
        self.assertEqual(c[k - 1:k + 8], ["ld a,16", "sub (hl)", "jr nc,g4so5", "add a,c", "jr nc,g4so6", "ld c,a", "inc l", "djnz g4so4", "scf"])
        self.assertEqual(c[-3:], ["ld hl,S16_SOL", "ld a,FAR24_BANK", "jp fx_far"])
        q = code("msx/v9k/v9pic4.asm", "q4_sol", r"jp T4_16")           # (nothing of it drawn: its state as it was)
        self.assertEqual(q[-4:], ["ld hl,nsat", "cp (hl)", "ret z", "jp T4_16"])

    def test_the_rule(self):
        r, crate = self.m.Rule(), ("crate", [100, 116, 100, 116])       # 32 lines, two sprites each

        def shown(n, others, bullets=()):
            count, bul = [0] * 212, [0] * 212
            for ln, k in others.items():
                count[ln] = k
            for ln in bullets:
                count[ln], bul[ln] = count[ln] + 1, 1
            return not r.picture(n, count, bul, [crate])
        self.assertTrue(shown(0, {ln: 14 for ln in range(212)}))                                      # 16 on every line
        self.assertTrue(shown(1, {ln: 15 for ln in range(100, 131)}))                                 # 31 lines of 17
        self.assertEqual(r.kept, [(1, 31)])
        self.assertTrue(shown(2, {ln: 14 for ln in range(212)}, range(100, 132)))                     # (a bullet gives way itself)
        self.assertFalse(shown(3, {ln: 15 for ln in range(100, 132)}))                                # a whole column missing: it goes
        self.assertEqual([shown(4 + i, {}) for i in range(12)], [False] * 11 + [True])
        self.assertFalse(shown(16, {ln: 17 for ln in range(100, 116)}))
        self.assertFalse(shown(17, {100: 15}))                                                        # (out: any line past 16 holds it out)
        self.assertEqual([shown(18 + i, {}) for i in range(12)], [False] * 11 + [True])
        self.assertFalse(shown(30, {ln: 17 for ln in range(100, 116)}))
        self.assertTrue(shown(41, {}))                                                                # off the window meanwhile
        self.assertTrue(self.m.Rule().picture(0, [0] * 100 + [16] * 16 + [0] * 96, [0] * 212, [("pickup", [100])]))      # its only column
        m2 = self.m.Rule(map2=True)
        self.assertTrue(m2.picture(0, [0] * 100 + [15] + [0] * 111, [0] * 212, [crate]))

    @pictures
    def test_the_symbol_takes_one_sprite_a_line(self):
        import collections
        import numpy as np
        t = (ROOT / "tools/v9k/jy3/jy3_sprites.py").read_text()
        d = {"np": np, "collections": collections}
        exec(t[t.index("\ndef shown("):t.index("\ndef build(")], d)                                   # noqa: S102
        box, ring = np.full((16, 16), 3, np.uint8), np.zeros((32, 32), np.uint8)
        ring[7:25, 8:24] = 7
        ring[8:24, 9:23] = 0

        def crate(ring):
            rec = []
            for ox, oy in ((1, -15), (1, 1), (-15, -15), (-15, 1)):
                q = ring[oy + 15:oy + 31, ox + 15:ox + 31]
                rec += [(q, 2, False, ox, oy), (box, 3, False, ox, oy)]
            return rec
        rec = crate(ring)
        new = d["overlay"](rec)
        self.assertEqual([p[1:] for p in new], [(2, False, -7, -15), (2, False, -7, 1), (3, False, 1, -15), (3, False, 1, 1), (3, False, -15, -15),
                                                (3, False, -15, 1)])
        self.assertEqual(d["shown"](new), d["shown"](rec))
        wide = crate(np.full((32, 32), 7, np.uint8))                    # an overlay wider than a sprite, or none: as they were
        self.assertIs(d["overlay"](wide), wide)
        plain = rec[1::2]
        self.assertIs(d["overlay"](plain), plain)


class Twins(unittest.TestCase):
    def test_two_dead_in_one_place_are_drawn_once(self):
        c = code("msx/v9k/v9r4.asm", "m4_vis", r"^m4v3:")
        self.assertEqual(c[:3], ["ld a,(ix+en_dead-en_on)", "or a", "jp z,X31_os_vis"])                   # the living are always drawn
        self.assertEqual([x for x in c if x.startswith("ld d,")], ["ld d,en_face-en_type+1", "ld d,en_f1e-en_pal+1"])
        self.assertEqual(c[-4:], ["pop de", "pop hl", "jr nz,m4v1", "ret"])
        # what a man's picture is made from lies in those two rows of his slot, nothing else does (msx/v9k/v9r.asm os_vis)
        s = code("msx/v9k/v9r.asm", "os_vis", r"^os3:")
        used = set(re.findall(r"\(ix\+(en_\w+)-en_on", " ".join(s)))
        ram = (ROOT / "msx/ram.inc").read_text()
        order = re.findall(r"^(en_\w+):\s+equ", ram[ram.index("\nen_on:"):], re.M)
        near = set(order[order.index("en_type"):order.index("en_face") + 1] + order[order.index("en_pal"):order.index("en_f1e") + 1])
        self.assertEqual(used - near, set())
        self.assertIn("call m4_vis", code("msx/v9k/v9r4.asm", "m4o2", r"^m4o3:"))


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
                if r.get("black") and int(pen) == 3:
                    continue
                k = [tuple(w[:2]) for w in r["writes"]].index((b, e))
                self.assertLessEqual(self.LATE + k, self.first[int(pen)], (s, pen))

    @pictures
    def test_the_slabs_through_the_pit_s_floor(self):
        sys.path[:0] = [str(ROOT / d) for d in ("tools/v9k/jy3", "tools/v9k/jy4", "tools/v9k")]
        import json

        import v9pic4
        f = ROOT / "build/v9k/game4/jy3low.json"
        if not f.exists():
            self.skipTest("no build")
        d, own = v9pic4.Data(), {}
        for place, bank, flash, ox, oy in d.rec(d.number(d.o["M4_SLAB"])):
            for p in d.cell(place).ravel().tolist():
                own[16 * (bank & 3) + p] = own.get(16 * (bank & 3) + p, 0) + (p > 0)
        own = {e: n for e, n in own.items() if n}
        dot = int(re.search(r"^SLAB_DOT = (\d+)", self.t, re.M)[1])
        self.assertEqual(own.pop(dot), 1)                               # one white pixel: its entry may go, the last of all
        self.assertEqual(sorted(own), eval(re.search(r"^PIT_SLAB = (\[.*?\])", self.t, re.M)[1], {}))   # noqa: S307
        w = [16 * b + e for b, e, _ in json.loads(f.read_text())["B"]["writes"]]
        self.assertFalse(set(own) & set(w))
        self.assertNotIn(dot, w[:-1])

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
