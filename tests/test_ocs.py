"""Step ocs (2026-12-23): round 8's sounds. Every check here is also given a wrong input, and must refuse it.

- $27, a ceiling laser's beam: its row, its samples (the capture's, cut at 0.766 s with a fade to nothing and 64 zeros, all in what one bank can play), the player's own code playing
  it to the end with every sample right, whatever the two video chips do to each other (tools/v9k/hw61/ring.py);
- with MAME's keys (step oc1's runs, $JY_RUNS8; skipped without them): asked for on the arcade's ticks, begun within a blank and a line, with an OPL4 and without (tools/v9k/ocs/r8snd.py);
- no sound that the arcade sends in round 8 ends in an empty row of the effects' table."""
import importlib.util
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools"), str(ROOT / "tools/v9k/hw61"), str(ROOT / "tools/v9k/sim"), str(ROOT / "tools/v9k/ocs")]
from test_eq1w import labels, newest  # noqa: E402

BUILD = Path(os.environ.get("BUILD") or ROOT / "build")
CAP = BUILD / "mame" / "sfx"
RUNS = Path(os.environ.get("JY_RUNS8") or Path.home() / "msxports-work/v9k/oc1_runs/mame")
NUMPY = importlib.util.find_spec("numpy")
SIM = NUMPY and (shutil.which("cc") or shutil.which("gcc") or shutil.which("clang"))
PRE = newest()
if PRE and "R8S_BANK" not in labels(PRE + ".labels"):
    PRE = None                                                              # (a build from before this step)
BANK, NEW, PAD = 8192, 6080, 64
COIN = 0x05                                                                 # (the arcade's coin slot: no machine here has one)
BEAM, KEPT = 0x27, NEW - PAD


