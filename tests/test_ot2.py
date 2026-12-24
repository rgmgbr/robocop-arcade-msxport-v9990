"""Step ot2 (2026-12-23): round 9, the OMNI tower (the code's map 7), goes on from round 8, is played by its rules to the president's rescue and left for the ending. Every check here is also given a
wrong input, and must refuse it.

- FAR54 and FAR55 are round 8's FAR50 and FAR53 once more: an entry wherever those have one, the same parts of page 0 at the same places; no round shares a bank of its own with another;
- the picture's part and the camera's stop (msx/v9k/v9part9.asm) in a small Z80, for every place of the camera: 0 at the shaft, 1 on the row, 2 with the camera at 515 alone, 3 from the end of ED-209's
  explosions on; the tick that would pass 511 puts it at 515 from any dot, nothing left of its step, every lock on; nobody else writes the part;
- played over that line (tools/v9k/ot2/r9lock.py) from an even and an odd dot, walking, in a jump, thrown on and back by a hit, turned back just before it: no picture has the camera at 512 to 514, and the
  first one at 515 is the boss point's own and the first that asks for the fight's part;
- the lift asks nobody of the V9938's any more (msx/lift_far.asm CG_HLD): with rubbish there it goes up;
- played in the small machine (tools/v9k/sim): the 9 key and round 8's end lead to the start's place with thirty ticks a second, by round 8's end under the arcade's text, with the score, the lives and
  the energy; page 0 is the same by both ways and after another round; the pilot (tools/v9k/ot2/r9pilot.py) goes up the seven lifts, ED-209 comes a tick after the boss point, its tune at + 63, the
  camera stands at 515 to the 123rd tick after its energy is 0; the kidnapper, the president, the talk; then no jingle, no shutter, no text, no points: the ending, its points, the name entry and the front, a new game; he comes
  back where he died, on the long lift, in the fight and beside the president; F5 on a cheat build goes from round 8 into 9 and from 9 to the way out."""
import importlib.util
import re
import shutil
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools/v9k/nf0"), str(ROOT / "tools/v9k/sim"), str(ROOT / "tools/v9k/ot2"), str(ROOT / "tools/v9k/oc2"), str(ROOT / "tools/v9k")]
import z80mini  # noqa: E402
from test_eq1s import World  # noqa: E402
from test_eq1w import labels, newest  # noqa: E402
from test_om2b import pieces  # noqa: E402

PRE = newest()
if PRE and not Path(PRE + ".far55.labels").exists():
    PRE = None                                                              # (a build from before round 9)
CC = shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")


def bank(rom, lab, n):
    return rom[lab[f"FAR{n}_BANK"] * 0x2000:][:0x2000]


