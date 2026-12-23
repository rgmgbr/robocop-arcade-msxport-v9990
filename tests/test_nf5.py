"""Step nf5 (2026-12-19): round 5's rules (the code's map 3, the narcotics factory). What the built ROM and the arcade's program bytes alone can prove;
the rules themselves are held to MAME's runs by tick (tools/v9k/nf5/r5cmp5.py). Every check is also given a wrong input, and must refuse it.

- map 3's places in the code that runs from RAM (msx/v9k/v9gate5.asm j5_hook): the bytes each one puts back when the round is over are the code's own,
  none meets another, and where each one goes there is code;
- the same of the places in RAM2 and the overlay (r5_tab): the round's set-up copies those areas again, so only their number and their order count;
- the crane's two sounds $1B and $1C (tools/v9k/nf5/mkr5sfx.py): their rows in the effects' table lead to their samples, whole, in what the effects'
  window plays, with the silence that ends a sound;
- tools/mkrom.py place_fills: a piece of known length goes into the bank that is too short for code, when it fits;
- the rifle's points and the solids' against the arcade's tables;
- a new bullet's whole first tick (j5i_fm), at an arm's length, farther away and into the ground, with map 3's places in and out;
- the checks' switch W5_OFF (everybody comes in at once, no gate) is 0 in play: the round's set-up clears it and no code sets it;
- the rolling grenade (r5_grh) in a small Z80 (tools/v9k/nf0/z80mini.py) on a drum's top, beside another drum and on the floor: the places, tick by
  tick, of MAME's runs."""
import os
import re
import struct
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = Path(os.environ.get("BUILD") or ROOT / "build")
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/v9k/nf0"), str(ROOT / "tools/v9k/nf5")]
import mkrom  # noqa: E402
import r5log5  # noqa: E402
import r5seen  # noqa: E402
import z80mini  # noqa: E402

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


def who_writes(name, text):
    """the lines of a source that give `name` a value or take its address; what reads it (ld a,(name)) is not one of them"""
    out, last = [], ""
    for ln in text.splitlines():
        code = ln.split(";")[0].strip()
        if re.search(rf"\b{name}\b", code) and not re.match(rf"({name}:\s+equ\b|\w+:\s+equ\s+{name}\+1$|(\w+:\s*)?ld\s+a,\({name}\)$)", code):
            out.append((last, code))
        last = code or last
    return out


