"""Step nf0 (2026-12-19): the ROM's room for round 5 (docs/ROM_BUDGET.md). Each check is shown to fail on a wrong input.

- tools/mkrom.py's lists: --fill puts a blob in free banks side by side and refuses a piece too many, a bank that is not empty, a far bank's
  wrong number, and a bank whose first 64 bytes a sound reads (round 4's 0Eh ends there) unless they stay 0; --tail lays streams
  over the last 2 KiB of the effects' banks without a gap, and refuses a byte too many, a byte that is not empty, a bank under
  the SCC's registers; --later keeps a blob's banks as room;
- msx/v9k/v9tail.asm in a small Z80 (tools/v9k/nf0/z80mini.py): every stream right wherever the banks' ends cut it, read only where the streams
  lie, page 1 and the interrupts as the loader needs them; a wrong loader is noticed;
- the Makefile: a map taken out of V9LATER has its far bank and its lists in the ROM again; tools/stublint.py follows."""
import random
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/v9k/nf0")]
import mkrom  # noqa: E402
import z80mini  # noqa: E402
import zx0  # noqa: E402

BANK = 0x2000
FREE = {46, 48, 52, 159, 213, 223, 224, 225, 226, 227, 254}      # the free banks of this step's build; 159's head is a sound's
HOLED = frozenset({159})
SHORT = {254: 0x1FF0}                                            # msx/guard.asm's tag is at its end
CODE = 1                                                         # (code: its length is not known yet)


