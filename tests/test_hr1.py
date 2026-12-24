"""Step hr1 (2026-12-20): the turbo R's PAUSE key never holds the game (msx/equ.inc NIM_TAB). With a build tree, on its newest V9990 build:

- msx/far19.asm nim_on, run in a small Z80: the 257 bytes of its IM 2 table, the jump and the routine they lead to, IM 2 and I;
- it is what every restart runs right after the V9990's part (x_vdp_tb), and the front's end keeps IM 2 on that table (msx/far3.asm fr_out);
- the four IM 1 left in the code (msx/far2.asm, msx/far15.asm, msx/v9k/v9text.asm fl_rs, msx/v9k/v9bflow.asm fb_rs) lead to a restart with the
  interrupts off: no EI between them and their jump.
The run that shows it: tools/v9k/hr1/pause.tcl; its verdict, pause.py, is tested here on logs with each fault put in."""
import os
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ROM = ROOT / "build" / "rom"
sys.path[:0] = [str(ROOT / "tools/v9k/nf0"), str(ROOT / "tools/v9k/hr1")]
import pause  # noqa: E402
import z80mini  # noqa: E402


def labels(path):
    return {m[1]: int(m[2], 16) for m in re.finditer(r"^(\w+):\s+equ\s+\$([0-9a-fA-F]+)", Path(path).read_text(), re.M)}


def built():
    """the prefix of the V9990 build that HS1_BUILD names, or of the newest one, or None"""
    if os.environ.get("HS1_BUILD"):
        return os.environ["HS1_BUILD"]
    f = [p for p in ROM.glob("game_v9k*.far41.labels") if p.with_name(p.name[:-len(".far41.labels")] + ".rom").exists()] if ROM.is_dir() else []
    return str(max(f, key=lambda p: p.stat().st_mtime))[:-len(".far41.labels")] if f else None


class Mem:
    def __init__(self):
        self.raw = bytearray(65536)

    def rd(self, a):
        return self.raw[a & 0xFFFF]

    def wr(self, a, v):
        self.raw[a & 0xFFFF] = v


def neutral(bank, lab):
    """what stands wrong after nim_on of a bank's bytes: []"""
    m, bad = Mem(), []
    m.raw[0xA000:0xC000] = bank
    m.raw[0xF380:0x10000] = b"\x5A" * (0x10000 - 0xF380)
    c = z80mini.Z80(m)
    c.sp = 0xCFCF
    c.call(lab["nim_on"])
    if (c.im, c.i) != (2, 0xFE):
        bad.append(f"IM {c.im}, I {c.i:02X}h")
    at = {m.raw[a] * 256 + m.raw[a + 1] for a in range(0xFE00, 0xFF00)}     # every vector the bus can give
    if len(at) != 1:
        return bad + ["the table gives more than one address"]
    a = at.pop()
    if a >= 0xFE00 - 2 or m.raw[a] != 0xC3:
        return bad + [f"no jump at {a:04X}h under the table"]
    a = m.raw[a + 1] + 256 * m.raw[a + 2]
    if bytes(m.raw[a:a + 6]) != bytes.fromhex("f5db99f1fbc9"):
        bad.append(f"the routine at {a:04X}h: {m.raw[a:a + 6].hex()}")
    if any(m.raw[a] != 0x5A for a in [*range(0xF380, 0xFDF0), *range(0xFF01, 0x10000)]):
        bad.append("written past its place")
    return bad


