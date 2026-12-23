"""Step jy6 (2026-12-18): the junk yard's machines on the V9990 (msx/v9k/v9mach4.asm, FAR38). What its code takes for granted
in other files is still so there, and tools/v9k/jy6/jy6chk.py (a run's pictures against the rules' bytes and jy3's model)
notices a wrong picture.

- the sources: the magnets' slots (msx/magnet.asm), the bytes it patches in map 1's drawer of his shots (msx/v9k/v9r.asm osh1)
  and in the records' loop (pr_1), its lasting RAM out of the shutters' rooms, in the objects' marks that map 4 does not make;
- with a build tree (BUILD, else build/): the gantries' places are the grid that m6_cov counts on, each of their cells a
  record of one piece at its place; no piece of map 4 uses the bit of its word that h6_pr takes; the names that m6_gone
  writes for a destroyed press are the front's without it, at every place of the ring;
- the checker: a picture made by the model passes; a machine left out, one a pixel off, one at the wrong depth, a covering cell
  missing, a wrong cell and a line count off by one are each reported.
The last two need numpy (the shared venv's python: ~/.venvs/msxports/bin/python -I tests/test_jy6.py), else they are skipped."""
import importlib.util
import os
import re
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = Path(os.environ.get("BUILD") or ROOT / "build") / "v9k"
G4 = BUILD / "game4"
MACH = (ROOT / "msx/v9k/v9mach4.asm").read_text()


def value(text, names):
    """An equate's right side: h numbers, names, + - * ( )."""
    t = re.sub(r"\b([0-9][0-9A-Fa-f]*)h\b", lambda m: str(int(m[1], 16)), text)
    t = re.sub(r"\b[A-Za-z_]\w*\b", lambda m: str(names[m[0]]), t)
    if not re.fullmatch(r"[\d\s+*()-]+", t):
        raise ValueError(text)
    return eval(t)                                              # noqa: S307 (digits and + - * ( ) only)


def equates(*paths):
    """The equates of some sources that can be worked out in order."""
    out = {}
    for p in paths:
        for m in re.finditer(r"^(\w+):\s+equ\s+([^;\n]+)", (ROOT / p).read_text(), re.M):
            try:
                out.setdefault(m[1], value(m[2].strip(), out))
            except (KeyError, ValueError, SyntaxError):
                pass
    return out


