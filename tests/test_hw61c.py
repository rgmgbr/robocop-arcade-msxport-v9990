"""hw61 (2026-12-22): RoboCop beside round 5's closing clamps ($13). Their push ($FFB3C8) takes the place of one step of his, and which one it is goes by his
state: in the air it is the jump's own 1.5 px alone, and the steering stays ($18DDE); up to test ROM 60 it took both, so that he shook by 3 and 4 px a tick
with the stick against a clamp, where the arcade's man goes back with it by half a pixel.

The built ROM's own code is played in a small Z80 (tools/v9k/nf0/z80mini.py), tick by tick: his whole task (robocop, with map 3's places in the code that
runs from RAM), what stands between it and the objects (J5_PK), the two clamps' ticks (x_o13). His x is held to the arcade's (MAME, four walks to the first
pair: on the ground, jumping, knocked, still at a hostage's death), and the same scenes with ROM 60's bytes must be refused."""
import collections
import os
import random
import re
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = Path(os.environ.get("BUILD") or ROOT / "build")
sys.path[:0] = [str(ROOT / "tools/v9k/nf0"), str(ROOT / "tools/v9k"), str(ROOT / "tests")]
import rul4  # noqa: E402
import z80mini  # noqa: E402
from test_nf5 import built, places  # noqa: E402

PRE = built()
BANK = 0x2000

# the arcade's x by tick (whole pixels), its state after each tick, from the state before the first one:
#   his x, state, asked state, $FFB236, the push that stands ($FFB3C8);  the clamps' x;  the stick (8 right);  a knock ($FFB3C7) before the first tick
WALK = dict(x=532, st=0, clamps=(483.515625, 570.484375), joy=8, xs="534 536 538 540 542 544 546 548 550 549 551 548 550", states="0" * 13)
JUMP = dict(x=550, st=0, ask=1, f236=0x62, push=-3, clamps=(491.03125, 562.96875), joy=8,
            xs="548 548 547 547 546 546 545 545 543 544 542 543 541 542 540 540 539 539 538 538 536 537 535 536 534 535 533 533 531 531 531 531",
            states="1" * 28 + "0333")
HIT = dict(x=548, st=0, clamps=(488.140625, 565.859375), joy=0, knock=32,
           xs="550 549 551 548 550 546 548 546 545 547 543 545 542 544 542 540 542 539 540 539 537 538 536 538 535 536 534 535 533 534 532 533 529 530 530 530",
           states="4" * 34 + "33")
LEFT = dict(x=547, st=1, push=-1, clamps=(491.609375, 562.390625), joy=0, knock=-32,        # (a push in the knock's first tick; then clear of the pair)
            xs="546 543 541 539 537 535 533 531 529 527 526 524 522 520 519 517 515 516", states="4" * 17 + "0")
STILL = dict(x=549, st=0, clamps=(489.296875, 564.703125), joy=0, ask=2,
             xs="549 548 548 547 546 546 545 545 544 544 543 542 542 541 541 540 540 539 538 538 537 537 536 535 535 534 534 533 533 532 531 531 531 531",
             states="2" * 32 + "33")
SCENES = dict(walk=WALK, jump=JUMP, hit=HIT, left=LEFT, still=STILL)
STOPS = (507, 547)                                                          # where the pair closes ($1D8FE)
SIXTY = [547, 546, 549, 545, 548, 544]                                      # test ROM 60's x in the jump (openMSX, course h04, ticks 1310-1315)


class Memory:
    """64 KiB: page 1 the ROM's fixed code, A000h-BFFFh the bank that mapa was given last, the rest RAM"""

    def __init__(self, rom):
        self.b, self.rom, self.bank = bytearray(0x10000), rom, 0
        self.b[0x4000:0x8000] = rom[:0x4000]

    def rd(self, a):
        a &= 0xFFFF
        return self.rom[self.bank * BANK + a - 0xA000] if 0xA000 <= a < 0xC000 else self.b[a]

    def wr(self, a, v):
        if not 0xA000 <= a & 0xFFFF < 0xC000:
            self.b[a & 0xFFFF] = v


