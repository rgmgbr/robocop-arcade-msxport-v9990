"""Step jy10 (2026-12-18): round 4's rules from RAM and the cuts beside them. What makes them the same rules must stay so in the files that
they take it from.

- tools/v9k/rul4.py's pieces (msx/v9k/v9rul4.inc): as the ROM's table lays them in the rules' page (mapper segment 15) they lie apart from
  one another and from what else lives there, at their own low bytes, and every byte is the bank's or a moved address's high byte;
- map 4's data: a solid's marker and what lies in it share their x (the picture's walk of the solids goes by the solid's: t4_so); no probe
  of the ground can see a solid's tile (map_word without its search: mw_sd); the solids keep their x and width in play (T4_COL);
- round 4's cap of ticks to a picture is in its own bytes of msx/far2.asm x_cad_set: rounds 1 and 2 run the rest at its place;
- tools/v9k/jy10/tickcmp.py tells two runs apart by one byte of the rules, and not by one of the drawing's."""
import os
import re
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = Path(os.environ.get("BUILD") or ROOT / "build")
ROM, M27 = BUILD / "rom", BUILD / "conv" / "m27"
sys.path.insert(0, str(ROOT / "tools/v9k"))
import rul4  # noqa: E402

try:
    import numpy  # noqa: F401
except ImportError:
    numpy = None


def built():
    """the newest V9990 build's prefix, or None"""
    f = [p for p in ROM.glob("game_v9k*.far36.labels") if p.with_name(p.name[:-len(".far36.labels")] + ".rom").exists()] if ROM.is_dir() else []
    return ROM / max(f, key=lambda p: p.stat().st_mtime).name[:-len(".far36.labels")] if f else None


def labels(pre, bank=""):
    return rul4.labels(Path(f"{pre}{'.' + bank if bank else ''}.labels"))


def solids():
    """map 4's: [(type, x, y, next, kind)], [(column, row, its one or two objects, its tiles)]"""
    obj, cell = [], []
    for ln in (M27 / "stage4.solids").read_text().splitlines():
        f = ln.split()
        v = [int(x) for x in f[1:]]
        if f[0] == "obj":
            obj.append((v[0], v[1], v[2], v[4], v[5]))
        elif f[0] == "cell":
            cell.append((v[0], v[1], [k for k in v[2:4] if k >= 0], v[4:]))
    return obj, cell


@unittest.skipUnless(built(), "no build tree")
class RulesPage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pre = built()
        cls.rom = Path(f"{cls.pre}.rom").read_bytes()
        l36 = labels(cls.pre, "far36")
        bank = l36["FAR36_BANK"]
        end = cls.rom[bank * 8192:(bank + 1) * 8192]
        cls.blob = end[int.from_bytes(end[-2:], "little") - 0xA000:-2]
        cls.recs, i, b = [], 0, cls.blob
        while b[i]:
            bk, src, ln, at, sub, n = b[i], *struct.unpack_from("<HHH", b, i + 1), b[i + 7], struct.unpack_from("<H", b, i + 8)[0]
            i, q, gaps = i + 10, -1, []
            while len(gaps) < n:
                q += b[i] or 255
                if b[i]:
                    gaps.append(q)
                i += 1
            cls.recs.append((bk, src, 16 * ln, at, sub, gaps))

    def test_the_pieces_lie_apart(self):
        sp, _ = rul4.spec()
        self.assertEqual(len(self.recs), len(sp))
        taken = [(a, b, what) for a, b, what in rul4.KEEP]
        for bk, src, ln, at, sub, gaps in self.recs:
            self.assertEqual(src & 255, at & 255)
            self.assertEqual((src + 0x2000 - at) & 0xFFFF, sub << 8)                # (the place in the bank at A000h less the shift)
            for a, b, what in taken:
                self.assertFalse(at < b and a < at + ln, f"{at:04X}h meets {what}")
            taken.append((at, at + ln, f"the piece at {at:04X}h"))
            self.assertLessEqual(at + ln, 0x4000)

    def test_every_byte_is_the_banks_or_a_moved_address(self):
        page = rul4.image(self.blob, self.rom)
        for bk, src, ln, at, sub, gaps in self.recs:
            own = self.rom[bk * 8192 + src - 0x8000:][:ln]
            got, here = page[at], set(gaps)
            pieces = [(s + 0x2000, s + 0x2000 + n) for b, s, n, *_ in self.recs if b == bk]
            self.assertEqual(len(here), len(gaps))
            for k in range(ln):
                if k not in here:
                    self.assertEqual(got[k], own[k])
                    continue
                self.assertEqual(got[k], own[k] - sub)
                whole = any(a <= own[k] << 8 and (own[k] << 8) + 256 <= b for a, b in pieces)
                self.assertTrue(whole or any(a <= own[k - 1] | own[k] << 8 < b for a, b in pieces), f"{src + 0x2000 + k:04X}h")

    def test_page_1s_own_places(self):
        """T4_COL's page and the image behind the gate's loops, before msx/v9k's en_prep; the overlay's two new places"""
        l36, main = labels(self.pre, "far36"), labels(self.pre)
        self.assertLessEqual(l36["t4_e"], l36["T4_COL"])
        self.assertLessEqual(l36["T4_COL"] + 256, main["en_prep"])
        ov, lx = Path(f"{self.pre}.ramx.bin").read_bytes(), labels(self.pre, "ramx")
        at = lx["sdi0b"] - 0xC300
        self.assertEqual(ov[at:at + 4], b"\xed\x43" + struct.pack("<H", lx["sdi_rbc"] + 1))
        at = lx["sdi0c"] - 0xC300
        self.assertEqual(ov[at:at + 4], b"\xdd\x22" + struct.pack("<H", lx["sdi_rix"] + 2))

    def test_the_cap_is_in_map_4s_own_bytes(self):
        far, lab, main = Path(f"{self.pre}.far2.bin").read_bytes(), labels(self.pre, "far2"), labels(self.pre)
        a = lab["x_cad_set"] - 0xA000
        most = re.search(r"(?m)^CAD \?= (\d),\d,\d,(\d),(\d)", (ROOT / "Makefile").read_text())
        st = struct.pack("<H", main["st_map"])
        i = far.index(b"\x3a" + st + b"\xfe\x04\x20\x08", a)
        self.assertLess(i - a, 48)
        self.assertEqual(far[i - 2:i], bytes([0x0E, int(most[2])]))                 # (map 1's, the one before)
        self.assertEqual(far[i + 7:i + 15], bytes([0x0E, int(most[3]), 0x18, 4, 0, 0, 0, 0]))
        self.assertEqual(far[i + 15:i + 20], b"\x78\xb9\x38\x01\x41")               # ld a,b / cp c / jr c,+1 / ld b,c: every map's


