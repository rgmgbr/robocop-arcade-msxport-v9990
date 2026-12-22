"""hw62r (2026-12-22): three rules of round 5's play that test ROMs 60 and 61 have otherwise than the arcade. All three are in the round's own type bank (FAR44:
msx/far6.asm built with J5B 1); rounds 2 and 4 keep their banks' bytes.

- **His shots on an armoured thing** (obj_step3 $4A40; the table $4B74, in round 5 the slabs $12 and the clamps $13): the first shot of weapons 0 to 2 that meets
  it ends the step ($4B40 tst.b, $4B46 cmpi.b #3, $4B4C bne $4B6C). One a tick is spent on it, the others of a burst fly on; the port spent all three at once.
- **The margin before the wall** (obj_after $76AE): a thing's new x is held against its margin first ($76EE-$7712, by type at $78EA) and it is gone past it
  ($773A); only then comes the wall's probe ($7762), which gives the old x back. The port asked the wall first: a chainsaw man who came down against one with
  his new x out of the margin and his old one in it stayed, and came back.
- **A touch as he blinks** (obj_step5 $560E): in a new life's ticks without losses ($FFB54F) a toucher with a knock-back ($585A 0 or more) leaves before it
  and before its bounce ($57C0, $57C6 bne $57FC); one without ($585A below 0) bounces as ever ($57BC). The port's hostage and her taker hopped off him.

The bank's own code runs in a small Z80 (tools/v9k/nf0/z80mini.py) beside the fixed code; what it is held to is the arcade's rule written by hand, over MAME's
moments and thousands by dice. Each rule is played with test ROM 61's bytes put back too, and must then be told."""
import random
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools/v9k/nf0")]
import z80mini  # noqa: E402
from test_eq1w import labels, newest  # noqa: E402

PRE = newest()
REC = 28                                                                    # msx/far6.asm TR_LEN
SLAB, CLAMP, TAKER, HOSTAGE, SAW, SNIPER, RUNNER = 0x12, 0x13, 0x03, 0x04, 0x09, 0x0F, 0x2B
WEAPON = {0: 2, 1: 17, 2: 10, 3: 49}                                        # a shot's code by weapon (msx/far6.asm th_wpn)


def word(v):
    return (v & 0xFFFF).to_bytes(2, "little")


