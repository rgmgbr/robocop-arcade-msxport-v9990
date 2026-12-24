"""Step oc8 (2026-12-23): round 8's fullest floors. More of its ticks run from RAM, and a list longer than the sprite table keeps what is not a shot. Every check here is also given a wrong
input, and must refuse it.

- the rules' page (msx/v9k/v9rul8.inc, tools/v9k/rul4.py, msx/v9k/v9rulp.inc): its pieces lie apart; each byte is the bank's or an address moved by the count of the piece that it names, the
  pieces of one bank with different counts among themselves too; every way in from another bank ends in its piece;
- by the keys of a MAME run the turrets, the spikes, the lasers, the lifts, the bars and the flames' ages do there, tick by tick, what they do in the cartridge (tools/v9k/oc8/r8same.py);
- the table (msx/v9k/v9mach7.asm m7_end): nine bursts and four explosions beside the crowd make a list longer than the V9990's 125 entries: the picture is the model's in every dot
  (tools/v9k/oc2b/r8pix.py), nobody but a burst, a shot or an explosion loses anything, and the room behind the table, which the blank asks for columns, is empty again."""
import ctypes
import importlib.util
import os
import re
import shutil
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools/v9k/sim"), str(ROOT / "tools/v9k")]
import rul4  # noqa: E402
from test_eq1w import labels, newest  # noqa: E402

PRE = newest()
F28 = labels(PRE + ".far28.labels") if PRE and Path(PRE + ".far52.labels").exists() else {}
if "ff_e6" not in F28:
    PRE = None                                                              # (a build from before this step)
