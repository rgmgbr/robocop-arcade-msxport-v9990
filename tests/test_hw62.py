"""hw62 (2026-12-22): without an OPL the tune after round 4's boss (the arrest, $31) as loud as round 1's, as in the arcade: a tune of its own, the eleventh.

- the bank's own player (msx/sound.asm x_snd_tick, in the small Z80) gives the SCC and the PSG the same notes for the eleventh tune as for the fifth, the attract's
  $31: the same pitch and waveform on the same channel in the same ticks, over two loops and more, at 60 and at 50 Hz; louder alone, every channel by about as much;
- the ten tunes before it, and their places, are test ROM 61's to the byte; the blob keeps its ten banks and stays below B800h in each: behind that stand other data (oc0, oc2b: the
  Makefile's V9ROOMS, MUS), so all eleven tunes are played whole, at 60 and at 50 Hz, and no byte of theirs is read there; with an OPL the scores are others, in other banks, below B800h too;
- the arrest asks for the eleventh without an OPL and for the fifth with any (msx/arrest9k.asm ar_s3, run): with an OPL 11 is the jingle's number."""
import hashlib
import math
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools/v9k/nf0")]
import z80mini  # noqa: E402
from test_eq1w import labels, newest  # noqa: E402

TEN = "9406cc9f557e5d01e4b54ed199915be23f9b9be879503957c88d7f8065ec431e"      # the ten tunes, 6 KB a bank, and their rows as test ROM 61 has them (the same in 62 to 66)
UP = 6.8            # dB: tools/msxmusic.py UP
PAGE, LOOP = 6144, 768


class Player(z80mini.Z80):
    """the sound's bank of a build with no OPL: tune N asked for, then a VBL a call; after each, what the SCC and the PSG hold"""

    def __init__(self, rom, lab, pal=False):
        self.rom, self.lab, self.raw = rom, lab, bytearray(65536)
        super().__init__(self, self.port)
        s = lab["SND_BANK"] * 8192
        self.raw[0x8000:0x9800] = rom[s:s + 0x1800]
        self.raw[lab["RG9SAV"]] = 2 if pal else 0
        self.psg, self.sel, self.sp = [0] * 16, 0, 0xC800
        self.tunes, self.at, self.high, self.read = range(lab["MUS_BANK"], lab["MUS_BANK"] + 10), None, set(), 0     # what is read of the tunes' banks: from B800h on, and at all

    def rd(self, a):
        a &= 0xFFFF
        if 0xA000 <= a < 0xC000 and self.at in self.tunes:
            self.read += 1
            if a >= 0xA000 + PAGE:
                self.high.add((self.at, a))
        return self.raw[a]

    def wr(self, a, v):
        if a == self.lab["BANK_A000"]:
            self.raw[0xA000:0xC000], self.at = self.rom[v * 8192:v * 8192 + 8192], v
        elif a >= 0xC000 or 0x9800 <= a < 0x9900:
            self.raw[a] = v
        else:
            raise AssertionError(f"a store at {a:04X}h")

    def port(self, p, v):
        if p == 0xA0:
            self.sel = v & 15
        elif p == 0xA1:
            self.psg[self.sel] = v

    def play(self, tune, ticks):
        """[(SCC channels 0-4: (period, volume, waveform), PSG channels A-C: (period, volume), the PSG's mixer)] a VBL"""
        self.raw[self.lab["mus_q"]] = tune
        out = []
        for _ in range(ticks):
            self.call(self.lab["x_snd_tick"])
            r, g = self.raw, self.psg
            out.append(([((r[0x9880 + 2 * c] | r[0x9881 + 2 * c] << 8) & 0xFFF, r[0x988A + c] & 15, bytes(r[0x9800 + 32 * min(c, 3):][:32])) for c in range(5)],
                        [((g[2 * c] | g[2 * c + 1] << 8) & 0xFFF, g[8 + c]) for c in range(3)], g[7]))
        return out


