"""Step ot5 (2026-12-24): round 9's last fight, the rescue and the talk: the rules (msx/v9k/v9ed9.asm) and the drawing (msx/v9k/v9boss9.asm). Every check here is also given a wrong
input, and must refuse it.

- the names of ED-209 that a picture may have to change, from any picture of his to any other, fit into the queue of names, and the blank has the lines for them;
- played in the small machine (tools/v9k/sim) by tools/v9k/ot5/stress9.py and judged dot by dot by tools/v9k/ot2b/r9pix.py: the fight, the rescue and the talk to the round's end; deaths
  at every hundredth tick of it, by a blow and by the clock, with the new life; a game by chance without an OPL4 on a slower processor; the missiles;
- each thing of the fight is missed when it is left out; one in another place, picture or order is told; so is each part of the drawing that is switched off in the ROM;
- a life lost at 33 places of the two chips' frames: the windows change layer A's view in the blank and nowhere else, and no picture around the change is another than the one before or
  after it (msx/v9k/v9winv.asm, tools/v9k/ot5/winview.py);
- the flash at ED-209's gun goes with a shell that a new life takes away; his explosions begin with their second picture, as the arcade's do;
- beside the arcade (where step ot1's recordings are): every tick of ED-209, his missiles, the kidnapper and the president in one whole game."""
import importlib.util
import os
import shutil
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools/v9k/sim"), str(ROOT / "tools/v9k/ot2b"), str(ROOT / "tools/v9k/ot5")]
from test_eq1w import labels, newest  # noqa: E402

PRE = newest()
if PRE and "b9_l3" not in (Path(PRE + ".far55.labels").read_text() if Path(PRE + ".far55.labels").exists() else ""):
    PRE = None                                                              # (a build from before the fight's drawing)
R9 = ROOT / "build/v9k/r9"
CC = shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")
NUMPY = importlib.util.find_spec("numpy")
RUNS = Path(os.environ.get("OT_RUNS") or Path.home() / "msxports-work/v9k/ot1_runs/mame")
RET = 0xC9