@unittest.skipUnless(PRE, "no build with round 9 and its label files")
class Banks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = Path(PRE + ".rom").read_bytes()
        cls.g = labels(PRE + ".labels")

    def heads(self, a, b, n):
        ok = lambda t: [t[3 * i] == 0xC3 and 0xA0 <= t[3 * i + 2] < 0xC0 for i in range(n)]            # noqa: E731
        return [i for i, (x, y) in enumerate(zip(ok(a), ok(b))) if y and not x]

    def test_the_entries(self):
        """round 9's banks have an entry wherever round 8's have one; what FAR53 draws of a picture (its names, the layers' at the round's start, the windows' colours: the entries 6 to 8)
        is FAR57's on round 9 (msx/v9k/v9pic9.asm, ot2b), and FAR55's sixth is ED-209's names"""
        b = lambda n: bank(self.rom, self.g, n)                             # noqa: E731
        self.assertEqual(self.heads(b(54), b(50), 17), [], "FAR54 against FAR50")
        self.assertEqual(self.heads(b(55), b(53), 7), [], "FAR55 against FAR53")
        self.assertEqual([i for i in self.heads(b(57), b(53), 9) if i > 5], [], "FAR57 against FAR53")
        self.assertEqual([i for i in self.heads(b(55), b(53), 9) if i > 5], [7, 8])                       # (FAR55 has none of its own there: told)
        self.assertTrue(self.heads(bytes(0x2000), bank(self.rom, self.g, 50), 17))

    def layout(self, n, k):
        """{where a part of page 0 goes: its length}, a bank's list K (msx/v9k/v9map4.asm m4_lay)"""
        lab = labels(f"{PRE}.far{n}.labels")
        return dict(pieces(bank(self.rom, self.g, n), lab[k] - 0xA000))

    def test_page_0_is_laid_as_round_8s(self):
        """the parts of page 0 stand where round 8's do, so that what the rounds share (FAR34, FAR37) finds them; the drawing's own may grow: their starts alone are compared"""
        for new, old, k in ((54, 50, "r4_ovl"), (55, 53, "m7_ovl"), (55, 53, "m8_ovl")):
            a, b = self.layout(new, k), self.layout(old, k)
            self.assertGreater(len(b), 0)
            self.assertEqual(sorted(a), sorted(b), k)
        self.assertNotEqual(sorted(self.layout(54, "r4_ovl")), sorted(self.layout(55, "m7_ovl")))

    def test_a_bank_of_its_own(self):
        ns = [self.g[f"FAR{n}_BANK"] for n in (35, 41, 45, 50, 54, 36, 43, 47, 51, 48, 52, 49, 53, 55)]
        self.assertEqual(len(set(ns)), len(ns))

    def test_the_lift_asks_nobody(self):
        """CG_HLD, by which the V9938's cages hold a lift, is read nowhere in the lifts' bank: nobody writes it in this edition (the 9 key left rubbish in it, and no lift went up)"""
        asks = lambda t: bytes((0x3A, self.g["CG_HLD"] & 255, self.g["CG_HLD"] >> 8)) in t                  # noqa: E731
        t = bank(self.rom, self.g, 29)
        self.assertFalse(asks(t))
        self.assertTrue(asks(t[:100] + bytes((0x3A, self.g["CG_HLD"] & 255, self.g["CG_HLD"] >> 8)) + t[103:]))


