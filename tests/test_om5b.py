"""Step om5b (2026-12-23): round 7's boss on the V9990 (msx/v9k/v9boss7.asm, FAR46). Every check here is also given a wrong input, and must refuse it.

- the bytes of his rules that the drawing reads are msx/boss5.asm's;
- his bank keeps out of the room of the sound $29 (AC00h-B7FFh), and the doors that it goes through stand where it takes them: FAR45's loop over the men (M7_ONE),
  FAR49's third entry (the robots);
- the scenery's objects come and go at the same camera's places in the ROM (b7_evs) and in the model's own rule (tools/v9k/om2/r7pix.py Slots);
- played in the small machine (tools/v9k/sim): his whole fight, his death and what comes after it, dot by dot the model's; who stands behind him; the arcade's slots in the ROM are the
  model's in every picture until he is made; his energy gone with the robots about him, whose bombs nobody sees while the shots wait; his flash with RoboCop's last life, GAME OVER and a
  game after it."""
import importlib.util
import re
import shutil
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools/v9k/sim"), str(ROOT / "tools/v9k/om2")]
from test_eq1w import labels, newest  # noqa: E402

PRE = newest()
if PRE and not (Path(PRE + ".far46.labels").exists() and "b7_slt" in Path(PRE + ".far46.labels").read_text()):
    PRE = None                                                              # (a build from before the boss's pictures)
V9 = ROOT / "msx" / "v9k"
DRAW, RULES = V9 / "v9boss7.asm", ROOT / "msx" / "boss5.asm"


def value(text, name):
    """the number behind an equ, comments off"""
    m = re.search(rf"^{name}:\s+equ\s+([^;\n]+)", text, re.M)
    return m[1].replace(" ", "") if m else None


def unlike(draw, rules):
    return [n for n in ("B5O", "b5_x", "b5_f", "b5_face", "b5_fl", "b5_die", "B5_Y") if value(draw, n) is None or value(draw, n) != value(rules, n)]


def in_the_sounds_room(end):
    """whether code that begins at A000h and ends before END lies in AC00h-B7FFh (past it, a ds leads over it)"""
    return 0xAC00 < end <= 0xB800


class Source(unittest.TestCase):
    def test_the_rules_bytes(self):
        a, b = DRAW.read_text(), RULES.read_text()
        self.assertEqual(unlike(a, b), [])
        self.assertEqual(unlike(a.replace("B5O+59", "B5O+58"), b), ["b5_die"])
        self.assertEqual(unlike(a, b.replace("B5O+19 ", "B5O+20 ", 1)), ["b5_fl"])


