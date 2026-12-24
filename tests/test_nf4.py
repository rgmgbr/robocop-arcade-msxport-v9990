"""Step nf4 (2026-12-19): round 5's machines and his states in page 0 (msx/v9k/v9mach5.asm), and the checker that every run of the step was held
against (tools/v9k/nf4/n4chk.py). Every check here is also given a fault, and must find it. With a build tree only.

- the pieces that msx/v9k/v9mach5.asm lays over map 3's page 0: in its two rooms and at its hooks, nowhere else;
- the routines themselves, run in a small Z80 (tools/v9k/nf0/z80mini.py) on thousands of states that no run shows all of, against the checker's own
  list, which is written from the rules and not from the code: the slabs, the clamps and the explosions, in front of the flights or behind them;
  his shots of weapons 2 and 3; the sniper's fire with its flashes, picture after picture; him held by the clamps in every way;
- which of his shots map 1's drawer still draws; which solids are asked for at a camera; a scene's two colours under the HUD's top group;
- the checker on a run made from the model: a right one passes, and each fault that a picture's table or list can have is told;
- the rules' page of round 5 (msx/v9k/v9rul5.inc): its pieces, its moved addresses, every way in;
- what a tick can reach that touches page 0 (tools/v9k/nf4/p0list.py): every one known, and a wrong one told;
- tools/v9k/nf4/n4pace.py's slowest seconds and places."""
import importlib.util
import os
import random
import re
import shutil
import struct
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = Path(os.environ.get("BUILD") or ROOT / "build")
ROM, G3 = BUILD / "rom", BUILD / "v9k" / "game3"
sys.path[:0] = [str(ROOT / "tools/v9k/nf0"), str(ROOT / "tools/v9k/nf4"), str(ROOT / "tools/v9k")]
import rul4  # noqa: E402
import z80mini  # noqa: E402

try:
    import numpy as np
except ImportError:
    np = None


def built():
    """the newest V9990 build's prefix, D4 or not, or None: no build, or one that is older than round 5's code"""
    f = [p for p in ROM.glob("game_v9k*.far37.labels") if p.with_name(p.name[:-len(".far37.labels")] + ".rom").exists()] if ROM.is_dir() else []
    pre = max(f, key=lambda p: p.stat().st_mtime).name[:-len(".far37.labels")] if f else ""
    own = ROM / f"{pre}.far43.labels"
    return ROM / pre if pre and own.exists() and "\nt5_ec:" in own.read_text() else None


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


READY = np is not None and built() is not None and (G3 / "v9game3.json").exists()


def lists(bank, at):
    """a list of pieces (msx/v9k/v9lay4.inc m4_lay): [(place, bytes)]"""
    out, i = [], at - 0xA000
    while True:
        p = struct.unpack_from("<H", bank, i)[0]
        if not p:
            return out
        n = struct.unpack_from("<H", bank, i + 2)[0]
        out.append((p, bank[i + 4:i + 4 + n]))
        i += 4 + n


class World:
    """64 KB of memory: the rules' bytes of a picture, read as n4chk.py reads a record (b, w, m), written by a test or by the Z80 (rd, wr)"""

    def __init__(self, n=2):
        self.raw, self.n = bytearray(0x10000), n

    def rd(self, a):
        return self.raw[a & 0xFFFF]

    def wr(self, a, v):
        self.raw[a & 0xFFFF] = v & 255

    def ww(self, a, v):
        self.wr(a, v)
        self.wr(a + 1, v >> 8)

    def b(self, a):
        return self.raw[a]

    def w(self, a):
        return self.raw[a] | self.raw[a + 1] << 8

    def m(self, a, n=1):
        return bytes(self.raw[a:a + n])


FLIGHTS = ((592, 848, 752, 992), (272, 720, 448, 880), (272, 592, 448, 752), (592, 592, 752, 752), (800, 592, 960, 752), (1040, 464, 1216, 624))


