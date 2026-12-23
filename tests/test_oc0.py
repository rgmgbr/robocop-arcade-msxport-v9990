"""oc0 (2026-12-23): room in the ROM for round 8 (docs/ROM_BUDGET.md): map 1's patterns packed, map 2's streams cut anew, the front's layer in FAR15, two far banks left out by a switch, and the places for
packed streams. Each check is shown to fail on a wrong input.

- tools/v9k/oc0/mkpat.py: the pieces are the blob's, and a blob or a list laid out in another way is refused;
- tools/mkrom.py's --room, --stream and --piece: the smallest place that holds one, whole in a bank where it must be, over the ends of banks side by side where it may; one more at the list's end moves
  none before it;
- the Makefile: a far bank taken out of V9FAROUT is in the ROM again; round 8's lists stand after all the others;
- in the newest build every stream gives its bytes back out of the ROM, map 1's columns lie where play reads them and the front's layer is in RAM as it lies in the ROM;
- in the small machine (tools/v9k/sim): at the power-on and at a game's start the patterns are unpacked long before the set-up asks for them, and at the story's end if no turn came (a thread that never ran is noticed),
  the V9990 holds them to the last byte, and both set-ups take the time that they took from the plain blob."""
import ctypes as C
import importlib.util
import random
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools"), str(ROOT / "tools/v9k/oc0"), str(ROOT / "tools/v9k/sim")]
import mkpat  # noqa: E402
import mkrom  # noqa: E402
import zx0  # noqa: E402
from test_eq1w import labels, newest  # noqa: E402

BANK = 0x2000
AT = {"FA_B": 0, "FA_N": 0x8000, "BA_B": 4, "BA_N": 0x5800, "FC_B": 7, "BC_B": 7, "FC_N": 192, "BC_N": 192}


class Pieces(unittest.TestCase):
    def blob(self):
        return random.Random(3).randbytes(0x8000 + 0x5800) + bytes(7 * BANK - 0xD800) + b"\7" * 100

    def test_the_blob_comes_apart(self):
        b = self.blob()
        cut, cols, col = mkpat.parts(b, AT)
        self.assertEqual((b"".join(cut), cols, col), (b[:0xD800], b[7 * BANK:], 7))
        self.assertEqual({len(c) for c in cut[:-1]}, {BANK})

    def test_another_layout_is_refused(self):
        b = self.blob()
        for bad in ({"FA_B": 1}, {"FA_N": 0x7F00}, {"BA_N": 0x5801}, {"BC_B": 8}, {"FC_B": 6, "BC_B": 6}, {"BA_N": 0x4000}):
            with self.assertRaises(ValueError, msg=str(bad)):
                mkpat.parts(b, AT | bad)
        with self.assertRaisesRegex(ValueError, "bytes between them and the columns"):
            mkpat.parts(b[:0xD900] + b"\1" + b[0xD901:], AT)
        with self.assertRaises(ValueError):
            mkpat.layout("V9_FA_B: equ 0\n")

    LIST = ("mp_zl:\n        db 4\n        db 4\n        dw 00000h\n        db V9H2_BANK+6\n        dw 08000h          ; rows 0-15\n"
            "        db 4\n        dw 04000h\n        db V9ZT_BANK\n        dw V9ZT_AT          ; rows 16-23\n"
            "        db 4\n        dw 06000h\n        db V9ZF_BANK\n        dw V9ZF_AT+V9ZX_LEN+801          ; rows 24-28\n")

    def test_map_2s_list(self):
        t = re.sub(r" +;.*", "", mkpat.relist(self.LIST, 0x4000, [(0x1C00, 9), (0x1800, 8)]))
        self.assertEqual(t, re.sub(r" +;.*", "", self.LIST).replace("V9ZT", "V2P0").replace("06000h", "05C00h").replace("V9ZF_BANK", "V2P1_BANK").replace("V9ZF_AT+V9ZX_LEN+801", "V2P1_AT"))
        self.assertEqual(len(mkpat.TWO.findall(self.LIST.replace("dw 06000h", "dw 06000h\n        db 1"))), 0)      # (another list: main() stops)