@unittest.skipUnless(PRE, "no build with round 9 and its label files")
class Part(unittest.TestCase):
    """msx/v9k/v9part9.asm in a small Z80, the rules behind it a trap"""
    def setUp(self):
        self.g = {**labels(PRE + ".labels"), **labels(PRE + ".far55.labels")}
        self.raw = bytearray(bank(Path(PRE + ".rom").read_bytes(), self.g, 55))

    def tick(self, cam=0, phase=0, on=0, ask=0, raw=None):
        """(the part asked for, the one shown, the camera's rest of a step, its last place, where it is, its locks) after one tick"""
        g, w = self.g, World(bytes(raw or self.raw))
        z = z80mini.Z80(w)
        z.traps[g["x_e25_vt"]] = lambda c: None
        w.w16(g["cam_x"], cam)
        w.w16(g["cam_y"], 256)
        w.raw[g["ED_PH"]], w.raw[g["e5_on"]], w.raw[g["m9_ask"]], w.raw[g["m9_shown"]] = phase, on, ask, 9
        w.w16(g["st_cam_max"], 512)
        w.raw[g["cam_rem"]], w.raw[g["cam_blk"]] = 7, 0
        z.n, z.sp = 0, 0xF000
        z.call(g["m9_vt"])
        at = lambda k: w.raw[g[k]] | w.raw[g[k] + 1] << 8                   # noqa: E731
        return w.raw[g["m9_ask"]], w.raw[g["m9_shown"]], w.raw[g["cam_rem"]], at("st_cam_max"), at("cam_x"), w.raw[g["cam_blk"]]

    def wrong(self, **k):
        """what is not as it must be, over the climb, the row, the boss point, the fight and the run"""
        bad = []
        for cam in range(0, 256):
            for was in (0, 1):
                want = 0 if cam == 0 else 1 if cam >= 4 else was
                got = self.tick(cam, 0, 0, was, **k)                        # (the part that is shown, 9 before the tick, is the drawing's to write: ot2b)
                bad += [] if got == (want, 9, 7, 259, cam, 0) else [("walk", cam, was, got)]
        for cam in range(256, 262):                                         # the boss point's tick: at 515 at once, whatever the step was
            got = self.tick(cam, 0, 0, 1, **k)
            bad += [] if got == (2, 9, 0, 259, 259, 15) else [("boss point", cam, got)]
        for phase in (1, 2):
            for on in (0, 1, 2):
                got = self.tick(259, phase, on, 2, **k)
                bad += [] if got == (2, 9, 7, 512, 259, 0) else [("fight", phase, on, got)]
            for on, cam in ((3, 259), (4, 259), (4, 300), (4, 512)):
                got = self.tick(cam, phase, on, 2, **k)
                bad += [] if got == (3, 9, 7, 512, cam, 0) else [("run", phase, on, cam, got)]
        return bad

    def test_every_place_of_the_camera(self):
        self.assertEqual(self.wrong(), [])
        for was in ((0x21, 259 & 255, 259 >> 8, 0x22, self.g["cam_x"] & 255), (0xFE, 3), (0xFE, 4)):      # (its place in the fight; ED-209's end; the row's first dots)
            raw = bytearray(self.raw)
            raw[raw.index(bytes(was), self.g["m9_vt"] - 0xA000) + 1] += 1
            self.assertTrue(self.wrong(raw=raw), was)

    def test_one_place_writes_the_part(self):
        """`ld (m9_ask),a` stands once in the whole ROM's code that knows its name; the camera waits for m9_shown in msx/v9k/v9ed9.asm x9_tick"""
        src = {p: re.sub(r";.*", "", p.read_text()) for d in ("msx", "msx/v9k") for p in (ROOT / d).glob("*.asm")}
        writes = lambda s: [p.name for p, t in s.items() for _ in re.findall(r"ld\s+\(m9_ask\)|ld\s+hl,m9_ask", t)]            # noqa: E731
        self.assertEqual(writes(src), ["v9part9.asm"])
        p = next(p for p in src if p.name == "v9boss9.asm")
        self.assertEqual(len(writes({**src, p: src[p] + "\n ld (m9_ask),a\n"})), 2)

    def test_the_camera_waits_for_the_picture(self):
        """(ot5: msx/v9k/v9ed9.asm x9_tick) ED-209 gone (3), its tune sent: 4 and the camera's lock his again only when part 3 is on the screen, whatever still flies"""
        import r9pilot
        import machine
        b = machine.Build(PRE)
        g = {**b.g, **r9pilot.rules(b)}
        raw0 = b.rom[g["FAR58_BANK"] * 0x2000:][:0x2000]

        def on(shown, left=0, raw=None):
            w = World(bytes(raw or raw0))
            z = z80mini.Z80(w)
            for k in ("k7_tick", "m26_tick", "clear_far2"):
                z.traps[g[k]] = lambda c: None
            w.raw[g["ED_PH"]], w.raw[g["e5_on"]], w.raw[g["e5_dn"]], w.raw[g["m9_shown"]], w.raw[g["cam_blk"]] = 2, 3, left, shown, 15
            z.n, z.sp = 0, 0xF000
            z.call(g["x9_tick"])
            return w.raw[g["e5_on"]], w.raw[g["cam_blk"]], w.raw[g["mus_q"]]
        self.assertEqual([on(0), on(1), on(2), on(3), on(3, 2), on(2, 1), on(3, 1)], [(3, 15, 0)] * 3 + [(4, 4, 0), (3, 15, 0), (3, 15, 9), (4, 4, 9)])
        raw = bytearray(raw0)
        at = raw.index(bytes((0x3A, g["m9_shown"] & 255, g["m9_shown"] >> 8)), g["x9_tick"] - 0xA000)
        self.assertEqual(raw[at + 3:at + 6], bytes((0xFE, 3, 0x20)))
        raw[at + 3:at + 7] = 0x3E, 3, 0, 0                                  # (the question left out)
        self.assertEqual(on(2, raw=raw)[0], 4)