class Round5:
    """RoboCop and the first pair of clamps, by the built code. old: with test ROM 60's bytes put back"""

    def __init__(self, pre, old=False):
        self.rom = bytearray(Path(f"{pre}.rom").read_bytes())
        self.L = L = rul4.labels(f"{pre}.far43.labels")
        self.L17 = rul4.labels(f"{pre}.far17.labels")
        far = self.rom[L["FAR43_BANK"] * BANK:][:BANK]
        rows = places(far, L)
        if old:
            self.sixty(rows)
        self.m = m = Memory(bytes(self.rom))
        for name, a, b in (("J5", "j5_img", "j5_end"), ("J6", "j6_img", "j6_end"), ("T5", "t5_img", "t5_ime")):
            d = far[L[a] - 0xA000:L[b] - 0xA000]
            m.b[L[f"{name}_AT"]:L[f"{name}_AT"] + len(d)] = d
        if old:
            at = L["J5_CP"]
            m.b[at:at + len(self.was)] = self.was
        for at, own, new in rows:
            m.b[at:at + 3] = new
        blob = far[int.from_bytes(far[-2:], "little") - 0xA000:-2]
        for at, piece in rul4.image(blob, bytes(self.rom)).items():
            m.b[at:at + len(piece)] = piece
        ram2 = Path(f"{pre}.ram2.bin").read_bytes()[:0xE000 - L["RAM2_AT"]]      # (the rest of the file lives elsewhere: the variables begin at E000h)
        m.b[L["RAM2_AT"]:L["RAM2_AT"] + len(ram2)] = ram2
        self.z = z = z80mini.Z80(m)
        z.sp = 0xF000
        z.traps[L["mapa"]] = lambda c: setattr(m, "bank", c.r["A"])
        for n in ("sfx", "pk_tick", "shots_move", "fx_far", "pg_ground_w"):     # (what the scene does not need: sounds, his shots, the flat floor)
            z.traps[L[n]] = lambda c: None
        z.traps[L["lift_go_w"]] = lambda c: setattr(c, "zf", 0)                 # (no lift under him)
        z.traps[L["cr_wallj"]] = lambda c: setattr(c, "zf", 0)                  # (no wall beside him: MAME's records of those ticks)
        z.traps[L["pg_air_w"]] = self.floor
        self.moved = lambda a: next(n for x, _, n in rows if x == a)            # (map 3's bytes of a place)
        self.pk = struct.unpack("<H", self.moved(L["tk_pk"])[1:])[0]

    def sixty(self, rows):
        """test ROM 60's: the push put on once his tick was over, in his states 0, 1, 3 and 4, but worked out in 0 and 1 alone, and the grip from these two,
        whatever change of his waits, in a new life's ticks too"""
        L = self.L
        for i, (at, own, new) in enumerate(rows):
            if at in (L["sa_ax"], L["st_knock"]):
                rows[i] = at, own, own
            elif at == L["pga_j"]:
                rows[i] = at, own, b"\xC3" + struct.pack("<H", L["X10_pg_aim_x"] - L["RS5_10"])
        w = lambda n: struct.pack("<H", L.get(n) or self.L17[n])                                                 # noqa: E731
        self.was = (b"\x5F\xAF\x32" + w("CL_P") + b"\x3A" + w("r_state") + b"\xFE\x02\xC8\xFE\x05\xD0\x7B\x6F\x17\x9F\x67\xED\x5B" + w("r_lastx")
                    + b"\x19\x22" + w("rx") + b"\xC9")
        a, n = L["FAR17_BANK"] * BANK + self.L17["x_o13"] - 0xA000, self.L17["x_end17"] - self.L17["x_o13"]
        k = self.rom.index(b"\x3A" + w("r_state") + b"\xFE\x05\x30", a, a + n)                                    # (the push)
        self.rom[k + 4] = 2
        k = self.rom.index(b"\x21" + w("r_f236") + b"\x3A" + w("r_invul"), a, a + n)
        grip = (b"\x21" + w("r_f236") + b"\x3A" + w("r_state") + b"\xFE\x02\xD0\x3E\x01\x32" + w("CL_G") + b"\xAF\x32" + w("ST3_E") + b"\x32" + w("ST3_W")
                + b"\x3E\x03\x32" + w("r_next") + b"\xCB\xF6\xC9")
        self.rom[k:k + len(grip)] = grip

    def floor(self, c):
        """the flat floor of the pair's place, y 624 ($18B1E): falling and at it or past it, he stands on it"""
        if self.get("r_f237", 1) & 2 and self.get("ry") >= 624:
            self.put("ry", 624), self.put("ry_f", 0, 1), self.put("r_next", 0, 1)
            self.put("r_f236", self.get("r_f236", 1) | 0x40, 1)

    def get(self, n, size=2):
        a = self.L.get(n) or self.L17[n]
        return int.from_bytes(self.m.b[a:a + size], "little")

    def put(self, n, v, size=2):
        a = self.L.get(n) or self.L17[n]
        self.m.b[a:a + size] = (int(v) & (1 << 8 * size) - 1).to_bytes(size, "little")

    def block(self, k):
        return self.L17["fo_blk"] + 1 + self.L17["SL_LEN"] * k

    def start(self, x, st, clamps, ask=None, f236=0, push=0, knock=0):
        """he and the pair before a scene's first tick"""
        m = self.m
        for n, v in dict(rx=x, ry=624, cam_x=147).items():
            self.put(n, v)
        for n, v in dict(rx_f=0, ry_f=0, r_state=st, r_dir=2, r_aim=2, r_gun=1, r_gnd=0x82, r_f236=f236, r_f237=0x80, r_energy=30, t_min=1, st_map=3, ms_set=1,
                         cur_slot=0, CL_P=push, CL_G=0).items():
            self.put(n, v, 1)
        if ask is not None:
            self.put("r_next", ask, 1), self.put("r_f236", f236 | 0x40, 1)
        if knock:
            self.put("r_knock", abs(knock), 1), self.put("r_kfrom", x - 10 if knock > 0 else x + 10)
        self.at = at = [round(256 * c) for c in clamps]
        en = self.L17["en_type"]
        for k, var in ((3, 1), (4, 2)):                                         # (the pair's blocks: msx/far17.asm)
            m.b[self.L17["SB_ON"] + k] = 1
            for n, v, size in (("en_type", 0x13, 1), ("en_x", at[k - 3] >> 8, 2), ("en_y", 623, 2), ("en_var", var, 1), ("en_face", var - 1, 1),
                               ("en_svx", STOPS[k - 3], 2), ("en_ph", 0x0B, 1)):                                 # (set up, closing: $1D9C8)
                b = self.block(k) + self.L17[n] - en
                m.b[b:b + size] = v.to_bytes(size, "little")

    def tick(self, joy, new=0):
        """a tick: his task, J5_PK, the two clamps"""
        L, z, m, en = self.L, self.z, self.m, self.L17["en_type"]
        self.put("joy", joy, 1), self.put("joy_new", new, 1)
        z.call(L["robocop"])
        z.call(self.pk)
        for k in (3, 4):
            a, n = self.block(k), self.L17["SL_LEN"] - 1
            m.b[en:en + n] = m.b[a:a + n]
            self.put("cur_slot", k - 1, 1)
            m.bank = L["FAR17_BANK"]
            z.call(self.L17["x_o13"])
            v = self.get("en_vx")
            self.at[k - 3] += v - 65536 if v > 32767 else v                     # (its speed, 1/256 px: msx/enemies.asm's step)
            self.put("en_x", self.at[k - 3] >> 8)
            m.b[a:a + n] = m.b[en:en + n]
        return self.get("rx"), self.get("r_state", 1)

    def play(self, joy, xs, states, **start):
        """[(x, state)] after each tick of a scene"""
        self.start(**start)
        return [self.tick(joy) for _ in xs.split()]