class Rooms(unittest.TestCase):
    ROOMS = [(10, 0x1000, 0x1000), (20, 0x1800, 3 * 0x800), (30, 0x0800, 0x0800)]

    def test_the_specs(self):
        self.assertEqual(mkrom.room_spec("FAR36:0D00-1D00"), ("FAR36", 0, 0xD00, 0x1D00, 1))
        self.assertEqual(mkrom.room_spec("SFX+58:0D00-1800"), ("SFX", 58, 0xD00, 0x1800, 1))
        self.assertEqual(mkrom.room_spec("MUS:1800*10"), ("MUS", 0, 0x1800, BANK, 10))
        for bad in ("FAR36", "FAR36:2001", "FAR36:1000-0F00", "FAR36:1000-2001", "MUS:1700*2", "MUS:1800-1900*2", "MUS:1800*0"):
            with self.assertRaises(ValueError, msg=bad):
                mkrom.room_spec(bad)

    def test_the_smallest_that_holds_it(self):
        at, left, over = mkrom.place_streams([("A", 0x700, False), ("B", 0x900, False), ("C", 0x100, False), ("D", 0x1700, False), ("E", 0x1801, False)], self.ROOMS)
        self.assertEqual(at, {"A": (30, 0x800, 0x700), "B": (10, 0x1000, 0x900), "C": (30, 0xF00, 0x100), "D": (20, 0x1800, 0x1700)})
        self.assertEqual((left, over), ([(10, 0x1900, 0x700), (22, 0x1F00, 0x100)], ["E"]))

    def test_one_more_moves_none(self):
        some = [("A", 0x700, False), ("B", 0x900, True), ("D", 0x1100, False)]
        a, _, _ = mkrom.place_streams(some, self.ROOMS)
        b, _, _ = mkrom.place_streams(some + [("Z", 0x300, False)], self.ROOMS)
        self.assertEqual(a, {k: b[k] for k in a})

    def test_no_byte_twice(self):
        rnd = random.Random(9)
        for _ in range(200):
            rooms = [(3 * k, 0x1800, 0x800 * rnd.randint(1, 3)) if rnd.random() < 0.4 else (3 * k, (o := rnd.randrange(BANK)), rnd.randint(1, BANK - o)) for k in range(8)]
            items = [(f"S{k}", rnd.randint(1, 0x1200), rnd.random() < 0.3) for k in range(9)]
            try:
                at, left, over = mkrom.place_streams(items, rooms)
            except ValueError:
                continue
            free = {p + i for r in rooms for p, _, n in mkrom.tail_pieces(*r) for i in range(n)}
            used = [p + i for s in at.values() for p, _, n in mkrom.tail_pieces(*s) for i in range(n)]
            rest = [p + i for s in left for p, _, n in mkrom.tail_pieces(*s) for i in range(n)]
            self.assertEqual(sorted(used + rest), sorted(free))
            self.assertEqual({k for k in at} | set(over), {k for k, _, _ in items})
            for name, n, whole in items:
                self.assertTrue(not whole or at[name][1] + n <= BANK, name)

    def test_a_piece_too_long(self):
        self.assertEqual(mkrom.place_streams([("P", 0x1000, True)], self.ROOMS)[0], {"P": (10, 0x1000, 0x1000)})
        with self.assertRaisesRegex(ValueError, r"--piece P: 4097 bytes; no room in one bank \(the largest: 4096\)"):
            mkrom.place_streams([("P", 0x1001, True)], self.ROOMS)                       # (room 20 has 6,144 bytes, in three banks)