# --- played
@unittest.skipUnless(PRE, "no build with round 9 and its label files")
@unittest.skipUnless(CC, "no C compiler")
@unittest.skipUnless(importlib.util.find_spec("numpy"), "no numpy (the shared venv's python has it)")
class Played(unittest.TestCase):
    START = (9, 7, 384, 1760, 256, 1520)

    @classmethod
    def setUpClass(cls):
        import machine
        import numpy
        import r9pilot
        cls.S, cls.P, cls.np, cls.b = machine, r9pilot, numpy, machine.Build(PRE)

    def new(self, opl=1, noise=0, build=None):
        m = self.S.Machine(build or self.b, opl, noise=noise)
        m.run(until=8.0)
        return m

    def first_tick(self, m, sec=60.0, mp=None):
        m.stop_at("tk_go", fn=(lambda q: q.peek("st_map") == mp) if mp else None)
        self.assertIsNotNone(m.run(sec), "no tick")
        m.go_on("tk_go")

    def where(self, m):
        return m.peek("st_round"), m.peek("st_map"), m.peek("rx", 2), m.peek("ry", 2), m.peek("cam_x", 2) + 256, m.peek("cam_y", 2)

    def pace(self, m, n=120):
        m.stop_at("tk_go")
        t = [m.t for _ in range(n + 41) if m.run(3.0) is not None][40:]
        m.go_on("tk_go")
        self.assertEqual(len(t), n + 1)
        return t[-1] - t[0]

    # --- the way in
    def test_the_9_key(self):
        for opl, noise in ((0, 4), (1, 0)):
            m = self.new(opl, noise)
            self.S.enter(m, 9)
            self.first_tick(m)
            self.assertEqual(self.where(m), self.START)
            self.assertEqual((m.peek("lives"), m.peek("r_energy"), m.peek("t_min"), m.peek("t_sec")), (3, 40, 5, 0))
            self.assertLess(self.pace(m), 120 / 28.0)
            self.assertEqual(m.notes(), "")
        m = self.new()
        self.S.enter(m, 8)
        self.first_tick(m)
        self.assertNotEqual(self.where(m), self.START)

    def film(self, m, sec):
        """the text rows and the first column with ink of the frames shown, each new one once, and how long it stood (tests/test_oc2.py's)"""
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

    def page0(self, m):
        """the picture's page 0 below the objects' bytes, and the rules' page (the mapper's segments 9 and 15)"""
        import ctypes
        p = ctypes.cast(m.L.m_ptr(m.m, 9), ctypes.c_void_p).value
        return [self.np.frombuffer(ctypes.string_at(p + k * 0x4000, 0x4000), self.np.uint8).copy() for k in (9, 15)]

    def rules(self, page):
        """what is not the ROM's in a rules' page (segment 15), the pieces that msx/v9k/v9gate4.asm r4_rul puts there: round 8's list (FAR51 serves both rounds)"""
        import rul4 as R
        end = bank(self.b.rom, self.b.g, 51)
        off = self.b.far(10)["pga_fx"] - R.spec(R.SPEC8)[1]["RS5_10"]                                                            # (three zeros on rounds 5 to 9: msx/v9k/v9gate5.asm r5_ptc)
        out = []
        for at, t in R.image(end[int.from_bytes(end[-2:], "little") - 0xA000:-2], self.b.rom).items():
            t = bytearray(t)
            if at <= off < at + len(t):
                t[off - at:off - at + 3] = bytes(3)
            out += [f"{at + int(i):04X}h" for i in self.np.flatnonzero(page[at:at + len(t)] != self.np.frombuffer(bytes(t), self.np.uint8))]
        lift, eq = self.b.far(29), R.spec(R.SPEC8)[1]                       # (ot4: msx/v9k/v9gate5.asm r7_neg, six bytes at two places of the lifts' distances on map 7)
        neg = bytes(end[self.b.far(51)["r7_neg"] - 0xA000:][:6])
        mend = [lift["lf_dxn"] - eq["RS8_29"], lift["lfr_ng"] - eq["RS8_29C"]]
        if any(bytes(page[at:at + 6]) != neg for at in mend):
            return out + ["the lifts' distances are not map 7's"]
        return [x for x in out if not any(at <= int(x[:-1], 16) < at + 6 for at in mend)]

    def test_out_of_round_8(self):
        """its texts at the arcade's rows (10, 12, 14 and 16, from column 6), then "PLAYER 1" and "READY?" in 14 and 16; what he brings along; the code of page 0 is the 9 key's, a new game's after it too"""
        m = self.new(1, 5)
        self.S.enter(m, 8)
        self.first_tick(m)
        m.run(4.0)
        m.poke("lives", 2)
        m.poke("r_energy", 23)
        had = self.P.score(m)
        self.S.clear(m)
        end = m.t + 40
        while m.peek("st_map") == 6 and m.t < end:
            m.run(0.02)
        self.assertEqual(m.peek("st_map"), 7)
        told, film = {}, m.clone()                                          # (the film goes on past the first tick)
        for rows, left, n in self.film(film, 6.5):
            if rows:
                k = (*sorted(r - min(rows) for r in rows), left)
                told[k] = told.get(k, 0) + n
        whole = max((k for k in told if k[-1] == 48), key=told.get)         # (typed letter by letter, then it stands)
        self.assertEqual({r for r in whole[:-1] if r % 2 == 0}, {0, 2, 4, 6}, told)      # (a comma or a p reaches into the row below)
        self.assertEqual(whole[-1], 48, told)
        self.assertIn(told[whole], range(90, 150))
        self.assertGreater(told[0, 2, 96], 60)
        self.first_tick(m, mp=7)
        self.assertEqual(self.where(m), self.START)
        self.assertEqual((self.P.score(m) - had, m.peek("lives"), m.peek("r_energy")), (60000, 2, 23))
        out = self.page0(m)
        m.poke("r_energy", 40)                                              # (with 23 the crowd at the foot kills him within the ticks timed)
        self.assertLess(self.pace(m), 120 / 28.0)
        self.assertEqual(m.notes(), "")

        def key(n):
            q = self.new()
            self.S.enter(q, n)
            self.first_tick(q)
            return self.page0(q)
        nine, eight = key(9), key(8)
        f = {k: self.b.far(k) for k in (54, 55)}
        code = [(at, n) for k, t in ((54, "r4_ovl"), (55, "m7_ovl"), (55, "m8_ovl")) for at, n in pieces(bank(self.b.rom, self.b.g, k), f[k][t] - 0xA000)]
        self.assertGreater(len(code), 20)
        unlike = lambda a, b: [f"{at:04X}h" for at, n in code if (a[0][at:at + n] != b[0][at:at + n]).any()]                    # noqa: E731
        jumps = {at for at, n in code for k in ("r0_round", "r0_stload", "v9_mreq") if at <= f[54][k] < at + n}
        self.assertEqual([k for k in unlike(out, nine) if int(k[:-1], 16) not in jumps], [])
        self.assertEqual(self.rules(out[1]), [])
        wrong = out[1].copy()
        wrong[0x1000] ^= 1
        self.assertEqual(len(self.rules(wrong)), 1)
        self.assertNotEqual(unlike(eight, nine), [])                                                                           # (the wrong one: round 8's own)

    # --- the round, its end and the way out
    def test_to_its_end(self):
        m = self.new(1, 9)
        self.S.enter(m, 9)
        c = self.P.Course9(m, "clear")
        heard = []
        m.stop_at("sfx", fn=lambda q: heard.append((c.n, q.L.m_get(q.m, 9))))
        self.assertTrue(c.play() and c.ended and not c.bad, c.log)
        at = lambda k: int(re.search(r"tick (\d+)", next(x for x in c.log if x.startswith(k)))[1])                             # noqa: E731
        self.assertEqual(sum(1 for x in c.log if x.startswith("lift ") and " U:" in x), 7, c.log)
        self.assertEqual([x[5] for x in c.log if x.startswith("part ")], ["0", "1", "2", "3"], c.log)
        self.assertIn(at("ED-209 2") - at("phase 1"), (1, 2))               # (the arcade's: ot1, arcade.md g)
        self.assertEqual(at("phase 2") - at("phase 1"), 63)
        self.assertIn("camera (515, 256)", next(x for x in c.log if x.startswith("part 2")))
        first = next(x for x in c.log if x.startswith("the camera's first step"))
        self.assertIn(int(re.search(r"(\d+) from", first)[1]), (125, 126, 127), first)       # (its first tick without energy counted: MAME's camera goes 125 ticks behind it, n9k 1460 and 1585)
        k = at("the kidnapper 9")
        end = [n for n, s in heard if n > k]
        self.assertTrue(end)
        self.assertFalse([s for n, s in heard if n > k and s in (0x3B, 0x30)], heard[-8:])                                      # (no jingle, no shutter)
        self.assertEqual([s for n, s in heard if n > k and s in (0x4A, 0x4C, 0x4B)], [0x4A, 0x4C, 0x4B])
        self.assertGreater(c.ticks_s, 27)
        had, got, seen, t = self.P.score(m), 0, [], m.t + 12
        while m.t < t and m.peek("st_map"):
            m.run(0.02)
            got = max(got, self.P.score(m) - had)
            seen.append(m.peek("st_round"))
        self.assertEqual((got, m.peek("st_map")), (0, 0))                   # (no points yet: they are the ending's)
        self.assertEqual(max(seen, default=9), 9)
        rec = self.b.far(34)["m2_rec"]                                      # the ending (tests/test_ote.py), then the name entry with its points
        m.stop_at(rec, self.b.g["FAR34_BANK"])
        self.assertIsNotNone(m.run(110.0))
        m.go_on(rec)
        self.assertEqual(self.P.score(m) - had, 270000)
        self.P.after(c, 45.0)
        self.P.newgame(c)
        self.assertFalse(c.bad, c.log[-2:])
        self.assertEqual(m.notes(), "")

    def test_the_camera_goes_over_the_line_at_once(self):
        import r9lock
        w = r9lock.ways(r9lock.to_row(self.b, 1, 6), some=True)
        self.assertEqual([(q.name, q.bad[:2]) for q in w if q.bad], [])
        self.assertEqual({q.state for q in w}, {0, 1, 4})                   # (walking, in the air, thrown)
        self.assertEqual({max(c for c in q.cams if c < 256) & 1 for q in w}, {0, 1})
        b = self.S.Build(PRE)
        at = b.g["FAR55_BANK"] * 0x2000 + b.far(55)["m9v1"] + 3 - 0xA000
        self.assertEqual(bytes(b.buf[at:at + 3]), bytes((0x22, b.g["cam_x"] & 255, b.g["cam_x"] >> 8)))
        for i in range(3):                                                  # (the camera left where the tick's step brought it: two pictures of the fight at 512 to 514)
            b.buf[at + i] = 0
        w = r9lock.way(r9lock.to_row(b, 1, 6), "wrong", lambda n, x, cam, st, q: "R", limit=200)
        self.assertTrue(any("cam_x 25" in x for x in w.bad), w.bad)

    # --- the deaths
    def test_he_comes_back_where_he_died(self):
        for mode, noise, cam in (("die_long", 3, None), ("die_missile", 4, 515), ("die_kid", 5, 768)):
            m = self.new(noise & 1, noise)
            self.S.enter(m, 9)
            c = self.P.Course9(m, mode)
            self.assertTrue(c.play() and not c.bad, c.log)
            d, k = (re.search(r"\((\d+), (\d+)\), camera \((\d+), (\d+)\)", next(x for x in c.log if x.startswith(w))).groups() for w in ("dies", "back"))
            self.assertEqual(d, k)
            self.assertTrue(any(", 2 lives" in x and "TIME 5:00" in x for x in c.log if x.startswith("back")), c.log)
            self.assertEqual(m.notes(), "")
            if cam:
                self.assertEqual(int(d[2]), cam)
            else:
                self.assertGreater(int(d[1]), 752)                          # (between two stops, and the lift goes on up with him)
                self.assertTrue(any(x.startswith("lift 5 U: y 752") for x in c.log), c.log)

    def test_rubbish_where_the_cages_held_the_lift(self):
        m = self.new(1, 0)
        m.poke("CG_HLD", 255)
        self.S.enter(m, 9)
        self.assertEqual(m.peek("CG_HLD"), 255)                             # (no set-up of this edition clears it)
        c = self.P.Course9(m, "die_laser")
        c.legs = c.legs[:1]
        self.assertTrue(c.play(limit=400), c.log)

    # --- the cheat build's F5
    def test_f5(self):
        p = PRE if PRE.endswith("_cheat") else PRE + "_cheat"
        src = max((ROOT / "msx" / f).stat().st_mtime for f in ("far2.asm", "v9k/v9map9.asm", "v9k/v9map7.asm", "v9k/v9shut4.asm"))
        if not Path(p + ".far55.labels").exists() or Path(p + ".rom").stat().st_mtime < src:
            self.skipTest("no cheat build of this source")
        b = self.S.Build(p)
        m, log = self.new(1, 0, b), []
        self.assertTrue(self.P.from8(m, log), log)
        c = self.P.Course9(m, "f5_foot")
        self.assertTrue(c.play() and c.ended, c.log)
        self.P.after(c, 45.0)
        self.P.newgame(c)
        self.assertFalse(c.bad, c.log[-2:])
        self.assertEqual(m.notes(), "")
        m = self.new(1, 0, b)
        self.S.enter(m, 9)
        c = self.P.Course9(m, "f5_foot")
        key = m.key
        m.key = lambda row, bit, down=True: key(row, 3, down)               # (another key ends no round)
        c.play(limit=250)
        self.assertFalse(c.ended)


if __name__ == "__main__":
    unittest.main()
