"""Step ot4 (2026-12-24): round 9 (the OMNI tower, the code's map 7) by the arcade's rules with its whole crowd, and the crowd's gate (msx/v9k/v9gate9.inc). Every check here is also given a wrong
input, and must refuse it.

- the gate's sum on a moment of the climb: the seven sprites that stand on every full line, the floor's pickups and its crate as the pickup that comes out of it, everybody of that floor and who is
  thrown off through it; at most three men, however thin the line;
- the poses of those who die: a man lies where there is room, in the room of the body that has lain longest, else he stays bent; who is thrown off goes where a full line has no room for him;
- the time that a doorway's thug has waited is off his delay;
- a course up the tower without a shot: no line of people over the V9990's 16 sprites, nobody lost, nobody made twice, whoever has waited comes in at his door or out of the window;
- with MAME's keys (step ot1's runs, $OT_RUNS, else ~/msxports-work/v9k/ot1_runs/mame; skipped without them) and the gate off: RoboCop and the camera the arcade's in every tick, the crowd's
  object-ticks too but for one in a hundred (tools/v9k/ot4/r9cmp.py; docs/V9990_PLAN.md, OT4)."""
import importlib.util
import os
import shutil
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools/v9k/sim"), str(ROOT / "tools/v9k/ot2"), str(ROOT / "tools/v9k/ot4")]
from test_eq1w import labels, newest  # noqa: E402

RUNS = Path(os.environ.get("OT_RUNS") or Path.home() / "msxports-work/v9k/ot1_runs/mame")
PRE = newest()
FAR = labels(PRE + ".far51.labels") if PRE and Path(PRE + ".far51.labels").exists() else {}
if "g9_cnt" not in FAR:
    PRE = None                                                              # (a build from before this step)
