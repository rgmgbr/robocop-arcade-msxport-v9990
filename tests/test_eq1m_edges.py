"""Step EQ1 (2026-12-21), beside test_eq1m.py: the parts of rounds 4 and 5's frame work that its tests passed when they were taken out.

- the police car's band: the picture's own flag (m4_cnx) becomes the shown one (car_on) at the VI, both ways;
- R#13 beside the talk's row: m7_r13's bit 6 (the row is due) is the row's alone, never the register's;
- round 5's scene at the round's set-up (ovf_round's own call, msx/v9k/v9r.asm jt_sap): its two entries under the HUD's top group come too.

It uses test_eq1m.py's machine: a round's page 0 from the ROM's own bytes. HS1_BUILD names a build to look at."""
import sys
import unittest
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent)]
import test_eq1m as eq1m  # noqa: E402


class Edges(unittest.TestCase):
    def setUp(self):
        self.p = eq1m.newest()
        if not self.p:
            self.skipTest("no build")

    def test_the_car_s_band(self):
        """the band's colours follow the picture that is shown: on at its VI, off at its VI, and not before"""
        for n in (4, 5):
            r = eq1m.Round(self.p, n)
            shown = r.lab[31]["car_on"]
            r.m.raw[shown] = 0
            for want in (1, 0, 0, 1, 1, 0):
                with self.subTest((n, want)):
                    was = r.m.raw[shown]
                    r.poke("m4_cnx", want)
                    r.irq(1, 0)                         # (no picture is ready: the old one stays)
                    self.assertEqual(r.m.raw[shown], was)
                    r.irq(1)
                    self.assertEqual(r.m.raw[shown], want)

    def test_r13_beside_the_row(self):
        """layer A's bank out of a byte that also says that the row is due"""
        r = eq1m.Round(self.p, 4)
        r.m.raw[r.g["ED_PH"]] = 3                       # (the talk)
        at = r.lab[39]["m7_r13"]
        for due, wrote in ((0x42, [2]), (0x42, []), (0x40, [0]), (0x40, []), (2, [2]), (0, [0])):
            with self.subTest((due, wrote)):
                r.m.raw[at] = due
                self.assertEqual([v for k, v in eq1m.registers(r.irq(1)) if k == 13], wrote)

    def test_round_5_s_scene_at_the_set_up(self):
        """the round's first scene: all of its entries, by the call that the set-up makes"""
        r = eq1m.Round(self.p, 5)
        t, rec = r.lab[37], 0x2F00                      # (a scene's record, anywhere free)
        r.m.raw[rec:rec + 256] = bytes(255 - k for k in range(256))
        r.m.raw[r.l["X31_scn_ptr"]:r.l["X31_scn_ptr"] + 2] = rec.to_bytes(2, "little")
        at, src = t["SWRAM"] + t["N3_SC_MIDAT"], rec + t["N3_SC_MID"]
        self.assertNotEqual(bytes(r.m.raw[at:at + 6]), bytes(r.m.raw[src:src + 6]))
        r.c.call(r.lab[31]["jt_sap"])
        self.assertEqual(bytes(r.m.raw[at:at + 6]), bytes(r.m.raw[src:src + 6]))


if __name__ == "__main__":
    unittest.main()
