"""jytime (2026-12-19, the user's order for every round): TIME's label and digits turn red under 0:30, as the arcade's.

The arcade ($2292 hud_time) draws them in palette 6, and in palette 2 while the clock's BCD word is under $30. Here their one pen, which no
other glyph of the HUD's top group has, gets the other colour in the runs that every blank writes to the palette (SWRAM):
- the three heads (rounds 1, 2 and 4) hold TIME's yellow at the same place of those runs, V9_TCOL, and its pen is in TIME's glyphs alone;
- msx/v9k/v9hud.asm hb_r0 to hb_r1, run here from the build's bytes for every clock and every count of shots: the colour, the digits,
  the weapon's count and POWER's label, and no other write. It is 109 bytes long, as before, so nothing after it moves.
What it looks like was seen in play: tools/v9k/jytime/clock.tcl and clock.py.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ROM = ROOT / "build/rom"
HEADS = [ROOT / "build/v9k" / g for g in ("game", "game2", "game4")]
PEN = 14                                                    # TIME's, of the glyphs' first picture


def built():
    """the newest game build's prefix in build/rom, or None"""
    b = [p for p in ROM.glob("game_v9k*.far30.bin") if (ROM / p.name.replace(".bin", ".labels")).exists()]
    return max(b, key=lambda p: p.stat().st_mtime).name[:-len(".far30.bin")] if b else None


def equs(text):
    return {m[1]: int(m[2]) for m in re.finditer(r"^(\w+):\s+equ (\d+)\b", text, re.M)}


def names(pre, seg=None):
    f = ROM / (f"{pre}.{seg}.labels" if seg else f"{pre}.labels")
    return {m[1]: int(m[2], 16) for m in re.finditer(r"^(\w+):\s+equ\s+\$([0-9a-fA-F]+)", f.read_text(), re.M)}


def runs(d):
    """a swap's runs from d: [(the first palette entry, where its bytes stand, their count)]"""
    out, at = [], 1
    for _ in range(d[0]):
        out.append((d[at] >> 2, at + 2, d[at + 1]))
        at += 2 + d[at + 1]
    return out


def pens(cell):
    return {p for b in cell for p in (b >> 4, b & 15)}


def play(code, org, end, mem):
    """runs the few instructions that hb_r0 to hb_r1 uses; returns the writes {address: byte}"""
    r, c, z, pc, out = dict.fromkeys("ahlde", 0), 0, 0, org, {}
    regs = {7: "a", 4: "h", 5: "l", 2: "d", 3: "e"}
    word = lambda: code[pc - org + 1] + 256 * code[pc - org + 2]
    for _ in range(200):
        if pc == end:
            return out
        op, n = code[pc - org], code[pc - org + 1]
        step = 1
        if op == 0x00:
            pass
        elif op == 0x3A:                                    # ld a,(nn)
            r["a"], step = mem[word()], 3
        elif op in (0x21, 0x11):                            # ld hl,nn; ld de,nn
            (r["l"], r["h"]) = (n, code[pc - org + 2])
            assert op == 0x21
            step = 3
        elif op == 0x22:                                    # ld (nn),hl
            out[word()], out[word() + 1], step = r["l"], r["h"], 3
        elif op == 0xED and n == 0x5B:                      # ld de,(nn)
            at = code[pc - org + 2] + 256 * code[pc - org + 3]
            r["e"], r["d"], step = mem[at], mem[at + 1], 4
        elif op == 0xCB and n == 0x7F:                      # bit 7,a
            z, step = int(not r["a"] & 0x80), 2
        elif op in (0x18, 0x20, 0x38):                      # jr, jr nz, jr c
            step = 2 + ((n ^ 0x80) - 0x80 if {0x18: True, 0x20: not z, 0x38: bool(c)}[op] else 0)
        elif op == 0x0F:                                    # rrca
            c = r["a"] & 1
            r["a"] = r["a"] >> 1 | c << 7
        elif op == 0xE6:                                    # and n
            r["a"], c, step = r["a"] & n, 0, 2
        elif op in (0xC6, 0xD6, 0xDE):                      # add a,n; sub n; sbc a,n
            v = r["a"] + n if op == 0xC6 else r["a"] - n - (c if op == 0xDE else 0)
            r["a"], c, step = v & 255, int(not 0 <= v < 256), 2
        elif op == 0x87:                                    # add a,a
            v = 2 * r["a"]
            r["a"], c = v & 255, v >> 8
        elif op in (0x24, 0x2C):                            # inc h; inc l
            k = "h" if op == 0x24 else "l"
            r[k] = (r[k] + 1) & 255
        elif op == 0x26:                                    # ld h,n
            r["h"], step = n, 2
        elif op in (0x4F, 0x79):                            # ld c,a; ld a,c
            if op == 0x4F:
                r["c"] = r["a"]
            else:
                r["a"] = r["c"]
        elif 0x40 <= op < 0x80 and (op >> 3 & 7) in regs and (op & 7) in regs:
            r[regs[op >> 3 & 7]] = r[regs[op & 7]]
        else:
            raise AssertionError(f"an instruction this test does not know: {op:02X}h at {pc:04X}h")
        pc += step
    raise AssertionError("it never ends")