SIM = (shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")) and importlib.util.find_spec("numpy")
FLOORS = {1: 1759, 3: 1519, 4: 1391, 5: 1263, 6: 751}                       # those that can be full; their bits in this order
SOLIDS = {0: (3, 3), 1: (4, 2), 2: (5, 3), 3: (5, 3), 4: (5, 3), 7: (6, 3), 8: (6, 3)}      # (floor, the gate's sprites a line)
COMES = (0, 1, 2, 3, 5, 7)                                                  # the arcade's list, as the port's objects


def at(name, bank=51):
    """a label's place in the ROM"""
    return labels(PRE + ".labels")[f"FAR{bank}_BANK"] * 8192 + FAR[name] - 0xA000


@unittest.skipUnless(PRE and SIM, "no build with round 9's gate, no C compiler or no numpy")
class Moment(unittest.TestCase):
    """the climb held where the gate counts for a man and for a robot, and where the poses begin"""

    @classmethod
    def setUpClass(cls):
        import machine
        import r9pilot
        cls.b = b = machine.Build(PRE)
        cls.g = g = {**FAR, **b.g}
        cls.bank = g["FAR51_BANK"]
        m = machine.Machine(b, 0)
        m.run(until=8.0)
        machine.enter(m, 9)
        c, cls.q = r9pilot.Course9(m, "quiet"), {}

        def held(q, what):
            if what == "count":
                what = "robot" if q.peek(q.L.m_get(q.m, 15)) == 0x1C else "man"
            if what not in cls.q:
                cls.q[what] = q.clone()
            return False
        m.stop_at(FAR["g9k1"], cls.bank, lambda q: held(q, "count"))
        m.stop_at(FAR["r9_ps"], cls.bank, lambda q: held(q, "poses"))
        c.play(limit=900)
        cls.slots = [g["sl_blk"] + g["SL_LEN"]] + [g[a] + i * g["SL_LEN"] for a, n in (("XG_A", "XS_N2"), ("XS_BB", "XS_N2B"), ("XG_C", "XG_NC")) for i in range(g[n])]
        cls.f = {n: g["en_" + n] - g["en_on"] for n in ("type", "x", "y", "frame", "dead", "dstep", "dtick", "act")}

    def new(self, what, people=(), solids=(), sd=99, cam=(0, 1024)):
        """a copy of the moment with these PEOPLE alone (type, x, y, more fields), these SOLIDS there, the arcade's list read up to SD, the port's camera"""
        q, g = self.q[what].clone(), self.g
        q.br = {}
        for a in self.slots:
            q.poke(a, 0)
        for k, (t, x, y, *more) in enumerate(people):
            a = self.slots[(5 * k + 1) % len(self.slots)]
            for n in self.f:
                q.poke(a + self.f[n], 0)
            for n, v in (("type", t), ("x", x & 255), ("y", y & 255), *(more[0].items() if more else ())):
                q.poke(a + self.f[n], v)
            q.poke(a + self.f["x"] + 1, x >> 8)
            q.poke(a + self.f["y"] + 1, y >> 8)
            q.poke(a, 1)
        for i in range(9):
            q.poke(g["H_BLK"] + g["SDO_ST"] + i, i in solids)
        q.poke(g["XG_SD"], sd)
        q.poke("cam_x", cam[0] & 255, cam[0] >> 8 & 255)
        q.poke("cam_y", cam[1] & 255, cam[1] >> 8)
        return q

    def count(self, floor, people=(), solids=(), sd=99, who="man", rom=()):
        """(the sprites on the line with him, the men with him, is he let in?)"""
        q, g = self.new(who, people, solids, sd), self.g
        y = FLOORS[floor]
        q.poke(g["G8_FY"], y & 255, y >> 8)
        q.poke(g["G8_FB"], 1 << list(FLOORS).index(floor))
        no, end = FAR["g9k1"] + 4, FAR["g9k1"] + 3
        q.stop_at(end)
        self.assertEqual(q.run(0.1), end)
        s = q.peek(g["G9_SUM"]), q.peek(g["G9_WHO"]) + (who == "man")
        for a in (no, FAR["g9un"] + 3, FAR["g9on"] + 7):
            q.stop_at(a)
        return *s, q.run(0.1) != no

    def poses(self, people, solids=(), cam=(0, 1024)):
        """each one's pose after the crowd's turn, None: gone"""
        q = self.new("poses", people, solids, cam=cam)
        q.stop_at("rp_tick")
        self.assertEqual(q.run(0.1), self.g["rp_tick"])
        a = [self.slots[(5 * k + 1) % len(self.slots)] for k in range(len(people))]
        return [q.peek(v + self.f["frame"]) if q.peek(v) else None for v in a]


class Sum(Moment):
    """g9_cnt"""

    def test_there_were_such_moments(self):
        self.assertEqual(set(self.q), {"man", "robot", "poses"})
        self.assertEqual(len(self.slots), 22)

    def test_an_empty_floor(self):
        """POWER's five, RoboCop's two, his own two"""
        for f in FLOORS:
            self.assertEqual(self.count(f), (9, 1, True), f)
            self.assertEqual(self.count(f, who="robot"), (9, 0, True), f)

    def test_the_solids(self):
        """a pickup while it is there, a crate as the pickup that comes out of it, and both while they are still to come"""
        for f in FLOORS:
            for n, (of, wide) in SOLIDS.items():
                self.assertEqual(self.count(f, solids=[n])[0], 9 + wide * (of == f), (f, n))
            for sd in range(f > 4, len(COMES) + 1):                          # (3F's clip, the list's first, has come before anybody of 5F asks)
                want = 9 + sum(SOLIDS[n][1] for n in COMES[sd:] if SOLIDS.get(n, (0, 0))[0] == f)
                self.assertEqual(self.count(f, sd=sd)[0], want, (f, sd))
        self.assertEqual(self.count(5, solids=[2, 3]), (15, 1, True))
        self.assertEqual(self.count(5, solids=[2, 4]), (15, 1, True))

    def test_everybody_of_the_floor(self):
        """two each wherever he is, on that floor alone; a robot no more once it is killed; who is thrown off from 216 px above it until his picture is through, 64 px below"""
        for f, y in FLOORS.items():
            for x in (100, 384, 700):
                self.assertEqual(self.count(f, [(0x01, x, y)]), (11, 2, True))
                self.assertEqual(self.count(f, [(0x1D, x, y, {"dead": 1})]), (11, 2, True))
                self.assertEqual(self.count(f, [(0x1C, x, y)]), (11, 1, True))
                self.assertEqual(self.count(f, [(0x1C, x, y, {"dead": 1})]), (9, 1, True))
            for other in set(FLOORS) - {f}:
                self.assertEqual(self.count(other, [(0x01, 384, y)]), (9, 1, True), (f, other))
            self.assertEqual([self.count(f, [(0x01, 384, y + d)])[0] for d in (-57, -56, 0, 55, 56)], [9, 11, 11, 11, 9])
            self.assertEqual([self.count(f, [(0x02, 384, y + d, {"dead": 1})])[0] for d in (-217, -216, 0, 63, 64)], [9, 11, 11, 11, 9])

    def test_who_is_let_in(self):
        """sixteen on a line, and three men on a floor"""
        men = lambda n, y: [(0x01, 300 + 40 * k, y) for k in range(n)]                                                             # noqa: E731
        robots = lambda n, y: [(0x1C, 300 + 40 * k, y) for k in range(n)]                                                          # noqa: E731
        self.assertEqual([self.count(4, men(n, 1391), [1]) for n in range(4)], [(11, 1, True), (13, 2, True), (15, 3, True), (17, 4, False)])
        self.assertEqual([self.count(4, men(n, 1391))[1:] for n in (2, 3)], [(3, True), (4, False)])       # (the pickup taken: 15 on the line, but four men)
        self.assertEqual([self.count(3, men(n, 1519), [0]) for n in (2, 3)], [(16, 3, True), (18, 4, False)])
        self.assertEqual(self.count(5, men(1, 1263), [2, 3], who="robot"), (17, 1, False))
        self.assertEqual(self.count(5, men(1, 1263), [2], who="robot"), (14, 1, True))
        self.assertEqual(self.count(6, robots(2, 751), [7]), (16, 1, True))
        self.assertEqual(self.count(6, robots(3, 751), [7]), (18, 1, False))
        self.assertEqual(self.count(4, men(3, 1391), who="robot"), (15, 3, True))                           # (a robot has no arms to lift)


class Poses(Moment):
    """r9_ps: (type, x, y, {dead, the step of his script, its ticks left, the pose})"""
    FALLS = {"dead": 1, "dstep": 3, "dtick": 16, "frame": 12}                                              # (a thug's first tick on the floor)

    def lies(self, left, **k):
        return {**self.FALLS, "dtick": left, **k}

    def test_he_lies_down_where_there_is_room(self):
        self.assertEqual(self.poses([(0x01, 384, 1391, self.FALLS)]), [12])
        self.assertEqual(self.poses([(0x1D, 384, 1391, {**self.FALLS, "dstep": 4})]), [12])
        self.assertEqual(self.poses([(0x01, 384, 1391, {"dead": 1, "dstep": 1, "dtick": 1, "frame": 10})]), [10])
        self.assertEqual(self.poses([(0x01, 384, 1391, {"dead": 1, "dstep": 2, "dtick": 3, "frame": 11})]), [11])

    def test_no_room_he_stays_bent(self):
        """5F with both its pickups in the view, RoboCop there: 7 + 3 + 3 + 4 are 17; one of them taken or out of the view, or the floor in the middle of the window, and he lies down, also later"""
        him = [(0x1D, 384, 1263, {**self.FALLS, "dstep": 4})]
        there = (0, 1263 - 36 - 203)
        self.assertEqual(self.poses(him, [2, 4], there), [11])
        self.assertEqual(self.poses(him, [2, 3], there), [12])                                              # (the crate itself is two)
        self.assertEqual(self.poses(him, [4], there), [12])
        self.assertEqual(self.poses(him, [2, 4], (40, there[1])), [12])
        self.assertEqual(self.poses(him, [2, 4], (0, 1263 - 36 - 75)), [12])
        bent = [(0x1D, 384, 1263, {"dead": 1, "dstep": 4, "dtick": 9, "frame": 11})]
        self.assertEqual((self.poses(bent, [2, 4], there), self.poses(bent, [4], there)), ([11], [12]))

    def test_the_body_that_has_lain_longest_makes_room(self):
        there = (0, 1391 - 36 - 203)
        two = [(0x01, 300, 1391, self.lies(9)), (0x01, 340, 1391, self.lies(4)), (0x01, 380, 1391, self.FALLS)]
        self.assertEqual(self.poses(two, [1], there), [None, None, 12])                                    # (7 + 2 + 4 + 4 are 17: both)
        self.assertEqual(self.poses(two, [], there), [12, None, 12])                                        # (7 + 4 + 4)
        self.assertEqual(self.poses(two, [], (0, 1391 - 36 - 75)), [12, None, 12])                          # (5 + 12 in the middle of the window)
        self.assertEqual(self.poses(two[1:], [], there), [12, 12])

    def test_who_is_thrown_off_goes_where_a_line_is_full(self):
        """thrown off 4F down through 3F's line, and off 3F up through 4F's"""
        men = lambda y: [(0x01, 300 + 40 * k, y) for k in range(3)]                                                                # noqa: E731
        fall = lambda y: (0x02, 420, y, {"dead": 1, "dstep": 2, "dtick": 254, "frame": 4})                                         # noqa: E731
        at3, at4 = (0, 1519 - 36 - 203), (0, 1391 - 36 - 15)
        self.assertEqual([self.poses([*men(1519), fall(1519 + d)], [0], at3)[3] for d in (-39, -38, 0, 63, 64)], [4, None, None, None, 4])
        self.assertEqual(self.poses([*men(1519), fall(1519)], [], at3)[3], 4)                               # (the pickup taken: 15)
        self.assertEqual(self.poses([*men(1391), fall(1438)], [1], at4)[3], None)
        self.assertEqual(self.poses([*men(1391), fall(1438)], [1], (0, 1391 - 36 - 75))[3], 4)              # (4F in the middle of the window)
        self.assertEqual(self.poses([*men(1391)[:2], fall(1438)], [1], at4)[2], 4)


@unittest.skipUnless(PRE and SIM, "no build with round 9's gate, no C compiler or no numpy")
class Climb(unittest.TestCase):
    """tools/v9k/ot4/r9wait.py's watch over whole courses"""

    def course(self, mode, *patch):
        import r9wait
        from machine import Build
        b = Build(PRE)
        for a, v in patch:
            b.buf[a] = v
        return r9wait.course(b, mode)

    def once(self, mode):
        d = Climb.__dict__.get("seen") or {}
        if mode not in d:
            d[mode] = self.course(mode)
            Climb.seen = d
        return d[mode]

    def test_without_a_shot(self):
        w = self.once("quiet")
        self.assertEqual(w.B, [])
        self.assertEqual(set(w.R), {9, 16, 17, 18, 23, 24, 32})              # 1F's fourth man, 4F's five of the door, 5F's robot
        self.assertLessEqual(max(r[4] for r in w.T.values()), 16)
        self.assertEqual(max(w.stood[y] for y in (1759, 1519, 1391, 1263)), 3)
        self.assertGreater(len(w.T), 2500)

    def test_the_arcades_whole_crowd_is_told(self):
        """the gate's sixteen and its three men put out of the way: its lines pass the sixteen"""
        rom, k = Path(PRE + ".rom").read_bytes(), at("g9n1")
        self.assertEqual((rom[k:k + 2], rom[k + 4:k + 6]), (b"\xFE\x04", b"\x3E\x10"))
        w = self.course("quiet", (k + 1, 99), (k + 5, 99))
        self.assertTrue(any("sprites on line" in s for s in w.B), w.B)

    def test_who_has_waited_comes_from_outside(self):
        """5F's robot, once its thrower is gone; with the gate's places at the window's edges put into its middle he is told"""
        rom, k = Path(PRE + ".rom").read_bytes(), at("g5_way") + 3
        self.assertEqual((rom[k:k + 3], rom[k + 7:k + 10]), (b"\x11\xF0\x00", b"\x11\x10\x02"))
        w = self.once("clear")
        self.assertEqual(w.B, [])
        self.assertIsNotNone(w.R[32][2])
        w = self.course("clear", (k + 1, 0x80), (k + 2, 0x01), (k + 8, 0x80), (k + 9, 0x01))
        self.assertTrue(any("record 32 comes in at" in s for s in w.B), w.B)

    def test_what_he_has_waited_is_off_his_delay(self):
        """4F's second to fifth thug have delays of 48 to 160 ticks behind their door; they have waited longer, and stand at it within its 20 ticks"""
        import r9wait
        seen = {}
        tick = r9wait.Watch.tick

        def look(w, n):
            tick(w, n)
            for i, q in w.was.items():
                if q[0] == 1 and q[2] == 1391 and q[1] == 359 and q[7] == 0xFF:
                    seen[i, n] = 1
        r9wait.Watch.tick = look
        try:
            w = self.course("clear")
        finally:
            r9wait.Watch.tick = tick
        came = [w.R[r][2] for r in (17, 18, 23, 24) if w.R[r][2]]
        self.assertGreater(len(came), 1)
        self.assertLess(len(seen), 4 * (len(came) + 1), sorted(seen))        # (a tick or two unseen each, not his delay)


@unittest.skipUnless(PRE and SIM and all((RUNS / r / "trace.txt").exists() for r in ("n9n", "n9q")), "no build with round 9's gate, or not step ot1's runs of MAME")
class Mame(unittest.TestCase):
    """the rules, everybody in at once: MAME's keys alone, his place never put right"""

    def test_tick_by_tick(self):
        import r9cmp
        for run, part in (("n9n", 0.98), ("n9q", 0.98)):
            tr = r9cmp.trace(run)
            lg = r9cmp.play(PRE, run, tr)
            ks = [n for n in sorted(lg.T) if n in tr]
            self.assertGreater(len(ks), 1500)
            self.assertEqual([n for n in ks if (lg.T[n]["x"], lg.T[n]["y"], lg.T[n]["st"]) != (tr[n]["x"], tr[n]["y"], tr[n]["st"])], [], run)
            self.assertEqual([n for n in ks if (lg.T[n]["cx"], lg.T[n]["cy"]) != (tr[n]["cx"], tr[n]["cy"])], [], run)
            s = r9cmp.r7cmp.compare(lg, tr, ks, r9cmp.TYPES)
            n, same = (sum(v[k] for v in s.values()) for k in ("ticks", "same"))
            self.assertGreater(same, part * n, run)
            late = {k + 1: v for k, v in tr.items()}                         # (a tick late, and it is told)
            self.assertNotEqual([n for n in ks if n in late and lg.T[n]["x"] != late[n]["x"]], [], run)


del Moment                                                                  # (the base alone has no tests)

if __name__ == "__main__":
    unittest.main()