RUNS = Path(os.environ.get("JY_RUNS8") or Path.home() / "msxports-work/v9k/oc1_runs/mame")
SIM = (shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")) and importlib.util.find_spec("numpy")
R8 = ROOT / "build/v9k/r8"


def records(blob):
    """tools/v9k/rul4.py's table: (bank, its place in the bank at A000h, bytes, place in page 0, what the high bytes lose, [where, from its first byte])"""
    out, i = [], 0
    while blob[i]:
        bank, src, ln, at, sub, n = blob[i], *struct.unpack_from("<HHH", blob, i + 1), blob[i + 7], struct.unpack_from("<H", blob, i + 8)[0]
        i, q, gaps = i + 10, -1, []
        while len(gaps) < n:
            q += blob[i] or 255
            if blob[i]:
                gaps.append(q)
            i += 1
        out.append((bank, src + 0x2000, 16 * ln, at, sub, gaps))
    return out


@unittest.skipUnless(PRE, "no build with this step")
class Page(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = Path(PRE + ".rom").read_bytes()
        cls.spec, cls.eq = rul4.spec(rul4.SPEC8)
        cls.lab = {n: rul4.labels(f"{PRE}.far{n}.labels") for n in {int(q[0][3:]) for q in cls.spec} | {51, 52}}
        cls.bank = {n: v[f"FAR{n}_BANK"] for n, v in cls.lab.items()}
        end = cls.rom[cls.bank[51] * 8192:][:8192]
        cls.blob = end[int.from_bytes(end[-2:], "little") - 0xA000:-2]
        cls.recs = records(cls.blob)
        cls.pcs = [(int(name[3:]), sh, cls.lab[int(name[3:])][x], cls.lab[int(name[3:])][y]) for name, sh, x, y in cls.spec]        # (bank's number, count, from, up to), by the labels

    def test_the_pieces_lie_apart(self):
        whole = [r for r in self.recs if r[2]]
        self.assertEqual(len(whole), len(self.spec))
        self.assertGreaterEqual(len([r for r in self.recs if not r[2]]), 8)                                 # (what reaches a piece with another count)
        taken = list(rul4.keeps(rul4.SPEC8))
        self.assertEqual([t[:2] for t in taken], [(0, 0x100), (0x3902, 0x3904), (0x3FC0, 0x4000)])           # (not the gate's lines, 2F80h, since ot4: this gate counts a floor)
        for (bank, src, ln, at, sub, gaps), (_, _, lo, hi) in zip(whole, self.pcs):
            self.assertEqual((src - at, src), (sub << 8, lo))
            self.assertLessEqual(src + ln, 0xC000)
            self.assertLessEqual(at + ln, 0x4000)
            for a, b, what in taken:
                self.assertFalse(at < b and a < at + ln, f"{at:04X}h meets {what}")
            taken.append((at, at + hi - lo, f"the piece at {at:04X}h"))      # (what is copied past its end, up to 15 bytes, a later one may cover)
        for bank, src, ln, at, sub, gaps in self.recs:
            if not ln:                                                      # (behind its piece's own record: msx/v9k/v9rulp.inc moves addresses of what is there)
                self.assertIn((bank, src, at), [r[:2] + (r[3],) for r in whole])

    def moved(self, blob):
        """what is wrong with the page that BLOB makes: every byte is the bank's, or the high byte of an address in a piece of the bank whose count it lost"""
        page, own_of, bad, seen = rul4.image(blob, self.rom), {}, [], 0
        num = {v: k for k, v in self.bank.items()}
        for bank, src, ln, at, sub, gaps in records(blob):
            if ln:
                own_of[at] = (bank, src, ln, {})
            for k in gaps:
                if k in own_of[at][3]:
                    bad.append(f"{at + k:04X}h twice")
                own_of[at][3][k] = sub
        for at, (bank, src, ln, moves) in own_of.items():
            ln = len(page[at])                                              # (less what a later piece covers)
            own = self.rom[bank * 8192 + src - 0xA000:][:ln]
            for k in range(ln):
                sub = moves.get(k, 0)
                if page[at][k] != (own[k] - sub & 255):
                    bad.append(f"{at + k:04X}h")
                if not sub:
                    continue
                seen += 1
                to = [(a, b) for n, sh, a, b in self.pcs if n == num[bank] and sh == sub << 8]
                if not any(a <= own[k] << 8 and (own[k] << 8) + 256 <= b or k and a <= own[k - 1] | own[k] << 8 < b for a, b in to):
                    bad.append(f"{src + k:04X}h goes to no piece of its count")
        return bad, seen

    def test_every_byte_is_the_banks_or_a_moved_address(self):
        bad, seen = self.moved(self.blob)
        self.assertEqual(bad, [])
        self.assertGreater(seen, 450)
        i, wrong = 0, None                                                  # (a wrong input: the first address that goes to a piece with another count loses its own piece's)
        while self.blob[i]:
            ln, sub, n = struct.unpack_from("<H", self.blob, i + 3)[0], self.blob[i + 7], struct.unpack_from("<H", self.blob, i + 8)[0]
            if ln:
                own = sub
            elif wrong is None:
                wrong = bytearray(self.blob)
                wrong[i + 7] = own
            i += 10
            while n:
                n -= self.blob[i] != 0
                i += 1
        self.assertTrue(self.moved(bytes(wrong))[0])

    WAYS = (("solids.asm", 0), ("far6.asm", 0), ("far27.asm", 27), ("far52.asm", 52), ("v9k/v9gate5.asm", 51), ("v9k/v9gate8.inc", 51), ("v9k/v9gate9.inc", 51))

    def ways_in(self, change=lambda t: t):
        """every "label-RS8_.." of the sources, and FAR51's own of this round's gate and round 9's (ot4: all that v9gate9.inc calls): those that miss their piece"""
        bad, seen = [], 0
        for f, own in self.WAYS:
            here = r"\w+" if f.endswith("v9gate9.inc") else r"(?:g8|r9)_\w+"
            for ln in change((ROOT / "msx" / f).read_text()).splitlines():
                for m in re.finditer(rf"\b(?:X(\d+)_)?(\w+)-(RS8_\w+)\b|\b()({here})-(RS5_43)\b", ln.split(";")[0]):
                    nn, name, rs = (m[1], m[2], m[3]) if m[3] else (None, m[5], m[6])
                    n, seen = int(nn or own), seen + 1
                    if not any((k, sh) == (n, self.eq[rs]) and a <= self.lab[n][name] < b for k, sh, a, b in self.pcs):
                        bad.append(ln.strip())
        return bad, seen

    def test_every_way_in_ends_in_its_piece(self):
        bad, seen = self.ways_in()
        self.assertEqual(bad, [])
        self.assertGreaterEqual(seen, 26)
        for old, new in (("X28_x_ff_tick-RS8_28", "X28_x_ff_tick-RS8_28B"), ("X29_lt_go-RS8_29", "X29_lt_go-RS8_29D"), ("x_w3b6-RS8_52", "x_w3b6-RS8_28D"),
                         ("r9_pj-RS5_43", "r9_ps-RS5_43"), ("g5beh-RS5_43", "g9_ck-RS5_43")):
            self.assertTrue(self.ways_in(lambda t: t.replace(old, new))[0], old)


@unittest.skipUnless(PRE and SIM and (RUNS / "n8q.txt").exists() | (RUNS / "n8q").exists() | any(RUNS.glob("n8q*")), "no build with this step, no C compiler, or no runs of MAME's")
class Same(unittest.TestCase):
    """the climb of n8q up to the fifth floor, with the ways in poked back to the banks' own entries (the code of before) and as it is"""
    UNTIL = 1500

    def back(self, b):
        """the three ways in of the build B: to the cartridge"""
        g, f = b.g, {n: b.far(n) for n in (28, 29, 52)}
        eq = rul4.spec(rul4.SPEC8)[1]
        word = lambda v: v.to_bytes(2, "little")                                                                                                    # noqa: E731
        for old, new in ((b"\x21" + word(f[28]["x_ff_tick"] - eq["RS8_28"]) + b"\xCD" + word(g["fx_far"]), word(f[28]["x_ff_tick"])),               # (msx/solids.asm x_sd_tick)
                         (b"\x21" + word(f[29]["lt_go"] - eq["RS8_29"]) + b"\xC3" + word(g["fx_far"]), word(f[29]["lt_go"])),                       # (msx/v9k/v9gate8.inc g8_lft)
                         (b"\xC3" + word(f[52]["x_w3b6"] - eq["RS8_52"]), word(f[52]["x_w3b6"]))):                                                  # (msx/far52.asm j_w3_4)
            self.assertEqual(b.rom.count(old), 1, old.hex())
            at = b.rom.index(old) + 1
            b.buf[at], b.buf[at + 1] = new[0], new[1]
        return b

    def test_the_same_ticks(self):
        sys.path[:0] = [str(ROOT / "tools/v9k/oc8")]
        import r8same
        a = r8same.play(PRE, "n8q", self.UNTIL)
        b = r8same.play(self.back(r8same.Build(PRE)), "n8q", self.UNTIL)
        self.assertEqual((len(a.T), len(b.T), a.end, b.end), (self.UNTIL, self.UNTIL, "", ""))
        self.assertEqual(r8same.parts(a, b), {})
        self.assertGreater(sum(map(len, a.E.values())), 2000)               # (their shots)
        self.assertLess(min(q["cy"] for q in a.T.values()), 520)            # (four lifts)

        def still(m, n):                                                    # (a wrong input: the fighters' walk in the page is a RET)
            if n == 1:
                p = ctypes.cast(m.L.m_ptr(m.m, 9), ctypes.c_void_p).value
                (ctypes.c_uint8 * 1).from_address(p + 15 * 0x4000 + F28["x_ff_tick"] - rul4.spec(rul4.SPEC8)[1]["RS8_28"])[0] = 0xC9
        c = r8same.play(PRE, "n8q", 300, still)
        self.assertIn("E", r8same.parts(a, c, 300))


@unittest.skipUnless(PRE and SIM and (R8 / "v9h.bin").exists(), "no build with round 8's pictures")
class Table(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.path[:0] = [str(ROOT / "tools/v9k/oc2b")]
        import r8pix
        cls.X, cls.f = r8pix, labels(PRE + ".far53.labels")
        cls.at = cls.f["FAR53_BANK"] * 8192

    def course(self, mode="quiet", a=60, b=100, patch=None, robots=False):
        """a course with nine bursts and up to four explosions about him from the tick A on"""
        c = self.X.Check(PRE)
        L, poke = c.L, c.poke
        if patch:
            patch(c.build)

        def crowd(m, n):
            r = poke(m, n)
            if a <= n < b:
                cx, cy = m.peek("cam_x", 2) + 256, m.peek("cam_y", 2) + 36
                for i in range(L["DBM_N6"]):
                    s, x, y = L[f"DBM_S{i}"], cx + 24 + 23 * i, cy + 60 + 14 * (i % 4)
                    m.poke(s, L["DBM_T"])
                    m.poke(s + 3, x & 255, x >> 8)
                    m.poke(s + 6, y & 255, y >> 8)
                    m.poke(s + 10, 9, 0x80)
                for i in range((n - a) % 5):
                    s, x, y = L["EX7"] + 8 * i, cx + 30 + 25 * i, cy + 40
                    m.poke(s, 2)
                    m.poke(s + 2, x & 255, x >> 8)
                    m.poke(s + 4, y & 255, y >> 8)
            return r
        c.poke = crowd
        if mode.startswith("n8"):
            return c.play(mode, a - 5, b + 2, gate=True, noise=3)
        return c.course(mode, a=a - 5, b=b + 2, noise=3)

    def wrong(self, c):
        return [q[1:4] for q in c.res if q[3]], dict(c.err)

    def test_a_list_longer_than_the_table(self):
        c = self.course()
        self.assertEqual(self.wrong(c), ([], {}))
        self.assertGreater(c.seen["a list longer than the table"], 10)
        self.assertGreater(c.longest, 145)
        self.assertLessEqual(c.longest, 125 + self.f["M8_OVER"])
        self.assertLessEqual(set(c.lost), {"explosion", "bomb's burst", "bomb", "bullet", "flash", "spark", "punch", "grenade", "weapon 0", "weapon 1"})

        def as_before(b):                                                   # (the table ends at the 125th entry, whoever it is: the engine's two compares, and the quick way's)
            ovl, k = self.at + self.f["m8_ovl"] - 0xA000, self.f["M8_OVER"]
            self.assertEqual([b.rom[ovl + i] for i in (2, 3, 4, 7, 8, 9)], [1, 0, 125 + k] * 2)
            q = b.rom.index(bytes((0x80, 0xFE, 126 + k, 0x30)), self.at)
            self.assertLess(q, self.at + 8192)
            b.buf[ovl + 4] = b.buf[ovl + 9] = 125
            b.buf[q + 2] = 126
        self.assertGreater(self.course(patch=as_before).err["the table"], 5)

        def not_emptied(b):                                                 # (the 129th entry's first byte stays: the blank takes it for so many columns of names)
            q = b.rom.index(bytes((0xAF, 0x32)) + self.f["COLQ"].to_bytes(2, "little") + b"\xC9", self.at)
            self.assertLess(q, self.at + 8192)
            b.buf[q + 1:q + 4] = bytes(3)
        try:
            told = self.wrong(self.course(b=75, patch=not_emptied))[0]
        except RuntimeError as e:                                           # (so many columns, out of a list that nobody made, that the small machine stops at a write to the cartridge)
            told = str(e)
        self.assertTrue(told)

    @unittest.skipUnless(any(RUNS.glob("n8q*")), "no runs of MAME's")
    def test_two_floors_of_robots(self):
        """on the fifth floor, with a crate that stands behind them all: a robot's fire past the 127th entry stays where it is (its mark, msx/v9k/v9pic8.asm m8_fl, has no room for the number)"""
        c = self.course("n8q", 1700, 1724)
        self.assertEqual(self.wrong(c), ([], {}))
        self.assertGreater(c.seen["a list longer than the table"], 5)
        self.assertGreater(c.seen["solid"], 5)
        self.assertEqual({w: n for w, n in c.lost.items() if w in ("robot", "RoboCop", "the crowd", "turret", "cage", "solid", "bar")}, {})

        def marked(b):                                                      # (a wrong input: it is noted all the same)
            q = b.rom.index(b"\xCB\x78\xC0", self.at + self.f["m8_fir"] - 0xA000)
            self.assertLess(q, self.at + self.f["m8_ftc"] - 0xA000)
            b.buf[q:q + 3] = bytes(3)
        self.assertGreater(self.course("n8q", 1700, 1724, marked).err["the table"], 0)

    def test_the_engines_two_compares(self):
        """what stands under the two bytes that this round lays there: the operands of msx/v9k/v9r.asm's `cp 125`, in FAR31's image of the engine"""
        x = {m[1]: int(m[2].rstrip("h"), 16) for m in re.finditer(r"^X31_(\w+):\s+equ\s+(\w+)", (Path(PRE).parent / "far31x.inc").read_text(), re.M)}
        rom, nsat = Path(PRE + ".rom").read_bytes(), self.f["nsat"].to_bytes(2, "little")
        lab = labels(PRE + ".far31.labels")
        bank = rom[lab["FAR31_BANK"] * 8192:][:8192]
        found = [m.start() for m in re.finditer(re.escape(b"\x3A" + nsat + b"\xFE\x7D\x30"), bank, re.S)]
        self.assertEqual(len(found), 2)                                     # (ld a,(nsat); cp 125; jr nc: put_s's, pr_2's)
        self.assertEqual(found[1] + 4 - found[0] - 4, x["pr_2"] + 6 - x["ps_x"] - 17)
        self.assertEqual(bank[found[1] - 2:found[1]], b"\xC5\xD5")          # (pr_2: push bc, push de)
        at = self.at + self.f["m8_ovl"] - 0xA000
        self.assertEqual([int.from_bytes(rom[at + i:at + i + 2], "little") for i in (0, 5)], [x["pr_2"] + 6, x["ps_x"] + 17])


if __name__ == "__main__":
    unittest.main()
