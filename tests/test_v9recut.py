"""K4b: tools/v9k/v9recut.py keeps a picture's pixels, banks, flash and depth order, and cuts to the pixels."""
import os
import sys
import unittest

try:
    import numpy as np
except ImportError:                     # (make test's python3 -I: run it with the shared venv's python)
    np = None

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools", "v9k"))
RC = None
if np is not None:
    import v9recut as RC  # noqa: E402


def cell(rows, cols, pen):
    img = np.zeros((16, 16), np.uint8)
    img[rows[0]:rows[1], cols[0]:cols[1]] = pen
    return img


@unittest.skipIf(np is None, "numpy (the shared venv ~/.venvs/msxports)")
class TestRecut(unittest.TestCase):
    def test_pixels_banks_flash_order(self):
        rng = np.random.default_rng(7)
        for _ in range(60):
            grp = []
            for k in range(rng.integers(1, 7)):
                img = (rng.random((16, 16)) < 0.3) * rng.integers(1, 16, (16, 16))
                img[:rng.integers(0, 12)] = 0
                grp.append((img.astype(np.uint8), int(rng.integers(2, 4)), bool(rng.random() < 0.2),
                            int(rng.integers(-40, 24)), int(rng.integers(-60, 8))))
            cells, stats = RC.Cells(), []
            out = RC.recut_group(grp, cells, stats)
            RC.check(grp, out, cells)
            for cid, fx, fy, fl, ox, oy in out:
                self.assertTrue(cells.imgs[cid].any())

    def test_trimmed(self):
        # two arcade cells stacked, their pixels 10 rows in all: one sprite, on 16 lines instead of 32
        grp = [(cell((10, 16), (0, 8), 5), 2, False, 0, -32), (cell((0, 4), (0, 8), 6), 2, False, 0, -16)]
        cells, stats = RC.Cells(), []
        out = RC.recut_group(grp, cells, stats)
        RC.check(grp, out, cells)
        self.assertEqual(len(out), 1)
        self.assertEqual(stats[0][1][1], 1)

    def test_mirror_shares_cells(self):
        a = [(cell((0, 16), (0, 5), 3), 3, False, -20, -16), (cell((2, 9), (3, 16), 4), 3, False, -4, -16)]
        b = [(p[0][:, ::-1].copy(), p[1], p[2], -16 - p[3], p[4]) for p in a]
        cells, stats = RC.Cells(), []
        RC.recut_group(a, cells, stats)
        n = len(cells.imgs)
        out = RC.recut_group(b, cells, stats)
        RC.check(b, out, cells)
        self.assertEqual(len(cells.imgs), n)


if __name__ == "__main__":
    unittest.main()