def wrong(got, scene):
    """the ticks where the port's man is not where the arcade's is: [(tick from 1, port, arcade)]"""
    want = [(int(x), int(s)) for x, s in zip(scene["xs"].split(), scene["states"])]
    assert len(want) == len(scene["xs"].split()) == len(scene["states"]) == len(got)
    return [(i + 1, g, w) for i, (g, w) in enumerate(zip(got, want)) if g != w]


class Arcade:
    """his x (1/256 px) by the arcade's rule, which tools/v9k/hw61c/clpush.py holds to MAME's walks; his state is the port's"""

    def __init__(self, x, clamps):
        self.x, self.st, self.at, self.push, self.own, self.slow, self.side = 256 * x, 0, [round(256 * c) for c in clamps], 0, 384, 0, 0

    def tick(self, joy, st, hit, at):
        """joy 4 left, 8 right; st the state of this tick; hit the knock's side when it begins; at the clamps' x after it"""
        way, first = {4: -1, 8: 1}.get(joy, 0), st != self.st
        if st == 0:
            self.x += 256 * (self.push or 2 * way)
        elif st == 1:
            if first:                                                           # ($18C66: the fraction cleared; the jump's own step by his aim)
                self.x &= ~255
            self.x += (256 * self.push if self.push else self.own) + 384 * way
        elif st == 4:
            self.slow, self.side = (0, hit) if first else (self.slow, self.side)
            self.slow += 10
            self.x += (256 * self.push if self.push else 576 * self.side) - self.slow * self.side
        else:
            self.x += 256 * self.push
        self.push = 0
        for k, x in enumerate(self.at):                                         # the pass: his x after his move, a clamp's before its own
            d = (self.x >> 8) - (x >> 8)
            if k == 0 and 0 <= d < 16:
                self.push = 16 - d
            elif k == 1 and -16 < d < 0:
                self.push = -(d + 16)
        self.st, self.at = st, list(at)
        return self.x


