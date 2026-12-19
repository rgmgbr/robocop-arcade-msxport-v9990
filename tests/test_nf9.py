"""Step nf9 (2026-12-19): the wooden crate on the factory's roof (round 5, the code's map 3) in layer A while nothing else wants that layer
(msx/v9k/v9crate5.asm). Every check here is also given a wrong input, and must refuse it.

- the crate is the map's own: its place in the list of solids, its type, its x and y, in the sources, the converter and the checkers alike;
- its patterns in the ROM are its sprites' own pixels, cut by the names' grid, and all in the sprites' bank 3;
- in a small Z80 (tools/v9k/nf0/z80mini.py), from the newest build's own banks: when it goes into the layer and when it does not, each
  condition alone; the layer's scroll and bank, the names (20, at their places, never written twice, blank a picture after the last one that
  shows them); nobody behind the layer while it is there;
- the rule as the pictures' checker has it (tools/v9k/nf4/n4chk.py crates())."""
import os
import re
import struct
import sys
import types
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = Path(os.environ.get("BUILD") or ROOT / "build")
ROM, G3 = BUILD / "rom", BUILD / "v9k" / "game3"
SRC = ROOT / "msx/v9k/v9crate5.asm"
LIST = BUILD / "conv/m27/stage3.solids"
sys.path[:0] = [str(ROOT / "tools/v9k/nf0"), str(ROOT / "tools")]
import z80mini  # noqa: E402
import zx0  # noqa: E402

try:
    import numpy as np
except ImportError:
    np = None


def built():
    """the newest V9990 build's prefix that has round 5's machines, or None"""
    f = [p for p in ROM.glob("game_v9k*.far37.labels") if p.with_name(p.name[:-len(".far37.labels")] + ".rom").exists()] if ROM.is_dir() else []
    return ROM / max(f, key=lambda p: p.stat().st_mtime).name[:-len(".far37.labels")] if f else None


def labels(path):
    return {m[1]: int(m[2], 16) for m in re.finditer(r"(?m)^(\w+):\s+equ\s+\$([0-9a-fA-F]+)", Path(path).read_text())}


def lists(bank, at):
    """a list of pieces for page 0 (msx/v9k/v9lay4.inc m4_lay): [(place, bytes)]"""
    out, i = [], at - 0xA000
    while struct.unpack_from("<H", bank, i)[0]:
        p, n = struct.unpack_from("<HH", bank, i)
        out.append((p, bank[i + 4:i + 4 + n]))
        i += 4 + n
    return out


class Place(unittest.TestCase):
    """one crate in every file that names it"""

    def said(self, over=None):
        t = {f: (ROOT / f).read_text() for f in ("msx/v9k/v9crate5.asm", "tools/v9k/nf2/mkv9p5.py", "tools/v9k/nf3/v9pic5.py", "tools/v9k/nf4/n4chk.py", "tools/v9k/nf9/c9lab.tcl")}
        t.update(over or {})
        a = t["msx/v9k/v9crate5.asm"]
        x, y, i = (int(re.search(rf"(?m)^RK_{k}:\s+equ (\d+)", a)[1]) for k in "XYI")
        out = {("asm", (x, y)), ("asm", i)}
        for f, k in (("tools/v9k/nf2/mkv9p5.py", "converter"), ("tools/v9k/nf3/v9pic5.py", "model")):
            q = re.search(r"(?m)^ROOF = \((\d+), (\d+), (\d+)\)", t[f])
            out |= {(k, (int(q[2]), int(q[3]))), (k, f"type {q[1]}")}
        out.add(("checker", int(re.search(r"(?m)^CRATE = (\d+)", t["tools/v9k/nf4/n4chk.py"])[1])))
        out.add(("course", int(re.search(r"SDO_ST\) \+ (\d+)\}", t["tools/v9k/nf9/c9lab.tcl"])[1])))
        return out

    def agree(self, said):
        return [len({v for _, v in said if isinstance(v, t)}) for t in (tuple, int, str)] == [1, 1, 1]

    def test_one_crate(self):
        self.assertTrue(self.agree(self.said()))
        a = SRC.read_text()
        self.assertFalse(self.agree(self.said({"msx/v9k/v9crate5.asm": a.replace("equ 1568 ", "equ 1567 ")})))
        self.assertFalse(self.agree(self.said({"msx/v9k/v9crate5.asm": a.replace("RK_I:      equ 13", "RK_I:      equ 12")})))

    @unittest.skipUnless(LIST.exists(), "no build tree")
    def test_it_is_the_maps(self):
        said = self.said()
        i, (x, y), t = (next(v for _, v in said if isinstance(v, k)) for k in (int, tuple, str))
        obj = [ln.split()[1:] for ln in LIST.read_text().splitlines() if ln.startswith("obj ")]
        self.assertEqual((f"type {obj[i][0]}", int(obj[i][1]), int(obj[i][2]), obj[i][4], obj[i][5]), (t, x, y, "-1", "0"))       # (no pickup in it; a crate)
        self.assertEqual([k for k, q in enumerate(obj) if q[1:3] == [str(x), str(y)]], [i])


