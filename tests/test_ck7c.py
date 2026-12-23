"""Step ck7c (2026-12-23): round 7's boss and those who wait to come in (msx/boss5.asm b5_wait, b5_fight; msx/v9k/v9gate5.asm g5_b7). Every check here is also given a wrong input, and must
refuse it.

- For a player who shot nobody on the way and stands still at the street's end (or shoots straight ahead: those up on the walls stay till they are shot) the queue never ends. The boss
  waits for it 600 ticks from the boss point on at the most: he is made 663 ticks after the point at the latest. With his wait held at 0, as it was before this step, he never comes;
- a death at the boss point neither starts the wait again nor ends it: he is made on the same tick;
- whoever waits still comes in during his fight as there is room, until he has 12 left (one hit of weapon 3 could end him): then the queue is closed for good and no record is read any more,
  so that nobody comes onto the window at or after his death;
- whoever shoots his way through sees nothing of all this: nobody waits at the point, the boss is made 63 ticks after it;
- the pictures of a fight in which people come in are the model's in every dot (tools/v9k/om2/r7pix.py), and no man loses a line to a full one: in his fight nothing gives way, so the gate keeps
  three sprites of every line free."""
import importlib.util
import shutil
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools/v9k/sim"), str(ROOT / "tools/v9k/om2")]
from test_eq1w import labels, newest  # noqa: E402

PRE = newest()
if PRE and "b5_wt" not in labels(PRE + ".far26.labels"):
    PRE = None                                                              # (a build from before this step)
