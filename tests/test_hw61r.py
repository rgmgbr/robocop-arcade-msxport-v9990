"""hw61r (2026-12-22): the rifle that the sniper drops in rounds 4 and 5 flies up, falls, bounces twice and comes to lie, as the arcade's does ($1BE20, called by
task_18 for a solid of type 5 while its flag bit 2 is set). Test ROM 60's stayed 32 px over the floor.

The port's own code runs here (msx/far10.asm x_drop10 and x_rfly, msx/solids.asm x_sd_tick of the two rounds' banks) against:
- MAME, 70 ticks of a rifle over a flat floor (round 5, dropped at (706, 751 - 32); the same heights in five falls of five walks, 1,287 ticks);
- arcade(), $1BE20 by hand, which gives those 1,287 ticks to the last bit: over other floors, the stairs' cells (no bit 7), a crate's box;
- the arcade's order in a tick: it moves, then he takes it (all the while), then its time and its ITEM label begin (only once it lies)."""
import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools/v9k/nf0")]
import z80mini  # noqa: E402
from test_eq1w import labels, newest  # noqa: E402

# MAME: the heights in the drop's own tick (it is made at 719) and after it
MAME = [716, 714, 712, 709, 707, 705, 704, 702, 700, 698, 697, 695, 694, 692, 691, 690, 689, 687, 686, 685, 684, 683, 682, 683, 684, 686, 687, 689, 691, 693, 696, 698, 702,
        705, 709, 713, 718, 724, 730, 737, 745, 744, 742, 741, 740, 739, 737, 736, 735, 734, 733, 732, 733, 734, 736, 737, 739, 741, 743, 746, 745, 743, 742, 741, 740, 739,
        740, 742, 743, 744]
SPEEDS = (0x0280, 0x0190, 0x0140)                               # $1BEC6


def arcade(y, ground, ticks):
    """$1BE20: [(its height, it lies)] of so many ticks; ground(y): the probe $1C32 at its x"""
    y, v, up, begun, n, out = y << 16, 0, False, False, 0, []
    for _ in range(ticks):
        if n < 3:
            if not begun:
                v, up, begun = SPEEDS[n], True, True
            d = v * (0xF6 if up else 0x120)
            y, v = (y - d if up else y + d), d >> 8
            if not d >> 16:
                up = False
            if not up and ground((y >> 16) + 8):
                n, begun = n + 1, False
                if n == 3:
                    y &= ~0x7FFFF
        out.append((y >> 16, n == 3))
    return out


class Mem:
    """the 64 KB with the far banks at A000h, switched as the ROM's mapper does"""
    def __init__(self, p, lab):
        self.b, self.lab, self.banks = bytearray(65536), lab, {}
        code = Path(p + ".code.bin").read_bytes()
        self.b[0x4000:0x4000 + len(code)] = code
        for n in (6, 10, 40, 44):
            self.banks[lab[f"FAR{n}_BANK"]] = Path(p + f".far{n}.bin").read_bytes().ljust(8192, b"\xff")

    def bank(self, n):
        self.b[self.lab["sh_a"]] = self.lab[f"FAR{n}_BANK"]
        self.wr(self.lab["BANK_A000"], self.lab[f"FAR{n}_BANK"])

    def rd(self, a):
        return self.b[a & 0xFFFF]

    def wr(self, a, v):
        a &= 0xFFFF
        if a == self.lab["BANK_A000"]:
            self.b[0xA000:0xC000] = self.banks[v]
        elif not 0x4000 <= a < 0xC000:                          # (the ROM)
            self.b[a] = v

    def w(self, a):
        return self.rd(a) | self.rd(a + 1) << 8

    def ww(self, a, v):
        self.wr(a, v & 255)
        self.wr(a + 1, v >> 8 & 255)


