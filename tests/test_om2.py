"""Step om2 (2026-12-22): round 7, the OMNI headquarters (the code's map 5), goes on from round 6. Every check here is also given a wrong input, and must refuse it.

- FAR45's entries stand in FAR35's order, so that the parts that the rounds share reach the right one;
- map 5's places in page 1's RAM copy (msx/v9k/v9gate5.asm j5_hook, in FAR47): each puts back what the ROM has there;
- played in the small machine (tools/v9k/sim): whatever round was played before, a round's code in RAM is the one that a fresh machine gives it, but for the
  rooms where the rounds keep their own code; the 7 key at START and round 6's end lead to round 7's text, RoboCop's start and thirty ticks a second; the
  pilot (tools/v9k/om2/r7pilot.py) goes to the boss, who comes 63 ticks after the boss point as the arcade's, beats him, and the game goes on after the
  bonus of 50,000 (to round 8 since step oc2: tests/test_oc2.py; before it to its record and the front); he comes back where he died, with a life less."""
import importlib.util
import re
import shutil
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
V9 = ROOT / "msx" / "v9k"
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools/v9k/sim"), str(ROOT / "tools/v9k/om2")]
from test_eq1w import labels, newest  # noqa: E402

PRE = newest()
if PRE and not Path(PRE + ".far47.labels").exists():
    PRE = None                                                              # (a build from before round 7)


# --- FAR45's entries
def entries(text, r8=False):
    """an engine's jump table: the routines' names in order, from the bank's start to the table's check; r8: as round 8 has it (oc2: FAR50, the same source with V9R8 1)"""
    t = re.sub(r"(?s)\n        if V9R8\n(.*?)\n        else\n(.*?)\n        endif", r"\n\1" if r8 else r"\n\2", text[text.index("\n        org FAR_AT"):])
    return [m[1] for m in re.finditer(r"(?m)^(?:\w+:)?\s+jp (\w+)", t[:t.index("\n        if ", 10)])]


class Entries(unittest.TestCase):
    KNOWN = {("r4t_con", "r4_none"), ("r4t_cof", "r4_none"), ("r4t_lcl", "r7t_lcl")}      # the arrest's, round 4's alone; the rules' page (om4)

    def wrong(self, a, b):
        return [(x, y) for x, y in zip(a, b) if x != y and (x, y) not in self.KNOWN] + ([("length", len(a), len(b))] if len(a) != len(b) else [])

    def test_the_order(self):
        a, b = (entries((V9 / f).read_text()) for f in ("v9map4.asm", "v9map7.asm"))
        self.assertGreater(len(a), 15)
        self.assertEqual(self.wrong(a, b), [])
        self.assertEqual(len(entries((V9 / "v9map7.asm").read_text(), True)), len(a))       # (round 8's)
        self.assertTrue(self.wrong(a, b[:8] + [b[9], b[8]] + b[10:]))
        self.assertTrue(self.wrong(a, b[:-1]))


# --- the places in page 1's RAM copy
def places(far, lab):
    """j5_hook: [(address, its own three bytes, map 5's three bytes)] from FAR47's bytes (msx/v9k/v9gate5.asm with J7B 1: om4)"""
    a, b = lab["j5_hook"] - 0xA000, lab["j5_hke"] - 0xA000
    return [(struct.unpack_from("<H", far, i)[0], far[i + 2:i + 5], far[i + 5:i + 8]) for i in range(a, b, 8)]


def wrong_places(rows, code):
    """what is wrong with the places: code = 4000h-7FFFh as the ROM has it"""
    out = [f"{at:04X}h: not in page 1" for at, _, _ in rows if not 0x4000 <= at <= 0x7FFD]
    out += [f"{at:04X}h: the code has {code[at - 0x4000:at - 0x3FFD].hex()}, the place puts back {own.hex()}" for at, own, _ in rows
            if 0x4000 <= at <= 0x7FFD and code[at - 0x4000:at - 0x3FFD] != own]
    s = sorted(at for at, _, _ in rows)
    return out + [f"{a:04X}h and {b:04X}h meet" for a, b in zip(s, s[1:]) if b < a + 3]


