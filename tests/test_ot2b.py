"""Step ot2b (2026-12-24): round 9, the last (the code's map 7), drawn from its own data. Every check here is also given a wrong input, and must refuse it.

- the head's type table: every man that a hit turns green is one whose cells the renderer remaps;
- the pieces that are laid over the renderer's copy for this round (FAR54's list, FAR55's two) meet nowhere;
- the places of the turrets (msx/v9k/v9pic8.asm m8_fit), of the beams and of the spike (msx/v9k/v9pic9.asm n9_grp) are the rules' (tools/mkrom.py's ff_tab.inc);
- the list of the cells of RoboCop's gun flash (T8_flash.inc), on rounds 8 and 9, has each cell of the flash's pieces and none of his own;
- the bottom band has lines to spare in every stretch, and comes no later than they allow; the blank's work is over before the next picture, by the budget's own reckoning (tools/v9k/ot2b/r9blank.py);
- played in the small machine (tools/v9k/sim) by tools/v9k/ot2b/r9pix.py: the ROM's picture is the model's in every dot over the climb, the top row, the fight's place and the round's end, up
  and down again, out of round 8, on a slower processor, over the deaths with their windows; each kind of the round's own things is missed when it is left out; a thing moved, gone, green or
  out of its order in depth is told; so is each part of the drawing that is switched off in the ROM: the ring, the beams, the lifts' cages, the bit that puts somebody behind layer A, the
  top row's names, bank 3's colours, the windows' pen, the flash that gives way on a full line, the thug who waits unseen behind his door."""
import importlib.util
import re
import shutil
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools/v9k/sim"), str(ROOT / "tools/v9k/ot2b")]
from test_eq1w import labels, newest  # noqa: E402
from test_om2b import meet, not_green, pieces  # noqa: E402

PRE = newest()
if PRE and "n9_cg" not in (Path(PRE + ".far57.labels").read_text() if Path(PRE + ".far57.labels").exists() else ""):
    PRE = None                                                              # (a build from before round 9's pictures)
R9 = ROOT / "build/v9k/r9"
CC = shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")
NUMPY = importlib.util.find_spec("numpy")
RET = 0xC9


def bank(n):
    """(FARn's labels, its 8 KB)"""
    lab = labels(f"{PRE}.far{n}.labels")
    return lab, Path(PRE + ".rom").read_bytes()[lab[f"FAR{n}_BANK"] * 8192:][:8192]


def word(raw, at):
    return int.from_bytes(raw[at - 0xA000:at - 0xA000 + 2], "little")


@unittest.skipUnless(PRE and (R9 / "v9h.bin").exists(), "no build with round 9's pictures")
class Flash(unittest.TestCase):
    MEN = (0x1D,)                                                           # who is drawn through the table on this map and lives through a hit (the turrets and the robots have rules of their own)

    def test_every_man_who_is_hit(self):
        at = int(re.search(r"^V9_ETYPE:\s*equ\s*(\d+)", (R9 / "v9k.inc").read_text(), re.M)[1])
        table = Path(PRE + ".rom").read_bytes()[labels(PRE + ".far55.labels")["V9H9_BANK"] * 8192 + at:][:256]
        self.assertEqual(not_green(table, self.MEN), [])
        for t in self.MEN:
            self.assertEqual(not_green(table[:4 * t + 3] + bytes((table[4 * t + 3] & 0xDF,)) + table[4 * t + 4:], self.MEN), [t])

    @unittest.skipUnless(NUMPY, "no numpy")
    def test_the_cells_of_the_guns_flash(self):
        import r9pix
        for n, d in ((53, r9pix.r8pix.Data()), (55, r9pix.Data())):
            lab, raw = bank(n)
            o = d.o
            rec = lambda k, d=d: d.rec(d.number(k))                          # noqa: E731
            flash, him = set(), set()
            for i in range(11 * 9 * 4):
                try:
                    k = d.flash(i)
                except (AssertionError, IndexError, KeyError):
                    continue
                r = rec(f"ROBO+{i}")
                flash |= {q[0] for q in r[:k]}
                him |= {q[0] for q in r[k:]}
            for k in range(5):
                flash |= {q[0] for q in rec(o["N7_BLAST"] + k)}
            for k in range(110):
                him |= {q[0] for q in rec(o["N7_ROBO3"] + k)}

            def wrong(raw):
                at, told = lab["m8_fla"] - 0xA000, set()
                while raw[at]:
                    told |= {raw[at] * 256 + raw[at + 1] + k for k in range(raw[at + 2])}
                    at += 3
                return flash - told, told & him, told - flash
            with self.subTest(n):
                self.assertGreater(len(flash), 40)
                self.assertEqual(wrong(raw), (set(), set(), set()))
                at = lab["m8_fla"] - 0xA000
                self.assertTrue(wrong(raw[:at + 2] + bytes((raw[at + 2] - 1,)) + raw[at + 3:])[0])
                self.assertTrue(wrong(raw[:at + 2] + bytes((raw[at + 2] + 40,)) + raw[at + 3:])[2])