@unittest.skipUnless(np is not None and built() and (G3 / "v9game3.json").exists(), "no build tree with round 5's pictures, or no numpy")
class Patterns(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(ROOT / "tools/v9k/nf3"))
        import v9pic5
        cls.d = v9pic5.Data(G3)
        cls.roof = v9pic5.ROOF
        pre = built()
        L = cls.L = {**labels(f"{pre}.labels"), **labels(f"{pre}.far37.labels")}
        rom = Path(f"{pre}.rom").read_bytes()                   # (a stream over the ends of the effects' banks: tools/mkrom.py place_tails)
        bank, off, left, z = L["V5FRO_BANK"], L["V5FRO_AT"] - 0x8000, L["V5FRO_LEN"], b""
        while left:
            z += rom[bank * 8192 + off:(bank + 1) * 8192][:left]
            left, bank, off = L["V5FRO_LEN"] - len(z), bank + 1, 0x1800
        cls.raw = zx0.unpack(z)

    def drawn(self, raw):
        """the 5 x 4 patterns as the layer shows them: pens, 40 x 32"""
        L = self.L
        out = np.zeros((32, 40), int)
        for k in range(20):
            n = L["N3_RK_PAT"] + k
            for ln in range(8):
                q = raw[n // 32 * 1024 + 128 * ln + 4 * (n % 32):][:4]
                out[k // 5 * 8 + ln, k % 5 * 8:k % 5 * 8 + 8] = [p for b in q for p in (b >> 4, b & 15)]
        return out

    def test_the_sprites_own_pixels(self):
        typ, x, y = self.roof
        want = np.zeros((32, 40), int)
        rec = self.d.rec(self.d.number(self.d.o["N3_SOL"] + typ))
        for place, bank, flash, ox, oy in rec:
            self.assertEqual((bank, flash), (3, 0))
            x0, y0 = x + ox - self.L["N3_RK_X0"], y + oy - self.L["N3_RK_Y0"]
            self.assertFalse(want[y0:y0 + 16, x0:x0 + 16].any())                # (no cell over another)
            want[y0:y0 + 16, x0:x0 + 16] = self.d.cell(place)
        self.assertEqual(int((want > 0).sum()), 1024)                           # 32 x 32, no hole in it
        self.assertTrue((self.drawn(self.raw) == want).all())
        bad = bytearray(self.raw)
        bad[self.L["N3_RK_PAT"] // 32 * 1024 + 2 * 128 + 4] ^= 0x10
        self.assertFalse((self.drawn(bytes(bad)) == want).all())

    def test_they_stand_past_the_flights_and_the_cab(self):
        n = self.L["N3_RK_PAT"]
        used = {int(v) for m in self.d.names["front3"] for v in m} | {int(v) for v in self.d.cab.ravel()}
        self.assertLess(max(used), n)
        self.assertEqual(len(self.raw), (n // 32 + 1) * 1024)
        self.assertEqual(n % 32, 0)


class Cpu(z80mini.Z80):
    def step(self):
        op = self.m.rd(self.pc)
        if op in (0x37, 0x3F):                                  # scf, ccf
            self.imm()
            self.cf = 1 if op == 0x37 else 1 - self.cf
        else:
            super().step()


@unittest.skipUnless(built(), "no build tree")
class Switch(unittest.TestCase):
    IN = dict(x=1402, dies=0, ph=0, flow=0, hold=0, there=1, green=0, flt=0, cols=(194, 195, 196, 197, 198))

    @classmethod
    def setUpClass(cls):
        pre = built()
        cls.L = {**labels(f"{pre}.labels"), **labels(f"{pre}.far37.labels")}
        cls.bank = Path(f"{pre}.rom").read_bytes()[cls.L["FAR37_BANK"] * 8192:][:8192]
        cls.pieces = lists(cls.bank, cls.L["m5_ovl"])

    def setUp(self):
        self.b = bytearray(b"\xA5" * 0x10000)                   # (what nobody has written is no zero)
        for p, d in self.pieces:
            self.b[p:p + len(d)] = d
        self.vram, self.ptr, self.wrote = {}, 0, 0
        self.b[self.L["rk_in"]] = self.b[self.L["rk_nm"]] = 0   # (r4_rs: a round's start, a new life)

    rd = lambda self, a: self.b[a & 0xFFFF]                     # noqa: E731

    def wr(self, a, v):
        self.b[a & 0xFFFF] = v & 255

    def out(self, port, v):
        self.assertEqual(port, 0x60)                            # (V9_VRAM: nothing else of the V9990 is touched)
        self.vram[self.ptr] = v
        self.ptr, self.wrote = self.ptr + 1, self.wrote + 1

    def run_at(self, at):
        L, c = self.L, Cpu(self, self.out)
        c.sp, c.pc = 0xF000, at
        c.push(0xFFFF)
        for _ in range(5000):
            if c.pc == 0xFFFF:
                return
            if c.pc == L["r0_wadr"]:
                self.ptr = c.r["A"] << 16 | c.pair("DE")
                c.pc = c.pop()
            elif c.pc == L["H4_CAM"]:                           # (the crane's: goes back to the picture)
                c.pc = c.pop()
            else:
                self.assertTrue(L["M5_RK"] <= c.pc < L["M5_RKE"] or L["M5_BHD"] <= c.pc < L["M5_BHD"] + 64, f"{c.pc:04X}h")
                c.step()
        self.fail("no end")

    def pic(self, **kw):
        """a picture: (the layer's y, its bank, whose sprites are left out, names written)"""
        s, L = dict(self.IN, **kw), self.L
        for k, v in (("r_state", 6 if s["dies"] else 0), ("ED_PH", s["ph"]), ("flow", s["flow"]), ("V9_HOLD", s["hold"]), ("m3_fli", s["green"]), ("m3_flt", s["flt"])):
            self.wr(L[k], v)
        self.wr(L["H_BLK"] + L["SDO_ST"] + 13, s["there"])
        for a, v in ((L["camxw"], s["x"]), (L["M2_NYREG"], 276)):
            self.wr(a, v)
            self.wr(a + 1, v >> 8)
        for k in range(64):                                     # (the ring as the camera's way has left it: the others' columns)
            self.wr(L["RING_F"] + k, 128 + k)
        for c in s["cols"]:
            self.wr(L["RING_F"] + (c & 63), c)
        self.wrote = 0
        self.run_at(L["M5_RK"])
        return (self.b[L["M2_NYREG"]] + 256 * self.b[L["M2_NYREG"] + 1], self.b[L["M5_R13"]] - L["P4_R13"], self.b[L["rk_in"]], self.wrote // 2)

    def names(self):
        """{(row, column): name} as written"""
        out = {}
        for a, v in self.vram.items():
            q = out.setdefault((a - 0x7C000 >> 7, (a & 127) >> 1), [0, 0])
            q[a & 1] = v
        return {k: lo | hi << 8 for k, (lo, hi) in out.items()}

    WANT = {(24 + r, 2 + c): 5 * r + c for r in range(4) for c in range(5)}
    INN, OUT = ((276 + 256) & 511, 3, 14), (276, 0, 0)

    def test_in_and_out(self):
        first = self.L["N3_RK_PAT"]
        self.assertEqual(self.pic(x=1279), (*self.OUT, 0))
        self.assertEqual(self.pic(), (*self.INN, 20))
        self.assertEqual(self.names(), {k: first + v for k, v in self.WANT.items()})
        self.assertEqual((first & 255) + 19 & 255, (first + 19) & 255)
        self.assertEqual(self.pic(), (*self.INN, 0))            # (they stand: not written again)
        self.assertEqual(self.pic(green=14, flt=1), (*self.OUT, 0))             # (the screen still shows them: not touched)
        self.assertEqual(self.names(), {k: first + v for k, v in self.WANT.items()})
        self.assertEqual(self.pic(there=0), (*self.OUT, 20))
        self.assertEqual(self.names(), dict.fromkeys(self.WANT, 0))
        self.assertEqual(self.pic(there=0), (*self.OUT, 0))
        self.assertNotEqual(self.names(), dict.fromkeys(self.WANT, 1))

    def test_each_condition_alone(self):
        out = dict(camera=dict(x=1279), far=dict(x=1023), dies=dict(dies=1), crane=dict(ph=2), clear=dict(ph=3), end=dict(flow=1), window=dict(hold=1), broken=dict(there=0),
                   hit=dict(green=14, flt=1), hit2=dict(green=14, flt=2), **{f"column {c}": dict(cols=[q for q in self.IN["cols"] if q != c]) for c in self.IN["cols"]})
        for name, kw in out.items():
            self.setUp()
            self.assertEqual(self.pic(**kw), (*self.OUT, 0), name)
            self.setUp()
            self.pic()
            self.assertEqual(self.pic(**kw), (*self.OUT, 0), name)
            self.assertEqual(self.pic(**kw), (*self.OUT, 20), name)
            self.assertEqual(self.pic(), (*self.INN, 20), name)                 # (and in again)
        for name, kw in dict(edge=dict(x=1280), arena=dict(x=1536), before=dict(ph=1), another=dict(green=13, flt=1), over=dict(green=14, flt=0)).items():
            self.setUp()
            self.assertEqual(self.pic(**kw), (*self.INN, 20), name)

    def test_out_and_in_with_one_picture_between(self):
        self.pic()
        self.assertEqual(self.pic(hold=1), (*self.OUT, 0))
        self.assertEqual(self.pic(), (*self.INN, 0))            # (its names never left)
        self.assertEqual(self.names(), {k: self.L["N3_RK_PAT"] + v for k, v in self.WANT.items()})

    def test_nobody_behind_the_layer(self):
        L = self.L
        for inn, bh, n in ((14, 30, 41), (0, 30, 41), (0, 12, 12)):
            self.wr(L["rk_in"], inn)
            self.wr(L["nsat"], n)
            self.wr(L["m5_bh"], bh)
            self.run_at(L["rk_end"])
            self.assertEqual(self.b[L["m5_bh"]], n if inn else bh)

    def test_its_hook(self):
        """H4_END is a jump to rk_end (RET is what the shared list leaves there), and it is laid behind what it changes"""
        got = [d for p, d in self.pieces if p == self.L["H4_END"]]
        self.assertEqual(got[-1], b"\xC3" + struct.pack("<H", self.L["rk_end"]))
        self.assertEqual(len(got), 1)


@unittest.skipUnless(np is not None and built() and (G3 / "v9game3.json").exists(), "no build tree with round 5's pictures, or no numpy")
class Rule(unittest.TestCase):
    """tools/v9k/nf4/n4chk.py crates(): the same switch by the rules' bytes and the camera's way"""

    def crates(self, way):
        sys.path[:0] = [str(ROOT / "tools/v9k/nf4"), str(ROOT / "tools/v9k/jy4")]
        import n4chk
        L = dict(cam_x=0, r_state=2, m3_flt=3, m3_fli=4, ED_PH=5, flow=6, V9_HOLD=7, H_BLK=8, SDO_ST=0)
        pics = []
        for n, (x, kw) in enumerate(way):
            b = bytearray(32)
            b[0:2] = struct.pack("<H", x - 256)
            b[8 + 13] = 1
            for k, v in kw.items():
                b[L[k] if k != "st" else 21] = v
            pics.append(types.SimpleNamespace(n=n, b=lambda a, b=b: b[a], w=lambda a, b=b: b[a] | b[a + 1] << 8))
        me = types.SimpleNamespace(L=L, rk={"N3_RK_X0": 1552, "N3_RK_W": 5})
        return [int(v) for v in n4chk.Check.crates(me, pics).values()]

    def test_the_way_in(self):
        way = [(x, {}) for x in range(1300, 1324)]
        self.assertEqual(self.crates(way), [int(x > 1312) for x in range(1300, 1324)])              # (column 198 is queued at 1312, there with the next)
        back = way + [(x, {}) for x in range(1323, 1270, -1)]
        self.assertEqual(self.crates(back)[-53:], [int(x >= 1280) for x in range(1323, 1270, -1)])
        self.assertEqual(self.crates([(1500, {})] * 3), [1, 1, 1])                                  # (a new life's set-up)

    def test_each_byte(self):
        for kw in (dict(ED_PH=2), dict(flow=1), dict(V9_HOLD=1), dict(st=0), dict(r_state=6), dict(m3_fli=14, m3_flt=1)):
            self.assertEqual(self.crates([(1400, {}), (1400, kw), (1400, {})]), [1, 0, 1], kw)
        self.assertEqual(self.crates([(1400, {}), (1400, dict(m3_fli=13, m3_flt=1))]), [1, 1])


if __name__ == "__main__":
    unittest.main()