@unittest.skipUnless(PRE, "no build with round 8's sound")
class Beam(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import ring
        cls.ring, cls.b = ring, ring.Build(PRE)
        cls.lab = cls.b.lab
        cls.row = cls.b.rom[cls.lab["SND_BANK"] * BANK + cls.lab["sfx_tab"] - 0x8000 + 8 * BEAM:][:8]

    def test_its_row(self):
        """the voice (the YM2203's third FM one) and the level that the arcade gives it, the priority of every effect that is no shot"""
        self.assertEqual((self.row[3] | self.row[4] << 8, *self.row[5:]), (NEW, 0b100, 1, 2))
        self.assertEqual((self.row[0] + self.lab["SFX_BANK"] & 255, self.row[1] | self.row[2] << 8), (self.lab["R8S_BANK"], 0xA000))

    def wrong(self, rom):
        """what is wrong with its bytes in ROM"""
        d, out = rom[self.lab["R8S_BANK"] * BANK:][:NEW], []
        if any(d[KEPT:]):
            out.append("no silence after it")
        s = [v - 256 if v > 127 else v for v in d[:KEPT]]
        if max(map(abs, s[-20:])) > 4 or max(map(abs, s[-200:-100])) < max(map(abs, s[-100:])):
            out.append("it does not fade")
        if max(map(abs, s)) < 90:                                           # (at volume 2 the converter leaves it at 113 of 127)
            out.append("it is too faint")
        return out

    def test_its_bytes(self):
        self.assertEqual(self.wrong(self.b.rom), [])
        a = self.lab["R8S_BANK"] * BANK
        for k, v, told in ((a + KEPT + 5, 9, "silence"), (a + KEPT - 5, 40, "fade")):
            r = bytearray(self.b.rom)
            r[k] ^= v
            self.assertRegex(" ".join(self.wrong(r)), told)
        r = bytearray(self.b.rom)                                           # (at half its strength)
        for k in range(a, a + KEPT):
            r[k] = (r[k] - (r[k] > 127) * 256) // 2 & 255
        self.assertEqual(self.wrong(r), ["it is too faint"])

    @unittest.skipUnless(NUMPY and (CAP / "sound.wav").exists(), "no capture (make sfx)")
    def test_it_is_the_arcade_s(self):
        """beside the capture: the same samples, all of the hum and its decay down to a third"""
        import numpy as np
        import msxsfx
        t0, t1, used, _ = msxsfx.capture(CAP)[BEAM]
        whole = msxsfx.sound_of(*msxsfx.read_wav(CAP / "sound.wav"), t0, min(t1, t0 + 4))[0].astype(float)
        got = np.frombuffer(self.b.pcm(BEAM), np.int8)[:KEPT].astype(float)
        self.assertTrue((got[:-200] == whole[:KEPT - 200]).all())
        rms = [np.sqrt((v ** 2).mean()) for v in (whole[1000:5000], whole[KEPT - 100:KEPT + 100], whole[KEPT:])]
        self.assertLess(rms[1], rms[0] / 3)                                 # (where it is cut it stands 10 dB down, what goes 20 and more)
        self.assertLess(rms[2], rms[0] / 7)

    def test_the_player_goes_through(self):
        """msx/sound.asm's own code, at four distances of the two video chips"""
        for phase in (0, 63, 126, 189):
            h = self.ring.play(self.b, BEAM, 54, phase)
            self.assertEqual((h.bad, h.heard >= KEPT), ([], True), f"{phase} lines apart: {len(h.bad)} samples of {h.heard}")
        spoilt = self.ring.Build(PRE)                                       # (the row's length a bank's too much: what the player reads there is another bank's)
        r = bytearray(self.b.rom)
        r[self.lab["SND_BANK"] * BANK + self.lab["sfx_tab"] - 0x8000 + 8 * BEAM] ^= 1
        spoilt.rom = bytes(r)
        self.assertNotEqual(spoilt.pcm(BEAM)[:NEW], self.b.pcm(BEAM)[:NEW])


@unittest.skipUnless(PRE and SIM and (RUNS / "n8n" / "sound.txt").exists() and (CAP / "sound.wav").exists(), "no build, no C compiler, or no runs of step oc1's")
class Asked(unittest.TestCase):
    """the arcade's walks by their own keys in the small machine"""

    @classmethod
    def setUpClass(cls):
        cls.was = os.environ.get("JY_RUNS")
        os.environ["JY_RUNS"] = str(RUNS)
        import r8snd
        cls.s, cls.rom = r8snd, r8snd.Rom(PRE)
        cls.cap = r8snd.capture(cls.rom, CAP)

    @classmethod
    def tearDownClass(cls):
        if cls.was is None:
            os.environ.pop("JY_RUNS", None)
        else:
            os.environ["JY_RUNS"] = cls.was

    def told(self, prefix, run, opl, until):
        """(the ticks at which the arcade sends $27, the port's, the ones never begun, the longest wait, wrong samples)"""
        cmp7 = self.s.r7snd.r7cmp
        play = cmp7.play
        cmp7.play = lambda *a, **k: play(*a, until=until, **k)
        try:
            lg, v = self.s.heard(prefix, run, self.s.Rom(prefix), opl)
        finally:
            cmp7.play = play
        v = [s for s in v if s.cmd == BEAM]
        m = [s.tick for s in self.s.arcade(run, self.cap, sorted(lg.T)) if s.cmd == BEAM]
        return m, [s.tick for s in v], [s.tick for s in v if s.heard is None], max(s.late for s in v), sum(s.bad for s in v)

    def test_on_the_arcade_s_ticks(self):
        for opl in (1, 0):
            m, p, none, late, bad = self.told(PRE, "n8t", opl, 700)
            self.assertGreater(len(m), 12)
            self.assertEqual(p, m)
            self.assertLessEqual(late, 20.0)
            self.assertEqual(bad, 0)
            self.assertLessEqual(len(none), 2 if opl else 3)                # (an explosion's or a spike's sound asked for in the same tick; without an OPL4 a voice holds the one slot)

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

    def empty(self, rom):
        """the commands of every run of round 8 that end in an empty row and are heard in the arcade"""
        sent = {int(ln.split()[3], 16) for f in RUNS.glob("n8*/sound.txt") for ln in f.read_text().splitlines() if ln[0] != "#"}
        self.assertGreater(len(sent), 40)
        return {c for c in sent - {COIN} if c < 0x50 and c not in self.s.r7snd.TUNES and c in self.cap and self.cap[c][1] and not rom.row(c)["n"]}

    def test_no_empty_row(self):
        self.assertEqual(self.empty(self.rom), set())
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(self.empty(self.s.Rom(self.emptied(d, BEAM))), {BEAM})


if __name__ == "__main__":
    unittest.main()