def most(names, strides):
    """(bytes, lines): the most that ED-209 can ask of one picture when he goes from any of his pictures, on either side, to any other, up to so many STRIDES of 16 dots apart, anywhere he
    walks (x 624 to 832). An entry of the queue is 4 bytes and 2 a name, from the first name that either picture has in the row to the last, up to the layer's column 63; the 64th, two dots of
    the window, is one entry for all his rows; a byte ends the queue (msx/v9k/v9boss9.asm b9_rw)"""
    import numpy as np
    wide = np.zeros((2 * len(names), 15, 15), bool)
    for k, q in enumerate(names):
        wide[2 * k], wide[2 * k + 1] = q > 0, q[:, ::-1] > 0
    any_ = wide.any(2)
    lo, hi = np.where(any_, wide.argmax(2), 99), np.where(any_, 15 - wide[:, :, ::-1].argmax(2), -99)
    side = np.arange(len(wide)) & 1
    out = 0, 0
    for x in range(624, 833, 16):
        for to in range(max(624, x - 16 * strides), min(832, x + 16 * strides) + 1, 16):
            a, b = ((v - 312) // 8 - side for v in (x, to))                 # (each picture's first column)
            first = np.minimum((lo + a[:, None])[:, None], (lo + b[:, None])[None])
            n = np.maximum(np.minimum(np.maximum((hi + a[:, None])[:, None], (hi + b[:, None])[None]), 64) - first, 0)
            last = [np.array([0 <= 64 - c < 15 and bool(w[:, 64 - c].any()) for w, c in zip(wide, v)]) for v in (a, b)]
            more = last[0][:, None] | last[1][None]
            size, lines = (2 * n + 4 * (n > 0)).sum(2) + 34 * more + 1, (0.061 * n + 0.2 * (n > 0)).sum(2) + 1.1 * more       # (the blank's lines: 0.0305 a byte, 0.2 an entry: ot2b's measure)
            out = max(out[0], int(size.max())), max(out[1], float(lines.max()))
    return out


@unittest.skipUnless(PRE and NUMPY and (R9 / "rob9n.bin").exists(), "no build with round 9's fight")
class Queue(unittest.TestCase):
    def test_his_names_fit(self):
        import numpy as np
        lab = labels(PRE + ".far55.labels")
        names = np.frombuffer((R9 / "rob9n.bin").read_bytes(), "<u2").reshape(-1, 15, 15)
        self.assertEqual(len(names), 30)
        size, lines = most(names, 2)                                        # (two strides: for a picture that was left out)
        self.assertGreater(size, 400)
        self.assertLessEqual(size, lab["B9_QN"])
        self.assertLessEqual(lab["B9_QN"], lab["M8_NQE"] - lab["M8_NQ"])
        self.assertLess(lines, 20)
        self.assertGreater(most(names, 8)[0], lab["B9_QN"])                 # (a wrong input: eight)


@unittest.skipUnless(PRE and (R9 / "v9h.bin").exists() and CC and NUMPY, "no build with round 9's pictures, no C compiler or no numpy")
class Fight(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """the round played once to its end, its fight judged on the way, and copied at the moments from which the tests go on"""
        import stress9
        cls.S = stress9

        class Marks(stress9.Base):
            every, had = 100, None

            def poke(self, m, n):
                F, g = self.F, lambda k: m.peek(self.F[k])
                if self.had is None:
                    self.had, self.a = {}, 10 ** 6
                if not m.peek("ED_PH"):
                    self.a = n + 1                                          # (the climb is tests/test_ot2b.py's)
                r = super().poke(m, n)
                on = g("e5_on") if m.peek("ED_PH") else 0
                now = {"lock": m.peek("ED_PH") > 0, "there": on == 2 and F["e5_on"] and g("e5_act") > 0, "dying": on == 2 and 0 < g("e5_die") < 0xFF, "gone": on == 4, "freed": on == 4 and g("k7_end") == 1,
                       "talk": on == 4 and g("k7_end") == 6 and g("t7_td") > 30}
                for k, v in now.items():
                    if v and k not in self.had:
                        self.had[k] = self.copied(m, n)
                return r
        c = cls.whole = Marks(PRE)
        c.copies = []
        c.course("clear", noise=11, opl=1)
        cls.build = c.build                                                 # (the copies run in this build's ROM: a byte put into its buffer is every copy's)

    def go(self, kind, at="there", seed=0, clock=False, c=None, had=None):
        c = c or self.S.Copy(PRE)
        c.way = self.S.go(c, kind, had or self.whole.had[at], seed, clock)
        return c

    def right(self, c):
        self.assertEqual(([q[1:4] for q in self.S.wrong(c)[0]], dict(c.err), c.lg.notes), ([], {}, ""))

    def told(self, c):
        return bool(self.S.wrong(c)[0] or c.err)

    def off(self, n, name, v=RET, at=0, was=None):
        """a wrong input: the byte at NAME + AT of FARn becomes V while the block runs (RET: that part does nothing)"""
        lab = labels(f"{PRE}.far{n}.labels")
        self.assertTrue(0xA000 <= lab[name] < 0xC000, name)
        a, test = lab[f"FAR{n}_BANK"] * 8192 + lab[name] - 0xA000 + at, self
        if was is not None:
            self.assertEqual(self.build.rom[a], was, name)

        class Off:
            def __enter__(self):
                test.build.buf[a] = v

            def __exit__(self, *_):
                test.build.buf[a] = test.build.rom[a]
        return Off()

    def test_to_the_rounds_end(self):
        c = self.whole
        self.right(c)
        self.assertIn("the round is over", c.lg.end)
        self.assertGreater(len(c.res), 1000)
        for what in ("$25", "$25 green", "$25 dying", "lob", "lob's flash", "ED-209's flash", "shell", "shell's spark", "explosion", "kidnapper", "kidnapper green", "president", "the talk's box",
                     "the talk's letters"):
            self.assertGreater(c.seen[what], 0, what)
        self.assertEqual(sorted(c.had), ["dying", "freed", "gone", "lock", "talk", "there"])
        self.assertEqual(sum(n for k, n in c.lost.items() if k not in ("bomb's burst", "shell")), 0)         # (nobody and nothing of the fight past a line's 16th)

    def test_the_deaths(self):
        how = set()
        for k, had in enumerate(self.whole.copies):
            with self.subTest(tick=had[0]):
                c = self.go("die", had=had, seed=k, clock=k % 2 == 1)
                self.right(c)
                self.assertFalse(c.way.bad)
                how.add(c.way.when[1])
        self.assertLessEqual({"blow", "clock"}, how)

    def test_the_missiles(self):
        c = self.go("far", "lock")
        self.right(c)
        for what in ("missile", "missile's flash"):
            self.assertGreater(c.seen[what], 5, what)

    def test_a_game_by_chance(self):
        """without an OPL4, on a processor 15 % slower"""
        b = self.S.Base(PRE)
        b.slow = 15
        c = self.S.Copy(PRE)
        c.way = self.S.go(c, "chance", self.S.boss_point(b, noise=5, opl=0), seed=3)
        self.right(c)
        self.assertTrue(c.way.ended)

    OWN = ("lob", "lob's flash", "ED-209's flash", "missile", "missile's flash", "kidnapper", "kidnapper green", "president")

    def test_each_thing_is_missed(self):
        """one of each kind left out of the model's list, in a picture of its own: the ROM has drawn it, and the check says so"""
        left, at = set(self.OWN), {}
        for kind, start in (("far", "lock"), ("end", "gone")):
            c = self.S.Copy(PRE)
            look = c.look

            def without(p, frames, c=c, look=look):
                if not left:
                    return
                c.box, c.words = c.talk(p)
                out = c.objects(p)
                for what in sorted(left):
                    base = what.removesuffix(" green")
                    q = next((out[i] for i, w in c.said.items() if w == base and (base == what or out[i][3] & 1) and c.shows(p, out[i])), None)
                    if q:
                        c.spoil = lambda objs, grid, q=q: objs.remove(q)
                        look(p, frames)
                        c.spoil = None
                        left.discard(what)
                        at[kind, what] = p.n
                        break
            c.look = without
            self.go(kind, start, c=c)
            self.assertEqual({k: n for k, n in at.items() if k[0] == kind and not any(q[0] == n and q[4] is not None for q in c.res)}, {})
        self.assertEqual(left, set())

    def test_a_fault_is_told(self):
        def his(f):
            def put(c):
                old = c.robot

                def robot(p):
                    r = old(p)
                    if r:
                        f(r)
                    return r
                c.robot = robot
            return put

        def men(f):
            def put(c):
                old = c.mine_here
                c.mine_here = lambda p: f(old(p))
            return put

        def words(f):
            def put(c):
                old = c.talk
                c.talk = lambda p: f(*old(p))
            return put

        def another(who, more):
            return men(lambda v: [(w, n + more * (w == who), x, y, fl) for w, n, x, y, fl in v])
        for name, f, kind, start in (("no ED-209", lambda c: setattr(c, "robot", lambda p: None), "some40", "there"), ("a column aside", his(lambda r: r.__setitem__(1, r[1] + 8)), "some40", "there"),
                                     ("his other side", his(lambda r: r.__setitem__(3, r[3] ^ 1)), "some40", "there"), ("another gun", his(lambda r: r.__setitem__(5, (r[5] + 1) % 3)), "some40", "there"),
                                     ("green", his(lambda r: r.__setitem__(7, r[7] ^ 1)), "some40", "there"), ("his gun hangs as he lived", his(lambda r: r.__setitem__(6, 0)), "some90", "dying"),
                                     ("the president's next picture", another("president", 6), "some20", "freed"), ("the men the other way round", men(lambda v: v[::-1]), "some150", "gone"),
                                     ("no box", words(lambda box, w: (False, [])), "some20", "talk"), ("a letter", words(lambda box, w: (box, [w[0][:2] + [w[1][2]]] + w[1:])), "some20", "talk"),
                                     ("a letter's place", words(lambda box, w: (box, w[:-1] + [[w[-1][0] + 1] + w[-1][1:]])), "some20", "talk")):
            with self.subTest(name):
                c = self.S.Copy(PRE)
                f(c)
                self.assertTrue(self.told(self.go(kind, start, c=c)), name)
        for kind, start in (("some40", "there"), ("some90", "dying"), ("some20", "freed"), ("some20", "talk")):
            self.right(self.go(kind, start))                                # (and the same moments with nothing wrong)

    def test_the_drawings_own_faults(self):
        """a wrong input in the ROM: each part of the fight's drawing switched off"""
        for what, n, name, v, at, kind, start in (("ED-209", 55, "m8_rob", RET, 0, "some60", "there"), ("the men", 55, "b9_l3", RET, 0, "some20", "freed"), ("the missiles", 55, "b9_mis", RET, 0, "far", "lock"),
                                                  ("the lob", 55, "b8_eb", RET, 0, "far", "lock"), ("the gun's flash", 55, "b8_fl", RET, 0, "far", "lock"),
                                                  ("the wall, the box", 55, "b9_aft", RET, 0, "some250", "freed"), ("the talk's cursor", 58, "t9_gly", 7, 1, "some60", "talk")):
            with self.subTest(what), self.off(n, name, v, at):
                self.assertTrue(self.told(self.go(kind, start)), what)

    def test_the_flash_goes_with_its_shell(self):
        """a new life takes the shots away as they stand, one that has just struck too: the flash at the gun that waits for its spark's end must not wait there for the next shell"""
        F = self.whole.F
        for kind, left in ((0, 0), (5, 0x81)):                              # (nobody's place: it goes; a shell's that has struck: it stays)
            m = self.whole.had["there"][1].clone()
            m.stop_at("tk_go")
            m.run(1.0)
            a = F["eb_tab"] + 16 * 12
            m.poke(a, kind)
            m.poke(a + 12, 4)
            m.poke(F["e5_ft"], 0x81, a >> 4 & 255)
            m.run(1.0)
            self.assertEqual(m.peek(F["e5_ft"]), left, kind)

    def test_his_explosions_begin_with_the_second_picture(self):
        def first():
            m, F, g = self.whole.had["dying"][1].clone(), self.whole.F, set()
            n, size, was = F["EX4_N"], F["EX4_L"], [1] * F["EX4_N"]
            m.stop_at("tk_go")
            for _ in range(60):
                m.run(1.0)
                now = [m.peek(F["EX7"] + size * k) for k in range(n)]
                g |= {b for a, b in zip(was, now) if b and not a}
                was = now
            return g
        self.assertEqual(first(), {2})
        with self.off(58, "e9_ex", 1, 12, 2):                               # (LD (HL),2: the record's picture)
            self.assertEqual(first(), {1})


@unittest.skipUnless(PRE and CC and NUMPY and Path((PRE or "") + ".far58.labels").exists() and "av_old" in labels(PRE + ".far58.labels"), "no build with the windows' view, no C compiler or no numpy")
class Window(unittest.TestCase):
    ROUND = {3: 5, 4: 4, 5: 7, 6: 8, 7: 9}                                  # by the code's map

    def test_the_view_changes_in_the_blank(self):
        """docs/HW_V9990.md rule 8, with the OPL4's music, whose refill may hold the program"""
        import machine
        import winview
        lab = labels(PRE + ".far58.labels")
        first, b = lab["S9_FIRST"], machine.Build(PRE)
        rounds = [r for m, r in self.ROUND.items() if m >= first]
        self.assertIn(9, rounds)

        def lost(rnd, at):
            for had in winview.bases(b, rnd, 1, 0, at, 0):
                for k in range(33):
                    yield winview.windows(winview.dying(had, 0, k, 33))
        for rnd in rounds:
            with self.subTest(round=rnd):
                got = list(lost(rnd, [5.0]))
                self.assertEqual([q[:2] for q in got if q[0] or q[1]], [])
                self.assertTrue(all(q[2] == 2 and q[3] for q in got))       # (each closes and opens, and the game goes on)
        old = [lab["FAR58_BANK"] * 8192 + lab[k] - 0xA000 + n for k, n in (("ava2", -7), ("av_old", 4))]       # (the wrong input: no map changes its view by the interrupt)
        for a in old:
            self.assertEqual((b.rom[a - 1], b.rom[a]), (0xFE, first))       # (cp S9_FIRST)
            b.buf[a] = 99
        self.assertTrue(any(q[0] for rnd in rounds for q in lost(rnd, [5.0, 4.0])))


@unittest.skipUnless(PRE and CC and NUMPY and (RUNS / "n9q/trace.txt").exists(), "no build, no C compiler, or no runs of step ot1's")
class Arcade(unittest.TestCase):
    def test_a_whole_game(self):
        """run n9q: he fights with fists and gun, three missiles come, the kidnapper is shot, the president is free; what differs: the camera at the lock (docs/V9990_PLAN.md, OT2)"""
        os.environ["OT_RUNS"] = str(RUNS)
        import fight9
        line, bad, _ = fight9.fight(PRE, "n9q")
        self.assertEqual(bad, {"the camera": 1})
        self.assertRegex(line, r"\$25 (\d+) of \1, \$26 (\d+) of \2, \$27 (\d+) of \3, \$28 (\d+) of \4")
        b = fight9.Build(PRE)                                                # (a wrong input: ED-209 with one point less)
        lab = labels(PRE + ".far58.labels")
        at = b.rom.index(bytes((0x3E, 60, 0x32, lab["e5_hp"] & 255, lab["e5_hp"] >> 8)), lab["FAR58_BANK"] * 8192) + 1
        b.buf[at] = 59
        self.assertIn("$25 energy", fight9.fight(PRE, "n9q", b=1800, build=b)[1])


if __name__ == "__main__":
    unittest.main()
