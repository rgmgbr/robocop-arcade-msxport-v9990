"""Step EQ1 (2026-12-21): the windows, the texts and the set-ups of rounds 2, 4 and 5 work the V9990 as round 1 does (docs/HW_V9990.md). The newest build's code
is run in a small Z80 (tools/v9k/nf0/z80mini.py) with a model of the chip: its registers, its memory, its commands, and the engine's CE bit, which stays 1
until it has been asked for. Test ROM 59's build is refused by every test here (HS1_BUILD names a build; the older code's own names are known).

- the backdrop of the black before a round's first picture is an entry that is black on that map (round 1's 17 is a red on the others);
- round 2's windows read a row of names whole: no command running, an address of its own (rule 10), and compose the picture that the names ask for;
- the display comes on after the black fill's end; after a text it has been off for a whole frame before the page changes;
- after a closing's display-off the frame it came in is let to its end before the names change;
- the shutters' pen goes through the blank's run, put there in the frame before: no palette byte is written while the border is drawn, and none comes late;
- the closing of rounds 2 and 5 is asked for as early as its set-up takes, and its sound is heard without an OPL4 too."""
import os
import random
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = Path(os.environ.get("BUILD") or ROOT / "build")
sys.path[:0] = [str(ROOT / "tools/v9k/nf0")]
import z80mini  # noqa: E402

DATA, PAL, REG, SEL, STAT, INT = 0x60, 0x61, 0x63, 0x64, 0x65, 0x66


def newest():
    """the prefix of the build that HS1_BUILD names, or of the newest one with its label files, or None"""
    if os.environ.get("HS1_BUILD"):
        return os.environ["HS1_BUILD"]
    p = [q for q in (BUILD / "rom").glob("game_v9k*.code.bin") if Path(str(q)[:-9] + ".labels").exists() and Path(str(q)[:-9] + ".far41.bin").exists()]
    return str(max(p, key=lambda q: q.stat().st_mtime))[:-9] if p else None


def labels(path):
    return {m[1]: int(m[2], 16) for m in re.finditer(r"^(\w+):\s+equ\s+\$([0-9a-fA-F]+)", Path(path).read_text(), re.M)}


class Chip:
    """The V9990 in P1 as these routines use it: P#3-P#6, the VRAM with its two addresses, LMMV and LMMM of 4-bit dots under the write mask. CE is 1 from a
    command's start until its second reading; what must wait for it, or needs an address of its own, is told in `bad`."""

    def __init__(self):
        self.ram, self.r, self.sel, self.inc = bytearray(0x80000), [0] * 64, 0, True
        self.busy, self.own, self.bad, self.log, self.reads, self.cmds = 0, False, [], [], 0, 0
        self.pal, self.vr = [], None

    def at(self, k):
        return self.r[k] | self.r[k + 1] << 8 | (self.r[k + 2] & 7) << 16

    def put(self, k, a):
        self.r[k], self.r[k + 1], self.r[k + 2] = a & 255, a >> 8 & 255, a >> 16 & 7

    def out(self, p, v):
        if p == SEL:
            self.sel, self.inc = v & 63, not v & 128
        elif p == REG:
            self.r[self.sel] = v
            self.log.append((self.sel, v))
            if self.sel in (3, 4, 5):
                if self.busy:
                    self.bad.append("a read address is set while a command runs")
                self.own = self.sel == 5
            if self.sel >= 32 and self.busy:
                self.bad.append("a command's register is written while one runs")
            if self.sel == 52:
                self.command()
            if self.inc:
                self.sel = self.sel + 1 & 63
        elif p == DATA:
            a = self.at(0)
            self.ram[a] = v
            self.put(0, a + 1)
        elif p == PAL:
            self.pal.append(v)

    def inp(self, p):
        if p == STAT:
            b = self.busy
            self.busy = max(0, self.busy - 1)
            vr = 0 if self.vr is None else self.vr.pop(0) if self.vr else 0
            return (1 if b else 0) | (0x40 if vr else 0)
        if p == DATA:
            self.reads += 1
            if self.busy:
                self.bad.append("a read while a command runs")
            if not self.own:
                self.bad.append("a read with no address of its own after a command")
            a = self.at(3)
            self.put(3, a + 1)
            return self.ram[a]
        return 0

    def word(self, k):
        return self.r[k] | self.r[k + 1] << 8

    def dot(self, x, y, v=None):
        a = (0x40000 if x >> 9 & 1 else 0) + (y & 2047) * 128 + ((x & 255) >> 1)
        if v is None:
            return self.ram[a] >> 4 if not x & 1 else self.ram[a] & 15
        self.ram[a] = self.ram[a] & 0x0F | v << 4 if not x & 1 else self.ram[a] & 0xF0 | v

    def command(self):
        sx, sy, dx, dy, nx, ny = (self.word(k) for k in (32, 34, 36, 38, 40, 42))
        op, lop = self.r[52] & 0xF0, self.r[45]
        nx, ny = nx or 2048, ny or 4096
        assert op in (0x20, 0x40) and lop == 0x0C and not self.r[44], (op, lop)
        assert self.word(46) == (0xFF00 if dx >> 9 & 1 else 0x00FF), "the write mask"
        fc = self.r[48] & 15
        for j in range(ny):
            for i in range(nx):
                self.dot(dx + i, dy + j, fc if op == 0x20 else self.dot(sx + i, sy + j))
        self.busy, self.own = 2, False
        self.cmds += 1


