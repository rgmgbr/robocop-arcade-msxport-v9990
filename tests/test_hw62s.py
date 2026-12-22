"""hw62s (2026-12-22): nobody loses their head or legs on round 5's full floors. Two walks beside the arcade (h04, k06: tools/v9k/eq2/r5look.tcl) showed men without them behind the
score. They are played with the crowd's gate switched off (msx/ram.inc W5_OFF 1), so that the crowd is the arcade's: nine men on a floor where the game lets four.

- the built gate (msx/v9k/v9gate5.asm g5_gate) in a small Z80 (tools/v9k/nf0/z80mini.py), asked about the six who come at that moment (records 53 to 58): it holds every one of them in
  walk h04, and in k06, where fewer are there, all but the first; with the switch on, or with a gate that does not count the lines, the floor and the runners' distance, they come in
  at once;
- tools/v9k/nf5/g5_lost.py and tools/v9k/nf7/n7seen.py, which count who loses lines, say first whether a recording was played with the gate (n4chk.py Check.gate)."""
import os
import re
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = Path(os.environ.get("BUILD") or ROOT / "build")
sys.path[:0] = [str(ROOT / d) for d in ("tools/v9k/nf0", "tools/v9k/nf4", "tools/v9k", "tests")]
import z80mini  # noqa: E402
from test_nf5 import built, labels  # noqa: E402

PRE = built()
FLOOR = 623
WALKS = {                                                                   # the camera (its x less 256, as the port keeps it), RoboCop, who is there (type, x, y, dying), who may come
    "h04": ((110, 512), (504, 624), [(0x2B, 399, 623, 0), (0x2B, 367, 623, 0), (0x1D, 546, 583, 1)], [False] * 6),  # (tick 1179)
    "k06": ((109, 512), (503, 624), [(0x2B, 399, 623, 0), (0x2B, 367, 623, 0), (1, 574, 751, 0), (1, 559, 751, 0)], [True] + [False] * 5)}  # (tick 1536)
COME = [(0x2B, 639), (0x2B, 655), (0x2B, 671), (1, 367), (1, 351), (0x2B, 335)]


class Z80(z80mini.Z80):
    """with CPIR"""

    def ed(self, op):
        if op != 0xB1:
            return super().ed(op)
        while True:
            at, n = self.pair("HL"), self.pair("BC") - 1 & 0xFFFF
            d = self.r["A"] - self.m.rd(at) & 255
            self.setp("HL", at + 1)
            self.setp("BC", n)
            self.zf, self.sf = int(d == 0), d >> 7
            if not d or not n:
                return


class Memory:
    """the fixed code at 4000h, FAR43 at A000h, the rest RAM (the records' list too)"""

    def __init__(self, rom, bank):
        self.b = bytearray(0x10000)
        self.b[0x4000:0x8000], self.b[0xA000:0xC000] = rom[:0x4000], rom[bank * 0x2000:][:0x2000]

    def rd(self, a):
        return self.b[a & 0xFFFF]

    def wr(self, a, v):
        self.b[a & 0xFFFF] = v & 255

    def put(self, a, v):
        self.b[a:a + 2] = struct.pack("<H", v)


