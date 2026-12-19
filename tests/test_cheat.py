"""The cheat build (tools/mkrom.py --cheat, --invuln; make rom CHEAT=1 INVULN=1): its options are
refused out of a test build, its code is assembled only in such builds (inside "if CHEAT" and
"if INVULN"), and the Makefile passes them and names the ROM apart."""
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import mkrom  # noqa: E402

CHEAT_NAMES = re.compile(r"\b(cheat_far|cheat_keys|x_cheat_keys|j_cheat_keys|ck_arm)\b")


def conditions(path: Path):
    """Each line of an asm file with the conditions it is assembled under (if/else/endif, nested)."""
    stack = []
    for line in path.read_text().splitlines():
        code = line.split(";", 1)[0].strip()
        word = code.split()[0].lower() if code else ""
        if word == "if":
            stack.append(code.split(None, 1)[1].strip())
            yield line, tuple(stack)
        elif word == "else":
            stack[-1] = "not " + stack[-1]
            yield line, tuple(stack)
        elif word == "endif":
            yield line, tuple(stack)
            stack.pop()
        else:
            yield line, tuple(stack)


class CheatTests(unittest.TestCase):
    def test_mkrom_refuses_an_invuln_without_a_cheat(self):
        # (FINAL1) --cheat no longer needs --tag: the release's cheat ROM is untagged
        for opts in (["--invuln"], ["--tag", "5", "--invuln"]):
            with self.subTest(opts=opts):
                self.assertEqual(mkrom.main(["mkrom.py", "a", "96", "b.asm", "c.rom"] + opts), 2)

    def test_the_cheat_code_is_in_its_if_blocks(self):
        for path in sorted((ROOT / "msx").glob("*.asm")):
            for line, conds in conditions(path):
                code = line.split(";", 1)[0]
                if CHEAT_NAMES.search(code):
                    self.assertIn("CHEAT", conds, f"{path.name}: {line.strip()}")
                # (no product code under an else of CHEAT or INVULN)
                self.assertNotIn("not INVULN", conds, f"{path.name}: {line.strip()}")
                self.assertNotIn("not CHEAT", conds, f"{path.name}: {line.strip()}")
        # (the definitions: msx/equ.inc's entry point and msx/ram.inc's byte, unused by the product)
        defs = [n for n in ("equ.inc", "ram.inc") if CHEAT_NAMES.search((ROOT / "msx" / n).read_text())]
        self.assertEqual(defs, ["equ.inc", "ram.inc"])

    def test_invuln_touches_only_his_loss_death_and_time_out(self):
        paths = [*(ROOT / "msx").glob("*.asm"), ROOT / "msx" / "cheatkeys.inc"]
        where = {p.name for p in paths for line, conds in conditions(p) if "INVULN" in conds}
        # (his death's state moved to msx/cold_far.asm, the set-up bank FAR4, with room r2: a code move; m2t53: the
        # time out's guard from msx/shots.asm r_jumpcheck to msx/cheatkeys.inc, the fixed code being full)
        self.assertEqual(where, {"robocop.asm", "cold_far.asm", "cheatkeys.inc"})

    def test_the_makefile_passes_the_options(self):
        r = subprocess.run(["make", "-n", "rom", "TAG=5", "D4=", "CHEAT=1", "INVULN=1", "BUILD=/nonexistent/build"],
                           cwd=ROOT, capture_output=True, text=True)
        cmd = " ".join(l for l in r.stdout.replace("\\\n", " ").splitlines() if "tools/mkrom.py" in l)
        self.assertIn("game_v9k_test5_cheat.rom", cmd)   # (K3d) make rom builds the V9990 edition (V9K_ROM ?= 1)
        self.assertIn("--cheat", cmd)
        self.assertIn("--invuln", cmd)
        r = subprocess.run(["make", "-n", "rom", "TAG=5", "D4=", "BUILD=/nonexistent/build"], cwd=ROOT,
                           capture_output=True, text=True)
        cmd = " ".join(l for l in r.stdout.replace("\\\n", " ").splitlines() if "tools/mkrom.py" in l)
        self.assertIn("game_v9k_test5.rom", cmd)   # (K3e) the V9990 edition's test ROM, no cheat
        self.assertIn("--v9k", cmd)
        self.assertNotIn("--cheat", cmd)
        self.assertNotIn("--invuln", cmd)
        r = subprocess.run(["make", "-n", "rom", "TAG=5", "D4=", "V9K_ROM=0", "BUILD=/nonexistent/build"], cwd=ROOT,
                           capture_output=True, text=True)
        cmd = " ".join(l for l in r.stdout.replace("\\\n", " ").splitlines() if "tools/mkrom.py" in l)
        self.assertIn("game_test5.rom", cmd)       # (K3e) V9K_ROM=0: release 1.0.0's game, its own name
        self.assertNotIn("--v9k", cmd)
        self.assertNotIn("--cheat", cmd)


if __name__ == "__main__":
    unittest.main()