class Ram:
    def __init__(self):
        self.raw = bytearray(65536)

    def rd(self, a):
        return self.raw[a & 0xFFFF]

    def wr(self, a, v):
        self.raw[a & 0xFFFF] = v

    def word(self, a):
        return self.raw[a] | self.raw[a + 1] << 8

    def put(self, a, *w):
        for i, v in enumerate(w):
            self.raw[a + 2 * i:a + 2 * i + 2] = (v & 0xFFFF).to_bytes(2, "little")


class Cpu(z80mini.Z80):
    """z80mini with the block and register I/O, EXX left out"""

    def ed(self, op):
        if op in (0xB2, 0xB3, 0xA2, 0xA3):
            while True:
                a = self.pair("HL")
                if op & 1:
                    self.out(self.r["C"], self.m.rd(a))
                else:
                    self.m.wr(a, self.inp(self.r["C"]) & 255)
                self.setp("HL", a + 1)
                self.r["B"] = self.r["B"] - 1 & 255
                if op < 0xB0 or not self.r["B"]:
                    self.zf = 1
                    return
        elif op & 0xC7 == 0x41 and op != 0x71:
            self.out(self.r["C"], self.r[self.R[op >> 3 & 7]])
        elif op & 0xC7 == 0x40 and op != 0x70:
            self.put(op >> 3 & 7, self.inp(self.r["C"]))
        else:
            super().ed(op)


class Built(unittest.TestCase):
    def setUp(self):
        self.p = newest()
        if not self.p:
            self.skipTest("no build")
        self.lab, self.far, self.bin = labels(self.p + ".labels"), {}, {}
        for n in (2, 30, 34, 35, 37, 41):
            self.far[n], self.bin[n] = labels(f"{self.p}.far{n}.labels"), Path(f"{self.p}.far{n}.bin").read_bytes()
        self.v = {**self.far[31]} if 31 in self.far else {}

    def cpu(self, bank):
        """the bank's code at A000h over empty RAM, with a chip"""
        m, chip = Ram(), Chip()
        m.raw[0xA000:0xA000 + len(self.bin[bank])] = self.bin[bank]
        c = Cpu(m, chip.out)
        c.inp = chip.inp
        c.sp = 0xCFCE
        return c, m, chip


