"""The sound's ear, tools/v9k/eq2/ears.py (ck7b): a tune that the recording's end cuts in the middle of a second is measured over what there is of it
(a game recorded to a second that nobody chose for its tune: it stopped the whole report)."""
import contextlib
import io
import sys
import unittest
from pathlib import Path

try:
    import numpy as np
except ImportError:
    np = None

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools/v9k/eq2")]


@unittest.skipIf(np is None, "numpy is not here")
class CutTune(unittest.TestCase):
    def test_the_recording_ends_inside_the_tune(self):
        import ears
        power = np.full(750, 1e-3)              # 7.5 s of sound, a hundredth of a second each

        class Run:
            name, opl, soft = "cut", True, []

            def music(self):
                return power

            def tunes(self):                    # (the log goes on to second 9: the tune asked for at second 1 still plays there)
                return [(1.0, 9.0, 1, "round 1", "the run's end")]

            def cut(self, m, t, u):
                return m[int(t * 100):int(u * 100)]

            def rms(self, side, t, u):
                return -30.0, -20.0

        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rows = ears.levels([Run()], {"tune": {0x33: np.full(6000, 1e-4)}})
        self.assertEqual(len(rows), 1)
        self.assertIn("second by second: +10.0 dB", out.getvalue())
        self.assertEqual(Run.soft, [])


if __name__ == "__main__":
    unittest.main()
