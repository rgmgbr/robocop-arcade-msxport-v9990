"""Step om4s (2026-12-23): round 7's sounds. Every check here is also given a wrong input, and must refuse it.

- tools/mkrom.py --span: a sound over the end of a code bank's playable part and the empty start of the bank behind it: where it goes, who makes way, and that code
  in its place stops the build;
- $29, the spikes: its row, its samples (the capture's, cut at 0.876 s with a fade to nothing and 64 zeros), the player's own code going through both banks to the end
  with every sample right, whatever the two video chips do to each other (tools/v9k/hw61/ring.py);
- $34 and $36, the rest of the boss's shots' sounds: the rows of $14 and $0A from 5 ticks on;
- a shot's sound asked for twice in a row waits once in round 7 (msx/v9k/v9gate5.asm j7i_sf), another one, or the same after another, as before;
- a trooper's own request for his shot (msx/far10.asm o8_shot) goes nowhere in round 7 (j7i_tq): the bullet's is the arcade's; so no shot sounds there without its bullet;
- with MAME's keys (step om1's runs, $JY_RUNS; skipped without them): asked for on the arcade's ticks, begun within a blank and a line, with an OPL4 and without
  (tools/v9k/om4/r7snd.py); the boss's cannon and lob heard after his stomp, not on it; and no sound that the arcade sends in round 7 ends in an empty row of the effects' table."""
import importlib.util
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools"), str(ROOT / "tools/v9k/hw61"), str(ROOT / "tools/v9k/sim"), str(ROOT / "tools/v9k/om2"), str(ROOT / "tools/v9k/om4")]
import mkrom  # noqa: E402
from test_eq1w import labels, newest  # noqa: E402

BUILD = Path(os.environ.get("BUILD") or ROOT / "build")
CAP = BUILD / "mame" / "sfx"
RUNS = Path(os.environ.get("JY_RUNS") or Path.home() / "msxports-work/v9k/om1_runs/mame")
NUMPY = importlib.util.find_spec("numpy")
SIM = NUMPY and (shutil.which("cc") or shutil.which("gcc") or shutil.which("clang"))
PRE = newest()
if PRE and "V7S_BANK" not in labels(PRE + ".labels"):
    PRE = None                                                              # (a build from before this step)
BANK, NEW, PAD = 8192, 6080, 64
COIN = 0x05                                                                 # (the arcade's coin slot: no machine here has one)
SPIKE, KEPT = 0x29, 6875                                                    # its samples: 3,008 + 3,931 bytes less the 64 zeros