class Round5:
    """the fixed code and round 5's type bank as the build has them, RAM from C000h on. old: a routine that puts test ROM 61's bytes back"""

    def __init__(self, old=None):
        self.lab = lab = labels(PRE + ".far44.labels")
        far = bytearray(Path(PRE + ".far44.bin").read_bytes())
        if old:
            old(lab, far)
        code = Path(PRE + ".code.bin").read_bytes()
        self.b = b = bytearray(65536)
        b[0x4000:0x4000 + len(code)] = code
        b[0xA000:0xA000 + len(far)] = far
        self.z = z = z80mini.Z80(self)
        z.sp = self.sp = 0xCF00
        self.log, self.solid = [], False
        z.traps = {lab["en_sfx"]: lambda c: self.log.append(("sound", c.r["A"])), lab["sk_put"]: lambda c: None, lab["pk_set"]: lambda c: None,
                   lab["robo_loss"]: lambda c: self.log.append(("his loss", c.r["A"])), lab["en_damage"]: self.damage,
                   lab["gnd_probe"]: self.probe, lab["o1_phys"]: lambda c: None}
        self.put("st_map", 3, 1), self.put("st_flags", 1, 1), self.put("st_xbank", 1, 1)
        self.call("x_ty_init")

    def rd(self, a):
        return self.b[a & 0xFFFF]

    def wr(self, a, v):
        if not 0xC000 <= a & 0xFFFF:
            raise AssertionError(f"a write into the ROM: {a:04X}h at {self.z.pc:04X}h")
        self.b[a & 0xFFFF] = v

    def put(self, n, v, size=2):
        a = self.lab[n] if isinstance(n, str) else n
        self.b[a:a + size] = (v & (1 << 8 * size) - 1).to_bytes(size, "little")

    def get(self, n, size=2, signed=False):
        a = self.lab[n] if isinstance(n, str) else n
        return int.from_bytes(self.b[a:a + size], "little", signed=signed)

    def call(self, n):
        """the routine, which must leave the stack as it was"""
        self.z.n = 0
        self.z.call(self.lab[n], limit=200_000)
        if self.z.sp != self.sp:
            raise AssertionError(f"{n}: the stack is off by {self.z.sp - self.sp}")

    def probe(self, c):
        """gnd_probe at (HL, DE): what the test says stands there"""
        self.log.append(("probe", c.pair("HL"), c.pair("DE")))
        c.r["A"] = int(self.solid)

    def damage(self, c):
        """en_damage: its energy less A; at 0 it dies"""
        self.log.append(("damage", c.r["A"]))
        hp = max(0, self.get("en_hp", 1) - c.r["A"])
        self.put("en_hp", hp, 1)
        if not hp:
            self.put("en_dead", 1, 1)

    def thing(self, kind, x=614, y=624, **more):
        """the working slot: one of `kind`, alive, a target"""
        self.log.clear()
        for n, v, size in (("en_type", kind, 1), ("en_x", x, 2), ("en_y", y, 2), ("en_xf", 0, 1), ("en_yf", 0, 1), ("en_on", 1, 1), ("en_dead", 0, 1),
                           ("en_frame", 2 if kind == CLAMP else 1, 1), ("en_face", 0, 1), ("en_burst", 0x0B, 1), ("en_hp", 28, 1), ("en_hitp", 0, 1),
                           ("en_close", 0, 1), ("en_cool", 0, 1), ("en_bounce", 0, 2), ("en_act", 2, 1), ("en_ph", 0, 1), ("en_scr", 0, 1), ("en_air", 0, 1),
                           ("en_nshot", 0, 1), ("en_land", 0, 1), ("en_vx", 0, 2), ("en_vy", 0, 2), ("cur_slot", 1, 1),
                           ("rx", 2000, 2), ("ry", y, 2), ("r_state", 0, 1), ("r_seq", 0, 1), ("r_aim", 0, 1), ("r_dir", 0, 1), ("r_f236", 0, 1), ("r_knock", 0, 1),
                           ("r_kfrom", 0, 2), ("r_invul", 0, 1)):
            self.put(n, more.pop(n, v), size)
        for n, (v, size) in more.items():
            self.put(n, v, size)

    def shots(self, them):
        """[(weapon, x, y)] or None (a free slot): his shots; none has marked anything yet"""
        self.n = self.lab["NSHOTS"]
        for k in range(self.n):
            a, s = self.lab["shots"] + 8 * k, them[k] if k < len(them) else None
            self.b[a:a + 8] = b"\xFF" + bytes(7) if s is None else bytes((WEAPON[s[0]], 0)) + word(s[1]) + b"\0" + word(s[2]) + b"\0"
            self.put(self.lab["sh_hit"] + k, 0, 1)
        self.put("r_nshots", sum(s is not None and s[0] < 2 for s in them), 1)

    def flying(self):
        return [k for k in range(self.n) if self.get(self.lab["shots"] + 8 * k, 1) != 0xFF]

    def marked(self):
        return [k for k in range(self.n) if self.get(self.lab["sh_hit"] + k, 1)]

    def meets(self):
        """[a shot's box meets the thing's], asked of the bank's own box test shot by shot"""
        lab, z = self.lab, self.z
        z.setp("HL", lab["ty_idx"] + self.get("en_type", 1))
        z.r["A"] = self.get("en_type", 1)
        self.call("tr_of")
        z.iy = z.pair("HL")
        self.call("th_hl")
        at = z.pair("HL")
        assert self.rd(at) == 1                                             # (one box: whichever comes first is the list's first shot)
        z.setp("HL", at + 1)
        self.call("th_box")
        out = []
        for k in range(self.n):
            z.ix = lab["shots"] + 8 * k
            if k not in self.flying():
                out.append(False)
                continue
            self.call("m3_sbx")
            out.append(not z.zf)
        return out