@unittest.skipUnless(PRE, "no built V9990 ROM with map 3's rules")
class Floor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom, cls.L = Path(f"{PRE}.rom").read_bytes(), labels(f"{PRE}.far43.labels")

    def ask(self, walk, off=0, patch=()):
        """who of COME comes in, one after another, each standing there from then on"""
        L = self.L
        cam, him, there, _ = WALKS[walk]
        m = Memory(self.rom, L["FAR43_BANK"])
        for a, v in patch:
            m.b[a] = v
        m.b[L["W5_OFF"]] = off
        m.b[L["h_rec"]] = 0
        for k, v in zip(("cam_x", "cam_y", "rx", "ry"), cam + him):
            m.put(L[k], v)
        free = [L["XS_B2"] + i * L["SL_LEN"] for i in range(L["XS_N2"])] + [L["XS_BB"] + i * L["SL_LEN"] for i in range(L["XS_N2B"])]

        def stand(typ, x, y, dying=0):
            a = free.pop(0)
            m.b[a], m.b[a + L["en_type"] - L["en_on"]], m.b[a + L["en_dead"] - L["en_on"]] = 1, typ, dying
            m.put(a + L["en_x"] - L["en_on"], x)
            m.put(a + L["en_y"] - L["en_on"], y)
        for one in there:
            stand(*one)
        for i, (typ, x) in enumerate(COME):                                 # (their records, 17 bytes each: the type, where they come in)
            m.b[0x8000 + 17 * i] = typ
            m.put(0x8006 + 17 * i, x)
            m.put(0x8008 + 17 * i, FLOOR)
        out = []
        for i, (typ, x) in enumerate(COME):
            m.b[L["W5_L"]], m.b[L["W5_L"] + L["W5_M"]] = i, 0
            m.b[L["G5_HN"]] = m.b[L["G5_BS"]] = 0
            z = Z80(m)
            z.sp = 0xF300
            z.traps = {L["sp_rec"]: lambda c: setattr(c, "ix", 0x8000 + 17 * c.r["A"])}
            z.setp("HL", L["W5_L"])
            z.call(L["g5_gate"], limit=200_000)
            out.append(bool(z.cf))
            if z.cf:
                stand(typ, x, FLOOR)
        return out

    def blind(self):
        """the gate's three questions made useless: a line's 16, a floor's four, the runners' distance"""
        L = self.L
        far = self.rom[L["FAR43_BANK"] * 0x2000:][:0x2000]
        a = far.index(bytes([0xFE, 17]), L["g5_rows"] - 0xA000)
        b = far.index(bytes([0xFE, 4, 0xD2]), L["g5_ask"] - 0xA000)
        self.assertLess(a, L["g5_ty"] - 0xA000)
        self.assertLess(b, L["g5_nv"] - 0xA000)
        return [(0xA001 + a, 255), (0xA001 + b, 255), (L["g5_run"], 0xB7), (L["g5_run"] + 1, 0xC9)]          # (or a / ret: nobody near)

    def test_the_six_of_that_moment_wait(self):
        for walk in WALKS:
            self.assertEqual(self.ask(walk), WALKS[walk][3], walk)

    def test_with_the_checks_switch_they_come_at_once(self):
        for walk in WALKS:
            self.assertEqual(self.ask(walk, off=1), [True] * 6, walk)

    def test_a_gate_that_does_not_count_is_told(self):
        for walk in WALKS:
            self.assertEqual(self.ask(walk, patch=self.blind()), [True] * 6, walk)


class Told(unittest.TestCase):
    """a recording's first line: with the gate or without it"""

    def test_the_gates_word(self):
        try:
            import n4chk
        except ImportError as e:                                            # (numpy)
            self.skipTest(str(e))

        class Pic:
            def __init__(self, v):
                self.v = v

            def b(self, a):
                return self.v if a == 0xC0D9 else 0xAA

        def word(*v, at=0xC0D9):
            c = n4chk.Check.__new__(n4chk.Check)
            c.L, c.done = {"W5_OFF": at} if at else {}, {n: (Pic(x),) for n, x in enumerate(v)}
            return c.gate()
        self.assertEqual(word(0, 0, 0), "the crowd's gate on, as it is played")
        self.assertTrue(re.match(r"THE CROWD'S GATE OFF in 3 of 3 pictures", word(1, 1, 1)))
        self.assertTrue(re.match(r"THE CROWD'S GATE OFF in 1 of 3 pictures", word(0, 1, 0)))
        self.assertEqual(word(1, at=0), "no gate of round 5's in this ROM")

    def test_both_tools_say_it_first(self):
        for f in ("nf5/g5_lost.py", "nf7/n7seen.py"):
            s = (ROOT / "tools/v9k" / f).read_text()
            self.assertEqual(len(re.findall(r"print\(.*\.gate\(\)", s)), 1, f)


if __name__ == "__main__":
    unittest.main()