SIM = (shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")) and importlib.util.find_spec("numpy")
FADE = 63                                                                   # from the tune's fade to the boss


def on_the_window(x, cam):
    return cam - 14 < x < cam + 270


@unittest.skipUnless(PRE and SIM, "no build with round 7's boss's wait, no C compiler or no numpy")
class Wait(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import r7pilot
        from machine import Build, Machine, enter
        cls.P, cls.b = r7pilot, Build(PRE)
        cls.f = cls.b.far(26)
        cls.most = cls.f["B5_WTM"] + FADE

        class To(r7pilot.Course):
            """a course to the boss point's own tick"""
            def step(self):
                k = super().step()
                return None if self.ed else k
        cls.at = {}
        for mode in "quiet", "clear":
            m = Machine(cls.b, 1, 60, noise=9)
            m.run(until=9.0)
            enter(m, 7)
            c = To(m, mode)
            c.play(4000)
            cls.at[mode] = m

    def play(self, m, most, each, keys=lambda c, n: ""):
        """at most MOST ticks from the point on; EACH(the course, the tick) true: the end; -> the tick, None if it never was"""
        c = self.P.Course(m, "clear")
        m.stop_at("tk_go")
        for n in range(1, most + 1):
            self.assertIsNotNone(m.run(12.0), f"no tick after {n}")
            c.n = n
            c.read()
            if c.st != 6 and m.peek("t_min"):
                m.poke("r_energy", m.peek("r_emax"))
            if each(c, n):
                return n
            m.joystick(sum(self.P.KEYS[k] for k in keys(c, n) or ""))
        return None

    def test_he_comes_to_one_who_stands_still(self):
        m = self.at["quiet"].clone()
        self.assertGreater(m.peek("W7_N"), 9)
        self.assertEqual(self.play(m, self.most + 50, lambda c, n: c.ed == 2), self.most)
        self.assertGreater(m.peek("W7_N"), 9)                               # (they wait still)

    def test_and_never_without_the_limit(self):
        m = self.at["quiet"].clone()

        def held(c, n):
            m.poke(self.f["b5_wt"], 0, 0)
            return c.ed == 2
        self.assertIsNone(self.play(m, 3 * self.most, held))

    def test_a_death_neither_starts_the_wait_again_nor_ends_it(self):
        for at in 100, 590:
            m, lives = self.at["quiet"].clone(), []

            def dies(c, n):
                lives.append(m.peek("lives"))
                if n == at:
                    m.poke("t_min", 0)
                    m.poke("t_sec", 1)
                return c.ed == 2
            self.assertEqual(self.play(m, 2 * self.most, dies), self.most, at)
            self.assertEqual(lives[-1], lives[0] - 1)

    def test_nobody_waits_for_one_who_shoots(self):
        m = self.at["clear"].clone()
        self.assertEqual(m.peek("W7_N"), 0)
        self.assertEqual(self.play(m, self.most, lambda c, n: c.ed == 2), FADE)

    def fight(self, m, open_=False):
        """the fight to the closing: (his energy, who waits, the records read) by tick; those who come onto the window at or after his death for the first time (OPEN_: the queue as it would
        be without this step, never closed)"""
        g, rows, seen, late, dead = self.b.g, [], set(), [], []

        def each(c, n):
            if c.ed < 2:
                return False
            if open_ and self.keep and not m.peek("W7_N"):
                for a, v in self.keep:
                    m.poke(a, *v)
            self.keep = [(g["W7_N"], [m.peek("W7_N")]), (g["sp_idx"], [m.peek("sp_idx")]), (g["W5_L"], [m.peek(g["W5_L"] + i) for i in range(2 * g["W5_M"])])]
            rows.append((c.boss.hp if c.boss else 0, m.peek("W7_N"), m.peek("sp_idx")))
            now = {(q.slot, q.type): q.x for q in c.objs if q.type in self.P.TARGET}
            seen.intersection_update(now)
            new = [k for k, x in now.items() if on_the_window(x, c.cam) and k not in seen]
            seen.update(new)
            dead.append(not rows[-1][0])
            if dead[-1]:
                late.extend((n, *k) for k in new)
            return c.ed == 3 and sum(dead) > 200
        self.keep = None
        self.play(m, 3000, each, lambda c, n: c.fight(n) if c.ed == 2 else "")
        return rows, late

    def test_who_waits_comes_in_until_he_is_nearly_done(self):
        last, n = self.f["B5_LAST"], self.at["quiet"].peek("st_sn")
        rows, late = self.fight(self.at["quiet"].clone())
        self.assertEqual(rows[-1][0], 0)
        before, after = [r for r in rows if r[0] > last], [r for r in rows[1:] if r[0] <= last]
        self.assertGreater(before[0][1] - before[-1][1], 3, "nobody has come in during his fight")
        self.assertGreater(before[-1][1], 0, "the queue was empty before he had so little left: nothing seen of its closing")
        self.assertEqual({r[1:] for r in after}, {(0, n)})
        self.assertEqual(late, [])
        rows, late = self.fight(self.at["quiet"].clone(), True)             # (the same with the queue never closed)
        self.assertNotEqual({r[1:] for r in rows if r[0] <= last}, {(0, n)})
        self.assertNotEqual(late, [])


@unittest.skipUnless(PRE and SIM, "no build with round 7's boss's wait, no C compiler or no numpy")
class Pictures(unittest.TestCase):
    def crowded(self, patch=None):
        """the judge over the fight of a player who shot nobody on the way and stood still at the point: (the check, {who lost lines of his sprites to a full line: in how many pictures})"""
        import numpy as np
        import r7pix
        from r7pilot import Course
        who = {}

        class Lost(r7pix.Check):
            def table7(self, p, objs, cam, blink, nhud, back):
                real, exp, ns = super().table7(p, objs, cam, blink, nhud, back)
                n, at, lost = np.zeros(256, int), 0, set()
                for i, (y, _, _, a) in enumerate(np.frombuffer(bytes(p.e(0x3400, 4 * ns)), np.uint8).reshape(-1, 4).astype(int)):
                    rows = (y + 1 + np.arange(16)) & 255
                    n[rows] += 1
                    if i < nhud or a & 0x10:
                        continue
                    if at < len(exp) and (n[rows[rows < 212]] > 16).any():
                        o = exp[at][5]
                        lost.add(self.kind(objs[o][0]) + " behind him" * bool(back[o]))
                    at += 1
                for k in lost:
                    who[k] = who.get(k, 0) + 1
                return real, exp, ns

        class Still(Course):
            def step(self):
                return self.go_to(self.n, 3000, "punch") if not self.ed else "" if self.ed == 1 else self.fight(self.n) or ""
        c = Lost(PRE)
        if patch:
            patch(c.build)
        c.course("clear", 1376, pilot=Still)                                # (he is made at tick 1376)
        return c, who

    def men(self, who):
        return {k: v for k, v in who.items() if k in ("$01", "$02", "$08", "$0F", "$1C", "$1D", "$2B", "ROBOT", "RoboCop")}

    def test_a_fight_in_which_people_come_in(self):
        c, who = self.crowded()
        self.assertEqual([q[:4] for q in c.res if q[3]], [])
        self.assertEqual((dict(c.err), c.lg.notes), ({}, ""))
        self.assertGreater(len(c.res), 400)
        for what in "$02", "$08", "robot", "lob", "the boss":
            self.assertGreater(c.seen[what], 20, what)
        self.assertEqual(self.men(who), {})

    @unittest.skipUnless(PRE and Path(PRE + ".far46.labels").exists() and "b7_slt" in labels(PRE + ".far46.labels"), "a build in which somebody gives way beside the boss")
    def test_without_the_room_kept_free(self):
        lab = labels(PRE + ".far47.labels")

        def none(b):
            at = lab["FAR47_BANK"] * 8192 + lab["g5bb"] - 0xA000 - 3
            self.assertEqual(bytes(b.buf[at:at + 3]), bytes((0xC6, lab["G5_B5R"], 0x77)))
            b.buf[at + 1:at + 2] = b"\0"
        self.assertNotEqual(self.men(self.crowded(none)[1]), {})


if __name__ == "__main__":
    unittest.main()
