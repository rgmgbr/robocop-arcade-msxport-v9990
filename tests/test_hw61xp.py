"""hw61xp (2026-12-22): two faults of the picture's mends that hw61's own tests let through.

- round 5's shutters on the roof: the window's black is a picture on layer A in the pen of bank 0 nearest black (n5_pens, by the scene), and a shutter closes and
  opens with the bands on: no run of the bottom HUD group that can be shown with a scene may write that pen's entry (hw61's roof wrote it pink on lines 196-211).
- v9pal2.inc's two colours: written also where the V9990's HR flag stands still (nobody's manual says that it goes on with the display off or in the frame's
  blank): bw_run leaves an entry past its caps for the next frame's run, and a text's two colours have none."""
import json
import re
import sys
import unittest
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent)]
import test_hw61  # noqa: E402
from test_eq1w import Built  # noqa: E402

R5 = test_hw61.BUILD / "rom/T5_pens.inc"


@unittest.skipUnless(R5.exists() and (test_hw61.G3 / "n3low.json").exists(), "no build/rom/T5_pens.inc")
class WindowsBlack(unittest.TestCase):
    def test_round_5(self):
        pens = [int(v) for v in re.search(r"(?m)^n5_pens: db (.*)$", R5.read_text())[1].split(",")]
        js = json.loads((test_hw61.G3 / "n3low.json").read_text())
        for s, scenes in (("F", (0, 1)), ("Fred", (0, 1)), ("R", (2,))):    # (nf3_hud.py STRETCHES: the roof's is the last scene's place)
            for k in scenes:
                with self.subTest((s, k)):
                    self.assertNotIn(f"0:{pens[k]}", js[s]["lines"], "the shutters' black changes its colour on the bottom HUD group's lines")


class Still(Built):
    def test_the_two_colours_go_out_whatever_hr_does(self):
        image = Path(self.p + ".far31.bin").read_bytes()
        for bank, at in ((34, "m2_rdyc"), (37, "s4_rdyc")):
            for name, hr in (("0", lambda n: 0), ("1", lambda n: 0x20), ("on", lambda n: 0x20 if n % 27 < 8 else 0)):
                for sp in (0xCFCE, 0xCFCF):                                 # (the game's stack starts at an odd address: msx/equ.inc STK_TOP)
                    with self.subTest((bank, "HR " + name, hex(sp))):
                        c, m, chip = self.cpu(bank)
                        m.raw[0x100:0x100 + len(image)] = image
                        n, log = [0], []

                        def inp(p, hr=hr, n=n):
                            n[0] += p == 0x65
                            return hr(n[0]) if p == 0x65 else 0
                        c.inp, c.out = inp, lambda p, v, log=log: log.append((p, v))
                        c.iff, c.sp = 1, sp
                        c.setp("HL", self.far[bank][at])
                        c.call(self.far[bank]["v9_2pal"])
                        want = self.bin[bank][self.far[bank][at] - 0xA000:][:6]
                        self.assertEqual(log, [(0x64, 14), (0x63, 248), *((0x61, v) for v in want[:3]), (0x64, 14), (0x63, 252), *((0x61, v) for v in want[3:])])
                        self.assertEqual((c.iff, c.pair("HL"), c.sp), (1, self.far[bank][at] + 6, sp))


if __name__ == "__main__":
    unittest.main()