def step3(kind, energy, shots):
    """$4A40 over his shots [(weapon, it meets the thing)]: (the spent, those that went on through it, the damages)"""
    spent, through, loss = [], [], []
    for k, (weapon, meets) in enumerate(shots):
        if not meets:
            continue
        (spent if weapon < 2 else through).append(k)                        # $4AFE, $4AEC
        if kind in (SLAB, CLAMP) and weapon != 3:                           # $4B40, $4B4C: the end of the step
            break
        loss.append((1, 1, 4, 12)[weapon])                                  # $4B70
        if sum(loss) >= energy:                                             # $4B64
            break
    return spent, through, loss


def all_at_once(lab, far):
    """test ROM 61's `ret c` in th_hit, which goes back into th_scan's loop"""
    at = lab["tsh3"] - 0xA000 - 7
    assert far[at:at + 7] == b"\xFE\x03\x30\x03\xE1\xC1\xC9", far[at:at + 7].hex()
    far[at + 2:at + 7] = b"\xD8" + bytes(4)


@unittest.skipUnless(PRE, "no build with its label files")
class Armour(unittest.TestCase):
    """his shots on the slabs and the clamps"""

    def burst(self, kind, ticks, old=None, weapon=1):
        """a burst of three whose shots stay in the thing's box: what each tick leaves in the air, and its sounds"""
        r, out = Round5(old), []
        r.thing(kind)
        y = 624 - (40 if kind == CLAMP else 8)
        r.shots([(weapon, 614, y)] * 3)
        self.assertEqual(r.meets(), [True] * 3)
        for _ in range(ticks):
            r.log.clear()
            r.call("x_ty_hits")
            out.append((r.flying(), r.get("r_nshots", 1), list(r.log)))
        self.assertEqual((r.get("en_hp", 1), r.get("en_dead", 1)), (28, 0))
        return out

    def test_one_a_tick(self):
        """MAME, walk h41, ticks 4374 to 4376: the first of three ends in the clamp, the two others fly on past it"""
        s = [("sound", 4)]                                                  # ($1D)
        for kind in (CLAMP, SLAB):
            for weapon in (0, 1):
                self.assertEqual(self.burst(kind, 4, weapon=weapon), [([1, 2], 2, s), ([2], 1, s), ([], 0, s), ([], 0, [])])

    def test_the_old_way_is_told(self):
        for kind in (CLAMP, SLAB):
            self.assertEqual(self.burst(kind, 2, all_at_once), [([], 0, [("sound", 4)] * 3), ([], 0, [])])

    def test_what_hits_beside_it(self):
        """a shot past it is no end: the next one is looked at, and is the one that is spent"""
        r = Round5()
        r.thing(CLAMP)
        r.shots([(1, 700, 580), (1, 614, 580), (1, 614, 584)])
        r.call("x_ty_hits")
        self.assertEqual((r.flying(), r.log), ([0, 2], [("sound", 4)]))

    def test_the_rifle_and_weapon_2(self):
        """the rifle's shots do not end it: each takes 12; weapon 2's goes on through it and ends the step, no sound and no damage"""
        r = Round5()
        r.thing(CLAMP)
        r.shots([(3, 614, 580), (3, 614, 584)])
        r.call("x_ty_hits")
        self.assertEqual((r.flying(), r.marked(), r.log), ([0, 1], [0, 1], [("damage", 12)] * 2))
        r.thing(CLAMP)
        r.shots([(2, 614, 580), (2, 614, 584)])
        r.call("x_ty_hits")
        self.assertEqual((r.flying(), r.marked(), r.log), ([0, 1], [0], []))

    def test_his_fist_and_its_touch_come_after(self):
        """$47EA, $47F0: obj_step4 and obj_step5 run in the tick in which obj_step3 ended early"""
        r = Round5()
        r.thing(CLAMP, rx=595, ry=624, r_aim=2, r_f236=2)
        r.shots([(1, 614, 580)] * 3)
        r.call("x_ty_hits")
        self.assertEqual((r.flying(), r.log), ([1, 2], [("sound", 4), ("sound", 3), ("damage", 4)]))
        r.thing(CLAMP, rx=610, ry=624)
        r.shots([(1, 614, 580)] * 3)
        r.call("x_ty_hits")
        self.assertEqual((r.flying(), r.log), ([1, 2], [("sound", 4), ("his loss", 8)]))
        self.assertEqual((r.get("r_knock", 1), r.get("r_kfrom"), r.get("en_cool", 1)), (32, 614, 24))

    def by_dice(self, r, plays, seed):
        """[(kind, the shots, the port, the arcade)] where they part, and how often a step was ended early with a shot left for it"""
        dice, bad, early = random.Random(seed), [], 0
        for _ in range(plays):
            kind, hp = dice.choice((CLAMP, SLAB, CLAMP, SLAB, SNIPER, RUNNER, TAKER)), dice.choice((1, 2, 8, 28))
            r.thing(kind, en_hp=hp, en_face=dice.randrange(2))
            them = [dice.choice((None, (dice.choice((0, 1, 1, 1, 2, 3)), 614 + dice.randrange(-24, 25), 624 - dice.randrange(-4, 60)))) for _ in range(3)]
            r.shots(them)
            meets = r.meets()
            r.log.clear()
            spent, through, loss = step3(kind, hp, [(s[0] if s else 0, m) for s, m in zip(them, meets)])
            r.call("x_ty_hits")
            left = [k for k, s in enumerate(them) if s and k not in spent]
            want = left, through, len(spent), loss, sum(s is not None and s[0] < 2 for s in them) - len(spent)
            got = r.flying(), r.marked(), sum(e == ("sound", 4) for e in r.log), [a for n, a in r.log if n == "damage"], r.get("r_nshots", 1)
            early += kind in (CLAMP, SLAB) and sum(meets) > len(spent) + len(through)
            if got != want:
                bad.append((kind, them, got, want))
        return bad, early

    def test_by_dice(self):
        """4,000 ticks: three shots of any weapon about any of round 5's things of one box"""
        bad, early = self.by_dice(Round5(), 4000, 62)
        self.assertEqual(bad, [])
        self.assertGreater(early, 200)
        bad, early = self.by_dice(Round5(all_at_once), 1000, 62)
        self.assertGreater(len(bad), 40)
        self.assertEqual({b[0] for b in bad} - {CLAMP, SLAB}, set())

    def test_the_closed_rounds(self):
        """the banks of rounds 1 and 2 (FAR6) and round 4 (FAR40) go back into the loop as they did"""
        for n in (6, 40):
            at = labels(PRE + f".far{n}.labels")["tsh3"] - 0xA000
            self.assertEqual(Path(PRE + f".far{n}.bin").read_bytes()[at - 3:at], b"\xFE\x03\xD8", n)


