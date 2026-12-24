"""tools/stublint.py (m2a): the V9990 edition's build reads no stubbed blob. The tree is clean, and the negative
controls fail as they must: an ungated read of a picture bank variable or of a stub's bank, a stale list entry, a
Makefile that no longer stubs one of the m2a set; and (m2a's review) a read in the `else` of a product with V9K
(`if V9K * X`, `if V9K & X`, `if (V9K == 0) & X`) or of a comparison of one (`if V9K * X == 0`), an equate that names
a stub's bank or a variable, an include found nowhere (or one beside its including file, followed), and a generated
table's row that names a stub."""
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import stublint  # noqa: E402


def lint(src: Path, mk: Path = ROOT / "Makefile", build: Path = None) -> tuple:
    lt = stublint.Lint(src, mk, build)
    lt.run()
    return lt.verdict()


def found(bad: list) -> list:
    return [(f, r, t) for f, _, r, t in bad]


class StubLint(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="stublint_"))
        cls.src = cls.tmp / "msx"
        shutil.copytree(ROOT / "msx", cls.src)
        cls.boom = (cls.src / "boom.asm").read_text()
        cls.p5 = (cls.src / "probe5" / "p5.asm").read_text()
        cls.nobuild = cls.tmp / "nobuild"

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def tearDown(self):
        (self.src / "boom.asm").write_text(self.boom)
        (self.src / "probe5" / "p5.asm").write_text(self.p5)
        (self.src / "probe5" / "m2a_neg.asm").unlink(missing_ok=True)

    def with_boom(self, tail: str, build: Path = None) -> tuple:
        (self.src / "boom.asm").write_text(self.boom + tail)
        return lint(self.src, build=self.nobuild if build is None else build)

    def test_tree_is_clean(self):
        self.assertEqual(lint(ROOT / "msx"), ([], [], []))
        self.assertEqual(lint(ROOT / "msx", build=self.nobuild), ([], [], []))

    def test_ungated_variable_read_fails(self):
        bad, stale, missing = self.with_boom("\nm2a_neg:\n        ld a,(bm_b)\n        call map8\n        ret\n")
        self.assertEqual(found(bad), [("boom.asm", "m2a_neg", "bm_b")])

    def test_ungated_stub_bank_fails(self):
        bad, _, _ = self.with_boom("\nm2a_neg:\n        ld a,VAN27_BANK\n        jp map8\n")
        self.assertEqual(found(bad), [("boom.asm", "m2a_neg", "VAN27_BANK")])

    def test_gated_read_passes(self):
        verdict = self.with_boom("\nm2a_neg:\n        if V9K == 0\n        ld a,(bm_b)\n        call map8\n"
                                 "        endif\n        ret\n")
        self.assertEqual(verdict, ([], [], []))

    def test_store_is_no_read(self):
        verdict = self.with_boom("\nm2a_neg:\n        ld (bm_b),a\n        ret\n")
        self.assertEqual(verdict, ([], [], []))

    def test_else_of_v9k_product_fails(self):
        for cond in ("V9K * V9_TESTID", "V9K & (LAB == 90)", "V9K&&LAB", "(V9K == 0) & LAB", "V9K * LAB == 0"):
            with self.subTest(cond=cond):
                bad, _, _ = self.with_boom(f"\nm2a_neg:\n        if {cond}\n        nop\n        else\n"
                                           "        ld a,(gn_b)\n        endif\n        ret\n")
                self.assertEqual(found(bad), [("boom.asm", "m2a_neg", "gn_b")])

    def test_v9k_off_product_passes(self):
        verdict = self.with_boom("\nm2a_neg:\n        if (V9K == 0) * LAB\n        ld a,(gn_b)\n        endif\n"
                                 "        if V9K\n        nop\n        else\n        ld a,(gn_b)\n        endif\n"
                                 "        ret\n")
        self.assertEqual(verdict, ([], [], []))

    def test_comparison_of_a_product_is_no_product(self):
        bad, _, _ = self.with_boom("\nm2a_neg:\n        if V9K * LAB == 0\n        ld a,(gn_b)\n        endif\n"
                                   "        ret\n")
        self.assertEqual(found(bad), [("boom.asm", "m2a_neg", "gn_b")])

    def test_equate_of_a_stub_bank_fails(self):
        for expr in ("VAN27_BANK", "VAN27_BANK+1", "m2a_e0"):
            with self.subTest(expr=expr):
                bad, _, _ = self.with_boom(f"\nm2a_e0:  equ DF27_BANK\nm2a_e1:  equ {expr}\nm2a_neg:\n"
                                           "        ld a,m2a_e1\n        jp map8\n")
                self.assertEqual(found(bad), [("boom.asm", "m2a_neg", "m2a_e1")])

    def test_equate_of_a_variable_fails(self):
        bad, _, _ = self.with_boom("\nm2a_e1:  equ bk_b\nm2a_neg:\n        ld (m2a_e1),a\n        ld a,(m2a_e1)\n"
                                   "        ret\nm2a_e2:  equ bk_b+1\nm2a_n2:\n        ld a,(m2a_e2)\n        ret\n")
        self.assertEqual(found(bad), [("boom.asm", "m2a_neg", "m2a_e1")])

    def test_include_found_nowhere_fails(self):
        bad, _, _ = self.with_boom('\n        include "m2a_nosuch.inc"\n')
        self.assertEqual(found(bad), [("boom.asm", "(include)", "m2a_nosuch.inc")])

    def test_include_beside_its_file_is_followed(self):
        (self.src / "probe5" / "m2a_neg.asm").write_text("m2a_neg:\n        ld a,FL27_BANK\n        jp map8\n")
        (self.src / "probe5" / "p5.asm").write_text(self.p5 + '\n        include "m2a_neg.asm"\n')
        bad, _, _ = lint(self.src, build=self.nobuild)
        self.assertEqual(found(bad), [("probe5/m2a_neg.asm", "m2a_neg", "FL27_BANK")])

    def test_generated_row_naming_a_stub_fails(self):
        build = self.tmp / "build"
        (build / "rom").mkdir(parents=True, exist_ok=True)
        (build / "conv").mkdir(parents=True, exist_ok=True)
        (build / "rom" / "mapset.inc").write_text(
            "ms_b27:     db SPR_BANK, BM27_BANK, GN27_BANK, FL27_BANK, FL28_BANK, BK27_BANK\n")
        row = "        db SM7_BANK-SFX_BANK+0,0,0A0h,36,17,64,2,15\n"
        (build / "conv" / "sfx_tab.inc").write_text(row)                       # (the probe's table)
        self.assertEqual(lint(ROOT / "msx", build=build), ([], [], []))
        (build / "rom" / "mapset.inc").write_text(
            "ms_b27:     db SPR_BANK, BM27_BANK, GN27_BANK, FL27_BANK, FL28_BANK, BK27_BANK\n"
            "m2a_neg:    db VAN27_BANK\n")
        bad, stale, _ = lint(ROOT / "msx", build=build)
        self.assertEqual(found(bad), [("mapset.inc", "(table)", "VAN27_BANK")])
        self.assertEqual(stale, [])
        (build / "rom" / "sfx_tabv.inc").write_text(row)                       # (the game's table: its $4B is a voice, step ots)
        bad, _, _ = lint(ROOT / "msx", build=build)
        self.assertIn(("sfx_tabv.inc", "(table)", "SM7_BANK"), found(bad))

    def test_stale_entry_fails(self):
        key = ("boom.asm", "no_such_routine")
        stublint.DEAD[key] = "a negative control"
        try:
            _, stale, _ = lint(ROOT / "msx")
        finally:
            del stublint.DEAD[key]
        self.assertEqual([s[1:] for s in stale], [key])

    def test_stale_generated_fails(self):
        keep = stublint.GENERATED
        stublint.GENERATED = keep | {"m2a_nosuch.inc"}
        try:
            _, stale, _ = lint(ROOT / "msx", build=self.nobuild)
        finally:
            stublint.GENERATED = keep
        self.assertEqual(stale, [("G", "m2a_nosuch.inc")])

    def test_unstubbed_blob_fails(self):
        mk = self.tmp / "Makefile"
        text = (ROOT / "Makefile").read_text()
        old = "--blobhi DF27=$(if $(filter 1,$(V9K_ROM)),@)$(strip $(M27)/drum.bin)"
        self.assertIn(old, text)
        mk.write_text(text.replace(old, "--blobhi DF27=$(M27)/drum.bin"))
        _, _, missing = lint(ROOT / "msx", mk)
        self.assertEqual(missing, ["DF27"])


if __name__ == "__main__":
    unittest.main()
