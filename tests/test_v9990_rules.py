"""Step HV1 (2026-12-20): what docs/HW_V9990.md asks of the code that works the V9990, as far as the sources and the built ROM show it by themselves
(tools/v9k/hv1/v9rules.py). A player's photos of test ROM 56 on a real machine showed map 2 and the bonus round full of stripes: commands with
the write mask FFFFh, which openMSX forgives. Such code cannot come back:

- the sources, and with a build tree (BUILD, else build/) the newest build's code banks, keep the rules;
- each way of leaving them is put into the sources and into the ROM's bytes here once, and is found: the check does not pass for a wrong reason;
- the older way, as test ROM 56 had it (tests/data has none of its bytes: the lines are written again here), is refused.

The rules that only a running game shows are tools/v9k/hv1/chipq.tcl's and chip.py's (docs/HW_V9990.md)."""
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = Path(os.environ.get("BUILD") or ROOT / "build")
sys.path.insert(0, str(ROOT / "tools/v9k/hv1"))
import v9rules  # noqa: E402


def newest():
    """the prefix of the newest build with its label files, or None"""
    p = [q for q in (BUILD / "rom").glob("game_v9k*.code.bin") if Path(str(q)[:-9] + ".labels").exists() and Path(str(q)[:-9] + ".far34.bin").exists()]
    return str(max(p, key=lambda q: q.stat().st_mtime))[:-9] if p else None


class Sources(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t = dict(v9rules.sources(ROOT))

    def found(self, name, old, new, what, n=1):
        """`old` in msx/`name` changed to `new`: the check tells it, and nothing else"""
        t = dict(self.t)
        k = next(x for x in t if x.endswith("/" + name))
        self.assertEqual(t[k].count(old), n, f"{name}: this test's text is not in it once: {old!r}")
        t[k] = t[k].replace(old, new)
        bad = v9rules.src(texts=list(t.items()))
        self.assertTrue(bad, f"{name}: {what}: not found")
        self.assertTrue(all(what in b for b in bad), bad)

    def test_the_sources_keep_the_rules(self):
        self.assertEqual(v9rules.src(ROOT), [])
        for n in ("v9r.asm", "v9boot.asm", "v9text.asm", "v9bonus.asm", "v9shut4.asm", "v9van.asm", "van.asm", "game.asm", "far8.asm"):
            self.assertTrue(any(k.endswith("/" + n) for k in self.t), f"{n} is not read")

    def test_an_open_mask_in_a_table_is_found(self):
        self.found("v9text.asm", "dw 000FFh, 01111h, 0    ; WM", "dw 0FFFFh, 01111h, 0    ; WM", "leaves the other layer open")
        self.found("v9bonus.asm", "dw 000FFh, 01111h, 0    ; WM", "dw 0FFFFh, 01111h, 0    ; WM", "leaves the other layer open")
        self.found("game.asm", "dw 000FFh, 0, 0", "dw 0FFFFh, 0, 0", "leaves the other layer open")

    def test_the_other_layers_mask_is_found(self):
        self.found("v9bonus.asm", "dw 000FFh, 01111h, 0    ; WM", "dw 0FF00h, 01111h, 0    ; WM", "is layer B's, the destination")

    def test_an_open_mask_put_into_a_block_is_found(self):
        self.found("v9boot.asm", "ld hl,000FFh", "ld hl,0FFFFh", "leaves the other layer open")

    def test_a_fill_of_two_colours_is_found(self):
        self.found("v9bonus.asm", "dw 000FFh, 01111h, 0    ; WM", "dw 000FFh, 01110h, 0    ; WM", "not one nibble four times")

    def test_a_new_place_is_found(self):
        k = "        call sc_pal "
        self.found("v9text.asm", k, "        call fl_paln", "a new place writes the palette")
        k = "vs1r:                           ; A:DE"
        self.found("v9vanr.asm", k, "vs9r:   in a,(V9_VRAM)\n" + k, "a new place reads the V9990's memory")
        self.found("v9vanr.asm", k, "vs9r:   ld a,32\n        out (V9_SEL),a\n" + k, "a new place writes a command's registers")
        self.found("v9vanr.asm", k, "vs9r:   ld a,2\n        out (067h),a\n" + k, "reset or clock")

    def test_reads_and_writes_in_turn_are_found(self):
        # (test ROM 56's own lines of map 2's arena: msx/v9k/v9van.asm vs1b)
        k = "vs1r:                           ; A:DE"
        old = "vs1r:   ld bc,64*256+V9_VRAM\nvs1q:   in a,(c)\n        out (c),a\n        djnz vs1q\n"
        t = dict(self.t)
        n = next(x for x in t if x.endswith("/v9vanr.asm"))
        self.assertEqual(t[n].count(k), 1)
        t[n] = t[n].replace(k, old)
        self.assertTrue(any("in turn" in b for b in v9rules.src(texts=list(t.items()))))


class Rom(unittest.TestCase):
    def setUp(self):
        self.p = newest()
        if not self.p:
            self.skipTest("no build")

    def test_the_rom_keeps_the_rules(self):
        bad, n = v9rules.rom(self.p)
        self.assertEqual(bad, [])
        self.assertGreaterEqual(n, 20, "the command tables of the ROM are not found")

    def test_an_open_mask_in_the_rom_is_found(self):
        """the newest build with one table's mask opened, then with one constant's: as test ROM 56's code had them"""
        with tempfile.TemporaryDirectory(dir=BUILD) as d:
            for q in Path(self.p).parent.glob(Path(self.p).name + ".*"):
                if q.suffix in (".bin", ".labels"):
                    shutil.copy(q, d)
            c = str(Path(d) / Path(self.p).name)
            f = Path(c + ".far34.bin")
            b = f.read_bytes()
            t = bytes.fromhex("000cff0011110000" "20")                 # fl_cmdt: ARG, LOP, WM 00FFh, FC 1111h, BC 0, LMMV
            self.assertEqual(b.count(t), 1)
            f.write_bytes(b.replace(t, bytes.fromhex("000cffff11110000" "20")))
            self.assertEqual(len(v9rules.rom(c)[0]), 1)
            k = bytes.fromhex("21ff0022")                            # ld hl,00FFh / ld (RTX_CB+14),hl: m2_go's, m2_wset's
            self.assertGreaterEqual(b.count(k), 1)
            f.write_bytes(b.replace(k, bytes.fromhex("21ffff22"), 1))
            self.assertEqual(len(v9rules.rom(c)[0]), 1)


if __name__ == "__main__":
    unittest.main()