class Backdrop(Built):
    """msx/v9k/v9rset.asm v9s_round, whole, but for what fills the renderer's tables"""

    def run_map(self, st_map):
        c, m, chip = self.cpu(30)
        l30 = self.far[30]
        for k in ("rs_copy", "mp_set", "v9_mapset", "r0_camregs", "r0_objcar", "ovf_round", "r0_colsq", "r0_colsw", "sat_hide", "r0_scrollw", "map8", "r0_setil"):
            c.traps[l30.get(k, self.lab.get(k))] = lambda z: None
        m.raw[self.lab["st_map"]] = m.raw[l30["v9_map"]] = st_map
        c.call(l30["v9s_round"])
        return [v for r, v in chip.log if r == 15], chip.log, m.raw[l30["v9_r15"]]

    def test_the_black_before_a_round_is_black_on_its_map(self):
        for st_map, want in ((1, 17), (2, 0), (3, 0), (4, 0)):
            with self.subTest(st_map):
                r15, log, kept = self.run_map(st_map)
                self.assertEqual((r15, kept), ([want], want))
                self.assertLess(log.index((8, 2)), log.index((15, want)), "the display is not off yet")

    def test_the_round_starts_in_the_line_interrupts_order(self):
        log = self.run_map(2)[1]
        self.assertEqual(log[-2:], [(12, 0), (9, 3)])


class Compose(Built):
    """msx/v9k/v9text.asm m2_comp: C's or D's 212 lines from layer A's names, against the same picture made here"""

    def compose(self, line, x, y, names, seed):
        c, m, chip = self.cpu(34)
        l34, rnd = self.far[34], random.Random(seed)
        chip.ram[0:128 * 256] = rnd.randbytes(128 * 256)                    # (the patterns 0-1023: lines 0-255; C and D lie past them)
        for r in range(64):
            for k in range(64):
                a = 0x7C000 + r * 128 + 2 * k
                chip.ram[a:a + 2] = names[r][k].to_bytes(2, "little")
        m.raw[l34["nxreg"]], m.raw[l34["nxreg"] + 1] = x & 7, x >> 3        # (R#19, R#20)
        m.put(l34["M2_NYREG"], y)
        c.setp("HL", line)
        src = bytes(chip.ram)
        c.call(l34["m2_comp"])
        want = bytearray(128 * 212)
        d0, d1 = l34["M2_DPAT"], l34["M2_DEND"]
        for py in range(212):
            wy = y + py
            for px in range(256):
                wx = x + px
                n = names[wy >> 3 & 63][wx >> 3 & 63]
                if n and not d0 <= n < d1:
                    a = ((n >> 5) * 8 + (wy & 7)) * 128 + ((n & 31) * 8 + (wx & 7) >> 1)
                    v = src[a] >> 4 if not wx & 1 else src[a] & 15
                    want[py * 128 + (px >> 1)] |= v << (0 if px & 1 else 4)
        return chip, bytes(chip.ram[line * 128:(line + 212) * 128]), bytes(want)

    def names(self, rnd, d):
        """a page of names: a quarter of them none, D's own among them (left out by the compose)"""
        l34 = self.far[34]
        return [[rnd.choice((0, rnd.randrange(1, 1024), rnd.randrange(1, 1024), rnd.randrange(l34["M2_DPAT"], l34["M2_DEND"]) if d else 5)) for _ in range(64)] for _ in range(64)]

    def test_a_row_is_read_whole_and_the_picture_is_right(self):
        rnd = random.Random(59)
        for line, x, y in ((512, 0, 0), (256, 3, 5), (256, 253, 511), (512, 505, 300)):
            with self.subTest((line, x, y)):
                chip, got, want = self.compose(line, x, y, self.names(rnd, line == 256), x)
                self.assertEqual(sorted(set(chip.bad)), [])
                self.assertEqual(chip.reads % 128, 0, "not whole rows of 64 names")
                self.assertGreater(chip.cmds, 400)
                self.assertEqual(got, want)


