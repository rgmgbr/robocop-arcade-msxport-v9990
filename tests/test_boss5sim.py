"""Map 5's boss $2D (tools/boss5sim.py, F10d): its rules on their own, msx/boss5.asm's tables against the model's at 80 %,
and the model against MAME's walk1 (build/dossier/F10_map5/walk1, or the folder named by BOSS5_WALK); that one is skipped
without the capture, the table check without build/arcade/maincpu.bin."""
import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import boss5sim  # noqa: E402

WALK = Path(os.environ.get("BOSS5_WALK", ROOT / "build" / "dossier" / "F10_map5" / "walk1"))
MAINCPU = ROOT / "build" / "arcade" / "maincpu.bin"


def sc(v: float) -> int:
    return int(round(v * 0.8))


def asm_rows(label: str, v9k: bool = False) -> list[int]:
    """The numbers of msx/boss5.asm's db rows under a label, to the next label: the MSX2 edition's (the last table of that name), or the
    V9990 edition's (the first, under `if V9K`)."""
    out, on = [], False
    for ln in (ROOT / "msx" / "boss5.asm").read_text().splitlines():
        if ln.startswith(label + ":"):
            if on and v9k:
                break
            out, on = [], True
            continue
        if on and ln and not ln[0].isspace():
            if v9k:
                break
            on = False
        if on and ln.strip().startswith("db "):
            out += [int(v) for v in ln.split(";")[0].strip()[3:].split(",")]
    return out


class RuleTests(unittest.TestCase):
    def test_walk_round_trip_and_shots(self):
        b = boss5sim.Boss()
        xs, acts, ev = [], [], []
        for t in range(1200):
            for k, v in b.tick(1700, (1536, 256)):
                ev.append((t, k, v))
            xs.append(b.x)
            acts.append(b.act)
        self.assertEqual(acts[62], 0)
        self.assertEqual(acts[63], 1)                   # 64 ticks of action 0 (variant 1)
        self.assertEqual(min(xs), 1856 - 224)           # 224 px left, then right
        self.assertEqual(acts[xs.index(1856 - 224) + 1], 2)
        strides = [t for t in range(1, 1200) if xs[t] != xs[t - 1]]
        self.assertEqual({strides[i + 1] - strides[i] for i in range(len(strides) - 1)} - {6}, {5})  # (6: a turn)
        shots = [(t, k) for t, k, _ in ev if k in ("shot", "lob")]
        self.assertTrue(shots and {k for _, k in shots} == {"shot", "lob"})
        gaps = {shots[i + 1][0] - shots[i][0] for i in range(len(shots) - 1) if shots[i + 1][1] == shots[i][1]}
        self.assertIn(20, gaps)                         # frames 1 and 5: every 20 ticks

    def test_death_script(self):
        b = boss5sim.Boss()
        b.hit(40)
        booms = [t for t in range(200) for k, _ in b.tick(1700, (1536, 256)) if k == "boom"]
        self.assertEqual(len(booms), 32)
        self.assertEqual(booms[1] - booms[0], 3)


class AsmTableTests(unittest.TestCase):
    def test_places_at_80(self):
        self.assertEqual(asm_rows("b5_shot"), [sc(v) for p in boss5sim.SHOT8 for v in p])
        lob = [v for gx, gy in boss5sim.GUN_AT for v in (sc(gx + boss5sim.LOB[0]), sc(gy + boss5sim.LOB[1]))]
        self.assertEqual(asm_rows("b5_lobt"), lob)
        self.assertEqual(asm_rows("b5_dtab"), boss5sim.DEATH)

    def test_places_whole(self):
        """the V9990 edition's (om5a): the arcade's own"""
        self.assertEqual(asm_rows("b5_shot", True), [v for p in boss5sim.SHOT8 for v in p])
        self.assertEqual(asm_rows("b5_lobt", True), [v for gx, gy in boss5sim.GUN_AT for v in (gx + boss5sim.LOB[0], gy + boss5sim.LOB[1])])
        self.assertNotEqual(asm_rows("b5_shot", True), asm_rows("b5_shot"))

    @unittest.skipUnless(MAINCPU.exists(), "no build/arcade/maincpu.bin")
    def test_tables_against_program(self):
        self.assertEqual(boss5sim.check_tables(MAINCPU.read_bytes()), [])


@unittest.skipUnless((WALK / "raw.txt").exists(), "no walk1 capture")
class Walk1Tests(unittest.TestCase):
    def test_exact(self):
        r = boss5sim.run(WALK)
        good, n, _ = r["state"]
        self.assertEqual((good, n), (786, 786))
        hit, nm, na = r["proj"][:3]
        self.assertEqual((hit, nm, na), (24, 24, 24))
        self.assertEqual(r["snd20"], (35, 35, 35))


if __name__ == "__main__":
    unittest.main()
