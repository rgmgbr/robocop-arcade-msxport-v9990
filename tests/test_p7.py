"""P7's cadence (tools/mkrom.py --cad MAX,ADAPT,DOWN,ONE; make rom CAD=...): its values are checked before
anything is built, and the Makefile passes them (robocop2's plain rule by default)."""
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import mkrom  # noqa: E402


class CadenceTests(unittest.TestCase):
    def test_mkrom_refuses_bad_values(self):
        for cad in ("5,8,4,2", "0,8,4,1", "3,4,4,2", "3,8,3,2", "3,8,9,2", "3,8,4,1", "2,8,4,3", "1,8,5,2", "3,8,4"):
            with self.subTest(cad=cad):
                self.assertEqual(mkrom.main(["mkrom.py", "a", "96", "b.asm", "c.rom", "--cad", cad]), 2)

    def test_the_makefile_passes_the_cadence(self):
        def cmd(*extra):
            r = subprocess.run(["make", "-n", "rom", "TAG=5", "BUILD=/nonexistent/build", *extra], cwd=ROOT,
                               capture_output=True, text=True)
            return " ".join(l for l in r.stdout.replace("\\\n", " ").splitlines() if "tools/mkrom.py" in l)
        self.assertIn("--cad 4,8,4,3,4", cmd())     # (the last: map 4's boss fight; 2 in the MSX2 edition, 4 here: the Makefile's CAD)
        self.assertIn("--cad 1,8,5,1", cmd("CAD=1,8,5,1"))


if __name__ == "__main__":
    unittest.main()