@unittest.skipUnless(PRE, "no build with round 7 and its label files")
class Places(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom, lab = Path(PRE + ".rom").read_bytes(), labels(PRE + ".far47.labels")
        cls.rows = places(cls.rom[lab["FAR47_BANK"] * 0x2000:][:0x2000], lab)

    def test_every_place_puts_back_what_stood_there(self):
        self.assertGreaterEqual(len(self.rows), 40)
        self.assertEqual(wrong_places(self.rows, self.rom[:0x4000]), [])

    def test_a_wrong_one_is_told(self):
        at, _, new = self.rows[1]
        code = bytearray(self.rom[:0x4000])
        code[at - 0x4000] ^= 1
        self.assertEqual(len(wrong_places(self.rows, bytes(code))), 1)
        self.assertTrue(wrong_places(self.rows + [(at + 1, bytes(self.rom[at - 0x3FFF:at - 0x3FFC]), new)], self.rom[:0x4000]))


# --- played
ROOMS = ((0x5800, 0x5E33),)                                                 # where the rounds keep their own code: the V9938's sprites' (msx/v9k/v9rul4.inc, v9rul5.inc)


@unittest.skipUnless(PRE, "no build with round 7 and its label files")
@unittest.skipUnless(shutil.which("cc") or shutil.which("gcc") or shutil.which("clang"), "no C compiler")
@unittest.skipUnless(importlib.util.find_spec("numpy"), "no numpy (the shared venv's python has it)")
class Played(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import machine
        import r7pilot
        cls.S, cls.P, cls.b = machine, r7pilot, machine.Build(PRE)

    def new(self, opl=1, noise=0):
        m = self.S.Machine(self.b, opl, noise=noise)
        m.run(until=8.0)
        return m

    def first_tick(self, m, sec=60.0):
        m.stop_at("tk_go")
        self.assertIsNotNone(m.run(sec), "no tick")
        m.go_on("tk_go")

    def code(self, m, n):
        """START with round N's key; its first tick's code in RAM: 4000h-9FFFh"""
        self.S.enter(m, n)
        self.first_tick(m)
        return bytes(m.peek(a) for a in range(0x4000, 0xA000))

    def unlike(self, x, y):
        g = self.b.g
        rooms = ROOMS + ((g["sth_pb"], g["sth_pb"] + 3),)                   # (msx/far6.asm w1i_off: map 2's hook takes itself out at the first shot)
        return [f"{a + 0x4000:04X}h" for a in range(len(x)) if x[a] != y[a] and not any(u <= a + 0x4000 < v for u, v in rooms)]

    def test_a_rounds_code_after_another_round(self):
        fresh = {n: self.code(self.new(), n) for n in (1, 2, 4, 5, 7)}
        for a in fresh:                                                     # (the check sees one round's code in another's)
            for b in fresh:
                self.assertEqual(bool(self.unlike(fresh[a], fresh[b])), a != b, (a, b))
        m = self.new()
        for n, after in zip((7, 4, 7, 5, 7, 2, 7, 1, 7), ("nothing", 7, 4, 7, 5, 7, 2, 7, 1)):
            self.assertEqual(self.unlike(self.code(m, n), fresh[n]), [], f"round {n} after {after}")
            m.run(2.0)
            m.poke("lives", 1)                                              # his last life, and the clock ends it
            m.poke("t_min", 0)
            m.poke("t_sec", 1)
            end = m.t + 120
            while m.peek("st_map") and m.t < end:
                m.run(0.5)
            self.assertLess(m.t, end, "no front after the game over")
            m.run(8.0)

    def test_from_round_6(self):
        for opl in (0, 1):
            m = self.new(opl, 5 + opl)
            self.S.enter(m, 6)
            end = m.t + 90
            while m.peek("st_round") == 6 and m.t < end:
                m.run(0.5)
            self.first_tick(m)
            self.assertEqual((m.peek("st_round"), m.peek("st_map"), m.peek("rx", 2), m.peek("ry", 2)), (7, 5, 384, 480))
            m.stop_at("tk_go")
            t = [m.t for _ in range(161) if m.run(3.0) is not None][40:]
            self.assertEqual(len(t), 121)
            self.assertLess(t[-1] - t[0], 120 / 28.0)                       # (thirty a second, once the windows are open)
            self.assertEqual(m.notes(), "")

    def test_to_its_end(self):
        m = self.new(1, 9)
        self.S.enter(m, 7)
        c = self.P.Course(m, "clear")
        self.assertTrue(c.play(), c.log)
        at = {int(x.split()[1]): int(re.search(r"tick (\d+)", x)[1]) for x in c.log if x.startswith("phase")}
        self.assertEqual(sorted(at), [1, 2, 3], c.log)
        self.assertGreaterEqual(at[2] - at[1], 62, c.log)                   # (63 ticks after nobody waits to come in any more: tests/test_om5.py)
        self.assertLess(at[2] - at[1], 900, c.log)
        self.assertGreater(c.ticks_s, 26)
        score = lambda: int("".join(f"{m.peek(self.b.g['score'] + k):02x}" for k in range(4)))       # noqa: E731  (BCD, its highest first)
        had = score()
        end = m.t + 40
        while m.peek("st_map") and m.t < end:
            now = score()
            had, got = (now, now - had) if now != had else (had, 0)
            if got:
                self.assertEqual(got, 50000)
                break
            m.run(0.05)                                                         # (it stands a tenth of a second before the front clears it)
        else:
            self.fail("no bonus")
        m.run(until=end)
        self.assertEqual((m.peek("st_map"), m.peek("flow"), m.notes()), (6 if Path(PRE + ".far50.labels").exists() else 0, 0, ""))     # (round 8 since step oc2)

    def test_he_comes_back_where_he_died(self):
        m = self.new(0, 3)
        self.S.enter(m, 7)
        c = self.P.Course(m, "die_flight")
        self.assertTrue(c.play() and not c.bad, c.log)
        d, k = (re.search(r"\((\d+), (\d+)\), camera (\d+)", next(x for x in c.log if x.startswith(w))).groups() for w in ("dies", "back"))
        self.assertEqual(d, k)
        self.assertIn(", 2 lives", c.log[-1])
        self.assertEqual(m.notes(), "")


if __name__ == "__main__":
    unittest.main()