MARGIN = {TAKER: (128, 64), SAW: (128, 128), SNIPER: (128, 128), RUNNER: (128, 128)}    # $78EA: across, up and down


def after(kind, x, vx, y, vy, left, top, solid, rising=False, dying=False, leap=False):
    """$76AE over (x, y) and the speeds, 8.8 each: None (gone) or (the x it keeps, +$2D), and the wall's probe's x (None: not asked). The view's corner is
    (left, top)"""
    (mx, my), new = MARGIN[kind], x + vx
    if not left - mx < new >> 8 <= left + 256 + mx or not top - my < y >> 8 <= top + 256 + my:      # $76EE-$7738
        return None, None
    if not vx or dying or leap:
        return (new, 0), None
    at = (new >> 8) + (10 if vx > 0 else -10)                               # $7762, $7A5C
    if not solid:
        return (new, 0), at
    return ((new & ~255 | x & 255 if rising else x), 1), at                 # ($7800: rising, the whole part is written all the same)


def wall_first(lab, far):
    """test ROM 61's order in x_ty_move: the wall's probe, then the margin with the x that it gave back"""
    w = lambda n: word(lab[n])
    ask = b"\xED\x5B" + w("cam_x") + b"\xB7\xED\x52\x11\xFF\xFE\x19\xFD\x5E\x18\xFD\x56\x19\xCD" + w("tm_win")
    wall = b"\xFD\xCB\x01\x66\xC4" + w("tm_wall") + b"\x22" + w("en_x")
    head = b"\xE5\xC5\xD5" + ask + b"\xD1\xC1\xE1\x38\x05\x22" + w("en_x") + b"\x18"
    at = bytes(far).index(head)
    size = len(head) + 1 + len(wall)
    assert far[at + len(head) + 1:at + size] == wall
    to = lab["tm_gone"] - 0xA000
    put = wall + ask + b"\x30"
    put += bytes([to - (at + len(put) + 1)])
    far[at:at + size] = put + bytes(size - len(put))


