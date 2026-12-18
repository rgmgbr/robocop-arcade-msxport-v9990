"""(m2dor, 2026-12-18) Map 2's doorway thugs' wait at the view's edge (msx/far6.asm tos_m2, dor_t): FAR6 cannot include
msx/v9k/v9ram.inc (main_labels.inc's names), so it names the renderer's and the gate's bytes it reads and writes by its own
equates (dor_lc LINECNT, dor_np v9_npic, dor_zf g2_pic, dor_ref g_ref) and the streets' grounds (dor_g1 M2_G1, dor_g2
M2_G2). Each must hold, in the labels of the build, the value of the name it copies: FAR31's (msx/v9k/v9r.asm) and FAR24's
(msx/v9k/v9gate.asm). DOR_LIM is 16 less the street's margin G2_MW less 4 (type $01's most a line, g2c_e01). Skipped
without a build (make rom)."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def build_prefix():
    """The newest V9990 build's: the product's or a test build's (game_v9k_testN, its D4 twin; not the cheat's)."""
    rom = ROOT / "build" / "rom"
    cands = [p for p in rom.glob("game_v9k*.far6.labels")
             if re.fullmatch(r"game_v9k(_test\d+(_d4)?)?\.far6\.labels", p.name)]
    if not cands:
        return None
    latest = max(cands, key=lambda p: p.stat().st_mtime)
    return latest.parent / latest.name[:-len(".far6.labels")]


def labels(p):
    d = {}
    for ln in Path(p).read_text().splitlines():
        m = re.match(r"^([A-Za-z_]\w*):\s*equ\s+\$([0-9A-Fa-f]+)", ln)
        if m:
            d[m.group(1)] = int(m.group(2), 16)
    return d


PRE = build_prefix()
UNITS = {n: Path(f"{PRE}.far{n}.labels") for n in (6, 24, 31)} if PRE else {}
BUILT = bool(UNITS) and all(p.exists() for p in UNITS.values())


@unittest.skipUnless(BUILT, "no V9990 build's far6, far24 and far31 labels (make rom)")
class DoorEquates(unittest.TestCase):
    def test_copies(self):
        f6, f24, f31 = (labels(UNITS[n]) for n in (6, 24, 31))
        if "dor_lc" not in f6:
            self.skipTest("a build without m2dor's code")
        pairs = [("dor_lc", f31, "LINECNT"), ("dor_np", f31, "v9_npic"), ("dor_zf", f24, "g2_pic"),
                 ("dor_ref", f24, "g_ref"), ("dor_g1", f24, "M2_G1"), ("dor_g2", f24, "M2_G2")]
        for mine, unit, name in pairs:
            with self.subTest(mine=mine):
                self.assertIn(name, unit)
                self.assertEqual(f6[mine], unit[name], f"msx/far6.asm {mine} is not {name}")

    def test_room(self):
        f6, f24 = labels(UNITS[6]), labels(UNITS[24])
        if "DOR_LIM" not in f6 or "G2_MW" not in f24:
            self.skipTest("a build without m2dor's code or the gate's margin")
        self.assertEqual(f6["DOR_LIM"], 16 - f24["G2_MW"] - 4)


if __name__ == "__main__":
    unittest.main()