class Sources(unittest.TestCase):
    def test_the_magnets_slots(self):
        m = (ROOT / "msx/magnet.asm").read_text()
        rules = {k: re.search(rf"^{k}:\s+equ\s+([^;\s]+)", m, re.M)[1] for k in ("MGS", "MG_LEN", "MG_ST", "MG_Y", "MG_X")}
        mine = {k: re.search(rf"^{k}:\s+equ\s+([^;\s]+)", MACH, re.M)[1] for k in ("M6_MGS", "M6_MGL")}
        self.assertEqual((rules["MGS"], rules["MG_LEN"]), (mine["M6_MGS"], mine["M6_MGL"]))
        self.assertEqual((rules["MG_ST"], rules["MG_Y"], rules["MG_X"]), ("0", "2", "4"))

    def test_the_bytes_patched_in_the_drawer_of_his_shots(self):
        src = (ROOT / "msx/v9k/v9r.asm").read_text()
        code = [re.sub(r"\s+", " ", ln.split(";")[0]).strip() for ln in src[src.index("\nosh1:") + 1:].split("\n")[:4]]
        self.assertEqual(code, ["osh1: push bc", "ld a,(ix+0)", "cp 0FFh", "jr z,osh2"])    # 1, 3, 2 and 2 bytes: osh1+5 is the 0FFh
        self.assertRegex(MACH, r"dw X31_osh1\+5, 2 .*\n\s+db 48, 030h")                      # cp 48; jr nc

    def test_the_bytes_patched_in_the_records_loop(self):
        src = (ROOT / "msx/v9k/v9r.asm").read_text()
        code = [re.sub(r"\s+", " ", ln.split(";")[0]).strip() for ln in src[src.index("\npr_1:") + 1:].split("\n")[:4]]
        self.assertEqual(code, ["pr_1: push bc", "ld e,(hl)", "inc hl", "ld d,(hl)"])        # a byte each: the jump's three
        self.assertRegex(MACH, r"dw X31_pr_1, 3\n\s+jp h6_pr")
        self.assertRegex(MACH, r"h6p9:\s+push bc .*\n\s+ld e,\(hl\)\n\s+inc hl\n\s+jp X31_pr_1\+3")
        m5 = (ROOT / "msx/v9k/v9mach5.asm").read_text()                                      # (round 5's loop, step nf4: the same way in and out)
        self.assertRegex(m5, r"dw X31_pr_1, 3\n\s+jp h5_pr")
        self.assertRegex(m5, r"h5p9:\s+push bc .*\n\s+ld e,\(hl\)\n\s+inc hl\n\s+jp X31_pr_1\+3")
        m7 = (ROOT / "msx/v9k/v9mach7.asm").read_text()                                      # (round 7's, step om2b)
        self.assertRegex(m7, r"dw X31_pr_1, 3\n\s+jp h7_pr")
        self.assertRegex(m7, r"h7p9:\s+push bc .*\n\s+ld e,\(hl\)\n\s+inc hl\n\s+jp X31_pr_1\+3")
        for p in (ROOT / "msx/v9k").glob("*.asm"):                                           # nobody else enters it past them
            if p.name not in ("v9mach4.asm", "v9mach5.asm", "v9mach7.asm"):
                self.assertFalse(re.search(r"X31_pr_1\s*\+", p.read_text()), p.name)

    def test_the_lasting_ram(self):
        e = equates("msx/v9k/v9ram.inc", "msx/v9k/v9ovf.inc", "msx/v9k/v9ram4.inc")
        e.setdefault("EB_N", 20)
        for m in re.finditer(r"^(M6_NBN?|m6_\w+):\s+equ\s+([^;\n]+)", MACH, re.M):
            e[m[1]] = value(m[2].strip(), e)
        last = {"M6_NB": e["M6_NBN"], "m6_fb": 2 * e["EB_N"], "m6_v": 8}
        self.assertEqual(max(v for k, v in e.items() if k.startswith("m6_") and k != "m6_mk"), e["m6_v"] + 7)
        for n, size in last.items():
            a, b = e[n], e[n] + size
            self.assertTrue(e["OBJB"] <= a and b <= e["OBJI"] + 2 * e["OB_MAX"], n)
            for lo, hi in ((e["M4_L1"], e["M4_LE"] + 0x60), (0x2F00, 0x2F80)):              # (msx/v9k/v9shut4.asm's, at each window)
                self.assertFalse(a < hi and lo < b, f"{n} in the shutters' room")
        self.assertIn("dw X31_pic_rec+4, 3             ; (no object's marks: om_mark's call)", (ROOT / "msx/v9k/v9r4.asm").read_text())

    def test_the_press_is_the_rules(self):
        src = (ROOT / "msx/press.asm").read_text() + (ROOT / "msx/equ.inc").read_text() + (ROOT / "msx/ram.inc").read_text()
        for k, v in (("PR_X", 1), ("PR_Y", 3)):
            self.assertEqual(int(re.search(rf"^{k}:\s+equ\s+(\d+)", src, re.M)[1]), v)
        self.assertRegex(src, r"dw 807, 671\n\s+db 1\n\s+dw 919, 671")


def built():
    return importlib.util.find_spec("numpy") and (G4 / "v9k4.inc").exists() and (G4 / "front4nop.bin").exists()