@unittest.skipUnless(PRE, "no built V9990 ROM with map 3's rules")
class Switch(unittest.TestCase):
    """W5_OFF: the checks against MAME let everybody in at once (tools/v9k/nf5/r5p5.tcl ::r5_nogate). In play it is 0, whatever the RAM held"""

    @classmethod
    def setUpClass(cls):
        cls.rom, cls.lab = Path(f"{PRE}.rom").read_bytes(), labels(f"{PRE}.far43.labels")
        cls.far = cls.rom[cls.lab["FAR43_BANK"] * 0x2000:][:0x2000]

    NAMES = {"XG_OFF": ("W7_OFF", "W5_OFF"), "W8_OFF": ("W7_OFF",)}              # (its other names, each followed too: v9gate5.asm's own, and round 8's in ram.inc, oc4)

    @classmethod
    def writers(cls, src):
        """every line that sets it, under any of its names; an equate that gives it one more name, which NAMES does not hold, is one too"""
        known = [rf"{n}:\s+equ {x}" for n, xs in cls.NAMES.items() for x in xs]
        return [(n, w) for n, t in src.items() for name in ("W5_OFF", "W7_OFF", *cls.NAMES) for w in who_writes(name, t) if not re.fullmatch("|".join(known), w[1])]

    def test_no_source_sets_it(self):
        src = {p.name: p.read_text(errors="replace") for p in sorted((ROOT / "msx").rglob("*")) if p.suffix in (".asm", ".inc")}
        self.assertEqual(re.findall(r"(?m)^XG_OFF:\s+equ (\w+)", src["v9gate5.asm"]), ["W7_OFF", "W5_OFF"])      # (one source for rounds 5 and 7: om4)
        self.assertEqual(re.findall(r"(?m)^W8_OFF:\s+equ (\w+)", src["ram.inc"]), ["W7_OFF"])
        self.assertEqual(self.writers(src), [("v9g5ram.inc", ("xor a", "ld (XG_OFF),a"))])                       # (r5_ram, a file of its own since ot4)
        for more in ("        ld a,1\n        ld (W8_OFF),a\n", "        ld hl,W8_OFF\n        inc (hl)\n", "W9_OFF: equ W7_OFF\n", "W9_OFF: equ W8_OFF\n"):
            self.assertEqual(len(self.writers(dict(src, **{"far23.asm": src["far23.asm"] + more}))), 2, more)
        self.assertTrue(who_writes("W5_OFF", "        ld a,1\n        ld (W5_OFF),a\n"))
        self.assertTrue(who_writes("W5_OFF", "        ld hl,W5_OFF\n        inc (hl)\n"))
        self.assertEqual(who_writes("W5_OFF", "W5_OFF: equ W5_SG+1 ; x\nJ5_END: equ W5_OFF+1\n        ld a,(W5_OFF) ; y\n"), [])

    def test_no_built_code_sets_it(self):
        at = struct.pack("<H", self.lab["W5_OFF"])
        got = {}
        for p in sorted(Path(PRE).parent.glob(Path(PRE).name + ".*.bin")):
            d, n = p.read_bytes(), p.name[len(Path(PRE).name) + 1:-4]
            for op in (b"\x32", b"\x22", b"\x21", b"\x11", b"\x01", b"\xED\x43", b"\xED\x53", b"\xED\x73"):
                if d.count(op + at):
                    got[n, op.hex()] = d.count(op + at)
        self.assertEqual(got, {("far43", "32"): 1})

    def test_the_set_up_clears_it(self):
        def after(patch=None):
            m = Ram(self.rom, self.far)
            for a in range(0xC000, 0xF380):
                m.b[a] = 0xFF
            for a, v in (patch or {}).items():
                m.b[a] = v
            z80mini.Z80(m).call(self.lab["r5_ram"])
            w = self.lab["W5_L"]
            return m.b[self.lab["W5_OFF"]], sum(m.b[w:w + 2 * self.lab["W5_M"]])
        self.assertEqual(after(), (0, 0))
        at = self.far.index(b"\x32" + struct.pack("<H", self.lab["W5_OFF"])) + 0x9FFF
        self.assertEqual(self.far[at - 0xA000], 0xAF)
        self.assertNotEqual(after({at: 0x2F})[0], 0)                          # (cpl for its xor a)


class Ram:
    """64 KiB with the ROM's page 1 and FAR43 at A000h"""

    def __init__(self, rom, far):
        self.b = bytearray(0x10000)
        self.b[0x4000:0x8000] = rom[:0x4000]
        self.b[0xA000:0xC000] = far

    def rd(self, a):
        return self.b[a & 0xFFFF]

    def wr(self, a, v):
        self.b[a & 0xFFFF] = v

    def word(self, a):
        return self.b[a] | self.b[a + 1] << 8