@unittest.skipUnless((M27 / "stage4.solids").exists(), "no map 4 data in the build tree")
class Map4sData(unittest.TestCase):
    def test_a_crate_and_what_lies_in_it_share_their_x(self):
        obj, _ = solids()
        pairs = [(k, o[3]) for k, o in enumerate(obj) if o[4] == 0 and o[3] >= 0]   # (the scenery's next: none, 0 in its record)
        self.assertTrue(pairs)
        for k, n in pairs:
            self.assertEqual(obj[k][1], obj[n][1], (k, n))
            self.assertEqual(obj[n][4], 1, n)                                       # (a pickup: the marker is drawn at its crate's x)

    def test_the_solids_boxes_lie_in_the_map(self):
        obj, _ = solids()
        self.assertLessEqual(len(obj), 16)                                          # (a word of T4_COL)
        for t, x, y, n, kind in obj:
            self.assertTrue(48 <= x <= 112 * 16 - 16, (t, x))

    def test_the_ground_never_shows_a_solids_tile(self):
        """map_word without the search for a solid's tile: the search changes a word's bits 0-8 alone, and a probe looks at bits 8-15. Where a
        solid's cell has ground of its own (bit 7 of its byte) its tile's bit 8 could show: only in the animated scenery's cells (kind 3), whose
        ground $8C is told from the ground that a probe asks for by name ($81: 82h) whatever bit 8 says"""
        obj, cell = solids()
        g = (M27 / "stage4.gnd").read_bytes()
        self.assertEqual(len(g), 112 * 32)
        own = [(g[r * 112 + c], {obj[k][4] for k in ks}) for c, r, ks, _ in cell if g[r * 112 + c] & 0x80]
        self.assertTrue(own)
        for v, kinds in own:
            self.assertEqual((v & 0x3F, kinds), (0x0C, {3}))

    def test_nobody_moves_a_solid_across(self):
        """T4_COL is made once a round: in play only the sniper's drop writes an object's x or width, in the place past the 16 of the words"""
        who = {}
        for p in (ROOT / "msx").rglob("*.asm"):
            for ln in p.read_text(errors="replace").splitlines():
                if re.search(r"ld \(i[xy]\+SO_(X|GW)(\+1)?\),", ln.split(";")[0]):
                    who[p.name] = who.get(p.name, 0) + 1
        self.assertEqual(who, {"far10.asm": 3})
        src = (ROOT / "msx/far10.asm").read_text()
        src = src[src.index("\nx_drop10:"):src.index("ld (ix+SO_GW),0FFh")]
        self.assertRegex(src, r"(?s)ld a,\(cr_jk\+1\).*cp SD_CAP .*ld c,a\n.*call f10_ix\n")     # (behind the map's own objects ...)
        self.assertEqual(len(solids()[0]), 16)                                      # (... which are 16: no bit of the words is its)


@unittest.skipUnless(built() and numpy, "no build tree, or no numpy")
class TickCompare(unittest.TestCase):
    def run_it(self, change):
        pre = built()
        lab = labels(pre)
        a = bytearray(0x4000 + 256 + 64)
        with tempfile.TemporaryDirectory() as d:
            for name in ("a", "b"):
                (Path(d) / name).mkdir()
                with open(Path(d) / name / "ticks.bin", "wb") as f:
                    for n in range(1, 6):
                        b = bytearray(a)
                        if name == "b" and n == 4:
                            b[lab[change] - 0xC000] = 1
                        z = zlib.compress(bytes(b))
                        f.write(b"TKS1" + struct.pack("<ii", n, len(z)) + z)
            r = subprocess.run([sys.executable, str(ROOT / "tools/v9k/jy10/tickcmp.py"), str(pre), f"{d}/a", str(pre), f"{d}/b"],
                               capture_output=True, text=True)
            return r.returncode, r.stdout + r.stderr

    def test_a_byte_of_the_rules(self):
        code, out = self.run_it("r_energy")
        self.assertEqual(code, 1, out)
        self.assertIn("r_energy", out)

    def test_a_byte_of_the_drawing(self):
        code, out = self.run_it("vbl_count")
        self.assertEqual(code, 0, out)


if __name__ == "__main__":
    unittest.main()
