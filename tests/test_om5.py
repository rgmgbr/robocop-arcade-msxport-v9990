"""Step om5a (2026-12-22): round 7, the OMNI headquarters (the code's map 5): the boss's, the shots' and the bombs' last rules, and the crowd's gate by the round's
own figures. Every check here is also given a wrong input, and must refuse it.

- the boss's tables (his shots' places, his boxes, his death's explosions) are the arcade's own, read from the program when it is there;
- he comes 63 ticks after the street's end once nobody waits to come in, and not before (nor later than 663 ticks: tests/test_ck7c.py); whoever waits comes in at last at every
  place of the round (the gunmen of the windows, who have no ground at the view's edges, at their windows);
- his lob falls 0.25 a tick, 7 at most, and ends in an explosion with its sound; his death: 32 explosions with 32 sounds at the arcade's ticks and places, the same
  places whichever way he looks, his picture frame 1; no $1D for shots on him and on the spikes;
- a new life finds nothing in the air;
- the gate counts what the pictures have: each enemy's rows are not under what step om3's records of MAME's runs have on any line, and the HUD's are the sprites that
  stand in the sprite table with a score over 100,000;
- with MAME's keys (step om1's runs, $JY_RUNS; skipped without them): the boss, the hits on him, the shots and the bombs on the arcade's ticks, as nearly as the
  figures below say (tools/v9k/om4/r7cmp.py; docs/V9990_PLAN.md, OM5A)."""
import collections
import ctypes
import importlib.util
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools"), str(ROOT / "tools/v9k/sim"), str(ROOT / "tools/v9k/om2"), str(ROOT / "tools/v9k/om4")]
from test_eq1w import labels, newest  # noqa: E402

BUILD = Path(os.environ.get("BUILD") or ROOT / "build")
PROG = BUILD / "arcade" / "maincpu.bin"
RUNS = Path.home() / "msxports-work/v9k/om1_runs/mame"
PRE = newest()
if PRE and "J7_SQ" not in labels(PRE + ".labels"):
    PRE = None                                                              # (a build from before this step)