@unittest.skipUnless(PRE, "no built V9990 ROM with map 3's rules")
class Bullet(unittest.TestCase):
    """task_17's tick for a bullet made in the same tick: MAME n5q 538, the muzzle at (430,703), he at (423,752): it hits him at (425,703)"""

    @classmethod
    def setUpClass(cls):
        cls.rom, cls.lab = Path(f"{PRE}.rom").read_bytes(), labels(f"{PRE}.far43.labels")
        cls.far = cls.rom[cls.lab["FAR43_BANK"] * 0x2000:][:0x2000]

    def fire(self, x, y, way, ground=0, inside=True):
        """(the losses asked, the bullet's record) after eb_fire with map 3's places in the code or not"""
        m, L = Ram(self.rom, self.far), self.lab
        if inside:
            for n, a, b in (("J5", "j5_img", "j5_end"), ("J6", "j6_img", "j6_end")):
                d = self.far[L[a] - 0xA000:L[b] - 0xA000]
                m.b[L[f"{n}_AT"]:L[f"{n}_AT"] + len(d)] = d
            for at, _, new in places(self.far, L):
                m.b[at:at + 3] = new
        for n, v, size in (("rx", 423, 2), ("ry", 752, 2), ("cam_x", 0, 2), ("cam_y", 512, 2), ("r_state", 0, 1), ("r_dir", 2, 1), ("st_bbank", 0, 1), ("st_flags", 1, 1), ("t_run", 1, 1)):
            m.b[L[n]:L[n] + size] = v.to_bytes(size, "little")
        z, loss = z80mini.Z80(m), []
        z.traps[L["gnd_probe"]] = lambda c: c.r.__setitem__("A", ground)
        z.traps[L["robo_loss"]] = lambda c: loss.append(c.r["A"])
        for n in ("fx_far", "sfx", "pump"):
            z.traps[L[n]] = lambda c: None
        z.ix = 0x9000
        z.r["A"], z.r["C"] = way, 2
        z.setp("HL", x), z.setp("DE", y)
        z.call(L["eb_fire"])
        a = L["eb_tab"]
        return loss, (m.word(a + 3), m.word(a + 6), m.b[a + 12])

    def test_at_an_arms_length(self):
        loss, (x, y, spark) = self.fire(430, 703, 8)
        self.assertEqual((len(loss), x, y, spark), (1, 425, 703, 4))

    def test_farther_away(self):
        self.assertEqual(self.fire(480, 703, 8)[0], [])
        self.assertEqual(self.fire(480, 703, 8)[1][2], 0)

    def test_into_the_ground(self):
        loss, (_, _, spark) = self.fire(430, 703, 8, ground=3)
        self.assertEqual((loss, spark), ([], 3))

    def test_the_other_rounds_keep_theirs(self):
        loss, (x, y, spark) = self.fire(430, 703, 8, inside=False)
        self.assertEqual((loss, x, y, spark), ([], 425, 703, 0))


# the rolling grenade
ROLL = 80                                                                    # msx/equ.inc GR_ROLL
DRUM = (692, 716, 703)                                                       # the drum at (704,727): its ground box's sides, its top


@unittest.skipUnless(PRE, "no built V9990 ROM with map 3's rules")
class Grenade(unittest.TestCase):
    """obj_1e ($A626) and obj_after ($76AE) from the tick a grenade lands"""
    IX = 0x8000

    @classmethod
    def setUpClass(cls):
        cls.rom, cls.lab = Path(f"{PRE}.rom").read_bytes(), labels(f"{PRE}.far43.labels")
        cls.fix = labels(f"{PRE}.labels")
        cls.far = cls.rom[cls.lab["FAR43_BANK"] * 0x2000:][:0x2000]

    def roll(self, x, y, left, solids=(DRUM,), floor=751, patch=None):
        """[(x, y)] of the arcade from the landing tick to its end: the port's moves (eb_move), then r5_grh"""
        m = Ram(self.rom, self.far)
        for a, v in (patch or {}).items():
            m.b[a] = v
        z, ix = z80mini.Z80(m), self.IX
        gx = self.lab["J5_GX"]

        def probe(c):                                                        # gnd_probe: HL = x, DE = y
            px, py = c.pair("HL"), c.pair("DE")
            c.r["A"] = int(py > floor or any(a <= px < b and py > t for a, b, t in solids))
        z.traps[self.fix["gnd_probe"]] = probe
        z.traps[(self.lab["X18_gr4_h"] - self.lab["RS5_18"]) & 0xFFFF] = lambda c: None
        m.b[ix:ix + 16] = bytes([ROLL + 18, 16, 0, x & 255, x >> 8, 0, (y - 7) & 255, (y - 7) >> 8, 0, 254 if left else 2, 0, 0, 0, 0, 0, 0])
        out = []
        while len(out) < 40:
            xa, ya = (m.b[ix + 2] | m.word(ix + 3) << 8), (m.b[ix + 5] | m.word(ix + 6) << 8)
            m.b[gx:gx + 3] = bytes([m.b[ix + 2], m.b[ix + 3], m.b[ix + 4]])
            if out:                                                          # (the landing tick has had its move: the x before it is given)
                sg = lambda v: v - 0x10000 if v & 0x8000 else v
                xa, ya = xa + sg(m.word(ix + 8)), ya + sg(m.word(ix + 10))
                m.b[ix + 2], m.b[ix + 3], m.b[ix + 4] = xa & 255, xa >> 8 & 255, xa >> 16
                m.b[ix + 5], m.b[ix + 6], m.b[ix + 7] = ya & 255, ya >> 8 & 255, ya >> 16
                m.b[ix] -= 1
                if m.b[ix] == ROLL:
                    return out + [(m.word(ix + 3), m.word(ix + 6) + 7)]
            z.ix = ix
            z.call(self.lab["r5_grh"])
            out.append((m.word(ix + 3), m.word(ix + 6) + 7))
        return out

    # MAME's run n5q: ticks 1085-1102 (it lands at x 702 on the drum's top), 1135-1148
    FALL = [(x, 703) for x in range(700, 685, -2)] + [(685, 704), (685, 706), (684, 709), (684, 713), (683, 718), (683, 724), (682, 731), (682, 738), (681, 745), (681, 745)]

    def test_it_falls_off_a_drum(self):
        self.assertEqual(self.roll(702, 703, True), self.FALL)

    def test_it_stops_at_a_drums_side(self):
        got = self.roll(730, 751, True)                                      # (its probe is 5 px ahead: 721 - 5 is the first x in the box, its x kept)
        self.assertEqual(got, [(728, 751), (726, 751), (724, 751), (722, 751)] + [(722, 751)] * 14)

    def test_it_rolls_its_time_on_the_floor(self):
        got = self.roll(800, 751, False, ())
        self.assertEqual(got, [(800 + 2 * min(i, 17), 751) for i in range(1, 19)])

    def test_it_lands_again(self):
        got = self.roll(702, 703, True, floor=719)                           # (as the arcade's list reads, no run of MAME's shows it: 6 px down in
        self.assertEqual(got[12:], [(683, 718)] + [(683, 719)] * 5)          # that tick, its side probe is in the floor: it stands from then on)

    def test_a_wrong_one_is_told(self):
        at = self.lab["r5gr4"]                                               # (its fall's cp 7)
        self.assertEqual(self.far[at - 0xA000:at - 0x9FFE], bytes([0xFE, 7]))
        self.assertNotEqual(self.roll(702, 703, True, patch={at + 1: 3}), self.FALL)