@unittest.skipUnless(built(), "no build tree with map 4's data, or no numpy")
class Data(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(ROOT / "tools/v9k/jy3"))
        sys.path.insert(0, str(ROOT / "tools/v9k/jy6"))
        import jy6chk
        import v9pic4
        cls.M, cls.C, cls.d = v9pic4, jy6chk, v9pic4.Data()
        cls.c = {m[1]: int(m[2]) for m in re.finditer(r"^(M6_\w+):\s+equ\s+(\d+)\b(?!\s*\*)", MACH, re.M)}

    def test_the_gantries_places_are_a_grid(self):
        c, o = self.c, self.d.o
        for k, x0 in enumerate((c["M6_GX0"], c["M6_GX1"])):
            t = re.search(rf"^m4_gcov{k}:\s+db (\d+)\n((?:\s+dw .*\n)+)", self.d.inc, re.M)
            got = [(int(x), int(y), int(n)) for x, y, n in re.findall(r"dw (\d+),(\d+),M4_GCOV\+(\d+)", t[2])]
            want = [(x0 + 16 * i, c["M6_GY"], c["M6_GN"] * k + i) for i in range(5)]
            want += [(x0 + 64 * j, c["M6_GY"] + 16 * r, c["M6_GN"] * k + 5 + 2 * (r - 1) + j) for r in range(1, 7) for j in (0, 1)]
            self.assertEqual((int(t[1]), got), (c["M6_GN"], want))
        self.assertEqual(o["M4_VCOV"] - o["M4_GCOV"], 2 * c["M6_GN"])

    def test_the_words_of_the_records(self):
        d = self.d
        for r in range(d.e["V9_NREC"]):
            b, a = struct.unpack_from("<BH", d.h, d.e["V9_INDEX_B"] * 8192 + 3 * r)
            at = b * 8192 + a - 0x8000
            for i in range(d.h[at]):
                self.assertLess(struct.unpack_from("<H", d.h, at + 1 + 4 * i)[0], 0x8000, (r, i))
        for i in range(2 * self.c["M6_GN"]):
            rec = d.rec(d.number(d.o["M4_GCOV"] + i))
            self.assertEqual([p[1:] for p in rec], [(0, False, 0, 0)], i)

    def gone(self, k):
        """m6_gone's way: {world column: its names for the rows 16 on} from m4_nop's tiles and the front's tiles."""
        t = self.M.asm_words(self.d.inc, f"m4_nop{k}")
        tiles = struct.unpack("<%dH" % ((G4 / "front4tile.bin").stat().st_size // 2), (G4 / "front4tile.bin").read_bytes())
        at = [int(t[2 + 2 * i]) for i in range(int(t[0]))]
        out, i, wc = {}, 0, 32 + self.d.o[f"M4_NOPC{k}"]
        for n in (7, 1, 1, 1, 7):
            for half in (0, 1):
                out[wc] = [w for j in range(n) for w in (tiles[4 * at[i + j] + 2 * half], tiles[4 * at[i + j] + 2 * half + 1])]
                wc += 1
            i += n
        self.assertEqual(i, len(at))
        return out

    def test_a_destroyed_press_s_names(self):
        d = self.d
        whole = d.layer("front4", 112, 32, "<u2")
        for k in (0, 1):
            less = d.layer("front4", 112, 32, "<u2", d.nop[k])
            got = self.gone(k)
            changed = {int(c) for c in (whole != less).any(0).nonzero()[0]}
            self.assertTrue(changed <= {wc - 32 for wc in got} and len(changed) >= 8, (k, sorted(changed)))
            for wc, names in got.items():                       # (names row 16 is the world's y 640, the front's row 48)
                self.assertEqual([int(v) for v in less[48:48 + len(names), wc - 32]], names, (k, wc))
                rest = [r for r in range(64) if not 48 <= r < 48 + len(names)]
                self.assertTrue((whole[rest, wc - 32] == less[rest, wc - 32]).all(), (k, wc))


@unittest.skipUnless(built() and list((BUILD.parent / "rom").glob("game_v9k*.far14.labels")), "no ROM's labels in the build tree, or no numpy")
class Checker(unittest.TestCase):
    CAM = (700, 548)

    def setUp(self):
        sys.path.insert(0, str(ROOT / "tools/v9k/jy6"))
        import jy6chk
        self.T = jy6chk
        rom = sorted((BUILD.parent / "rom").glob("game_v9k*.far14.labels"))[0]
        c = self.c = jy6chk.Check.__new__(jy6chk.Check)
        c.__init__(None, str(rom)[:-len(".far14.labels")])
        c.start()
        o, L = c.o, c.L
        self.ram, self.end = bytearray(jy6chk.N_RAM), bytearray(jy6chk.N_END)
        put = lambda a, *v: self.poke(a, *v)                                                                         # noqa: E731
        x0, y0 = self.CAM
        put(L["PRS"], 1, *self.w(807), *self.w(690))
        put(L["PRS"] + 11, 3, *self.w(919), *self.w(670))
        put(L["LF_RAM"] + 56, 1, 0, *self.w(560), *self.w(711))
        put(L["shots"], 52, 0, *self.w(730), 0, *self.w(700), 5)
        for k in (1, 2):
            put(L["shots"] + 8 * k, 255)
        n = lambda nm, i=0: o[nm] + i                                                                                # noqa: E731
        at = [(n("M4_PMID"), 807, 690), (n("M4_PCAP"), 807, 690), (n("M4_PROD", 3), 807, 670), (n("M4_PCOL", 20), 807, 670),
              (n("M4_PMID", 1), 919, 670), (n("M4_PCAP"), 919, 670), (n("M4_PROD", 5), 919, 670), (n("M4_PCOL"), 919, 670),
              (n("M4_W3", 4 * 6 + 2), 730, 700), (40, 790, 720), (n("M4_MAG"), 711, 560 + o["M4_MAG_DY"])]
        self.objs = [(0, 0, q, x - x0, y - y0, 0) for q, x, y in at]

    @staticmethod
    def w(v):
        return v & 255, v >> 8

    def poke(self, a, *v):
        at = a if a < 256 else 256 + a - 0xC000 if a < 0xCB00 else 256 + 0xB00 + a - 0xE000
        self.ram[at:at + len(v)] = bytes(v)

    def made(self, change=None, objs=None):
        """The errors of a picture whose table is the model's own for objs, after change(its entries)."""
        T, c = self.T, self.c
        c.start()
        struct.pack_into("<HHHB", self.end, 1024 + 0x11, self.CAM[0], self.CAM[1], 0, 0)
        struct.pack_into("<H", self.end, 1024 + 2, 8)
        p = T.Pic(8, 0.0, 0.0, objs or self.objs, bytes(self.ram), bytes(self.end))
        whole, ent, cam, blink = c.picture(p)
        ent = change(list(ent)) if change else ent
        e = self.end
        slots, cnt = {}, [0] * 256
        for i, (x, y, place, bank, g, j) in enumerate(ent):
            s = slots.setdefault(place, len(slots))
            struct.pack_into("<H", e, 2 * s, place)
            struct.pack_into("<BBBB", e, 512 + 4 * i, y - 1 & 255, s, x & 255, (x & 0x3FF) >> 8 | bank << 6)
            for v in range(max(0, y), min(212, y + 16)):
                cnt[v] += 1
        e[1024 + 0x15] = len(ent)
        e[1280:1280 + 212] = bytes(cnt[:212])
        if change is False:
            e[1280 + 100] += 1
        p = T.Pic(8, 0.0, 0.0, objs or self.objs, bytes(self.ram), bytes(e))
        c.start()
        whole, want, cam, blink = c.picture(p)
        c.table(p, whole, want)
        return dict(c.err), sum(1 for q in whole if c.mine(q[0]) == "cover")

    def test_a_right_picture_passes(self):
        err, covers = self.made()
        self.assertEqual(err, {})
        self.assertGreater(covers, 1)                           # (the man at x 790 stands behind the first gantry)

    def test_a_machine_left_out(self):
        for i in (0, 3, 8, 10):
            self.assertIn("a machine missing, late or too many", self.made(objs=self.objs[:i] + self.objs[i + 1:])[0])

    def test_a_machine_a_pixel_off(self):
        o = list(self.objs)
        o[10] = o[10][:4] + (o[10][4] + 1, 0)
        self.assertIn("a machine missing, late or too many", self.made(objs=o)[0])

    def test_a_machine_at_the_wrong_depth(self):
        o = self.objs
        self.assertIn("the order", self.made(objs=o[10:] + o[:10])[0])

    def test_a_covering_cell_missing(self):
        drop = lambda ent: [e for k, e in enumerate(ent) if k != next(i for i, q in enumerate(ent) if q[2] in self.covers())]      # noqa: E731
        self.assertIn("the table's entries", self.made(drop)[0])

    def covers(self):
        c = self.c
        return {c.d.rec(c.d.number(n))[0][0] for n in range(c.o["M4_GCOV"], c.o["M4_VCOV"])}

    def test_a_wrong_cell(self):
        bad = lambda ent: ent[:5] + [ent[5][:2] + (ent[5][2] + 1,) + ent[5][3:]] + ent[6:]                           # noqa: E731
        self.assertIn("an entry of the table", self.made(bad)[0])

    def test_a_line_counted_wrong(self):
        self.assertIn("LINECNT", self.made(False)[0])


if __name__ == "__main__":
    unittest.main()