class Port:
    """rounds 4 and 5 as x_drop10, x_rfly and x_sd_tick see them; ground(x, y): the ground cell's class there (0 none), box(x, y): a solid's ground box"""
    def __init__(self, t, round_map=3, ground=lambda x, y: 0x81 if y >= 752 else 0, box=lambda x, y: False, own=2):
        self.t, lab = t, t.lab
        self.m = m = Mem(t.p, lab)
        self.type = {3: 44, 4: 40}[round_map]
        m.wr(lab["st_map"], round_map)
        m.wr(lab["st_cols"], 96)
        m.wr(lab["st_rows"], 64)
        self.obj, self.st, self.sh = lab["PAL_RAM"] + lab["SDR_OBJ"], lab["H_BLK"] + lab["SDO_ST"], lab["H_BLK"] + lab["SDO_SH"]
        self.pt, self.mk = lab["H_BLK"] + lab["SDO_PT"], lab["H_BLK"] + lab["SDO_MK"]
        for k in range(own):                                    # the map's own: crates far from here, nothing of them may change
            for i, v in enumerate((8, 0, 0xFF, 16, 16, 0x00, 0x01, 0x20, 0x01, 0, 0, 1, 0, 0, 0, 0)):
                m.wr(self.obj + 16 * k + i, v)
            m.wr(self.st + k, 1)
            m.wr(self.sh + k, 1)
        m.wr(lab["cr_jk"] + 1, own)
        self.own = bytes(m.b[self.obj:self.obj + 16 * own])
        self.cpu = z80mini.Z80(m)
        self.cpu.sp = 0xF000
        self.log = []

        def word(c):                                            # map_word: A = a row, BC = a column x 2: DE = the cell's word
            g = ground(c.pair("BC") * 8 + 256, c.r["A"] * 16 + 256)
            c.setp("DE", (g & 0x80 | (g & 0x3F) << 1) << 8)

        def sd_in(c):
            c.zf = int(box(c.pair("HL"), c.pair("DE")))
        self.cpu.traps = {lab["map_word"]: word, lab["sd_in"]: sd_in, lab["sfx"]: lambda c: self.log.append(("sfx", c.r["A"]))}

    def drop(self, x, feet):
        """the sniper shot there: x_drop10"""
        lab, m = self.t.lab, self.m
        m.ww(lab["en_x"], x)
        m.ww(lab["en_y"], feet)
        m.wr(lab["en_svx"], 0)
        m.bank(10)
        self.cpu.call(self.t.far10["x_drop10"])
        return m.rd(lab["cr_jk"] + 1) - 1

    def fly(self):
        self.m.bank(10)
        self.cpu.call(self.t.far10["x_rfly"])

    def tick(self):
        """x_sd_tick of the round's own bank, without what is not of the solids"""
        lab, c = self.t.far[self.type], self.cpu
        fixed = dict(c.traps)

        def far(c):                                             # fx_far (the scenery's, the presses' and the fighters' ticks are not looked at)
            if (c.r["A"], c.pair("HL")) != (lab["FAR10_BANK"], self.t.far10["x_rfly"]):
                return
            mine, at, sp = c.traps, c.pc, c.sp
            self.m.bank(10)
            c.traps = fixed                                     # (the type bank's places are FAR10's code meanwhile)
            c.call(c.pair("HL"), stop=0xFFFE)
            c.traps, c.pc, c.sp = mine, at, sp
            self.m.bank(self.type)
        c.traps = {**fixed, lab["fx_far"]: far, lab["df_fly"]: lambda c: None, lab["df_want"]: lambda c: None}
        self.m.wr(lab["cr_tk"], self.m.rd(lab["cr_tk"]) + 1)
        self.m.bank(self.type)
        c.call(lab["x_sd_tick"])
        c.traps = fixed

    def rifle(self, k):
        """(x, y, state, its time)"""
        a = self.obj + 16 * k
        return self.m.w(a + self.t.lab["SO_X"]), self.m.w(a + self.t.lab["SO_Y"]), self.m.rd(self.st + k), self.m.w(self.pt + 2 * k)