class Seen(unittest.TestCase):
    """tools/v9k/nf5/r5seen.py: nobody alive vanishes inside the picture, nobody comes out of nothing in it"""

    def log(self, people, n=60):
        """a run's log: PEOPLE's (slot, type, first tick, last tick, x at the first, its step a tick, action), the window at 256 to 511"""
        with tempfile.TemporaryDirectory() as d:
            out = []
            for t in range(1, n + 1):
                out.append(f"T {t} 1.0 0 R 384 992 0 2 0 0 752 0 0 40 3 0 80 64 4 00 0")
                for slot, typ, a, b, x, step, act in people:
                    if a <= t <= b:
                        out.append(f"O {t} {slot} {typ} 1 {x + step * (t - a)} 991 0 0 {act} 1 0")
            Path(d, "r5_log.txt").write_text("\n".join(out) + "\n")
            return r5seen.seen(r5log5.Log(d))

    def test_a_walk_through_the_window(self):
        gone, came, near = self.log([("S1", 0x2B, 5, 60, 523, -3, 1), ("C8", 0x2B, 9, 50, 240, -4, 1)])
        self.assertEqual((gone, came), ([], []))
        self.assertEqual(near, [(11, 5, "$2B"), (16, 9, "$2B")])

    def test_a_killed_one_flies_off(self):
        gone, came, _ = self.log([("S1", 1, 5, 20, 523, -3, 1), ("S1", 2, 21, 60, 478, 2, 5)])
        self.assertEqual((gone, came), ([], []))

    def test_a_doorway(self):
        gone, came, _ = self.log([("S1", 1, 5, 20, 431, 0, 255), ("S1", 1, 21, 60, 431, 1, 1)])
        self.assertEqual((gone, came), ([], []))

    def test_who_vanishes_or_pops_in_is_told(self):
        self.assertEqual(self.log([("S1", 0x2B, 5, 40, 523, -3, 1)])[0], [(40, "S1", "$2B", 418, 991)])
        self.assertEqual(self.log([("C9", 0x1D, 30, 60, 400, 1, 1)])[1], [(30, "C9", "$1D", 400, 991)])
        self.assertEqual(self.log([("S1", 1, 5, 20, 523, -3, 1), ("S1", 1, 21, 60, 400, 1, 1)])[0], [(20, "S1", "$01", 478, 991)])   # (another man in his place)


if __name__ == "__main__":
    unittest.main()
