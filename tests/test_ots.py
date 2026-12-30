"""Step ots (2026-12-24): round 9's sound (docs/V9990_PLAN.md "OTS"). The recordings that it was judged by stay out of the repository; what they found is held here.

- Rows: $21, ED-209's missile going up, and $4B, the voice that says his name in the talk, are in the ROM and are the arcade's. $4B's row had the stub bank's program code before.
- Memory: the phrases in the OPL4's wave memory, on every size of it, whatever start-up came before. Its 128 KB hold all but one of the OKI's: round 9's start-up puts $4B in the place of $4F, a cry
  that round 9 never asks for, and any other puts $4F back; ED-209's shell $28 (step fx72) needs 256 KB; a byte in the memory says which one lies there, and a reset in the middle of it makes the next start-up load again.
- Talk: the same in the game itself, played on 128 KB until the voice has spoken.
- Asked: every command that the arcade sends in round 9 has a sound here, on the arcade's tick, begun in time, and no wrong sample.
- Guns: ED-209's lob $14 gets the one slot of the effects once the loud part of its stomp $20 is over (msx/v9k/v9ed9.asm e5_quiet); before that nearly none was heard. Its shells $28 came in that way too
  up to test ROM 71; from step fx72 on an OPL4 with 256 KB plays every one on its wave part, and elsewhere they have the stomp's own priority.
Each check is also given a wrong input, and must refuse it."""
import contextlib
import io
import os
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools/v9k/hs1"), str(ROOT / "tests"), str(ROOT / "tools/v9k/sim"), str(ROOT / "tools/v9k/ots"), str(ROOT / "tools")]
import startup  # noqa: E402  (tools/v9k/hs1's: there is another one in tools/v9k)
from test_eq1w import labels, newest  # noqa: E402

try:
    import numpy as np
except ImportError:
    np = None
BANK, HIGH = 8192, 0x17C0                                                   # (what the player reads of a bank)
UP, NAME, CRY, STOMP, SHELL, LOB = 0x21, 0x4B, 0x4F, 0x20, 0x28, 0x14
PRE = newest()
LABELS = PRE and next((f for f in Path(PRE).parent.glob(Path(PRE).name + ".far*.labels") if "e5_quiet:" in f.read_text()), None)
PRE = PRE if LABELS else None                                               # (a build from before the step)
CAP = ROOT / "build/mame/sfx"
RUNS = Path(os.environ.get("OT_RUNS") or Path.home() / "msxports-work/v9k/ot1_runs/mame")
if (RUNS / "n9q/trace.txt").exists():
    os.environ["OT_RUNS"] = str(RUNS)
SIM = PRE and __import__("machine").library()


class Table:
    """the effects' rows of a ROM and their bytes"""
    def __init__(self, rom):
        main, snd = labels(PRE + ".labels"), labels(PRE + ".snd.labels")
        self.rom, self.first, self.tab = rom, main["SFX_BANK"], main["SND_BANK"] * BANK + snd["sfx_tab"] - 0x8000

    def row(self, c):
        """(bank, address, bytes with the zeros, channels, priority, volume)"""
        r = self.rom[self.tab + 8 * c:][:8]
        return r[0] + self.first & 255, r[1] | r[2] << 8, r[3] | r[4] << 8, r[5], r[6], r[7]

    def pcm(self, c):
        b, a, n = self.row(c)[:3]
        a, out = a - 0xA000, b""
        while len(out) < n:
            out += self.rom[b * BANK + a:][:min(HIGH - a, n - len(out))]
            a, b = 0, b + 1
        return out


def missing(ram):
    """the phrases whose header or bytes are not in this wave memory (fx72: ED-209's shell $28 is the one behind $4F)"""
    t, out = Table(Path(PRE + ".rom").read_bytes()), []
    for i, c in enumerate([*range(0x3E, 0x50), SHELL]):
        want, h = t.pcm(c)[:-63], ram[12 * i:12 * i + 12]
        at, loop, end = (h[0] << 16 | h[1] << 8 | h[2]) - 0x200000, h[3] << 8 | h[4], (h[5] << 8 | h[6]) ^ 0xFFFF
        if not (0x100 <= at <= len(ram) - len(want) and bytes(ram[at:at + len(want)]) == want and loop == end == len(want) - 1):
            out.append(c)
    return out


