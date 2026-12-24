"""Step oc2 (2026-12-23): round 8, OMNI's own building (the code's map 6), goes on from round 7 and is played by its rules to its clear. Every check here is also given a wrong input, and
must refuse it.

- the choices of a bank by the map stand behind everything else of their banks, so that what the closed rounds run stays at its place; FAR50's entries stand in FAR35's order, FAR51's, FAR52's
  and FAR53's in their models';
- tools/v9k/oc2/r8guard.py, the closed rounds' guard, tells one changed instruction;
- the boss point run with invented crowds: the round's tune plays on while a record waits, 600 ticks at the most; its fade, 63 ticks, the robots; nobody comes in at the end of their fight;
- played in the small machine (tools/v9k/sim): the 8 key and round 7's end lead to round 8's text at the arcade's rows, RoboCop's start and thirty ticks a second; the score, the lives and the
  energy go over; the pilot (tools/v9k/oc2/r8pilot.py) goes up the six lifts, both big robots come 63 ticks after the boss point, fall, and the clear comes 123 ticks after the last one's energy
  is 0, with the arcade's sounds at its moments, 60,000 points, the record and the front: no round 9; he comes back where he died, on a lift that goes on with him; his last life leads to the
  front and a new game begins at round 1; whatever round was played before, a round's code in RAM is a fresh machine's, and out of round 7 its page 0 is the 8 key's; F5 on a cheat build
  goes from round 7 into 8 and from 8 to its end."""
import importlib.util
import re
import shutil
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools/v9k/sim"), str(ROOT / "tools/v9k/oc2"), str(ROOT / "tools/v9k/nf0"), str(ROOT / "tools/v9k")]
import z80mini  # noqa: E402
from test_eq1s import World  # noqa: E402
from test_eq1w import labels, newest  # noqa: E402
from test_om2b import pieces  # noqa: E402

PRE = newest()
if PRE and not Path(PRE + ".far50.labels").exists():
    PRE = None                                                              # (a build from before round 8)
CC = shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")


# --- the banks
def bank(rom, lab, n):
    return rom[lab[f"FAR{n}_BANK"] * 0x2000:][:0x2000]


def behind(lab, news, end=0xC000):
    """the labels of a bank's code that do not stand before its new choices"""
    first = min(lab[k] for k in news)
    return sorted(k for k, v in lab.items() if first <= v < end and k not in news and not k.startswith("T") and lab.get(k) != 0xBFFF)


@unittest.skipUnless(PRE, "no build with round 8 and its label files")
class Banks(unittest.TestCase):
    NEW = {"2": ("x_gi_d7", "gi_d71", "x_ecl_v96", "ecl_v97"), "35": ("r4_od", "r4_odt")}

    @classmethod
    def setUpClass(cls):
        cls.rom = Path(PRE + ".rom").read_bytes()
        cls.g = labels(PRE + ".labels")

    def own(self, n):
        """a bank's own labels: those that main's file does not have, nor another bank's that it names (X30_..., M2X_...)"""
        return {k: v for k, v in labels(f"{PRE}.far{n}.labels").items() if 0xA000 <= v < 0xC000 and self.g.get(k) != v and not re.match(r"X\d+_|M2X_", k)}

    def test_the_new_choices_are_the_last(self):
        """in FAR2 (the start's keys, the clear's sounds) and FAR35 (round 4's bank): nothing behind the new ones but FAR35's end, ot0's ml_src (a round's grid by its place) and ote's 0 key"""
        for n, last in (("2", ["ml_src", "x_gi_d0"]), ("35", ["r4_x"])):
            lab = self.own(n)
            self.assertEqual(behind(lab, self.NEW[n]), last, n)
            wrong = dict(lab, m4_late=lab[self.NEW[n][0]] + 5)
            self.assertEqual(behind(wrong, self.NEW[n]), ["m4_late"] + last)

    def heads(self, a, b, n):
        """the first N entries (jp's) of two banks: (how many of A's are jumps, how many of B's)"""
        ok = lambda t: [t[3 * i] == 0xC3 and 0xA0 <= t[3 * i + 2] < 0xC0 for i in range(n)]            # noqa: E731
        return ok(a), ok(b)

    def test_the_entries(self):
        """round 8's banks have an entry wherever the model bank has one"""
        for new, old, n in ((50, 45, 17), (52, 48, 8), (53, 49, 1)):
            a, b = self.heads(bank(self.rom, self.g, new), bank(self.rom, self.g, old), n)
            self.assertEqual([i for i in range(n) if b[i] and not a[i]], [], f"FAR{new} against FAR{old}")
        a, b = self.heads(bytes(0x2000), bank(self.rom, self.g, 45), 17)
        self.assertTrue([i for i in range(17) if b[i] and not a[i]])

    def test_a_bank_of_its_own_for_every_map(self):
        """no two rounds share a bank of rules: FAR50 to FAR53 are four banks more, none of the others'"""
        ns = [self.g[f"FAR{n}_BANK"] for n in (35, 41, 45, 50, 36, 43, 47, 51, 48, 52, 49, 53)]
        self.assertEqual(len(set(ns)), len(ns))


