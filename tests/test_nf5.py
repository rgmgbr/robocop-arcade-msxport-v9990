"""Step nf5 (2026-12-19): round 5's rules (the code's map 3, the narcotics factory). What the built ROM and the arcade's program bytes alone can prove;
the rules themselves are held to MAME's runs by tick (tools/v9k/nf5/r5cmp5.py). Every check is also given a wrong input, and must refuse it.

- map 3's places in the code that runs from RAM (msx/v9k/v9gate5.asm j5_hook): the bytes each one puts back when the round is over are the code's own,
  none meets another, and where each one goes there is code;
- the same of the places in RAM2 and the overlay (r5_tab): the round's set-up copies those areas again, so only their number and their order count;
- the crane's two sounds $1B and $1C (tools/v9k/nf5/mkr5sfx.py): their rows in the effects' table lead to their samples, whole, in what the effects'
  window plays, with the silence that ends a sound;
- tools/mkrom.py place_fills: a piece of known length goes into the bank that is too short for code, when it fits;
- the rifle's points and the solids' against the arcade's tables."""
import os
import re
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = Path(os.environ.get("BUILD") or ROOT / "build")
sys.path[:0] = [str(ROOT / "tools")]
import mkrom  # noqa: E402

PROG = BUILD / "arcade" / "maincpu.bin"


def built():
    """the newest V9990 build's prefix that has map 3's rules, or None"""
    d = BUILD / "rom"
    f = [p for p in d.glob("game_v9k*.far43.labels") if p.with_name(p.name[:-len(".far43.labels")] + ".rom").exists()] if d.is_dir() else []
    return d / max(f, key=lambda p: p.stat().st_mtime).name[:-len(".far43.labels")] if f else None


def labels(path):
    out = {}
    for m in re.finditer(r"(?m)^(\w+):\s+equ\s+\$([0-9a-fA-F]+)", Path(path).read_text()):
        out.setdefault(m[1], int(m[2], 16))
    return out


PRE = built()


def places(far, lab):
    """j5_hook: [(address, its own three bytes, map 3's three bytes)] from FAR43's bytes"""
    a, b = lab["j5_hook"] - 0xA000, lab["j5_hke"] - 0xA000
    return [(struct.unpack_from("<H", far, i)[0], far[i + 2:i + 5], far[i + 5:i + 8]) for i in range(a, b, 8)]


def wrong_places(rows, code, lab):
    """what is wrong with the places: code = 4000h-7FFFh as the ROM has it"""
    out, mine = [], [(lab[f"{n}_AT"], lab[f"{n}_AT"] + lab[b] - lab[a]) for n, a, b in (("J5", "j5_img", "j5_end"), ("J6", "j6_img", "j6_end"), ("T5", "t5_img", "t5_ime"))]
    for at, own, new in rows:
        if not 0x4000 <= at <= 0x7FFD:
            out.append(f"{at:04X}h: not in page 1")
        elif code[at - 0x4000:at - 0x3FFD] != own:
            out.append(f"{at:04X}h: the code has {code[at - 0x4000:at - 0x3FFD].hex()}, the place puts back {own.hex()}")
        if any(a < at + 3 and at < b for a, b in mine):
            out.append(f"{at:04X}h: inside map 3's own code")
        to = new[1] | new[2] << 8
        if new[0] in (0xCD, 0xC3, 0xC2, 0xCA, 0xD2, 0xDA, 0xCC, 0xC4, 0x21) and 0x5800 <= to < 0x5F00 and not any(a <= to < b for a, b in mine):
            out.append(f"{at:04X}h: goes to {to:04X}h, where map 3 has no code")
    s = sorted(at for at, _, _ in rows)
    return out + [f"{a:04X}h and {b:04X}h meet" for a, b in zip(s, s[1:]) if b < a + 3]