@unittest.skipUnless(PRE, "no build with round 9's own sounds")
class Rows(unittest.TestCase):
    def setUp(self):
        self.t = Table(Path(PRE + ".rom").read_bytes())

    def test_their_rows(self):
        t = self.t
        self.assertEqual(t.row(UP)[2:], (3523, 4, 1, 2))                    # (an effect of the YM2203's third voice, at the common scale)
        self.assertEqual(t.row(NAME)[2], 4388)
        self.assertEqual(t.row(NAME)[3:5], t.row(0x4A)[3:5])                # (a voice as its neighbours)
        for c in (UP, NAME):
            p = t.pcm(c)
            self.assertEqual(p[-64:], bytes(64))
            self.assertGreater(max(abs((v ^ 128) - 128) for v in p), 40)

    def wrong(self, t):
        """what is not the capture's"""
        import mkr9sfx
        data, at, _ = mkr9sfx.both(CAP)
        return [c for c, (o, n, *kind) in at.items() if t.pcm(c) != data[o:o + n] or t.row(c)[3:] != tuple(kind)]

    @unittest.skipUnless(np and (CAP / "sound.wav").exists(), "no capture (make sfx)")
    def test_they_are_the_arcade_s(self):
        self.assertEqual(self.wrong(self.t), [])
        import mkr9sfx
        _, _, up = mkr9sfx.both(CAP)
        got = np.frombuffer(self.t.pcm(UP), np.int8)[:-64].astype(float)
        whole = up.astype(float)
        self.assertTrue((got[:-mkr9sfx.FADE] == whole[:len(got) - mkr9sfx.FADE]).all())
        self.assertLess((whole[len(got):] ** 2).sum() / (whole ** 2).sum(), 0.05)       # (what the bank has no room for: 3 % of its energy)
        for c in (UP, NAME):                                                # (a sample; and $4B's row on the stub's bank, as it was)
            r = bytearray(self.t.rom)
            b, a, *_ = self.t.row(c)
            r[b * BANK + a - 0xA000 + 700] ^= 1
            self.assertEqual(self.wrong(Table(r)), [c])
        r = bytearray(self.t.rom)
        r[self.t.tab + 8 * NAME] = 1 - self.t.first & 255
        self.assertEqual(self.wrong(Table(r)), [NAME])


@unittest.skipUnless(PRE, "no build with round 9's own sounds")
class Memory(unittest.TestCase):
    """msx/opl4/okiload.asm, run from the ROM against a model of the chip's memory"""

    def chain(self, kb, prefix=None, latch=False):
        """what is missing after each of these start-ups, the memory kept from one to the next"""
        ram, out = None, []
        for st_map in (255, 0, 7, 7, 255, 7):                               # (the front at power-on, round 1, round 9, a life lost to the end, the front, round 9)
            ram = startup.run(prefix or PRE, phrases=ram is not None, boot=ram is None, kb=kb, st_map=st_map, ram=ram, latch=latch)[0].ram
            out.append(missing(ram))
        return out

    def test_every_size(self):
        one = [[NAME, SHELL], [NAME, SHELL], [CRY, SHELL], [CRY, SHELL], [NAME, SHELL], [CRY, SHELL]]
        for kb in (128, 256, 640, 2048):
            self.assertEqual(self.chain(kb), one if kb == 128 else [[]] * 6, f"{kb} KB")
        self.assertEqual(self.chain(128, latch=True), one)

    def test_only_one_phrase_has_to_go(self):
        """round 9 asks for no $4F, and no other round's recordings ask for $4B"""
        if not (RUNS / "n9q/sound.txt").exists():
            self.skipTest("no runs of step ot1's")
        sent = {int(ln.split()[3], 16) for f in RUNS.glob("n9*/sound.txt") for ln in f.read_text().splitlines() if ln[0] != "#"}
        self.assertIn(NAME, sent)
        self.assertNotIn(CRY, sent)

    def test_a_reset_in_the_exchange(self):
        base = startup.run(PRE, phrases=False, kb=128, st_map=0)[0].ram
        for cut in (50, 60, 64, 1000, 4000):                                # (that many bytes written, then nothing more: the start-ups after it)
            ram = startup.run(PRE, kb=128, st_map=7, ram=bytearray(base), cut=cut)[0].ram
            for st_map, told in ((255, [NAME, SHELL]), (7, [CRY, SHELL])):
                self.assertEqual(missing(startup.run(PRE, kb=128, st_map=st_map, ram=bytearray(ram))[0].ram), told, f"{cut} bytes, then map {st_map}")

    def test_a_loader_without_it_is_told(self):
        """the ROM with okl_sw's question answered no: 128 KB have no $4B in round 9"""
        lab, main = labels(PRE + ".far16.labels"), labels(PRE + ".labels")
        rom = bytearray(Path(PRE + ".rom").read_bytes())
        a = main["FAR16_BANK"] * BANK + lab["okl_sw"] - 0xA000
        k = rom.index(b"\xfe\x07", a, a + 64)                               # cp 7 (st_map)
        rom[k + 1] = 99
        with tempfile.TemporaryDirectory() as d:
            for f in Path(PRE).parent.glob(Path(PRE).name + ".*labels"):
                shutil.copy(f, Path(d) / f.name)
            pre = str(Path(d) / Path(PRE).name)
            Path(pre + ".rom").write_bytes(rom)
            self.assertEqual(self.chain(128, pre), [[NAME, SHELL]] * 6)