class Place(unittest.TestCase):
    """--span on small tables: bank 143's start is empty for 3,931 bytes, 126's for 2,818; 142 is free, code stands in 125, 138 and 139"""
    HEADS = {126: 2818, 143: 3931}

    def place(self, n, far="FAR46", at=None, left=(142,), single=("FAR44", "FAR46", "FAR47")):
        self.at, self.left = dict(at or {"FAR44": 125, "FAR46": 138, "FAR47": 139, "V9H7": 132}), set(left)
        return mkrom.place_span(n, self.HEADS, self.at, self.left, far, set(single))

    def test_it_ends_at_the_kept_bank_s_start(self):
        self.assertEqual(self.place(6939), (142, NEW - 3008, 3008))
        self.assertEqual((self.at, self.left), ({"FAR44": 125, "FAR46": 142, "FAR47": 139, "V9H7": 132}, {138}))
        self.assertEqual(self.place(3931), (143, 0, 3931))                  # (what fits there needs no other bank)
        self.assertEqual(self.at["FAR46"], 138)

    def test_who_stands_there_takes_its_place(self):
        self.assertEqual(self.place(6939, at={"FAR46": 138, "FAR47": 142}, left=()), (142, NEW - 3008, 3008))
        self.assertEqual(self.at, {"FAR46": 142, "FAR47": 138})
        self.assertEqual(self.place(6939, at={"FAR46": 142}, left=()), (142, NEW - 3008, 3008))
        self.assertEqual(self.at, {"FAR46": 142})

    def test_when_it_cannot_be(self):
        for n, far, left, single in ((6939, None, (142,), ("FAR46",)), (6939, "FAR50", (142,), ("FAR46",)), (3931 + NEW + 1, "FAR46", (142,), ("FAR46",)),
                                     (3940, "FAR46", (142,), ("FAR46",)), (6939, "FAR46", (), ("FAR46",))):
            with self.assertRaises(ValueError):
                self.place(n, far, {"FAR46": 138}, left, single)
        with self.assertRaises(ValueError):                                 # (a head of several banks lies over it: it cannot make way)
            self.place(6939, at={"FAR46": 138, "V9H7": 142}, left=(), single=("FAR46",))

    def test_its_pieces(self):
        d = bytes(k % 251 + 1 for k in range(6939))
        (a, first), (b, rest) = mkrom.span_pieces(142, NEW - 3008, 3008, d)
        self.assertEqual((a, b), (142 * BANK + NEW - 3008, 143 * BANK))
        self.assertEqual(first, d[:3008 + PAD])                             # (64 more: a write of the player's that begins under B7C0h)
        self.assertEqual(first[-PAD:], rest[:PAD])
        self.assertEqual(rest, d[3008:])
        self.assertEqual(mkrom.span_pieces(143, 0, 6939, d), [(143 * BANK, d)])

    def test_code_in_its_place_stops_the_build(self):
        off = NEW - 3008
        for code in (b"\1" * off, b"\1" * 4, b"\1" * off + bytes(0x1800 - off) + b"\1" * 2048):
            mkrom.span_clear("FAR46", code, off, "V7S")
        for code in (b"\1" * (off + 1), b"\1" * off + bytes(1), b"\1" * 0x1800, b"\1" * off + bytes(0x17FF - off) + b"\1" * 2049):
            with self.assertRaisesRegex(ValueError, r"--span V7S: FAR46's code .*reaches into AC00h-B7FFh"):
                mkrom.span_clear("FAR46", code, off, "V7S")