class Windows(Built):
    def test_the_display_comes_on_after_the_fills_end(self):
        for bank, name in ((34, "fl_ton"), (37, "s4_don")):
            with self.subTest(name):
                c, m, chip = self.cpu(bank)
                self.assertIn(name, self.far[bank])
                c.traps[self.lab["fx_far"]] = lambda z: chip.log.append((8, z.r["C"]))     # (FAR30's vo_r8 by M2X_R8: R#8 = C)
                chip.busy = 5
                c.call(self.far[bank][name])
                self.assertEqual((chip.busy, chip.log), (0, [(8, 0x82)]))
        k = b"\x21" + self.far[34]["M2X_R8"].to_bytes(2, "little")
        self.assertEqual((self.bin[34].count(k), self.bin[37].count(k)), (0, 1), "a window puts the display on without asking for CE")

    def test_the_display_is_off_for_a_whole_frame_after_a_text(self):
        """fl_dofw: R#8 02h, then VR 0, 1, 0; and every text's end calls it before the page changes"""
        l34 = self.far[34]
        self.assertIn("fl_dofw", l34)
        c, m, chip = self.cpu(34)
        chip.vr = [0, 0, 1, 1, 0, 0, 1, 1, 0]
        c.call(l34["fl_dofw"])
        self.assertEqual((chip.log, chip.vr), ([(8, 2)], [0, 1, 1, 0]))
        chip.log, chip.vr = [], [1, 0, 1, 1, 0, 1]
        c.call(l34["fl_dofw"])
        self.assertEqual((chip.log, chip.vr), ([(8, 2)], [1]))
        a = l34["flg1"] - 0xA000
        k = b"\xCD" + l34["fl_step"].to_bytes(2, "little") + b"\xCD" + l34["fl_dofw"].to_bytes(2, "little")
        self.assertEqual(self.bin[34][a - 6:a], k)
        self.assertEqual(self.bin[34].count(k + b"\x21" + l34["r4_end35"].to_bytes(2, "little")), 1, "the clear's text of rounds 2, 4 and 5")
        for bank in (35, 41):
            with self.subTest(bank):
                c, m, chip = self.cpu(bank)
                got = []
                c.traps[self.far[bank]["r4_f34"]] = lambda z, got=got: got.append(z.pair("HL"))
                c.call(self.far[bank]["r4_text"])
                self.assertEqual(got[-3:], [l34[k] for k in ("fl_step", "fl_dofw", "fl_treg")])


class Pen(Built):
    """The shutters' pen (rule 7): the closings' first rows and the openings' end change the blank's run in RAM, never the palette itself"""
    BLANK = 0x3A80                                                          # (SWRAM: the blank's run; an entry's 3 bytes at + 3 n - 6)

    def pens(self):
        """bank, its two routines, the RAM that says which entry the pen is, that entry, the scene's record"""
        l34, l37 = self.far[34], self.far[37]
        yield 34, "m2", {l34["M2_SCNP"]: 0x9000}, 5, 0x9000
        yield 34, "m2", {l34["M2_SCNP"]: l34["VN_M2REC"]}, 10, l34["VN_M2REC"]
        for scene, pen in ((0, 7), (3, 3)):
            yield 37, "s4", {l37["X31_scn_ptr"]: 0x9000, l37["X31_scn_cur"]: scene, self.lab["st_map"]: 4}, pen, 0x9000

    def test_no_palette_byte_but_the_blanks_run(self):
        for bank, k, ram, pen, rec in self.pens():
            with self.subTest((k, pen)):
                c, m, chip = self.cpu(bank)
                self.assertEqual(self.far[bank].get("SWRAM", self.BLANK), self.BLANK)
                m.raw[self.BLANK:self.BLANK + 60] = bytes(range(1, 61))
                for a, v in ram.items():
                    m.put(a, v)
                m.raw[rec + 35:rec + 35 + 45] = bytes(range(101, 146))
                was, at = bytes(m.raw[self.BLANK:self.BLANK + 60]), 3 * pen - 6
                c.call(self.far[bank][k + "_kblk"])
                self.assertEqual((chip.pal, chip.log), ([], []), "written while the border is drawn")
                self.assertEqual(c.r["C"], 4 * pen)
                self.assertEqual(bytes(m.raw[self.BLANK:self.BLANK + 60]), was[:at] + bytes(3) + was[at + 3:])
                c.call(self.far[bank][k + "_krst"])
                self.assertEqual((chip.pal, chip.log), ([], []), "written while the border is drawn")
                self.assertEqual(bytes(m.raw[self.BLANK:self.BLANK + 60]), was[:at] + bytes(range(101 + 3 * pen - 3, 101 + 3 * pen)) + was[at + 3:])