class Fills(unittest.TestCase):
    """--fill, --fill64: the place of each"""

    def place(self, *items):
        return mkrom.place_fills(items, FREE, HOLED, SHORT)

    def test_round_5s_lists(self):
        at, left = self.place(("FAR41", CODE, False), ("FAR42", CODE, False), ("V9H3", 40803, False), ("FAR43", CODE, True), ("FAR44", CODE, False))
        self.assertEqual(at, {"V9H3": 223, "FAR43": 159, "FAR41": 46, "FAR42": 48, "FAR44": 52})      # the long one side by side, the zeros first to 159
        self.assertEqual(left, {213, 254})

    def test_none_over_another(self):
        at, left = self.place(*[(f"B{i}", BANK, False) for i in range(9)])
        self.assertEqual((sorted(at.values()), left), (sorted(FREE - {159, 254}), {159, 254}))
        at, left = self.place(*[(f"B{i}", BANK, False) for i in range(9)], ("C", CODE, False), ("Z", BANK, True))
        self.assertEqual((at["C"], at["Z"], left), (254, 159, set()))

    def test_a_piece_too_many(self):
        for items in ([(f"B{i}", BANK, False) for i in range(10)],           # ten for the nine whole ones
                      [(f"B{i}", BANK, False) for i in range(9)] + [("C", 0x1FF1, False)],     # a byte over the guard's bank
                      [("LONG", 5 * BANK + 1, False)],                       # six side by side: there are five
                      [("A", 5 * BANK, False), ("B", BANK + 1, False)],      # no two others are side by side
                      [("Z", CODE, True), ("Y", CODE, True)] + [(f"B{i}", CODE, False) for i in range(10)]):
            with self.assertRaisesRegex(ValueError, "banks side by side; the free ones are"):
                self.place(*items)

    def test_a_bank_not_empty(self):
        image = bytearray(4 * BANK)
        mkrom.put_empty(image, BANK, b"\1\2\3", "--fill A")
        self.assertEqual(image[BANK - 1:BANK + 4], b"\0\1\2\3\0")
        with self.assertRaisesRegex(ValueError, "--fill B: bank 1 is not empty at 0000h"):
            mkrom.put_empty(image, 2 * BANK - BANK, bytes(8), "--fill B")
        with self.assertRaisesRegex(ValueError, "bank 1 is not empty at 0002h"):
            mkrom.put_empty(image, BANK + 2, b"\5", "--fill B")

    def test_the_head_that_a_sound_reads(self):
        image = bytearray(4 * BANK)
        image[2 * BANK + mkrom.SFX_PAD] = 0xC3                               # code from byte 64 on: right
        mkrom.zero_heads(image, {2})
        for at in (0, 63):
            for v in (1, 0xFF):                                              # (FFh is an empty byte, but a sound's -1)
                wrong = bytearray(image)
                wrong[2 * BANK + at] = v
                with self.assertRaisesRegex(ValueError, "bank 2 must begin with 64 zero bytes"):
                    mkrom.zero_heads(wrong, {2})

    def test_a_wrong_number(self):
        fars = [Path(f"msx/far{n}.asm") for n in range(1, 4)]
        self.assertEqual(mkrom.next_far(fars, "msx/v9k/a.asm", "FAR4", 4, "--fill"), 4)
        for name in ("FAR4", "FAR6"):
            with self.assertRaisesRegex(ValueError, f"--fill {name}=!...: the next far bank is FAR5"):
                mkrom.next_far(list(fars), "msx/v9k/b.asm", name, 4, "--fill")

    def test_a_wrong_number_stops_the_build(self):
        for opt in ("--fill", "--fill64"):
            r = subprocess.run([sys.executable, str(ROOT / "tools/mkrom.py"), "nothing", "1", "nothing.asm", "nothing.rom", "--far", "msx/far_a.asm",
                                opt, "FAR9=!msx/v9k/b.asm"], capture_output=True, text=True, cwd=tempfile.gettempdir())
            self.assertEqual((r.returncode, "--fill FAR9=!...: the next far bank is FAR2" in r.stderr), (2, True), r.stderr[-300:])

    def test_a_later_maps_banks_stay_its_own(self):
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "m5.bin"
            for n, banks in ((1, 1), (BANK, 1), (BANK + 1, 2), (2 * BANK, 2)):
                src.write_bytes(b"\7" * n)
                room = mkrom.later_room(Path(d) / "x.rom", "M5", src).read_bytes()
                self.assertEqual((any(room), (len(room) + BANK - 1) // BANK), (False, banks))


class Tails(unittest.TestCase):
    """--tail: the streams over the ends of the effects' banks"""
    ITEMS = [("A", 3000), ("B", 1), ("C", 2048), ("D", 120832 - 3000 - 1 - 2048)]

    def test_no_gap_and_nothing_under_the_effects(self):
        at, left = mkrom.place_tails(self.ITEMS, 64, 59)
        self.assertEqual((left, at["A"], at["B"]), (0, (64, 0x1800, 3000), (65, 0x1800 + 952, 1)))
        got = [p + i for name, _ in self.ITEMS for p, _, n in mkrom.tail_pieces(*at[name]) for i in range(n)]
        self.assertEqual(got, [b * BANK + o for b in range(64, 123) for o in range(0x1800, BANK)])      # each byte once, in the order
        for name, n in self.ITEMS:
            self.assertEqual(sum(k for _, _, k in mkrom.tail_pieces(*at[name])), n)

    def test_a_byte_too_many(self):
        with self.assertRaisesRegex(ValueError, "--tail E: 1 bytes, 0 left of the 59 ends"):
            mkrom.place_tails(self.ITEMS + [("E", 1)], 64, 59)
        with self.assertRaises(ValueError):
            mkrom.place_tails([("A", 0)], 64, 59)                               # (an empty file)
        with self.assertRaises(ValueError):
            mkrom.place_tails([("A", 1)], 64, 0)                                # (a build without effects)

    def test_a_bank_under_the_scc(self):
        self.assertTrue(mkrom.place_tails([("A", 59 * 2048)], 64, 63))          # banks 64-122
        for first, n in ((63, 1), (100, 28 * 2048)):                            # bank 63; 127, the last of 28
            with self.assertRaisesRegex(ValueError, "SCC"):
                mkrom.place_tails([("A", n)], first, 59)

    def test_a_byte_not_empty(self):
        image = bytearray(70 * BANK)
        image[65 * BANK + 0x1900] = 9
        data = random.Random(1).randbytes(3000)
        with self.assertRaisesRegex(ValueError, "--tail A: bank 65 is not empty at 1900h"):
            for p, k, n in mkrom.tail_pieces(64, 0x1800, len(data)):
                mkrom.put_empty(image, p, data[k:k + n], "--tail A")


HARNESS = """
        org 0C000h
LDT_P1: equ 5
LDT_WIN: equ 4080h
LDT_CUT: equ CUT
V9R9:   equ ROUND9
sh_8:   equ 0F000h
yields: equ 0F010h
table:  equ 0E000h
        jp ldt_tab
map8:   ld (sh_8),a
        ld (9000h),a
        ret
ldy:    push af
        push hl
        ld hl,(yields)
        inc hl
        ld (yields),hl
        pop hl
        pop af
        ret
        include "v9tail.asm"
"""


class Machine:
    """page 1: a segment of RAM (port FDh); 8000h-9FFFh: the ROM's banks (a write at 9000h-97FFh); C000h on: RAM"""

    def __init__(self, code, labels, banks, allowed):
        self.seg, self.b8, self.segs = 5, 0, {}
        self.held = self.most = 0                                             # (the bytes written with the interrupts off, the most at a time)
        self.ram = bytearray(0x4000)
        self.ram[:len(code)] = code
        self.banks, self.allowed, self.labels = banks, allowed, labels
        self.cpu = z80mini.Z80(self, self.out)

    def out(self, port, v):
        if port != 0xFD:
            raise ValueError(f"OUT ({port:02X}h)")
        if v != 5 and self.cpu.iff:
            raise ValueError("a segment in page 1 with the interrupts on")
        self.seg, self.held = v, 0

    def rd(self, a):
        a &= 0xFFFF
        if a >= 0xC000:
            return self.ram[a - 0xC000]
        if 0x8000 <= a < 0xA000:
            if (self.b8, a - 0x8000) not in self.allowed:
                raise ValueError(f"a read of bank {self.b8} at {a:04X}h")
            return self.banks[self.b8][a - 0x8000]
        if 0x4000 <= a < 0x8000 and self.seg != 5:
            return self.segs.setdefault(self.seg, bytearray(0x4000))[a - 0x4000]
        raise ValueError(f"a read at {a:04X}h (page 1: segment {self.seg})")

    def wr(self, a, v):
        a &= 0xFFFF
        if a >= 0xC000:
            self.ram[a - 0xC000] = v
        elif 0x9000 <= a < 0x9800:
            self.b8 = v
        elif 0x4080 <= a < 0x8000 and self.seg != 5:
            self.segs.setdefault(self.seg, bytearray(0x4000))[a - 0x4000] = v
            self.held += 1
            self.most = max(self.most, self.held)
        else:
            raise ValueError(f"a write at {a:04X}h (page 1: segment {self.seg})")

    def run(self, entries):
        """ldt_tab over entries (segment, bank, address)"""
        t = b"".join(bytes((s, b, a & 255, a >> 8)) for s, b, a in entries)
        self.ram[0x2000:0x2000 + len(t)] = t
        self.ram[self.labels["ldt_ei"] - 0xC000] = 0xFB                       # (the loader's: the thread runs with the interrupts on)
        self.cpu.sp = 0xFF00
        self.cpu.setp("HL", self.labels["table"])
        self.cpu.r["B"] = len(entries)
        self.cpu.call(0xC000, stop=0xBFFF)
        if (self.seg, self.cpu.iff, self.cpu.sp) != (5, 1, 0xFF00):
            raise ValueError("page 1, the interrupts or the stack are not as they were")
        return self.ram[0x3010] | self.ram[0x3011] << 8


def assemble(text, cut=0, r9=0):
    """(the code, {label: value}) of the harness with this v9tail.asm, its copies in pieces of at most CUT bytes (0: whole); R9: round 9's copy of it (ot2b)"""
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "v9tail.asm").write_text(text)
        (Path(d) / "h.asm").write_text(HARNESS.replace("equ CUT", f"equ {cut}").replace("equ ROUND9", f"equ {r9}"))
        r = subprocess.run(["z80asm", "-L", "-o", "h.bin", "h.asm"], capture_output=True, text=True, cwd=d)
        if r.returncode:
            raise ValueError(r.stderr)
        labels = {m[1]: int(m[2], 16) for m in re.finditer(r"^(\w+):\s+equ\s+\$([0-9a-fA-F]+)", r.stderr + r.stdout, re.M)}
        return (Path(d) / "h.bin").read_bytes(), labels


def mixed(rnd, n):
    """literal runs and copies of many lengths from many distances"""
    d = bytearray(rnd.randbytes(5))
    while len(d) < n:
        k = rnd.choice((1, 2, 3, 5, 9, 17, 40, 130))
        o = rnd.randint(1, len(d))
        d += rnd.randbytes(k)
        for _ in range(rnd.choice((2, 3, 4, 8, 30, 300))):
            d.append(d[-o])
    return bytes(d[:n])


@unittest.skipUnless(shutil.which("z80asm"), "no z80asm")
class Loader(unittest.TestCase):
    """msx/v9k/v9tail.asm"""
    TEXT = (ROOT / "msx/v9k/v9tail.asm").read_text()

    def streams(self, text, jobs, others=(), cut=0, r9=0, behind=()):
        """jobs: (the packed stream, its first byte's place in the tails' space); they must not overlap. What each gives. BEHIND: the jobs (round 9's copy) that go on where the one before ended"""
        code, labels = assemble(text, cut, r9)
        banks, allowed, entries = {}, set(), []
        for k, (z, pos) in enumerate(jobs):
            bank, off = 64 + pos // 2048, 0x1800 + pos % 2048
            for p, i, n in mkrom.tail_pieces(bank, off, len(z)):
                b, o = divmod(p, BANK)
                banks.setdefault(b, bytearray(b"\xEE" * BANK))[o:o + n] = z[i:i + n]
                allowed |= {(b, o + j) for j in range(n)}
            entries.append((entries[-1][0] | 0x80 if k in behind else 10 + k, bank, 0x8000 + off))
        for k, (z, bank, off) in enumerate(others):                            # a whole bank's or another's end
            banks.setdefault(bank, bytearray(b"\xEE" * BANK))[off:off + len(z)] = z
            allowed |= {(bank, off + j) for j in range(len(z))}
            entries.append((20 + k, bank, 0x8000 + off))
        m = Machine(code, labels, banks, allowed)
        yields = m.run(entries)
        self.assertGreater(yields, len(entries))
        self.most = m.most
        return [bytes(m.segs[s & 0x7F]) for s, _, _ in entries]

    def same(self, got, data):
        self.assertTrue(got[0x80:0x80 + len(data)] == data and not any(got[:0x80]) and not any(got[0x80 + len(data):]))

    def test_the_banks_end_at_every_byte_of_a_stream(self):
        data = mixed(random.Random(5), 700)
        z = zx0.pack(data)
        for cut in range(1, len(z) + 1):                                     # cut bytes in bank 64, the others from bank 65's 9800h on
            with self.subTest(cut=cut):
                self.same(self.streams(self.TEXT, [(z, 2048 - cut)])[0], data)
                if cut % 16 == 0:
                    self.same(self.streams(self.TEXT, [(z, 2048 - cut)], r9=1)[0], data)

    def test_one_behind_another(self):
        """(ot2b) round 9's copy: a segment + 80h goes on where the stream before it ended, as often as it is asked for; the next one without it begins at the window again"""
        rnd = random.Random(10)
        a, b, c, d = mixed(rnd, 900), rnd.randbytes(1), mixed(rnd, 2500), mixed(rnd, 400)
        zs = [zx0.pack(v) for v in (a, b, c, d)]
        jobs = [(z, 1500 + sum(map(len, zs[:k]))) for k, z in enumerate(zs)]
        for cut in (0, 64):
            got = self.streams(self.TEXT, jobs, cut=cut, r9=1, behind=(1, 2))
            for g, want in zip(got, (a + b + c,) * 3 + (d,)):
                self.same(g, want)
        for was, now in (("bit 7,b", "bit 6,b"), ("and 7Fh", "and 0FFh"), ("ld (ldt_o+1),de", "ld (ldt_o+1),hl")):
            self.assertEqual(self.TEXT.count(was), 1, was)
            with self.subTest(was=was), self.assertRaises((ValueError, AssertionError, KeyError)):
                self.same(self.streams(self.TEXT.replace(was, now), jobs, r9=1, behind=(1, 2))[0], a + b + c)
        with self.assertRaises((ValueError, AssertionError)):               # (the other rounds' copy knows no such thing)
            self.same(self.streams(self.TEXT, jobs, behind=(1, 2))[0], a + b + c)

    def test_long_streams_and_the_other_places(self):
        rnd = random.Random(7)
        a, b, c = rnd.randbytes(7000), mixed(rnd, 16000), mixed(rnd, 3000)
        za, zb, zc = zx0.pack(a), zx0.pack(b), zx0.pack(c)
        self.assertGreater(len(za), 3 * 2048)                                # (one run of literals over three banks)
        got = self.streams(self.TEXT, [(za, 100), (zb, 100 + len(za)), (zc, 100 + len(za) + len(zb))],
                           [(zc, 46, 0), (zc, 47, BANK - len(zc))])           # ... and in a whole bank, and at the end of another
        for g, d in zip(got, (a, b, c, c, c)):
            self.same(g, d)
        self.assertGreater(self.most, 2000)

    def test_in_short_pieces(self):
        """(om0) LDT_CUT: the same bytes, the interrupts off for no more than so many of them"""
        rnd = random.Random(8)
        a, b = rnd.randbytes(2600), mixed(rnd, 5000) + bytes(3000)
        za, zb = zx0.pack(a), zx0.pack(b)
        for cut in (1, 64, 128):
            with self.subTest(cut=cut):
                got = self.streams(self.TEXT, [(za, 1900), (zb, 1900 + len(za))], cut=cut)
                self.same(got[0], a)
                self.same(got[1], b)
                self.assertEqual(self.most, cut)
        for was, now in (("cp LDT_CUT+1", "cp LDT_CUT+9"), ("ld bc,-LDT_CUT", "ld bc,-LDT_CUT+1"), ("        jr nz,ldt_c2\n", "")):
            self.assertEqual(self.TEXT.count(was), 1, was)
            with self.subTest(was=was):
                with self.assertRaises((ValueError, AssertionError)):
                    for d in (a, b"\7" * 70):
                        self.same(self.streams(self.TEXT.replace(was, now), [(zx0.pack(d), 1900)], cut=64)[0], d)
                        self.assertEqual(self.most, 64)
        for n in (1, 63, 64, 65, 128, 129, 255, 256, 257, 511, 513):          # (a copy of every length about the pieces')
            z = zx0.pack(b"\7" * (n + 1))
            self.same(self.streams(self.TEXT, [(z, 5)], cut=64)[0], b"\7" * (n + 1))

    def test_a_wrong_loader_is_noticed(self):
        rnd = random.Random(9)
        data = mixed(rnd, 600) + rnd.randbytes(300)
        z = zx0.pack(data)
        for was, now in (("ld hl,9800h", "ld hl,9801h"), ("cp 0A0h", "cp 0A1h"), ("bit 5,h", "bit 6,h"), ("        di\n", ""), ("ld a,LDT_P1", "ld a,6")):
            self.assertEqual(self.TEXT.count(was), 1, was)
            with self.subTest(was=was):
                with self.assertRaises((ValueError, AssertionError)):
                    for cut in (1, 60, len(z) - 20, len(z) - 150):
                        self.same(self.streams(self.TEXT.replace(was, now), [(z, 2048 - cut)])[0], data)

    def test_its_size(self):
        _, labels = assemble(self.TEXT)
        self.assertEqual(labels["ldt_end"] - labels["ldt_tab"], 173)          # (round 4's ldm1 and ldz: 115)
        _, labels = assemble(self.TEXT, 64)
        self.assertEqual(labels["ldt_end"] - labels["ldt_tab"], 202)
        self.assertEqual([lab["ldt_end"] - lab["ldt_tab"] for lab in (assemble(self.TEXT, cut, 1)[1] for cut in (0, 64))], [187, 216])      # (round 9's: ot2b)


class Makefile(unittest.TestCase):
    """V9LATER: what comes back when a map's round is built"""

    def rom_line(self, *more):
        r = subprocess.run(["make", "-n", "--no-print-directory", "rom", "TAG=44", *more], capture_output=True, text=True, cwd=ROOT)
        t = re.search(r"tools/mkrom\.py (?:[^\n]*\\\n)*[^\n]*", r.stdout)
        self.assertTrue(t, r.stderr[-400:])
        return " ".join(t[0].replace("\\\n", " ").split())

    def test_a_map_comes_back(self):
        out = self.rom_line("V9LATER=5,6,7")
        back = self.rom_line()                                              # (6,7 since round 7: om2)
        self.assertIn("--later 5,6,7", out)
        self.assertIn("--later 6,7", back)
        self.assertEqual((out.count("--far - "), back.count("--far - "), "far26.asm" in out, "far26.asm" in back), (4, 3, False, True))   # (FAR32's too: oc0)
        self.assertIn("far21.asm", out)                                      # (round 2 runs its cg_trim: never out)

    def test_round_5s_lists(self):
        t = self.rom_line("V9R5BANKS=FAR41=!msx/v9k/a.asm V9H3=b.bin,0,5", "V9R5BANK0=FAR42=!msx/v9k/c.asm", "V9R5TAILS=V3C0=d.zx0 V3C1=e.zx0")
        for want in ("--fill FAR41=!msx/v9k/a.asm", "--fill V9H3=b.bin,0,5", "--fill64 FAR42=!msx/v9k/c.asm", "--tail V3C0=d.zx0", "--tail V3C1=e.zx0"):
            self.assertIn(want, t)


if __name__ == "__main__":
    unittest.main()
