"""Step oc4 (2026-12-23): round 8 (OMNI's own building, the code's map 6) by the arcade's rules with its whole crowd in. Every check here is also given a wrong input, and must refuse it.

- the crowd's gate (msx/v9k/v9gate8.inc) on a moment of a course: what it counts on each floor: the HUD's bottom group by the one routine that names it, RoboCop, the lift's cage, the widest of the
  floor's pickups that is not gone, everybody of that floor by type and state, wherever the camera is, and nobody of another floor;
- a course up the whole building without a shot: whoever has waited comes in out of the window or while his floor is out of it, never inside; what stays on a line (the HUD, RoboCop, the cages, the
  crowd) passes the V9990's 16 sprites in few ticks; the arcade's 20 places for the enemies' shots and the robots' bombs together are never passed;
- a robot's tick is the arcade's: its boxes, its marks for weapons 2 and 3 by its own place in the crowd, its count of ticks in a byte that no other map writes;
- with MAME's keys (step oc1's runs, $JY_RUNS8, else ~/msxports-work/v9k/oc1_runs/mame; skipped without them) and the gate off: RoboCop, the camera, everybody of the crowd, every shot, every bomb,
  the hits on him and the points on the arcade's ticks up to the last fight, the bars' green and their explosions (tools/v9k/oc4/r8cmp.py; docs/V9990_PLAN.md, OC4)."""
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools/v9k/sim"), str(ROOT / "tools/v9k/oc2")]
from test_eq1w import labels, newest  # noqa: E402

RUNS = Path(os.environ.get("JY_RUNS8") or Path.home() / "msxports-work/v9k/oc1_runs/mame")
PRE = newest()
FAR = labels(PRE + ".far51.labels") if PRE and Path(PRE + ".far51.labels").exists() else {}
if "g8_cnt" not in FAR:
    PRE = None                                                              # (a build from before this step)
