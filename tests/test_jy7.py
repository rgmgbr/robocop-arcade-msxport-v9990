"""Step jy7 (2026-12-18): the junk yard's boss's arena on the V9990 (msx/v9k/v9boss4.asm, FAR39) and the arrest's talk. What its code
takes for granted in other files is still so there, and its checkers notice a wrong picture.

- the sources: the vehicles' bytes (msx/boss4.asm's groups), the talk's bytes (msx/ram.inc), the cadence of the V9990's ROM;
- with a build tree (BUILD, else build/): the two pens of the talk in the runs that every blank writes; the dying vehicle's patterns
  inside layer B's free rows at every place it can die, in both frames of its tracks; its free patterns past the arena's own; the talk's glyphs inside the
  arms' boxes' rows and the text inside the box;
- the checkers: tools/v9k/jy7/j7cmp.py reports a pixel, j7frm.py a torn frame, a frame that is no picture and a picture left out;
  the talk's box stands where the arcade's does.
What reads pictures needs numpy (the shared venv's python: ~/.venvs/msxports/bin/python -I tests/test_jy7.py), else it is skipped."""
import importlib.util
import io
import os
import re
import struct
import sys
import tempfile
import unittest
import zlib
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = Path(os.environ.get("BUILD") or ROOT / "build") / "v9k"
G4 = BUILD / "game4"
BOSS = (ROOT / "msx/v9k/v9boss4.asm").read_text()
sys.path.insert(0, str(ROOT / "tools/v9k/jy7"))
pictures = unittest.skipUnless(importlib.util.find_spec("numpy"), "no numpy")


def equ(text, name):
    """An equate whose right side is a number."""
    m = re.search(rf"^{name}:?\s+equ\s+([0-9][0-9A-Fa-f]*)(h?)\s*(?:;|$)", text, re.M)
    return int(m[1], 16 if m[2] else 10)


class Sources(unittest.TestCase):
    def test_the_vehicles_bytes(self):
        rules = (ROOT / "msx/boss4.asm").read_text()
        for n in ("GON", "GX", "GTRK", "GFL", "AON", "AY", "C0", "CL_LEN", "CDX"):
            self.assertEqual(equ(BOSS, n), equ(rules, n), n)
        self.assertEqual(equ(rules, "G_LEN"), 48)
        self.assertIn("G1:        equ G0+48", BOSS)
        self.assertEqual((equ(BOSS, "M7_RX0"), equ(BOSS, "M7_RX1")), (2046, 1791))

    def test_the_talk_s_bytes(self):
        ram = (ROOT / "msx/ram.inc").read_text()
        for k, n in enumerate(("AR_LN", "AR_NC", "AR_CU"), 1):
            self.assertRegex(ram, rf"(?m)^{n}:\s+equ AR_BOX\+{k}\b")

    def test_the_cadence_of_the_fight(self):
        """up to 2 ticks a picture (jy7 had 4: with that day's costs 2 made the fight slower than the arcade's; since jy10's cuts the
        fight runs 29.8 ticks a second with 2, and shows more pictures), map 4's street the same (msx/far2.asm x_cad_set)"""
        self.assertIn("CAD ?= 4,8,4,3,2\n", (ROOT / "Makefile").read_text())

    def test_the_registers_in_whole_runs(self):
        """Every select of a V9990 register in the interrupt's code, and in what may be interrupted by a band's, is inside a DI."""
        code = [re.sub(r"\s+", " ", ln.split(";")[0]).strip() for ln in BOSS.split("\n")]
        code = [c for c in code if c]
        for i, c in enumerate(code):
            if c.endswith("out (V9_SEL),a"):
                back = code[max(0, i - 5):i + 1]
                if any(b.startswith("ld (m7_kr+4)") for b in code[max(0, i - 3):i]):
                    continue                                    # (m7p_rnd: the round's set-up, the interrupts off)
                self.assertTrue(any(b == "di" or b.endswith(" di") for b in back), (i, back))

    def test_his_shots_first_entry(self):
        """m7_shy counts it from the explosions' and HELP's: the picture's order, and HELP drawn by the tests that m7_hlp makes."""
        def code(text):
            return [c for c in (re.sub(r"\s+", " ", ln.split(";")[0]).strip() for ln in text.split("\n")) if c]
        pic = code((ROOT / "msx/v9k/v9r4.asm").read_text())
        i = pic.index("call m4_l4")
        self.assertEqual(pic[i:i + 6], ["call m4_l4", "call H4_L4", "call X31_obj_shots", "call H4_SH", "ld a,(nsat)", "ld (g_ebs),a"])
        mine = code(BOSS[BOSS.index("m7_hlp:") + 7:])
        n = mine.index("ld a,c")
        i = pic.index("ld a,(h_rec)")
        self.assertEqual(pic[i:i + n + 1], mine[:n] + ["ld hl,M4_HELP"])
        self.assertEqual(mine[n + 1], "add a,6")