@unittest.skipUnless(all((h / "v9h.bin").exists() and (h / "v9k.inc").exists() for h in HEADS), "no build tree")
class Pen(unittest.TestCase):
    def test_the_three_heads(self):
        want = None
        for h in HEADS:
            with self.subTest(h.name):
                e, d = equs((h / "v9k.inc").read_text()), (h / "v9h.bin").read_bytes()
                got = [e[k] for k in ("V9_TCOL", "V9_TYEL", "V9_TRED")]
                want = want or got
                self.assertEqual(got, want)                 # hud_build has one place and two colours for every round
                self.assertEqual(got[1:], [28, 2 + 256 * 7])
                blank = d[e["V9_SW_BLANK"]:]
                (ent, at, n), = [x for x in runs(blank) if x[1] <= e["V9_TCOL"] < x[1] + x[2]]
                self.assertEqual((e["V9_TCOL"] - at) % 3, 1)            # the G of an entry
                k = ent + (e["V9_TCOL"] - at) // 3
                self.assertEqual(k & 15, PEN)
                self.assertEqual(blank[e["V9_TCOL"] - 1:e["V9_TCOL"] + 2], bytes((28, 28, 0)))
                # no other run of the blank writes that entry after it (the last write would win)
                self.assertEqual([x for x in runs(blank) if x[0] <= k < x[0] + x[2] // 3], [(ent, at, n)])

    def test_the_pen_is_times_alone(self):
        """the glyphs are round 1's head's on every round; rounds 2 and 4 send their pens through a table"""
        e, d = equs((HEADS[0] / "v9k.inc").read_text()), (HEADS[0] / "v9h.bin").read_bytes()
        time = {v for k, v in e.items() if k.startswith("GL_TOP_6")}
        self.assertEqual(len(time), 14)
        cells = {v: d[e["V9_GLYPH"] + 65 * (v - 1) + 1:][:32] for k, v in e.items() if k.startswith("GL_TOP_")}
        self.assertEqual({g for g, c in cells.items() if PEN in pens(c)}, time)
        for f, name, shift in (("v9draw.asm", "M5_T0", 0), ("v9hud4.asm", "h4_t0", 0), ("v9hud4q.asm", "h4q_t0", 4)):
            row = re.search(rf"^{name}:\s+db ([^;\n]*)", (ROOT / "msx/v9k" / f).read_text(), re.M)[1]
            t = [int(x[:-1], 16) if x.endswith("h") else int(x) for x in re.split(r",\s*", row.strip())]
            self.assertEqual([p for p in range(16) if t[p] >> shift == PEN], [PEN], name)

    @unittest.skipUnless(built(), "no build tree")
    def test_the_weapons_own_icons(self):
        """round 2's and round 4's, which are not among the glyphs"""
        pre = built()
        for seg, name, n in (("far33", "m3_wpi", 128), ("far35", "m3_wpi", 128), ("far35", "m4_wpi3", 256)):
            at = names(pre, seg)[name] - 0xA000
            self.assertNotIn(PEN, pens((ROM / f"{pre}.{seg}.bin").read_bytes()[at:at + n]), (seg, name))


@unittest.skipUnless(built() and (HEADS[0] / "v9k.inc").exists(), "no build tree")
class Clock(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pre = built()
        cls.far, cls.lab, cls.e = names(pre, "far30"), names(pre), equs((HEADS[0] / "v9k.inc").read_text())
        cls.lab = {**cls.lab, **cls.far}
        cls.code = (ROM / f"{pre}.far30.bin").read_bytes()[cls.lab["hb_r0"] - 0xA000:][:cls.lab["hb_r1"] - cls.lab["hb_r0"] + 3]

    def one(self, ammo, m, s):
        lab, e, hudg = self.lab, self.e, self.lab["HUDG"]
        got = play(self.code, lab["hb_r0"], lab["hb_r1"], {lab["wp_ammo"]: ammo, lab["t_min"]: m, lab["t_min"] + 1: s})
        want = {}
        if ammo & 0x80:
            two = [(e["GL_TOP_20C2"], e["GL_TOP_20C3"]), (e["GL_TOP_20C0"], e["GL_TOP_20C1"])]
        else:
            two = [(e["GL_TOP_20AC"] + 2 * k, e["GL_TOP_20AC"] + 2 * k + 1) for k in (ammo >> 4, ammo & 15)]
        for x, (a, b) in enumerate(two):
            want[hudg + 64 + 29 + x], want[hudg + 96 + 29 + x] = a, b
        for x, g in enumerate((e["GL_TOP_6030"] + m, e["GL_TOP_603A"], e["GL_TOP_6030"] + (s >> 4), e["GL_TOP_6030"] + (s & 15))):
            want[hudg + 96 + 14 + x] = g
        for x in range(4):
            want[hudg + 128 + 9 + x] = e[f"GL_BOT_508{4 + x}"]
        g = e["V9_TRED"] if 256 * m + s < 0x30 else e["V9_TYEL"]
        at = 0x3A80 + e["V9_TCOL"]
        want[at], want[at + 1] = g & 255, g >> 8
        self.assertEqual(got, want, f"{m}:{s:02x}, {ammo:02X}h shots")

    def test_every_clock_and_every_count(self):
        self.assertEqual(self.lab["t_sec"], self.lab["t_min"] + 1)
        self.assertEqual(self.lab["hb_r1"] - self.lab["hb_r0"], 109)
        bcd = lambda n: n // 10 * 16 + n % 10
        for m in range(10):
            for s in range(60):
                self.one(0x80, m, bcd(s))
        for n in range(80):
            self.one(bcd(n), 1, 0x23)


if __name__ == "__main__":
    unittest.main()