@unittest.skipUnless(built(), "no build tree")
class Rom(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pre = built()
        cls.rom = Path(cls.pre + ".rom").read_bytes()
        cls.main = labels(cls.pre + ".labels")
        cls.lab, cls.bank = {}, {}
        for n in (2, 3, 15, 19, 34):
            cls.lab[n] = labels(f"{cls.pre}.far{n}.labels")
            k = cls.main.get(f"FAR{n}_BANK", cls.lab[n].get(f"FAR{n}_BANK"))
            cls.bank[n] = cls.rom[k * 8192:][:8192]

    def test_the_neutral_routine(self):
        bank, lab = self.bank[19], self.lab[19]
        self.assertEqual(neutral(bank, lab), [])
        for at, v in ((lab["nim_on"] + 10, 0xFC), (lab["nim_rom"] + 1, 0xD3), (lab["nim_rom"] + 14, 0xF1), (lab["nim_on"] + 25, 0xFC)):    # (each a fault)
            b = bytearray(bank)
            b[at - 0xA000] = v
            self.assertNotEqual(neutral(bytes(b), lab), [], f"{at:04X}h {v:02X}h was not found")

    def test_every_restart_comes_by_it(self):
        def call(a):
            return b"\xCD" + a.to_bytes(2, "little")
        a = self.lab[19]["x_vdp_tb"] - 0xA000
        body = self.bank[19][a:a + 40]
        boot = b"\x3E" + bytes([self.main["FAR30_BANK"]]) + b"\x21\x00\xA0"
        self.assertIn(boot + call(self.lab[19]["nim_fx"]), body)            # the V9990's part, then the routine, both by nim_fx
        n = self.lab[19]["nim_fx"] - 0xA000
        self.assertEqual(self.bank[19][n:n + 3], call(self.main["fx_far"]))
        self.assertEqual(self.lab[19]["nim_on"], self.lab[19]["nim_fx"] + 3)
        end = self.lab[3]["fr_regs"] - 0xA000                # the front's end: LD A,FEh; LD I,A; ... EI; RET
        self.assertIn(bytes.fromhex("3efeed47af"), self.bank[3][end - 40:end])
        self.assertNotIn(b"\xED\x56", self.bank[3])

    def test_no_interrupt_after_im_1(self):
        code = {n: self.bank[n] for n in self.bank}
        found = {(n, i) for n, b in code.items() for i in range(len(b) - 1) if b[i] == 0xED and b[i + 1] == 0x56}
        want = {2: self.main["restart"], 15: self.main["restart"], 34: self.main["rs_det"]}
        self.assertEqual(sorted(n for n, _ in found), [2, 15, 34, 34])
        for n, i in found:
            j = code[n].index(b"\xC3" + want[n].to_bytes(2, "little"), i)
            self.assertLess(j - i, 130)
            self.assertEqual([k for k in range(i, j) if code[n][k] == 0xFB], [], f"FAR{n} {0xA000 + i:04X}h: an EI (or its byte) before the restart")
        for p in Path(self.pre).parent.glob(Path(self.pre).name + ".far*.bin"):       # and nowhere else
            n = re.search(r"\.far(\d*)\.bin$", p.name)[1]
            if n not in ("2", "15", "34"):
                self.assertNotIn(b"\xED\x56", p.read_bytes(), p.name)


class Verdict(unittest.TestCase):
    """pause.py on a log of the run, right and with each fault"""
    LOG = ["t 9.00000 PAUSE on", "t 10.41481 NIM 1 round 0"] + [f"t {40 + 20 * k}.0 sec map {k} round {r} flow 0" for k, r in enumerate((1, 1, 2, 3, 4, 5, 6, 7, 8, 9))] + ["t 220.0 sec map 0 round 0 flow 0"]

    def test_right(self):
        self.assertEqual(pause.verdict("\n".join(self.LOG))[0], [])

    def test_faults(self):
        for bad in (self.LOG[1:], [self.LOG[0]] + self.LOG[2:], self.LOG[:-1], self.LOG[:5] + self.LOG[6:], self.LOG + ["t 57.7 KEYINT 1 bank 1C"], self.LOG + ["t 57.75 HANG round 2"]):
            self.assertNotEqual(pause.verdict("\n".join(bad))[0], [], bad)


if __name__ == "__main__":
    unittest.main()