class Rifle(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = newest()
        if not cls.p:
            raise unittest.SkipTest("no build with its label files")
        cls.lab = labels(cls.p + ".labels")
        cls.far10 = labels(cls.p + ".far10.labels")
        cls.far = {n: labels(cls.p + f".far{n}.labels") for n in (6, 40, 44)}

    def setUp(self):
        self.assertIn("x_rfly", self.far10, "the sniper's rifle hangs in the air (test ROM 60's, or older)")

    def heights(self, port, k, n):
        out = []
        for _ in range(n):
            port.fly()
            out.append(port.rifle(k)[1])
        return out

    def test_mame(self):
        self.assertEqual([y for y, _ in arcade(719, lambda y: y >= 752, 70)], MAME)
        self.assertEqual([lies for _, lies in arcade(719, lambda y: y >= 752, 70)].index(True), 69)
        for r in (3, 4):
            port = Port(self, r)
            k = port.drop(706, 751)
            self.assertEqual(port.rifle(k), (706, 719, 1, 0))
            self.assertEqual(self.heights(port, k, 70), MAME)
            self.assertEqual(self.heights(port, k, 200), [744] * 200)
            self.assertEqual(port.rifle(k), (706, 744, 1, 0))
            self.assertEqual(port.log, [])                      # no sound
            self.assertEqual(bytes(port.m.b[port.obj:port.obj + 32]), port.own)

    def test_floors(self):
        """every kind of cell and a solid's box, higher than his feet and lower (an edge), at any place in a cell"""
        n = 0
        for kind in (0x81, 0x82, 0x8C, 0x10, 0x11, 0x12, "box"):
            for top in range(640, 1008, 16 if kind == 0x81 else 80):
                feet = 751
                if top < feet - 32:
                    top += 8 if kind == "box" else 0
                solid = lambda x, y, top=top: y >= top          # noqa: E731
                want = arcade(feet - 32, lambda y: solid(0, y), 160)
                port = (Port(self, box=solid, ground=lambda x, y: 0) if kind == "box" else Port(self, ground=lambda x, y: kind if solid(x, y) else 0))
                k = port.drop(700 + n % 16, feet)
                self.assertEqual(self.heights(port, k, 160), [y for y, _ in want], (kind, top))
                n += 1
        self.assertGreater(n, 40)

    def test_taken_in_the_air(self):
        """he stands under it: his body (4 x 26 round his y - 26) meets its box (24 x 8) from a height on: in that very tick, and not before"""
        lab = self.far[44]
        for off in (0, 27, -27, 28, -28):
            port = Port(self)
            k = port.drop(706, 751)
            port.m.ww(lab["rx"], 706 + off)
            port.m.ww(lab["ry"], 799)                           # (48 px lower: a step under the floor's edge)
            port.m.wr(lab["r_state"], 0)
            port.m.wr(lab["r_dir"], 0)
            got = None
            for i in range(1, 80):
                port.tick()
                if not port.rifle(k)[2]:
                    got = i
                    break
            hit = [i + 1 for i, y in enumerate(MAME) if abs(y - (799 - 26)) < 26 + 8]
            self.assertEqual(got, hit[0] if abs(off) < 28 else None, off)
            if got:
                self.assertEqual((port.m.rd(lab["wp_kind"]), port.m.rd(lab["wp_ammo"])), (3, 0x15))
                self.assertIn(("sfx", 0x0D), port.log)
                y = port.rifle(k)[1]
                self.assertEqual(y, MAME[got - 1])
                port.tick()
                self.assertEqual(port.rifle(k)[1], y)           # (nothing moves what is taken)

    def test_time_and_label(self):
        """near it from the drop on: neither its 320 ticks nor its ITEM label begin before it lies; they do in the tick of its last landing"""
        lab = self.far[44]
        port = Port(self)
        k = port.drop(706, 751)
        port.m.ww(lab["rx"], 706 + 40)                          # (near: under 64 px, his body off its box)
        port.m.ww(lab["ry"], 751)
        port.m.wr(lab["r_state"], 0)
        seen = []
        for i in range(1, 75):
            port.tick()
            self.assertEqual(port.rifle(k)[2], 1)
            seen.append((port.rifle(k)[1], port.m.rd(port.mk + k) >> 7, port.rifle(k)[3]))
        self.assertEqual([y for y, _, _ in seen[:70]], MAME)
        self.assertEqual([m for _, m, _ in seen], [0] * 69 + [1] * 5)
        self.assertEqual([t for _, _, t in seen[69:]], [320 - i for i in range(5)])

    def test_order(self):
        """a tick: the drum, the rifle, then the solids' turns; rounds 1 and 2 (FAR6) have nothing of it"""
        for n in (6, 40, 44):
            lab, port, log = self.far[n], Port(self, 4 if n == 40 else 3), []
            port.m.bank(n)
            z = port.cpu.traps
            for s in ("df_fly", "sdt_go", "df_want", "w3_tick"):
                z[lab[s]] = lambda c, s=s: log.append(s)
            z[lab["fx_far"]] = lambda c: log.append((c.r["A"], c.pair("HL")))
            z[lab["f10c"]] = lambda c: log.append(c.r["A"])
            port.m.wr(lab["st_map"], {6: 2, 40: 4, 44: 3}[n])
            port.cpu.call(lab["x_sd_tick"])
            it = (lab["FAR10_BANK"], self.far10["x_rfly"])
            if n == 6:
                self.assertEqual(log[:3], ["w3_tick", "df_fly", "sdt_go"])
                self.assertNotIn(it, log)
                self.assertIn(lab["dmk10"] & 255, log)
            else:
                self.assertEqual(log[:3], ["df_fly", it, "sdt_go"], n)

    def test_two(self):
        """two in the air at once, the second dropped at any tick of the first; one of them taken"""
        want = [y for y, _ in arcade(719, lambda y: y >= 752, 200)]
        for gap in (1, 5, 23, 41, 60, 69, 70, 90):
            port = Port(self)
            a = port.drop(706, 751)
            self.assertEqual(self.heights(port, a, gap), want[:gap])
            b = port.drop(733, 751)
            self.assertEqual(b, a + 1)
            for i in range(100):
                port.fly()
                self.assertEqual((port.rifle(a)[1], port.rifle(b)[1]), (want[gap + i], want[i]), (gap, i))
                if i == 30 and gap == 5:
                    port.m.wr(port.st + a, 0)                   # (taken)
                    break
            if gap == 5:
                at = port.rifle(a)[1]
                self.assertEqual(self.heights(port, b, 60), want[31:91])
                self.assertEqual(port.rifle(a)[1], at)

    def test_no_ground(self):
        """nothing under it down to the map's end (no sniper's place): it is gone, and does not come round again from above"""
        port = Port(self, ground=lambda x, y: 0)
        k = port.drop(706, 751)
        for _ in range(400):
            port.fly()
        x, y, st, _ = port.rifle(k)
        self.assertEqual(st, 0)
        self.assertGreater(y, 719 + 256)
        self.assertLess(y, 1300)


class Flat:
    """the 64 KB with one far bank at A000h"""
    def __init__(self, code):
        self.b = bytearray(65536)
        self.b[0xA000:0xA000 + len(code)] = code

    def rd(self, a):
        return self.b[a & 0xFFFF]

    def wr(self, a, v):
        self.b[a & 0xFFFF] = v


class Picture(unittest.TestCase):
    """Round 4's walkway stands so high that the rifle flies through the top HUD band, whose lines (to M4_TMAP_Y) have the HUD's colours in bank 2, the
    rifle's own: it was red and gold there. Its pieces that begin up there go through M4_TMAP into bank 1 (r4_grn), as RoboCop's do; no other solid's
    do, and none further down. (Round 5's floors lie lower: its flights stay under the band.)"""
    @classmethod
    def setUpClass(cls):
        cls.p = newest()
        if not cls.p:
            raise unittest.SkipTest("no build with its label files")
        cls.lab = labels(cls.p + ".far35.labels")
        cls.code = Path(cls.p + ".far35.bin").read_bytes()

    def draw(self, kind, solid, y, flash=0):
        """q4_one with a solid at the window's line y: [(its record's type, the bank of a piece of bank 2 that begins 7 lines above it, or the flash's
        green)], G_ON when it is back"""
        lab, m, out = self.lab, Flat(self.code), []
        c = z80mini.Z80(m)
        c.sp = 0xF000
        c.ix = at = 0xD800
        for n, v in (("SO_TYPE", solid | 0x30), ("SO_KIND", kind), ("SO_X", 120), ("SO_Y", y & 255), ("SO_HID", 0)):
            m.wr(at + lab[n], v)
        m.wr(at + lab["SO_Y"] + 1, y >> 8 & 255)
        m.wr(lab["H_BLK"] + lab["SDO_ST"] + 3, 1)
        m.wr(lab["m3_flt"], flash)
        m.wr(lab["m3_fli"], 4)

        def anchor(c):                                          # (the camera at 0, 0)
            for n, r in (("ax16", "HL"), ("ay16", "DE")):
                m.wr(lab[n], c.pair(r) & 255)
                m.wr(lab[n] + 1, c.pair(r) >> 8)

        def record(c):
            on, bank = m.rd(lab["G_ON"]), 2
            rec = c.pair("HL") - lab["M4_SOL"]
            if on & 0x80:                                       # (m4_put asks r4_grn for each piece while G_ON is not 0)
                g = z80mini.Z80(m)
                g.sp, mapped = 0xE000, []
                g.r["C"], g.r["D"], g.r["E"] = 0x20, 2, -7 & 255
                g.traps = {lab["q4g1"]: lambda g: mapped.append(g.r["A"])}
                g.call(lab["r4_grn"])
                if mapped:
                    self.assertEqual(mapped, [4])               # M4_TMAP's table
                    bank = m.rd(lab["m4_gd"])
            out.append((rec, "green" if on == 1 else bank))
        c.traps = {lab["r0_anchor"]: anchor, lab["r0_entrec"]: record, lab["q4_mk"]: lambda c: None}
        c.r["C"] = 3
        c.call(lab["q4_one"])
        return out, m.rd(lab["G_ON"])

    def test_the_band(self):
        first = self.lab["M4_TMAP_Y"]
        for y in list(range(-47, 90)) + [120, 180, 250, 303]:
            self.assertEqual(self.draw(1, 5, y), ([(5, 1 if y - 7 < first else 2)], 0), f"the rifle at line {y}")

    def test_the_others(self):
        for y in (-40, 0, 20, 44, 51, 52, 60, 150):
            for t in range(16):
                if t != 5:
                    self.assertEqual(self.draw(1, t, y), ([(t, 2)], 0), (t, y))
            self.assertEqual(self.draw(0, 8, y), ([(8, 2)], 0))
            self.assertEqual(self.draw(0, 8, y, 1), ([(8, "green")], 0))        # its hit flash
        for y in (-49, 304):
            self.assertEqual(self.draw(1, 5, y), ([], 0))                       # off the window


if __name__ == "__main__":
    os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
    unittest.main()
