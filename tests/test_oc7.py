"""Step oc7 (2026-12-23): on round 8's upper floors the HUD's bottom group, POWER and its bar, is names of the V9990's layer A, not sprites (msx/v9k/v9hud8.asm), so that five more of a line's 16
sprites are the crowd's. Every check here is also given a wrong input, and must refuse it.

- the rule's two heights of the camera are the same in the ROM, in the model of the pictures and in the tool that counts the lines; between them no beam and no spike has a dot on the window, whatever
  stands, and the pen of a window that moves meanwhile is black on every line;
- played in the small machine: up and down on lift 3 about the camera's 648, his energy another in every tick, POWER goes from hand to hand and every dot of every frame is the model's, no entry of the
  HUD's is shown twice or lost; the same as he dies on 4F and comes back, windows and all;
- in the tick that makes the two big robots everybody left alive on 4F to 6F is on the gate's list again;
- the round's first picture has 2F's beams whatever the memory held at the power-on.
(What the gate counts: tests/test_oc4.py.)"""
import importlib.util
import os
import shutil
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools/v9k/sim"), str(ROOT / "tools/v9k/om2"), str(ROOT / "tools/v9k/oc2"), str(ROOT / "tools/v9k/oc2b"), str(ROOT / "tools/v9k/oc4"), str(ROOT / "tools/v9k/oc7")]
from test_eq1w import labels, newest  # noqa: E402

PRE = newest()
L53 = labels(PRE + ".far53.labels") if PRE and Path(PRE + ".far53.labels").exists() else {}
if "m8_pwc" not in L53:
    PRE = None                                                              # (a build from before this step)