class Makefile(unittest.TestCase):
    def rom_line(self, *more):
        r = subprocess.run(["make", "-n", "--no-print-directory", "rom", "TAG=66", *more], capture_output=True, text=True, cwd=ROOT)
        t = re.search(r"tools/mkrom\.py (?:[^\n]*\\\n)*[^\n]*", r.stdout)
        self.assertTrue(t, r.stderr[-400:])
        return " ".join(t[0].replace("\\\n", " ").split())

    def test_a_far_bank_comes_back(self):
        self.assertIn("--farout 13,21 ", self.rom_line())
        self.assertIn("--farout 21 ", self.rom_line("V9FAROUT=21"))
        t = self.rom_line("V9FAROUT=")
        self.assertNotIn("--farout", t)
        for n in (13, 21):
            self.assertIn(f"--far msx/far{n}.asm", t)

    def test_the_switchs_names_may_be_zero(self):
        """a bank brought back makes its name 0 (msx: "if FAROUT21"): mkrom's check of labels at 0 must let it through, or no build with the bank in it ever ends"""
        self.assertLessEqual({f"FAROUT{n}" for n in mkrom.FAROUTS}, mkrom.ZERO_OK)

    def test_who_names_a_bank_left_out(self):
        """every place of the source that calls into FAR13 or FAR21: none is reached in this edition as it is; a new one must bring its bank back (V9FAROUT), or say here why not"""
        got = {(f.name, m[1]) for f in (ROOT / "msx").rglob("*.asm") for m in re.finditer(r"^\s+ld a,FAR(13|21)_BANK", f.read_text(), re.M)}
        self.assertEqual(got, {("far9.asm", "13"),                              # (x_bonus: round 10, the ending; the game ends before it)
                               ("liftvdp.asm", "21"),                           # (lv_tick and lv_step: the V9958's jobs: lv_tick returns at once in this edition)
                               ("pvload_far.asm", "21"), ("vscroll_far.asm", "21")})    # (both under "if FAROUT21", with another way)
        for f, want in (("pvload_far.asm", 1), ("vscroll_far.asm", 1)):
            self.assertEqual((ROOT / "msx" / f).read_text().count("if FAROUT21"), want, f)

    def test_round_8s_lists(self):
        t = self.rom_line("V9R8BANKS=FAR50=!msx/v9k/a.asm V9H6=b.bin", "V9R8BANK0=V6M=c.bin", "V9R8TAILS=V6C0=d.zx0 V6C1=e.zx0")
        self.assertRegex(t, r"--stream V1P6=\S+ --stream V6C0=d\.zx0 --stream V6C1=e\.zx0 --late V9P --late TITLE\+3 --then --fill FAR50=!msx/v9k/a\.asm --fill V9H6=b\.bin --fill64 V6M=c\.bin --joined 6,7 ")
        self.assertLess(t.index("--fill V9H7="), t.index("--then"))

    def test_round_9s_lists(self):
        """(ot2) round 9's lists stand in the third and last part, right behind its head's place (V9R9NEXT): its streams, its whole banks by their numbers, then the map; what a later
        step gives to one of the three lists comes to that list's place, and nothing of them comes before round 8's"""
        ours = r"--then --next V9H9=V9H8 (?:--stream \S+ )*--fill FAR54=!msx/v9k/v9map9\.asm --fill FAR55=!msx/v9k/v9mach9\.asm (?:--fill FAR5[6-9]=!\S+ )*--fill M7=\S+/rom/map7_map\.bin "
        t = self.rom_line()
        self.assertRegex(t, ours)
        self.assertEqual((t.count("--then"), t.count("--fill FAR54="), t.count("--fill FAR55="), t.count("--fill M7=")), (3, 1, 1, 1))
        self.assertLess(t.index("--fill V9H8="), t.index("--next V9H9=V9H8"))
        self.assertNotRegex(self.rom_line("V9R9NEXT="), ours)
        t = self.rom_line("V9R9BANKS=FAR54=!msx/v9k/a.asm V9HX=b.bin", "V9R9BANK0=V9M=c.bin", "V9R9TAILS=V9C0=d.zx0 V9C1=e.zx0")
        self.assertRegex(t, r"--then --next V9H9=V9H8 --stream V9C0=d\.zx0 --stream V9C1=e\.zx0 --fill FAR54=!msx/v9k/a\.asm --fill V9HX=b\.bin --fill64 V9M=c\.bin ")
        self.assertNotIn("map7_map", t)