@unittest.skipUnless(PRE, "no build with round 8 and its label files")
class Wait(unittest.TestCase):
    """the boss point (msx/v9k/v9boss8.asm x_b6_vt) in a small Z80, the robots' own routines as traps: the round's tune plays on while a record waits, its fade comes in the tick in which none does,
    the robots with their tune 63 ticks later; with little left of both nobody comes in any more"""
    def world(self):
        self.lab = {**labels(PRE + ".labels"), **labels(PRE + ".far53.labels")}
        w = World(Path(PRE + ".rom").read_bytes()[self.lab["FAR53_BANK"] * 0x2000:][:0x2000])
        w.w16(self.lab["cam_x"], 128)
        w.w16(self.lab["cam_y"], 256)
        return w, z80mini.Z80(w)

    def play(self, waits, ticks=900, hp=(50, 30)):
        """[(tick, request)], the tick of the robots; waits(t): how many records wait that can come in there (J8_NW) before tick t"""
        w, z = self.world()
        g, asked, came = self.lab, [], []

        def far(c):
            self.assertEqual(c.r["A"], g["FAR29_BANK"])
            k = c.pair("HL") - g["FAR_AT"]
            if k == 0:
                came.append(self.t)
                w.raw[g["a6_hp"]], w.raw[g["c6_hp"]] = hp
            c.r["A"] = {0: 0, 3: 2, 6: 40}[k]
        z.traps[g["fx_far"]] = far
        for self.t in range(ticks):
            w.raw[g["J8_NW"]] = waits(self.t)
            w.raw[g["W7_N"]] = 3 + waits(self.t)                            # (oc4: three wait for his way back down to a floor under the window: they hold nothing)
            z.n, z.sp = 0, 0xF000
            z.call(g["x_b6_vt"])
            if w.raw[g["mus_q"]]:
                asked.append((self.t, w.raw[g["mus_q"]]))
                w.raw[g["mus_q"]] = 0
            if came:
                break
        return asked, came, w, z

    def judge(self, asked, came, free):
        self.assertEqual((asked, came), ([(free, 0xFE), (free + 63, 2)], [free + 63]))

    def test_the_tune_plays_on_while_a_record_waits(self):
        for free in (0, 1, 2, 62, 63, 64, 200, 599):
            asked, came, _, _ = self.play(lambda t: 3 * (t < free))
            self.judge(asked, came, free)
        asked, came, _, _ = self.play(lambda t: 1)                          # one who never comes in: 600 ticks at the most
        self.judge(asked, came, 600)
        with self.assertRaises(AssertionError):
            self.judge([(0, 0xFE), (63, 2)], [63], 40)

    def test_nobody_comes_in_at_the_end(self):
        """the queue is closed once one hit of weapon 3 (12) can end both, not before"""
        def closed(hp):
            _, came, w, z = self.play(lambda t: 0)
            g = self.lab
            w.raw[g["a6_hp"]], w.raw[g["c6_hp"]] = hp
            w.raw[g["W7_N"]], w.raw[g["sp_idx"]], w.raw[g["st_sn"]] = 4, 70, 82
            z.n, z.sp = 0, 0xF000
            z.call(g["x_b6_vt"])
            return w.raw[g["W7_N"]], w.raw[g["sp_idx"]]
        for hp in ((50, 30), (13, 0), (0, 13), (12, 13), (13, 12)):
            self.assertEqual(closed(hp), (4, 70), hp)
        for hp in ((12, 12), (0, 12), (12, 0), (1, 1), (0, 0)):
            self.assertEqual(closed(hp), (0, 82), hp)