SIM = (shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")) and importlib.util.find_spec("numpy")
PAGE = int(re.search(r"(?m)^RS5_43:\s+equ\s+(\w+)h", (ROOT / "msx/v9k/v9rul8.inc").read_text())[1], 16)      # how much lower FAR51's code runs in the rules' page
FLOORS = (1247, 1135, 1007, 879, 751, 623)
EMPTY = {1: 9, 2: 9, 3: 9, 4: 6, 5: 6, 6: 6}                                # an empty floor in the walk: POWER's five are sprites on 1F to 3F alone (step oc7)
PICKUPS = {3: ((0, 3),), 4: ((1, 4), (2, 4)), 6: ((3, 2), (4, 4))}          # by floor: the solids on people's lines, (number, sprites a line)


def at(name, bank=51):
    """a label's place in the ROM"""
    f = FAR if bank == 51 else labels(f"{PRE}.far{bank}.labels")
    return labels(PRE + ".labels")[f"FAR{bank}_BANK"] * 8192 + f[name] - 0xA000


@unittest.skipUnless(PRE and SIM, "no build with round 8's crowd, no C compiler or no numpy")
class Count(unittest.TestCase):
    """g8_cnt: C = the sprites on the lines of a floor's feet, as they will be when RoboCop is on it"""

    @classmethod
    def setUpClass(cls):
        import machine
        import r8pilot
        cls.M, cls.P = machine, r8pilot
        cls.b = b = machine.Build(PRE)
        cls.g = g = {**FAR, **b.g}
        m = machine.Machine(b, 0)
        m.run(until=8.0)
        machine.enter(m, 8)
        c = r8pilot.Course8(m, "quiet")
        cls.q = []
        m.stop_at(FAR["g8a5"] - PAGE, None, lambda q: cls.q.append(q.clone()) if not cls.q else False)
        c.play(limit=400)
        cls.slots = [g["sl_blk"] + g["SL_LEN"]] + [g[a] + i * g["SL_LEN"] for a, n in (("XG_A", "XS_N2"), ("XS_BB", "XS_N2B"), ("XG_C", "XG_NC")) for i in range(g[n])]

    def count(self, floor, *pokes, cam=300, fight=0, rom=()):
        """C at g8_cnt's end, with nobody in and every pickup gone, but for POKES"""
        q, g = self.q[0].clone(), self.g
        q.br = {}
        for a in self.slots:
            q.poke(a, 0)
        for i in range(5):
            q.poke(g["H_BLK"] + g["SDO_ST"] + i, 0)
        q.poke(g["XG_SD"], 99)
        q.poke("ED_PH", fight)
        q.poke("cam_x", cam & 255, cam >> 8)
        q.poke(g["G8_FY"], FLOORS[floor - 1] & 255, FLOORS[floor - 1] >> 8)
        q.poke(g["G8_FB"], 1 << floor - 1)
        for a, *v in pokes:
            q.poke(a, *v)
        q.stop_at(FAR["g8a5"] + 3 - PAGE)
        self.assertIsNotNone(q.run(0.1))
        return q.L.m_get(q.m, 10) & 255

    def man(self, k, type_, x, y, dead=0, act=0):
        g, a = self.g, self.slots[k]
        o = {n: g["en_" + n] - g["en_on"] for n in ("type", "x", "y", "dead", "act")}
        return [(a, 1), (a + o["type"], type_), (a + o["x"], x & 255, x >> 8), (a + o["y"], y & 255, y >> 8), (a + o["dead"], dead), (a + o["act"], act)]

    def test_there_was_such_a_moment(self):
        self.assertEqual(len(self.q), 1)
        self.assertGreaterEqual(len(self.slots), 21)

    def test_an_invulnerable_build_has_room_too(self):
        """its fixed code is 2 bytes longer, so the second image of the gate's code stands 2 bytes nearer to what follows it (it stopped the assembler on 9d379f70); the first one moves with its end"""
        g = labels(PRE + ".labels")
        self.assertLessEqual(FAR["J6_AT"] + FAR["j6_end"] - FAR["j6_img"] + 2, FAR["T5_AT"])
        self.assertLessEqual(FAR["J5_AT"] + FAR["j5_end"] - FAR["j5_img"], g["en_emit"])

    def test_an_empty_floor(self):
        """five of the HUD's, two of RoboCop's, two of the cage's; on 1F the cage only from the camera 401 on; from 4F on none of the HUD's (step oc7), so that RoboCop's widest lines count, four, with
        the cage's; seven of the HUD's in the fight, on every floor"""
        for f in range(1, 7):
            self.assertEqual(self.count(f), EMPTY[f], f)
            self.assertEqual(self.count(f, fight=2), 11, f)
        self.assertEqual([self.count(1, cam=c) for c in (0, 144, 145, 256)], [7, 7, 9, 9])
        self.assertEqual(self.count(2, cam=0), 9)

    def test_the_huds_one_place(self):
        """g8_hub alone says how many sprites the HUD takes on those lines, RoboCop's with them: in the fight 9, on 4F to 6F in the walk 4, on 1F to 3F 7: whoever draws a part of it elsewhere changes it
        there"""
        text = (ROOT / "msx/v9k/v9gate8.inc").read_text()
        body = "\n".join(ln.split(";")[0] for ln in text.splitlines())
        self.assertEqual(len(re.findall(r"\bg8_hub\b", body)), 1)            # (its label: the count's own beginning)
        self.assertEqual(len(re.findall(r"\bED_PH\b", body)), 1)
        k, h = at("g8_hub"), FAR["g8_hub"] - PAGE
        rom = Path(PRE + ".rom").read_bytes()
        self.assertEqual([rom[k + i:k + i + 2] for i in (5, 9, 14, 18)], [b"\x0E\x09", b"\x0E\x04", b"\xFE\x08", b"\x0E\x07"])      # (ld c,9; ld c,4; cp 8: the floor's bit; ld c,7)
        self.assertEqual([self.count(3, (h + 19, n)) for n in (7, 6, 4, 0)], [9, 8, 6, 2])                          # (changed in the rules' page, where it runs)
        self.assertEqual([self.count(4, (h + 10, n)) for n in (7, 4, 0)], [9, 6, 2])
        self.assertEqual([self.count(5, (h + 6, n), fight=2) for n in (9, 4)], [11, 6])
        self.assertEqual([self.count(f, (h + 15, 16)) for f in (3, 4, 5)], [9, 9, 6])                               # (4F as a lower floor)

    def test_the_pickups(self):
        """the widest of the floor's, wherever he and the camera are, while it is there or still to come; none once it is taken"""
        g = self.g
        for f in range(1, 7):
            for number, wide in PICKUPS.get(f, ()):
                there = (g["H_BLK"] + g["SDO_ST"] + number, 1)
                self.assertEqual([self.count(f, there, cam=c) for c in (0, 300, 512)], [EMPTY[f] + wide] * 3, (f, number))
                self.assertEqual(self.count(f, (g["XG_SD"], number + 1)), EMPTY[f] + max(w for n, w in PICKUPS[f] if n >= number), (f, number))      # (not come yet)
                self.assertEqual(self.count(f, (g["XG_SD"], number + 2)), EMPTY[f] + max([w for n, w in PICKUPS[f] if n > number] or [0]), (f, number))
                for other in set(range(1, 7)) - {f}:
                    self.assertEqual(self.count(other, there), EMPTY[other], (other, number))

    def test_everybody_of_the_floor(self):
        """a dome robot wherever it is, two, four with its flame; a person near the window two, four as he falls and lies; the other floors' not at all"""
        cam = 300 + 256
        for f, y in enumerate(FLOORS, 1):
            e = EMPTY[f]
            for k in (0, 5, len(self.slots) - 1):
                for x in (cam - 200, cam + 100, cam + 500):
                    self.assertEqual([self.count(f, *self.man(k, 0x1C, x, y, act=a)) for a in (2, 3, 4, 5, 6)], [e + 2, e + 2, e + 2, e + 4, e + 2], (f, k, x))
                for t in (0x01, 0x02, 0x0F, 0x1D, 0x2B):
                    self.assertEqual([self.count(f, *self.man(k, t, x, y)) for x in (cam - 80, cam - 40, cam + 100, cam + 300, cam + 340)], [e, e + 2, e + 2, e + 2, e], (f, k, t))
                    self.assertEqual(self.count(f, *self.man(k, t, cam + 100, y - 20, dead=1)), e + 4)
            self.assertEqual([self.count(f, *self.man(3, 0x1C, cam, y + d)) for d in (-57, -56, 0, 55, 56)], [e, e + 2, e + 2, e + 2, e], f)
        crowd = [p for k, (t, x) in enumerate(((0x1C, 0), (0x1C, 900), (0x01, cam + 50), (0x2B, cam + 60))) for p in self.man(k, t, x, 1007)]
        self.assertEqual((self.count(3, *crowd), self.count(2, *crowd), self.count(3, *self.man(9, 0x1C, 500, 1135))), (17, 9, 9))


@unittest.skipUnless(PRE and SIM, "no build with round 8's crowd, no C compiler or no numpy")
class Crowd(unittest.TestCase):
    """the whole way up without a shot, in the small machine"""

    @classmethod
    def setUpClass(cls):
        import machine
        import r8pilot
        sys.path.insert(0, str(ROOT / "tools/v9k/oc4"))
        cls.M, cls.P = machine, r8pilot

    def course(self, mode="quiet", patch=(), limit=12000, left=()):
        """the course's figures, a tick at a time. "down": the way up without a shot, and in the fight down again to 5F. LEFT: people, (type, y), put alive into the crowd's slots in the tick that makes the
        two big robots: they go back to the gate's list (msx/v9k/v9hud8.asm m8_bck; tests/test_oc7.py Again)"""
        import r8rows
        b = self.M.Build(PRE)
        for a, v in patch:
            b.buf[a] = v
        g = b.g
        m = self.M.Machine(b, 0)
        m.run(until=8.0)
        self.M.enter(m, 8)
        c = self.P.Course8(m, "quiet" if mode == "down" else mode)
        if mode == "down":
            c.legs[-1:] = [c.lift(6, "D"), c.lift(5, "D"), c.stand(60)]
        todo = list(left)

        def alive(q):
            for k, (t, y) in enumerate(todo):
                a = g["sl_blk"] + (k + 1) * g["SL_LEN"] if not k else FAR["XG_A"] + (k - 1) * g["SL_LEN"]
                for n, *v in (("on", 1), ("type", t), ("y", y & 255, y >> 8), ("dead", 0)):
                    q.poke(a + g["en_" + n] - g["en_on"], *v)
            todo.clear()
            return False
        if left:
            m.stop_at(labels(PRE + ".far53.labels")["m8_bck"], g["FAR53_BANK"], alive)
        s = r8rows.Watch(m, c)
        old = c.read

        def read():
            old()
            s.tick()
        c.read = read
        s.over = c.play(limit=limit)
        s.notes, s.course = m.notes(), c
        self.assertIn("en_on", g)
        self.assertEqual(todo, [])
        return s

    def right(self):
        """the way up on the ROM as it is, once"""
        if "way_up" not in Crowd.__dict__:
            Crowd.way_up = self.course()
        return self.way_up

    def test_the_way_up(self):
        s = self.right()
        self.assertTrue(s.over, s.course.log[-1])
        self.assertFalse(s.notes)
        self.assertEqual(s.faults, [])
        self.assertGreater(len(s.waited), 8)                                 # (somebody waits on most floors)
        self.assertGreater(s.came, 4)
        self.assertGreater(s.ticks, 3000)
        self.assertLess(s.over16 / s.ticks, 0.015, s.where)                  # (three bodies at once on 1F)
        self.assertLessEqual(s.places, 20)
        self.assertGreater(s.places, 15)

    def test_a_door_inside_the_window_is_told(self):
        """a dome robot of 5F, left alive as the big robots came, comes in again at the window's edge when RoboCop is back on his floor. The gate's places at the two edges, -16 and 272, put to 128: he
        stands in the middle of the picture"""
        rom, k = Path(PRE + ".rom").read_bytes(), at("g5_way") + 3
        self.assertEqual((rom[k:k + 3], rom[k + 7:k + 10]), (b"\x11\xF0\x00", b"\x11\x10\x02"))              # (ld de,256+G5_LX; ld de,256+G5_RX: the port's camera is the arcade's less 256)
        s = self.course("down", left=[(0x1C, 751)])
        self.assertTrue(s.over, s.course.log[-1])
        self.assertIn(57, s.waited)                                          # (m8_bck's record for him)
        self.assertEqual(s.faults, [])
        t = self.course("down", [(k + 1, 0x80), (k + 2, 0x01), (k + 8, 0x80), (k + 9, 0x01)], left=[(0x1C, 751)])
        self.assertEqual((t.came, len(t.faults)), (s.came, 1), t.faults)
        self.assertIn("record 58 ($1C)", t.faults[0])

    def test_without_the_gates_room(self):
        """cp 15 put to cp 99: everybody in at once, as in the arcade. The lines that what stays there fills beyond the V9990's 16 are more, and on floors where the gate lets none come about (on 4F to 6F
        the crowd has the HUD's five: step oc7)"""
        k = Path(PRE + ".rom").read_bytes().index(b"\xFE\x0F\xD2", at("g8a6"))
        self.assertLess(k, at("g8a6") + 8)
        s, t = self.right(), self.course(patch=[(k + 1, 99)])
        self.assertEqual(s.ticks, t.ticks)                                   # (the same way, tick by tick)
        self.assertEqual((set(s.where), set(t.where)), ({1}, {1, 2, 3}))
        self.assertGreater(t.over16, 2 * s.over16)
        self.assertGreater(len(s.waited & s.shown), 8)
        self.assertEqual(t.waited & t.shown, set())                          # (nobody of a floor on the window waits any more)

    def test_more_places_are_told(self):
        """the robots' bombs without the shared count (cp 20 in msx/far27.asm dbm_ct6 put to cp 99)"""
        k = Path(PRE + ".rom").read_bytes().index(b"\xFE\x14\xC9", at("dbm_ct6", 27))
        self.assertLess(k, at("dbm_ct6", 27) + 60)
        s = self.course(patch=[(k + 1, 99)])
        self.assertGreater(s.places, 20)


# a recording of MAME's played by its keys, the crowd's gate off: the ticks up to which his place, his state and the camera are the arcade's, how many object-ticks of the crowd at the most are not the
# same, the port's hits on him and how many of them are on MAME's tick, the points, the shot-ticks that are the same by type (4 the robots' bombs)
FIGURES = {"n8t": (4582, 5, (171, 168), 16000, {1: 31, 2: 176, 3: 26, 4: 1626, 5: 11336}), "n8u": (3315, 5, (224, 223), 9800, {1: 78, 2: 62, 3: 26, 4: 5820, 5: 11860}),
           "n8l": (4993, 5, (219, 216), 6800, {1: 96, 2: 129, 3: 56, 4: 7167, 5: 19918})}


@unittest.skipUnless(PRE and SIM and all((RUNS / r / "trace.txt").exists() for r in FIGURES), "no build with round 8's crowd, or not step oc1's runs of MAME")
class Arcade(unittest.TestCase):
    def play(self, pre, run):
        r = subprocess.run([sys.executable, str(ROOT / "tools/v9k/oc4/r8cmp.py"), pre, run, "--loss", "--shots", "--score", "--show", "0"], capture_output=True, text=True, timeout=300,
                           env={**os.environ, "JY_RUNS": str(RUNS)})
        self.assertEqual(r.returncode, 0, r.stderr[-800:])
        return r.stdout

    def wrong(self, t, ticks, off, hits, points, shots):
        """what of the figures a comparison does not come up to"""
        got = [int(v) for v in re.search(r"ticks 1-(\d+) of (\d+); his place or state differs at (\d+),.*; the camera at (\d+),", t).groups()]
        n, same, extra = (int(v) for v in re.search(r"all: (\d+), same (\d+) .*extra (\d+)", t).groups())
        lost = [int(v) for v in re.search(r"MAME \d+ ticks, the port (\d+); on the same tick (\d+)", t).groups()]
        ours = {int(a): int(b) for a, b in re.findall(r"shots of type (\d+): \d+ shot-ticks in MAME, same (\d+)", t)}
        pay = int(re.search(r"gains, \d+; the port \d+, (\d+)", t)[1])
        return [k for k, bad in (("place", got != [ticks, ticks, 0, 0]), ("crowd", n - same + extra > off), ("hits", tuple(lost) != hits), ("points", pay != points),
                                 ("shots", any(ours.get(k, 0) < v for k, v in shots.items()))) if bad]

    def test_the_recordings(self):
        for r, f in FIGURES.items():
            self.assertEqual(self.wrong(self.play(PRE, r), *f), [], r)

    def bars(self, pre):
        r = subprocess.run([sys.executable, str(ROOT / "tools/v9k/oc4/r8cmp.py"), pre, "n8t", "--bars"], capture_output=True, text=True, timeout=300, env={**os.environ, "JY_RUNS": str(RUNS)})
        self.assertEqual(r.returncode, 0, r.stderr[-800:])
        return [int(v) for v in re.findall(r"\d+", r.stdout.split(":", 1)[1])]

    def test_the_bars(self):
        """a bar that his punch leaves alive is green for two pictures, and its end's explosion begins on the arcade's tick (on two of the run's three floors every picture of it is on its tick:
        on the third the arcade's table had a free place before the bar's)"""
        self.assertEqual(self.bars(PRE), [6, 6, 6, 3, 3, 3, 2])

    def test_a_bar_green_for_one_picture_is_told(self):
        """the count as every other round has it, 2, where round 8's bars have their tick before it is counted down"""
        flt = labels(PRE + ".labels")["m3_flt"]
        rom = bytearray(Path(PRE + ".rom").read_bytes())
        k = rom.index(bytes((0x3E, 3, 0x32, flt & 255, flt >> 8)), at("m3_bfl", 52))
        self.assertLess(k, at("m3_bfl", 52) + 20)
        rom[k + 1] = 2
        with tempfile.TemporaryDirectory() as d:
            for p in Path(PRE).parent.glob(Path(PRE).name + ".*labels"):
                (Path(d) / p.name).symlink_to(p)
            (Path(d) / (Path(PRE).name + ".rom")).write_bytes(rom)
            self.assertEqual(self.bars(str(Path(d) / Path(PRE).name))[:3], [6, 3, 3])

    def test_the_old_box_of_the_robots_is_told(self):
        """the dome robots with the MSX2 edition's box, 60 px tall instead of 32"""
        k = Path(PRE + ".rom").read_bytes().index(bytes((1, 0, -16 & 255, 8, 16)), at("tbx1c", 52))
        self.assertLess(k, at("tbx1c", 52) + 8)
        with tempfile.TemporaryDirectory() as d:
            for p in Path(PRE).parent.glob(Path(PRE).name + ".*labels"):
                (Path(d) / p.name).symlink_to(p)
            rom = bytearray(Path(PRE + ".rom").read_bytes())
            rom[k + 2], rom[k + 4] = -30 & 255, 30
            (Path(d) / (Path(PRE).name + ".rom")).write_bytes(rom)
            bad = self.wrong(self.play(str(Path(d) / Path(PRE).name), "n8u"), *FIGURES["n8u"])
        self.assertTrue({"hits", "crowd"} & set(bad), bad)


if __name__ == "__main__":
    unittest.main()