@unittest.skipUnless(PRE, "no build with round 9's pictures")
class Pieces(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        (a, x), (b, y) = bank(54), bank(55)
        cls.over, cls.mach, cls.pic = pieces(x, a["r4_ovl"] - 0xA000), pieces(y, b["m7_ovl"] - 0xA000), pieces(y, b["m8_ovl"] - 0xA000)

    def test_they_meet_nowhere(self):
        for rows in (self.over, self.mach, self.pic):
            self.assertGreaterEqual(len(rows), 2)
            self.assertEqual(meet(rows), [])
        self.assertEqual(meet([q for q in self.over + self.mach + self.pic if q[1] > 3]), [])               # (the hooks' jumps, three bytes each, lie over others' on purpose)

    def test_a_longer_one_is_told(self):
        for rows in (self.over, [q for q in self.over + self.mach + self.pic if q[1] > 3]):
            rows = sorted(rows)
            i = min(range(len(rows) - 1), key=lambda k: rows[k + 1][0] - rows[k][0] - rows[k][1])
            self.assertTrue(meet(rows[:i] + [(rows[i][0], rows[i + 1][0] - rows[i][0] + 1)] + rows[i + 1:]))


# --- the fixed fighters' places
def fits(rows, fit, groups):
    """what is wrong between the rules' records and the drawing's two tables: FIT (x, y) by record, 0 for a beam or the spike; GROUPS (first camera, how many more, first record, rows, bytes
    from one to the next, first name's address, how many)"""
    out = [i for i, (t, x, y) in enumerate(rows) if fit[i] != ((x, y) if t == 0x1F else (0, 0))]
    grid = {i for i, q in enumerate(rows) if q[0] in (0x17, 0x18)}
    for lo, more, first, n, step, at, many in groups:
        for k in range(many):
            t, x, y = rows[first + k]
            high, up = (14, 111) if t == 0x18 else (10, 79)
            want = 0xC000 + 128 * ((y - up) // 8 & 63) + 2 * ((x - 7 - 256) // 8 & 63)
            step = step - 256 * (step > 127)
            if t not in (0x17, 0x18) or n != 128 + high or (x - 7) % 8 or (y - up) % 8 or at + step * k != want or lo > max(265, y - up - 212 - 36 + 1) or lo + more < min(y + 1 - 36, 1521):
                out.append(f"record {first + k} in the grid")
            grid.discard(first + k)
    return out + [f"record {i} in no group" for i in sorted(grid)]


@unittest.skipUnless(PRE and NUMPY and (ROOT / "build/rom/ff_tab.inc").exists(), "no build with round 9's pictures")
class Fixed(unittest.TestCase):
    def test_the_drawing_has_the_rules_places(self):
        import r9pix
        rows = r9pix.r8pix.fixed_records(ROOT / "build/rom", 7)
        a, x = bank(55)
        b, y = bank(57)
        fit = [(word(x, a["m8_fit"] + 4 * i), word(x, a["m8_fit"] + 4 * i + 2)) for i in range(45)]
        groups = []
        for k in range(4):
            at = b["n9_grp"] + 14 * k
            q = y[at - 0xA000:][:14]
            groups.append((word(y, at), word(y, at + 2), q[4], q[5], q[6], word(y, at + 8), q[13]))
        self.assertEqual(len(rows), 45)
        self.assertEqual(fits(rows, fit, groups), [])
        t, px, py = rows[23]
        self.assertEqual(t, 0x1F)
        self.assertEqual(fits(rows[:23] + [(t, px + 1, py)] + rows[24:], fit, groups), [23])
        t, px, py = rows[16]
        self.assertEqual(t, 0x17)
        self.assertEqual(fits(rows[:16] + [(t, px + 8, py)] + rows[17:], fit, groups), ["record 16 in the grid"])
        self.assertEqual(fits(rows, fit, groups[:2] + groups[3:]), ["record 16 in no group"])
        self.assertEqual(len(fits(rows, fit, [groups[0][:1] + (100,) + groups[0][2:]] + groups[1:])), 3)


# --- the two races with the beam
@unittest.skipUnless(PRE and (R9 / "r9low.json").exists() and CC and NUMPY, "no build with round 9's pictures, no C compiler or no numpy")
class Beam(unittest.TestCase):
    def test_the_bottom_band(self):
        import json
        import tempfile

        import r9blank
        may = r9blank.spare()
        self.assertEqual({k: v >= 3 for k, v in may.items()}, {"F": True, "G": True, "Fred": True})
        with tempfile.TemporaryDirectory() as t:                             # (a wrong input: two entries more in front of the others)
            js = json.loads((R9 / "r9low.json").read_text())
            js["G"]["writes"][:0] = [[0, 1, [0, 0, 0]]] * 2
            (Path(t) / "r9low.json").write_text(json.dumps(js))
            self.assertEqual(r9blank.spare(t)["G"], may["G"] - 2)
        out, _ = r9blank.r8band.bands(PRE, "die_missile", opl=1, drift=0.61)
        self.assertGreater(min(sum(n.values()) for n in out.values()), 300)
        self.assertLessEqual(max(max(n) for n in out.values()), min(may.values()))
        self.assertGreater(sum(k * n for q in out.values() for k, n in q.items()), 0)                        # (it does come late sometimes: the measure sees it)

    def last(self, patch=None):
        import r9blank
        out, _ = r9blank.r8blank.ends(PRE, "lifts", opl=1, drift=0.37, patch=patch)
        self.assertGreater(len(out), 12)
        return max(r9blank.line(v) for n in out.values() for v in n)

    def test_the_names_fit_the_blank(self):
        # the budget is made for line 257 at the latest (from line 217 on 28 lines, and twelve of the V9958's interrupts amid them: v9ram8.inc). This course ends by 253 at the latest; with the
        # budget twice as large by 257 or 259, as the ticks of its pictures fall: 255 tells the two apart
        self.assertLessEqual(self.last(), 255)

        def more(b):                                                         # (a wrong input: the budget twice as large: msx/v9k/v9pic9.asm n9p1)
            lab = labels(PRE + ".far57.labels")
            at = lab["FAR57_BANK"] * 8192 + lab["n9p1"] - 0xA000
            self.assertEqual(b.rom[at:at + 2], bytes((0x47, 0x3E)))
            b.buf[at + 2] = 2 * b.rom[at + 2]
        self.assertGreater(self.last(more), 255)


# --- the picture
@unittest.skipUnless(PRE and (R9 / "v9h.bin").exists() and CC and NUMPY, "no build with round 9's pictures, no C compiler or no numpy")
class Picture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import r9pix
        cls.X = r9pix

    def course(self, mode, spoil=None, patch=None, slow=0, way8=False, **k):
        c = self.X.Check(PRE)
        c.spoil, c.slow, c.way8 = spoil, slow, way8
        if patch:
            patch(c.build)
        return c.course(mode, **k)

    def wrong(self, c):
        return [q[1] for q in c.res if q[3]], dict(c.err)

    @staticmethod
    def off(n, name, v=RET, at=0):
        """a wrong input: the byte at NAME + AT of FARn becomes V (RET: that part of the drawing does nothing)"""
        def patch(b):
            lab = labels(f"{PRE}.far{n}.labels")
            assert 0xA000 <= lab[name] < 0xC000, f"{name} does not run where it stands"
            b.buf[lab[f"FAR{n}_BANK"] * 8192 + lab[name] - 0xA000 + at] = v
        return patch

    OWN = ("turret", "turret green", "shell", "shell's spark", "robot", "robot green", "robot's fire", "bomb", "bomb's burst", "bar", "cage", "$01", "$02", "$1D", "TANK1", "TANK8", "flame", "solid",
           "explosion", "grenade", "bullet", "the gun's flash")

    def test_a_whole_round(self):
        c = self.course("clear", step=5, noise=11, opl=1)
        self.assertEqual(self.wrong(c), ([], {}))
        self.assertGreater(len(c.res), 500)
        cams = [q[2] for q in c.res]
        self.assertEqual((min(q[1] for q in cams), max(q[1] for q in cams), max(q[0] for q in cams)), (256, 1520, 768))        # (from 1F to the end of the top row)
        parts = {k.split(",")[0]: n for k, n in c.arn.items()}
        self.assertEqual({k: n > 20 for k, n in parts.items()}, {"shaft": True, "row": True, "fight": True, "end": True})
        for what in ("RoboCop", "weapon 0", "laser", "spike", "$01", "$02", "$1D", "turret", "robot", "bar", "cage", "bomb", "shell"):
            self.assertGreater(c.seen[what], 0, what)
        self.assertEqual(c.lg.notes, "")

    def test_down_again_and_out_of_round_8(self):
        for what, k in (("back", dict(step=3, noise=5)), ("lifts", dict(step=3, noise=2, slow=30, opl=1, a=200)), ("clear", dict(step=7, way8=True, noise=8))):
            with self.subTest(what):
                c = self.course(what, **k)
                bad, err = self.wrong(c)
                late = [q for q in c.res if q[3] and int(re.search(r", y (\d+)-(\d+)", q[8])[2]) < 12]        # (on a processor of three quarters: F4's beams' last lines, a blank late)
                self.assertEqual((len(bad) - len(late), err), (0, {}))
                self.assertLessEqual(len(late), 7 if k.get("slow") else 0)

    def test_the_deaths_and_their_windows(self):
        for mode, k in (("die_spike", dict(noise=12)), ("die_missile", dict(noise=3, opl=1, a=1150)), ("die_kid", dict(noise=4, a=1650))):
            with self.subTest(mode):
                c = self.course(mode, **k)
                self.assertEqual(self.wrong(c), ([], {}))
                self.assertGreater(len(set(c.nwin)), 1)                      # (closing, black, opening: their frames)
        self.assertTrue(self.wrong(self.course("die_spike", patch=self.off(57, "n9_win"), noise=1))[0])     # (a wrong input: the windows' pens are not made black)

    @staticmethod
    def full(more=None):
        """the crowd's gate open (step ot4's, msx/v9k/v9gate9.inc g9_ask): whoever asks comes at once, so that lines are full; MORE: a wrong input on top of it"""
        def patch(b):
            lab = labels(PRE + ".far51.labels")
            at, to = lab["FAR51_BANK"] * 8192 + lab["g9_ask"] - 0xA000, lab["g5yes"] - lab["RS5_43"]
            b.buf[at:at + 3] = bytes((0xC3, to & 255, to >> 8))
            if more:
                more(b)
        return patch

    def test_a_flash_gives_way_before_a_man_does(self):
        c = self.course("clear", a=720, b=1800, patch=self.full())
        self.assertEqual(self.wrong(c), ([], {}))
        self.assertGreater(c.seen["his gun's flash gives way"], 2)
        self.assertEqual(c.lost["RoboCop"], 0)
        self.assertGreater(self.wrong(self.course("clear", a=720, b=1800, patch=self.full(self.off(55, "m8_flh"))))[1].get("the table", 0), 2)

    def test_who_waits_behind_his_door_is_not_drawn(self):
        c = self.course("quiet", b=60)
        self.assertEqual(self.wrong(c), ([], {}))

        def drawn(b):                                                        # (a wrong input: INC A made OR A, so that his action FFh is no sign any more. msx/v9k/v9mach7.asm h9o1, laid in page 0)
            lab = labels(PRE + ".far55.labels")
            at = lab["FAR55_BANK"] * 8192
            code = bytes((0xDD, 0x7E, lab["en_act"] - lab["en_on"], 0x3C, 0x28))
            self.assertEqual(b.rom[at:at + 8192].count(code), 1)
            b.buf[b.rom.index(code, at) + 3] = 0xB7
        self.assertGreater(self.wrong(self.course("quiet", b=60, patch=drawn))[1].get("the table", 0), 10)

    def test_each_of_the_rounds_own_things_is_missed(self):
        """one of each kind left out of the model's list, in a picture of its own: the ROM has drawn it, and the check says so"""
        left, at = set(self.OWN), {}
        for mode, noise in (("quiet", 13), ("clear", 4), ("lifts", 6), ("back", 9)):
            if not left:
                break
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
                        n = {"$01": 192, "$02": 96}.get(what, n)             # (by their guns, their suits and to which side they look)
                        q = next((e for e in out if not isinstance(e[0], str) and first <= e[0] < first + n and c.shows(p, e)), None)
                    elif what[:4] == "TANK":
                        q = next((e for e in out if not isinstance(e[0], str) and c.o["N9_" + what] <= e[0] < c.o["N9_" + what] + 18 and c.shows(p, e)), None)
                    elif what == "the gun's flash":
                        q = next((e for e in out if isinstance(e[0], str) and e[0].startswith("FLASH") and c.shows(p, e)), None)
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

            def hit(m, n, c=c, poke=poke):                                  # (nobody shoots at a turret in some courses: one loses a point of energy now and then, as by a shot)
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

        def turned(objs, grid):                                              # (the crowd the other way round, as round 8 has it)
            i = next((i for i, q in enumerate(objs) if he(q)), len(objs))
            objs[i + 1:] = objs[i + 1:][::-1]

        def beam(objs, grid):                                                # (a beam in its next picture)
            for q in grid:
                if q[0] == "laser":
                    q[3] = q[3] % 5 + 1

        def spike(objs, grid):
            grid[:] = [q for q in grid if q[0] != "spike"]

        def cage(objs, grid):                                                # (a cage two lines lower)
            for q in grid:
                if q[0] == "cage":
                    q[2] += 2
        for name, f, a, b, table in (("moved", at(lambda o, i: o[i].__setitem__(1, o[i][1] + 1)), 60, 200, True), ("gone", at(lambda o, i: o.pop(i)), 60, 200, True),
                                     ("green", at(lambda o, i: o[i].__setitem__(3, o[i][3] ^ 1)), 60, 200, True), ("the depth", turned, 60, 400, True),
                                     ("a beam's picture", beam, 60, 400, False), ("no spike", spike, 600, 1100, False), ("a cage", cage, 60, 300, False)):
            with self.subTest(name):
                bad, err = self.wrong(self.course("clear", f, a=a, b=b, step=10))
                self.assertTrue(bad, name)
                self.assertEqual(bool(err), table, name)

    def test_a_picture_in_anothers_place(self):
        """the men's tables hold another picture where the one meant never comes in this round; if it comes all the same it is told (here the blue man's walk is put among them)"""
        c = self.X.Check(PRE)
        at = c.o["N9_T01"]
        walk = {at + 6 * (16 + f) + 2 + e for f in range(4) for e in (0, 1)}
        self.assertFalse(walk & c.stand)
        self.assertTrue({at + 6 * 4 + 2, at + 6 * (16 + 8) + 2, c.o["N9_T02"], c.o["N9_TANK8"] + 16} <= c.stand)      # (on his knee, blue in the air, a falling man who aims, palette 8's in the air)
        c.stand |= walk
        self.assertEqual(self.wrong(c.course("clear", a=60, b=260, step=10))[0], [])
        self.assertGreater(c.err["a picture in another's place"], 0)

    def test_the_drawings_own_faults(self):
        """a wrong input in the ROM: each part of layer A's work switched off"""
        for name, n, label, mode, a, b in (("the ring", 57, "n9_rg", "clear", 300, 900), ("the beams", 57, "n9_gr", "clear", 60, 500), ("the cages", 57, "n9_cg", "clear", 60, 500),
                                           ("who is behind", 55, "m8_beh", "clear", 60, 700), ("the top row's names", 57, "n9_fr", "clear", 1700, 2700),
                                           ("bank 3's colours", 57, "n9_b3", "clear", 1900, 2700)):
            with self.subTest(name):
                bad, err = self.wrong(self.course(mode, patch=self.off(n, label), a=a, b=b, step=10))
                self.assertTrue(bad or err, name)


if __name__ == "__main__":
    unittest.main()