@unittest.skipUnless(PRE and SIM and (RUNS / "n9q/trace.txt").exists() and (CAP / "sound.wav").exists(), "no build, no C compiler, or no runs of step ot1's")
class Play(unittest.TestCase):
    """the arcade's round 9 by its own keys in the small machine"""

    @classmethod
    def setUpClass(cls):
        cls.was = os.environ.get("OT_RUNS")
        os.environ["OT_RUNS"] = str(RUNS)
        import machine
        import r9snd
        cls.s, cls.machine, cls.rom = r9snd, machine, r9snd.Rom(PRE)

    @classmethod
    def tearDownClass(cls):
        os.environ.pop("OT_RUNS", None) if cls.was is None else os.environ.__setitem__("OT_RUNS", cls.was)

    # --- the talk on 128 KB
    def test_the_talk_on_128_kb(self):
        """the voice is heard whole, and at that moment its bytes are there (the ending's start-up, soon after, puts $4F back)"""
        class Look(self.s.r7snd.Ear):
            WAVE = 128

            def run(q, *a, **k):
                r = super().run(*a, **k)
                if not said and any(c == NAME for _, c in getattr(q, "phr", ())):
                    said.append(bytes(q.wave(0, 128 * 1024)))
                return r
        said, was, self.s.r8cmp.Machine = [], self.s.r8cmp.Machine, Look
        try:
            lg, v = self.s.heard(PRE, "n9k", self.rom, 1)
        finally:
            self.s.r8cmp.Machine = was
        self.assertEqual([(s.heard > 0.5, s.late < 25.0) for s in v if s.cmd == NAME], [(True, True)])
        self.assertEqual(missing(said[0]), [CRY, SHELL])
        self.assertEqual(missing(bytes(lg.m.wave(0, 128 * 1024))), [NAME, SHELL])

    # --- every command
    def judge(self, prefix, run):
        """r7snd's own verdict on a run, both machines: (its exit code, what it says)"""
        out, was = io.StringIO(), sys.argv
        sys.argv = ["r9snd.py", prefix, run]
        try:
            with contextlib.redirect_stdout(out):
                bad = self.s.main()
        finally:
            sys.argv = was
        return bool(bad), out.getvalue()

    def emptied(self, folder, *rows):
        """the build with these rows' lengths 0"""
        for f in Path(PRE).parent.glob(Path(PRE).name + ".*"):
            if f.suffix != ".rom":
                shutil.copy(f, Path(folder) / f.name)
        r = bytearray(Path(PRE + ".rom").read_bytes())
        for c in rows:
            a = Table(r).tab + 8 * c
            r[a + 3:a + 5] = b"\0\0"
        pre = str(Path(folder) / Path(PRE).name)
        Path(pre + ".rom").write_bytes(r)
        return pre

    def test_every_command_of_a_run(self):
        bad, said = self.judge(PRE, "n9d1")
        self.assertFalse(bad, said[-600:])
        self.assertRegex(said, r"r7snd: \d\d commands of the arcade's, 0 faults")
        with tempfile.TemporaryDirectory() as d:
            bad, said = self.judge(self.emptied(d, 0x08), "n9d1")
            self.assertTrue(bad)
            self.assertIn("AN EMPTY ROW", said)

    def empty(self, rom):
        """the commands of every run of round 9 that end in an empty row and are heard in the arcade"""
        sent = {int(ln.split()[3], 16) for f in RUNS.glob("n9*/sound.txt") for ln in f.read_text().splitlines() if ln[0] != "#"}
        self.assertGreater(len(sent), 40)
        cap, r7 = self.s.capture(rom, CAP), self.s.r7snd
        return {c for c in sent - {r7.COIN} if c < 0x50 and c not in r7.TUNES and c in cap and cap[c][1] and not rom.row(c)["n"]}

    def test_no_empty_row(self):
        self.assertEqual(self.empty(self.rom), set())
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(self.empty(self.s.Rom(self.emptied(d, UP, NAME))), {UP, NAME})

    # --- ED-209's guns
    def fight(self, build=None, opl=1):
        """({command: how long each of its sounds is heard in the fight, 0 for one that never begins}, what cuts the missile's launch, how long the stomps play that a gun ends);
        MAME's keys, an OPL4 or none"""
        t = self.s.r9cmp.boss(self.s.r9cmp.trace("n9q"))
        v = [s for s in self.s.heard(PRE, "n9q", self.rom, opl, build=build)[1] if s.tick > t]
        return ({c: [s.heard or 0 for s in v if s.cmd == c] for c in (STOMP, UP, SHELL, LOB)}, {s.end for s in v if s.cmd == UP and s.end != ""},
                [s.heard for s in v if s.cmd == STOMP and s.end in (SHELL, LOB)])

    def test_the_guns_after_the_stomp(self):
        q, cut, stomps = self.fight()
        self.assertEqual([len(q[c]) for c in (STOMP, UP, SHELL, LOB)], [34, 20, 82, 13])
        self.assertEqual([sum(t > 0 for t in q[c]) for c in (STOMP, SHELL, LOB)], [34, 82, 13])      # (every one of them)
        self.assertGreater(min(stomps), 0.26)                               # (never a stomp's loud part)
        self.assertEqual(sum(t > 0 for t in q[UP]), 20)
        self.assertFalse(cut & {STOMP, SHELL, LOB})                         # (the missile's launch: whole, or cut by his own shot)
        q = self.fight(opl=0)[0]                                            # (without an OPL4 the voices of the two men hold the slot too)
        self.assertGreaterEqual(sum(t > 0 for t in q[SHELL]), 45)
        self.assertGreaterEqual(sum(t > 0 for t in q[STOMP]), 15)

    def test_a_stomp_that_keeps_them_out_is_told(self):
        b, lab = self.machine.Build(PRE), labels(LABELS)
        places = [k * BANK + lab["e5_quiet"] - 0xA000 for k in range(256)]
        at, = [a for a in places if bytes(b.buf[a:a + 2]) == b"\xf5\x3a" and bytes(b.buf[a + 4:a + 6]) == bytes([0xFE, STOMP])]
        k = bytes(b.buf[at:at + 24]).index(b"\xfe\x2c")                     # cp 2Ch: the high byte of the stomp's samples left
        self.assertAlmostEqual((self.rom.row(STOMP)["n"] - 0x2C00) / 7849.9, 8 / 29.97, delta=0.01)      # (its first 8 ticks are its own)
        b.buf[at + k + 1] = 0
        q, _, stomps = self.fight(b)
        self.assertEqual((sum(t > 0 for t in q[LOB]), stomps), (0, []))
        self.assertEqual(sum(t > 0 for t in q[SHELL]), 82)                  # (the shells are out of its way)


if __name__ == "__main__":
    unittest.main()
