"""hw63s (2026-12-22): who takes his shot in round 5, the man or the slab. The arcade gives its objects their turns by their places in one table of 30, upward
($4776), and a new one has the first free place (obj_spawn $2822); a shot of weapons 0 and 1 is the first one's that it meets (obj_step3 $4A40). The port gives
the slabs ($12) and the clamps ($13) their turn before the crowd, so a slab took the shot from a man whose place is an earlier one, and he lived. Now round 5's
type bank (FAR44: msx/far6.asm built with J5B 1) keeps those places (t5_num), and an armoured thing leaves the shot to a man of an earlier place who will stand in
its way in his turn (t5_ask).

The bank's own code runs in a small Z80 (tests/test_hw62r.py's); the table is held to one written by hand below, over thousands of ticks by dice, the question to
MAME's moments and to its rule by dice. On a bank without it (test ROM 62's) every shot is the slab's: those tests must fail there."""
import random
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tests")]
from test_hw62r import CLAMP, RUNNER, SLAB, Round5  # noqa: E402

MAN, THROWER, GUNMAN, SAW = 0x01, 0x1D, 0x02, 0x09
FIXED = ((0, 423), (1, 871), (9, 1183), (29, 871), (59, 1215), (68, 1383), (79, 1639), (92, 1097))     # (record, MAME's camera x from which it is gone)


class Bank(Round5):
    """the bank with the people's blocks, the slabs' bytes, the explosions' and the bullets' tables, page 0's RAM among them (the crowd's second run)"""

    def __init__(self, old=None):
        super().__init__(old)
        lab = self.lab
        sl = lab["SL_LEN"]
        runs = [(lab["sl_blk"], sl, 2), (lab["XS_B2"], sl, lab["XS_N2"]), (lab["XS_BB"], sl, lab["XS_N2B"]), (lab["XS_B5"], sl, lab["XS_N5"]), (lab["h_on"], 1, 1),
                (lab["LF_RAM"], 1, 5), (lab["EX5"], lab["EX4_L"], lab["EX4_N"]), (lab["eb_tab"], lab["EB_LEN"], lab["EB_N"])]
        self.at = [a + k * step for a, step, n in runs for k in range(n)]                   # where each says whether it is there
        self.made = sum(n for _, _, n in runs[:6])                                          # (up to here: the spawner's)
        self.num = lab["LF_RAM"] + 5
        self.first = len(FIXED)

    def wr(self, a, v):
        if 0x100 <= a & 0xFFFF < 0xC000:
            raise AssertionError(f"a write into the ROM: {a:04X}h at {self.z.pc:04X}h")
        self.b[a & 0xFFFF] = v

    def numbers(self):
        return list(self.b[self.num:self.num + self.first + len(self.at)])

    def clear(self):
        for a in self.at:
            self.b[a] = 0
        self.b[self.num:self.num + 80] = bytes(80)
        self.put("sp_idx", 0, 1), self.put("cam_x", 0, 2)

    def man(self, slot, number, kind=MAN, x=353, y=623, **more):
        """somebody alive in the crowd's place `slot` (1 the second one, 2 on the crowd's runs), with that number"""
        a = self.at[slot]
        self.b[a:a + self.lab["SL_LEN"]] = bytes(self.lab["SL_LEN"])
        for n, v, size in (("en_on", 1, 1), ("en_type", kind, 1), ("en_x", x, 2), ("en_y", y, 2), ("en_frame", 4, 1), ("en_act", 11, 1), ("en_vx", 0, 2),
                           ("en_vy", 0, 2), ("en_air", 0, 1), ("en_dead", 0, 1), ("en_hp", 1, 1)):
            self.put(a + self.lab[n] - self.lab["en_on"], more.pop(n, v), size)
        assert not more, more
        self.b[self.num + self.first + slot] = number

    def shots(self, them):
        """[(weapon, x, y)] or, of weapon 1, [(1, x, y, its direction)]"""
        super().shots([s and s[:3] for s in them])
        for k, s in enumerate(them):
            if s and len(s) > 3:
                self.b[self.lab["shots"] + 8 * k] = 16 + s[3]

    def slab(self, kind, k, number, x, y, them, **more):
        """the slabs' or the clamps' block k in its turn against his shots `them`: who is spent"""
        self.thing(kind, x, y, **more)
        self.put("cur_slot", 4 + k if kind == SLAB else 2 + k, 1)
        self.b[self.num + self.first + self.made - 5 + (k if kind == SLAB else 3 + k)] = number
        self.shots(them)
        self.call("x_ty_hits")
        self.put("cur_slot", 1, 1)
        return [k for k in range(self.n) if k < len(them) and them[k] and k not in self.flying()]


