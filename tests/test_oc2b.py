"""Step oc2b (2026-12-23): round 8, OMNI's own building (the code's map 6), drawn from its own data. Every check here is also given a wrong input, and must refuse it.

- the head's type table: every man that a hit turns green is one whose cells the renderer remaps;
- the pieces that are laid over the renderer's copy for this round (FAR50's list, FAR53's two) meet nowhere;
- the places of the turrets (msx/v9k/v9pic8.asm m8_fit) and of the beams and the spikes (m8_grp) are the rules' (tools/mkrom.py's ff_tab.inc);
- the bottom band has three lines to spare in every stretch (tools/v9k/oc2b/r8band.py), and an entry of bank 3 changes on no line that the big robots' feet show;
- the blank's work is over ten lines before the next picture (tools/v9k/oc2b/r8blank.py), the names' budget is what holds it;
- past 16 sprites a line a dome robot's fire gives way, and the robot stays whole; a turret's green is over after two ticks however far apart the pictures are;
- played in the small machine (tools/v9k/sim) by tools/v9k/oc2b/r8pix.py: the ROM's picture is the model's in every dot, over the climb to the round's end with STAGE CLEAR, up and
  down through the big robots' layer, over a death with its windows, whose every dot is the picture's or black; each kind of the round's own objects is missed when it is left out; a row of
  the ring, a beam, the bit that puts a man behind a beam, the windows' pen: each one's fault is told."""
import importlib.util
import json
import re
import shutil
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools/v9k/sim"), str(ROOT / "tools/v9k/oc2b")]
from test_eq1w import labels, newest  # noqa: E402
from test_om2b import meet, not_green, pieces  # noqa: E402

PRE = newest()
if PRE and "m8_grp" not in (Path(PRE + ".far53.labels").read_text() if Path(PRE + ".far53.labels").exists() else ""):
    PRE = None                                                              # (a build from before round 8's pictures)
R8 = ROOT / "build/v9k/r8"
CC = shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")
NUMPY = importlib.util.find_spec("numpy")


def bank(n):
    """(FARn's labels, its 8 KB)"""
    lab = labels(f"{PRE}.far{n}.labels")
    return lab, Path(PRE + ".rom").read_bytes()[lab[f"FAR{n}_BANK"] * 8192:][:8192]


class Walk(unittest.TestCase):
    """the walk from the V9990's interrupt (tools/v9k/hv1/v9rules.py, rule 17) goes through this round's blank, and through what is laid at its second hook"""
    def test_the_rules_follow_the_blank(self):
        sys.path[:0] = [str(ROOT / "tools/v9k/hv1")]
        import v9rules
        texts, reached = list(v9rules.sources(ROOT)), set()
        self.assertEqual(v9rules.interrupt(texts, reached), [])
        self.assertLessEqual({"h8_vbl", "h8_snd", "h8_vi"}, reached)         # (h8_rob is the end of h8_vbl)
        pic = next(t for r, t in texts if r.endswith("/v9pic8.asm"))

        def told(name, line):
            """a bank mapped behind the label NAME"""
            self.assertEqual(pic.count(f"\n{name}:"), 1)
            wrong = pic.replace(f"\n{name}:", f"\n{name}: ld (09000h),a\n       ", 1)
            return [b for b in v9rules.interrupt([(r, wrong if r.endswith("/v9pic8.asm") else t) for r, t in texts]) if "maps a bank" in b and line in b]
        for name, way in (("h8_vbl", "H4_VBL: h8_vbl"), ("h8n1", "h8_vbl > h8_snd"), ("h8f1", "h8_vbl > h8_snd"), ("h8_vi", "m4_vi > M8_VI")):
            self.assertTrue(told(name, way), name)
        laid = [(r, t + "\n        dw H8_ROB, 3\n        jp x8_rob\nx8_rob: ld (09000h),a\n        ret\n" if r.endswith("/v9pic8.asm") else t) for r, t in texts]
        self.assertTrue([b for b in v9rules.interrupt(laid) if "H8_ROB: x8_rob" in b])


