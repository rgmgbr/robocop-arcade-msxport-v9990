"""hw61xs (2026-12-22): an effect of the SCC stays whole where both video chips and the music's tick press on its ring at once (tools/v9k/hw61/both.py: the sound
bank's own code of the newest build, with the V9990's blank work, the music left to its end and the OPL4's voices round it, which tools/v9k/hw61/ring.py leaves
out). Commit 7dd79632, whole at every phase in ring.py, lost 50 to 60 samples here once a voice began amid an effect (the V9958's line interrupt armed for a line
that had gone by: no refill till the next blank), and one or two in every other frame behind round 1's long band of colours."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools/v9k/hw61")]
import both  # noqa: E402
import ring  # noqa: E402
from test_eq1w import newest  # noqa: E402


class Both(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p = newest()
        if not p or "pcm_t0:" not in Path(p + ".labels").read_text():
            raise unittest.SkipTest("no build with its label files and the ring's clock")
        cls.b = ring.Build(p)

    def lost(self, phases, most, **k):
        got = {}
        for ph in phases:
            old, out, heard = both.lost(self.b, ph, **k)
            self.assertGreater(heard, 2000)
            if old + out > most:
                got[ph] = (old, out)
        return got

    def test_a_voice_amid_an_effect(self):
        for rnd, voices, phases in ((1, (0x45,), range(6, 30, 4)), (1, (0x45, 0x48), range(10, 46, 6)), (2, (0x45, 0x48), range(2, 38, 6))):
            with self.subTest((rnd, len(voices))):
                self.assertEqual(self.lost(phases, 0, voices=voices, bands=both.BANDS[rnd], tick=lambda n: 20, vi_work=55, opl=0x0A), {})

    def test_the_music_behind_the_blanks_work(self):
        self.assertEqual(self.lost(range(222, 240, 3), 2, bands=both.BANDS[1], tick=lambda n: 6, vi_work=60), {})

    def test_every_phase_with_a_tune(self):
        for rnd, tick, opl in ((1, 25, 0x0A), (2, 6, 0)):
            with self.subTest((rnd, tick)):
                self.assertEqual(self.lost(range(0, 262, 19), 0, bands=both.BANDS[rnd], tick=lambda n: tick, vi_work=45, opl=opl), {})  # noqa: B023


if __name__ == "__main__":
    unittest.main()
