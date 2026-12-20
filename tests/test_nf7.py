"""Step nf7 (2026-12-19): the label of the weapon that lies in the open on round 5's floor 752, the police car's roof light, the colours of the men
thrown, and the step's own eyes (tools/v9k/nf7/n7seen.py). Every check here is also given a fault, and must find it. All but the last with a build tree only.

- msx/solids.asm sd_mark as each round's type bank has it, run in a small Z80 (tools/v9k/nf0/z80mini.py) against the arcade's rule (solid_near $1A1EC):
  from the tick in which he is within 63 px across and 111 down the label is there, closes in from 4 to 0, a step every fourth turn, and stays;
  on map 3 for a pickup that lies in the open (becomes $FE) as for a crate, on the closed rounds' maps for the crates alone, as they were released;
- msx/v9k/v9pic4.asm q4_one, round 5's and round 4's: what is drawn of a solid and its label, turn by turn of $FF800A (solid_item_mark $1A2BC);
- msx/v9k/v9gate5.asm r5_spw and msx/v9k/v9map5.asm r4_rnd: the light's picture tick by tick from the round's start (MAME n5u, n5s, n5n: the second for
  38 ticks, then one every 4);
- the head's table of pictures (tools/v9k/nf3/nf3_sprites.py): a man thrown ($02) keeps the colours he had, whatever gun he carried;
- n7seen.py's clumps of pixels."""
import importlib.util
import itertools
import os
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = Path(os.environ.get("BUILD") or ROOT / "build")
ROM = BUILD / "rom"
sys.path[:0] = [str(ROOT / "tools/v9k/nf0"), str(ROOT / "tools/v9k/nf7"), str(ROOT / "tools/v9k")]
import z80mini  # noqa: E402

try:
    import numpy as np
except ImportError:
    np = None
FE, NONE = 0xFE, 0xFF


def labels(path):
    return {m[1]: int(m[2], 16) for m in re.finditer(r"(?m)^(\w+):\s+equ\s+\$([0-9a-fA-F]+)", path.read_text())}


def built():
    """the newest V9990 build with round 5's label and light: its prefix, or None"""
    f = [p for p in ROM.glob("game_v9k*.far44.labels") if p.with_name(p.name[:-len(".far44.labels")] + ".rom").exists()] if ROM.is_dir() else []
    pre = max(f, key=lambda p: p.stat().st_mtime) if f else None
    pre = str(pre)[:-len(".far44.labels")] if pre and "\nsmk_p:" in pre.read_text() else None
    return pre if pre and "\nr5sp0:" in Path(pre + ".far43.labels").read_text() else None


class Mem:
    def __init__(self):
        self.raw = bytearray(0x10000)

    def rd(self, a):
        return self.raw[a & 0xFFFF]

    def wr(self, a, v):
        self.raw[a & 0xFFFF] = v & 255

    def ww(self, a, v):
        self.wr(a, v)
        self.wr(a + 1, v >> 8)


