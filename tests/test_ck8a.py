"""Step ck8a (2026-12-23): GAME OVER in round 8 (msx/v9k/v9pic8.asm m8_win, what 4). As its 4 seconds end the front's names are written while it is still shown (msx/v9k/v9shut4.asm sh_over): on five of
the seven floors they stand on the same rows as its black bitmap. In the other rounds the layer's bank is all black meanwhile, and nobody sees them; round 8's walk has layer A in bank 1, whose colours
stayed: one frame or two of the beams' and the spikes' cells over the upper half of the screen, after 10 game overs of 14.

Played in the small machine (tools/v9k/sim): the last life lost in the hall; every frame from GAME OVER's first to the black behind it is GAME OVER's. With the walk's bank there (a wrong input) one is not."""
import ctypes
import importlib.util
import shutil
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools/v9k/sim")]
from test_eq1w import labels, newest  # noqa: E402

PRE = newest()
if PRE and not (Path(PRE + ".far53.labels").exists() and "m8k0" in labels(PRE + ".far53.labels")):
    PRE = None                                                              # (a build from before this step)
SIM = (shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")) and importlib.util.find_spec("numpy")
FRAMES = 640


@unittest.skipUnless(PRE and SIM, "no build with round 8's GAME OVER in bank 0, no C compiler or no numpy")
class GameOver(unittest.TestCase):
    def frames(self, patch=None):
        """every frame from his death on, the last life lost in the hall of 1F"""
        import numpy as np
        from machine import Build, Machine, enter
        b = Build(PRE)
        if patch:
            patch(b)
        m = Machine(b, 1, noise=5)
        m.run(until=8.0)
        enter(m, 8)
        end = m.t + 60
        while m.t < end and (m.peek("V9_HOLD") or m.peek("flow") or m.peek("st_map") != 6):
            m.run(0.1)
        m.run(1.5)
        m.poke("lives", 1)
        m.poke("r_energy", 0)
        buf = np.zeros((FRAMES, 212, 256), "<u2")
        m.L.m_cap.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_void_p]
        at = m.L.m_get(m.m, 7) + 1                                          # (the frame that runs now is not whole)
        m.L.m_cap(m.m, at, at + FRAMES, buf.ctypes.data)
        while m.L.m_get(m.m, 7) < at + FRAMES:
            m.run(0.1)
        m.L.m_cap(m.m, 0, 0, None)
        return buf

    def odd(self, buf):
        """(how many frames from GAME OVER's first to the black behind it, those that are not its picture)"""
        lit = (buf > 0).sum((1, 2))
        a = next(i for i in range(1, len(buf)) if 0 < lit[i] < 1000 and not lit[i - 1])
        z = next(i for i in range(a, len(buf)) if not lit[i])
        return z - a, [i - a for i in range(a, z) if (buf[i] != buf[a]).any()]

    def test_nothing_but_game_over(self):
        n, odd = self.odd(self.frames())
        self.assertGreater(n, 230)                                          # (4 seconds and what comes behind them)
        self.assertEqual(odd, [])

        def walk(b):                                                        # (a wrong input: layer A in the walk's bank, as before this step)
            lab = labels(PRE + ".far53.labels")
            at = lab["FAR53_BANK"] * 8192 + lab["m8_win"] - 0xA000 + 11
            self.assertEqual(bytes(b.buf[at:at + 2]), b"\x06\x00")
            b.buf[at + 1:at + 2] = b"\x01"
        self.assertTrue(self.odd(self.frames(walk))[1])


if __name__ == "__main__":
    unittest.main()