@unittest.skipUnless(PRE, "no build with its label files")
class Margin(unittest.TestCase):
    """obj_after: gone by its new x, whatever stands before it"""

    def move(self, r, kind, x, vx, y, vy, left, top, solid, rising=False, dying=False, leap=False):
        """one x_ty_move: (None or (its x 16.8, its wall flag)), the x of the wall's probe"""
        r.thing(kind, x=x >> 8, y=y >> 8, en_xf=x & 255, en_yf=y & 255, en_vx=vx, en_vy=vy, en_air=int(bool(vy)), en_dead=int(dying), en_scr=int(leap),
                cam_x=(left - 256, 2), cam_y=(top, 2))
        r.solid = solid
        r.call("x_ty_move")
        asked = [e[1] for e in r.log if e[0] == "probe"]
        self.assertLessEqual(len(asked), 1)
        if not r.get("en_on", 1):
            return None, asked[0] if asked else None
        flag = r.get("en_land", 1) >> 1 & 1 if kind == RUNNER else r.get("en_nshot", 1)
        return (r.get("en_x") << 8 | r.get("en_xf", 1), flag), asked[0] if asked else None

    LANDING = dict(kind=SAW, x=387 << 8 | 0x30, vx=-0x570, y=987 << 8, vy=0x700, left=509, top=752, solid=True)

    def test_the_landing(self):
        """MAME, walk h38, tick 229 to 230: a chainsaw man comes down at x 387 with 5.4375 px a tick to the left, a wall before him, the view's left at 509: his
        new x is 381, 128 px out, and he is gone; test ROM 61 kept him at 387"""
        self.assertEqual(self.move(Round5(), **self.LANDING), (None, None))
        self.assertEqual(self.move(Round5(wall_first), **self.LANDING), ((387 << 8 | 0x30, 1), 371))

    def test_the_slot_keeps_the_new_x(self):
        """$76D4 writes the new place before it is asked for: the slot of one that has gone holds it, wall or none, as test ROM 61's did without a wall"""
        for old in (None, wall_first):
            r = Round5(old)
            for kind in MARGIN:
                for solid in (False, True)[:1 if old else 2]:
                    self.assertEqual(self.move(r, **{**self.LANDING, "kind": kind, "solid": solid})[0], None)
                    self.assertEqual((r.get("en_x"), r.get("en_xf", 1)), (381, 0x30 - 0x70 & 255), (hex(kind), solid))

    def test_a_pixel_further_in(self):
        """in the margin still: the wall gives his old x back, its fraction too, and his action ends"""
        self.assertEqual(self.move(Round5(), **{**self.LANDING, "x": 388 << 8 | 0x30}), ((388 << 8 | 0x30, 1), 372))

    def test_the_edges(self):
        """each walker at both sides of the view, a wall before it and none: the last x that stays, the first that goes"""
        r = Round5()
        for kind in MARGIN:
            for solid in (False, True):
                for left in (300, 509, 1200):
                    for edge, step in ((left - 128 + 1, -1), (left + 256 + 128, 1)):
                        for speed in (0x100, 0x180, 0x400, 0x570):
                            whole = speed >> 8
                            at = edge - step * whole << 8
                            inside = self.move(r, kind, at + (0x80 if step < 0 else 0), step * (speed & 0xFF00), 900 << 8, 0, left, 752, solid)
                            self.assertIsNotNone(inside[0], (hex(kind), solid, left, step, speed))
                            self.assertEqual(inside[0][1], int(solid))
                            gone = self.move(r, kind, at + (step << 8) + (0x80 if step < 0 else 0), step * (speed & 0xFF00), 900 << 8, 0, left, 752, solid)
                            self.assertEqual(gone, (None, None), (hex(kind), solid, left, step, speed))

    def by_dice(self, r, plays, seed):
        dice, bad, gone = random.Random(seed), [], 0
        for _ in range(plays):
            kind, left, top = dice.choice(list(MARGIN)), dice.randrange(280, 1600), dice.randrange(300, 1200)
            leap = kind == SAW and dice.random() < .2
            vy = dice.choice((0, 0, 0x700, 0x480, 0x100) + ((-0x200, -0x500) if kind != RUNNER else ()))
            y = (top + dice.choice((-130, -129, -128, -127, -65, -64, -63, 60, 128, 200, 319, 320, 321, 383, 384, 385))) << 8
            if leap:
                vy = dice.choice((-0x400, 0x400))
            what = dict(kind=kind, x=(dice.choice((left - 128, left + 384)) << 8) + dice.randrange(-0xA00, 0xA01), y=y, vy=vy, left=left, top=top,
                        vx=dice.choice((0, 0x100, -0x100, 0x180, -0x180, 0x300, -0x300, 0x400, -0x400, 0x570, -0x570)), solid=dice.random() < .6,
                        rising=vy < 0, dying=dice.random() < .15, leap=leap)
            if leap and not what["vx"]:
                what["vx"] = 0x300
            want = after(**{**what, "y": y + (vy if leap else 0)})          # (his leap's own y: the arcade's new y too)
            got = self.move(r, **what)
            if want[0] is None:                                             # (gone by its y after the ground's probes: the port's order there)
                got = got[0], None
                gone += 1
            if got != want:
                bad.append((what, got, want))
        return bad, gone

    def test_by_dice(self):
        """6,000 moves about the margin's edges, the walkers of round 5, walls, falls, leaps and deaths"""
        bad, gone = self.by_dice(Round5(), 6000, 62)
        self.assertEqual(bad[:3], [])
        self.assertGreater(gone, 1500)
        bad, _ = self.by_dice(Round5(wall_first), 2000, 62)
        self.assertGreater(len(bad), 60)
        for what, got, want in bad:                                         # (and nothing but this: a wall, and one of the two x past the margin)
            self.assertTrue(what["solid"] and (got[0] is None) != (want[0] is None), what)

    def test_the_closed_rounds(self):
        for n in (6, 40):
            lab, far = labels(PRE + f".far{n}.labels"), Path(PRE + f".far{n}.bin").read_bytes()
            old = b"\xFD\xCB\x01\x66\xC4" + word(lab["tm_wall"]) + b"\x22" + word(lab["en_x"]) + b"\xED\x5B" + word(lab["cam_x"])
            self.assertEqual(far.count(old), 1, n)