@unittest.skipUnless(built(), "no build tree with round 5's label")
class Case(unittest.TestCase):
    """a solid (kind, what it becomes, at (487, 743)), its pickup after it, in the memory of a map's type bank or of its picture's bank"""
    C, X, Y = 3, 487, 743

    @classmethod
    def setUpClass(cls):
        cls.pre = built()
        rom = Path(cls.pre + ".rom").read_bytes()
        cls.lab = {n: labels(Path(f"{cls.pre}.far{n}.labels")) for n in (6, 35, 40, 41, 43, 44)}
        cls.bank = {n: rom[cls.lab[n][f"FAR{n}_BANK"] * 8192:][:8192] for n in cls.lab}

    def world(self, n, kind, nxt, state=1, mark=0, time=0, tick=0, at=(487, 752), pick=0):
        L, w = self.lab[n], Mem()
        w.raw[0xA000:0xC000] = self.bank[n]
        for i, (k, b, s) in enumerate(((kind, nxt, state), (1, NONE, pick))):
            a = L["PAL_RAM"] + L["SDR_OBJ"] + 16 * (self.C + i)
            w.raw[a:a + 16] = bytes([7 * (k == 0), k, b, 8, 8]) + bytes(11)
            w.ww(a + L["SO_X"], self.X)
            w.ww(a + L["SO_Y"], self.Y + 8 * i * (kind == 0))
            w.wr(L["H_BLK"] + L["SDO_ST"] + self.C + i, s)
            w.ww(L["H_BLK"] + L["SDO_PT"] + 2 * (self.C + i), time)
        w.wr(L["H_BLK"] + L["SDO_MK"] + self.C, mark)
        w.wr(L["cr_tk"], tick)
        w.ww(L["rx"], at[0])
        w.ww(L["ry"], at[1])
        return w

    def cpu(self, n, w):
        c = z80mini.Z80(w)
        c.sp, c.ix = 0xF000, self.lab[n]["PAL_RAM"] + self.lab[n]["SDR_OBJ"] + 16 * self.C
        c.setp("BC", self.C)
        return c


class Rule(Case):
    def mark(self, n, w):
        c = self.cpu(n, w)

        def abs_hl(cpu):
            v = cpu.pair("HL")
            cpu.setp("HL", -v if v & 0x8000 else v)
        c.traps = {self.lab[n]["abs_hl"]: abs_hl}
        c.call(self.lab[n]["sd_mark"])
        self.assertEqual((c.sp, c.r["C"]), (0xF000, self.C))
        return w.rd(self.lab[n]["H_BLK"] + self.lab[n]["SDO_MK"] + self.C)

    @staticmethod
    def arcade(mark, tick, at, x=487, y=743):
        """the byte after a tick: bit 7 near once, bits 0-2 how far out, bit 3 closed in"""
        if not mark & 0x80:
            if abs(at[0] - x) > 63 or abs(at[1] - y) > 111:
                return mark
            mark |= 0x84
        if not mark & 8 and not tick & 3:
            mark -= 1
            mark |= 8 * (mark & 7 == 0)
        return mark

    def test_the_weapon_in_the_open_is_a_crate_to_it(self):
        n, seen = 0, set()
        for kind, nxt in ((1, FE), (0, self.C + 1)):
            for dx, dy in itertools.product((-64, -63, 0, 63, 64), (-112, -111, 9, 111, 112)):
                at, m, want = (487 + dx, 743 + dy), 0, 0
                for tick in range(5, 45):
                    m, want = self.mark(44, self.world(44, kind, nxt, 1, m, 0, tick, at)), self.arcade(want, tick, at)
                    self.assertEqual(m, want, (kind, dx, dy, tick))
                    n += 1
                seen.add(m)
        self.assertEqual((seen, n), ({0, 0x88}, 2000))

    def test_who_has_none(self):
        for nxt, state in ((NONE, 1), (FE, 0)):                             # a crate's own pickup (the label is the crate's), one taken or gone
            self.assertEqual(self.mark(44, self.world(44, 1, nxt, state, 0, 0, 5)), 0)
        self.assertEqual(self.mark(44, self.world(44, 1, FE, 0, 0x88, 0, 5)), 0x88)
        self.assertEqual(self.mark(44, self.world(44, 2, 5, 1, 0, 0, 5)), 0)                  # a bar
        self.assertEqual(self.mark(44, self.world(44, 0, NONE, 1, 0, 0, 5)), 0)               # a drum

    def test_the_closed_rounds_keep_theirs(self):
        for n in (6, 40):
            self.assertNotIn("smk_p", self.lab[n])
            self.assertEqual(self.mark(n, self.world(n, 1, FE, 1, 0, 0, 5)), 0)
            self.assertEqual(self.mark(n, self.world(n, 0, self.C + 1, 1, 0, 0, 5)), 0x84)

    def test_a_label_that_comes_too_soon_is_told(self):
        w = self.world(44, 1, FE, 1, 0, 0, 5, (487 + 64, 752))
        at = self.lab[44]["smk3"] - 0xA000
        i = self.bank[44].index(b"\x11\x40\x00", at)                        # LD DE,64: his distance across
        w.raw[0xA000 + i + 1] = 65
        self.assertNotEqual(self.mark(44, w), self.arcade(0, 5, (487 + 64, 752)))


