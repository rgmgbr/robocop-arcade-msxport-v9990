"""The eyes (eq2v): tools/v9k/eq2/film.py draws a film as tools/v9990screen.py does, and tools/v9k/eq2/look.py finds each kind of fault put into a made-up game
of forty pictures (two layers that scroll, a figure of six cells that walks), once each, and nothing in the same game without them."""
import struct
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

try:
    import numpy as np
except ImportError:
    np = None

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/v9k/eq2")]


@unittest.skipIf(np is None, "numpy is not here")
class Eyes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import film
        import look
        cls.film, cls.look = film, look
        look.Eye.store = set()                  # (no built data: every cell counts as made)

        class NoMaps:
            def wrong(self, fr, ch):
                return None
        look.Eye.maps = NoMaps()
        g = np.random.default_rng(3)
        v = np.zeros((4096, 128), np.uint8)
        v[0:512] = g.integers(0, 256, (512, 128)) & np.where(g.random((512, 128)) < 0.5, 0, 255)      # layer A's cells, half of them holes
        v[2048:2560] = g.integers(1, 16, (512, 128)) * 17
        v[1536:1552] = 0x55
        for base in (3968, 4032):
            n = g.integers(0, 2048, (64, 64)).astype("<u2")
            v[base:base + 64] = n.view(np.uint8).reshape(64, 128)
        cls.first = v

    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.dir = Path(t.name)

    def make(self, fault=None, at=19, n0=600):
        """forty pictures of two frames each; the fault in picture AT"""
        F = self.film
        v = self.first.copy()
        pal = np.zeros(256, np.uint8)
        for i in range(64):
            pal[4 * i:4 * i + 3] = (i % 32, (i * 5) % 32, (i * 11) % 32)
        with open(self.dir / "ey.bin", "wb") as f:
            old, n, shown = None, n0, 0
            for k in range(40):
                w = v.copy()
                regs = np.zeros(64, np.uint8)
                x = 2 * k
                if fault == "scroll" and k == at:
                    x -= 6
                regs[[6, 8, 13, 15, 25]] = 5, 0x82, 4, 0, 12
                regs[19], regs[20], regs[23], regs[24] = x & 7, x >> 3, x & 7, x >> 3
                p = pal.copy()
                fx = 100 + k - (8 if fault == "figure" and k == at else 0)
                w[2044:2048] = 0
                w[2044:2048].reshape(128, 4)[:, 3] = 0x10
                if not (fault == "gone" and k == at or fault == "taken" and k > at):
                    for i in range(6):
                        w[2044 + i // 32].reshape(32, 4)[i % 32] = (90 + 16 * (i // 2), i, fx + 16 * (i % 2), 0xC0 if fault in ("taken", "left") else 0x40)
                    if fault == "crowd" and k == at:
                        for i in range(6, 30):
                            w[2044 + i // 32].reshape(32, 4)[i % 32] = (90, i % 6, 8 * i % 240, 0x40)
                # (each cell of the figure has its own dots; the pose changes every third picture)
                for i in range(6):
                    w[1536:1552, 8 * i:8 * i + 8] = 0x11 * (1 + 2 * i + k // 3 % 2)
                if fault == "patch" and k == at:
                    w[1536:1552, 0:16] = 0xEE
                if fault == "tile" and k == at:
                    y, c = 10, (x >> 3) + 12
                    w[4032 + y, 2 * c:2 * c + 4] = self.first[4032 + 40, :4]
                    w[3968 + y, 2 * c:2 * c + 4] = self.first[3968 + 40, :4]
                stands = 6 if fault == "held" and k == at else 2
                if fault == "palette" and k == at:
                    p[4:12] = 31
                shown += 1
                for rep in range(stands):
                    t = n * F.FRAME
                    over = fault == "last" and k >= at          # (a round's end: its last frame in other colours, then the display off)
                    if over and k == at and rep == 1:
                        p[4:12] = 31
                    if fault in ("taken", "left") and k >= at and (k > at or rep):
                        p[192:] = 31                            # (a text's own colours changed; "taken": its sprites go out of the table before the beam comes to them)
                    if over and k > at:
                        regs[8] = 0x02
                    text = 2 * (over or fault in ("taken", "left") and k >= at)          # (no play: a passage)
                    st = F.STATE.pack(1, 1, text, text, n // 2, x, 50, 200, 100, 0, 9, 3, 1, 0, 0, 0, 0)
                    r = bytearray(516)
                    r[6], r[515] = shown, 1
                    r += np.array([2 * i + k // 3 % 2 for i in range(6)] + [0xFFFF] * 250, "<u2").tobytes()          # (what the program holds each pattern for)
                    if fault == "miss" and k >= at:
                        r[11] = 3
                    ev = b""
                    for kind, line in (("A", 0), ("B", 212)):
                        d = np.nonzero((w != old).any(1))[0] if old is not None else np.arange(4096)
                        d = b"".join(struct.pack("<h", int(i)) + w[i].tobytes() for i in d)
                        old = w.copy()
                        if fault == "late" and k == at and rep == 0 and kind == "A":
                            w[4032 + 4:4032 + 20] ^= 3                  # (the names of layer B under the beam)
                        if fault == "taken" and k == at and rep == 1 and kind == "A":
                            w[2044:2048].reshape(128, 4)[:, 3] = 0x10   # (the figure out of the table before the beam comes to it)
                        if kind == "A":
                            if fault == "tear" and k == at + 0 and rep == 1:
                                ev = struct.pack("<d3B", t - F.FRAME + 100 * F.LINE, 2, 19, (x + 3) & 7)
                            if fault == "switch" and k == at and rep == 1:
                                ev = struct.pack("<d3Bd3B", t - F.FRAME + 100 * F.LINE, 2, 8, 0x02, t - F.FRAME + 101 * F.LINE, 2, 8, 0x82)
                            if fault == "switch" and k == 0 and rep == 1:
                                ev = struct.pack("<d3B", t - F.FRAME + 230 * F.LINE, 2, 8, 0x82)
                        head = st + bytes(r) + struct.pack("<i", len(ev)) + ev if kind == "A" else b""
                        c = zlib.compressobj(1, zlib.DEFLATED, -15)
                        z = c.compress(head + regs.tobytes() + p.tobytes() + d) + c.flush()
                        f.write(struct.pack("<cidii", kind.encode(), n, t + line * F.LINE, line, len(z)) + z)
                    n += 1
        e = self.look.Eye(self.dir).go()
        return {(q["kind"]) for q in e.ev if q["kind"] not in ("change", "cell")}, e

    def test_a_right_game_is_quiet(self):
        kinds, e = self.make()
        self.assertEqual(kinds, set(), [q for q in e.ev if q["kind"] in kinds][:3])
        self.assertEqual(dict(e.hist["1"]), {2: 39})

    def test_each_fault_is_found(self):
        for fault, kind in (("patch", "flash"), ("patch", "slot"), ("gone", "hole"), ("scroll", "back"), ("figure", "back"), ("tile", "tile"), ("held", "held"), ("miss", "miss"), ("tear", "slip"),
                            ("late", "slip"), ("switch", "disp"), ("palette", "repaint"), ("palette", "band"), ("crowd", "cut"),
                            ("last", "last"), ("last", "repaint"), ("palette", "passing")):
            kinds, _ = self.make(fault)
            self.assertIn(kind, kinds, fault)

    def test_a_text_taken_away_under_the_beam_is_not_repainted(self):
        self.assertIn("repaint", self.make("left")[0])
        self.assertNotIn("repaint", self.make("taken")[0])

    def test_a_film_that_is_not_whole_is_told(self):
        import contextlib
        import io
        for fault, words in ((None, "0 out of row, 0 off their time by a line or more; palette not as written 0"), ("palette", "palette not as written 2")):
            self.make(fault)                        # (the second: colours that nobody wrote)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.film.main(["--trust", str(self.dir)])
            self.assertIn(words, out.getvalue())

    def test_two_films_beside_each_other(self):
        import beside
        for name, fault, n0 in (("old", None, 600), ("later", None, 601), ("tile", "tile", 600), ("colour", "palette", 600)):
            self.make(fault, n0=n0)
            (self.dir / name).mkdir()
            (self.dir / "ey.bin").rename(self.dir / name / "ey.bin")
        count, events = beside.beside(self.dir / "old", self.dir / "later")             # (the same pictures a frame later: no difference)
        self.assertEqual((dict(count["1"]), events), ({"same": 40}, []))
        for name in ("tile", "colour"):
            count, events = beside.beside(self.dir / "old", self.dir / name)
            self.assertEqual(dict(count["1"]), {"same": 39, "differ": 1}, name)
            (t, was, n, box, colours, _, _, at), = events
            self.assertAlmostEqual(t, was, 6)
            self.assertGreater(n, 40)
            self.assertEqual(len(beside.groups(events)), 1)
            if name == "tile":
                self.assertEqual((box[1], box[3]), (80, 88))                            # (names of row 10, two cells)

    def test_a_colour_that_an_entry_never_has_in_the_round(self):
        import colours
        runs = {}
        for name, fault, at in (("known", None, 19), ("same", None, 19), ("other", "palette", 7)):
            self.make(fault, at)
            (self.dir / name).mkdir()
            (self.dir / "ey.bin").rename(self.dir / name / "ey.bin")
            runs[name] = colours.seen(self.dir / name)
            self.assertEqual(colours.seen(self.dir / name), runs[name])                  # (the kept one is the read one)
        self.assertEqual(colours.new(set(runs["known"]), runs["same"]), [])
        l = colours.new(set(runs["known"]), runs["other"])
        self.assertEqual({k for k, _ in l}, {("1", 1, 0x7FFF), ("1", 2, 0x7FFF)})
        self.assertEqual({v[0] for _, v in l}, {1})

    def test_a_digit_that_is_wrong_for_a_picture(self):
        """hudboxes.py: a digit's own dots, twenty of them, for one picture between two that agree; not a digit that changes and stays, not the dark wall that moves behind"""
        import hudboxes
        g = np.random.default_rng(5)
        def box(d):
            p = (g.integers(0, 9, (18, 44)) * 0x421).astype(np.uint16)          # (the wall: greys below 9, others in every picture)
            for i in range(3):
                p[4:12, 10 * i + 2:10 * i + 4 + (d + i) % 5] = 28 << 10 | 28 << 5
            return p
        right = [(k / 30, box(k // 10)) for k in range(40)]
        self.assertEqual(hudboxes.odd(right), [])
        wrong = right[:15] + [(15 / 30, box(3))] + right[16:]
        self.assertEqual([t for t, _ in hudboxes.odd(wrong)], [0.5])

    def test_a_band_that_comes_a_line_late(self):
        """the colours of the band above on line 33 for one frame: told, with the dots that show them; a change that stays is none"""
        import lateband
        pals = np.zeros((212, 64), np.uint16)
        pals[33:, 5] = 0x1F
        idx = np.zeros((212, 256), np.uint8)
        late = pals.copy()
        late[33, 5] = 0
        self.assertEqual(lateband.late(pals, late, pals, idx), [(33, 0)])                   # (no dot of that entry on the line: nothing to see)
        idx[33, 40:47] = 5
        self.assertEqual(lateband.late(pals, late, pals, idx), [(33, 7)])
        self.assertEqual(lateband.late(pals, pals, pals, idx), [])
        self.assertEqual(lateband.late(pals, late, late, idx), [])

    def test_a_closing_and_an_opening_go_by_black_lines(self):
        import shutters
        g = np.random.default_rng(5)
        play = g.integers(1, 1 << 15, (212, 256)).astype(np.uint16)
        pink = 28 << 10 | 9 << 5 | 25

        def film(pen):                              # (it opens from black, stands, closes to black: every other line from the top, then the others; PEN on the lowest 16 lines)
            lines = [y for a in (0, 1) for y in range(a, 212, 2)]
            blind = np.zeros((212, 256), np.uint16)
            blind[196:] = pen
            t, out = 0.0, [(0.0, False, "5", blind * 0)]
            for shut in [lines[4 * k:] for k in range(54)] + [[]] * 40 + [lines[:4 * k] for k in range(1, 54)]:
                p = play.copy()
                p[shut] = blind[shut]
                t += 1 / 60
                out.append((t, True, "5", p))
            return out + [(t + 1 / 60, False, "5", blind * 0)]
        r = [(kind, w and w["dots"]) for kind, _, (_, _, _, w) in shutters.shutters(film(0))]
        self.assertEqual(r, [("opening", None), ("closing", None)])
        r = {kind: w for kind, _, (_, _, _, w) in shutters.shutters(film(pink))}
        self.assertEqual(set(r), {"opening", "closing"})
        for kind, w in r.items():
            self.assertGreater(w["dots"], 1000, kind)
            self.assertGreaterEqual(w["box"][1], 196, kind)
            self.assertEqual(w["colours"][0][0], pink, kind)

    def test_the_drawing_is_v9990screens(self):
        import v9990screen as V
        self.make()
        fr = list(self.film.Film(self.dir / "ey.bin").frames())[-1]
        c = self.film.Chip()
        for r in self.film.records(self.dir / "ey.bin"):
            c.put(r.lines, r.data)
        d = V.Dump(c.vram.tobytes(), [int(v) for v in fr.regs], [int(v) for v in fr.pal])
        want = np.array(V.render(d)[0], np.int64)
        got = np.stack([fr.rgb >> 10, fr.rgb >> 5 & 31, fr.rgb & 31], -1).astype(np.int64)
        self.assertTrue(np.array_equal(want, got))


if __name__ == "__main__":
    unittest.main()