@unittest.skipUnless((G4 / "v9k_scenes.inc").exists() and (G4 / "arena4an.bin").exists(), "no build tree with map 4's data")
class Data(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.k = (G4 / "v9k.inc").read_text() + (G4 / "v9k_scenes.inc").read_text()
        cls.e = (G4 / "v9k4e.inc").read_text()

    def test_the_talk_s_pens_in_the_blank_s_runs(self):
        w, k = equ(BOSS, "M7_TKW"), equ(BOSS, "M7_TKK")
        self.assertIn("ld de,35+3*(M7_TKK-1)", BOSS)       # (EQ1: into the scene's record, whose entries scn_apply copies from 35 on)
        self.assertIn("ld de,3*(M7_TKW-M7_TKK-1)", BOSS)
        self.assertEqual((equ(self.k, "SC_BLK_OFF"), equ(self.k, "SC_BLK_E0")), (3, 3))
        self.assertEqual(equ(self.k, "V9_SW_DIRD") - equ(self.k, "V9_SW_BLANK"), 44)
        self.assertEqual(equ(self.k, "SC_DIR0"), 1)
        self.assertTrue(3 <= w < 3 + equ(self.k, "SC_BLK_N") and 1 <= k < 1 + equ(self.k, "SC_DIRN"))

    def names(self, at, n):
        return struct.unpack_from(f"<{n}H", (G4 / "arena4an.bin").read_bytes(), at)

    def test_the_dying_vehicle_s_patterns_have_room(self):
        """m7_row's way, for every place of the picture on the window: never past layer B's eight free rows (lines 352-415)."""
        raw = (G4 / "arena4an.bin").read_bytes()
        first, rest, strip = equ(self.e, "M4A_FIRST"), equ(self.e, "M4A_REST"), equ(self.e, "M4A_STRIP")
        rows = [equ(self.e, "M4A_ROWS0"), equ(self.e, "M4A_ROWS1")]
        most = 0
        for face in (0, 1):
            for fr in (0, 1):
                span = []
                for r in range(18):
                    body = self.names(rest + 360 * (2 * face + fr) + 20 * r, 10)
                    arm = self.names(rows[face] + 16 * raw[strip + 667 * (2 * face + fr) + 23 * 27 + 5 + r], 8)
                    at = [i for i, n in enumerate(arm + body if face == 0 else body + arm) if n != first]
                    self.assertTrue(at)
                    span.append((at[0], at[-1]))
                for x in range(-144, 256):
                    p = q = 0
                    for a, b in span:
                        c0, c1 = max(0, a + (x >> 3)), min(31, b + (x >> 3) + (x & 7 != 0))
                        if c1 < c0:
                            continue
                        if p + c1 - c0 + 1 > 32:
                            p, q = 0, q + 1
                        p += c1 - c0 + 1
                    most = max(most, q + 1)
        self.assertLessEqual(352 + 8 * most, 416)
        self.assertEqual(equ(BOSS, "M7_CPN"), 352 // 8 * 32)
        self.assertEqual(equ((G4 / "v9p4.inc").read_text(), "V4_ARB_N"), (352 - 288) * 128)

    @pictures
    def test_the_flash_s_room(self):
        """The sprites m7_flr counts on each line for the arm, a claw and a claw in one column are the table's."""
        sys.path.insert(0, str(ROOT / "tools/v9k/jy3"))
        import v9pic4
        d = v9pic4.Data(G4)

        def lines(name, k, y):
            out = {}
            for *_, oy in d.rec(d.number(d.o[name] + k)):
                for n in range(16):
                    out[y + oy + n] = out.get(y + oy + n, 0) + 1
            return out
        code = re.sub(r";.*", "", BOSS[BOSS.index("m7_flr:"):BOSS.index("m7fr5:")])
        code = re.sub(r"\s+", " ", code)
        for want in ("ld hl,(15+M7_FTR)*257", "ld c,17+M7_FTR", "sub (M7_CY+95) & 0FFh", "ld bc,80*256+16", "ld bc,4*256 ld c,h", "ld b,12 ld c,l", "ld a,80+16", "ld b,20"):
            self.assertIn(want, code)
        for face in (0, 1):
            for one in (0, 1, 2, 3):                            # which claws stand in one column (bits), both on
                have = dict(lines("M4_ARM", face, 0))
                for w in (0, 1):
                    for y, c in lines("M4_CLAWF" if one >> w & 1 else "M4_CLAW", 2 * face + w, 16).items():
                        have[y] = have.get(y, 0) + c
                n = bin(one).count("1")
                room = {y: 16 for y in range(-95, -15)}
                room.update({y: 15 - 2 * (2 - n) for y in range(-15, -11)})
                room.update({y: 15 - 2 * 2 + n for y in range(-11, 1)})
                room.update({y: 17 - 2 for y in range(1, 21)})
                for y in range(-100, 40):
                    self.assertLessEqual(have.get(y, 0), 17 - room.get(y, 17), (face, one, y))
                    if y < 17 and y in room:
                        self.assertEqual(have.get(y, 0), 17 - room[y], (face, one, y))

    @pictures
    def test_the_balloon_s_cells(self):
        """HELP is six sprites, all on the window where the hostage stands (2016 of the world, the arena's camera at 1792)."""
        sys.path.insert(0, str(ROOT / "tools/v9k/jy3"))
        import v9pic4
        d = v9pic4.Data(G4)
        cells = [(2016 - 1792 + w[3], 607 - 420 + w[4]) for w in d.rec(d.number(d.o["M4_HELP"]))]
        self.assertEqual(len(cells), 6)
        self.assertTrue(all(0 <= x <= 240 and 0 <= y <= 196 for x, y in cells), cells)

    @pictures
    def test_the_talk_fits(self):
        import j7cmp
        g, lines, xs = j7cmp.talk()
        self.assertLessEqual(len(g), 40)
        self.assertFalse(g[0].any())                            # (glyph 0: the empty one)
        for ln, x in zip(lines, xs):
            self.assertTrue(16 <= x and x + 8 * (len(ln) + 1) <= 240 and x % 8 == 0)
            self.assertTrue(max(ln) < len(g))
        self.assertEqual((equ(self.e, "M4A_BOX0X"), equ(self.e, "M4A_BOX0Y")), (192, 0))


def vram(pens, sprite=None):
    """A V9990's memory in P1: layer A's name table rows 0-26 showing patterns whose pens are given (a 8 x 8 cell's pen by its name),
    the table's sprites all hidden but for one 16 x 16 block (x, y, pen)."""
    v = bytearray(0x80000)
    for n in range(16):                                         # pattern n: all of pen n
        for y in range(8):
            v[128 * y + 4 * n:128 * y + 4 * n + 4] = bytes([17 * n]) * 4
    for r in range(64):
        for c in range(64):
            struct.pack_into("<H", v, 0x7C000 + 128 * r + 2 * c, pens(r, c))
    for i in range(125):
        struct.pack_into("<BBBB", v, 0x3FE00 + 4 * i, 0xE0, 0, 0, 0x10)
    if sprite:
        x, y, pen = sprite
        struct.pack_into("<BBBB", v, 0x3FE00, y - 1 & 255, 0, x & 255, x >> 8 & 3)
        for k in range(16):
            v[0x10000 + 128 * k:0x10000 + 128 * k + 8] = bytes([17 * pen]) * 8
    return bytes(v)


REGS = bytearray(64)
REGS[25] = 4                                                    # the sprites' patterns at 10000h
PAL = bytes(range(256))


def write_burst(path, frames):
    """frames: (the memory at the first line, at the last one)."""
    last = None
    with open(path, "wb") as f:
        def put(k, line, d):
            f.write(struct.pack("<cdii", k, 0.0, line, len(d)) + d)
        for a, b in frames:
            put(b"R", 0, bytes(REGS) + PAL)
            for line, v in ((0, a), (211, b)):
                put(b"V", line, b"" if v is last else zlib.compress(v, 1))
                last = v


@pictures
class Frames(unittest.TestCase):
    def run_frm(self, frames, pics):
        import j7frm
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            write_burst(t / "b.jyb", frames)
            for i, v in enumerate(pics):
                (t / f"p{i:05d}.v9vram").write_bytes(v)
                (t / f"p{i:05d}.v9regs").write_text(" ".join(map(str, REGS)))
            out = io.StringIO()
            with redirect_stdout(out):
                r = j7frm.main(["j7frm", str(t), "b"])
            return r, out.getvalue()

    def setUp(self):
        self.p = [vram(lambda r, c, k=k: (r + c + k) % 16, (40 + k, 60, 5)) for k in range(4)]

    def test_frames_that_are_the_pictures(self):
        a, b, c, _ = self.p
        r, out = self.run_frm([(a, a), (a, a), (b, b), (c, c), (c, c)], [a, b, c])
        self.assertEqual(r, 0, out)
        self.assertIn("5 frames, 3 pictures", out)

    def test_a_frame_that_changes_under_the_beam(self):
        a, b, _, _ = self.p
        self.assertEqual(self.run_frm([(a, a), (a, b), (b, b)], [a, b])[0], 1)

    def test_a_frame_that_is_no_picture(self):
        a, b, _, d = self.p
        r, out = self.run_frm([(a, a), (d, d), (b, b)], [a, b])
        self.assertEqual(r, 1)
        self.assertIn("left out (-) [1]", out)

    def test_a_picture_left_out(self):
        a, b, c, _ = self.p
        r, out = self.run_frm([(a, a), (c, c)], [a, b, c])
        self.assertEqual(r, 1)
        self.assertIn("[-2]", out)


@pictures
class Compare(unittest.TestCase):
    STATE = """pic 1
time 1.0
cam 1792 420
nsat 1
hud 0
flow 0 hold 0
ar 1
ph 2
t 200
st 0
arst 0
npic 1
tk 0
g0 1 0 246 7 {z}
g1 0 0 0 0 {z}
m7_mv 0
m7_md0 1
m7_md1 0
m7_fd 0 0
m7_w 0 27 128 128
xs {x}
lines {l}
ar_blk {a}
o END
"""

    def run_cmp(self, v, want):
        import j7cmp
        z = " ".join(["0"] * 44)
        st = self.STATE.format(z=z, x=" ".join(["0"] * 32), l=" ".join(["0"] * 212), a=" ".join(["0"] * 45))

        class Fake:
            o = {f"M4_{k}": 100 * i for i, k in enumerate(("VEH", "RIDER", "ARM", "CLAW", "CLAWF", "TIP", "VCOV", "EXPL"), 1)}

            def draw(self, state, hud=False):
                return type("P", (), {"ent": want.reshape(-1).tolist(), "who": [0] * want.size})()
        keep = j7cmp.P.Data
        try:
            j7cmp.P.Data = Fake
            with tempfile.TemporaryDirectory() as t:
                t = Path(t)
                (t / "p00000.v9vram").write_bytes(v)
                (t / "p00000.v9regs").write_text(" ".join(map(str, REGS)))
                (t / "p00000.v9pal").write_text(" ".join(["0"] * 256))
                (t / "p00000.j7").write_text(st)
                out = io.StringIO()
                with redirect_stdout(out):
                    r = j7cmp.main(["j7cmp", str(t)])
                return r, out.getvalue()
        finally:
            j7cmp.P.Data = keep

    def test_a_pixel(self):
        import numpy as np
        v = vram(lambda r, c: (r + c) % 16, (40, 60, 5))
        y, x = np.mgrid[0:212, 0:256]
        want = ((y >> 3) + (x >> 3)) % 16
        want[60:76, 40:56] = 5
        self.assertEqual(self.run_cmp(v, want)[0], 0)
        want[100, 100] ^= 1
        r, out = self.run_cmp(v, want)
        self.assertEqual(r, 1)
        self.assertIn("1 px, x 100-100 y 100-100", out)


if __name__ == "__main__":
    unittest.main()