@unittest.skipUnless(PRE and (R8 / "v9h.bin").exists(), "no build with round 8's pictures")
class Flash(unittest.TestCase):
    MEN = (0x0F, 0x1D, 0x2B)                                                # who is drawn through the table on this map and lives through a hit: $01 dies of it unseen (en_damage leaves him out),
    #                                                                         a $02 is a dead man from the first tick on, never green in any of oc1's runs

    def test_every_man_who_is_hit(self):
        at = int(re.search(r"^V9_ETYPE:\s*equ\s*(\d+)", (R8 / "v9k.inc").read_text(), re.M)[1])
        table = Path(PRE + ".rom").read_bytes()[labels(PRE + ".far53.labels")["V9H8_BANK"] * 8192 + at:][:256]
        self.assertEqual(not_green(table, self.MEN), [])
        for t in self.MEN:
            self.assertEqual(not_green(table[:4 * t + 3] + bytes((table[4 * t + 3] & 0xDF,)) + table[4 * t + 4:], self.MEN), [t])


@unittest.skipUnless(PRE, "no build with round 8's pictures")
class Pieces(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        (a, x), (b, y) = bank(50), bank(53)
        cls.over, cls.mach, cls.pic = pieces(x, a["r4_ovl"] - 0xA000), pieces(y, b["m7_ovl"] - 0xA000), pieces(y, b["m8_ovl"] - 0xA000)

    def test_they_meet_nowhere(self):
        for rows in (self.over, self.mach, self.pic):
            self.assertGreaterEqual(len(rows), 2)
            self.assertEqual(meet(rows), [])
        self.assertEqual(meet([q for q in self.over + self.mach + self.pic if q[1] > 3]), [])               # (M2JT's and the hooks' jumps, three bytes each, lie over others' on purpose)

    def test_a_longer_one_is_told(self):
        for rows in (self.over, [q for q in self.over + self.mach + self.pic if q[1] > 3]):
            rows = sorted(rows)
            i = min(range(len(rows) - 1), key=lambda k: rows[k + 1][0] - rows[k][0] - rows[k][1])
            self.assertTrue(meet(rows[:i] + [(rows[i][0], rows[i + 1][0] - rows[i][0] + 1)] + rows[i + 1:]))


# --- the fixed fighters' places
def places(text):
    """ff_tab.inc's record of map 6: [(type, x, y)]"""
    v = [int(k) for k in re.findall(r"\d+", re.sub(r"\b(?:db|dw)\b", " ", re.search(r"ff_m6:(.*?)\nff_m7:", text, re.S)[1]))]
    return [(v[1 + 9 * i], v[3 + 9 * i], v[4 + 9 * i]) for i in range(v[0])]


def fits(rows, fit, groups):
    """what is wrong between the rules' records and the drawing's two tables: FIT (x, y) by record, 0 for a beam or a spike; GROUPS (first record, rows, bytes from one to the next,
    first name's address, first camera, last camera)"""
    out = [i for i, (t, x, y) in enumerate(rows) if fit[i] != ((x, y) if t == 0x1F else (0, 0))]
    grid = {i for i, q in enumerate(rows) if q[0] in (0x17, 0x18)}
    for first, n, step, at, lo, hi in groups:
        for k in range(3):
            t, x, y = rows[first + k]
            high, up = (14, 111) if t == 0x18 else (10, 79)
            want = 0xC000 + 128 * ((y - up) // 8 & 63) + 2 * ((x - 7 - 256) // 8 & 63)
            if t not in (0x17, 0x18) or n != 128 + high or (x - 7) % 8 or (y - up) % 8 or at + step * k != want or lo > y - up - 212 - 36 or hi < min(y + 1 - 36, 1009):
                out.append(f"record {first + k} in the grid")
            grid.discard(first + k)
    return out + [f"record {i} in no group" for i in sorted(grid)]


@unittest.skipUnless(PRE and (ROOT / "build/rom/ff_tab.inc").exists(), "no build with round 8's pictures")
class Fixed(unittest.TestCase):
    def test_the_drawing_has_the_rules_places(self):
        lab, raw = bank(53)
        w = lambda at: int.from_bytes(raw[at - 0xA000:at - 0xA000 + 2], "little")                            # noqa: E731
        rows = places((ROOT / "build/rom/ff_tab.inc").read_text())
        fit = [(w(lab["m8_fit"] + 4 * i), w(lab["m8_fit"] + 4 * i + 2)) for i in range(46)]
        groups = []
        for k in range(4):
            a = lab["m8_grp"] + lab["M8_GRL"] * k
            groups.append((raw[a - 0xA000 + 4], raw[a - 0xA000 + 5], raw[a - 0xA000 + 6], w(a + 8), w(a), w(a + 2)))
        self.assertEqual(len(rows), 46)
        self.assertEqual(fits(rows, fit, groups), [])
        t, x, y = rows[23]
        self.assertEqual(fits(rows[:23] + [(t, x + 1, y)] + rows[24:], fit, groups), [23])
        t, x, y = rows[20]
        self.assertEqual(fits(rows[:20] + [(t, x + 8, y)] + rows[21:], fit, groups), ["record 20 in the grid"])
        self.assertEqual(fits(rows[:45] + [(0x17, *rows[45][1:])], fit, groups), [45, "record 45 in no group"])
        self.assertEqual(len(fits(rows, fit, groups[:1] + [groups[1][:4] + (900, 2000)] + groups[2:])), 3)


# --- the bottom band
@unittest.skipUnless(PRE and (R8 / "r8low.json").exists() and CC and NUMPY, "no build with round 8's pictures, no C compiler or no numpy")
class Band(unittest.TestCase):
    FEET = {1: 188, 2: 187, 3: 188, 4: 167, 5: 187, 6: 188, 7: 187, 8: 188, 9: 186, 10: 187, 11: 187, 12: 186, 13: 188, 14: 188, 15: 188}
    # (the last line on which the big robots' feet show each entry of bank 3, over every tick of oc1's runs: python3 tools/v9k/oc3/oc3_hud.py)

    def test_lines_to_spare(self):
        import tempfile

        import r8band
        self.assertEqual({k: v >= 3 for k, v in r8band.spare().items()}, {"F": True, "G": True, "Fred": True})
        js = json.loads((R8 / "r8low.json").read_text())
        w = js["G"]["writes"]
        self.assertEqual([q for k, q in enumerate(w) if q[0] == 3 and 184 + k <= self.FEET[q[1]]], [])
        self.assertTrue([q for k, q in enumerate(w) if q[0] == 3 and 183 + k <= self.FEET[q[1]]])           # (a line earlier the feet would show it: the band can begin no sooner)
        with tempfile.TemporaryDirectory() as t:                                                             # (oc3's first order: the letters' grey written too, two lines for the last pink)
            js["G"]["writes"] = w[:10] + [[3, 1, [11, 11, 11]]] + w[10:]
            (Path(t) / "r8low.json").write_text(json.dumps(js))
            self.assertEqual(r8band.spare(t)["G"], 2)

    def test_how_late_it_comes(self):
        import r8band
        out, m = r8band.bands(PRE, "die_boss", opl=1, drift=0.61)
        self.assertGreater(sum(out["G"].values()), 300)
        self.assertGreater(sum(out["F"].values()), 3000)
        self.assertLessEqual(max(max(n) for n in out.values()), 3)
        self.assertGreater(sum(k * n for q in out.values() for k, n in q.items()), 0)                        # (it does come late sometimes: the measure sees it)


@unittest.skipUnless(PRE and CC and NUMPY, "no build with round 8's pictures, no C compiler or no numpy")
class Blank(unittest.TestCase):
    def last(self, patch=None):
        import r8blank
        out, _ = r8blank.ends(PRE, "lifts", opl=1, drift=0.37, patch=patch)
        self.assertGreater(len(out), 12)
        return max(v if v >= 200 else v + 262 for n in out.values() for v in n)

    def test_the_names_fit_the_blank(self):
        last = self.last()
        self.assertLessEqual(last, 251)

        def slow(b):                                                         # (a wrong input: the names by the slow way, a name's two bytes apart: M8_SEND's test for a beam's row fails)
            lab = labels(PRE + ".far53.labels")
            at = b.rom.index(bytes((0x79, 0xFE, 4, 0x28)), lab["FAR53_BANK"] * 8192)
            b.buf[at + 2] = 0xFF
        self.assertGreater(self.last(slow), last + 1)                       # (three lines later)


# --- the picture
@unittest.skipUnless(PRE and (R8 / "v9h.bin").exists() and CC and NUMPY, "no build with round 8's pictures, no C compiler or no numpy")
class Picture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import r8pix
        cls.X = r8pix

    def course(self, mode, spoil=None, patch=None, **k):
        c = self.X.Check(PRE)
        c.spoil = spoil
        if patch:
            patch(c.build)
        return c.course(mode, **k)

    def wrong(self, c):
        return [q[1] for q in c.res if q[3]], dict(c.err)

    OWN = ("turret", "turret green", "shell", "shell's spark", "robot", "robot green", "robot's fire", "bomb", "bomb's burst", "bar", "bar green", "cage", "$0F", "$1D", "$2B",
           "fireball", "fireball's flash", "solid", "explosion", "grenade")

    def test_a_whole_round(self):
        c = self.course("clear", step=5, noise=11, opl=1, after=20.0)
        self.assertEqual(self.wrong(c), ([], {}))
        self.assertGreater(len(c.res), 600)
        self.assertEqual(c.lg.m.peek("st_map"), 7)                          # (looked at to its very end: STAGE CLEAR, the closing, up to round 9's coming)
        cams = [q[2][1] for q in c.res]
        self.assertEqual((min(cams), max(cams)), (256, 1008))                # (from the hall to the top floor)
        self.assertGreater(min(c.arn["the walk's layer"], c.arn["the robots' layer"]), 100)
        for what in ("RoboCop", "weapon 0", "laser", "spike", "$01", "$02", "$0F", "$1D", "$2B", "turret", "robot", "bar", "cage", "bomb", "shell", "STAGE CLEAR"):
            self.assertGreater(c.seen[what], 0, what)
        self.assertEqual(c.lg.notes, "")

    def test_up_and_down_through_the_robots_layer(self):
        c = self.course("back", step=3, noise=5, opl=0)
        self.assertEqual(self.wrong(c), ([], {}))
        self.assertGreater(min(c.arn["the walk's layer"], c.arn["the robots' layer"]), 400)

        def stays(b):                                                        # (a wrong input: layer A's bank does not turn with its owner)
            lab = labels(PRE + ".far53.labels")
            at = b.rom.index(bytes((0x06, 3)), lab["FAR53_BANK"] * 8192 + lab["m8_vw"] - 0xA000)
            b.buf[at + 1] = 1

        def colours(b):                                                      # (nor bank 3's colours)
            lab = labels(PRE + ".far53.labels")
            at = lab["FAR53_BANK"] * 8192 + lab["n8_b3robots"] - 0xA000
            b.buf[at] = b.rom[at] ^ 1
        for name, f in (("layer A's bank", stays), ("bank 3", colours)):
            with self.subTest(name):
                self.assertIn(name, self.course("die_boss", patch=f, a=2100, step=20).err)

    def test_a_dome_robot_under_the_weapons_icon(self):
        """on the HUD's top lines one of his greys is the icon's blue until MID gives it back: N8_ROBTOP. No run of MAME's has one there, the walks by chance do"""
        for noise in (21, 5, 31):
            c = self.course("loose1", a=2400, noise=noise)
            self.assertEqual(self.wrong(c), ([], {}))
            if c.seen["robot in the HUD's lines"] > 20:
                break
        self.assertGreater(c.seen["robot in the HUD's lines"], 20)

        def itself(b):                                                       # (a wrong input: he keeps his own record there)
            lab = labels(PRE + ".far53.labels")
            at = lab["FAR53_BANK"] * 8192 + lab["m8rt1"] - 0xA000 - 5
            assert b.rom[at:at + 3] == bytes((0x38, 3, 0x21)), "m8_rtop's jump"
            b.buf[at + 1] = 0
        self.assertGreater(len(self.wrong(self.course("loose1", a=2400, noise=noise, patch=itself))[0]), 10)

    def test_a_fire_gives_way_before_a_robot_does(self):
        """five robots on RoboCop's floor are all the sprites that a line can show with him and a cage: past 16 it is their fires that go behind everybody (msx/v9k/v9pic8.asm m8_frt)"""
        c = self.course("loose4", a=1500, b=2200, noise=45)
        self.assertEqual(self.wrong(c), ([], {}))
        self.assertGreater(c.seen["the robots' fire gives way"], 20)
        self.assertGreater(c.lost["robot's fire"], 5)
        self.assertEqual({w: n for w, n in c.lost.items() if w in ("robot", "RoboCop", "the crowd", "turret", "cage")}, {})

        def stays(b):                                                        # (a wrong input: they keep their places in front of the robots)
            lab = labels(PRE + ".far53.labels")
            b.buf[lab["FAR53_BANK"] * 8192 + lab["m8_frt"] - 0xA000] = 0xC9
        self.assertGreater(len(self.wrong(self.course("loose4", a=1500, b=2200, noise=45, patch=stays))[0]), 5)

    def test_a_hit_turret_is_green_for_two_ticks(self):
        """however far apart the pictures are: on a slowed machine they come four ticks apart, which a count of two bits took for none (it is the table that is compared: at that speed the
        blank's own work is late)"""
        import collections

        def course(patch=None):
            c = self.X.Check(PRE)
            poke = c.poke
            if patch:
                patch(c.build)

            def hit(m, n):
                m.L.m_set(m.m, 12, 100 if n > 20 else 0)
                for k in range(6):
                    a = c.L["FF_S"] + 5 * k + 4
                    if n % 30 == 0 and m.peek(a) > 1:
                        m.poke(a, m.peek(a) - 1)
                return poke(m, n)
            c.poke = hit
            return c.course("quiet", b=600, noise=3)
        c = course()
        at = [q[1] for q in c.res]
        self.assertGreater(collections.Counter(j - i for i, j in zip(at, at[1:]))[4], 60)
        self.assertGreater(c.seen["turret green"], 5)
        self.assertEqual(dict(c.err), {})

        def two_bits(b):                                                     # (a wrong input: green while the ticks since are 0 or 1 modulo 4)
            lab = labels(PRE + ".far53.labels")
            at = b.rom.index(bytes((0xFE, 2, 0x30)), lab["FAR53_BANK"] * 8192 + lab["m8t4"] - 0xA000)
            self.assertLess(at, lab["FAR53_BANK"] * 8192 + lab["m8t5"] - 0xA000)
            b.buf[at], b.buf[at + 2] = 0xE6, 0x20
        self.assertGreater(course(two_bits).err["the table"], 5)

    def test_the_first_picture_has_all_its_spikes(self):
        """whatever the power-on left in the byte that counts the last picture's sprites (sat_n, which the set-up copies from the renderer's own page): there has been no such picture"""
        import ctypes
        from machine import Machine
        lab = labels(PRE + ".far53.labels")

        def first(v, patch=None):
            c = self.X.Check(PRE)
            if patch:
                patch(c.build)
            m = Machine(c.build, 0, noise=3)
            m.run(until=8.0)
            ctypes.cast(m.L.m_ptr(m.m, 9), ctypes.POINTER(ctypes.c_uint8))[8 * 16384 + lab["sat_n"]] = v        # (segment 8: msx/v9k/v9ram4.inc R4_RSEG)
            got = []
            c.look = lambda p, frames: got.append(bytes(p.e(c.S["m8_gf"], 12)))
            c.course("idle", b=3, machine=m, idle=1)
            return got[:2]
        for v in (0, 125, 200, 255):
            with self.subTest(v):
                a, b = first(v)
                self.assertEqual(a, b)
                self.assertGreater(sum(map(bool, a)), 2)

        def kept(b):                                                         # (a wrong input: the byte is taken as it is: msx/v9k/v9pic8.asm m8_pic)
            at = b.rom.index(bytes((0x3A, lab["sat_n"] & 255, lab["sat_n"] >> 8, 0x20, 1)), lab["FAR53_BANK"] * 8192 + lab["m8_pic"] - 0xA000)
            self.assertLess(at, lab["FAR53_BANK"] * 8192 + lab["m8pc1"] - 0xA000)
            b.buf[at + 3] = 0x18
        a, b = first(200, kept)
        self.assertNotEqual(a, b)

    def test_each_of_the_rounds_own_objects_is_missed(self):
        """one of each kind left out of the model's list, in a picture of its own: the ROM has drawn it, and the check says so"""
        left, at = set(self.OWN), {}
        for mode, noise in (("quiet", 13), ("clear", 4)):
            c = self.X.Check(PRE)
            look = c.look

            def without(p, frames, c=c, look=look):
                if not left:
                    return
                out = c.objects(p)
                for what in sorted(left):
                    base = what.removesuffix(" green")
                    if what[0] == "$":                       # (a man: his type's numbers in the head's table)
                        first, n = c.ety[int(what[1:], 16)][:2]
                        q = next((e for e in out if not isinstance(e[0], str) and first <= e[0] < first + n and c.shows(p, e)), None)
                    else:
                        q = next((out[i] for i, w in c.said.items() if w == base and (base == what or out[i][3] & 1) and c.shows(p, out[i])), None)
                    if q:
                        c.spoil = lambda objs, grid, q=q: objs.remove(q if q in objs else next(o for o in objs if o[1:] == q[1:]))       # (a turret on the HUD's lines has another number)
                        look(p, frames)
                        c.spoil = None
                        left.discard(what)
                        at[mode, what] = p.n
                        break
            c.look, poke = without, c.poke

            def hit(m, n, c=c, poke=poke):                                  # (nobody shoots at a turret in these courses: one loses a point of energy now and then, as by a shot)
                if n % 60 == 0:
                    for k in range(6):
                        a = c.L["FF_S"] + 5 * k + 4
                        if m.peek(a) > 1:
                            m.poke(a, m.peek(a) - 1)
                return poke(m, n)
            c.poke = hit
            c.course(mode, noise=noise)
            self.assertEqual({k: n for k, n in at.items() if k[0] == mode and not any(q[0] == n and q[4] is not None for q in c.res)}, {})
        self.assertEqual(left, set())

    def test_a_fault_is_told(self):
        he = lambda q: isinstance(q[0], str)                                 # noqa: E731

        def at(f):
            def spoil(objs, grid):
                i = next((i for i, q in enumerate(objs) if he(q)), None)
                if i is not None:
                    f(objs, i)
            return spoil

        def beam(objs, grid):                                                # (a beam in its next picture)
            for q in grid:
                if q[0] == "laser":
                    q[3] = q[3] % 5 + 1

        def spike(objs, grid):
            grid[:] = [q for q in grid if q[0] != "spike"]
        for name, f, a, b, table in (("moved", at(lambda o, i: o[i].__setitem__(1, o[i][1] + 1)), 60, 200, True), ("gone", at(lambda o, i: o.pop(i)), 60, 200, True),
                                     ("green", at(lambda o, i: o[i].__setitem__(3, o[i][3] ^ 1)), 60, 200, True), ("a beam's picture", beam, 500, 700, False), ("no spikes", spike, 60, 400, False)):
            with self.subTest(name):
                bad, err = self.wrong(self.course("clear", f, a=a, b=b, step=10))
                self.assertTrue(bad, name)
                self.assertEqual(bool(err), table, name)

    def test_the_blank_s_own_faults(self):
        """a wrong input in the ROM: a row of the ring not taken, a beam that waits for ever, nobody behind the beams"""
        lab = labels(PRE + ".far53.labels")
        base = lab["FAR53_BANK"] * 8192 - 0xA000

        def ring(b):
            b.buf[base + lab["m8_rg"]] = 0xC9

        def beams(b):
            b.buf[base + lab["m8_gr"]] = 0xC9

        def front(b):
            b.buf[base + lab["m8_beh"]] = 0xC9
        for name, f, a, b in (("ring", ring, 1200, 2200), ("beams", beams, 300, 700), ("front", front, 60, 1400)):
            with self.subTest(name):
                bad, err = self.wrong(self.course("clear", patch=f, a=a, b=b, step=5))
                self.assertTrue(bad or err, name)

    def test_the_deaths_and_their_windows(self):
        for mode, noise, opl, a in (("die_hall", 12, 0, 1), ("die_boss", 3, 1, 2200)):     # (every picture from tick A on: a window stands in one or two of them)
            with self.subTest(mode):
                c = self.course(mode, noise=noise, opl=opl, a=a)
                self.assertEqual(self.wrong(c), ([], {}))
                self.assertGreater(len(set(c.nwin)), 1)                      # (closing, black, opening: their frames)

        def pen(b):                                                          # (a wrong input: the walk's run is not moved, so that the window's pen stays the bank's own (1, 1, 1))
            lab = labels(PRE + ".far53.labels")
            b.buf[lab["FAR53_BANK"] * 8192 + lab["m8_win"] - 0xA000] = 0xC9
        self.assertTrue(self.wrong(self.course("die_hall", patch=pen, noise=1))[0])


if __name__ == "__main__":
    unittest.main()