def boxes(way):
    """a shot of weapon 1 by its direction ($CB96's 16 longs): [(dx, dy, half its width, half its height)]"""
    return ([(0, 0, 4, 8)], [(2, -3, 4, 8), (-2, 4, 4, 8)], [(2, 2, 8, 4)], [(2, -3, 4, 4), (-2, 2, 4, 4)])[(0, 1, 1, 1, 2, 3, 3, 3)[way & 7]]


def met(shot, x, y):
    """a man who stands at (x, y), 16 wide and 60 high, meets that shot of weapon 1 (box_hit $7DC2)"""
    return any(abs(shot[1] + dx - x) < 8 + w and abs(shot[2] + dy - (y - 30)) < 30 + h for dx, dy, w, h in boxes(shot[3]))


def weapon_0s_boxes(lab, far):
    """the man asked with weapon 0's boxes whatever the shot, as the step had it first"""
    call = b"\xCD" + lab["m4_sbx"].to_bytes(2, "little")
    a, b = lab["t5_man"] - 0xA000, lab["t5_sum"] - 0xA000
    assert far[a:b].count(call) == 2
    far[a:b] = far[a:b].replace(call, b"\xCD" + lab["th_sboxes"].to_bytes(2, "little"))


def every_shot_his(lab, far):
    """every shot of a burst that meets him left to him, as the step had it first"""
    at = lab["t5b5"] - 0xA000 - 2
    assert far[at:at + 2] == b"\xDD\xE5"                                    # push ix
    far[at:at + 2] = b"\x37\xC9"                                           # scf, ret


def play(there, num, sp, cam):
    """a tick of the table by the arcade's rule: `there` who stands in the port's tables, num their numbers (a list: the fixed ones first), changed in place"""
    low = [1]                                                                   # (in one walk the numbers given only rise)

    def new(k):
        while low[0] in num:
            low[0] += 1
        num[k] = low[0]
    F = len(FIXED)
    for j, (rec, gone) in enumerate(FIXED):
        if num[j] == 0:
            if sp > rec:
                new(j)
        elif num[j] != 255 and cam >= gone - 256:
            num[j] = 255
    made = 26
    for k in range(made):                                                       # the spawner's come before anybody of this tick has left
        if there[k] and not num[F + k]:
            new(F + k)
    low[0] = 1
    for k, t in enumerate(there):
        if not t:
            num[F + k] = 0
        elif not num[F + k]:
            new(F + k)


