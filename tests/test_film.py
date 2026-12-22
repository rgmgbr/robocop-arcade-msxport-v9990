"""The attract's film (tools/msxfilm.py; its stream build/conv/film1.bin and film2.bin): what the V9990's palette rule asks of it. A palette lands in the next
vertical blank (msx/far15.asm fisr_rom), a command starts at once: a picture copied into the page shown in the frame that asks for its palette stands for one
picture in the colours of the one before. So the fire's first rows showed as a light dotted line in the gun's colours up to test ROM 61 (hw62f)."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONV = ROOT / "build/conv"
FILMS = [CONV / "film1.bin", CONV / "film2.bin"]
COPIES = (0xD0, 0x98)                       # HMMM, LMMM with TIMP: pictures (HMMV clears)


def walk(film):
    """(the arcade's frame, the code, its bytes) of each record; 8 KiB banks (the codes: tools/msxfilm.py)"""
    i, f = 0, 1040
    while film[i]:
        c = film[i]
        n = {1: 1, 2: 32, 3: 4 + film[i + 4], 4: 15, 5: 1, 8: 1}.get(c, 0)
        d = film[i + 1:i + 1 + n]
        yield f, c, d
        if c == 1:
            f += d[0]
        i = (i // 8192 + 1) * 8192 if c == 6 else i + 1 + n


def early(film):
    """the copies into the page shown that stand in the same frame as a palette: [(frame, line)]"""
    shown = pal = None
    out = []
    for f, c, d in walk(film):
        if c == 2:
            pal = f
        elif c == 5:
            shown = d[0] >> 5
        elif c == 4 and d[14] in COPIES:
            y = d[6] | d[7] << 8
            if y // 256 == shown and pal == f:
                out.append((f, y))
    return out


@unittest.skipUnless(all(p.exists() for p in FILMS), "the film is not built")
class FilmTest(unittest.TestCase):
    def setUp(self):
        self.film = b"".join(p.read_bytes() for p in FILMS)

    def test_the_stream_is_read_to_its_end(self):
        w = list(walk(self.film))
        self.assertGreater(len(w), 4000)
        self.assertGreater(w[-1][0], 1600)
        self.assertEqual({c for _, c, _ in w} - set(range(1, 10)), set())

    def test_no_picture_goes_into_the_page_shown_before_its_palette(self):
        self.assertEqual(early(self.film), [])

    def test_the_black_moved_to_the_fires_frame_is_told(self):
        """the stream as it was up to test ROM 61: the wait of a frame between the black palette and the fire's first commands taken out"""
        at, i = None, 0
        for f, c, d in walk(self.film):
            if c == 2 and f == 1332 and not any(d):
                at = i
            i += 1 + len(d) if c != 6 else 8192 - i % 8192
        self.assertIsNotNone(at)
        self.assertEqual(self.film[at + 33:at + 35], bytes([1, 1]))
        old = self.film[:at] + self.film[at + 33:at + 35] + self.film[at:at + 33] + self.film[at + 35:]
        self.assertEqual([f for f, _ in early(old)], [1333, 1333])


if __name__ == "__main__":
    unittest.main()