# --- played
@unittest.skipUnless(PRE, "no build with round 8 and its label files")
@unittest.skipUnless(CC, "no C compiler")
@unittest.skipUnless(importlib.util.find_spec("numpy"), "no numpy (the shared venv's python has it)")
class Played(unittest.TestCase):
    ROOMS = ((0x5800, 0x5E33),)                                             # where the rounds keep their own code: the V9938's sprites' (msx/v9k/v9rul4.inc, v9rul5.inc)

    @classmethod
    def setUpClass(cls):
        import machine
        import numpy
        import r8pilot
        import rul4
        cls.S, cls.P, cls.R, cls.np, cls.b = machine, r8pilot, rul4, numpy, machine.Build(PRE)

    def new(self, opl=1, noise=0, build=None):
        m = self.S.Machine(build or self.b, opl, noise=noise)
        m.run(until=8.0)
        return m

    def first_tick(self, m, sec=60.0):
        m.stop_at("tk_go")
        self.assertIsNotNone(m.run(sec), "no tick")
        m.go_on("tk_go")

    def score(self, m):
        return int("".join(f"{m.peek(self.b.g['score'] + k):02x}" for k in range(4)))

    def film(self, m, sec):
        """the frames as they are shown, each new one once: [(the lines with ink, the first column with ink, how many frames it stood)]"""
        np, out, n = self.np, [], int(sec * 59.94)
        buf = np.zeros((n, 212, 256), "<u2")
        f = m.L.m_get(m.m, 7) + 1
        m.L.m_cap(m.m, f, f + n, buf.ctypes.data)
        while m.L.m_get(m.m, 7) < f + n:
            m.run(0.05)
        m.L.m_cap(m.m, 0, 0, None)
        last = None
        for p in buf:
            if last is not None and (p == last).all():
                out[-1][2] += 1
                continue
            ink = p != 0
            out.append([set((np.flatnonzero(ink.any(1)) - 3).__floordiv__(8).tolist()), int(ink.any(0).argmax()) if ink.any() else None, 1])
            last = p
        return out

    # --- the way in
    START = (8, 6, 384, 1248, 256, 1008)

    def where(self, m):
        return m.peek("st_round"), m.peek("st_map"), m.peek("rx", 2), m.peek("ry", 2), m.peek("cam_x", 2) + 256, m.peek("cam_y", 2)

    def pace(self, m, n=120):
        """N ticks' seconds, once the windows are open"""
        m.stop_at("tk_go")
        t = [m.t for _ in range(n + 41) if m.run(3.0) is not None][40:]
        m.go_on("tk_go")
        self.assertEqual(len(t), n + 1)
        return t[-1] - t[0]

    def test_the_8_key(self):
        for opl, noise in ((0, 4), (1, 0)):
            m = self.new(opl, noise)
            self.S.enter(m, 8)
            self.first_tick(m)
            self.assertEqual(self.where(m), self.START)
            self.assertEqual((m.peek("lives"), m.peek("r_energy"), m.peek("t_min"), m.peek("t_sec")), (3, 40, 5, 0))
            self.assertLess(self.pace(m), 120 / 28.0)
            self.assertEqual(m.notes(), "")
        m = self.new()
        self.S.enter(m, 7)
        self.first_tick(m)
        self.assertNotEqual(self.where(m), self.START)

    def test_out_of_round_7(self):
        m = self.new(1, 5)
        self.S.enter(m, 7)
        self.first_tick(m)
        m.run(4.0)
        m.poke("lives", 2)
        m.poke("r_energy", 23)
        had = self.score(m)
        self.S.clear(m)
        end = m.t + 40
        while m.peek("st_map") == 5 and m.t < end:
            m.run(0.02)
        self.assertEqual(m.peek("st_map"), 6)
        told = {}                                                           # (the rows from the first on, the column): how long
        for rows, left, n in self.film(m, 5.5):
            if rows:
                k = (*sorted(r - min(rows) for r in rows), left)
                told[k] = told.get(k, 0) + n
        # "Code 3, OCP police." in row 10 (its comma and p reach into 11), "OMNI security in" 14, "danger." 16, from column 6, letter by letter; then "PLAYER 1", "READY?" in 14 and 16; the opening
        self.assertEqual(list(told)[:5], [(0, 48), (0, 1, 48), (0, 1, 4, 48), (0, 1, 4, 6, 48), (0, 2, 96)], told)
        self.assertGreater(told[0, 1, 4, 6, 48], 90)
        self.assertGreater(told[0, 2, 96], 60)
        self.first_tick(m)
        self.assertEqual(self.where(m), self.START)
        self.assertEqual((self.score(m) - had, m.peek("lives"), m.peek("r_energy")), (50000, 2, 23))
        self.assertLess(self.pace(m), 120 / 28.0)
        self.assertEqual(m.notes(), "")

    # what the way in may leave in page 0 at round 8's first tick, and why nobody reads it as something else (step oc2b looked at each byte): [(from, up to, what it is)]
    def rest(self, build):
        """the picture's page (segment 9) up to 2F00h: the three words that every round's opening leaves by its text; the ranges that only the round before fills"""
        g, f50, f53 = build.g, build.far(50), build.far(53)
        raw = build.rom[f53["FAR53_BANK"] * 8192:][:8192]
        code = next((at, n) for at, n in pieces(raw, f53["m8_ovl"] - 0xA000) if at == f50["M8_R1"])
        jumps = ((f50["r0_round"] + 1, f50["r0_round"] + 3, "v9_round's jump: the last text's (msx/v9k/v9text.asm), on every round"),
                 (f50["r0_stload"] + 1, f50["r0_stload"] + 3, "st_load's: a RET after a text's frames, on every round (nothing is loaded in play)"),
                 (f50["v9_mreq"], f50["v9_mreq"] + 1, "the map that was asked for: the key's 1 or the round before's"))
        old = ((f50["SCNBUF"] + 160, f50["SCNBUF"] + 320, "the scene table behind round 8's two scenes: round 7's third"),
               (code[0] + code[1], f50["M8_R1E"], "the room behind m8_ovl's code"),
               (f50["M8_NQ"] + 256, f50["M8_NQE"], "the names' queue behind its list's end"),
               (f50["KEYMAP"] + f50["P4_NKEY"], f50["R4_LDS"], "behind the last key: the loader's own stack, which has ended"))
        self.assertTrue(g)
        return jumps, old

    def rules(self, build):
        """the rules' page (segment 15): ({place: the piece that msx/v9k/v9gate4.asm r4_rul makes there}, the holes between the pieces and what the ticks keep)"""
        end = build.rom[build.far(51)["FAR51_BANK"] * 8192:][:8192]
        page = self.R.image(end[int.from_bytes(end[-2:], "little") - 0xA000:-2], build.rom)
        off = build.far(10)["pga_fx"] - self.R.spec(self.R.SPEC8)[1]["RS5_10"]                                # (three zeros on rounds 5 to 8: msx/v9k/v9gate5.asm r5_ptc)
        at = next(a for a, b in page.items() if a <= off < a + len(b))
        page[at] = page[at][:off - at] + bytes(3) + page[at][off - at + 3:]
        full = self.np.zeros(0x4000, bool)
        for at, n in [(at, len(b)) for at, b in page.items()] + [(a, b - a) for a, b, _ in self.R.keeps(self.R.SPEC8)] + [(0x3000, 0x1000)]:
            full[at:at + n] = True
        return page, self.np.flatnonzero(~full)

    def page0(self, m):
        """the picture's page 0 and the rules' (the mapper's segments 9 and 15)"""
        import ctypes
        p = ctypes.cast(m.L.m_ptr(m.m, 9), ctypes.c_void_p).value
        return [self.np.frombuffer(ctypes.string_at(p + k * 0x4000, 0x4000), self.np.uint8) for k in (9, 15)]

    def same(self, build, key, out):
        """what is wrong with page 0 OUT beside the 8 key's KEY, both at a first tick: every byte below 2F00h that differs lies in a range of rest(); every piece of the rules' page is the ROM's"""
        jumps, old = self.rest(build)
        d = self.np.flatnonzero(out[0][:0x2F00] != key[0][:0x2F00])
        bad = [f"{a:04X}h" for a in d if not any(x <= a < y for x, y, _ in jumps + old)]
        page, _ = self.rules(build)
        return bad + [f"the rules' {at + int(k):04X}h" for at, b in page.items() for k in self.np.flatnonzero(out[1][at:at + len(b)] != self.np.frombuffer(b, self.np.uint8))]

    def to8(self, m):
        m.stop_at("tk_go", fn=lambda q: q.peek("st_map") == 6)
        self.assertIsNotNone(m.run(90.0), "round 8 does not begin")
        m.go_on("tk_go")
        return self.page0(m)

    def test_page_0_by_every_way_in(self):
        """a round's own code below 4000h goes by the map on every way in (msx/v9k/v9map7.asm r4_in): until OC4 found it, round 8 out of round 7 ran on round 7's, and no picture on black layers told.
        Out of round 7, a new life, a new game after GAME OVER: page 0 is the 8 key's but for the ranges of rest(); F5's way is test_f5's"""
        m = self.new()
        self.S.enter(m, 8)
        self.first_tick(m)
        key = self.page0(m)
        self.assertEqual(self.same(self.b, key, key), [])
        m.run(1.5)
        n = m.peek("lives")
        m.poke("t_min", 0)
        m.poke("t_sec", 1)
        m.stop_at("tk_go", fn=lambda q: q.peek("lives") < n and q.peek("r_state") != 6)
        self.assertIsNotNone(m.run(40.0), "no new life")
        m.go_on("tk_go")
        life = self.page0(m)
        page, holes = self.rules(self.b)
        self.assertEqual([q for q in self.same(self.b, key, life) if q[0] == "t"], [])                        # (the rules' page whole; the picture's has a round's work in it by now: its code:)
        f = self.b.far(53)
        code = [(at, n) for at, n in pieces(self.b.rom[f["FAR53_BANK"] * 8192:][:8192], f["m8_ovl"] - 0xA000)]
        self.assertEqual([at for at, n in code if (life[0][at:at + n] != key[0][at:at + n]).any()], [])
        m.poke("lives", 1)
        m.poke("t_min", 0)
        m.poke("t_sec", 1)
        end = m.t + 40
        while m.peek("st_round") and m.t < end:
            m.run(0.05)
        self.assertEqual(m.peek("st_round"), 0, "no GAME OVER")
        m.run(3.0)
        self.S.enter(m, 8)
        self.first_tick(m)
        self.assertEqual(self.same(self.b, key, self.page0(m)), [])

        m = self.new()
        self.S.enter(m, 7)
        self.first_tick(m)
        seven = self.page0(m)
        self.S.clear(m)
        out = self.to8(m)
        self.assertEqual(self.same(self.b, key, out), [])
        w = lambda q, a: int(q[0][a]) | int(q[0][a + 1]) << 8                                                 # noqa: E731
        f = {**self.b.far(34), **self.b.far(50)}
        self.assertEqual([(w(q, f["r0_round"] + 1), w(q, f["r0_stload"] + 1)) for q in (key, out)], [(f["RTX_R"], f["X31_st_load"]), (f["s0_round"], f["RTX_RET"])])
        self.assertEqual(int(out[0][f["RTX_RET"]]), 0xC9)
        self.assertGreater(len(self.same(self.b, key, seven)), 1500)                                          # (the wrong one: round 7's own page 0)
        q = [out[0].copy(), out[1].copy()]
        q[0][f["M8_R1"] + 5] ^= 1
        q[1][next(iter(page)) + 3] ^= 1
        self.assertEqual(len(self.same(self.b, key, q)), 2)                                                   # (a byte of code of either page)

    def test_nobody_reads_the_rest(self):
        """the ranges of rest() that a round before fills, and the holes of the rules' page, full of noise at the first tick: the same pictures, sounds and ticks for twelve seconds of play"""
        import ctypes
        _, old = self.rest(self.b)
        _, holes = self.rules(self.b)
        self.assertGreater(len(holes), 100)

        def play(noise, more=()):
            m = self.new(1, 7)
            self.S.enter(m, 8)
            self.first_tick(m)
            if noise:
                p, r = ctypes.cast(m.L.m_ptr(m.m, 9), ctypes.c_void_p).value, self.np.random.default_rng(5)
                for a, b, _ in (*old, *more):
                    ctypes.memmove(p + 9 * 0x4000 + a, r.integers(0, 256, b - a, self.np.uint8).tobytes(), b - a)
                for a in holes:
                    ctypes.memset(p + 15 * 0x4000 + int(a), int(r.integers(0, 256)), 1)
            c, seen = self.P.Course8(m, "quiet"), []
            step = c.step

            def tick():
                if c.n % 6 == 0:
                    seen.append(hash(m.picture().tobytes()))
                return step()
            c.step = tick
            c.play(limit=360)
            return seen, c.x, c.y, m.notes()
        plain = play(False)
        self.assertEqual(len(plain[0]), 60)
        self.assertEqual(play(True), plain)
        f = self.b.far(50)
        self.assertNotEqual(play(True, ((f["SCNBUF"] + 80, f["SCNBUF"] + 160, "the second scene, which he comes to"),)), plain)      # (a range that is read)

    # --- the round and the way out
    def test_to_its_end(self):
        m = self.new(1, 9)
        self.S.enter(m, 8)
        c = self.P.Course8(m, "clear")
        fell, read = {}, c.read

        def note():
            read()
            for k, r in enumerate(c.robots):
                if not r.hp:
                    fell.setdefault(k, c.n)
        c.read = note
        self.assertTrue(c.play(), c.log)
        at = {int(x.split()[1]): int(re.search(r"tick (\d+)", x)[1]) for x in c.log if x.startswith("phase")}
        self.assertEqual(sorted(at), [1, 2, 3], c.log)
        self.assertEqual(at[2] - at[1], 63, c.log)                          # (the arcade's: step oc1, arcade.md g)
        self.assertEqual(sorted(fell), [0, 1])
        self.assertIn(at[3] - max(fell.values()), (123, 124))
        self.assertGreater(c.ticks_s, 28)
        self.assertEqual(sum(1 for x in c.log if x.startswith("lift ") and " U:" in x), 6, c.log)
        heard, t0, had = [], m.t, self.score(m)
        m.stop_at("sfx", fn=lambda q: heard.append((q.L.m_get(q.m, 9), (q.t - t0) * 59.94)))
        rounds, got, end = set(), 0, m.t + 45
        while m.t < end and (m.peek("st_map") or not got):
            m.run(0.05)
            rounds.add(m.peek("st_round"))
            got = max(got, self.score(m) - had)
        self.assertEqual((got, max(rounds)), (60000, 8))
        self.assertEqual([k for k, _ in heard][:4], [0x4A, 0x4C, 0x3B, 0x30])
        for (k, t), want in zip(heard, (82, 130, 222, 549)):                # (MAME's frames after the clear's, 247: 329, 377, 469, 796)
            self.assertLess(abs(t - want), 6, f"${k:02X}")
        m.run(until=end + 25)
        self.assertEqual((m.peek("st_map"), m.peek("flow"), m.notes()), (0, 0, ""))

    # --- the deaths
    def death(self, mode, noise):
        m = self.new(noise & 1, noise)
        self.S.enter(m, 8)
        c = self.P.Course8(m, mode)
        self.assertTrue(c.play() and not c.bad, c.log)
        d, k = (re.search(r"\((\d+), (\d+)\), camera \((\d+), (\d+)\)", next(x for x in c.log if x.startswith(w))).groups() for w in ("dies", "back"))
        self.assertEqual(m.notes(), "")
        return c, d, k

    def test_he_comes_back_where_he_died(self):
        for mode, noise in (("die_lift", 3), ("die_laser", 4)):
            c, d, k = self.death(mode, noise)
            self.assertEqual(d, k)
            self.assertTrue(any(", 2 lives" in x and "TIME 5:00" in x for x in c.log if x.startswith("back")), c.log)
        c, d, k = self.death("die_lift", 6)
        self.assertGreater(int(k[1]), 1008)                                 # (between two floors, and the lift goes on up with him)
        self.assertTrue(any(x.startswith("lift 2 U: y 1008") for x in c.log), c.log)

    def test_his_last_life_and_a_new_game(self):
        m = self.new(1, 2)
        self.S.enter(m, 8)
        self.first_tick(m)
        m.run(6.0)
        m.poke("lives", 1)
        m.poke("t_min", 0)
        m.poke("t_sec", 1)
        end = m.t + 120
        while m.peek("st_map") and m.t < end:
            m.run(0.25)
        self.assertLess(m.t, end, "no front after the game over")
        m.run(8.0)
        self.S.enter(m, 1)
        self.first_tick(m)
        self.assertEqual((m.peek("st_round"), m.peek("st_map"), m.peek("lives"), self.score(m), m.peek("r_energy")), (1, 1, 3, 0, 40))
        self.assertEqual(m.notes(), "")

    # --- a round's code after another's
    def code(self, m, n):
        self.S.enter(m, n)
        self.first_tick(m)
        return bytes(m.peek(a) for a in range(0x4000, 0xA000))

    def unlike(self, x, y):
        g = self.b.g
        rooms = self.ROOMS + ((g["sth_pb"], g["sth_pb"] + 3),)              # (msx/far6.asm w1i_off: map 2's hook takes itself out at the first shot)
        return [f"{a + 0x4000:04X}h" for a in range(len(x)) if x[a] != y[a] and not any(u <= a + 0x4000 < v for u, v in rooms)]

    def test_a_rounds_code_after_round_8(self):
        fresh = {n: self.code(self.new(), n) for n in (1, 2, 4, 5, 7, 8)}
        for a in fresh:
            self.assertEqual(bool(self.unlike(fresh[a], fresh[8])), a != 8, a)
        m = self.new()
        way = (8, 1, 8, 2, 8, 4, 8, 5, 8, 7, 8)
        for n, after in zip(way, ("nothing",) + way):
            self.assertEqual(self.unlike(self.code(m, n), fresh[n]), [], f"round {n} after {after}")
            m.run(2.0)
            m.poke("lives", 1)
            m.poke("t_min", 0)
            m.poke("t_sec", 1)
            end = m.t + 120
            while m.peek("st_map") and m.t < end:
                m.run(0.5)
            self.assertLess(m.t, end, "no front after the game over")
            m.run(8.0)

    # --- the cheat build's F5
    def test_f5(self):
        p = PRE if PRE.endswith("_cheat") else PRE + "_cheat"
        src = max((ROOT / "msx" / f).stat().st_mtime for f in ("far2.asm", "v9k/v9map8.asm", "v9k/v9map7.asm"))
        if not Path(p + ".far50.labels").exists() or Path(p + ".rom").stat().st_mtime < src:
            self.skipTest("no cheat build of this source")
        b = self.S.Build(p)
        m = self.new(1, 0, b)
        self.S.enter(m, 8)
        self.first_tick(m)
        key = self.page0(m)
        for keys, want in (((7, 1),), (6, 7)), (((7, 3),), (5, 5)):         # (F5 is row 7, bit 1; another key ends no round; (ot2) round 9 comes behind round 8)
            m = self.new(1, 0, b)
            self.S.enter(m, 7)
            self.first_tick(m)
            seen = []
            for _ in range(2):
                m.run(4.0)
                m.key(*keys[0], True)
                m.run(0.3)
                m.key(*keys[0], False)
                now, end = m.peek("st_map"), m.t + (45 if want[0] == 6 else 10)     # (who only stands there has lost his three lives after 39 s)
                while m.peek("st_map") == now and m.t < end:
                    m.run(0.1)
                    m.poke("r_energy", 40)                                  # (he stands in the street without a key: his three lives last 30 seconds there)
                seen.append(m.peek("st_map"))
                if m.peek("st_map") and seen[-1] != now:
                    self.first_tick(m)
                    if seen[-1] == 6:                                       # (round 8's own page 0, not round 7's: test_page_0_by_every_way_in)
                        self.assertEqual(self.same(b, key, self.page0(m)), [])
            self.assertEqual(tuple(seen), want)
            self.assertEqual(m.notes(), "")

    # --- the guard itself
    def test_the_guard_tells_one_instruction(self):
        import ctypes
        import r8guard
        other = self.S.Build(PRE)
        (a, _), (b, _) = r8guard.play((self.b, other), 1, 100, 60)
        self.assertEqual(len(a), 60)
        self.assertTrue((a == b).all())
        at = self.b.g["st_ground"] - 0x4000                                 # RoboCop's state 0 returns at once
        other.buf[at] = 0xC9
        self.assertIsInstance(other.buf, ctypes.Array)
        (a, _), (b, _) = r8guard.play((self.b, other), 1, 100, 60)
        out = r8guard.left_out(self.b)
        self.assertTrue((a[:, ~out] != b[:, ~out]).any())


if __name__ == "__main__":
    unittest.main()