@unittest.skipUnless(PRE, "no build with round 7's sound")
class Spike(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import ring
        cls.ring, cls.b = ring, ring.Build(PRE)
        cls.lab = cls.b.lab
        cls.row = cls.b.rom[cls.lab["SND_BANK"] * BANK + cls.lab["sfx_tab"] - 0x8000 + 8 * SPIKE:][:8]

    def test_its_row(self):
        """the voice (the YM2203's third FM one) and the level that the arcade gives it, the priority of every effect that is no shot"""
        n, at = self.row[3] | self.row[4] << 8, (self.row[0] + self.lab["SFX_BANK"], self.row[1] | self.row[2] << 8)
        self.assertEqual((n, *self.row[5:]), (KEPT + PAD, 0b100, 1, 2))
        self.assertEqual(at, (self.lab["V7S_BANK"], self.lab["V7S_AT"] + 0x2000))
        self.assertEqual((at[0], NEW - (at[1] - 0xA000)), (self.lab["V4TE_BANK"] - 1, n - (self.lab["V4TE_AT"] - 0x8000)))

    def test_the_rest_of_his_shots(self):
        """the boss's lob and cannon from 5 ticks on: the same samples as the whole sound's, over the banks as the player goes"""
        import mkr7sfx
        for c, of in mkr7sfx.REST.items():
            rest, whole = self.b.pcm(c), self.b.pcm(of)
            self.assertEqual(rest, whole[mkr7sfx.LATER:])
            self.assertGreater(len(rest), 5900)
        self.assertEqual(mkr7sfx.rest([3, 0xC0, 0xB6, 0, 16, 1, 0, 2], 300), [4, 0x2C, 0xA0, 0xD4, 14, 1, 0, 2])      # (past B7BFh: the next bank)
        self.assertEqual(mkr7sfx.rest([3, 0xC0, 0xB6, 0, 16, 1, 0, 2], 255), [3, 0xBF, 0xB7, 1, 15, 1, 0, 2])
        with self.assertRaises(SystemExit):
            mkr7sfx.rest([3, 0, 0xA0, 0, 5, 1, 0, 2], 1100)

    def wrong(self, rom):
        """what is wrong with its bytes in ROM"""
        a, first = self.lab["V7S_BANK"] * BANK + self.lab["V7S_AT"] - 0x8000, NEW - (self.lab["V7S_AT"] - 0x8000)
        b, out = (self.lab["V7S_BANK"] + 1) * BANK, []
        if rom[a + first:a + first + PAD] != rom[b:b + PAD]:
            out.append("the bytes behind the first bank's are not the next one's")
        d = rom[a:a + first] + rom[b:b + KEPT + PAD - first]
        if any(d[KEPT:]):
            out.append("no silence after it")
        s = [v - 256 if v > 127 else v for v in d[:KEPT]]
        if max(map(abs, s[-20:])) > 4 or max(map(abs, s[-200:-100])) < max(map(abs, s[-100:])):
            out.append("it does not fade")
        if max(map(abs, s)) < 90:                                           # (at volume 2 the converter leaves it at 116 of 127)
            out.append("it is too faint")
        return out

    def test_its_bytes(self):
        self.assertEqual(self.wrong(self.b.rom), [])
        a, b = self.lab["V7S_BANK"] * BANK, (self.lab["V7S_BANK"] + 1) * BANK
        last = b + KEPT - (NEW - (self.lab["V7S_AT"] - 0x8000))
        for k, v, told in ((a + NEW + 3, 1, "behind"), (b + 3, 1, "behind"), (last + 5, 9, "silence"), (last - 5, 40, "fade")):
            r = bytearray(self.b.rom)
            r[k] ^= v
            self.assertRegex(" ".join(self.wrong(r)), told)
        r = bytearray(self.b.rom)                                           # (at half its strength)
        for k in [*range(a + self.lab["V7S_AT"] - 0x8000, a + NEW + PAD), *range(b, last)]:
            r[k] = (r[k] - (r[k] > 127) * 256) // 2 & 255
        self.assertEqual(self.wrong(r), ["it is too faint"])

    @unittest.skipUnless(NUMPY and (CAP / "sound.wav").exists(), "no capture (make sfx)")
    def test_it_is_the_arcade_s(self):
        """beside the capture: the same samples, all of the hiss and its decay down to a quarter"""
        import numpy as np
        import msxsfx
        t0, t1, used, _ = msxsfx.capture(CAP)[SPIKE]
        whole = msxsfx.sound_of(*msxsfx.read_wav(CAP / "sound.wav"), t0, min(t1, t0 + 4))[0].astype(float)
        got = np.frombuffer(self.b.pcm(SPIKE), np.int8)[:KEPT].astype(float)
        self.assertTrue((got[:-200] == whole[:KEPT - 200]).all())
        rms = [np.sqrt((v ** 2).mean()) for v in (whole[1000:6000], whole[KEPT - 100:KEPT + 100], whole[KEPT:])]
        self.assertLess(rms[1], rms[0] / 3)                                 # (where it is cut it stands 11 dB down, what goes 16 and more)
        self.assertLess(rms[2], rms[0] / 6)
        self.assertGreater(np.sqrt((whole[NEW - PAD:NEW + 200] ** 2).mean()), rms[0] / 1.5)    # (one bank alone would end it in the hiss)

    def test_the_player_goes_through(self):
        """msx/sound.asm's own code, at four distances of the two video chips"""
        for phase in (0, 63, 126, 189):
            h = self.ring.play(self.b, SPIKE, 60, phase)
            self.assertEqual((h.bad, h.heard >= KEPT), ([], True), f"{phase} lines apart: {len(h.bad)} samples of {h.heard}")
        r = bytearray(self.b.rom)                                           # (the overlap spoilt: the player reads it at the banks' border)
        k = self.lab["V7S_BANK"] * BANK + NEW
        r[k:k + PAD] = bytes(v ^ 0x55 for v in r[k:k + PAD])
        spoilt = self.ring.Build(PRE)
        spoilt.rom = bytes(r)
        self.assertNotEqual(self.ring.play(spoilt, SPIKE, 60, 0).bad, [])


@unittest.skipUnless(PRE and SIM and "J7_SF" in labels(PRE + ".far47.labels"), "no build with it, or no C compiler")
class Volley(unittest.TestCase):
    """the six gunmen at their windows fire in one tick: one request for the six, in this round alone"""

    @classmethod
    def setUpClass(cls):
        import machine
        cls.S, cls.b = machine, machine.Build(PRE)
        cls.at, cls.own = (labels(PRE + ".far47.labels")[k] for k in ("J7_SF", "J7_TQ"))
        cls.sound, cls.sfx = cls.b.g["ebf3"] + 6, cls.b.g["sfx"]

    def tick(self, rnd):
        m = self.S.Machine(self.b, 0)
        m.run(until=8.0)
        self.S.enter(m, rnd)
        m.stop_at("tk_go")
        self.assertIsNotNone(m.run(60.0), "no tick")
        return m

    def asked(self, m, at, *cmds, head=5):
        """what waits after these requests, one after another with no blank between them"""
        c = m.clone()
        L, ends = c.L, (self.b.g["restart"], self.b.g["restart"] + 1)       # (places that this run never comes to; two: the machine goes on past the one that it stands at)
        for back in ends:
            c.stop_at(back)
        c.poke("sfx_qh", head, head)
        for i, a in enumerate(cmds):
            sp, back = L.m_get(c.m, 1) - 2, ends[i % 2]
            for k, v in ((15, 0), (1, sp), (8, a), (0, at)):
                L.m_set(c.m, k, v)
            c.poke(sp, back & 255, back >> 8)
            self.assertEqual(c.run(0.01), back)
            L.m_set(c.m, 1, sp + 2)
        h, t, q = c.peek("sfx_qh"), c.peek("sfx_qt"), self.b.g["sfx_qb"]
        return [c.peek(q + (h + k) % 8) for k in range((t - h) % 8)]

    def test_twice_in_a_row_waits_once(self):
        m = self.tick(7)
        self.assertEqual([m.peek(self.sound, 1), m.peek(self.sound + 1, 2)], [0xC3, self.at])           # (eb_fire's last jump, in the copy in RAM)
        want = {(0x51,): [0x51], (0x51,) * 6: [0x51], (0x52, 0x51, 0x51, 0x52): [0x52, 0x51, 0x52], (0x51, 0x55, 0x51, 0x55): [0x51, 0x55, 0x51, 0x55], (0x55, 0x55): [0x55]}
        for head in range(8):
            for q, w in want.items():
                self.assertEqual(self.asked(m, self.at, *q, head=head), w, (head, q))
        self.assertEqual(self.asked(m, self.b.g["sfx"], *(0x51,) * 6), [0x51] * 6)                      # (the plain request: what this test refuses)
        self.assertEqual(self.asked(m, self.at, *range(0x50, 0x5C)), list(range(0x50, 0x57)))           # (seven at most, as ever)

    def test_a_trooper_s_shot_asks_with_its_bullet(self):
        m = self.tick(7)
        self.assertEqual([m.peek(self.sfx, 1), m.peek(self.sfx + 1, 2)], [0xC3, self.own])              # (msx/isr.asm sfx, in the copy in RAM)
        self.assertEqual(self.asked(m, self.sfx, 0x10, 0x52, 0x10, 0x25, 0x10), [0x52, 0x25])

    def test_the_other_rounds_ask_as_before(self):
        for rnd in (1, 4, 5):
            m = self.tick(rnd)
            self.assertEqual([m.peek(self.sound, 1), m.peek(self.sound + 1, 2)], [0xC3, self.sfx], rnd)
            self.assertEqual(m.peek(self.sfx, 3), 0xE5C5F5, rnd)
            self.assertEqual(self.asked(m, self.sfx, 0x10, 0x52, 0x10), [0x10, 0x52, 0x10], rnd)


@unittest.skipUnless(PRE and SIM and (RUNS / "n7n" / "sound.txt").exists() and (CAP / "sound.wav").exists(), "no build, no C compiler, or no runs of step om1's")
class Asked(unittest.TestCase):
    """the arcade's walks by their own keys in the small machine"""

    @classmethod
    def setUpClass(cls):
        os.environ["JY_RUNS"] = str(RUNS)
        import r7snd
        cls.s, cls.rom = r7snd, r7snd.Rom(PRE)
        cls.cap = r7snd.capture(cls.rom, CAP)

    def heard(self, prefix, run, opl, until):
        import r7cmp
        play = r7cmp.play
        r7cmp.play = lambda *a, **k: play(*a, until=until, **k)
        try:
            return self.s.heard(prefix, run, self.s.Rom(prefix), opl)
        finally:
            r7cmp.play = play

    def told(self, prefix, opl, until):
        """(the ticks at which the arcade sends $29, the port's, the ones never begun, the longest wait, wrong samples) in n7t"""
        lg, v = self.heard(prefix, "n7t", opl, until)
        v = [s for s in v if s.cmd == SPIKE]
        m = [s.tick for s in self.s.arcade("n7t", self.cap, sorted(lg.T)) if s.cmd == SPIKE]
        return m, [s.tick for s in v], [s.tick for s in v if s.heard is None], max(s.late for s in v), sum(s.bad for s in v)

    def test_on_the_arcade_s_ticks(self):
        for opl in (1, 0):
            m, p, none, late, bad = self.told(PRE, opl, 700)
            self.assertGreater(len(m), 12)
            self.assertEqual(p, m)
            self.assertLessEqual(late, 20.0)
            self.assertEqual(bad, 0)
            self.assertLessEqual(len(none), 2 if not opl else 0)            # (without an OPL4 a voice holds the one slot)

    def emptied(self, folder, *rows):
        """the build with these rows' lengths 0"""
        for f in Path(PRE).parent.glob(Path(PRE).name + ".*labels"):
            shutil.copy(f, Path(folder) / f.name)
        r = bytearray(Path(PRE + ".rom").read_bytes())
        for c in rows:
            a = self.rom.lab["SND_BANK"] * BANK + self.rom.lab["sfx_tab"] - 0x8000 + 8 * c
            r[a + 3:a + 5] = b"\0\0"
        pre = str(Path(folder) / Path(PRE).name)
        Path(pre + ".rom").write_bytes(r)
        return pre

    def his_gun(self, prefix, opl):
        """(his stomps that a shot came with, those whose shot's rest was asked for 5 ticks on, the seconds of it heard) in n7w2's fight"""
        lg, v = self.heard(prefix, "n7w2", opl, 1330)
        of = {0x14: 0x34, 0x0A: 0x36}
        at = {(s.tick, s.cmd) for s in v}
        shot = [(s.tick, of[c]) for s in v if s.cmd == 0x20 for c in of if (s.tick, c) in at and any(o.type == 0x2D for o in lg.O.get(s.tick, []))]
        return shot, [q for q in shot if any((q[0] + k, q[1]) in at for k in (5, 6, 10, 11))], sum(s.heard or 0 for s in v if s.cmd in of.values())

    def test_his_gun_is_heard(self):
        """round 7's boss: the arcade plays his cannon and his lob beside his stomp; the one slot gives them the time after it"""
        for opl in (1, 0):
            shot, rest, sec = self.his_gun(PRE, opl)
            self.assertGreater(len(shot), 10)
            self.assertGreaterEqual(len(rest), len(shot) - 1)               # (the last before he goes)
            self.assertGreater(sec, 2.0)
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(self.his_gun(self.emptied(d, 0x34, 0x36), 1)[2], 0)

    def test_a_row_left_empty_is_told(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(self.empty(self.s.Rom(self.emptied(d, SPIKE))), {SPIKE})

    def empty(self, rom):
        """the commands of every run of round 7 that end in an empty row and are heard in the arcade"""
        sent = {int(ln.split()[3], 16) for f in RUNS.glob("n7*/sound.txt") for ln in f.read_text().splitlines() if ln[0] != "#"}
        self.assertGreater(len(sent), 40)
        return {c for c in sent - {COIN} if c < 0x50 and c not in self.s.TUNES and c in self.cap and self.cap[c][1] and not rom.row(c)["n"]}

    def test_no_empty_row(self):
        self.assertEqual(self.empty(self.rom), set())


if __name__ == "__main__":
    unittest.main()