class Built(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = newest()
        if not cls.p or not Path(cls.p + ".rom").exists():
            raise unittest.SkipTest("no build with its label files")
        cls.v = Path(cls.p).parent.parent / "v9k"
        if not (cls.v / "game/v9p.bin").exists() or not (cls.v / "game2/zxfar.bin").exists():
            raise unittest.SkipTest("no converters' files beside the build")
        cls.g = labels(cls.p + ".labels")
        cls.rom = Path(cls.p + ".rom").read_bytes()
        cls.blob = (cls.v / "game/v9p.bin").read_bytes()
        cls.at = mkpat.layout((cls.v / "game/v9k.inc").read_text())
        cls.cut, cls.cols, cls.col = mkpat.parts(cls.blob, cls.at)

    def stream(self, name):
        g = self.g
        return b"".join(self.rom[at:at + n] for at, _, n in mkrom.tail_pieces(g[f"{name}_BANK"], g[f"{name}_AT"] - 0x8000, g[f"{name}_LEN"]))

    def test_map_1s_streams(self):
        for k, c in enumerate(self.cut):
            z = self.stream(f"V1P{k}")
            self.assertEqual(zx0.unpack(z), c, k)
            self.assertNotEqual(self.rom[(self.g["V9P_BANK"] + k) * BANK:][:len(c)], c, "they still lie plain in their old banks")
        n = (self.g["V9P_BANK"] + self.col) * BANK
        self.assertEqual(self.rom[n:n + len(self.cols)], self.cols, "the columns are not where the code reads them")

    def test_map_2s_streams(self):
        g, two = self.g, self.v / "game2"
        inc = (two / "v9zx.inc").read_text()
        n, second = (int(re.search(p, inc, re.M)[1]) for p in (r"^V9ZX_LEN: equ (\d+)", r"V9ZF_AT\+V9ZX_LEN\+(\d+)"))
        far = (two / "zxfar.bin").read_bytes()
        self.assertEqual(self.stream("V9ZF"), far[:n + second])
        self.assertEqual(b"".join(zx0.unpack(self.stream(f"V2P{k}")) for k in (0, 1)), zx0.unpack((two / "zxtit.bin").read_bytes()) + zx0.unpack(far[n + second:]))
        for name in ("V9ZF", "V2P0", "V2P1"):
            self.assertLessEqual(g[f"{name}_AT"] + g[f"{name}_LEN"], 0xA000, f"{name} goes over its bank's end")

    def test_the_code_names_them_all(self):
        t = re.sub(r";.*", "", (ROOT / "msx/v9k/v9zt.asm").read_text())
        self.assertEqual(re.findall(r"db ZP_SEG(\S*),(\w+)_BANK\s+dw (\w+)_AT", t),
                         [(p, f"V1P{k}", f"V1P{k}") for k, p in enumerate(("", "+80h", "+1", "+81h", "+2", "+82h", "+3"))])
        self.assertEqual(len(self.cut), mkpat.PAT_N)


class Played(Built):
    test_map_1s_streams = test_map_2s_streams = test_the_code_names_them_all = None
    TIMES = {"power-on": 1201.65, "START": 335.34}                              # ms: test ROM 65's set-ups, the blob plain in the ROM

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        if not (shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")):
            raise unittest.SkipTest("no C compiler")
        if not importlib.util.find_spec("numpy"):
            raise unittest.SkipTest("no numpy (the shared venv's python has it)")
        import machine
        cls.mc, cls.b = machine, machine.Build(cls.p)
        cls.set, cls.bank = cls.b.far(30)["v9_mapset"], cls.g["FAR30_BANK"]

    def setup(self, m, sec):
        """the next set-up: how long before it the unpacking had ended (s; None: not yet), its length in ms"""
        done, end = None, m.t + sec
        m.stop_at(self.set, self.bank)
        while m.run(sec=0.01) is None:
            self.assertLess(m.t, end, "no set-up came")
            on = m.peek("ZT_ON")
            done = None if on == 1 else done or m.t
        t0, sp = m.t, m.L.m_get(m.m, 1)
        back = m.peek(sp, 2)
        m.go_on(self.set)
        m.stop_at(back, None, lambda q: q.L.m_get(q.m, 1) == sp + 2)
        self.assertEqual(m.run(sec=3), back)
        m.go_on(back)
        return done and t0 - done, (m.t - t0) * 1000

    def start(self, noise):
        """a machine in the story's first pictures"""
        m = self.mc.Machine(self.b, opl=0, noise=noise)
        m.run(sec=11.0)
        m.key(8, 0, True)
        m.run(sec=0.9)
        m.key(8, 0, False)
        return m

    def patterns(self, m):
        """what the V9990 holds of map 1's two layers"""
        v = C.string_at(m.L.m_ptr(m.m, 2), 0x80000)
        return v[:self.at["FA_N"]] + v[0x40000:0x40000 + self.at["BA_N"]]

    def test_both_set_ups(self):
        want = b"".join(self.cut)
        for opl, slow, noise in ((1, 0, 5), (0, 15, 6)):
            m = self.mc.Machine(self.b, opl=opl, noise=noise, slow=slow)
            m.run(sec=0.5)
            for what, least in (("power-on", 1.0), ("START", 5.0)):
                left, ms = self.setup(m, 20)
                self.assertGreater(left or 0, least, f"{what}: the patterns were not ready {least} s before the set-up")
                self.assertEqual(self.patterns(m), want, what)
                if not slow:
                    self.assertLess(abs(ms - self.TIMES[what]), 0.1, what)
                if what == "power-on":
                    m.run(sec=8.0)
                    m.key(8, 0, True)
                    m.run(sec=0.9)
                    m.key(8, 0, False)

    def test_no_turn_in_the_whole_story(self):
        """as if an effect played all the time: fr_go unpacks everything at the story's end (ZT_ALL), before the set-up"""
        m = self.start(7)
        self.assertEqual(m.peek("ZT_ON"), 1)
        m.poke("ZT_ON", 3)                                                      # (3: a job that nobody gives a turn)
        m.stop_at("ZT_ALL")
        self.assertEqual(m.run(sec=20), self.g["ZT_ALL"])
        t = m.t
        m.poke("ZT_ON", 1)
        m.go_on(self.g["ZT_ALL"])
        left, _ = self.setup(m, 5)
        self.assertLess(m.t - t, 1.2)
        self.assertEqual(self.patterns(m), b"".join(self.cut))

    def test_a_thread_that_never_ran_is_noticed(self):
        m = self.start(8)
        m.poke("ZT_ON", 3)
        left, _ = self.setup(m, 20)
        self.assertNotEqual(self.patterns(m), b"".join(self.cut))

    def test_the_fronts_layer(self):
        g, m = self.b.far(15), self.mc.Machine(self.b, opl=0, noise=9)
        m.run(sec=6.0)
        n = self.g["FAR15_BANK"] * BANK + self.g["FV_ROM"] - 0xA000
        size = g["fv_end"] - self.g["FV_AT"]
        code = self.rom[n:n + size]
        self.assertGreater(len(set(code)), 100)
        got = bytes(m.peek(self.g["FV_AT"] + k) for k in range(size))
        self.assertLess(sum(x != y for x, y in zip(got, code)), 40, "the front's layer in RAM is not the ROM's")   # (its own operands are changed while it runs)


if __name__ == "__main__":
    unittest.main()