class Picture(Case):
    def drawn(self, n, w):
        """[record] of what q4_one asks for, its label by its number"""
        L, c, out = self.lab[n], None, []
        c = self.cpu(n, w)
        c.traps = {L["r0_entrec"]: lambda cpu: out.append(cpu.pair("HL")), L["r0_anchor"]: lambda cpu: setattr(cpu, "cf", 0)}
        c.call(L["q4_one"])
        self.assertEqual((c.sp, c.ix & 15), (0xF000, (L["PAL_RAM"] + L["SDR_OBJ"]) & 15))
        return [q - L["M4_MARK"] if 0 <= q - L["M4_MARK"] < 5 else "box" for q in out]

    @staticmethod
    def arcade(mark, time, tick):
        if time & 0x8000 and tick & 4:
            return []
        return ([mark & 7] if mark & 0x80 and not tick & 8 else []) + ["box"]

    def test_the_weapon_in_the_open(self):
        some = set()
        for mark, time, tick in itertools.product((0, 0x84, 0x82, 0x88), (0, 5, 0x80C0, 0x8001), range(32)):
            got = self.drawn(41, self.world(41, 1, FE, 1, mark, time, tick))
            self.assertEqual(got, self.arcade(mark, time, tick), (mark, time, tick))
            some.add(tuple(got))
        self.assertEqual(some, {(), ("box",), (0, "box"), (2, "box"), (4, "box")})

    def test_taken_or_gone_there_is_nothing(self):
        for tick in range(16):
            self.assertEqual(self.drawn(41, self.world(41, 1, FE, 0, 0x88, 0, tick)), [])

    def test_a_crates_own_pickup_and_round_4(self):
        for tick in range(16):
            self.assertEqual(self.drawn(41, self.world(41, 1, NONE, 1, 0x88, 0, tick)), ["box"])
            self.assertEqual(self.drawn(35, self.world(35, 1, FE, 1, 0x88, 0, tick)), ["box"])
            self.assertEqual(self.drawn(41, self.world(41, 0, self.C + 1, 1, 0x88, 0, tick)), self.arcade(0x88, 0, tick))

    def test_a_label_on_the_off_turns_is_told(self):
        w = self.world(41, 1, FE, 1, 0x88, 0, 8)
        i = self.bank[41].index(b"\xe6\x08", self.lab[41]["q4_mk"] - 0xA000)      # AND 8: solid_item_mark's turns
        w.raw[0xA000 + i + 1] = 0
        self.assertNotEqual(self.drawn(41, w), self.arcade(0x88, 0, 8))


class Light(Case):
    """the police car's roof light: its picture (0-3) after each tick from the round's start"""
    ARCADE = [1] * 37 + [2] * 4 + [3] * 4 + [0] * 4 + [1] * 4 + [2] * 4 + [3] * 4       # (MAME's tick T is the port's n + 1: the third from its 39th)

    def turns(self, start, n, bank=None):
        L, w, out = self.lab[43], Mem(), []
        w.raw[0xA000:0xC000] = bank or self.bank[43]
        w.raw[L["an_tick"]:L["an_tick"] + 2] = start
        for _ in range(n):
            c = z80mini.Z80(w)
            c.sp, c.traps = 0xF000, {L["r5sp0"]: lambda cpu: None}
            c.call(L["r5_spw"])
            self.assertEqual(c.sp, 0xF000)
            out.append(w.rd(L["an_phase"]) & 3)
        return out

    def start(self):
        L, at = self.lab[41], self.lab[41]["r4_rnd"] - 0xA000
        code = self.bank[41][at:at + 6]
        self.assertEqual((code[0], code[3:]), (0x21, bytes([0x22, L["an_tick"] & 255, L["an_tick"] >> 8])))         # LD HL,start / LD (an_tick),HL
        self.assertEqual(L["an_phase"], L["an_tick"] + 1)
        return code[1:3]

    def test_the_light_turns_as_the_arcades(self):
        self.assertEqual(self.turns(self.start(), len(self.ARCADE)), self.ARCADE)
        self.assertEqual(set(self.turns(self.start(), 3000)[1000:]), {0, 1, 2, 3})

    def test_a_light_that_stands_still_or_starts_wrong_is_told(self):
        at = self.lab[43]["r5_spw"] - 0xA000
        self.assertEqual(self.bank[43][at + 3], 0x35)                       # DEC (HL)
        still = self.bank[43][:at + 3] + bytes([0xB7]) + self.bank[43][at + 4:]
        self.assertNotEqual(self.turns(self.start(), len(self.ARCADE), still), self.ARCADE)
        self.assertNotEqual(self.turns(bytes([4, 0]), len(self.ARCADE)), self.ARCADE)                               # (an_init's own start)