class TheTable(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = Bank()

    def test_the_rounds_first_tick(self):
        """MAME, every walk: the car 0, the first flight 1, the seven people of the first screen 2 to 8 (here from 1)"""
        r = self.r
        r.clear()
        r.put("sp_idx", 9, 1)
        for k in range(1, 8):
            r.b[r.at[k]] = 1
        r.call("t5_num")
        self.assertEqual(r.numbers()[:8], [1, 2] + [0] * 6)
        self.assertEqual(r.numbers()[8:17], [0] + list(range(3, 10)) + [0])
        r.put("cam_x", 423 - 256)                                               # the car goes; the first slab has its place (h17, tick 337: slots 0, 12, 13)
        r.call("t5_num")
        self.assertEqual(r.numbers()[0], 255)
        for k in (21, 22):
            r.b[r.at[k]] = 1
        r.call("t5_num")
        self.assertEqual([r.numbers()[8 + k] for k in (21, 22)], [1, 10])

    def test_a_place_left_in_this_tick(self):
        """obj_spawn runs before the objects' turns: who comes in the tick in which another leaves does not get his place; a grenade made in the turns may"""
        r = self.r
        r.clear()
        for k in (1, 2, 3):
            r.b[r.at[k]] = 1
        r.call("t5_num")
        r.b[r.at[1]], r.b[r.at[4]], r.b[r.at[26 + 8]] = 0, 1, 64
        r.call("t5_num")
        n = r.numbers()[8:]
        self.assertEqual([n[k] for k in (1, 2, 3, 4, 34)], [0, 2, 3, 4, 1])

    def test_bullets_have_no_place(self):
        r = self.r
        r.clear()
        for k, v in enumerate((1, 2, 3, 63, 64, 71, 81, 98)):
            r.b[r.at[34 + k]] = v
        r.call("t5_num")
        self.assertEqual(r.numbers()[8 + 34:8 + 42], [0, 0, 0, 0, 1, 2, 3, 4])

    def test_by_dice(self):
        """12 rounds of 250 ticks with everybody coming and going: the bank's numbers are the rule's, and nothing else is written"""
        r, dice = self.r, random.Random(63)
        for _ in range(12):
            r.clear()
            want, there, sp, cam = [0] * (len(FIXED) + len(r.at)), [0] * len(r.at), 0, 0
            for tick in range(250):
                for k in range(len(there)):
                    if dice.random() < (0.02 if there[k] else 0.012):
                        there[k] = 0 if there[k] else 1 if k < r.made else dice.randrange(1, 7) if k < r.made + 8 else dice.randrange(64, 99)
                sp, cam = min(117, sp + (dice.random() < 0.3)), cam + dice.randrange(0, 7)
                for a, v in zip(r.at, there):
                    r.b[a] = v
                r.put("sp_idx", sp, 1), r.put("cam_x", cam)
                r.b[0xCE00:0xCF00] = bytes(256)
                before = bytes(r.b)
                for q, v in (("BC", 0x1234), ("DE", 0x5678), ("HL", 0x9ABC)):
                    r.z.setp(q, v)
                r.call("t5_num")
                self.assertEqual([r.z.pair(q) for q in ("BC", "DE", "HL")], [0x1234, 0x5678, 0x9ABC])
                play(there, want, sp, cam)
                self.assertEqual(r.numbers(), want, f"tick {tick}")
                n = r.num + len(want)
                self.assertEqual([a for a in range(65536) if r.b[a] != before[a] and not r.num <= a < n + 2 and not 0xCE00 <= a < 0xCF00], [])


class TheShot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = Bank()

    def setUp(self):
        self.r.clear()

    # MAME's moments, both ways: (walk, the arcade's tick), the shot (weapon, x, y), the slab's kind, block, number, place, the man's number, kind, place before
    # his turn, speed (8.8), frame, and whose the shot is
    MOMENTS = (
        (("h17", 1345), (0, 363, 597), SLAB, 1, 22, (387, 615), 17, MAN, (353, 623), 0x300, 4, "man"),
        (("h39", 2177), (0, 354, 624), SLAB, 0, 9, None, 7, MAN, (359, 623), 0, 7, "man"),
        (("h41", 2689), (1, 379, 568), SLAB, 0, 12, None, 10, MAN, (389, 623), -0x300, 3, "man"),
        (("h30", 805), (0, 623, 876), SLAB, 2, 12, None, 6, MAN, (624, 879), 0x300, 3, "man"),
        (("h34", 790), (0, 638, 873), SLAB, 0, 1, None, 7, MAN, (640, 879), 0x300, 3, "slab"),
        (("h45", 300), (1, 635, 876), SLAB, 0, 1, None, 6, MAN, (636, 879), 0x300, 3, "slab"),
        (("h19", 1716), (0, 325, 625), SLAB, 1, 5, None, 7, MAN, (326, 623), 0, 6, "slab"),
        (("n5n", 2498), (0, 928, 580), CLAMP, 0, 2, None, 6, RUNNER, (925, 623), 0x400, 2, "slab"),
        (("h40", 4774), (0, 928, 580), CLAMP, 0, 1, None, 5, RUNNER, (925, 623), 0x400, 2, "slab"),
    )

    def test_mames_moments(self):
        for walk, shot, kind, k, number, place, mine, who, at, speed, frame, whose in self.MOMENTS:
            with self.subTest(walk):
                r = self.r
                r.clear()
                x, y = place or ((shot[1] + 8, shot[2] + 8) if kind == SLAB else (shot[1], shot[2] + 40))
                r.man(3, mine, who, *at, en_vx=speed, en_frame=frame)
                spent = r.slab(kind, k, number, x, y, [shot], en_frame=2 if kind == CLAMP else 1)
                self.assertEqual(spent, [] if whose == "man" else [0])
                self.assertEqual(("sound", 4) in r.log, whose == "slab")
                self.assertEqual(r.get("r_nshots", 1), 1 if whose == "man" else 0)
                self.assertEqual(r.get("en_hp", 1), 28)

    def one(self, number=5, kind=SLAB, them=((0, 360, 600),), **man):
        """a slab of number 10 at a shot, a man of `number` in its way too"""
        r = self.r
        r.clear()
        if number is not None:
            r.man(man.pop("slot", 4), number, man.pop("who", MAN), man.pop("x", 360), man.pop("y", 623), **man)
        return r.slab(kind, 0, 10, 360, 604 if kind == SLAB else 640, list(them))

    def test_the_place_decides(self):
        self.assertEqual(self.one(9), [])
        self.assertEqual(self.one(11), [0])
        self.assertEqual(self.one(0), [0])                                      # (made in this very tick: no number yet)
        self.assertEqual(self.one(None), [0])
        self.assertEqual(self.one(9, CLAMP, ((0, 360, 600),)), [])
        for slot in (1, 2, 10, 11, 16, 17, 19):                                 # the second place and the ends of the crowd's three runs
            self.assertEqual(self.one(9, slot=slot), [], slot)

    def test_who_is_no_target(self):
        self.assertEqual(self.one(5, en_dead=1), [0])
        self.assertEqual(self.one(5, en_act=0xFE), [0])                         # a $01 at his doorway
        self.assertEqual(self.one(5, en_act=0xFF), [0])
        self.assertEqual(self.one(5, who=RUNNER, en_act=0xFE), [])
        self.assertEqual(self.one(5, who=THROWER), [])
        for who in (GUNMAN, SAW):                                               # (other boxes: as before)
            self.assertEqual(self.one(5, who=who), [0])

    def test_his_place_is_the_one_after_his_turn(self):
        """his box is 16 wide and the shot's across 12: they meet under 14 px"""
        self.assertEqual(self.one(5, them=((0, 360, 600),), x=374), [0])
        self.assertEqual(self.one(5, them=((0, 360, 600),), x=374, en_vx=-0x300), [])
        self.assertEqual(self.one(5, them=((0, 360, 600),), x=371), [])
        self.assertEqual(self.one(5, them=((0, 360, 600),), x=371, en_vx=0x300), [0])
        self.assertEqual(self.one(5, y=600 - 2 + 1), [])
        self.assertEqual(self.one(5, y=600 - 2), [0])                           # over the shot
        self.assertEqual(self.one(5, y=600 - 2, en_air=1, en_vy=0x700), [])     # and falling into it
        self.assertEqual(self.one(5, y=635), [])
        self.assertEqual(self.one(5, y=635, en_frame=5), [])                    # crouched: 34 px high
        self.assertEqual(self.one(5, y=636, en_frame=5), [0])
        self.assertEqual(self.one(5, y=649, en_frame=9), [])                    # frame 9: 48
        self.assertEqual(self.one(5, y=650, en_frame=9), [0])
        self.assertEqual(self.one(5, y=650), [])

    def test_the_other_shots(self):
        """two shots in a tick: the one that is not the man's is the slab's; of three, one is spent on it (hw62r) and the rest fly on"""
        self.assertEqual(self.one(5, them=((0, 360, 600), (0, 340, 600)), x=366), [1])
        self.assertEqual(self.one(5, them=((0, 340, 600), (0, 360, 600)), x=366), [0])
        self.assertEqual(self.one(5, them=((1, 366, 600), (1, 345, 600), (1, 340, 600)), x=368), [1])

    def by_dice(self, r, seed, plays, burst):
        """a man and a slab near one another and one to three shots of weapon 1: how often the bank spends another than the arcade's step would. A man of an
        earlier place has his turn first and takes the first shot that meets him ($4B64: he has one life); the slab takes the first of the others that meets it"""
        dice, wrong, told = random.Random(seed), 0, 0
        for _ in range(plays):
            r.clear()
            mine, x, y = dice.choice((9, 11)), 360 + dice.randrange(-30, 31), 640 + dice.randrange(-40, 41)
            way = dice.randrange(16)
            them = [(1, 360 + dice.randrange(-16, 17), 600 + dice.randrange(-12, 13), way + k & 15) for k in ((0, 1, -1) if burst else (0,))]
            r.thing(SLAB, 360, 604), r.shots(them)
            its = r.meets()
            his = next((k for k, s in enumerate(them) if met(s, x, y)), None) if mine < 10 else None
            want = [k for k, hit in enumerate(its) if hit and k != his][:1]
            r.man(4, mine, x=x, y=y)
            wrong += r.slab(SLAB, 0, 10, 360, 604, them) != want
            told += his is not None and its[his]
        self.assertGreater(told, plays // 8)                                    # (a shot that both meet, often enough)
        return wrong

    def test_weapon_1s_own_boxes(self):
        """they are others than weapon 0's (msx/far6.asm w1_img): 16 directions, places by dice"""
        self.assertEqual(self.by_dice(self.r, 1, 1500, False), 0)
        self.assertGreater(self.by_dice(Bank(weapon_0s_boxes), 1, 1500, False), 10)

    def test_a_burst(self):
        """three shots: the first that meets him is his, another that meets him and the slab is the slab's"""
        self.assertEqual(self.one(5, them=((1, 360, 600, 4), (1, 358, 604, 5), (1, 358, 596, 3))), [1])
        self.assertEqual(self.one(5, them=((1, 330, 600, 4), (1, 358, 604, 5), (1, 358, 596, 3)), x=366), [0])     # (the slab alone)
        self.assertEqual(self.one(5, them=((1, 300, 600, 4), (1, 358, 604, 5), (1, 358, 596, 3)), x=366), [2])
        self.assertEqual(self.one(11, them=((1, 360, 600, 4), (1, 358, 604, 5), (1, 358, 596, 3))), [0])
        self.assertEqual(self.by_dice(self.r, 2, 1500, True), 0)
        self.assertGreater(self.by_dice(Bank(every_shot_his), 2, 1500, True), 100)

    def test_weapons_2_and_3(self):
        """they go through: marked, and the rifle's hurts it, whoever stands there"""
        r = self.r
        self.one(5, them=((3, 360, 600),))
        self.assertEqual((r.get("en_hp", 1), r.marked()), (16, [0]))
        self.one(5, them=((2, 360, 600),))
        self.assertEqual((r.get("en_hp", 1), r.marked()), (28, [0]))

    def test_the_things_own_box_is_kept(self):
        r = self.r
        a = r.lab["bx_b"]
        self.one(5)
        mine = bytes(r.b[a:a + 6])
        self.one(None)
        self.assertEqual(mine, bytes(r.b[a:a + 6]))


if __name__ == "__main__":
    unittest.main()