SIM = (shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")) and importlib.util.find_spec("numpy")
BOOM = ((0, 16), (24, 8), (-24, 8), (44, 12), (-44, 12), (8, -4), (-8, -4), (16, -24), (-16, -24), (0, 16), (24, 8), (-24, 8), (44, 12), (-44, 12), (0, -32), (16, -40),
        (-16, -40), (8, -4), (-8, -4), (0, -48), (20, -56), (-20, -56), (16, -24), (-16, -24), (0, -64), (12, -68), (-12, -68), (28, -72), (-28, -72), (0, -32),
        (16, -40), (-16, -40))                                              # $5206: his death's explosions from his feet
AFTER = (2, 2, 2, 2, 4, 2, 4, 2, 4, 2, 2, 2, 2, 4, 2, 2, 4, 2, 4, 2, 2, 4, 2, 4, 2, 2, 2, 2, 6, 2, 2, 4)                            # $50BC: the ticks after each, less one


def far(n, *names):
    f = labels(f"{PRE}.far{n}.labels")
    return [f[k] for k in names]


def rom(bank, a, n, signed=True):
    b = Path(PRE + ".rom").read_bytes()[bank * 8192 + a - 0xA000:][:n]
    return [v - 256 if signed and v > 127 else v for v in b]


@unittest.skipUnless(PRE and PROG.exists(), "no build with round 7's rules, or no arcade program (make images)")
class Tables(unittest.TestCase):
    """the arcade's program beside the ROM: the MSX2 edition has these tables at 80 % of the size"""

    def setUp(self):
        self.p = PROG.read_bytes()
        self.bank = far(26, "FAR26_BANK")[0] if "FAR26_BANK" in labels(PRE + ".far26.labels") else labels(PRE + ".labels")["FAR26_BANK"]

    def words(self, a, n):
        return list(struct.unpack_from(f">{n}h", self.p, a))

    def ours(self, name, n):
        return rom(self.bank, far(26, name)[0], n)

    def test_the_bosss_tables(self):
        w = self.words
        boxes = [w(a + 2, 4 * n) for a, n in ((0xD73A, 2), (0xD74C, 2), (0xD75E, 2))]
        touch = [[n + 1] + w(a + 2, 4 * (n + 1)) for a in (0xD196, 0xD1B0, 0xD1CA, 0xD1EC) for n in [w(a, 1)[0]]]
        their = {"b5_boom": w(0x5206, 64), "b5_dtab": [v & 255 for v in w(0x50BC, 32)],
                 "b5_shot": [struct.unpack_from("b", self.p, 0x6F92 + 4 * i + k)[0] for i in range(8) for k in (0, 1)],
                 "b5_lobt": [v - (40, 34)[i & 1] for i, v in enumerate(w(0xBE06, 16))],
                 "b5_bhd": sum(boxes, []), "b5_tch": sum(touch, [])}
        for name, t in their.items():
            self.assertEqual(self.ours(name, len(t)), t, name)
            self.assertNotEqual(self.ours(name, len(t)), [v * 4 // 5 for v in t], name)                         # (the MSX2 edition's)
        self.assertEqual(self.ours("b5_tchi", 4), [0, 13, 26, 43])
        self.assertEqual((their["b5_boom"], tuple(their["b5_dtab"])), ([v for q in BOOM for v in q], AFTER))    # (what Boss below asks for)


@unittest.skipUnless(PRE and SIM, "no build with round 7's rules, no C compiler or no numpy")
class Boss(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import machine
        import r7pilot
        cls.S, cls.P, cls.b = machine, r7pilot, machine.Build(PRE)
        g, cls.f = cls.b.g, cls.b.far(26)
        m = machine.Machine(cls.b, 0)
        m.run(until=8.0)
        machine.enter(m, 7)
        c, cls.asked, cls.seen = r7pilot.Course(m, "clear"), [], {}
        m.stop_at("sfx", fn=lambda q: cls.asked.append((c.n, q.L.m_get(q.m, 9))) and False)
        rd, cls.lock, cls.there = c.read, None, None

        def read():
            rd()
            for q in c.objs:
                if q.type == 2 and q.var == 1 and (q.slot, "in") not in c.seen_now:
                    cls.seen.setdefault((q.x, q.y), c.n)
            c.seen_now = {(q.slot, "in") for q in c.objs if q.type == 2 and q.var == 1}
            if c.ed == 2 and not cls.there:
                cls.there = m.clone()

        def the_end(q):                                                     # the tick in which the street ends, as his rules ask who waits
            cls.lock = cls.lock or q.clone()
            return False
        m.stop_at(cls.f["b5_wait"], cls.f.get("FAR26_BANK", g.get("FAR26_BANK")), the_end)
        c.seen_now, c.read = set(), read
        cls.over, cls.course, cls.g = c.play(), c, g
        for q in (cls.lock, cls.there):
            q.br.pop(g["sfx"], None)                                        # (the course's list of the sounds is its own, and so are its places)
            q.br.pop(cls.f["b5_wait"], None)

    def ticks(self, m, n, each):
        """N ticks of a clone in which he stands still, unhurt; EACH(m, k) at each tick's start, till it answers true"""
        m.joystick(0)
        m.stop_at("tk_go")
        for k in range(n):
            self.assertIsNotNone(m.run(12.0), "no tick")
            m.poke("r_energy", m.peek("r_emax"))
            if each(m, k):
                return k
        return None

    def test_the_course_ends(self):
        self.assertTrue(self.over, self.course.log)

    def comes(self, hold):
        """the ticks from the street's end to the boss, somebody waiting in the first HOLD (the clone stands in the first one)"""
        m, n = self.lock.clone(), [1]
        m.poke("W7_N", 1 if hold else 0)
        m.poke("W7_OFF", 1)                                                 # (nobody new)

        def at_the_end(q):                                                  # (his rules' tick, after the crowd's: who waits is what it finds)
            n[0] += 1
            q.poke("W7_N", 1 if n[0] <= hold else 0)
            return False
        m.stop_at(self.f["b5_wait"], self.bank, at_the_end)
        faded = []

        def each(q, k):
            q.poke("W7_N", 0)
            faded.append(q.peek(self.f["b5_fa"]))
            return q.peek("ED_PH") == 2
        k = self.ticks(m, 400, each)
        self.assertIsNotNone(k, "he never comes")
        self.assertIn(1, faded)
        return k, faded.index(1)

    def test_he_waits_until_nobody_waits(self):
        now, fade = self.comes(0)
        for hold in (1, 40, 200):
            k, f = self.comes(hold)
            self.assertEqual((k - now, f - fade), (hold, hold), hold)       # (the round's tune plays on as long)
        self.assertEqual(now, 63)

    def death(self, face):
        """a hit takes his last energy while he looks that way: [(tick, dx, dy)] of the explosions, the ticks of $25, the frames, the tick of the clear (his state 5)"""
        m, out, sound, frame, k0 = self.there.clone(), [], [], [], [0]
        f = self.f
        for _ in range(3):
            m.run(12.0)
        m.poke("W7_OFF", 1)
        m.stop_at(f["b5_hits"], self.bank, lambda q: (q.poke(f["b5_hp"], 0), q.poke(f["b5_face"], face)) and False)

        def boom(q):
            if q.L.m_get(q.m, 3) == self.bank:
                out.append((k0[0], q.L.m_get(q.m, 12) - q.peek(f["b5_x"], 2), q.L.m_get(q.m, 11) - q.peek(f["b5_y"], 2)))
            return False
        m.stop_at("ex_spawn", fn=boom)
        m.stop_at("sfx", fn=lambda q: sound.append(k0[0]) if q.L.m_get(q.m, 9) == 0x25 and q.L.m_get(q.m, 3) == self.bank else None)

        def each(q, k):
            k0[0] = k + 1
            if q.peek(f["b5_die"]) not in (0, 255):
                frame.append(q.peek(f["b5_f"]))
            return q.peek("r_state") == 5
        end = self.ticks(m, 400, each)
        return out, sound, frame, end

    @property
    def bank(self):
        return self.f.get("FAR26_BANK", self.g.get("FAR26_BANK"))

    def test_his_death(self):
        def fault(out, boom=BOOM, after=AFTER):
            t0 = out[0][0] if out else 0
            at = [t0 + sum(a + 1 for a in after[:i]) for i in range(32)]
            return [i for i, (e, w) in enumerate(zip(out, zip(at, boom))) if (e[0], e[1:]) != w] or len(out) != 32
        for face in (0, 1):
            out, sound, frame, end = self.death(face)
            self.assertFalse(fault(out), (face, out))
            self.assertEqual(sound, [e[0] for e in out], face)              # (each with its sound)
            self.assertEqual(set(frame), {1}, face)
            self.assertEqual(end - out[0][0], 125, face)                    # (MAME n7n: killed at 2146, the clear at 2270; his state tells it a tick later)
            self.assertTrue(fault(out, boom=[(-x, y) for x, y in BOOM]))    # (mirrored, as the MSX2 edition has them when he looks to the left)
            self.assertTrue(fault(out, after=[a + 1 for a in AFTER]))
            self.assertTrue(fault(out[:-1]))

    def test_no_shot_on_him_sounds(self):
        n = collections.Counter(a for _, a in self.asked)
        self.assertGreater(n[0x60] + n[0x62], 100)                          # (his shots,
        self.assertGreaterEqual(n[0x25], 32)                                #  the explosions: the list is a list of the sounds)
        self.assertEqual(n[0x1D], 0)

    def test_his_lob_falls(self):
        """his lobs over 900 ticks in which RoboCop stands still"""
        m, g, path, booms, k0 = self.there.clone(), self.g, collections.defaultdict(list), [], [0]
        m.poke("W7_OFF", 1)
        a, n = g["eb_tab"], g["EB_N"]
        m.stop_at("ex_spawn", fn=lambda q: booms.append((k0[0], q.L.m_get(q.m, 12), q.L.m_get(q.m, 11))) and False)
        live = {}

        def each(q, k):
            k0[0] = k
            for i in range(n):
                e = [q.peek(a + 16 * i + j) for j in range(16)]
                if e[0] == 7:
                    if i not in live:
                        live[i] = (k, i)
                    path[live[i]].append((k, e[3] | e[4] << 8, e[6] | e[7] << 8, struct.unpack("<hh", bytes(e[8:12])), e[12]))
                else:
                    live.pop(i, None)
        self.ticks(m, 900, each)
        self.assertGreaterEqual(len(path), 4)

        def falls(p, g=64, most=0x700):
            return all(b[3] == (a[3][0], a[3][1] + g if a[3][1] + g < most else most) for a, b in zip(p, p[1:]) if b[0] == a[0] + 1 and not a[4] and not b[4])
        for p in path.values():
            self.assertTrue(falls(p), p[:6])
        self.assertTrue(any(len(p) > 20 and not falls(p, g=0) and not falls(p, most=0x500) for p in path.values()), "no lob flew long enough to tell")
        end = [p[-1] for p in path.values() if not p[-1][4] and p[-1][0] < 890]
        self.assertTrue(any(any(0 <= k - e[0] <= 1 and abs(x - e[1]) <= 16 and abs(y - e[2]) <= 16 for k, x, y in booms) for e in end), (end, booms[:8]))

    def test_nothing_in_the_air_at_a_new_life(self):
        m, g = self.there.clone(), self.g
        a, n, flown = g["eb_tab"], g["EB_N"], []

        def air(q):
            return sum(q.peek(a + 16 * i) != 0 for i in range(n)) + sum(q.peek(g[f"DBM_S{i}"]) == g["DBM_T"] for i in range(4))
        m.joystick(0)
        m.stop_at("tk_go")
        state, new = [], None
        for k in range(900):
            self.assertIsNotNone(m.run(12.0), "no tick")
            state.append((m.peek("r_state"), m.peek("lives"), air(m)))
            if len(state) > 1 and state[-1][1] < state[-2][1] or state[0][1] > state[-1][1]:
                if m.peek("r_state") != 6:
                    new = k
                    break
            if m.peek("r_energy"):                                          # (whatever hits him kills him: the boss, the robots' bombs, the crowd)
                m.poke("r_energy", 1)
        self.assertIsNotNone(new, "no new life in 900 ticks")
        self.assertEqual(state[-1][2], 0)
        self.assertGreater(max(s[2] for s in state[-40:-1]), 0)             # (as he died there was something)

    def test_the_windows_gunmen(self):
        """they come up in their windows, in the view; so they are first seen at their records' places"""
        places = {(x, y) for x in (791, 839, 887, 935, 1567, 1631) for y in (303, 367)} | {(1247, 303), (1311, 303)}
        at = {p for p in self.seen if p in places}
        self.assertGreaterEqual(len(at), 12, sorted(self.seen))
        self.assertEqual({p for p in self.seen if p not in places}, set())


@unittest.skipUnless(PRE and SIM, "no build with round 7's rules, no C compiler or no numpy")
class Queue(unittest.TestCase):
    def test_everybody_comes_in(self):
        import r7wait
        rows = r7wait.course(PRE, step=48)
        self.assertEqual(r7wait.faults(rows), [])
        self.assertTrue(any(r[2] and r[5] for r in rows))                   # (and the boss, from the street's end)

    def test_with_the_gunmen_at_the_edges_the_boss_never_comes(self):
        """(a wrong input: the gate of before this step, which put the windows' gunmen at the view's edges)"""
        import r7wait
        bank, at = labels(PRE + ".labels")["FAR47_BANK"], far(47, "g5_wm")[0]
        b = bytearray(Path(PRE + ".rom").read_bytes())
        k = bank * 8192 + at - 0xA000
        self.assertEqual(b[k + 3:k + 5], b"\xFE\x02")                       # (cp 002h)
        b[k + 4] = 0xFE
        with tempfile.TemporaryDirectory() as d:
            for p in Path(PRE).parent.glob(Path(PRE).name + "*.labels"):
                shutil.copy(p, d)
            (Path(d) / (Path(PRE).name + ".rom")).write_bytes(b)
            rows = r7wait.course(Path(d) / Path(PRE).name, step=400)
        bad = r7wait.faults(rows)
        self.assertTrue(any(r[2] and r[5] is None for r in bad), rows)


def spread(rows):
    """a gate's rows (step at 208 + line / 2) -> the count on each two lines from 48 pairs over his y"""
    out, n = [], 0
    d = collections.defaultdict(int)
    for at, s in rows:
        d[at - 208] += s
    for i in range(-48, 24):
        n += d[i]
        out.append(n)
    return out


@unittest.skipUnless(PRE and SIM, "no build with round 7's rules, no C compiler or no numpy")
class Rows(unittest.TestCase):
    def ours(self, name):
        a = far(47, name)[0]
        bank = labels(PRE + ".labels")["FAR47_BANK"]
        n = rom(bank, a, 1)[0]
        v = rom(bank, a + 1, 2 * n)
        return spread([(v[2 * i] & 255, v[2 * i + 1]) for i in range(n)])

    @unittest.skipUnless((RUNS / "n7n").exists() and (BUILD / "v9k" / "r7").exists() or (ROOT / "build/v9k/r7").exists() and (RUNS / "n7n").exists(),
                         "not step om1's runs of MAME, or not step om3's data")
    def test_the_figures(self):
        r = subprocess.run([sys.executable, str(ROOT / "tools/v9k/om4/g7rows.py"), "--every", "8"], capture_output=True, text=True, timeout=300,
                           env={**os.environ, "JY_RUNS": str(RUNS)})
        self.assertEqual(r.returncode, 0, r.stderr[-800:])
        most = {}
        for t, how, s in re.findall(r"^\$(\w\w) (alive|dying): the most \d+, db \d+, (.*)$", r.stdout, re.M):
            v = [q.split(",") for q in s.split(", ")]
            most[int(t, 16), how] = spread([(208 + int(a[3:]), int(b[:-1], 16) - 256 if b.endswith("h") else int(b)) for a, b in v])
        self.assertGreaterEqual(len(most), 14, r.stdout)
        under = lambda ours, theirs: [i - 48 for i, (a, b) in enumerate(zip(ours, theirs)) if a < b]            # noqa: E731
        for t in (0x01, 0x02, 0x08, 0x0E, 0x0F, 0x17, 0x1C, 0x1D, 0x1F, 0x2B):
            self.assertEqual(under(self.ours(f"g5_{t:02x}"), most[t, "alive"]), [], hex(t))
        for t in (0x01, 0x02, 0x0F, 0x1D, 0x2B):
            self.assertEqual(under(self.ours("g5_dy"), most[t, "dying"]), [], hex(t))
        self.assertTrue(under(self.ours("g5_1f"), most[0x08, "alive"]))                                         # (a wrong input: another's rows)

    def test_the_huds(self):
        """its top group's sprites in the sprite table by the score, beside the gate's rows"""
        import machine
        import r7pilot
        b = machine.Build(PRE)
        m = machine.Machine(b, 0)
        m.run(until=8.0)
        machine.enter(m, 7)
        r7pilot.Course(m, "idle").play(limit=30)
        n = {}
        for *score, w in ((0, 0, 0, 0, 0), (0, 5, 0x34, 0x12, 0), (0, 0x50, 0x34, 0x12, 0), (0x01, 0x50, 0x34, 0x12, 0), (0, 5, 0x34, 0x12, 1), (0, 5, 0x34, 0x12, 2),
                          (0, 5, 0x34, 0x12, 3)):                            # (and by the weapon's icon: a sprite more with the first and the third)
            k, score = m.clone(), (*score, w)
            for i, v in enumerate(score[:4]):
                k.poke(b.g["score"] + i, v)
            k.poke("wp_cur", w)
            k.stop_at("tk_go")
            for _ in range(8):
                k.run(3.0)
            t = ctypes.cast(k.L.m_ptr(k.m, 2), ctypes.POINTER(ctypes.c_uint8))
            y = [t[0x3FE00 + 4 * i] + 1 & 255 for i in range(125) if not t[0x3FE00 + 4 * i + 3] & 0x10]
            n[score] = y.count(0), y.count(16)                              # (its two rows of blocks; somebody else stands on neither)
        v, w = (rom(labels(PRE + ".labels")["FAR47_BANK"], far(47, k)[0], 7) for k in ("g5_hud", "g5_hum"))
        now = v[2], v[2] + v[4]
        self.assertEqual((v[0], (v[2] + v[4] + v[6]) & 255), (3, 0))
        self.assertEqual((w[0], w[1], (w[2] + w[4]) & 255), (2, v[1], 0))
        self.assertEqual(max(q[0] for s, q in n.items() if not s[0]), now[0], n)
        self.assertEqual({q[1] for q in n.values()}, {now[1] - 1 & 255, now[1] & 255}, n)
        self.assertEqual(n[0x01, 0x50, 0x34, 0x12, 0][0], now[0] + w[2], n)  # (from a million points on: HI's first digit)
        self.assertLess(n[0, 0, 0, 0, 0][0], now[0])                        # (what an empty score hides: a gate made by it counted seven)


# a recording of MAME's played by its keys, the crowd's gate off: the least share of the enemies' ticks the same, the least hits on him on the same tick, the ticks of
# those that must be there, the least shot-ticks the same by type (4 the robots' bombs, 7 and 8 the boss's), more of r7cmp.py's options
FIGURES = {"n7n": (95.0, 71, (1587, 1907), {4: 960, 7: 355, 8: 76}, ()), "n7r": (90.5, 220, (935, 1348), {7: 1298}, ()), "n7p": (97.0, 90, (), {4: 132}, ()),
           "n7d1": (98.0, 6, (163,), {}, ("--die",)), "n7d5": (96.0, 56, (1680,), {4: 479, 7: 114, 8: 24}, ("--die",))}


@unittest.skipUnless(PRE and SIM and all((RUNS / r / "trace.txt").exists() for r in FIGURES), "no build with round 7's rules, or not step om1's runs of MAME")
class Arcade(unittest.TestCase):
    def test_the_recordings(self):
        run = {r: subprocess.Popen([sys.executable, str(ROOT / "tools/v9k/om4/r7cmp.py"), PRE, r, "--loss", "--shots", "--sounds", "--show", "400", *f[4]],
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env={**os.environ, "JY_RUNS": str(RUNS)}) for r, f in FIGURES.items()}
        for r, (share, hits, at, same, _) in FIGURES.items():
            t, err = run[r].communicate(timeout=300)
            self.assertEqual(run[r].returncode, 0, err[-800:])
            self.assertGreaterEqual(float(re.search(r"all: \d+, same \d+ \((\d+\.\d) %\)", t)[1]), share, r)
            self.assertGreaterEqual(int(re.search(r"on the same tick (\d+), within", t)[1]), hits, r)
            alone = [int(v) for v in re.findall(r"\d+", (re.search(r"MAME only \[(.*?)\]", t) or [0, ""])[1])]
            self.assertEqual([v for v in at if v in alone], [], r)
            shot = {int(a): int(b) for a, b in re.findall(r"shots of type (\d+): \d+ shot-ticks in MAME, same (\d+)", t)}
            for k, v in same.items():
                self.assertGreaterEqual(shot.get(k, 0), v, (r, k))
            boss = re.search(r"\$2D: (\d+) object-ticks in MAME, same (\d+)", t)
            if boss and r != "n7r":
                self.assertEqual(boss[1], boss[2], r)
            self.assertIsNone(re.search(r"^    \$1D:", t, re.M), r)         # (no shot on a spike or the boss sounds, in both)


if __name__ == "__main__":
    unittest.main()