class Built(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = newest()
        if not cls.p:
            raise unittest.SkipTest("no build with its label files")
        cls.rom = Path(cls.p + ".rom").read_bytes()
        cls.lab = {**labels(cls.p + ".labels"), **labels(cls.p + ".snd.labels")}


class Tune(Built):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        n = 2 * LOOP + 100
        cls.runs = {(q, pal): Player(cls.rom, cls.lab, pal).play(q, n) for q in (5, 11) for pal in (False, True)}

    def voices(self, pal):
        """(name, the fifth's [(pitch, level, waveform)], the eleventh's) for the SCC's channels and the PSG's; a level: an amplitude"""
        a, b = self.runs[5, pal], self.runs[11, pal]
        for c in range(5):
            def scc(v):
                return v[0], v[1] * max(abs((x ^ 128) - 128) for x in v[2]), v[2]
            yield f"SCC {c}", [scc(t[0][c]) for t in a], [scc(t[0][c]) for t in b]
        for c in range(3):
            def tone(v):
                return v[0], 10 ** (3 * (v[1] - 15) / 20) if v[1] else 0, None
            yield f"PSG {'ABC'[c]}", [tone(t[1][c]) for t in a], [tone(t[1][c]) for t in b]

    def test_the_same_notes_in_the_same_ticks(self):
        for pal in (False, True):
            sounding = 0
            for name, a, b in self.voices(pal):
                with self.subTest(name, pal=pal):
                    self.assertFalse([k for k, (x, y) in enumerate(zip(a, b)) if x[1] and not y[1]][:9], "ticks in which the eleventh lacks the voice")
                    self.assertFalse([k for k, (x, y) in enumerate(zip(a, b)) if x[1] and x[0] != y[0]][:9], "ticks with another pitch")
                    # where the fifth is silent already (or still) and the eleventh is heard: the same note's end (or beginning)
                    before, after = None, [None] * len(a)
                    for k in range(len(a) - 1, 0, -1):
                        after[k - 1] = a[k][0] if a[k][1] else after[k]
                    for k, (x, y) in enumerate(zip(a, b)):
                        before = x[0] if x[1] else before
                        if y[1] and not x[1]:
                            self.assertIn(y[0], (before, after[k]), f"tick {k}: a note that the fifth has not")
                    for x, y in {(x[2], y[2]) for x, y in zip(a, b) if x[1] and x[2]}:
                        u, v = ([(s ^ 128) - 128 for s in w] for w in (x, y))
                        r = sum(p * q for p, q in zip(u, v)) / math.sqrt(sum(p * p for p in u) * sum(q * q for q in v))
                        self.assertGreater(r, 0.999, "another waveform")
                    sounding += any(x[1] for x in a)
            self.assertEqual(sounding, 4)
            self.assertFalse([k for k, (s, t) in enumerate(zip(self.runs[5, pal], self.runs[11, pal])) if s[2] != t[2]][:9], "ticks with another mixer")

    def test_louder_alone_and_never_cut(self):
        """every volume in every tick is the fifth's, UP dB louder, to half a step of each; the SCC's 15 lasts 12 ticks a loop at the most (the loudest attacks)"""
        g = 10 ** (UP / 20)

        def peak(w):
            return max(abs((x ^ 128) - 128) for x in w)

        def fits(x, y):         # the PSG's volumes: 3 dB a step, a voice that sounds has 1 at least
            return abs(3 * (y - x) - UP) < 3 if x > 1 else y in (1, 2, 3) if x else y == 0
        for pal in (False, True):
            both = list(zip(self.runs[5, pal], self.runs[11, pal]))
            for c in range(5):
                with self.subTest(f"SCC {c}", pal=pal):
                    v = [(s[0][c][1], peak(s[0][c][2]), t[0][c][1], peak(t[0][c][2])) for s, t in both]
                    self.assertFalse([(k, x, y) for k, (x, p, y, q) in enumerate(v) if abs(y * q - g * x * p) > (g * p + q) / 2][:9], "(tick, the fifth's volume, the eleventh's)")
                    self.assertLessEqual(max(sum(y == 15 for *_, y, _ in v[k:k + LOOP]) for k in (0, LOOP)), 12)
                    self.assertLess(max(q for *_, q in v), 127)
            for c in range(3):
                with self.subTest(f"PSG {'ABC'[c]}", pal=pal):
                    v = [(s[1][c][1], t[1][c][1]) for s, t in both]
                    self.assertFalse([(k, x, y) for k, (x, y) in enumerate(v) if not fits(x, y)][:9], "(tick, the fifth's volume, the eleventh's)")


class Blob(Built):
    def row(self, n):
        a = self.lab["SND_BANK"] * 8192 + self.lab["mus_tab"] - 0x8000 + 3 * (n - 1)
        return int.from_bytes(self.rom[a:a + 3], "little")

    def test_the_ten_tunes_before_it_are_as_they_were(self):
        m = self.lab["MUS_BANK"] * 8192
        self.assertEqual(self.lab["MUS_TUNES"], 11)
        end = self.row(11)
        h = hashlib.sha256(b"".join(self.rom[m + b * 8192:m + min(b * 8192 + PAGE, end)] for b in range(10)) + b"".join(self.row(n).to_bytes(3, "little") for n in range(1, 11)))
        self.assertEqual(h.hexdigest(), TEN)

    def test_no_tune_is_read_from_b800h_on(self):
        """the rooms behind the tunes: every tune whole, its loop too (build/rom/music_tab.inc tells how long), at 60 and at 50 Hz"""
        text = next((d / "music_tab.inc" for d in (Path(self.p).parent, ROOT / "build/rom") if (d / "music_tab.inc").exists()), None)
        if not text:
            self.skipTest("no music_tab.inc")
        long = [int(a) + int(b) for a, b in re.findall(r"^; tune \d+: .* intro (\d+) \+ loop (\d+) ticks", text.read_text(), re.M)]
        self.assertEqual(len(long), 11)
        for pal in (False, True):
            for n, k in enumerate(long, 1):
                p = Player(self.rom, self.lab, pal)
                p.play(n, k + 40)
                self.assertGreater(p.read, k // 4, n)
                self.assertEqual(sorted(p.high)[:4], [], (n, pal))
        rom, at = bytearray(self.rom), self.lab["MUS_BANK"] * 8192 + self.row(5)          # (a tune whose first voice goes on in the room is told)
        a = int.from_bytes(rom[at + 6:at + 9], "little")
        rom[at + 6:at + 9] = (a // 8192 * 8192 + PAGE + 16).to_bytes(3, "little")
        p = Player(bytes(rom), self.lab)
        p.play(5, 40)
        self.assertTrue(p.high)

    def test_the_fm_scores_are_others(self):
        """with an OPL the tunes come from the pages of the sound bank's table at 17C8h (tools/mkrom.py, msx/opl4/player.asm OP_PGT): five bytes a page, its bank, from, up to, its place; FFh"""
        t, rows = self.rom[self.lab["SND_BANK"] * 8192 + 0x17C8:], []
        while t[0] != 0xFF:
            rows.append(tuple(t[:3]))
            t = t[5:]
        self.assertTrue(4 < len(rows) < 12, rows)
        m = self.lab["MUS_BANK"]
        self.assertEqual([r for r in rows if m <= r[0] < m + 10 or not 0xA0 <= r[1] < r[2] <= 0xB8], [])

    def test_it_ends_in_the_tenth_bank(self):
        m = self.lab["MUS_BANK"] * 8192
        blob = self.rom[m:m + 10 * 8192]
        at = self.row(11)
        self.assertEqual(at // 8192, 9)
        head = blob[at:]
        self.assertEqual(head[0], 8)
        self.assertLessEqual(at % 8192 + 68 + 32 * head[2], PAGE)               # the header and the waveforms in one bank
        for v in range(8):
            for o in (6, 9):                                                    # each voice's first record, its loop's
                a = int.from_bytes(head[4 + 8 * v + o - 4:4 + 8 * v + o - 1], "little")
                self.assertTrue(at < a < 9 * 8192 + PAGE, a)
        for n in range(1, 12):                                                  # every tune's header, waveforms and voices stand below B800h of their banks
            at = self.row(n)
            head = blob[at:]
            ends = [at + 68 + 32 * head[2] - 1] + [int.from_bytes(head[4 + 8 * v + o - 4:4 + 8 * v + o - 1], "little") for v in range(head[0]) for o in (6, 9)]
            self.assertEqual([a for a in ends if a % 8192 >= PAGE or a // 8192 > 9], [], n)
        nxt = self.rom[m + 10 * 8192:m + 11 * 8192]
        self.assertTrue(any(nxt))                                               # (the next blob: the tunes' bank count is what mkrom gave them)


class Arrest(Built):
    """msx/arrest9k.asm ar_s3: the arresting man comes and his tune is asked for"""

    def ask(self, opl, vt=None):
        far, code, raw = labels(self.p + ".far12.labels"), Path(self.p + ".far12.bin").read_bytes(), bytearray(65536)

        class Mem:
            rd = staticmethod(lambda a: raw[a & 0xFFFF])

            @staticmethod
            def wr(a, v):
                raw[a & 0xFFFF] = v
        raw[0xA000:0xA000 + len(code)] = code
        for n, v in (("clr_vt", far["AR_E29"] if vt is None else vt), ("rx", 0x0600), ("cam_x", 0x0580)):
            raw[far[n]], raw[far[n] + 1] = v & 255, v >> 8
        raw[far["AR_ST"]], raw[far["ED_PH"]], raw[far["opl_on"]], raw[far["mus_q"]] = 3, 2, opl, 0
        c = z80mini.Z80(Mem)
        c.sp = 0xC800
        c.call(far["ar_s3"])
        return raw[far["mus_q"]], raw[far["AR_ST"]], raw[far["AR_BLK"]]

    def test_the_eleventh_without_an_opl_and_the_fifth_with_one(self):
        self.assertEqual(self.ask(0), (11, 4, 1))
        for opl in (1, 2, 3, 6, 0x0A, 0x12, 0x22, 0x42):                        # an OPL3, an OPL4 without wave RAM, an OPL3 at C0h, wave RAM of 128 KiB to 2 MiB
            self.assertEqual(self.ask(opl), (5, 4, 1), f"opl_on {opl:02X}h")

    def test_not_before_its_time(self):
        self.assertEqual(self.ask(0, 415), (0, 3, 0))


if __name__ == "__main__":
    unittest.main()