class Stop(Exception):
    pass


class Order(Built):
    """The windows' steps in their order: every routine they call is a name in a list"""

    def trace(self, bank, start, names, setup=(), stop=None, a=0, clock=False):
        """START's calls, from A = a: the traps' names; a FAR30 export's by its M2X name, FAR58's two for the change of view by theirs (msx/v9k/v9winv.asm); R#8's values as
        they are written; ends at the trap `stop`; clock: the V9958's
        VBLs go on (vbl_count one more at every reading)"""
        c, m, chip = self.cpu(bank)
        lab, got = self.far[bank], []
        if clock:
            n, rd, vbl = [0], m.rd, self.lab["vbl_count"]

            def tick(at):
                if at == vbl:
                    n[0] += 1
                    return n[0] & 255
                return rd(at)
            m.rd = tick
        m2x = {v: k for k, v in lab.items() if k.startswith("M2X_")}
        view = {(lab["FAR58_BANK"], lab[k]): k for k in ("X58_ARM", "X58_OLD") if k in lab}

        def put(k):
            def f(z):
                got.append(k)
                if k == stop:
                    raise Stop
            return f

        def far(z):
            got.append(view.get((z.r["A"], z.pair("HL"))) or m2x.get(z.pair("HL"), "far"))
        for k in names:
            if k != start and k in lab or k == "map8":
                c.traps[lab.get(k, self.lab.get(k))] = put(k)
        c.traps[self.lab["fx_far"]] = far
        c.traps[self.lab["sfx"]] = lambda z: got.append(("sfx", z.r["A"], m.raw[self.lab["pcm_s"] + 14]))
        for at, v in setup:
            m.raw[at] = v
        chip.out0, out = chip.out, []

        def tap(port, v):
            if port == REG and chip.sel == 8:
                got.append(("R#8", v))
            chip.out0(port, v)
        c.out = tap
        c.r["A"] = a
        try:
            c.call(lab[start])
        except Stop:
            pass
        return got

    M2 = ("m2_vkeep", "m2_dshow", "m2_rows", "m2_dclr", "m2_rdyw", "m2_shf", "m2_blkw", "m2_kblk", "m2_krst", "m2_rap", "m2_phase", "m2_chv", "m2_chase", "m2_dclv", "m2_wadr",
          "m2_tsat", "fl_ton", "m2_van", "m2_vgrs", "m2_comp", "m2_dblk", "m2_msat")
    S4 = ("s4_rdyw", "s4_show", "s4_rows", "s4_rap", "s4_back", "s4_shf", "s4_kblk", "s4_krst", "s4_phase", "s4_wram", "s4_don", "s4_tsat", "s4_f34")

    def test_the_names_change_a_frame_after_the_closings_display_off(self):
        for bank, start, names, stop in ((34, "m2_lcl", self.M2, "m2_dclr"), (34, "m2_eclose", self.M2, "m2_dclr"), (37, "sh_lcl", self.S4, "s4_rap")):
            with self.subTest(start):
                got = self.trace(bank, start, names, stop=stop)
                self.assertEqual(got[-3:], [("R#8", 2), "M2X_FRAME", stop])

    def test_the_text_comes_a_frame_after_a_rounds_end(self):
        """the end of rounds 2, 4 and 5 (sh_end goes on at flg_e2 with the display off): a whole frame of the V9990's, then the text's page; round 1's as it was"""
        l34 = self.far[34]
        self.assertEqual(self.far[37]["X34_flg_e2"], l34["flg_e2"])
        for st_map, want in ((1, []), (2, ["fl_v9fr"]), (3, ["fl_v9fr"]), (4, ["fl_v9fr"])):
            with self.subTest(st_map):
                got = self.trace(34, "flg_e2", ("sc_rest", "fl_v9fr", "fl_tset"), [(self.lab["st_map"], st_map)], stop="fl_tset")
                self.assertEqual(got, ["sc_rest"] + want + ["fl_tset"])

    def test_the_pen_goes_into_the_run_a_frame_before(self):
        """black in the frame before the closing's first rows, the scene's in the frame before the switch, once that frame's own run is out; the switch itself is FAR34's own
        behind the wait (round 2) and the frame routine's in rounds 4 to 9: handed over before the wait, nothing written behind it but by a map before S9_FIRST (ot5)"""
        l37 = self.far[37]
        for bank, start, names, first, a in ((34, "m2_rows", self.M2, "m2_shf", 0), (37, "s4_rows", self.S4, "s4_shf", 0)):
            with self.subTest(start):
                got = self.trace(bank, start, names, a=a)
                wait = "m2_blkw" if bank == 34 else "s4_f34"
                self.assertEqual(got[:4], [wait, start[:3] + "kblk", "M2X_FRAME", first])
                self.assertEqual(got.count(first), 61)
                self.assertEqual(got.count(start[:3] + "kblk"), 1)
        for bank, start, names, k in ((34, "m2_sh0", self.M2, "m2_"), (37, "s4_sh0", self.S4, "s4_")):
            for life in (0, 1):
                with self.subTest((start, life)):
                    got = self.trace(bank, start, names, [(self.far[bank]["M2V_LIFE"], life)])
                    if bank == 34:
                        i = got.index("m2_rap")
                        self.assertEqual(got[i - 3:i], ["m2_blkw", "m2_krst", "M2X_FRAME"])
                    else:
                        i = got.index("X58_ARM")
                        self.assertEqual(got[i:i + 5], ["X58_ARM", "s4_f34", "s4_krst", "M2X_FRAME", "X58_OLD"])
                        self.assertEqual((got.count("X58_ARM"), got.count("X58_OLD"), got.count("s4_rap")), (1, 1, 0))
                    self.assertEqual("fl_ton" in got or "s4_don" in got, bool(life), "a new life's display comes on here, the round's is on")
        self.assertIn("m2_blkw", self.far[34])
        self.assertEqual(self.bin[37].count(b"\x21" + self.far[34]["m2_blkw"].to_bytes(2, "little") + b"\xCD" + l37["s4_f34"].to_bytes(2, "little")), 2)

    def test_the_texts_colours_wait_for_no_frame(self):
        """(hw61) GAME OVER's and READY?'s two colours, and the scene's own after READY?, each by itself in a line's blank (v9pal2.inc), the interrupts on round them; black
        goes out at once. (EQ1's form, both in one blank, waited for it with the interrupts off, up to a frame: an effect under way lost its refills)"""
        for bank, start, names, stop, want in (
                (34, "m2_over", self.M2 + ("fl_unhk", "fl_v9fr", "m2_ioff", "m2_rad", "v9_pald", "v9_2pal"), "m2_dblk", ["v9_pald", "v9_2pal"]),
                (37, "sh_over", self.S4 + ("s4_ioff", "s4_doff", "s4_rad", "s4_dnam", "s4_dblk", "s4_wt", "v9_pald", "v9_2pal", "s4_hsat"), "s4_hsat", ["v9_pald", "v9_2pal"]),
                (34, "m2_open", self.M2 + ("m2_ioff", "m2_ion", "map8", "m2_rad", "v9_pald", "v9_2pal"), "m2_sh0", ["v9_2pal", "m2_kblk", "v9_pald", "v9_2pal"]),
                (37, "sh_open", self.S4 + ("s4_ioff", "s4_ion", "map8", "s4_rad", "s4_dnam", "s4_dblk", "s4_c", "s4_msat", "s4_umap", "s4_hsat", "s4_wt", "v9_pald", "v9_2pal"), "s4_sh0",
                 ["v9_2pal", "s4_kblk", "v9_pald", "v9_2pal"])):
            with self.subTest(start):
                got = self.trace(bank, start, names + (stop,), stop=stop, clock=True)
                self.assertEqual([x for x in got if x in ("v9_pald", "v9_2pal", start[:3] + "kblk", "s4_kblk")], want)
                self.assertEqual(got[-1], stop)
        for bank in (34, 37):
            self.assertFalse({k for k in self.far[bank] if k in ("m2_palw", "s4_palw", "m2_pald", "s4_pald")})

    def test_game_overs_page_changes_a_frame_after_the_display_off(self):
        """D's names, its view and the pens: a whole frame of the V9990's after R#8's 02h, with the interrupts on (the tune), as after the texts;
        (hw61) and the bands' interrupts go off behind that frame: the picture is drawn in them until the chip takes the display's bit"""
        l34, l37 = self.far[34], self.far[37]
        for bank, start, names, first in ((34, "m2_over", ("fl_unhk", "fl_v9fr", "m2_ioff", "m2_rad"), "m2_rad"),
                                          (37, "sh_over", ("s4_wt", "s4_rdyw", "s4_f34", "s4_ioff", "s4_dnam"), "s4_dnam")):
            with self.subTest(start):
                got = self.trace(bank, start, names, stop=first)
                self.assertEqual(got[-4:], [("R#8", 2), *names[-3:]])
        w = lambda n: n.to_bytes(2, "little")
        self.assertEqual(self.bin[34].count(b"\xCD" + w(l34["fl_dofw"]) + b"\xF3\xCD" + w(l34["m2_ioff"])), 1)
        self.assertEqual(self.bin[37].count(b"\xCD" + w(l37["s4_doff"]) + b"\xFB\x21" + w(l34["fl_v9fr"]) + b"\xCD" + w(l37["s4_f34"]) + b"\xF3\xCD" + w(l37["s4_ioff"])), 1)

    def test_the_wait_for_the_frames_own_run(self):
        l34 = self.far[34]
        self.assertIn("m2_blkw", l34)
        for runs, vbl, after, want in ((1, 7, None, 1), (0, 8, None, 1), (0, 7, 50, 50), (0, 7, None, 8192)):
            with self.subTest((runs, vbl, after)):
                c, m, chip = self.cpu(34)
                m.raw[l34["hud_st"]], m.raw[l34["V9_VBL"]], m.raw[l34["M2V_T"]] = runs, vbl, 7
                looks, rd = [0], m.rd

                def look(a, m=m, looks=looks, after=after, rd=rd):
                    if a == l34["hud_st"]:
                        looks[0] += 1
                        if looks[0] == after:
                            m.raw[a] = 1
                    return rd(a)
                m.rd = look
                c.call(l34["m2_blkw"])
                self.assertEqual(looks[0], want)

    def test_the_closings_sound_takes_the_jingles_place(self):
        """rounds 2 and 5: the $30 finds the effects' one slot (no OPL4) with priority 0; round 4's end as test ROM 59's"""
        src = (ROOT / "msx/sound.asm").read_text()
        self.assertRegex(src, r"(?m)^PS_PRI:\s+equ 14\b")
        pri, st = self.lab["pcm_s"] + 14, self.lab["st_map"]
        for bank, start, names, st_map, want in ((34, "m2_rows", self.M2, 2, 0), (37, "s4_rows", self.S4, 3, 0), (37, "s4_rows", self.S4, 4, 3)):
            with self.subTest((start, st_map)):
                got = self.trace(bank, start, names, [(pri, 3), (st, st_map)])
                self.assertEqual([k for k in got if k[0] == "sfx"], [("sfx", 0x30, want)])
                got = self.trace(bank, start, names, [(pri, 3), (st, st_map)], a=3)
                self.assertEqual([k for k in got if k[0] == "sfx"], [], "a new life's $30 is asked before its rows")