@unittest.skipUnless(PRE, "no built V9990 ROM with map 3's rules")
class Places(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom, cls.lab = Path(f"{PRE}.rom").read_bytes(), labels(f"{PRE}.far43.labels")
        cls.far = cls.rom[cls.lab["FAR43_BANK"] * 0x2000:][:0x2000]
        cls.rows = places(cls.far, cls.lab)

    def test_every_place_puts_back_what_stood_there(self):
        self.assertGreater(len(self.rows), 20)
        self.assertEqual(wrong_places(self.rows, self.rom[:0x4000], self.lab), [])

    def test_a_wrong_one_is_told(self):
        at, own, new = self.rows[3]
        code = bytearray(self.rom[:0x4000])
        code[at - 0x4000] ^= 1
        self.assertEqual(len(wrong_places(self.rows, bytes(code), self.lab)), 1)
        self.assertEqual(len(wrong_places(self.rows + [(at + 1, code[at - 0x3FFF:at - 0x3FFC], new)], self.rom[:0x4000], self.lab)) > 0, True)
        lost = [(a, o, bytes([0xCD]) + struct.pack("<H", self.lab["J6_AT"] + self.lab["j6_end"] - self.lab["j6_img"] + 5)) if a == at else (a, o, n)
                for a, o, n in self.rows]
        self.assertIn("map 3 has no code", "".join(wrong_places(lost, self.rom[:0x4000], self.lab)))

    def test_the_set_ups_places(self):
        a, b = self.lab["r5_tab"] - 0xA000, self.lab["r5_tabe"] - 0xA000
        self.assertEqual((b - a) % 5, 0)
        at = sorted(struct.unpack_from("<H", self.far, i)[0] for i in range(a, b, 5))
        self.assertTrue(all(y >= x + 3 for x, y in zip(at, at[1:])), at)


def sound(rom, tab, cmd):
    """(place in the ROM, length, volume, channels) of an effect's row"""
    r = rom[tab + 8 * cmd:][:8]
    return ((r[0] + 64) & 255) * 0x2000 + (r[1] | r[2] << 8) - 0xA000, r[3] | r[4] << 8, r[7], r[5]


def wrong_sound(rom, tab, cmd, want):
    """what is wrong with an effect: want = its samples as made"""
    at, n, vol, _ = sound(rom, tab, cmd)
    out = []
    if n != len(want) or rom[at:at + n] != want:
        out.append(f"${cmd:02X}: {n} bytes at {at:06X}h are not its {len(want)} samples")
    if at // 0x2000 != (at + max(n, 1) - 1) // 0x2000 or (at + n - 1) % 0x2000 > 0x17BF:
        out.append(f"${cmd:02X}: not in one bank's playable part")
    if any(rom[at + n - 64:at + n]):
        out.append(f"${cmd:02X}: no silence at its end")
    if not vol:
        out.append(f"${cmd:02X}: volume 0")
    return out


@unittest.skipUnless(PRE, "no built V9990 ROM with map 3's rules")
class Sounds(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = Path(f"{PRE}.rom").read_bytes()
        cls.tab = 63 * 0x2000 + labels(f"{PRE}.snd.labels")["sfx_tab"] - 0x8000
        made = next((p.parent for p in sorted(BUILD.glob("v9k/**/r5s.bin"))), None)
        if made is None:
            raise unittest.SkipTest("the two sounds' files are not built")
        tail = (made / "r5s1b.bin").read_bytes()
        n = sound(cls.rom, cls.tab, 0x1B)[1]
        cls.want = {0x1B: tail[:n], 0x1C: (made / "r5s.bin").read_bytes()}
        cls.rest = tail[n:]

    def test_both_are_whole(self):
        for cmd, want in self.want.items():
            self.assertEqual(wrong_sound(self.rom, self.tab, cmd, want), [])
        self.assertFalse(any(self.rest))                                     # (nothing of $1B past the length its row gives)

    def test_a_wrong_one_is_told(self):
        for cmd, want in self.want.items():
            at, n, _, _ = sound(self.rom, self.tab, cmd)
            for place, v in ((at + 100, 0x55), (at + n - 1, 1), (self.tab + 8 * cmd + 3, 7), (self.tab + 8 * cmd + 7, 0)):
                bad = bytearray(self.rom)
                bad[place] = v if bad[place] != v else v ^ 2
                self.assertNotEqual(wrong_sound(bytes(bad), self.tab, cmd, want), [], (hex(cmd), hex(place)))

    def test_the_crane_asks_both(self):
        text = (ROOT / "msx" / "crane.asm").read_text()
        for cmd in (0x1B, 0x1C):
            self.assertRegex(text, rf"ld a,0{cmd:02X}h[^\n]*\n(?:[^\n]*\n){{0,3}}?\s+(?:call|jp) \w*sfx")


class Fills(unittest.TestCase):
    """round 5's sound $1C went where no code fits: the bank whose end holds the guard's tag"""
    FREE, SHORT = {46, 48, 52, 254}, {254: 0x1FF0}

    def test_data_takes_the_short_bank(self):
        at, _ = mkrom.place_fills((("CODE", 1, False), ("R5S", 6080, False)), self.FREE, frozenset(), self.SHORT)
        self.assertEqual((at["R5S"], at["CODE"] in (46, 48, 52)), (254, True))

    def test_too_long_for_it(self):
        at, _ = mkrom.place_fills((("R5S", 0x1FF1, False),), self.FREE, frozenset(), self.SHORT)
        self.assertNotEqual(at["R5S"], 254)


def arcade_points(prog, typ):
    """a solid's points: its code ($1B3FA) in the table at $1DBA, BCD"""
    return struct.unpack_from(">I", prog, 0x1DBA + 4 * (prog[0x1B3FA + typ] & 0x7F))[0]


@unittest.skipUnless(PROG.exists(), "no arcade program (arcade/robocop.zip)")
class Points(unittest.TestCase):
    def test_the_rifle(self):
        prog = PROG.read_bytes()
        m = re.search(r"spk_w3:\n\s+if J5B.*?ld \(ix\+SO_PTS\+1\),0(\w\w)h", (ROOT / "msx" / "solids.asm").read_text(), re.S)
        self.assertEqual(int(m[1], 16) << 8, arcade_points(prog, 5))
        bad = bytearray(prog)
        bad[0x1B3FA + 5] ^= 1
        self.assertNotEqual(int(m[1], 16) << 8, arcade_points(bytes(bad), 5))

    def test_the_rounds_solids(self):
        prog, f = PROG.read_bytes(), BUILD / "level" / "stage3_props_solids.txt"
        if not f.exists():
            self.skipTest("stage3_props_solids.txt is not built")
        rows = [[int(v) for v in ln.split()[1:]] for ln in f.read_text().splitlines() if ln.startswith("obj ")]
        self.assertEqual(len(rows), 15)
        self.assertEqual([r[:4] for r in rows if r[0] != 0x11 and r[3] != arcade_points(prog, r[0])], [])


if __name__ == "__main__":
    unittest.main()