def longest(got, x):
    """the longest way that he goes in one tick"""
    xs = [x] + [g[0] for g in got]
    return max(abs(b - a) for a, b in zip(xs, xs[1:]))


@unittest.skipUnless(PRE, "no built V9990 ROM with map 3's rules")
class Clamps(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if "J5_AX" not in rul4.labels(f"{PRE}.far43.labels"):
            raise AssertionError("round 5 without the clamps' push in his moves (test ROM 60's or older)")

    def scene(self, name, old=False):
        r = Round5(PRE, old)
        got = r.play(**SCENES[name])
        return got, wrong(got, SCENES[name]), r

    def test_he_walks_against_them(self):
        self.assertEqual(self.scene("walk")[1], [])

    def test_he_jumps_against_them(self):
        got, bad, r = self.scene("jump")
        self.assertEqual(bad, [])
        self.assertLessEqual(longest(got, 550), 2)
        self.assertEqual((r.get("CL_G", 1), r.get("CL_P", 1)), (1, 0))          # they have him, and no push is left

    def test_hit_between_them(self):
        self.assertEqual(self.scene("hit")[1], [])                              # (to the end, where the pair takes him out of it: $18184)
        self.assertEqual(self.scene("left")[1], [])

    def test_still_between_them(self):
        self.assertEqual(self.scene("still")[1], [])

    def test_the_jumps_own_step_stays(self):
        """the push stands for one tick: $FFB256 is never written, nor the steering"""
        r = Round5(PRE)
        r.play(**dict(JUMP, xs="548 548 547", states="111"))
        self.assertEqual((r.get("r_push"), r.get("r_steer")), (0x180, 0x180))

    def test_any_way_he_moves(self):
        """150 plays by dice: where he stands, the stick in every tick, a jump, a knock to either side or a hostage's death at some tick, till the pair has him"""
        seen = collections.Counter()
        r = Round5(PRE)
        for n in range(150):
            dice = random.Random(n)
            c = dice.randrange(50, 100)                                         # (ticks since they began to close; they need 117)
            pair = 440 + c * 0.578125, 614 - c * 0.578125
            x, what, when = dice.randrange(int(pair[0]) + 6, int(pair[1]) - 6), dice.choice(("jump", "jump", 1, -1, 1, -1, "still")), dice.randrange(1, 25)
            r.start(x=x, st=0, clamps=pair)
            a, joy = Arcade(x, pair), 0
            for t in range(70):
                joy = dice.choice((joy, joy, joy, 0, 4, 8))
                if t == when and what == "jump":
                    r.put("r_next", 1, 1), r.put("r_f236", 0x62, 1)
                    own = 384 if r.get("r_dir", 1) in (2, 6) else 0             # (from a walk; none from a standing man)
                    a.own = -own if r.get("r_aim", 1) >= 4 else own
                elif t == when and what == "still":
                    r.put("r_next", 2, 1), r.put("r_f236", 0x40, 1)
                elif t == when:
                    r.put("r_knock", 32, 1), r.put("r_kfrom", r.get("rx") - 10 * what)
                _, st = r.tick(joy)
                want = a.tick(joy, st, what, r.at)
                self.assertEqual((n, t, st, 256 * r.get("rx") + r.get("rx_f", 1)), (n, t, st, want))
                seen[st, bool(a.push)] += 1
                if st == 3:
                    break
        self.assertTrue(all(seen[st, True] > 200 for st in (0, 1, 2, 4)) and seen[3, False] > 100, seen)     # (enough pushed ticks of each)

    def test_a_change_that_waits_goes_first(self):
        """$18184 asks for nothing while a change of his state waits ($FFB236 bit 6). Where the pair closes in the very tick in which he lands, he stands for a
        tick before they have him; where he leaves the ground in it, they have him 5 px up (MAME: two walks by dice, ticks 869-872 and 1727-1732)"""
        def shut(k):                                                            # (this clamp had closed before)
            r.m.b[r.block(k) + r.L17["en_ph"] - r.L17["en_type"]] = 0x0F

        def lands(c):
            if r.get("ry") >= 624:
                r.put("rx", r.get("r_lastx"))                                   # ($18B48: a side probe in the street puts his x back)
            r.floor(c)
        he = lambda: (r.get("rx"), r.get("ry"), r.get("r_state", 1), r.get("CL_G", 1))                                 # noqa: E731
        r = Round5(PRE)
        r.start(x=532, st=1, push=-1, f236=0, clamps=(507.21875, 547.359375))
        shut(4)
        for n, v, size in (("rx_f", 0x80, 1), ("ry", 621, 2), ("r_f237", 0x82, 1), ("r_v254", 0x0A8C, 2), ("r_push", 0x180, 2), ("r_steer", 0x180, 2), ("r_aim", 1, 1)):
            r.put(n, v, size)
        r.z.traps[r.L["pg_air_w"]] = lands
        got = []
        for joy in (9, 9, 1, 0):
            r.tick(joy)
            got.append(he())
        self.assertEqual(got, [(532, 624, 1, 0), (531, 624, 0, 1), (531, 624, 3, 1), (531, 624, 3, 1)])
        r = Round5(PRE)
        r.start(x=520, st=0, push=1, clamps=(506.0625, 547.9375))
        r.put("rx_f", 0x18, 1), r.put("r_aim", 6, 1)
        got = []
        for joy, new in ((6, 0), (4, 0), (36, 32), (36, 0), (36, 0), (0, 0)):
            r.tick(joy, new)
            got.append(he())
        self.assertEqual(got, [(521, 624, 0, 0), (522, 624, 0, 0), (520, 624, 0, 0), (521, 618, 1, 1), (523, 618, 3, 1), (523, 618, 3, 1)])

    def test_he_dies_while_they_close(self):
        """his death asked in the closing tick stays asked, and the pair that closes on a dying man has him all the same: his new life begins in their grip, and
        they let him go at once (MAME: his energy 0 in the closing tick, and 8 ticks before it)"""
        for left in (1, 9):                                                     # (his energy goes so many ticks before they are closed)
            r = Round5(PRE)
            r.z.traps[r.L["st_dying"]] = lambda c: None
            r.start(x=532, st=0, clamps=(507.796875 - 0.578125 * (left + 1), 547.359375 + 0.578125 * (left - 1)))
            r.tick(0)
            r.put("r_energy", 0, 1)
            got = [r.tick(0)[1] for _ in range(left + 7)]
            self.assertEqual((left, got), (left, [0] + [6] * (left + 6)))
            self.assertEqual((r.get("CL_G", 1), r.get("CL_P", 1), r.get("ST3_E", 1)), (1, 0, 0))
            r.put("r_state", 0, 1), r.put("r_f236", 0, 1), r.put("r_f237", 0, 1), r.put("r_energy", 40, 1)              # (msx/cold_far.asm sd_life)
            r.z.traps[r.L["robocop"]] = lambda c: None                          # (his task was over with it: the clamps' ticks alone)
            self.assertEqual(r.tick(0)[1], 3)
            self.assertEqual((r.get("CL_G", 1), r.get("ST3_E", 1), r.get("r_next", 1), r.get("r_f236", 1) & 0x40), (2, 1, 0, 0x40))

    def test_a_new_life_is_let_go(self):
        """in a new life's 128 ticks without losses ($FFB54F) $9412 lets him go in the very tick in which the pair closes, and both break in the next: he walks
        on (MAME: a walk by dice with a continue, ticks 1785-1788). The arcade's objects take a turn more in the first of them, then stand for 34 (his gun's
        draw, which the port leaves out): the port's last 33 hold him, as a death a tick earlier does there (in openMSX as in MAME: q1c let go, q2c held)"""
        for left, states in ((35, [0, 0, 0, 0]), (34, [0, 0, 3, 3])):
            r, broken = Round5(PRE), []
            r.z.traps[r.L["fx_keep"]] = lambda c: (broken.append(r.get("en_var", 1)), r.put("en_dead", 1, 1))           # (en_damage, 64 of its 28)
            r.start(x=521, st=0, push=1, clamps=(506.640625, 547.359375))
            r.m.b[r.block(4) + r.L17["en_ph"] - r.L17["en_type"]] = 0x0F
            r.put("r_invul", left, 1)
            got = [r.tick(joy) + (len(broken),) for joy in (42, 8, 8, 8)]
            self.assertEqual([g[1] for g in got], states)
            if left == 35:                                                      # (both, one after the other, in the tick after the closing one)
                self.assertEqual([(x, n) for x, _, n in got[:3]], [(522, 0), (524, 0), (526, 2)])
                self.assertEqual((broken, r.get("CL_G", 1), r.get("ST3_E", 1)), ([1, 2], 0, 0))
            else:
                self.assertEqual((broken, r.get("CL_G", 1)), ([], 1))

    def test_none_waits_for_a_new_life(self):
        """dying ($17E80) he is not moved, and no push is left over for the first tick of the new life"""
        r = Round5(PRE)
        r.z.traps[r.L["st_dying"]] = lambda c: None
        got = r.play(**dict(WALK, x=549, st=6, clamps=(489.296875, 564.703125), xs="549 " * 20, states="6" * 20))
        self.assertEqual({g for g in got}, {(549, 6)})
        self.assertEqual(r.get("CL_P", 1), 0)

    def test_sixtys_is_refused(self):
        got, bad, _ = self.scene("jump", old=True)
        self.assertEqual([x for x, _ in got[:6]], SIXTY)                        # (as it was seen: this play is the ROM's)
        self.assertGreater(len(bad), 20)
        self.assertEqual(longest(got, 550), 4)
        self.assertGreater(len(self.scene("hit", old=True)[1]), 20)
        self.assertGreater(len(self.scene("still", old=True)[1]), 20)
        self.assertEqual(self.scene("walk", old=True)[1], [])                   # (on the ground it was right)

    def test_the_other_rounds_run_none_of_it(self):
        """the places are map 3's alone: the ROM's own bytes there are the plain calls"""
        r = Round5(PRE)
        L, code = r.L, r.rom[:0x4000]
        for at, own in ((L["sa_ax"], b"\xCD" + struct.pack("<H", L["cr_airx"])), (L["st_knock"], b"\x21" + struct.pack("<H", L["kb_tick"])),
                        (L["pga_j"], b"\xC3" + struct.pack("<H", L["pg_aim"]))):
            self.assertEqual(bytes(code[at - 0x4000:at - 0x3FFD]), own)
        src = (ROOT / "msx/far17.asm").read_text()
        self.assertTrue(re.search(r"if V9K\s+cp 5.*?else.*?cp 2\s+endif\s+jr nc,o13e", src, re.S))


if __name__ == "__main__":
    unittest.main()
