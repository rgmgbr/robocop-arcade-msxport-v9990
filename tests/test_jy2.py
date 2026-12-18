"""Step jy2 (2026-12-18): the room made in the ROM of the V9990 edition. RoboCop's V9958 blob cut to its head
(tools/v9k/jy2/sprhead.py) on blobs made here; tools/stublint.py's rule for the cut banks and the later maps' pictures,
each made to fail once on purpose."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools/v9k/jy2"))
import sprhead  # noqa: E402
import stublint  # noqa: E402

EQ = {"SPR_COMPS": 4, "SPR_LOOK": 12, "SPR_BODY": 76, "SPR_SHOTS": 92}
END = EQ["SPR_SHOTS"] + 18 * 48
INC = "".join(f"{k}:  equ {v}\n" for k, v in EQ.items())


def blob(banks: int = 3) -> bytearray:
    """a small blob of the same format: 4 compositions, the lookups, the shots, the records from END on"""
    b = bytearray(banks * 8192)
    for k in range(4):
        off = END + 40 * k
        b[3 * k:3 * k + 3] = bytes((0, off & 255, off >> 8))
    for i in range(EQ["SPR_LOOK"], EQ["SPR_SHOTS"]):
        b[i] = 0xFF if i % 7 == 0 else i % 4
    b[END:] = bytes((i * 7 + 1) & 255 for i in range(len(b) - END))
    return b


class SprHead(unittest.TestCase):
    def test_the_head_ends_after_the_shots(self):
        self.assertEqual(sprhead.head_len(bytes(blob()), EQ), END)

    def test_a_record_in_the_head_is_refused(self):
        b = blob()
        b[1:3] = (END - 1).to_bytes(2, "little")
        self.assertRaises(ValueError, sprhead.head_len, bytes(b), EQ)

    def test_a_lookup_past_the_compositions_is_refused(self):
        b = blob()
        b[EQ["SPR_LOOK"] + 1] = 4
        self.assertRaises(ValueError, sprhead.head_len, bytes(b), EQ)

    def test_parts_out_of_order_are_refused(self):
        self.assertRaises(ValueError, sprhead.head_len, bytes(blob()), dict(EQ, SPR_BODY=8))

    def test_the_tool_cuts_and_counts_the_banks(self):
        with tempfile.TemporaryDirectory() as t:
            src, out = Path(t) / "spr.bin", Path(t) / "o" / "head.bin"
            src.write_bytes(bytes(blob()))
            src.with_suffix(".inc").write_text(INC)
            cmd = [sys.executable, "-I", str(ROOT / "tools/v9k/jy2/sprhead.py"), str(src), str(out), "--banks"]
            self.assertEqual(subprocess.run(cmd + ["2"], capture_output=True).returncode, 0)
            self.assertEqual(out.read_bytes(), bytes(blob())[:END])
            self.assertEqual(out.with_suffix(".inc").read_text(), INC)
            self.assertEqual(subprocess.run(cmd + ["3"], capture_output=True).returncode, 1)    # (the Makefile's room)


class RoomLint(unittest.TestCase):
    """stublint's part of the room: each fails once on purpose"""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="jy2_"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        shutil.copytree(ROOT / "msx", self.tmp / "msx")
        self.mk = self.tmp / "Makefile"
        self.mk.write_text((ROOT / "Makefile").read_text())

    def verdict(self):
        lt = stublint.Lint(self.tmp / "msx", self.mk, self.tmp / "nobuild")
        lt.run()
        return lt.verdict()

    def test_the_copy_is_clean(self):
        self.assertEqual(self.verdict(), ([], [], []))

    def test_each_of_the_pictures_must_be_a_stub(self):
        for name in stublint.JY2_STUBS:
            text = (ROOT / "Makefile").read_text()
            here = f"--blobhi {name}=$(if $(filter 1,$(V9K_ROM)),@)"
            self.assertEqual(text.count(here), 1, name)
            self.mk.write_text(text.replace(here, f"--blobhi {name}="))
            self.assertIn(name, self.verdict()[2])

    def test_the_sprite_blob_must_be_cut(self):
        self.mk.write_text(self.mk.read_text().replace("spr_head.bin --blob ROOMA=~11", "robocop_spr.bin"))
        self.assertIn("SPR's cut", self.verdict()[2])

    def test_a_live_read_past_the_head_fails(self):
        p = self.tmp / "msx" / "boom.asm"
        p.write_text(p.read_text() + "\njy2_neg:\n        ld a,(hl)\n        add a,SPR_BANK\n        jp map8\n")
        self.assertEqual([(f, r, t) for f, _, r, t in self.verdict()[0]], [("boom.asm", "jy2_neg", "SPR_BANK+")])

    def test_a_loader_without_its_gate_fails(self):
        p = self.tmp / "msx" / "crane.asm"
        s = p.read_text()
        self.assertEqual(s.count("        if V9K                  ; (jy2)"), 1)
        p.write_text(s.replace("        if V9K                  ; (jy2)", "        if 0                    ; (jy2)"))
        self.assertIn("CRN3_BANK", [t for *_, t in self.verdict()[0]])


if __name__ == "__main__":
    unittest.main()
