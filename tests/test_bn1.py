"""Step bn1: the bonus round's data for the V9990 (tools/v9k/bn1/mkv9bonus.py -> build/v9k/bonus), through the model of
the picture (tools/v9k/bn1/p1model.py) and the round's rules in Python (tools/v9k/bn1/rules.py):

- the tables and the streams hold together;
- the range, in the text states and in the play, is the arcade's; the colours that the blank puts back are the play's;
- every target's, the gun's and the burst's picture is the arcade's pixel by pixel but for the listed colours;
- the lock box is the arcade's at any place, its edges half in layer A, never more than 2 sprites a line;
- 15 sprites a line at most whatever a player does (16 is the V9990's limit), and in random rounds; each bank's sprites stay
  on the lines where their colours are loaded; the picture is the same wherever the palettes' changes fall within the
  allowed lines.

Skipped without a build tree (BUILD, else build/) or numpy (run it with the shared venv's python)."""
import json
import os
import random
import sys
import unittest
from pathlib import Path

try:
    import numpy as np
    from PIL import Image  # noqa: F401  (tools/v9k/bn1/arc.py's)
except ImportError:
    np = None

ROOT = Path(__file__).resolve().parent.parent
BUILD = Path(os.environ.get("BUILD") or ROOT / "build")
BON, PROG, PAL = BUILD / "v9k" / "bonus", BUILD / "arcade" / "maincpu.bin", BUILD / "mame" / "bonus0"
ZIP = ROOT / "arcade" / "robocop.zip"
READY = np is not None and all(p.exists() for p in (BON / "v9bonus.json", PROG, PAL / "frame_pal.bin", ZIP))
if READY:
    sys.path.insert(0, str(ROOT / "tools" / "v9k" / "bn1"))
    sys.path.insert(0, str(ROOT / "tools"))
    import msxbonus as MB  # noqa: E402
    import p1model as P  # noqa: E402
    import rules as R  # noqa: E402
    from arc import Gfx, V, palette  # noqa: E402
GREEN = (0, 28, 0)


def blank(**kw):
    """A state with nothing on the range but the crosshair at the top left and the gun out of the way."""
    st = {"play": True, "shown": True, "up1": True, "score": [None] * 8, "hi": [None] * 8, "hits": [0, 0], "time": [3, 0],
          "bar": [8] * 5 + [None] * 4, "texts": [], "cycle": None, "pct": [None] * 3, "points": [None] * 5, "objs": [],
          "gun": (0, 600, 208), "cross": (16, 40), "box": None}
    st.update(kw)
    return st