class Blank(Built):
    """Round 2's rows of names that are written with the interrupts off, from the VI past line 227: the blank's line interrupt is served between two of them,
    so that its palette bytes go out in the blank (test ROM 59: after the last row, in the upper border, which is drawn)"""

    def rows(self, start, setup, at):
        """START with the line interrupt's flag up from the AT-th row on: the rows written when it is served, the chip"""
        c, m, chip = self.cpu(34)
        l34, got, done, inp, out = self.far[34], [], [0], chip.inp, chip.out

        def ports(p):
            if p == INT:
                return 2 if done[0] >= at and not got else 0
            return inp(p)

        def tap(p, v):
            out(p, v)
            if p == DATA and chip.at(0) & 127 == 64:
                done[0] += 1

        def irq(z):
            got.append(done[0])
            for k in ("BC", "DE", "HL"):
                z.setp(k, 0x5AA5)
            z.r["A"] = 0x33
        c.inp, c.out = ports, tap
        c.traps[l34["r0_irq"]] = irq
        c.traps[l34["m2_van"]] = lambda z: setattr(z, "zf", 0)
        for a, v in setup.items():
            m.put(a, v)
        chip.ram[0x7C000:0x80000] = b"\xEE" * 0x4000
        c.call(l34[start])
        return got, chip

    def test_the_closings_first_frame(self):
        l34 = self.far[34]
        got, chip = self.rows("m2_dnmk", {}, 3)
        self.assertEqual(got, [3], "served once, after the third row")
        for r in range(27):
            a = 0x7C000 + (28 + r) * 128
            self.assertEqual(chip.ram[a:a + 65], b"".join((l34["M2_DPAT"] + 32 * r + k).to_bytes(2, "little") for k in range(32)) + b"\xEE", r)

    def test_the_openings_end(self):
        l34 = self.far[34]
        got, chip = self.rows("m2_dclv", {l34["M2_NYREG"]: 28 * 8, l34["m2_cha"]: 28 | 28 << 8}, 2)
        self.assertEqual(got, [2])
        for r in range(28, 55):
            a = 0x7C000 + r * 128
            self.assertEqual(chip.ram[a:a + 65], bytes(64) + b"\xEE", r)

    def test_no_interrupt_due(self):
        for start in ("m2_dnmk", "m2_dclv"):
            got, chip = self.rows(start, {self.far[34]["M2_NYREG"]: 28 * 8, self.far[34]["m2_cha"]: 28 | 28 << 8}, 99)
            self.assertEqual(got, [])


class Closing(Built):
    """msx/far2.asm ecl_v9: with STAGE CLEAR's jingle the closing is asked for as much earlier as its set-up takes"""

    def test_the_shift_by_the_map(self):
        l2 = self.far[2]
        got = {}
        for st_map in (1, 2, 3, 4):
            c, m, chip = self.cpu(2)
            asked = []
            c.traps[self.lab["sfx"]] = lambda z, asked=asked: asked.append(z.r["A"])
            c.traps[self.lab["fx_far"]] = lambda z: None
            m.raw[self.lab["st_map"]] = st_map
            m.put(self.lab["clr_vt"], 224)
            c.r["A"] = 0x4A
            c.call(l2["ecl_v9"])
            self.assertEqual(m.word(self.lab["clr_vt"]), 224)
            c.r["A"] = 0x3B
            c.call(l2["ecl_v9"])
            self.assertEqual(asked, [0x4A, 0x3B])
            got[st_map] = m.word(self.lab["clr_vt"]) - 224
        self.assertEqual(got[1], 28)
        self.assertEqual(got[4], 0, "round 4's end is the arrest, with its own clock")
        self.assertTrue(10 <= got[2] <= 28 and 5 <= got[3] <= 28, got)


if __name__ == "__main__":
    unittest.main()
