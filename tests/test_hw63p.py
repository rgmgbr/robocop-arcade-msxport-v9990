"""hw63p (2026-12-22): a picture of round 5 that test ROM 62 shows otherwise than the arcade. It is in the round's own code and head; the other rounds keep their
bytes.

- **A punch with UP held.** player_walk_anim ($18FF4) asks for the aim ($FFB245) first: at 0, up, his legs stand together ($12, never mirrored), whatever his arms
  do; player_torso ($18EEC) draws the punch ($15-$17) over them, and player_bob ($19060) lowers the torso by a line on the walk's phases with bit 1. The port had
  the walk's legs under the punch. Now msx/v9k/v9r5.asm m4r5 takes the records of legs $12, and the head holds the torso a line lower at "left", which the aim up
  never is (tools/v9k/nf3/nf3_sprites.py UP_PUNCH).

The round's own page 0 runs in a small Z80 (tools/v9k/nf0/z80mini.py; tests/test_nf4.py's Case). What it is held to is the arcade's rule written by
hand; every check is given the old picture too, and must refuse it."""
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TORSOS = (0x48, 0, 1, 2, 3, 4, 0x15, 0x16, 0x17)                            # his table's order (msx/v9k/v9r.asm torsos)
PUNCHES, AIR = (0x15, 0x16, 0x17), 0x14


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


N4 = load("hw63p_test_nf4", ROOT / "tests" / "test_nf4.py")
Case = N4.Shots.__mro__[1]                                                  # (the pieces of round 5's page 0 in the small Z80)


class Punch(Case):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.head = (N4.G3 / "v9h.bin").read_bytes()

    def rec(self, legs, torso, flash, left):
        """the pieces of the record at a place of his table: {(cell, palette, only while it flashes, x, y)}"""
        at = self.c.e["V9_ROBO"] + 2 * ((((legs - 0x0A) * 9 + TORSOS.index(torso)) * 2 + flash) * 2 + left)
        return set(self.c.d.rec(int.from_bytes(self.head[at:at + 2], "little")))

    def shown(self, torso, aim, walk, legs=None, flash=0, left=0, weapon=0):
        """the pieces that round 5's drawer takes for him on his feet"""
        g, L, w, out = self.g, self.L, self.world(), []
        w.raw[0x8000:0xA000] = self.head[:0x2000]
        for k, v in (("r_state", 0), ("r_body", 0xFF), ("r_aim", aim), ("r_walk", walk), ("r_legs", 0x0A + walk if legs is None else legs), ("r_torso", torso),
                     ("r_flh", flash), ("r_left", left), ("r_invul", 0), ("wp_cur", weapon)):
            w.wr(L[k], v)
        w.raw[g["X31_torsos"]:g["X31_torsos"] + 9] = bytes(TORSOS)
        c = self.cpu(w)
        c.traps[g["map8"]] = lambda cpu: self.assertEqual(cpu.r["A"], g["V5_HEAD"])
        c.traps[g["X31_pic_rec"]] = lambda cpu: out.append(cpu.pair("HL"))
        c.r["C"] = left
        c.call(g["m4r_p"])
        self.assertEqual(len(out), 1)
        return set(self.c.d.rec(out[0]))

    def arcade(self, torso, walk, flash=0):
        """a punch with the aim up by the arcade's rule: legs $12 at their place; the torso of the same punch, by player_bob a line lower on the phases 2, 3, 6, 7"""
        both = self.rec(0x12, torso, flash, 0)
        legs = {q for q in both if q[4] >= -32}
        low = 1 if walk & 2 else 0
        return legs | {q[:4] + (q[4] + low,) for q in both - legs}

    def test_the_legs_stand_together_and_the_torso_bobs(self):
        for torso in PUNCHES:
            for walk in range(8):
                for flash in (0, 1):
                    got = self.shown(torso, 0, walk, flash=flash)
                    self.assertEqual(got, self.arcade(torso, walk, flash), (hex(torso), walk, flash))
                    self.assertNotEqual(got, self.rec(0x0A + walk, torso, flash, 0), (hex(torso), walk))     # test ROM 62's
                    self.assertEqual(self.shown(torso, 0, walk, flash=flash, weapon=3), got)               # (the rifle's own records are the gun's)

    def test_the_legs_are_those_under_a_gun_that_points_up(self):
        """the cells and places of legs $12 under a punch and under the gun held up (torso $04) are the same ones"""
        legs = lambda torso, left=0: {q for q in self.rec(0x12, torso, 0, left) if q[4] >= -32}             # noqa: E731
        for torso in PUNCHES:
            self.assertTrue(legs(torso))
            self.assertEqual(legs(torso), legs(0x04))
            self.assertEqual(legs(torso, 1), legs(torso))                                                   # never mirrored
            self.assertNotEqual(legs(torso), {q for q in self.rec(0x0A, torso, 0, 0) if q[4] >= -32})

    def test_every_other_pose_is_as_it_was(self):
        """another aim, another torso, in the air: the record of his legs, his torso and his side"""
        n = 0
        for torso in TORSOS:
            for aim in range(8):
                for walk in range(8):
                    for legs in (0x0A + walk, AIR):
                        for left in (0, 1):
                            if torso in PUNCHES and aim == 0 and legs != AIR:
                                continue
                            self.assertEqual(self.shown(torso, aim, walk, legs, 0, left), self.rec(legs, torso, 0, left), (torso, aim, walk, legs, left))
                            n += 1
        self.assertGreater(n, 2000)


if __name__ == "__main__":
    unittest.main()