# type: its $585A, its knock-back ($596E), its bounce ($58B6, 8.8)
TOUCH = {TAKER: (0, 8, 0x800), HOSTAGE: (0, 8, 0x400), SAW: (-1, 0, 0), SNIPER: (-1, 0, 0xC00), RUNNER: (-1, 0, 0xC00), SLAB: (10, 32, 0), CLAMP: (10, 32, 0)}
LOSS = {TAKER: [3], HOSTAGE: [1, 3], SAW: [8], SNIPER: [3], RUNNER: [3], SLAB: [10], CLAMP: [8]}     # his loss at its touch ($599C; and what her hurt costs)


def step5(kind, blinks, side):
    """$57BC-$57FC: (his knock-back, the bounce) of a touch; side 1: the toucher right of him or on him, -1: left"""
    sign, knock, bounce = TOUCH[kind]
    if sign < 0:                                                            # $57BC
        return 0, side * bounce
    if blinks:                                                              # $57C0, $57C6
        return 0, 0
    return knock, side * bounce if sign == 0 else 0                         # $57F0, $57F8


def hops(lab, far):
    """test ROM 61: his blinking not asked for"""
    old = b"\x47\x3A" + word(lab["r_invul"]) + b"\xB7\xC0\x78"
    at = bytes(far).index(old)
    assert lab["tht_a"] - 0xA000 < at < lab["tht2"] - 0xA000
    far[at + 5] = 0