R8 = ROOT / "build/v9k/r8"
SIM = (shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")) and importlib.util.find_spec("numpy") and (R8 / "v9h.bin").exists()


def patch(label, old, new, near=60):
    """[(place in the ROM, byte)]: the bytes OLD behind FAR53's LABEL put to NEW"""
    rom, at = Path(PRE + ".rom").read_bytes(), L53["FAR53_BANK"] * 8192 + L53[label] - 0xA000
    k = rom.index(old, at, at + near)
    assert len(old) == len(new)
    return [(k + i, v) for i, v in enumerate(new)]


@unittest.skipUnless(PRE and SIM, "no build with this step, no C compiler or no numpy")
class Rule(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import r8pix
        cls.pix, cls.pic = r8pix, r8pix.v9pic8
        cls.d = cls.pic.Data()
        cls.fixed = [q for q in r8pix.fixed_records(ROOT / "build/rom") if q[0] in r8pix.GRID]

    def state(self, cy, cx=256, fight=False, objs=(), grid=(), blink=0):
        return {"cam": [cx, cy], "objs": [list(q) for q in objs], "behind": [False] * len(objs), "grid": list(grid), "fight": fight and cy < 512, "robots": [], "blink": blink, "text": (), "red": False}

    def test_one_rule(self):
        import r8rows
        self.assertEqual((L53["M8_PW0"], L53["M8_PW1"]), self.pic.POWER)
        self.assertEqual(tuple(r8rows.POWER), self.pic.POWER)
        self.assertEqual([r8rows.bottom(c, f) for f in (False, True) for c in (256, 280, 281, 648, 649, 1008)], [5, 5, 0, 0, 5, 5, 7, 7, 7, 7, 12, 12])

    def beams(self, heights):
        """the heights of the camera at which a beam or a spike, in any picture of its own, has a dot on the window while the layer is POWER's (who is off the window has been wiped: tools/v9k/oc2b/r8pix.py
        grid)"""
        out = []
        for cy in heights:
            for f in range(1, 6):
                grid = [[self.pix.GRID[t], x, y, f] for t, x, y in self.fixed if -(112 if t == 0x18 else 80) < y - cy - 36 - (111 if t == 0x18 else 79) < 212]
                for cx in (256, 384, 512):
                    try:
                        self.d.layers(self.state(cy, cx, grid=grid))
                    except AssertionError:
                        out.append(cy)
        return sorted(set(out))

    def test_the_layer_has_nothing_else_to_show(self):
        lo, hi = self.pic.POWER
        self.assertEqual(len(self.fixed), 12)
        self.assertEqual(self.beams([*range(lo, hi, 23), *range(hi - 8, hi + 1)]), [])
        self.pic.POWER = (lo, hi + 40)
        try:
            self.assertEqual(self.beams(range(hi - 3, hi + 5)), [hi + 1, hi + 2, hi + 3, hi + 4])            # (3F's beams from the next line on)
        finally:
            self.pic.POWER = (lo, hi)

    def black(self, entry, cy, fight):
        import numpy as np
        m = self.d.draw(self.state(cy, fight=fight))
        return bool((np.asarray(m.banks)[:, entry] == 0).all())

    def test_the_pen_of_a_window_is_black(self):
        at = 16 * L53["M8_PWB"] + L53["M8_PENP"]
        for cy, fight in ((281, 0), (384, 0), (512, 0), (640, 0), (648, 0), (512, 1), (640, 1)):
            self.assertTrue(self.black(at, cy, fight), (cy, fight))
        self.assertFalse(self.black(at + 1, 512, 0))


@unittest.skipUnless(PRE and SIM, "no build with this step, no C compiler or no numpy")
class Pictures(unittest.TestCase):
    """tools/v9k/oc7/r8pow.py's courses against the model"""

    def course(self, mode, wrong=(), long=0.2, **k):
        import r8pow
        c = r8pow.run(PRE, mode, wrong, long, a=900, **k)                    # (the way up to lift 3 is tests/test_oc2b.py's)
        off, turns = r8pow.told(c)
        return c, off, turns

    def test_from_hand_to_hand(self):
        c, off, turns = self.course("edge34", long=0.35)
        self.assertEqual((off, dict(c.err), c.lg.notes), ([], {}, ""))
        self.assertGreater(turns, 5)
        self.assertGreater(min(c.seen["POWER in layer A"], c.seen["POWER in sprites"]), 40)
        self.assertLess(turns, len(c.res) / 4)

    def test_the_faults_are_told(self):
        """the layer's bank left as it was; the entries left on the window; the rule's upper height 8 lines too far; the names of a pair's other cells; the search ended at the first entry that is not
        POWER's (behind them stands what the top group has added: the course's score is another every third tick)"""
        at, end = L53["m8_vp"], L53["m8q4"] - L53["m8q1"] - 12
        for label, old, new, what in (("m8p2", bytes((0x32, at & 255, at >> 8)), bytes(3), None),
                                      ("m8q1", b"\x36\xE0", bytes(2), "the HUD's entries"),
                                      ("m8_pwc", b"\x11\x90\xFE", b"\x11\x88\xFE", "who shows POWER"),
                                      ("m8q1", b"\x78\xE6\x0F", b"\x78\xE6\x0D", None),
                                      ("m8q1", b"\xFE\xC3\x20\xF4", bytes((0xFE, 0xC3, 0x20, end)), "the HUD's entries")):
            c, off, _ = self.course("edge34", patch(label, old, new), 0.1)
            self.assertTrue(what in c.err if what else off, (label, new, dict(c.err), len(off)))

    def test_a_death_with_power_in_the_layer(self):
        c, off, _ = self.course("die4")
        self.assertEqual((off, dict(c.err), c.lg.notes), ([], {}, ""))
        self.assertGreater(len(c.nwin), 60)                                  # (frames of the closing and the opening window)
        self.assertGreater(c.seen["POWER in layer A"], 60)
        c, off, _ = self.course("die4", patch("m8_pwc", b"\x01\x44\x01", b"\x01\x55\x01"))               # (the next entry for the pen: a colour)
        self.assertTrue(off)


@unittest.skipUnless(PRE and SIM, "no build with this step, no C compiler or no numpy")
class Again(unittest.TestCase):
    """who is alive on 4F to 6F in the tick that makes the big robots"""
    MEN = ((0x1C, 879, 0, 44), (0x1C, 751, 0, 57), (0x1C, 623, 0, 73), (0x01, 879, 0, 58), (0x1C, 700, 0, 57),                              # (type, y, dead, the record he waits by)
           (0x01, 751, 0, None), (0x1C, 1007, 0, None), (0x1C, 879, 1, None), (0x2B, 879, 0, None), (0x1C, 495, 0, None), (0x1C, 1135, 0, None))

    @classmethod
    def setUpClass(cls):
        import machine
        import r8pilot
        b = machine.Build(PRE)
        cls.g = g = b.g
        m = machine.Machine(b, 0)
        m.run(until=8.0)
        machine.enter(m, 8)
        cls.m = []
        m.stop_at(L53["m8_bck"], g["FAR53_BANK"], lambda q: cls.m.append(q.clone()) if not cls.m else False)
        cls.course = r8pilot.Course8(m, "quiet", hold=120)
        cls.course.play(limit=9000)
        cls.slots = [g["sl_blk"] + g["SL_LEN"]] + [g[a] + i * g["SL_LEN"] for a, n in (("XS7_A", "XS_N2"), ("XS_BB", "XS_N2B"), ("XS7_B", "XS_N7")) for i in range(g[n])]

    def after(self, first=0, waiting=0, wrong=()):
        """the men put into the slots from the slot FIRST on, WAITING entries on the list: (who is still in, the list's new entries), in the next tick"""
        m, g = self.m[0].clone(), self.g
        m.br = {}
        o = {n: g["en_" + n] - g["en_on"] for n in ("type", "x", "y", "dead")}
        for a in self.slots:
            m.poke(a, 0)
        at = [self.slots[(first + i) % len(self.slots)] for i in range(len(self.MEN))]
        for a, (typ, y, dead, _) in zip(at, self.MEN):
            m.poke(a, 1)
            m.poke(a + o["type"], typ)
            m.poke(a + o["x"], 500 & 255, 500 >> 8)
            m.poke(a + o["y"], y & 255, y >> 8)
            m.poke(a + o["dead"], dead)
        m.poke("W7_N", waiting)
        for k, v in wrong:
            m.poke(k, v)
        m.stop_at(self.back)
        self.assertIsNotNone(m.run(0.1))
        n, L, M = m.peek("W7_N"), g["W5_L"], g["W5_M"]
        return [q for q, a in zip(self.MEN, at) if m.peek(a)], [(m.peek(L + i), m.peek(L + M + i)) for i in range(waiting, n)]

    @property
    def back(self):
        """the instruction behind the call (msx/v9k/v9boss8.asm)"""
        rom, at = Path(PRE + ".rom").read_bytes(), L53["FAR53_BANK"] * 8192
        k = [i for i in range(at, at + 8190) if rom[i:i + 3] == bytes((0xCD, L53["m8_bck"] & 255, L53["m8_bck"] >> 8))]
        self.assertEqual(len(k), 1)
        return k[0] - at + 0xA003

    def test_they_wait_outside_again(self):
        self.assertEqual(len(self.m), 1, self.course.log[-1])
        right = {44: 128, 57: 0, 73: 128, 58: 128}                           # (from the side across from the lift that brings him down there)
        want = sorted((q[3] + right[q[3]], 1) for q in self.MEN if q[3])
        for first in (0, 5, 11, 17):
            still, new = self.after(first)
            self.assertEqual(still, [q for q in self.MEN if q[3] is None], first)
            self.assertEqual(sorted(new), want, first)
        (k, v), = patch("m8_bct", bytes((73 + 128,)), bytes((73,)), 1)       # (a wrong record: 6F's from the other side)
        buf = self.m[0].b.buf
        buf[k] = v
        try:
            self.assertNotEqual(sorted(self.after()[1]), want)
        finally:
            buf[k] = 73 + 128
        still, new = self.after(waiting=self.g["W5_M"] - 2)                  # (the list has 24 places: who finds none stays where he is)
        self.assertEqual((len(still), len(new)), (len(self.MEN) - 2, 2))
        self.assertEqual(self.after(wrong=(("W7_OFF", 1),)), (list(self.MEN), []))                          # (the checks against MAME, without the gate)

    def test_page_0_is_the_rules_there(self):
        """one run of the crowd's slots, XS_BB, stands in page 0, so it must be the rules' page that m8_bck finds there, not the picture's (tools/v9k/nf4/p0list.py WHY)"""
        import ctypes
        import numpy as np
        import r7pix
        m = self.m[0]
        self.assertLess(L53["XS_BB"] + self.g["XS_N2B"] * self.g["SL_LEN"], 0x4000)
        ram = np.ctypeslib.as_array(ctypes.cast(m.L.m_ptr(m.m, 9), ctypes.POINTER(ctypes.c_uint8)), (256 * 1024,))
        there = bytes(m.peek(a) for a in range(0x4000))
        self.assertEqual([k for k in range(16) if bytes(ram[k * 16384:(k + 1) * 16384]) == there], [r7pix.RULES])

    def test_the_records_are_theirs(self):
        """the four records are of that kind and floor in the arcade's list, and what is told of a wrong one"""
        g, rom = self.g, Path(PRE + ".rom").read_bytes()
        m = self.m[0]
        at = m.peek("st_sbank") * 8192
        for typ, y, _, k in self.MEN:
            if k and y != 700:
                q = rom[at + 17 * k:at + 17 * k + 17]
                self.assertEqual((q[0], q[8] | q[9] << 8), (typ, y), k)
        self.assertGreater(m.peek("st_sn"), 73)
        self.assertIn("W5_M", g)


@unittest.skipUnless(PRE and SIM, "no build with this step, no C compiler or no numpy")
class First(unittest.TestCase):
    """the round's first picture, which stands behind PLAYER 1 READY? and for half a second after it"""

    def beams(self, noise, wrong=()):
        """the beams and the spikes that layer A has as the second picture is begun, by m8_grp"""
        import machine
        b = machine.Build(PRE)
        for at, v in wrong:
            b.buf[at] = v
        m, calls = machine.Machine(b, 0, 62, noise), []
        m.run(until=8.0)
        machine.enter(m, 8)
        m.stop_at(L53["m8_gr"], b.g["FAR53_BANK"], lambda q: calls.append(1) or len(calls) == 2)
        self.assertIsNotNone(m.run(20.0))
        return tuple(m.peek(L53["m8_gf"] + i) for i in range(12))

    def test_whatever_the_memory_held(self):
        want = self.beams(0)
        self.assertEqual(want[3:6], (1, 1, 1))
        self.assertEqual({self.beams(n) for n in (19, 2019, 5)}, {want})
        wrong = patch("m8_pic", bytes((0x20, 0x01, 0xAF)), bytes((0x18, 0x01, 0xAF)))                        # (the count of the last picture's sprites taken as it stands)
        self.assertGreater(len({self.beams(n, wrong) for n in (19, 2019, 5)}), 1)


if __name__ == "__main__":
    unittest.main()
