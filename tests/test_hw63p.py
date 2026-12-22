"""hw63p (2026-12-22): two pictures of round 5 that test ROM 62 shows otherwise than the arcade. Both are in the round's own code and head; the other rounds keep
their bytes.

- **A punch with UP held.** player_walk_anim ($18FF4) asks for the aim ($FFB245) first: at 0, up, his legs stand together ($12, never mirrored), whatever his arms
  do; player_torso ($18EEC) draws the punch ($15-$17) over them, and player_bob ($19060) lowers the torso by a line on the walk's phases with bit 1. The port had
  the walk's legs under the punch. Now msx/v9k/v9r5.asm m4r5 takes the records of legs $12, and the head holds the torso a line lower at "left", which the aim up
  never is (tools/v9k/nf3/nf3_sprites.py UP_PUNCH).
- **The spark of a shot that flew up.** shot_spark ($1146A) flips its cell by the shot's direction (the table $114C2: upside down for the directions 0-3, up and
  up to the right). msx/v9k/v9gate5.asm j5i_pk marks such a shot's spark (bit 5 of pk_f), msx/v9k/v9r5.asm m4_spk draws the upside-down one of the gunmen's
  sparks, which the head had already.

The round's own page 0 and tick code run in a small Z80 (tools/v9k/nf0/z80mini.py; tests/test_nf4.py's Case). What they are held to is the arcade's rule written by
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


class Star(Case):
    UP = {0, 1, 16, 17, 18, 19}                                             # weapon 0's code is the aim (0 up, 1 up to the right), weapon 1's 16 + the direction

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        pre = N4.built()
        cls.rom = Path(f"{pre}.rom").read_bytes()
        cls.lab = cls.n4chk.j4chk.labels(str(pre), 43)

    def ticks(self, f, code, n=2):
        """the first part of J5_PK (his shots' and his punch's spark), N ticks from pk_f = F on: ([pk_vis after each], pk_f at the end)"""
        L, w, out = self.lab, N4.World(), []
        w.raw[0x4000:0x4000 + 0x4000] = Path(f"{N4.built()}.code.bin").read_bytes()[:0x4000].ljust(0x4000, b"\0")
        w.raw[0xA000:0xC000] = self.rom[L["FAR43_BANK"] * 8192:][:8192]
        w.wr(L["pk_f"], f)
        w.wr(L["sk_c"], code)
        w.wr(L["CL_P"], 0)
        for _ in range(n):
            c = N4.z80mini.Z80(w)
            c.sp = 0xF000
            c.traps = {L["shots_move"]: lambda cpu: cpu.pop()}              # (the rest of J5_PK: his shots' way)
            c.call(L["j5i_pk"])
            self.assertEqual(c.sp, 0xF000)
            out.append(w.rd(L["pk_vis"]))
        return out, w.rd(L["pk_f"])

    def drawn(self, vis, f, code=0, x=700, y=500):
        """what the picture's list takes for the spark: m4_spk's object, or map 1's own drawer"""
        g, L, w = self.g, self.L, self.world()
        w.wr(L["pk_vis"], vis), w.wr(L["pk_f"], f), w.wr(L["sk_c"], code), w.ww(L["pk_x"], x), w.ww(L["pk_y"], y)
        c, out = self.cpu(w), []
        c.traps[g["X31_obj_spark"]] = lambda cpu: out.append("as ever")
        c.traps[g["m4_obj"]] = lambda cpu: out.append([cpu.pair("BC"), cpu.pair("HL"), cpu.pair("DE")])
        c.call(g["m4_spk"])
        self.assertEqual(len(out), 1)
        return out[0]

    def test_the_mark_goes_with_the_shot(self):
        told = 0
        for code in range(32):
            for f in (0xC3, 0xCB):                                          # spent on a wall, in somebody (msx/enemies.asm sk_put)
                seen, left = self.ticks(f, code)
                self.assertEqual((seen, left), ([0, 0xA3 if code in self.UP else 0x83], 0), (code, hex(f)))
                told += seen != [0, 0x83]                                   # (test ROM 62's: never)
        self.assertEqual(told, 2 * len(self.UP))

    def test_his_punchs_spark_never_has_it(self):
        for code in range(32):                                              # (whatever his last shot was)
            self.assertEqual(self.ticks(0x80, code, 5), ([0x80, 0x81, 0x82, 0x83, 0], 0), code)

    def test_what_is_drawn(self):
        up = self.g["M4_SPARK"] + 2
        self.assertEqual(self.drawn(0xA3, 0), [up, 699, 499])
        for vis, f in ((0, 0), (0x80, 0x81), (0x83, 0), (0xA3, 0x80), (0xA3, 0xC3), (0xA3, 0xCB)):        # (the last three: pk_x is another star's already)
            self.assertEqual(self.drawn(vis, f), "as ever", (hex(vis), hex(f)))

    def test_its_cell_is_the_other_one_upside_down_at_the_same_place(self):
        d, up = self.c.d, self.g["M4_SPARK"] + 2
        (k, bank, _, ox, oy), = d.rec(d.ent[up])
        (k0, bank0, _, ox0, oy0), = d.rec(d.ent[up - 2])                                                   # the gunmen's own, as is
        (_, _, _, hx, hy), = d.rec(d.ent[self.c.e["V9_EB_BASE"] + 8])                                      # his, as is
        self.assertEqual((ox - 1, oy - 1), (hx, hy))                                                       # (m4_spu's dot to the left and up)
        self.assertEqual((bank, ox, oy), (bank0, ox0, oy0))
        self.assertTrue((d.cell(k) == d.cell(k0)[::-1]).all())
        self.assertFalse((d.cell(k) == d.cell(k0)).all())


if __name__ == "__main__":
    unittest.main()