@unittest.skipUnless(PRE, "no build with its label files")
class Touch(unittest.TestCase):
    """obj_step5 in a new life's ticks without losses. MAME, walk h04 played again with $FFB54F held at $60 from tick 3370: the taker's touch at 3378 leaves his
    +$32 and $FFB3C7 at 0; without it 8.0 and -8"""

    def touch(self, r, kind, blinks, dx):
        """a touch at rx + dx: (his knock-back, the bounce)"""
        r.thing(kind, rx=614 - dx, ry=624, r_invul=blinks)
        r.call("x_ty_hits")
        losses = [a for n, a in r.log if n == "his loss"]                   # ($57A0, before $57BC: asked for as ever)
        self.assertEqual((losses, r.get("en_cool", 1)), (LOSS[kind], 24), (hex(kind), blinks, dx))
        knock = r.get("r_knock", 1)
        self.assertEqual(r.get("r_kfrom"), 614 if knock else 0)
        return knock, r.get("en_bounce", signed=True)

    def test_every_toucher(self):
        plays = [(kind, blinks, dx) for kind in TOUCH for blinks in (0, 1, 33, 127, 128) for dx in (-5, 0, 1, 5)]
        want = {p: step5(p[0], p[1], -1 if p[2] < 0 else 1) for p in plays}
        r = Round5()
        for p in plays:
            self.assertEqual(self.touch(r, *p), want[p], p)
        r = Round5(hops)
        for p in plays:
            self.assertEqual(self.touch(r, *p) != want[p], bool(p[1]) and TOUCH[p[0]][0] >= 0, p)

    def test_the_first_toucher_still_decides(self):
        """a knock-back from the tick's first toucher stays ($57E8), and hers does not hide her bounce"""
        r = Round5()
        r.thing(HOSTAGE, rx=610, ry=624, r_knock=32, r_kfrom=500)
        r.call("x_ty_hits")
        self.assertEqual((r.get("r_knock", 1), r.get("r_kfrom"), r.get("en_bounce", signed=True)), (32, 500, 0x400))

    def test_the_closed_rounds(self):
        for n in (6, 40):
            lab, far = labels(PRE + f".far{n}.labels"), Path(PRE + f".far{n}.bin").read_bytes()
            self.assertNotIn(b"\x3A" + word(lab["r_invul"]), far[lab["tht_a"] - 0xA000:lab["tht3"] - 0xA000], n)


if __name__ == "__main__":
    unittest.main()