@unittest.skipUnless(PRE, "no build with round 7's boss")
class Doors(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = Path(PRE + ".rom").read_bytes()
        cls.lab = {n: labels(f"{PRE}.far{n}.labels") for n in (45, 46, 49)}

    def test_the_bank_leaves_the_sound_its_room(self):
        end = self.lab[46]["b7_x"]
        self.assertGreater(end, 0xA400)
        self.assertFalse(in_the_sounds_room(end), hex(end))
        self.assertEqual([in_the_sounds_room(k) for k in (0xAC00, 0xAC01, 0xB800, 0xB801)], [False, True, True, False])
        self.assertRegex(DRAW.read_text(), r"if \(\$ > 0AC00h\) & \(\$ <= 0B800h\)\n\s+error")               # (the assembler's own word on it)

    def wrong_doors(self, rom):
        a, b, c = (self.lab[n] for n in (45, 46, 49))
        out = []
        if a["m4o3"] != b["M7_ONE"]:
            out.append("M7_ONE")
        at = c["FAR49_BANK"] * 8192 + b["r7_rob49"] - 0xA000
        if rom[at:at + 3] != bytes((0xC3, c["m7_rob"] & 255, c["m7_rob"] >> 8)):
            out.append("m7_rob")
        return out

    def test_the_doors(self):
        self.assertEqual(self.wrong_doors(self.rom), [])
        bad = bytearray(self.rom)
        bad[self.lab[49]["FAR49_BANK"] * 8192 + self.lab[46]["r7_rob49"] - 0xA000 + 1] ^= 1
        self.assertEqual(self.wrong_doors(bad), ["m7_rob"])
        keep, self.lab[46] = self.lab[46], dict(self.lab[46], M7_ONE=self.lab[46]["M7_ONE"] + 3)
        try:
            self.assertEqual(self.wrong_doors(self.rom), ["M7_ONE"])
        finally:
            self.lab[46] = keep

    def events(self, rom):
        """b7_evs: {the object's number: [the camera's places at which it comes and goes]}, and whether the list is in their order"""
        at, out, last, order = self.lab[46]["FAR46_BANK"] * 8192 + self.lab[46]["b7_evs"] - 0xA000, {}, -1, True
        while True:
            x, bit = int.from_bytes(rom[at:at + 2], "little"), rom[at + 2]
            if x == 0xFFFF:
                return out, order
            order, last = order and x > last, x
            out.setdefault(bit.bit_length() - 1, []).append(x)
            at += 3

    @unittest.skipUnless(importlib.util.find_spec("numpy"), "no numpy (the shared venv's python has it)")
    def test_the_scenerys_objects(self):
        from r7pix import Slots
        want = {i: [a] + ([b] if b < 9999 else []) for i, (_, a, b) in enumerate(Slots.SCENE)}
        self.assertEqual(self.events(self.rom), (want, True))
        bad = bytearray(self.rom)
        bad[self.lab[46]["FAR46_BANK"] * 8192 + self.lab[46]["b7_evs"] - 0xA000 + 3] ^= 1
        self.assertNotEqual(self.events(bad), (want, True))


@unittest.skipUnless(PRE, "no build with round 7's boss")
@unittest.skipUnless(shutil.which("cc") or shutil.which("gcc") or shutil.which("clang"), "no C compiler")
@unittest.skipUnless(importlib.util.find_spec("numpy"), "no numpy (the shared venv's python has it)")
class Fight(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import r7odd
        import r7pix
        cls.X, cls.O = r7pix, r7odd

    def play(self, moment=None, patch=None, hook=None, phase=2, few=10 ** 6, step=1, **k):
        """the clear course; PHASE: looked at from the picture on in which the round has come so far (msx/boss5.asm ED_PH: 0 the walk, 1 his place, 2 he is made); FEW pictures; every STEP-th"""
        c = self.X.Check(PRE)
        if patch:
            patch(c.build)
        if hook:
            hook(c)
        look, seen = c.look, [0]

        def by_phase(p, frames):
            if p.b(c.L["ED_PH"]) >= phase and seen[0] < few * step:
                seen[0] += 1
                if seen[0] % step == 0:
                    look(p, frames)
        c.look = by_phase
        c.course("clear", pilot=self.O.pilot(moment) if moment else None, **k)
        self.assertGreater(len(c.res), 0)
        return c

    def wrong(self, c):
        return sorted({q[1] for q in c.res if q[3]}), dict(c.err)

    def test_his_fight(self):
        """from his making to the window's closing; somebody stands behind him, somebody in front"""
        behind = {}

        def hook(c):
            f = c.behind

            def see(objs):
                b = f(objs)
                behind[sum(b)] = behind.get(sum(b), 0) + 1
                return b
            c.behind = see
        c = self.play(noise=21, after=14.0, hook=hook)
        self.assertEqual(self.wrong(c), ([], {}))
        self.assertEqual(c.lg.notes, "")
        for what in ("the boss", "the boss green", "lob", "lob's flash", "cannon", "cannon's flash", "STAGE CLEAR"):
            self.assertGreater(c.seen[what], 0, what)
        self.assertGreater(c.seen["the boss"], 500)
        self.assertGreater(max(behind), 0)
        self.assertGreater(len(c.nwin), 40)                                 # (the round's window closes over a place without him)

    def test_faults_in_the_list(self):
        """a picture of him that the model has otherwise: all in front of him, no flash, a dot aside, another of his pictures"""
        def front(c):
            c.behind = lambda objs: [False] * len(objs)

        def boss(change):
            def hook(c):
                f = c.boss

                def other(p):
                    b = f(p)
                    return change(b) if b else b
                c.boss = other
            return hook
        for name, hook in (("in front", front), ("the flash", boss(lambda b: b[:4] + [1 - b[4]])), ("a dot aside", boss(lambda b: [b[0] + 1] + b[1:])), ("the picture", boss(lambda b: b[:3] + [b[3] % 8 + 1, b[4]]))):
            with self.subTest(name):
                bad, err = self.wrong(self.play(hook=hook, few=8, step=15))
                self.assertTrue(bad or err, name)

    def test_faults_in_the_rom(self):
        """the ROM's bytes changed: the scenery's crate comes too late (the arcade's slots), the lob's picture changes with every tick, a bomb is drawn while the shots wait"""
        lab, l9 = labels(PRE + ".far46.labels"), labels(PRE + ".far49.labels")

        def crate(b):
            at = lab["FAR46_BANK"] * 8192 + lab["b7_evs"] - 0xA000 + 6
            self.assertEqual(int.from_bytes(bytes(b.buf[at:at + 2]), "little"), 656)
            b.buf[at:at + 2] = (720).to_bytes(2, "little")

        def lob(b):
            at = lab["FAR46_BANK"] * 8192 + lab["b7l2"] - 0xA000 + 3
            self.assertEqual(bytes(b.buf[at:at + 2]), b"\x3c\x0f")
            b.buf[at + 1:at + 2] = b"\0"

        def bomb(b):
            at = l9["FAR49_BANK"] * 8192 + l9["m7_bmb"] - 0xA000 + 3
            self.assertEqual(bytes(b.buf[at:at + 3]), b"\xe6\x03\x20")
            b.buf[at + 1:at + 2] = b"\0"
        self.assertIn("the arcade's slots", self.play(phase=0, few=900, patch=crate).err)
        self.assertTrue(self.wrong(self.play(patch=lob))[0])
        self.assertTrue(self.wrong(self.play("kill_walk", phase=3, after=8.0, patch=bomb))[0])

    def test_his_end_among_the_robots(self):
        """his energy gone with a robot alive: what it throws while RoboCop puts his gun away nobody sees until it flies"""
        c = self.play("kill_walk", after=8.0, noise=22, opl=1)
        self.assertEqual(self.wrong(c), ([], {}))
        self.assertGreater(c.seen["bomb unseen"], 0)
        self.assertGreater(c.seen["bomb"], 0)

    def test_the_last_life_in_his_flash(self):
        for c in self.O.play(PRE, "over_green", noise=23):
            self.assertEqual(self.wrong(c), ([], {}))
            self.assertEqual(c.lg.notes, "")
            self.assertGreater(c.seen["the boss green"], 0)


if __name__ == "__main__":
    unittest.main()
