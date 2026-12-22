"""Step fx58 (2026-12-19): what the user asked for after test ROM 57, on the rounds before it. Every check here is also given a fault, and must find it.
With a build tree only, in a small Z80 (tools/v9k/nf0/z80mini.py).

- msx/v9k/v9gate4.asm ex4_step and msx/v9k/v9map4.asm r4_rnd: round 4's police light tick by tick from the round's start, as in every recording of
  MAME's round 4 (step jy1): its second picture for 38 ticks, then one every 4;
- msx/opl4/oki.asm ok_play, ok_tick: a sampled sound's start on an OPL4: the seven registers in their order, the interrupts off for one at a time (and
  off all along where they were off), the slot's countdown 0 meanwhile and right at the end, at 60 and 50 Hz;
- the men thrown on round 4: tests/test_nf7.py, beside round 5's."""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ROM = ROOT / "build" / "rom"
sys.path.insert(0, str(ROOT / "tools/v9k/nf0"))
import z80mini  # noqa: E402


def labels(path):
    return {m[1]: int(m[2], 16) for m in re.finditer(r"^(\w+):\s+equ\s+\$([0-9a-fA-F]+)", Path(path).read_text(), re.M)}


def built():
    """the newest V9990 build with this step's code: its prefix, or None"""
    f = [p for p in ROM.glob("game_v9k*.far36.labels") if p.with_name(p.name[:-len(".far36.labels")] + ".rom").exists()] if ROM.is_dir() else []
    pre = max(f, key=lambda p: p.stat().st_mtime) if f else None
    return str(pre)[:-len(".far36.labels")] if pre and "\nexq0:" in pre.read_text() else None


class Mem:
    def __init__(self):
        self.raw = bytearray(65536)

    def rd(self, a):
        return self.raw[a & 0xFFFF]

    def wr(self, a, v):
        self.raw[a & 0xFFFF] = v


@unittest.skipUnless(built(), "no build tree")
class Light(unittest.TestCase):
    """the police car's roof light on round 4: its picture (0-3) after each tick from the round's start"""
    ARCADE = [1] * 37 + [2] * 4 + [3] * 4 + [0] * 4 + [1] * 4 + [2] * 4 + [3] * 4       # (MAME's tick T is the port's n + 1: the third from its 39th)

    @classmethod
    def setUpClass(cls):
        pre = built()
        rom = Path(pre + ".rom").read_bytes()
        cls.lab = {n: labels(f"{pre}.far{n}.labels") for n in (35, 36)}
        cls.bank = {n: rom[cls.lab[n][f"FAR{n}_BANK"] * 8192:][:8192] for n in cls.lab}

    def turns(self, start, n, bank=None):
        L, w, out = self.lab[36], Mem(), []
        w.raw[0xA000:0xC000] = bank or self.bank[36]
        w.raw[L["an_tick"]:L["an_tick"] + 2] = start
        for _ in range(n):
            c = z80mini.Z80(w)
            c.sp, c.traps = 0xF000, {L["exq0"]: lambda cpu: None}
            c.call(L["ex4_step"])
            self.assertEqual(c.sp, 0xF000)
            out.append(w.rd(L["an_phase"]) & 3)
        return out

    def start(self):
        L = self.lab[35]
        code = self.bank[35][L["r4_rnd"] - 0xA000:][:6]
        self.assertEqual((code[0], code[3:]), (0x21, bytes([0x22, L["an_tick"] & 255, L["an_tick"] >> 8])))         # LD HL,start / LD (an_tick),HL
        self.assertEqual(L["an_phase"], L["an_tick"] + 1)
        return code[1:3]

    def test_the_light_turns_as_the_arcades(self):
        self.assertEqual(self.turns(self.start(), len(self.ARCADE)), self.ARCADE)
        self.assertEqual(set(self.turns(self.start(), 3000)[1000:]), {0, 1, 2, 3})

    def test_a_light_that_stands_still_or_starts_wrong_is_told(self):
        at = self.lab[36]["ex4_step"] - 0xA000
        self.assertEqual(self.bank[36][at + 3], 0x35)                       # DEC (HL)
        still = self.bank[36][:at + 3] + bytes([0xB7]) + self.bank[36][at + 4:]
        self.assertNotEqual(self.turns(self.start(), len(self.ARCADE), still), self.ARCADE)
        self.assertNotEqual(self.turns(bytes([4, 0]), len(self.ARCADE)), self.ARCADE)                               # (an_init's own start)


class Cpu(z80mini.Z80):
    """counts how many times the interrupts go off, and for how many instructions at most"""
    offs = most = run = 0

    def step(self):
        was = self.iff
        super().step()
        self.offs += was and not self.iff
        self.run = 0 if self.iff else self.run + 1
        self.most = max(self.most, self.run)


