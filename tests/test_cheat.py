"""The cheat build (tools/mkrom.py --cheat, --invuln; make rom CHEAT=1 INVULN=1): its options are
refused out of a test build, its code is assembled only in such builds (inside "if CHEAT" and
"if INVULN"), and the Makefile passes them and names the ROM apart. (hw62) Its keys, run: F5 ends the round
that is played, with a sound key of the V9990 edition's test ROMs (F1 to F3) down as without."""
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/v9k/nf0")]
import mkrom  # noqa: E402
import z80mini  # noqa: E402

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


@unittest.skipUnless(shutil.which("z80asm"), "no z80asm")
class KeyTests(unittest.TestCase):
    """msx/cheatkeys.inc x_cheat_keys, assembled alone and run a tick at a time"""
    VARS = "st_map t_min t_sec t_sub r_emax r_energy ck_arm flow st_round mus_q".split()
    F1, F2, F3 = 0xDF, 0xBF, 0x7F                       # the keyboard's row 6 with one of them down

    def keys(self, v9k, row6, held=False):
        """round 4 of a game in play: F5 pressed (held: down since before the round) with row 6 as given: (the round's number, flow, the effects asked for)"""
        eq = {n: 0xC100 + i for i, n in enumerate(self.VARS)}
        eq.update(MQ_STOP=0xFF, FL_CLEAR=1, INVULN=0, M6_ON=1, M7_ON=1, V9K=v9k, kb_row=0x8000, sfx=0x8001, t_second=0x8002)
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "k.asm").write_text("".join(f"{n}: equ {v}\n" for n, v in eq.items()) + " org 0A000h\n"
                                           + (ROOT / "msx/cheatkeys.inc").read_text())
            subprocess.run(["z80asm", "-o", "k.bin", "k.asm"], check=True, capture_output=True, cwd=d)
            code = (Path(d) / "k.bin").read_bytes()
        ram, asked = bytearray(65536), []
        ram[0xA000:0xA000 + len(code)] = code

        class Mem:
            def rd(self, a):
                return ram[a & 0xFFFF]

            def wr(self, a, v):
                ram[a & 0xFFFF] = v

        z = z80mini.Z80(Mem())
        row = {6: 0xFF, 7: 0xFF}
        z.traps = {eq["kb_row"]: lambda c: c.r.update(A=row[c.r["A"]]), eq["sfx"]: lambda c: asked.append(c.r["A"])}
        z.sp = 0xC800
        ram[eq["st_map"]] = ram[eq["st_round"]] = 4
        if not held:
            z.call(0xA000)                              # (a tick with F5 up arms it)
        row.update({6: row6, 7: 0xFD})
        for _ in range(3):
            z.call(0xA000)
        return ram[eq["st_round"]], ram[eq["flow"]], asked

    def test_f5_ends_the_round_that_is_played(self):
        for v9k in (0, 1):
            self.assertEqual(self.keys(v9k, 0xFF), (4, 1, [1]))
            self.assertEqual(self.keys(v9k, 0xFF, held=True), (4, 0, []))

    def test_a_sound_key_with_f5_asks_for_no_other_round_here(self):
        for k in (self.F1, self.F2, self.F3, 0x1F):
            self.assertEqual(self.keys(1, k), (4, 1, [1]))
        self.assertEqual([self.keys(0, k)[0] for k in (self.F1, self.F2, self.F3)], [8, 7, 9])      # (the MSX2 edition's checks' route, as ever)


if __name__ == "__main__":
    unittest.main()
