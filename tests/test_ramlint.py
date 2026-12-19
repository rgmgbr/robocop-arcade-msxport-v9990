"""tools/ramlint.py (BM3e): no two names of the RAM map share a byte while both can be live on a map; the lint finds
BM3d's fault (the bursts' unions rf_xb at tc_slot + 368, on bomb slot 2's DBM_S2) and two planted overlaps; (FIX25) RD3b's
RJ_CH at E2FDh on map 4's ar_joy, both as a fixed address and as a map 5 name read on every map."""
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import ramlint  # noqa: E402


def lint(msx: Path, rbv: int) -> list:
    lt = ramlint.Lint(msx, rbv, ROOT / "build", ROOT / "Makefile", ROOT / "tools" / "ramlint_known.txt")
    return lt.run()


def pairs(hits) -> set:
    return {frozenset((h[1]["name"], h[2]["name"])) for h in hits}


class RamLint(unittest.TestCase):
    def test_tree_has_no_new_overlap(self):
        for rbv in (0, 1):
            hits = lint(ROOT / "msx", rbv)
            self.assertEqual([], [ramlint.describe(h) for h in hits], f"RBV {rbv}")

    def planted(self, name: str, old: str, new: str, rbv: int = 1) -> set:
        with tempfile.TemporaryDirectory() as tmp:
            msx = Path(tmp) / "msx"
            shutil.copytree(ROOT / "msx", msx)
            src = (msx / name).read_text(encoding="latin-1")
            self.assertEqual(1, src.count(old), old)
            (msx / name).write_text(src.replace(old, new), encoding="latin-1")
            return pairs(lint(msx, rbv))

    def test_finds_bm3d_rf_xb_on_bomb_slot_2(self):
        got = self.planted("rbfight.inc", "rf_xb:     equ LVD+5 ", "rf_xb:     equ tc_slot+368 ")
        self.assertIn(frozenset(("rf_xb", "DBM_S2")), got)

    def test_finds_a_name_on_map_5s_tiles(self):
        got = self.planted("rbfight.inc", "BF_VY:     equ 544", "ZZ_T:      equ tc_slot+200 ; 4: planted\n"
                                                                 "BF_VY:     equ 544")
        self.assertIn(frozenset(("ZZ_T", "tc_slot")), got)

    def test_finds_two_bases_on_one_table(self):
        got = self.planted("ram.inc", "bcnt:      equ VARS+1280", "ZZ_G:      equ VARS+1152+20 ; 2: planted\n"
                                                                   "bcnt:      equ VARS+1280", rbv=0)
        self.assertIn(frozenset(("ZZ_G", "eb_tab")), got)

    def test_finds_fix25_rj_ch_on_ar_joy(self):
        # (FIX25) RD3b's RJ_CH, fixed by its equate to E2FDh, read by msx/isr.asm rb_drain before every picture: map 4's
        # ar_joy (VARS+02FDh) shared it. A fixed address used by no other name is a name of its own, not a base
        got = self.planted("equ.inc", "RJ_CH:     equ VARS+254 ", "RJ_CH:     equ 0E2FDh ")
        self.assertIn(frozenset(("RJ_CH", "ar_joy")), got)

    def test_finds_a_map_name_read_on_every_map(self):
        # (FIX25) a name made for map 5 (its comment) but read by the fixed code (rb_drain) is live on every map
        got = self.planted("equ.inc", "RJ_CH:     equ VARS+254        ; (RD3b, RBV) the",
                           "RJ_CH:     equ VARS+02FDh      ; (RD3b, RBV, map 5) the")
        self.assertIn(frozenset(("RJ_CH", "ar_joy")), got)

    def test_the_pairs_bytes_and_the_presses_are_taken_on_map_4(self):
        # (jy2) --free offered C8E0h-C8E2h on map 4 (msx/ramx.asm x_h_step reads them there) and its presses' 22 bytes
        for rbv in (0, 1):
            lt = ramlint.Lint(ROOT / "msx", rbv, ROOT / "build", ROOT / "Makefile", ROOT / "tools" / "ramlint_known.txt")
            lt.run()
            free = {x for lo, hi in lt.free(4, 1) for x in range(lo, hi)}
            self.assertEqual(set(), free & (set(range(0xC8E0, 0xC8E7)) | set(range(0xC11C, 0xC133))))
            self.assertNotIn(0xC8DF, free)                      # (jy5: map 4's crowd slots, map 2's places)
            self.assertNotIn(0xC760, free)

    def test_finds_a_map_4_name_on_its_presses(self):
        got = self.planted("ram.inc", "bcnt:      equ VARS+1280", "ZZ_P:      equ 0C120h ; 2: planted, map 4\n"
                                                                   "bcnt:      equ VARS+1280")
        self.assertIn(frozenset(("ZZ_P", "PRS")), got)

    def test_every_map_rule_misses_a_guarded_read_only_when_listed(self):
        self.assertIn("sd_wv", ramlint.GUARDED)
        self.assertEqual(("ed209.asm", "x_ed_feed", "xfd_o"), ramlint.EVERY_SPANS[0])


if __name__ == "__main__":
    unittest.main()