@unittest.skipUnless(READY, "no build tree with build/v9k/bonus, or no numpy")
class BonusDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.D = P.Data(BON)
        cls.prog = PROG.read_bytes()
        cls.gfx = Gfx(ZIP)
        pal8 = palette((PAL / "frame_pal.bin").read_bytes(), (PAL / "frame_palx.bin").read_bytes())
        pal = [tuple(int(v) for v in V.to5(np.asarray(c))) for c in pal8]
        cls.spal, cls.bpal = pal[256:512], pal[512:768]
        cls.merges = {(tuple(m["from"]), tuple(m["to"])): set(m["pids"]) for m in cls.D.info["merges"]}

    def render(self, st, lines=None):
        pic, most, lost = P.render(self.D, st, lines or P.LINES)
        self.assertEqual(lost, 0)
        return pic

    def test_tables(self):
        e = self.D.eq
        self.assertEqual(len(self.D.tab), e["V9B_TLEN"])
        for n, v in e.items():
            if n.startswith("V9B_X") or n in ("V9B_NA", "V9B_NL", "V9B_PO", "V9B_LB", "V9B_LE", "V9B_BX", "V9B_PP", "V9B_PT"):
                self.assertLess(v, e["V9B_TLEN"], n)
        self.assertLess(self.D.NA.max(), e["V9B_NAP"])
        self.assertLess(self.D.NL.max() + 7, e["V9B_NAP"])
        self.assertTrue((self.D.NL[2:25] > 0).all(), "a cell of rows 2-24 without its versions with the line")
        self.assertLess(self.D.namesB.max(), e["V9B_NBP"])
        colours = list(self.D.tab[e["V9B_PP"]:e["V9B_XPLAY"]]) + list(self.D.tab[e["V9B_CP"]:e["V9B_TLEN"]])
        self.assertLess(max(colours), 32)
        for k in range(120):                    # the poses: whole pieces, then 80h to the record's end
            rec = self.D.tab[e["V9B_PO"] + 16 * k:e["V9B_PO"] + 16 * k + 16]
            n = next((i for i in range(4) if rec[4 * i] == 0x80), 4)
            self.assertGreater(n, 0)
            self.assertTrue(all(b == 0x80 for b in rec[4 * n:]))
            self.assertTrue(all(rec[4 * i + 2] < e["V9B_NSP"] and rec[4 * i + 3] & 0x3F == 0x20 for i in range(n)))

    def test_range(self):
        words = np.array([MB.W(self.prog, 0x33EB8 + 2 * k) for k in range(256)], np.int64).reshape(16, 16)
        pens = self.gfx.tiles[(words & 0xFFF) % len(self.gfx.tiles)].transpose(0, 2, 1, 3).reshape(256, 256).astype(np.int64)
        arc = np.array(self.bpal, np.int64)[np.repeat(np.repeat(words >> 12, 16, 0), 16, 1) * 16 + pens][32:224]
        for st in (blank(cross=None, play=False), blank(cross=None, play=False, texts=["OVER"]), blank()):
            pic, hid = self.render(st), self.front(st)
            if st["cross"]:
                hid[8:200, st["cross"][0] - 1] = True
            self.assertTrue((pic[8:200] == arc)[~hid[8:200]].all(), st["texts"])
            for r, c in ((0, 100), (205, 100), (210, 100)):
                self.assertEqual(tuple(pic[r, c]), (0, 0, 0))

    def test_undo(self):
        pp, pt = self.D.rgb("V9B_PP", 192).tolist(), self.D.rgb("V9B_PT", 192).tolist()
        e = self.D.eq
        for n in ("V9B_RB0", "V9B_RB1", "V9B_RB2"):
            a, c = e[n + "_P"] // 4, self.D.rgb(n).tolist()
            self.assertEqual(c, pp[a:a + len(c)], n)
        done = {a for n in ("V9B_RB0", "V9B_RB1", "V9B_RB2") for a in range(e[n + "_P"] // 4, e[n + "_P"] // 4 + e[n + "_N"] // 3)}
        for n in ("V9B_C1R", "V9B_C1GI", "V9B_C1GF", "V9B_C2"):
            at = range(e[n + "_P"] // 4, e[n + "_P"] // 4 + e[n + "_N"] // 3)
            self.assertLessEqual(set(at), done, n + " is not undone in the blank")
            if n in ("V9B_C1R", "V9B_C2"):
                self.assertEqual(self.D.rgb(n).tolist(), [pt[a] for a in at], n)

    def pose(self, at):
        """A pose as the arcade draws it: (5-bit colours, mask, left, top)."""
        pens, pals, left, top = MB.render(MB.pieces(self.prog, at), self.gfx.cells)
        ix = pals.astype(np.int64) * 16 + pens
        return np.array(self.spal, np.int64)[ix], pens > 0, left, top

    def front(self, st):
        """The text layer's opaque pixels (with the crosshair's line when the state has one)."""
        A, out = P.draw(self.D, st)[0], np.zeros((P.H + 4, P.W), bool)
        for r in range(27):
            for c in range(32):
                out[8 * r:8 * r + 8, 8 * c:8 * c + 8] = self.D.pat(0, P.BASE_A + int(A[r, c])) > 0
        return out[:P.H]

    def over(self, pic, pose, x, y):
        """The arcade's pose laid over blank()'s picture at the object's (x, y), behind the crosshair and the texts."""
        col, mask, left, top = pose
        out, hid = pic.copy(), self.front(blank())
        hid[8:200, blank()["cross"][0] - 1] = True
        for r, c in zip(*np.nonzero(mask)):
            py, px = y + top + r - 24, x + left + c
            if 0 <= py < P.H and 0 <= px < 256 and not hid[py, px]:
                out[py, px] = col[r, c]
        return out

    def test_every_pose(self):
        base = self.render(blank())
        for pid in range(60):
            fam = max(f for f, b in MB.FAM_BASE.items() if b <= pid)
            fr, fc = divmod(pid - MB.FAM_BASE[fam], 2)
            pose = self.pose(MB.tree(self.prog, MB.POSES, fam, fr, fc))
            for x, y in {0: ((128, 160), (100, 207)), 1: ((140, 99), (90, 74)), 2: ((96, 130), (160, 130)),
                         4: ((128, 207), (200, 60))}[fam]:
                got, want = self.render(blank(objs=[(pid, 0, x, y)])), self.over(base, pose, x, y)
                for r, c in zip(*np.nonzero((got != want).any(2))):
                    k = tuple(want[r, c].tolist()), tuple(got[r, c].tolist())
                    self.assertIn(k, self.merges, (pid, x, y, r, c))
                    self.assertIn(pid, self.merges[k])
                # locked: palette 15's greens with the same pens
                if fam != 4:
                    lock = self.render(blank(objs=[(pid, 1, x, y)]))
                    pens, _, left, top = MB.render(MB.pieces(self.prog, MB.tree(self.prog, MB.POSES, fam, fr, fc)), self.gfx.cells)
                    green = np.array([self.spal[240 + p] for p in range(16)], np.int64)[pens]
                    self.assertTrue((lock == self.over(base, (green, pens > 0, left, top), x, y)).all(), (pid, "locked"))

    def test_gun(self):
        base = self.render(blank())
        for fr in (0, 1):
            got = self.render(blank(gun=(fr, 120, 208)))
            self.assertTrue((got == self.over(base, self.pose(MB.tree(self.prog, MB.POSES, 3, fr, 0)), 120, 208)).all(), fr)

    def test_lock_box(self):
        S = R.Sprites(self.D)
        for n in range(7):                      # its sprites: never more than 2 a line within the range
            self.assertLessEqual(max((S.box[n][0] << 8 * 100).to_bytes(400, "little")), 2, n)
        rng, text = random.Random(5), self.front(blank(cross=None))
        tree = MB.L(self.prog, 0x173C6 + 8)     # the arcade's box by frame
        for n in range(7):
            pens, _, left, top = MB.render(MB.pieces(self.prog, MB.L(self.prog, tree + 4 * n)), self.gfx.cells)
            for k in range(60):
                cx, cy = rng.randrange(16, 241), rng.randrange(56, 209)
                want = self.render(blank(cross=(cx, cy)))
                for r, c in zip(*np.nonzero(pens)):
                    y, x = cy - 24 + top + r, cx + left + c
                    if 0 <= y < P.H and 0 <= x < P.W and not text[y, x]:
                        want[y, x] = GREEN
                got = self.render(blank(cross=(cx, cy), box=n))
                bad = np.argwhere((got != want).any(2))
                self.assertEqual(len(bad), 0, (n, cx, cy, bad[:3].tolist()))

    def test_rounds(self):
        tab, S = R.Tab(self.prog), R.Sprites(self.D)
        o = R.rounds((PROG, BON, 0, 120))
        self.assertLessEqual(o["max"], 15, o["where"])
        most = R.bound(tab, S)                  # (for any player: nothing can pass it)
        self.assertEqual(int(most.max()), 15)
        self.assertTrue(all(v <= m for v, m in zip(o["lines"][8:200], most[8:200])), "the bound is wrong")
        self.assertLessEqual(o["all"], 125)
        self.assertGreater(o["hits"], 500)
        for (what, bank, lock), (a, b) in R.bank_lines(S, o["seen"]).items():
            if bank == 2 and not lock:          # (bank 2's 1-9 belong to the range from line 114 on)
                self.assertLess(b, 114, what)
            elif bank == 1:                     # (bank 1 is the gun's from line 158 on)
                self.assertGreaterEqual(a, 158, what)
            elif what == "burst":               # (bank 0's 6-14 are the bottom texts' from line 192 on)
                self.assertLess(b, 192)
        # the palettes' changes anywhere in their allowed lines give one picture
        rng = random.Random(1)
        for n in range(4):
            play, r = R.player("lazy", rng, tab), R.Round(tab)
            while r.step(play(r), rng.randrange(65536)):
                if r.k % 97 == 0:
                    st = R.state(r)
                    ref = self.render(st)
                    for lines in ((114, 136, 136, 192), (142, 142, 158, 200), (136, 136, 158, 192), (114, 142, 142, 199),
                                  P.any_lines(r.k)):
                        self.assertTrue((self.render(st, lines) == ref).all(), (n, r.k, lines))


if __name__ == "__main__":
    unittest.main()
