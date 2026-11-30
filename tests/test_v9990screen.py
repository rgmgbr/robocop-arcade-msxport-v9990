"""The V9990 renderer (tools/v9990screen.py) against pictures known independently (K0, 2026-11-30).

The bench's test ROM (msx/v9k/v9test.asm) draws scenes whose every pixel follows from tools/v9k/v9scene.py;
tests/v9k_model.py draws them from that description and the manual's rules alone. The renderer, fed openMSX's
dumps of those scenes, must give the model's picture pixel for pixel:
- tests/data/v9k/*.json.gz: the FS-A1GT run's dumps, cut to the VRAM bytes their pictures read
  (v9990screen.py --fixture), so that `make test` checks them with no openMSX;
- V9K_DUMPS=<a run's dumps folder> (tools/gate/README.md, "The V9990 bench"): every dump of a run, whole, and the
  command engine's copy in them.
The negative controls break the renderer on purpose (the nibble order, the 16-a-line rule, the bitmap modes'
interleave, the back sprite's mask): each must fail, or the check proves nothing.
"""
import glob
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.path.insert(0, HERE)
import v9990screen as V  # noqa: E402
import v9k_model as M  # noqa: E402

FIXTURES = sorted(glob.glob(os.path.join(HERE, "data", "v9k", "*.json.gz")))
_expected = {}


def expected(scene):
    if scene not in _expected:
        _expected[scene] = M.expected(scene)
    return _expected[scene]


def differences(d):
    """(the pixels that differ from the model, the first few) for a loaded dump."""
    pic, warn = V.render(d)
    want = expected(int(d.info["tick"]))
    bad = [(x, y) for y in range(M.H) for x in range(M.W) if pic[y][x] != want[y][x]]
    return len(bad) + len(warn), bad[:5] + warn


def broken_differs(d):
    try:
        return differences(d)[0] > 0
    except (KeyError, IndexError):             # a fixture lacks what a broken renderer reads
        return True


class Fixtures(unittest.TestCase):
    def test_fixtures_present(self):
        scenes = {int(V.load(f).info["tick"]) for f in FIXTURES}
        self.assertEqual(scenes, set(M.S.SCENES), "a fixture for every scene")

    def test_fixtures_match_the_model(self):
        for f in FIXTURES:
            with self.subTest(fixture=os.path.basename(f)):
                n, first = differences(V.load(f))
                self.assertEqual(n, 0, f"{n} pixels differ, first {first}")

    def test_negative_controls(self):
        p1 = [f for f in FIXTURES if int(V.load(f).info["tick"]) in (1, 2)]
        b1 = [f for f in FIXTURES if int(V.load(f).info["tick"]) == 3]
        self.assertTrue(p1 and b1)
        controls = {
            "nibble order": ("layer_index", lambda orig: lambda d, nb, pb, x, y: orig(d, nb, pb, x ^ 1, y), p1),
            "17 a line": ("SPRITES_A_LINE", lambda orig: 17, p1),
            "no back mask": ("BACK_MASKS", lambda orig: False, p1),
            "no interleave": ("bx", lambda orig: lambda d, a: d.v(a), b1),
        }
        for name, (attr, make, files) in controls.items():
            orig = getattr(V, attr)
            setattr(V, attr, make(orig))
            try:
                with self.subTest(control=name):
                    self.assertTrue(any(broken_differs(V.load(f)) for f in files), f"{name}: not caught")
            finally:
                setattr(V, attr, orig)


@unittest.skipUnless(os.environ.get("V9K_DUMPS"), "V9K_DUMPS: a bench run's dumps folder")
class LiveDumps(unittest.TestCase):
    def test_every_dump(self):
        dumps = sorted(p[:-3] for p in glob.glob(os.path.join(os.environ["V9K_DUMPS"], "*.v9")))
        self.assertTrue(dumps)
        for p in dumps:
            with self.subTest(dump=os.path.basename(p)):
                d = V.load(p)
                n, first = differences(d)
                self.assertEqual(n, 0, f"{n} pixels differ, first {first}")

    def test_command_engine_copy(self):
        """After the timings (scene 2's last dump), lines 896-959 of layer A's area hold lines 768-831."""
        dumps = sorted(p[:-3] for p in glob.glob(os.path.join(os.environ["V9K_DUMPS"], "*.v9")))
        late = [p for p in dumps if V.load(p).info["tick"] == "2"][-1:]
        self.assertTrue(late)
        v = V.load(late[0]).vram
        self.assertEqual(v[0x1C000:0x1E000], v[0x18000:0x1A000])


class Bands(unittest.TestCase):
    """K3d: a dump with the HUD's raster palette swaps renders each band of lines with its own palette (lines 0-31,
    32-191, 192-211 as the swaps' schedule), and a dump without bands with its one palette (verify the verifier:
    test 1's single-palette renders showed the play in the HUD's colours)."""

    def dump(self, bands):
        vram = bytearray(0x80000)
        for row in range(8):                    # layer A's pattern 0: colour 1 everywhere (the name tables are 0)
            vram[row * 128:row * 128 + 4] = b"\x11\x11\x11\x11"
        regs = [0] * 64
        regs[8] = 0xC0                          # the display on, the sprites off
        pal = [0] * 256
        pal[4:7] = [9, 9, 9]
        return V.Dump(vram, regs, pal, {}, bands)

    def test_bands(self):
        def p(r, g, b):
            pal = [0] * 256
            pal[4:7] = [r, g, b]
            return pal
        pic, _ = V.render(self.dump([(0, p(31, 0, 0)), (32, p(0, 31, 0)), (192, p(0, 0, 31))]))
        self.assertEqual(pic[0][5], (31, 0, 0))
        self.assertEqual(pic[31][200], (31, 0, 0))
        self.assertEqual(pic[32][0], (0, 31, 0))
        self.assertEqual(pic[191][255], (0, 31, 0))
        self.assertEqual(pic[192][7], (0, 0, 31))
        self.assertEqual(pic[211][100], (0, 0, 31))

    def test_no_bands(self):
        pic, _ = V.render(self.dump([]))
        self.assertEqual({c for row in pic for c in row}, {(9, 9, 9)})


if __name__ == "__main__":
    unittest.main()
