"""ot0 (2026-12-24): the room in the ROM for round 9 (docs/ROM_BUDGET.md): the stretches of the far banks' code that nothing of this edition runs, left out where they lie (tools/mkrom.py --dead,
tools/v9k/ot0/dead.txt), two far banks in one (--join) and round 9's own head right behind round 8's, whose tables it shares (--next). Each check is shown to fail on a wrong input.

- the list: a line that is none, two that overlap, one whose names stand elsewhere in the code, one over what a set-up copies into the RAM are refused;
- a stretch left out: a ret at its start, zeros behind it, the jump table's entries that led into it on that ret; the rooms are what is left, and none under 64 bytes;
- two banks in one: no byte of either moves, and a byte of the first that would stand on living code of the second is refused;
- in the newest build: every living byte of those banks is the assembled code's, no entry of a jump table leads into what stands in a stretch now, and round 9's head follows round 8's;
- tools/v9k/ot0/deadrun.py: a game runs no byte of a stretch; with a line that calls living code dead it says so."""
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools")]
import mkrom  # noqa: E402
from test_eq1w import labels, newest  # noqa: E402

BANK, LIST = 0x2000, ROOT / "tools/v9k/ot0/dead.txt"
LABS = {"j_a": 0xA000, "j_b": 0xA003, "a": 0xA010, "b": 0xA100, "c": 0xA200, "d": 0xA210, "e": 0xA220}
CODE = (b"\xc3\x10\xa0\xc3\x00\xa1".ljust(16, b"\0") + bytes(range(1, 241)) + b"\x55" * 0x200).ljust(0x300, b"\x66")


def spec(text):
    with tempfile.TemporaryDirectory() as t:
        (Path(t) / "l").write_text(text)
        return mkrom.dead_spec(Path(t) / "l")


class The_list(unittest.TestCase):
    def test_a_line(self):
        self.assertEqual(spec("# why\n\nFAR 0100 0200 b c | w\nFAR4 1000 2000 x+8 end | w\n"), [("FAR", 0x100, 0x200, "b", "c"), ("FAR4", 0x1000, BANK, "x+8", "end")])
        for bad in ("FAR 0200 0100 b c | w", "FAR 0100 0200 b c", "FAR 0100 2001 b end | w", "FAR 0100 2000 b c | w", "FAR 0100 0200 b end | w", "V9P 0100 0200 b c | w"):
            with self.assertRaises(ValueError, msg=bad):
                spec(bad)

    def test_what_is_left(self):
        dead = spec("FAR4 0100 0200 b c | w\nFAR4 1000 2000 x end | w\nFAR5 0000 0800 x y | w\n")
        self.assertEqual(mkrom.dead_living("FAR4", dead), [(0, 0x100), (0x200, 0x1000)])
        self.assertEqual(mkrom.dead_living("FAR5", dead), [(0x800, BANK)])
        self.assertEqual(mkrom.dead_living("FAR6", dead), [(0, BANK)])
        with self.assertRaises(ValueError):
            mkrom.dead_living("FAR4", [*dead, ("FAR4", 0x1F0, 0x300, "x", "y")])

    def test_a_stretch_left_out(self):
        out, n = mkrom.dead_out(CODE, 0x100, 0x200, "b", "c", LABS, "FAR4", [("d", "e")])
        self.assertEqual((n, out[0x100], set(out[0x101:0x200])), (1, 0xC9, {0}))
        self.assertEqual(out[:0x100] + out[0x200:], CODE[:0x100] + CODE[0x200:])                    # (the entry j_b led there already: to the ret)
        out, n = mkrom.dead_out(CODE, 0x80, 0x200, "a+112", "c", LABS, "FAR4", [])
        self.assertEqual((n, out[3:6], out[0x80]), (1, b"\xc3\x80\xa0", 0xC9))
        for a, b, x, y, kept in ((0x101, 0x200, "b", "c", []), (0x100, 0x201, "b", "c", []), (0x100, 0x200, "nobody", "c", []), (0x200, 0x218, "c", "d+8", [("d", "e")])):
            with self.assertRaises(ValueError, msg=(x, y)):
                mkrom.dead_out(CODE, a, b, x, y, LABS, "FAR4", kept)

    def test_two_banks_in_one(self):
        host = CODE.ljust(BANK, b"\x77")
        dead = spec("FAR4 0100 0200 b c | w\nFAR5 0000 0140 x y | w\nFAR5 0180 2000 x end | w\n")
        out, n = mkrom.join_banks("FAR5", "FAR4", {"FAR4": host, "FAR5": bytes([9]) * 0x180}, dead)
        self.assertEqual((n, out[0x140:0x180]), (0x40, bytes([9]) * 0x40))
        self.assertEqual(out[:0x140] + out[0x180:], host[:0x140] + host[0x180:])
        self.assertEqual([r[3:5] for r in mkrom.dead_rooms(dead, {"FAR5": "FAR4"})], [(0x180, 0x200)])       # (63 bytes before the guest's: no room; none in the guest's own bank)
        self.assertEqual([r[3:5] for r in mkrom.dead_rooms(dead, {})], [(0x101, 0x200), (1, 0x140), (0x181, BANK)])
        for bad in ("FAR4 0100 0170 b c | w\nFAR5 0000 0140 x y | w\nFAR5 0180 2000 x end | w\n", "FAR4 0100 0200 b c | w\nFAR5 0000 0140 x y | w\n"):
            with self.assertRaises(ValueError):
                mkrom.join_banks("FAR5", "FAR4", {"FAR4": host, "FAR5": bytes([9]) * 0x180}, spec(bad))

    def test_right_behind(self):
        at, free = {"V9H8": (173, 5 * BANK - 9)}, {10, 11, 178, 179}
        self.assertEqual(list(mkrom.place_next(("V9H9", 2 * BANK, None), "V9H8", at, free)), [178, 179])
        for item, host, left in ((("V9H9", 2 * BANK + 1, None), "V9H8", free), (("V9H9", BANK, None), "V9H7", free), (("V9H9", BANK, None), "V9H8", {10, 11, 179})):
            with self.assertRaises(ValueError):
                mkrom.place_next(item, host, at, left)

    def test_the_makefiles_joins_are_the_tools(self):
        m = re.search(r"^V9JOINS = (.*)$", (ROOT / "Makefile").read_text(), re.M)[1]
        t = re.search(r"JOINS = (.*?),? *(?:#|$)", (ROOT / "tools/v9k/ot0/deadrun.py").read_text(), re.M)[1]
        self.assertEqual(dict(x.split("=") for x in m.split()), dict(re.findall(r'"(\w+)": "(\w+)"', t)))
        m = re.search(r"^V9R9SOUNDS = (.*)$", (ROOT / "Makefile").read_text(), re.M)[1]
        t = re.search(r"^SOUNDS = \((.*?)\)", (ROOT / "tools/v9k/ot0/deadrun.py").read_text(), re.M)[1]
        self.assertEqual([x.split("=")[0] for x in m.split()], re.findall(r'"(\w+)"', t))


