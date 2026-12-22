"""hw62r (2026-12-22): three rules of round 5's play that test ROMs 60 and 61 have otherwise than the arcade. All three are in the round's own type bank (FAR44:
msx/far6.asm built with J5B 1); rounds 2 and 4 keep their banks' bytes.

- **His shots on an armoured thing** (obj_step3 $4A40; the table $4B74, in round 5 the slabs $12 and the clamps $13): the first shot of weapons 0 to 2 that meets
  it ends the step ($4B40 tst.b, $4B46 cmpi.b #3, $4B4C bne $4B6C). One a tick is spent on it, the others of a burst fly on; the port spent all three at once.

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
                   lab["gnd_probe"]: lambda c: c.r.__setitem__("A", int(self.solid)), lab["o1_phys"]: lambda c: None}
        self.put("st_map", 3, 1), self.put("st_flags", 1, 1)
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
        for n, v in more.items():
            self.put(n, *(v if isinstance(v, tuple) else (v, 1)))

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


if __name__ == "__main__":
    unittest.main()