@unittest.skipUnless(built(), "no build tree")
class Phrase(unittest.TestCase):
    """an OKI phrase on the OPL4's wavetable: $3E + n on its voice's slot"""
    @classmethod
    def setUpClass(cls):
        pre = built()
        cls.L = labels(pre + ".snd.labels")
        cls.bank = Path(pre + ".rom").read_bytes()[0x3F * 8192:][:8192]
        eq = (ROOT / "msx/equ.inc").read_text()
        cls.up = int(re.search(r"^OPL_UP:\s+equ\s+(\d+)", eq, re.M)[1])

    def play(self, n, on=1, pal=0, bank=None, entry="ok_play", cnt=77):
        """(the registers written: [(register, value, the interrupts, the slots' countdowns)], the countdowns at the end, the processor)"""
        L, w, regs = self.L, Mem(), []
        w.raw[0x8000:0xA000] = bank or self.bank
        w.raw[L["opl_on"]], w.raw[L["pcm_pal"]] = 0x0A, pal
        w.raw[L["sfx_qb"]], w.raw[L["sfx_qh"]] = 0x3E + n, 1     # (hw61: the music's tick takes it from the requests' ring, which the VBL has read)
        at = L["ok_cnt"]
        w.raw[at:at + 4] = bytes([cnt] * 4)
        c = Cpu(w)
        c.sp, c.iff = 0xF000, on
        c.r["C"] = 0x3E + n
        c.traps = {L["wv_w"]: lambda cpu: regs.append((cpu.r["D"], cpu.r["E"], cpu.iff, bytes(w.raw[at:at + 4])))}
        if "sr_now" in L:
            c.traps[L["sr_now"]] = lambda cpu: None                 # (an effect's refill behind each phrase: tests/test_hw61.py's)
        c.call(L[entry])
        self.assertEqual((c.sp, c.iff), (0xF000, on))
        return regs, bytes(w.raw[at:at + 4]), c

    def want(self, n, pal):
        """(the slot, its registers, its countdown) by the tables and the rule in msx/opl4/oki.asm's head"""
        o = self.bank[self.L["oki_tab"] - 0x8000 + n]
        s, tl = o >> 6, max((o & 63) - self.up, 0)
        row = self.bank[self.L["sfx_tab"] - 0x8000 + 8 * (0x3E + n):]
        size = row[3] | row[4] << 8
        k = size // 128
        v = min(k + k // 4, 0xFD) + 2 if k < 256 else 255
        if pal:
            v = v - (v >> 3) - (v >> 5)
        return s, [(0x50 + s, 0xFF), (0x68 + s, 0), (0x38 + s, 0xE3), (0x20 + s, 0x65), (8 + s, 0x80 + n), (0x50 + s, tl * 4 + 1), (0x68 + s, 0x80)], v

    def test_every_phrase(self):
        for n in range(18):
            for pal in (0, 1):
                s, regs, cnt = self.want(n, pal)
                got, end, c = self.play(n, pal=pal)
                self.assertEqual([r[:2] for r in got], regs, n)
                self.assertTrue(all(not r[2] for r in got), n)                                  # each with the interrupts off
                self.assertEqual((c.offs, c.most <= 6), (7, True), (n, c.offs, c.most))         # and on again between them
                self.assertTrue(all(r[3][s] == 0 and [x for i, x in enumerate(r[3]) if i != s] == [77] * 3 for r in got), n)
                self.assertEqual(end, bytes(cnt if i == s else 77 for i in range(4)), n)
                got, end, c = self.play(n, on=0, pal=pal)                                       # off from its start to its end where they were off
                self.assertEqual(([r[:2] for r in got], end[s], c.offs, {r[2] for r in got}), (regs, cnt, 0, {0}), n)

    def test_a_phrases_end(self):
        got, end, c = self.play(0, entry="ok_tick", cnt=1)
        self.assertEqual([r[:3] for r in got], [(r + s, v, 0) for s in range(4) for r, v in ((0x50, 0xFF), (0x68, 0))])
        self.assertEqual((end, c.offs, c.most <= 6), (bytes(4), 8, True))
        got, end, c = self.play(0, entry="ok_tick", cnt=2)
        self.assertEqual((got, end, c.offs), ([], bytes([1] * 4), 0))

    def test_interrupts_held_for_the_whole_start_are_told(self):
        """(the code before this step: off at the first register, on after the last)"""
        at = self.L["ok_ws"] - 0x8000
        i = self.bank.index(0xFB, at, at + 16)                              # ok_ws's EI
        held = self.bank[:i] + bytes([0]) + self.bank[i + 1:]
        L, w = self.L, Mem()
        w.raw[0x8000:0xA000], w.raw[L["opl_on"]], w.raw[L["sfx_qb"]], w.raw[L["sfx_qh"]] = held, 0x0A, 0x3E, 1
        c = Cpu(w)
        c.sp, c.traps = 0xF000, {L["wv_w"]: lambda cpu: None}
        c.call(L["ok_play"])
        self.assertTrue(c.offs == 1 and c.most > 40, (c.offs, c.most))


if __name__ == "__main__":
    unittest.main()