@unittest.skipUnless(np is not None and built(), "no numpy, or no build tree")
class Thrown(unittest.TestCase):
    """ENTAB's numbers of type $02: set x frames x guns x facings (msx/v9k/v9r5.asm's: 0 the thugs', 1 the blue men's, 3 the third palette's)"""
    @classmethod
    def setUpClass(cls):
        sys.path[:0] = [str(ROOT / "tools/v9k/nf3"), str(ROOT / "tools/v9k/jy3")]
        import nf3com
        import v9pic5
        d, m4 = v9pic5.Data(), nf3com.Map4()
        at = d.e["V9_ETYPE"] + 4 * 2
        cls.base, cls.nf, cls.ent, cls.ent4 = d.h[at] | d.h[at + 1] << 8, d.h[at + 2], d.ent, m4.ent

    def wrong(self, ent):
        """the numbers for a gun whose record is not the gunless one of the same colours"""
        return [(s, f, g, face) for s in (0, 1, 3) for f in range(self.nf) for g in (1, 2) for face in (0, 1)
                if ent[self.base + ((s * self.nf + f) * 3 + g) * 2 + face] != ent[self.base + (s * self.nf + f) * 6 + face]]

    def test_a_man_thrown_keeps_his_colours(self):
        self.assertEqual((self.nf, self.wrong(self.ent)), (7, []))
        for f, face in itertools.product(range(self.nf), (0, 1)):           # (three men, three records)
            self.assertEqual(len({self.ent[self.base + (s * self.nf + f) * 6 + face] for s in (0, 1, 3)}), 3, (f, face))

    def test_round_4s_too(self):
        self.assertEqual(self.wrong(self.ent4), [])                         # (step fx58; test ROMs 55 to 57 had 56 wrong there)

    def test_a_table_as_round_4s_was_is_told(self):
        ent = list(self.ent4)
        for s, f, g, face in itertools.product((1, 3), range(self.nf), (1, 2), (0, 1)):
            ent[self.base + ((s * self.nf + f) * 3 + g) * 2 + face] = ent[self.base + f * 6 + face]     # the thugs' records: khaki
        self.assertEqual(len(self.wrong(ent)), 56)


@unittest.skipUnless(np is not None and built(), "no numpy, or no build tree")
class Eyes(unittest.TestCase):
    def test_clumps(self):
        spec = importlib.util.spec_from_file_location("n7seen", ROOT / "tools/v9k/nf7/n7seen.py")
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        a = np.zeros((212, 256), bool)
        a[10:14, 20:23] = a[14, 23] = a[100, 255] = a[211, 0] = True
        self.assertEqual(sorted(map(len, m.clumps(a))), [1, 1, 13])         # (corners too)
        a[14, 23] = False
        a[15, 24] = True
        self.assertEqual(sorted(map(len, m.clumps(a))), [1, 1, 1, 12])


if __name__ == "__main__":
    unittest.main()