@unittest.skipUnless(READY, "no build tree with map 3, or no numpy")
class Case(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pre = built()
        rom = Path(f"{pre}.rom").read_bytes()
        cls.n4chk = load("n4chk", ROOT / "tools/v9k/nf4/n4chk.py")
        cls.c = cls.n4chk.Check("", str(pre))
        cls.L = cls.c.L
        cls.c.L9 = dict(cls.n4chk.j4chk.labels_inc(ROM / "far31x.inc").items())
        cls.c.hurt9 = cls.c.L9["hurt9"] - 0x3900
        cls.g = cls.n4chk.j4chk.labels(str(pre), 37) if cls.n4chk.j4chk.labels.__code__.co_flags & 4 else {}
        for f in (41, 37):
            for m in re.finditer(r"(?m)^(\w+):\s+equ\s+\$([0-9a-fA-F]+)", Path(f"{pre}.far{f}.labels").read_text()):
                cls.g[m[1]] = int(m[2], 16)
        cls.bank = rom[cls.L["FAR37_BANK"] * 8192:][:8192]
        cls.p41 = lists(rom[cls.L["FAR41_BANK"] * 8192:][:8192], cls.g["r4_ovl"])
        cls.p37 = lists(cls.bank, cls.g["m5_ovl"])

    def world(self, seed=0):
        w, L = World(), self.L
        for p, d in self.p41 + self.p37:
            w.raw[p:p + len(d)] = d
        w.raw[0xA000:0xC000] = self.bank
        for i in range(L["NSHOTS"]):
            w.wr(L["shots"] + L["SHOT_LEN"] * i, 0xFF)
        w.raw[L["shot_kind3"]:L["shot_kind3"] + 32] = b"\x05" * 32          # (weapons 0 and 1: map 1's drawer, not run here)
        w.wr(L["r_body"], 0xFF)                                             # (no RoboCop, but where a test asks for him)
        w.wr(self.g["v9_npic"], w.n)
        return w

    def cpu(self, w, per=1):
        """a Z80 on w whose calls for an object's picture are put down in .log: [number, x, y, flags: 1 green, 2 behind layer A], PER entries each"""
        c, g = z80mini.Z80(w), self.g
        c.sp = 0xF000
        c.log, c.g_on, at = [], [], [0, 0]

        def obj(number, place, green):
            c.log.append([number, *place, green])
            c.g_on.append(w.rd(g["G_ON"]))
            w.wr(g["nsat"], w.rd(g["nsat"]) + per)

        def anchor(_):
            at[:] = [c.pair("HL"), c.pair("DE")]
        c.traps = {g["M4_OBJ"]: lambda _: obj(c.pair("BC"), (c.pair("HL"), c.pair("DE")), 0),
                   g["M4_OBJG"]: lambda _: obj(c.pair("BC"), (c.pair("HL"), c.pair("DE")), 1),
                   g["X31_anchor"]: anchor, g["X31_ent_rec"]: lambda _: obj(c.pair("HL"), tuple(at), 0),
                   g["fx_far"]: lambda _: (self.assertEqual(c.r["A"], self.L["FAR37_BANK"]), c.push(c.pair("HL")))}
        return c

    def behind(self, c, w, per=1):
        """the log with each object's depth from the table's bytes"""
        out = []
        for i, q in enumerate(c.log):
            bits = {w.rd(self.g["SATBUF"] + 4 * k + 3) >> 5 & 1 for k in range(per * i, per * i + per)}
            self.assertEqual(len(bits), 1, "an object half behind")
            out.append([*q[:3], q[3] + 2 * bits.pop()])
        return out


class Pieces(Case):
    def test_where_they_lie(self):
        g = self.g
        rooms = [("M5_R4", g["M5_R4"], g["M5_R4E"]), ("M5_R4B", g["M5_R4B"], g["M5_R4BE"]), ("M5_RK", g["M5_RK"], g["M5_RKE"])]     # (the last: step nf9's)
        hooks = {g[k]: 3 for k in ("H4_TXT", "H4_L4", "H4_SH", "H4_EB", "H4_ROB", "X31_pr_1", "H4_END")} | {g["X31_osh1"] + 1: 7}

        def wrong(pieces):
            return [(hex(p), len(d)) for p, d in pieces if not any(a <= p and p + len(d) <= b for _, a, b in rooms) and hooks.get(p) != len(d)]
        self.assertEqual(wrong(self.p37), [])
        self.assertEqual({p for p, _ in self.p37 if p in hooks}, set(hooks))
        self.assertTrue(wrong([(self.p37[0][0], self.p37[0][1] + bytes(600))]))
        self.assertTrue(wrong([(g["H4_L3"], b"\xC3\x00\x00")]))

    def test_the_hooks_places_hold_what_they_take(self):
        """the two patches of map 1's code stand on the very instructions they were written for (its own copy: FAR31)"""
        pre = built()
        rom = Path(f"{pre}.rom").read_bytes()
        g = self.g
        one = rom[self.L["FAR31_BANK"] * 8192:][:16384] if "FAR31_BANK" in self.L else b""
        at = one.find(bytes([0xDD, 0x7E, 0x00, 0xFE, 0xFF, 0x28]))          # ld a,(ix+0) / cp 0FFh / jr z
        if at < 0:
            self.skipTest("page 0's image is packed in this build")
        self.assertEqual(one[at - 1], 0xC5)
        self.assertEqual(at - (g["X31_osh1"] + 1), one.find(bytes([0xC5, 0x5E, 0x23, 0x56])) - g["X31_pr_1"])


class ListFour(Case):
    """the explosions (EX5), the slabs and the clamps: msx/v9k/v9r5.asm m4_l4, h5_xb, h5_bhd, h5_l4"""

    def state(self, r):
        w, L, E = self.world(), self.L, self.c.en
        spot = lambda: (lambda a: (r.randrange(a[0] - 40, a[2] + 40), r.randrange(a[1] - 30, a[3] + 30)))(r.choice(FLIGHTS))      # noqa: E731
        for i in range(8):
            if r.random() < 0.4:
                a = L["EX5"] + 8 * i
                x, y = spot()
                w.wr(a, r.randrange(1, 9))                                  # (7 and 8: no picture)
                w.ww(a + 2, x)
                w.ww(a + 4, y)
        for k in range(5):
            a = L["fo_blk"] + L["SL_LEN"] * k
            x, y = spot()
            w.wr(L["LF_RAM"] + k, r.random() < 0.7)
            w.ww(a + E["x"], x)
            w.ww(a + E["y"], y)
            w.wr(a + E["hid"], r.random() < 0.15)
            w.wr(a + E["dead"], r.random() < 0.15)
            w.wr(a + E["flash"], r.choice((0, 0, 1, 3)))
            w.wr(a + E["face"], max(0, k - 3))
            w.wr(a + E["frame"], r.randrange(1, 3) if k > 2 else r.randrange(0, 5))
        return w

    def test_against_the_rules(self):
        r, seen, told = random.Random(1), [0] * 4, 0
        for n in range(1500):
            w, per = self.state(r), r.randrange(1, 4)
            c = self.cpu(w, per)
            c.call(self.g["m4_l4"])
            c.call(self.g["m4_l4h"])
            got, want = self.behind(c, w, per), self.c.objects(w)
            self.assertEqual(got, want, n)
            self.assertEqual(w.rd(self.g["m5_bh"]), per * len(want))
            for q in want:
                seen[q[3]] += 1
            if want:                                                        # a flight's depth read wrong must show
                bad = [q[:] for q in want]
                bad[r.randrange(len(bad))][3] ^= 2
                told += got != bad
        self.assertTrue(min(seen) > 50 and told > 1000, (seen, told))


class Shots(Case):
    def test_weapons_2_and_3(self):
        r, L, n = random.Random(2), self.L, 0
        for _ in range(1500):
            w = self.world()
            for i in range(L["NSHOTS"]):
                a = L["shots"] + L["SHOT_LEN"] * i
                w.wr(a, r.choice((0xFF, r.randrange(0, 8), r.randrange(8, 16), r.randrange(16, 32), r.randrange(48, 64))))
                w.ww(a + 2, r.randrange(200, 1600))
                w.ww(a + 5, r.randrange(300, 1000))
                w.wr(a + 7, r.randrange(0, 60))
            c = self.cpu(w)
            c.call(self.g["H4_SH"])
            got, want = [q[:4] for q in c.log], [[*q[:3], q[3] & 1] for q in self.c.objects(w)]           # (their depth: m4_endh's, tests/test_nf2.py)
            self.assertEqual(got, want)
            n += len(want)
            if want:
                self.assertNotEqual([[q[0] + 1, *q[1:]] for q in got], want)
        self.assertGreater(n, 1000)

    def test_map_1s_drawer_keeps_weapons_0_and_1(self):
        w = self.world()
        for code in range(256):
            w.wr(0xC800, code)
            c = self.cpu(w)
            c.ix = 0xC800
            c.call(self.g["h5_osh"])
            self.assertEqual(not c.cf, code < 8 or 16 <= code < 48, code)
            self.assertEqual(c.r["A"], code)


class Place(Case):
    """a record's pieces on the screen (msx/v9k/v9mach5.asm h5_pr: two sums of bytes, or the long way) against the rule itself"""

    def draw(self, r, x, y, pieces, odd, long=False, spoil=None, n0=0):
        """the table's entries and the lines counted, of an object at (x, y) whose PIECES are (word, dx, dy)"""
        w, g = self.world(), self.g
        w.wr(g["v9_npic"], 2 + odd)
        w.wr(g["nsat"], n0)
        w.ww(g["ax16"], x & 0xFFFF)
        w.ww(g["ay16"], y & 0xFFFF)
        at = 0xC800
        for i, (word, dx, dy) in enumerate(pieces):
            for k, v in enumerate((word & 255, word >> 8, dx & 255, dy & 255)):
                w.wr(at + 4 * i + k, v)
            w.wr(g["KEYMAP"] + (word & 0xFFF), 1 + ((word & 0xFFF) * 7 + 3) % 176)
        if spoil:
            w.wr(spoil[0], spoil[1])
        c, lines = self.cpu(w), []

        def top(cpu):
            self.assertEqual((cpu.r["A"], w.rd(g["nsat"])), (0, n0 + len(lines) + 1))
            lines.append(cpu.r["B"] - 16)

        def full(cpu):
            self.assertEqual(cpu.r["A"], cpu.r["B"])
            lines.append(cpu.r["B"])
        c.traps[g["X31_pr1"]], c.traps[g["X31_pr2"]] = full, top
        c.setp("HL", at)
        c.r["B"] = len(pieces)
        if long:
            w.ww(g["h5pj"] + 1, g["h5p1"])
        c.call(g["h5p1"] if long else g["X31_pr_1"])
        out = [tuple(w.rd(g["SATBUF"] + 4 * k + q) for q in range(4)) for k in range(n0, w.rd(g["nsat"]))]
        return out, lines, c.n

    def want(self, x, y, pieces, odd):
        out, lines = [], []
        for word, dx, dy in pieces:
            px, py = x + dx, y + dy
            if word >> 13 & 1 and not odd or not -16 < px < 256 or not -16 < py < 212:
                continue
            bank = {0: 2, 1: 3, 2: 1, 3: 0}[word >> 12 & 1 | word >> 13 & 2]
            out.append((py - 1 & 255, ((word & 0xFFF) * 7 + 3) % 176, px & 255, bank << 6 | (3 if px < 0 else 0)))
            lines.append(py)
        return out, lines

    def some(self, r):
        """an object near an edge more often than not"""
        x = r.choice((r.randrange(-130, 390), r.randrange(-20, 20), r.randrange(236, 276)))
        y = r.choice((r.randrange(-130, 340), r.randrange(-20, 20), r.randrange(192, 232)))
        return x, y, [(r.randrange(0xA00) | r.choice((0, 0x1000, 0x4000, 0x5000)) | (r.random() < 0.1) << 13, r.randrange(-128, 128), r.randrange(-128, 128))
                      for _ in range(r.randrange(1, 13))], r.randrange(2)

    def test_both_ways_against_the_rule(self):
        r, n = random.Random(5), 0
        for _ in range(4000):
            q = self.some(r)
            for long in (False, True):
                out, lines, _ = self.draw(r, *q, long=long)
                self.assertEqual((out, lines), self.want(*q), (q, long))
            n += len(out)
        self.assertGreater(n, 5000)
        man = [(k, dx, dy) for k, (dx, dy) in enumerate((x, y) for y in (-64, -48, -32, -16) for x in (-16, 0))]
        steps = [self.draw(r, 120, 150, man, 0, long=long)[2] for long in (False, True)]
        self.assertLess(steps[0], steps[1])

    def test_a_table_nearly_full_goes_the_old_way(self):
        g, w = self.g, self.world()
        for n0, b, old in ((100, 25, False), (100, 26, True), (125, 1, True), (0, 12, False)):
            w.wr(g["nsat"], n0)
            c, seen = self.cpu(w), []
            c.traps[g["X31_pr_1"] + 3] = lambda cpu: (seen.append(cpu.r["B"]), cpu.pop())
            c.traps[g["h5p1"]] = c.traps[g["h5f0"]] = lambda cpu: None
            c.setp("HL", 0xC800)
            c.r["B"] = b
            c.call(g["X31_pr_1"])
            self.assertEqual(seen, [b] if old else [], (n0, b))

    def test_a_sum_read_wrong_is_told(self):
        r, g, bad = random.Random(6), self.g, 0
        for _ in range(400):
            q = self.some(r)
            out = self.draw(r, *q, spoil=(g["h5f1"] + 5, 0xA8))                # (xor b for xor c: left or right of him forgotten)
            bad += out[:2] != self.want(*q)
        self.assertGreater(bad, 40)


class Queue(Case):
    """the new cells' copies (msx/v9k/v9mach5.asm h5_cq, h5_qs, h5_qw) with a V9990 that takes its time"""

    def copies(self, seed, spoil=None, busy=(0, 12), polls=True):
        """some hundred pictures' copies: ([asked for], [sent], the most that waited, how often the CPU had to wait)"""
        r, g, w = random.Random(seed), self.g, self.world()
        c, v9 = self.cpu(w), {"busy": 0, "waits": 0}
        asked, sent = [], []
        if spoil:
            w.wr(*spoil)

        def stat(port):
            self.assertEqual(port, g["V9_STAT"])
            v9["busy"] = max(0, v9["busy"] - 1)
            return 0xFE | (v9["busy"] > 0)

        def idle(_):
            v9["waits"] += v9["busy"] > 0
            v9["busy"] = 0

        def cut(_):
            self.assertEqual(v9["busy"], 0, "a command over one that runs")
            sent.append(w.m(g["CMDB"], 8))
            v9["busy"] = r.randrange(*busy)
        c.inp = stat
        c.traps[g["X31_ce_wait"]], c.traps[g["M5_CUT"]] = idle, cut
        most = 0

        def ask():
            q = bytes(r.randrange(256) for _ in range(8))
            w.raw[g["CMDB"]:g["CMDB"] + 8] = q
            asked.append(q)
            c.call(g["M5_CQ"])
        for _ in range(60):
            for _ in range(r.randrange(3)):                                 # outside a picture's objects: at once
                ask()
                self.assertEqual((len(sent), w.rd(g["m5_qn"])), (len(asked), 0))
            c.call(g["H4_TXT"])
            for _ in range(r.randrange(40)):
                if r.random() < 0.6:
                    ask()
                elif polls and w.rd(g["m5_qn"]) >= 2:                       # (a piece placed: h5po)
                    c.call(g["h5_qs"])
                n = w.rd(g["m5_qn"])
                most = max(most, n - 1)
                self.assertEqual(n - 1, len(asked) - len(sent))
            c.call(g["M5_QW"])
            self.assertEqual((w.rd(g["m5_qn"]), w.rd(g["m5_qh"]), v9["busy"]), (0, w.rd(g["m5_qt"]), 0))
            self.assertEqual(len(sent), len(asked))
        return asked, sent, most, v9["waits"]

    def test_in_order_and_none_lost(self):
        most = waits = 0
        for seed in range(12):
            asked, sent, m, v = self.copies(seed, busy=((0, 12), (0, 2), (20, 60))[seed % 3])
            self.assertEqual(sent, asked, seed)
            self.assertGreater(len(asked), 400)
            most, waits = max(most, m), max(waits, v)
        self.assertEqual(most, 15)                                          # (the sixteenth that waits sends the first: a ring of 16)
        self.assertGreater(waits, 60)

    def test_a_ring_that_passes_its_end_is_told(self):
        at = next(a for a in range(self.g["h5_cq"], self.g["h5_qs"]) if self.bytes(a, 2) == b"\xE6\x7F")
        with self.assertRaises(AssertionError):
            asked, sent, *_ = self.copies(2, (at + 1, 0xFF), (20, 60))
            self.assertEqual(sent, asked)

    def bytes(self, a, n):
        return next(d[a - p:a - p + n] for p, d in self.p37 if p <= a < p + len(d))


class Greens(Case):
    """the green copies that serve again (msx/v9k/v9pic4.asm q4g1 with V9R5): as long as the slot bears the copy's mark"""

    def setUp(self):
        self.w, g = self.world(), self.g
        rom = Path(f"{built()}.rom").read_bytes()
        self.w.raw[0xA000:0xC000] = rom[self.L["FAR41_BANK"] * 8192:][:8192]
        for s in range(176):                                                # every slot holds a key of its own, long shown
            self.w.ww(g["SLOTKEY"] + 2 * s, 0x300 + s)
            self.w.wr(g["SLOTPIC"] + s, 0)
        self.made = 0

    def green(self, pic, slot, code=2):
        """a hit's copy of SLOT's cell in the picture PIC: (its slot, made anew?)"""
        w, g, c = self.w, self.g, self.cpu(self.w)
        w.wr(g["v9_npic"], pic)
        w.wr(g["SLOTPIC"] + slot, pic)
        w.wr(g["G_ON"], 1)
        made = []
        c.traps[g["r0_csend"]] = lambda cpu: made.append(1)
        c.traps[g["r0_stkey"]] = lambda cpu: None
        c.r["C"], c.r["D"] = slot, code
        c.call(g["r4_grn"])
        self.assertEqual(c.cf, 0)
        self.assertEqual(w.rd(g["SLOTPIC"] + c.r["A"]), pic)
        self.assertEqual(w.rd(g["SLOTKEY"] + 2 * c.r["A"] + 1), 0xFF)
        return c.r["A"], bool(made)

    def test_it_serves_until_its_slot_is_taken(self):
        g, w = self.g, self.w
        at, new = self.green(10, 5)
        self.assertTrue(new)
        for pic in (11, 12, 15, 40, 41, 200):                               # many pictures later too
            self.assertEqual(self.green(pic, 5), (at, False), pic)
        other, new = self.green(201, 6)                                     # another cell has its own
        self.assertTrue(new and other != at)
        self.assertEqual(self.green(202, 5), (at, False))
        at, new = self.green(203, 5, 3)                                     # the same cell in another bank: a copy of its own, in the same entry
        self.assertTrue(new)
        self.assertEqual(self.green(204, 5, 3), (at, False))
        w.ww(g["SLOTKEY"] + 2 * at, 0x7F0)                                  # a key took the slot (slot_of's so_new): made again
        w.wr(g["SLOTPIC"] + at, 204)
        again, new = self.green(205, 5, 3)
        self.assertTrue(new and again != at)
        self.assertEqual(self.green(230, 5, 3), (again, False))


class Fire(Case):
    """the sniper's fireballs (msx/v9k/v9mach5.asm m5_ball), over pictures in a row of one to three ticks"""

    def run_of(self, seed, spoil=0):
        r, L, g = random.Random(seed), self.L, self.g
        w = self.world()
        chk, balls, tick = self.c, {}, r.randrange(256)
        chk.born = {}
        vel = {}
        seen, wrong = {"fire's flash": 0, "fireball": 0, "spark": 0}, 0
        for pic in range(3, 400):                                           # (the round's first picture has none)
            w.n = pic
            w.wr(g["v9_npic"], pic)
            old = set(balls)
            for k in range(r.choice((1, 1, 2, 3)), 0, -1):
                tick += 1
                for i in list(balls):
                    b = balls[i]
                    if b["sp"]:
                        b["sp"] += 1
                        if b["sp"] > 5:
                            del balls[i]
                    elif b["n"] > 60:                                       # (out of the window long before its first tick's byte comes round)
                        del balls[i]
                    elif r.random() < 0.02:
                        b["sp"] = 1
                    else:
                        b["n"] += 1
                if r.random() < 0.25 and len(balls) < 19:
                    i = next(j for j in range(20) if j not in balls)
                    if not (i in old and k == 3):                           # (a place free and taken again within the first of three ticks)
                        d = r.randrange(0, 9)
                        vel.setdefault(d, (r.randrange(-0x700, 0x700), r.randrange(-0x700, 0x700)))
                        balls[i] = {"d": d, "n": 1, "x": r.randrange(300 << 8, 1500 << 8), "y": r.randrange(300 << 8, 900 << 8), "sp": 0}
            w.wr(L["cr_tk"], tick)
            for i in range(20):
                a = L["eb_tab"] + 16 * i
                b = balls.get(i)
                w.wr(a, 3 if b else 0)
                if b:
                    vx, vy = vel[b["d"]]
                    x, y = b["x"] + b["n"] * vx, b["y"] + b["n"] * vy
                    w.wr(a + 1, b["d"])
                    for k, v in ((2, x), (5, y)):
                        w.raw[a + k:a + k + 3] = (v & 0xFFFFFF).to_bytes(3, "little")
                    w.ww(a + 8, vx & 0xFFFF)
                    w.ww(a + 10, vy & 0xFFFF)
                    w.wr(a + 12, b["sp"])
                    w.wr(a + 13, min(b["n"] - 1, 2))
            c = self.cpu(w)
            for i in reversed(range(20)):                                   # (nf8: msx/v9k/v9r5.asm m4_bul, from the last slot)
                if w.b(L["eb_tab"] + 16 * i):
                    c.ix = L["eb_tab"] + 16 * i
                    c.call(g["H4_EB"])
                    self.assertEqual(c.ix, L["eb_tab"] + 16 * i)
            before = dict(chk.seen)
            want = [[n, x & 0xFFFF, y & 0xFFFF, f & 1] for n, x, y, f in chk.objects(w)]
            for k in seen:
                seen[k] += chk.seen[k] - before.get(k, 0)
            got = [q[:4] for q in c.log]
            if spoil and got:
                got[-1][0] += spoil
            wrong += got != want
        return wrong, seen

    def test_picture_after_picture(self):
        for seed in range(6):
            wrong, seen = self.run_of(seed)
            self.assertEqual(wrong, 0, seed)
            self.assertGreater(min(seen.values()), 20, seen)
        self.assertGreater(self.run_of(0, 1)[0], 100)


class Held(Case):
    def test_every_way(self):
        L, g, c0 = self.L, self.g, self.c
        n, high = 0, 0
        for w0 in (0, 1, 2, 0xFF):
            for rdir in range(8):
                for walk in range(4):
                    for hurt in (0, 1, 4, 5, 9):
                        for invul, pic, hold in ((0, 2, 0), (9, 2, 0), (9, 3, 0), (9, 3, 1)):
                            for dy in (40, 108, 109, 180):
                                w = self.world()
                                w.n = pic
                                w.wr(g["v9_npic"], pic)
                                for k, v in (("r_state", 3), ("r_body", 0x1C), ("ST3_W", w0), ("r_dir", rdir), ("r_walk", walk), ("r_invul", invul), ("V9_HOLD", hold)):
                                    w.wr(L[k] if k in L else g[k], v)
                                w.wr(0x3900 + c0.hurt9, hurt)
                                w.ww(L["rx"], 531)
                                w.ww(L["ry"], 624)
                                w.ww(g["camyw"], 624 - dy)
                                c = self.cpu(w)

                                def count(cpu, v=hurt):
                                    cpu.r["A"] = v
                                c.traps[g["X31_orb_hurt"]] = count
                                c.call(g["H4_ROB"])
                                self.assertEqual(c.cf, 1)                   # (nobody else draws him)
                                want = c0.robocop(w)
                                got = [[q[0], q[1], q[2], int(c.g_on[i] == 1)] for i, q in enumerate(c.log)]
                                self.assertEqual(got, want, (w0, rdir, walk, hurt, invul, pic, hold))
                                if want:
                                    up = c.g_on[0] == 0x80
                                    self.assertEqual(up, hurt < 5 and dy < c0.o["N3_TMAP_Y"] + 64)
                                    high += up
                                self.assertEqual(w.rd(g["G_ON"]), 0)
                                n += len(want)
        self.assertTrue(n > 1000 and high > 100, (n, high))

    def test_free_he_is_the_others(self):
        for state, body in ((0, 0xFF), (0, 0x1C), (1, 0xFF), (3, 0xFF), (3, 0x20), (6, 0x1C)):
            w = self.world()
            w.wr(self.L["r_state"], state)
            w.wr(self.L["r_body"], body)
            c = self.cpu(w)
            c.call(self.g["H4_ROB"])
            self.assertEqual((c.cf, c.log), (0, []), (state, body))


class Solids(Case):
    def test_which_are_asked_for(self):
        r, L, g = random.Random(3), self.L, self.g
        for _ in range(600):
            w, n = self.world(), r.randrange(1, 18)
            cx, cy = r.randrange(256, 1537), r.randrange(292, 692)
            w.ww(g["camxw"], cx)
            w.ww(g["camyw"], cy)
            want = []
            for i in range(n):
                x = r.choice((cx + r.randrange(-80, 340), r.randrange(256, 1700), cx - 64, cx - 65, cx + 319, cx + 383, cx + 384))
                y = r.choice((cy + r.randrange(-60, 240), r.randrange(300, 1000), cy - 48, cy - 49))
                a = L["PAL_RAM"] + L["SDR_OBJ"] + 16 * i
                w.ww(a + L["SO_X"], x)
                w.ww(a + L["SO_Y"], y)
                if -64 <= x - cx < 320 and -48 <= y - cy < 464:
                    want.append((i, a))
            c = self.cpu(w)
            got = []
            c.traps[0xB123] = lambda cpu: got.append((cpu.r["C"], cpu.ix))
            c.r["A"] = n
            c.setp("HL", 0xB123)
            c.call(g["M5_SO"])
            near = [q for q in got if q[0] in {i for i, _ in want}]
            self.assertEqual(near, want)                                    # everyone near the window, once, in order
            for i, a in got:                                                # and nobody far from it
                self.assertTrue(-64 <= w.w(a + L["SO_X"]) - cx < 384 and -48 <= w.w(a + L["SO_Y"]) - cy < 464 + 256, (i, cx, cy))


class Scene(Case):
    def test_its_own_two_colours(self):
        g, w = self.g, self.world()
        w.raw[0xC900:0xC950] = bytes(range(1, 81))
        c = self.cpu(w)
        c.setp("HL", 0xC900)
        before = bytes(w.raw)
        c.call(g["M5_MID"])
        at, o = g["SWRAM"] + self.c.o["N3_SC_MIDAT"], self.c.o["N3_SC_MID"]
        self.assertEqual(w.m(at, 6), bytes(range(1 + o, 7 + o)))
        self.assertEqual([a for a in range(0x10000) if w.raw[a] != before[a] and not at <= a < at + 6 and not 0xEFF0 <= a < 0xF000], [])


class Checker(Case):
    """tools/v9k/nf4/n4chk.py on a run of two pictures made from its own model"""

    def record(self, w, table=None, spoil=None):
        """a run's folder with w's picture: TABLE(entries) may spoil the machine's side"""
        c, L = self.c, self.L
        c.born, c.tk, c.tkp, c.last, c.next, c.letters, c.who5 = {}, (0, 0), -1, False, {}, {}, {}
        cam = (w.w(L["cam_x"]) + 256, w.w(L["cam_y"]))
        objs = c.objects(w)
        sat, key, cnt = bytearray(512), [0] * 256, [0] * 256
        hud = c.d.hud({"cam": list(cam), "text": c.text(w), "objs": []})
        ent = [(x, y, 0xFF00 + i & 0xFFFF, 0, 0) for i, (x, y, _) in enumerate(hud)]
        for n, x, y, f in objs:
            his = isinstance(n, str) or c.d.his(n)
            for q in c.pieces(n, x - cam[0], y - cam[1] - 36, 0):
                up = q[3] == 2 and not f & 1 and q[1] < c.o["N3_TMAP_Y"] and his
                ent.append((q[0], q[1], 0xFF00 + len(ent) if f & 1 or up else q[2], 2 if f & 1 else 1 if up else q[3], f >> 1 & 1))
        nhud = len(hud)
        if table:
            ent = table(ent, nhud)
        for i, (x, y, k, bank, deep) in enumerate(ent):
            sat[4 * i:4 * i + 4] = bytes([y - 1 & 255, i, x & 255, bank << 6 | deep << 5 | (x >> 8 & 3)])
            key[i] = k & 0xFFFF
            for ln in range(max(0, y), min(212, y + 16)):
                cnt[ln] += 1
        page = bytearray(256)
        page[0x15] = len(ent)
        return struct.pack("<256H", *key) + bytes(sat) + bytes(page) + bytes(cnt)

    def judge(self, w, end, spoil=None):
        with tempfile.TemporaryDirectory() as d:
            with open(Path(d) / "j4.bin", "wb") as f:
                for n in (w.n, w.n + 2):
                    z = zlib.compress(w.m(0xC000, 0x4000) + w.m(0, 256) + w.m(0x1B80, 128) + w.m(0x3900, 256) + end)
                    f.write(b"J4P1" + struct.pack("<Hidd", n, len(z), 1.0 * n, 1.0 * n + 0.01) + z)
            c = self.n4chk.Check(d, str(built()), spoil)
            c.run()
            return dict(c.err)

    def picture(self):
        w, L, E = self.world(), self.L, self.c.en
        w.ww(L["cam_x"], 256)
        w.ww(L["cam_y"], 512)
        w.ww(L["rx"], 531)
        w.ww(L["ry"], 624)
        for k, v in (("r_state", 3), ("r_body", 0x1C)):
            w.wr(L[k], v)
        for k, x in ((3, 503), (4, 559)):
            a = L["fo_blk"] + L["SL_LEN"] * k
            w.wr(L["LF_RAM"] + k, 1)
            w.ww(a + E["x"], x)
            w.ww(a + E["y"], 623)
            w.wr(a + E["face"], k - 3)
            w.wr(a + E["frame"], 2)
        a = L["EX5"]
        w.wr(a, 2)
        w.ww(a + 2, 640)
        w.ww(a + 4, 700)
        a = L["shots"]
        w.wr(a, 9)
        w.ww(a + 2, 580)
        w.ww(a + 5, 590)
        return w

    def test_a_right_picture_passes_and_each_fault_is_told(self):
        w = self.picture()
        self.assertEqual(self.judge(w, self.record(w)), {})
        for what in ("depth", "place", "order", "held", "clamp", "weapon"):
            self.assertNotEqual(self.judge(w, self.record(w), what), {}, what)
        tables = {
            "one entry left out": lambda t, h: t[:h + 3] + t[h + 4:],
            "one too many": lambda t, h: t + [t[-1]],
            "two changed places": lambda t, h: t[:h] + [t[h + 1], t[h]] + t[h + 2:],
            "a pixel off": lambda t, h: t[:-1] + [(t[-1][0] + 1, *t[-1][1:])],
            "another cell": lambda t, h: t[:-1] + [(*t[-1][:2], t[-1][2] ^ 1, *t[-1][3:])] if t[-1][2] < 0xFF00 else t[:h] + [(*t[h][:2], t[h][2] ^ 1, *t[h][3:])] + t[h + 1:],
            "another bank": lambda t, h: t[:-1] + [(*t[-1][:3], t[-1][3] ^ 1, t[-1][4])],
            "its depth": lambda t, h: t[:-1] + [(*t[-1][:4], t[-1][4] ^ 1)],
        }
        for what, f in tables.items():
            self.assertNotEqual(self.judge(w, self.record(w, f)), {}, what)
        end = bytearray(self.record(w))
        end[1280 + 100] += 1
        self.assertIn("LINECNT is not the table's", self.judge(w, bytes(end)))


@unittest.skipUnless(built(), "no build tree")
class RulesPage(unittest.TestCase):
    """round 5's ticks in the mapper's segment 15 (msx/v9k/v9rul5.inc; tools/v9k/rul4.py; round 4's: tests/test_jy10.py)"""
    @classmethod
    def setUpClass(cls):
        pre = built()
        cls.rom = Path(f"{pre}.rom").read_bytes()
        cls.lab = {n: rul4.labels(f"{pre}.far{n}.labels") for n in (2, 10, 17, 18, 43, 44)}
        cls.bank = {n: v[f"FAR{n}_BANK"] for n, v in cls.lab.items()}
        end = cls.rom[cls.bank[43] * 8192:][:8192]
        cls.blob = end[int.from_bytes(end[-2:], "little") - 0xA000:-2]
        cls.recs, i, b = [], 0, cls.blob
        while b[i]:
            bk, src, ln, at, sub, n = b[i], *struct.unpack_from("<HHH", b, i + 1), b[i + 7], struct.unpack_from("<H", b, i + 8)[0]
            i, q, gaps = i + 10, -1, []
            while len(gaps) < n:
                q += b[i] or 255
                if b[i]:
                    gaps.append(q)
                i += 1
            cls.recs.append((bk, src + 0x2000, 16 * ln, at, sub, gaps))         # (its place in the bank at A000h)
        cls.spec, cls.eq = rul4.spec(rul4.SPEC5)
        cls.pcs = {}                                                            # {(bank, shift): [(from, up to)]}, by the labels
        for name, sh, x, y in cls.spec:
            n = int(name[3:])
            cls.pcs.setdefault((n, sh), []).append((cls.lab[n][x], cls.lab[n][y]))

    def test_the_pieces_lie_apart(self):
        self.assertEqual(len(self.recs), len(self.spec))
        taken = list(rul4.keeps(rul4.SPEC5))
        self.assertEqual([t[:2] for t in taken], [(0, 0x100), (0x2F80, 0x3000), (0x3902, 0x3904), (0x3FC0, 0x4000)])
        for bk, src, ln, at, sub, gaps in self.recs:
            self.assertEqual(src - at, sub << 8)
            self.assertLessEqual(src + ln, 0xC000)
            for a, b, what in taken:
                self.assertFalse(at < b and a < at + ln, f"{at:04X}h meets {what}")
            taken.append((at, at + ln, f"the piece at {at:04X}h"))
            self.assertLessEqual(at + ln, 0x4000)

    def test_every_byte_is_the_banks_or_a_moved_address(self):
        page = rul4.image(self.blob, self.rom)
        for bk, src, ln, at, sub, gaps in self.recs:
            own, got, here = self.rom[bk * 8192 + src - 0xA000:][:ln], page[at], set(gaps)
            same = [(s, s + n) for b, s, n, _, q, _ in self.recs if (b, q) == (bk, sub)]     # (a piece with another shift is another place)
            self.assertEqual(len(here), len(gaps))
            for k in range(ln):
                if k not in here:
                    self.assertEqual(got[k], own[k])
                    continue
                self.assertEqual(got[k], own[k] - sub)
                whole = any(a <= own[k] << 8 and (own[k] << 8) + 256 <= b for a, b in same)
                self.assertTrue(whole or any(a <= own[k - 1] | own[k] << 8 < b for a, b in same), f"{src + k:04X}h")

    def ways_in(self, change=lambda t: t):
        """every "label-RS.." of the sources that map 3 runs: those that miss their piece"""
        bad, seen = [], 0
        for f, own in (("v9k/v9gate5.asm", 43), ("far6.asm", 44), ("far44.asm", 44)):
            for ln in change((ROOT / "msx" / f).read_text()).splitlines():
                code = ln.split(";")[0]
                for m in re.finditer(r"\b(?:X(\d+)_)?(\w+)-(RS5_\w+|R4S|R4W)\b", code):
                    n = int(m[1] or own)
                    if m[2].startswith(("g8_", "r9_")):                     # (round 8's and 9's own gate, msx/v9k/v9gate8.inc and v9gate9.inc: tests/test_oc8.py)
                        continue
                    if m[3] == "R4W":
                        self.assertFalse(any(a <= self.lab[n][m[2]] < b for (k, _), v in self.pcs.items() if k == n for a, b in v), ln)
                        continue
                    sh, seen = self.eq["RS5_44" if m[3] == "R4S" else m[3]], seen + 1
                    if not any(a <= self.lab[n][m[2]] < b for a, b in self.pcs.get((n, sh), [])):
                        bad.append(ln.strip())
        return bad, seen

    def test_every_way_in_ends_in_its_piece(self):
        bad, seen = self.ways_in()
        self.assertEqual(bad, [])
        self.assertGreater(seen, 30)
        self.assertTrue(self.ways_in(lambda t: t.replace("X17_x_sb_tick-RS5_17", "X17_x_sb_tick-RS5_17B"))[0])
        self.assertTrue(self.ways_in(lambda t: t.replace("r5_spw-RS5_43", "r5_off-RS5_43"))[0])

    def test_page_1s_own_place(self):
        """t5_img stands behind the crowd's and the crane's code, before the fixed code's next routine, and FAR41 goes in and out by it"""
        L = self.lab[43]
        self.assertLessEqual(L["J6_AT"] + L["j6_end"] - L["j6_img"], L["T5_AT"])
        self.assertLessEqual(L["t5_e"], L["en_prep"])
        self.assertEqual((L["t4_15"], L["t4_09"]), (L["T5_15"], L["T5_09"]))
        src = (ROOT / "msx/v9k/v9map5.asm").read_text()
        self.assertRegex(src, r"(?m)^r5t_lcl: call T5_09\b.*\n\s+call r4_lcl\n\s+jp T5_15$")


class PageList(unittest.TestCase):
    """tools/v9k/nf4/p0list.py: what a tick of round 5, or of round 7 (om4) or 8 (oc4), can reach that touches page 0"""
    def unknown(self, src, rnd=5):
        m = load("p0list", ROOT / "tools/v9k/nf4/p0list.py")
        try:
            g, seen, hits = m.run(src, ROOT / "Makefile", BUILD, rnd=rnd)
        except m.NoBuild as e:
            self.skipTest(str(e))
        gate = sum(1 for k in seen if k[0] == m.TYPE5)
        self.assertGreater(gate, 180)                           # (the round's own code: it is found by its places in RAM, J5_SP and the rest)
        return len(seen), {f"{k[0]} {k[1]}" for k, v in hits.items() if m.why(k, v) is None}, [k[1] for k in g.wrapped]

    def faulty(self, name, old, new):
        """the sources with one place of a file changed"""
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        out = Path(d.name) / "msx"
        shutil.copytree(ROOT / "msx", out)
        s = (out / name).read_text()
        self.assertEqual(s.count(old), 1, old)
        (out / name).write_text(s.replace(old, new))
        return out

    def test_every_one_is_known(self):
        for rnd, least in ((5, 3000), (7, 2700), (8, 2700)):
            n, unknown, wrapped = self.unknown(ROOT / "msx", rnd)
            self.assertGreater(n, least, rnd)
            self.assertEqual(unknown, set(), rnd)
            self.assertEqual(sorted(wrapped), ["r5t_lcl", "r7t_lcl", "t5_ec"], rnd)

    def test_one_build_is_read_the_newest(self):
        m = load("p0list", ROOT / "tools/v9k/nf4/p0list.py")
        with tempfile.TemporaryDirectory() as d:
            rom = Path(d) / "rom"
            rom.mkdir()
            run = lambda: m.Graph(ROOT / "msx", ROOT / "Makefile", Path(d))
            self.assertRaisesRegex(m.NoBuild, "no ROM with its labels", run)            # (a fresh clone)

            def build(stem, at, **banks):
                for name, text in {"rom": "", "labels": "tk_go:\tequ $8000\n", **{f"{b}.labels": s for b, s in banks.items()}}.items():
                    f = rom / f"{stem}.{name}"
                    f.write_text(text)
                    os.utime(f, (at, at))
            build("game_v9k_test56_d4", 1e9, far43="t4_09:\tequ $A100\n", far22="old_one:\tequ $A200\n")
            self.assertRaisesRegex(m.NoBuild, "game_v9k_test56_d4.rom, the newest build, is older than these sources", run)     # (old builds alone)
            build("game_v9k_test44", 1.1e9, far22="old_one:\tequ $A200\n")                # (a bank that a later build of that name has no more)
            build("game_v9k_test44", 1.2e9, far43="".join(f"{n}:\tequ $A000\n" for n in sorted(m.WAYS)))
            os.utime(rom / "game_v9k_test44.far22.labels", (1.1e9, 1.1e9))
            (rom / "game_v9k_test44_d4_cheat.rom").write_text("")                       # (no labels: not a build to read)
            self.assertEqual(m.newest(Path(d)).name, "game_v9k_test44.rom")
            v = m.values(m.newest(Path(d)))
            self.assertEqual({b: set(x) for b, x in v.items()}, {"": {"tk_go"}, "FAR43": m.WAYS})

    def test_stage_clears_letters_without_the_pictures_page_are_told(self):
        _, unknown, _ = self.unknown(self.faulty("v9k/v9gate5.asm", "t5_ec:  call t4_09 ", "t5_ec:  nop "))
        self.assertIn("FAR34 sc_arm", unknown)

    def test_a_byte_of_the_pictures_page_in_the_gate_is_told(self):
        _, unknown, _ = self.unknown(self.faulty("v9k/v9gate5.asm", "        ld (G5_RX0),hl", "        ld (V9P_HUDC),hl"))
        self.assertEqual(unknown, {"FAR43 g5u1"})
        _, unknown, _ = self.unknown(self.faulty("v9k/v9gate5.asm", "        ld (G5_RX0),hl", "        ld (V9P_HUDC),hl"), 7)
        self.assertEqual(unknown, {"FAR47 g5u1"})
        _, unknown, _ = self.unknown(self.faulty("v9k/v9gate8.inc", "g8a1:   ld (G8_FY),de", "g8a1:   ld (V9P_HUDC),de"), 8)
        self.assertEqual(unknown, {"FAR51 g8a1"})


@unittest.skipUnless(np is not None, "no numpy")
class Rows(unittest.TestCase):
    def test_frames_in_a_row_keep_their_pictures_order(self):
        sys.path.insert(0, str(ROOT / "tools/v9k/nf4"))
        import n4chk
        seq = [(k / 60, 100 + k // 2) for k in range(80)] + [(5 + k / 60, 300 + k // 2) for k in range(40)]      # (two rows, a gap between)
        self.assertEqual(n4chk.order(seq), (118, 0, 0))
        self.assertEqual(n4chk.order(seq[:20] + [(seq[20][0], 105)] + seq[21:]), (118, 1, 1))
        self.assertEqual(n4chk.order([(t, n + (n > 120)) for t, n in seq]), (118, 0, 1))


class Pace(unittest.TestCase):
    def test_the_slowest_seconds_and_the_places(self):
        m = load("n4pace", ROOT / "tools/v9k/nf4/n4pace.py")
        t, ev = 0.0, []
        for i in range(900):
            ev.append(t)
            t += 1 / 15 if 300 <= i < 400 else 1 / 30
        rate, at = m.slowest(ev)
        self.assertAlmostEqual(rate, 15, delta=0.3)
        self.assertAlmostEqual(at, 10, delta=0.4)
        self.assertGreater(m.slowest([k / 30 for k in range(900)])[0], 29.5)
        self.assertEqual([m.place(*q) for q in ((384, 992), (700, 900), (300, 752), (700, 752), (900, 640), (1100, 600), (1600, 480), (480, 700))],
                         ["street", "flight 1", "floor 752 left", "floor 752 right", "flight 5", "flight 6", "roof 480", "in the air"])


del Case                                                                    # (it holds no test of its own)

if __name__ == "__main__":
    unittest.main()