class Built(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = newest()
        if not cls.p or not Path(cls.p + ".rom").exists() or not Path(cls.p + ".far58.bin").exists():
            raise unittest.SkipTest("no build of round 9 with its label files")
        cls.g, cls.rom, cls.dead = labels(cls.p + ".labels"), Path(cls.p + ".rom").read_bytes(), mkrom.dead_spec(LIST)
        cls.joins = dict(x.split("=") for x in re.search(r"^V9JOINS = (.*)$", (ROOT / "Makefile").read_text(), re.M)[1].split())

    def far(self, f):
        """(a far bank's assembled code, its labels)"""
        return Path(f"{self.p}.{f.lower()}.bin").read_bytes(), labels(f"{self.p}.{f.lower()}.labels")

    def wrong(self, rom):
        """what is not as it should be in ROM: (the bank, its offset): a living byte that is not the assembled code's, or a jump table's entry into what stands in a stretch now"""
        out = []
        for f in sorted({d[0] for d in self.dead}):
            code, labs = self.far(f)
            at, live = self.g[f + "_BANK"] * BANK, mkrom.dead_living(f, self.dead)
            entry = {v - 0xA000 for k, v in labs.items() if k[:2] == "j_" and 0xA000 <= v < 0xA100}
            for a, b in live:
                for k in range(a, min(b, len(code))):                                               # (behind the code a room may stand)
                    if rom[at + k] != code[k] and not any(e < k < e + 3 for e in entry):
                        out.append((f, k))
            for e in entry:
                if any(a <= e < b for a, b in live) and rom[at + e] == 0xC3:
                    to = int.from_bytes(rom[at + e + 1:at + e + 3], "little") - 0xA000
                    if not any(a <= to < b for a, b in live) and rom[at + to] != 0xC9:
                        out.append((f, e))
        return out

    def test_the_living_code_is_whole(self):
        self.assertEqual(self.wrong(self.rom), [])
        for g, h in self.joins.items():
            self.assertEqual(self.g[g + "_BANK"], self.g[h + "_BANK"], g)
        at = self.g["FAR16_BANK"] * BANK
        a, b = max(mkrom.dead_living("FAR27", self.dead), key=lambda r: r[1] - r[0])                 # (the longest piece of the second bank's code, in its middle)
        rom = bytearray(self.rom)
        rom[at + (a + b) // 2] ^= 1
        self.assertIn("FAR27", {f for f, _ in self.wrong(rom)})
        code, labs = self.far("FAR16")                                                              # (and an entry that leads into a stretch as it did before)
        e = next(v for k, v in labs.items() if k == "j_pm_need16") - 0xA000
        dead = [(f, *r) for f, *r in self.dead if (f, r[0]) != ("FAR16", 3)]
        rom, keep = bytearray(self.rom), self.dead
        rom[at + e:at + e + 3] = code[e:e + 3]
        try:
            type(self).dead = dead
            self.assertIn(("FAR16", e), self.wrong(rom))
        finally:
            type(self).dead = keep

    def test_round_9s_head_is_behind_round_8s(self):
        self.assertEqual(self.g["V9H9_BANK"], self.g["V9H8_BANK"] + 5)

    def test_a_game_runs_none_of_it(self):
        with tempfile.TemporaryDirectory() as t:
            (Path(t) / "l").write_text(LIST.read_text() + "FAR16 0BE2 1F00 x y | living code: the effects' player\n")
            run = [subprocess.Popen([sys.executable, str(ROOT / "tools/v9k/ot0/deadrun.py"), self.p, "--plays", "1", "--first", "6", "--seconds", "30", *more], stdout=subprocess.PIPE,
                                    stderr=subprocess.STDOUT, text=True) for more in ([], ["--dead", str(Path(t) / "l")])]
            said = [r.communicate(timeout=300)[0] for r in run]
        if "no C compiler" in said[0]:
            self.skipTest("no C compiler")
        self.assertEqual([r.returncode for r in run], [0, 1], said)
        self.assertRegex(said[0], r"1 games: \d+ stretches, 0 of them asked for")
        self.assertRegex(said[1], r"NOT DEAD FAR16 0BE2-1F00 x: \d+ of its bytes ran")


if __name__ == "__main__":
    unittest.main()
