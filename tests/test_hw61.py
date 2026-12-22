"""hw61 (2026-12-22): two of test ROM 60's faults that step EQ2 found in round 5.

- BEST PLAYERS' column RD: the arcade shows the round's place in the game's order ($3CA2 puts $3CE2[map] where $1DC5E takes RD from): 03 for the junk yard (the
  code's map 4), 04 for the narcotics factory (map 3). m2_rec's own code is run for every map.
- the bottom HUD group on the roof of round 5 (n3low.inc's stretch R): no entry of a palette bank changes its colour while somebody or something above it still
  shows that entry. The sprites' banks against the last lines measured in the arcade's walks (nf3_hud.py ROOF_LAST), the scenery's bank 0 against the whole
  picture under every place of the camera; ROOF_LAST itself against nothing here (its walks are MAME's). The engine is told which stretch has a second bank."""
import json
import os
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools/v9k/nf0")]
import z80mini  # noqa: E402
from test_eq1w import labels, newest  # noqa: E402

BUILD = Path(os.environ.get("BUILD") or ROOT / "build")
G3, G4 = BUILD / "v9k/game3", BUILD / "v9k/game4"
SRC = (ROOT / "tools/v9k/nf3/nf3_hud.py").read_text()


def roof_last():
    s = re.search(r"(?ms)^ROOF_LAST = (\{.*?\}\})$", SRC)
    return eval(s[1], {})                                       # noqa: S307  (this file's own literal)


class Order(unittest.TestCase):
    def test_rd(self):
        p = newest()
        if not p:
            self.skipTest("no build with its label files")
        far = labels(p + ".far34.labels")
        if "m2rd" not in far:
            self.fail("m2_rec without the table's 3 and 4 (test ROM 60's or older)")
        code = Path(p + ".far34.bin").read_bytes()
        a, b = far["m2_rec"] - 0xA000, far["m2rd"] - 0xA000
        self.assertEqual(code[b], 0x32)                         # ld (hs_rd),a
        got = []
        for m in range(9):
            mem = bytearray(65536)
            mem[0xA000:0xA000 + len(code)] = code
            mem[far["m2rd"] + 3] = 0xC9                         # (a ret behind it)
            mem[far["st_map"]] = m
            cpu = z80mini.Z80(_Ram(mem))
            cpu.call(far["m2_rec"])
            got.append(mem[far["hs_rd"]])
        self.assertEqual(got, [0, 1, 2, 4, 3, 5, 6, 7, 8])      # $3CE2
        self.assertLessEqual(len(code), 8192)
        self.assertLess(b - a, 16)


class _Ram:
    def __init__(self, raw):
        self.raw = raw

    def rd(self, a):
        return self.raw[a & 0xFFFF]

    def wr(self, a, v):
        self.raw[a & 0xFFFF] = v


@unittest.skipUnless((G3 / "n3low.json").exists(), "no build/v9k/game3")
class Roof(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.js = json.loads((G3 / "n3low.json").read_text())
        cls.r = cls.js["R"]
        cls.lines = {(int(k.split(":")[0]), int(k.split(":")[1])): y for k, y in cls.r["lines"].items()}

    def late(self, lines):
        """the entries that change while they still show, by the measured last lines"""
        last = roof_last()
        return {k: (y, last[k[0]][k[1]]) for k, y in lines.items() if k[0] and last[k[0]].get(k[1], -1) >= y}

    def test_sprites(self):
        self.assertEqual(self.late(self.lines), {})
        # test ROM 60's run, all of it in bank 1: nine of its entries change too early
        old = "1:8 1:14 1:10 1:4 1:13 1:6 1:3 1:7 1:5 1:11 1:12 1:15 1:9".split()
        was = self.late({(1, int(k[2:])): 184 + n for n, k in enumerate(old)})
        self.assertEqual(sorted(e for _, e in was), [3, 4, 5, 7, 9, 11, 12, 14, 15])

    def test_scenery(self):
        try:
            import numpy as np
        except ImportError:
            self.skipTest("no numpy")
        z = np.load(G3 / "fit3.npz", allow_pickle=True)
        img = np.where(z["front"] > 0, z["front"], z["back"])
        x0, x1, y0 = self.r["from_cx"], 1536, 256               # the camera's places there: y 256 is the highest, and what shows only goes up from it
        w = img[y0 + 36:y0 + 36 + 212, x0:x1 + 256]
        for (b, e), y in self.lines.items():
            if b == 0:
                at = np.nonzero((w == e).any(1))[0]
                self.assertLess(int(at.max()) if len(at) else -1, y, e)

    def test_two_banks(self):
        self.assertEqual({s: r["banks"][0] == r["banks"][1] for s, r in self.js.items()}, {"F": True, "R": False, "Fred": True})
        red = {str(p) for p in (7, 10, 11, 13, 14)}
        for p, (b, e) in self.r["ent"].items():
            self.assertEqual(b, self.r["banks"][p in red], p)   # a block has a second sprite only while the red bar shows in it
        q = lambda f, k: int(re.search(rf"(?m)^{k}: equ (\d+)", f.read_text())[1])                               # noqa: E731
        inc = BUILD / "rom/v9p5.inc"
        if not inc.exists():
            self.skipTest("no build/rom/v9p5.inc")
        self.assertEqual(q(inc, "V5_LOWP2") ^ q(BUILD / "rom/T4_m4_hudq.inc", "M4_LOWP2"), 1 << 1)


if __name__ == "__main__":
    unittest.main()
