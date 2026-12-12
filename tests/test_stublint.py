"""tools/stublint.py (m2a): the V9990 edition's build reads no stubbed blob. The tree is clean, and the negative
controls fail as they must: an ungated read of a picture bank variable or of a stub's bank, a stale list entry, and
a Makefile that no longer stubs one of the m2a set."""
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import stublint  # noqa: E402


def lint(src: Path, mk: Path = ROOT / "Makefile") -> tuple:
    lt = stublint.Lint(src, mk)
    lt.run()
    return lt.verdict()


class StubLint(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="stublint_"))
        cls.src = cls.tmp / "msx"
        shutil.copytree(ROOT / "msx", cls.src)
        cls.boom = (cls.src / "boom.asm").read_text()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def tearDown(self):
        (self.src / "boom.asm").write_text(self.boom)

    def with_boom(self, tail: str) -> tuple:
        (self.src / "boom.asm").write_text(self.boom + tail)
        return lint(self.src)

    def test_tree_is_clean(self):
        self.assertEqual(lint(ROOT / "msx"), ([], [], []))

    def test_ungated_variable_read_fails(self):
        bad, stale, missing = self.with_boom("\nm2a_neg:\n        ld a,(bm_b)\n        call map8\n        ret\n")
        self.assertEqual([(f, r, t) for f, _, r, t in bad], [("boom.asm", "m2a_neg", "bm_b")])

    def test_ungated_stub_bank_fails(self):
        bad, _, _ = self.with_boom("\nm2a_neg:\n        ld a,VAN27_BANK\n        jp map8\n")
        self.assertEqual([(f, r, t) for f, _, r, t in bad], [("boom.asm", "m2a_neg", "VAN27_BANK")])

    def test_gated_read_passes(self):
        verdict = self.with_boom("\nm2a_neg:\n        if V9K == 0\n        ld a,(bm_b)\n        call map8\n"
                                 "        endif\n        ret\n")
        self.assertEqual(verdict, ([], [], []))

    def test_store_is_no_read(self):
        verdict = self.with_boom("\nm2a_neg:\n        ld (bm_b),a\n        ret\n")
        self.assertEqual(verdict, ([], [], []))

    def test_stale_entry_fails(self):
        key = ("boom.asm", "no_such_routine")
        stublint.DEAD[key] = "a negative control"
        try:
            _, stale, _ = lint(ROOT / "msx")
        finally:
            del stublint.DEAD[key]
        self.assertEqual([s[1:] for s in stale], [key])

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
