"""tests/test_eq2a.py (eq2a, 2026-12-21): the ears' reader (tools/v9k/eq2/ears.py) hears the faults that it is made for, and is quiet on a game without one.
A small game is made up here, its log and its two wave files: rounds 1 and 4 with their tunes, a boss's silence, effects from the build's own ROM (EQ2_BUILD or the
newest build with its labels), a voice. Then one fault at a time is put into the sound itself, not into the log, but for the clock's. Once with an OPL4 (the FM's
notes, the voice on the wave part), once without (the SCC's notes, the voice on the effects' slot)."""
import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/v9k/eq2"))
try:
    import numpy as np
    import earlib as E
    import ears
    import earholds as holds
    import earring as ring
except ImportError:
    np = None

FS, XS = 44100, 111861
VBL = 262 * 1368 / 21477270.0


def build():
    if os.environ.get("EQ2_BUILD"):
        return os.environ["EQ2_BUILD"]
    l = [p for p in (ROOT / "build/rom").glob("game_v9k*.snd.labels") if p.with_name(p.name.replace(".snd.labels", ".rom")).exists()]
    return str(max(l, key=lambda p: p.stat().st_mtime))[:-len(".snd.labels")] if l else None


def wave(path, fs, a):
    a = np.atleast_2d(a.T).T
    b = np.clip(np.round(a * 32767), -32768, 32767).astype("<i2").tobytes()
    ch = a.shape[1]
    head = b"RIFF" + (36 + len(b)).to_bytes(4, "little") + b"WAVEfmt " + (16).to_bytes(4, "little") + (1).to_bytes(2, "little") + ch.to_bytes(2, "little") + \
        fs.to_bytes(4, "little") + (fs * ch * 2).to_bytes(4, "little") + (ch * 2).to_bytes(2, "little") + (16).to_bytes(2, "little") + b"data" + len(b).to_bytes(4, "little")
    Path(path).write_bytes(head + b)


class Game:
    """40 s of round 1 and 40 s of round 4, each its tune, a fade, 2 s, the boss's tune, a stop and STAGE CLEAR"""

    def __init__(self, prefix, fault=None, opl=1):
        self.fault, self.rom, self.prefix, self.opl = fault, E.Rom(prefix), prefix, opl
        self.key = "0 B0 2A" if opl else "S 0 2A"
        rng = np.random.default_rng(5)
        self.log, self.T = [(0.5, f"M machine opl {opl} mix stems rom " + prefix), (1.0, "M wav")], 92.0
        n = int((self.T - 1) * FS)
        self.fm, self.wv, self.x = np.zeros(n), np.zeros(n), np.zeros(int((self.T - 1) * XS) + 9)
        st = "opl_on 0E op_on 1 op_tune 0 op_fade 0 op_fdt 0 op_lvl 00 round %d map %d"
        for k, (r, q) in enumerate(((1, 1), (4, 6))):
            t = 4.0 + 44 * k
            self.log.append((t - 2, f"s {r} {r} 0 0 0 0 0 2 0"))
            s = st % (r, r)
            hole = 17.0 if fault == "silence" and r == 4 else 2.1
            for a, b, c in ((t, t + 20, q), (t + 20 + hole, t + 33, 2), (t + 35, t + 39, 11)):
                self.log.append((a, f"M cmd {1 if fault == 'tune' and c == 6 else c:02X} {s}"))
                amp = 0.10 * (0.4 if fault == "soft" and r == 4 and c == q else 1)
                self.notes(rng, a, b, amp)
            self.log += [(t + 20, f"M cmd FE {s}"), (t + 33, f"M cmd FF {s}")]
            if fault == "tail" and r == 4:
                i = int((t + 33 - 1) * FS)
                self.fm[i:i + FS] += 0.02 * np.sin(np.arange(FS) * 0.05)
            if fault == "dip" and r == 4:                   # (four seconds of its tune at half its amplitude)
                i = int((t + 8 - 1) * FS)
                self.fm[i:i + 4 * FS] *= 0.5
            if fault == "click" and r == 4:
                i = int((t + 9.1234 - 1) * FS)
                self.fm[i:i + 40] += 0.4
            for j, c in enumerate((0x07, 0x20, 0x25, 0x18, 0x30, 0x0B)):
                self.effect(t + 3 + 2.7 * j, c, late=fault == "ring" and r == 4 and c == 0x18, soft=fault == "effect" and r == 4 and c == 0x25, rough=fault == "rough" and r == 4 and c == 0x18,
                            stumble=fault == "stumble" and r == 4 and c == 0x18, silent=fault == "silent" and r == 4 and c == 0x18)
            if not opl:                                     # (the effects in their order: each clears the channel after it)
                self.effect(t + 20.5, 0x48)
            if fault == "cut" and r == 4:
                for j in range(12):
                    self.effect(t + 22.2 + 0.8 * j, 0x20)
                    self.effect(t + 22.24 + 0.8 * j, 0x07)
            if opl:
                self.phrase(t + 12, 0x48, s, 0.1 if fault == "voice" and r == 4 else 0.7, wrong=fault == "phrase" and r == 4, pitch=1.06 if fault == "pitch" and r == 4 else 1.0)
            if fault == "notes" and r == 4:                 # (one note of the boss's tune other than in round 1)
                i = [i for i, (u, e) in enumerate(self.log) if e == self.key and t + 24 < u < t + 33][5]
                self.log[i] = (self.log[i][0], self.key[:-1] + "B")
            if fault in ("side", "pan") and r == 4 and opl:
                self.log.append((t + 7, "0 C3 11" if fault == "side" else "w 69 87"))
            if fault == "psg" and r == 4:
                self.log.append((t + 7, "P 8 0C" if opl else "0 B0 2A"))
        v = 2.0
        while v < self.T - 0.1:
            if not (fault == "clock" and 60.0 < v < 60.2 or fault == "drag" and 53.0 < v < 64.0 and round(v / VBL) % 25 == 0):        # (drag: every 25th tick lost)
                self.log.append((v, "t"))
            v += VBL
        self.log.append((self.T, "M end " + st % (4, 4)))
        self.log.sort(key=lambda e: e[0])

    def notes(self, rng, a, b, amp):
        t = a
        while t < b:
            f, m = 220 * 2 ** (rng.integers(0, 24) / 12), int(0.25 * FS)
            i = int((t - 1) * FS)
            env = np.minimum(1, np.arange(m) / 200) * np.exp(-np.arange(m) / (0.2 * FS)) * np.minimum(1, (m - np.arange(m)) / 200)
            self.fm[i:i + m] += amp * env * np.sin(2 * np.pi * f * np.arange(m) / FS)
            self.log.append((t, self.key))
            t += 0.25

    def effect(self, t, c, late=False, soft=False, rough=False, stumble=False, silent=False):
        row = self.rom.row(c)
        vol = self.rom.up[row[5]]
        for d, s in ((-0.010, f"Q {c:02X} 1234 05"), (-0.002, f"q {c:02X}"), (-0.0019, f"T {c:02X} 0 00 0"), (-0.0018, f"V {c:02X} {row[5]} {vol}"), (0.0, f"Z {c:02X}")):
            self.log.append((t + d, s))
        for e in [e for e in self.log if e[1].startswith("F ") and e[0] > t]:       # (an effect that this one cuts: no end of its own)
            self.log.remove(e)
            i = next(i for i, (u, s) in enumerate(self.log) if s == f"T {c:02X} 0 00 0" and abs(u - t + 0.0019) < 1e-9)
            self.log[i] = (self.log[i][0], f"T {c:02X} 1 {e[1][2:4]} 999")
        q = (self.rom.pcm(c).astype(np.int32) * vol) >> 4
        if late:
            q = q.copy()
            q[1000:1008] = q[968:976] + 9
        if stumble:                                         # (a refill that comes a whole ring late: the last 32 samples once more, then on)
            q = np.concatenate([q[:1000], q[968:]])[:len(q)]
        if silent:                                          # (the music's tick, under way when it began, writes its channel's period 0: it stands still on its ninth sample)
            q = np.concatenate([q[:9], np.full(len(q) - 9, 111)])
            self.log += [(t + 0.0012, "S 4 00"), (t + 0.0012, "S 5 00")]
        self.log.append((t + 0.0002, "R 1 52" if rough else "R 1 36"))
        if rough:                                           # (begun 17 lines late: each refill writes over the last six of the ring's samples not played yet)
            q = q.copy()
            for a in range(20, len(q) - 40, 25):
                q[a:a + 6] = q[a + 32:a + 38]
        i0 = int((t - 1) * XS)
        k = (np.arange(int(len(q) * XS / E.FX_RATE)) * E.FX_RATE / XS).astype(int)
        self.x[i0:] = 0
        self.x[i0:i0 + len(k)] = q[k][:len(self.x) - i0] / 32767 * (50 if soft else 100)
        self.log.append((t + len(q) / E.FX_RATE, f"F {c:02X}"))

    def phrase(self, t, c, s, end, wrong=False, pitch=1.0):
        q = self.rom.pcm(0x41 if wrong else c) / 128                                # (the ROM's own samples at the wave part's rate, a millisecond after the key)
        i, m = int((t + 0.0014 - 1) * FS), int(0.28 * FS)
        self.wv[i:i + m] += 0.3 * np.interp(np.arange(m) / FS * ears.VOICE_RATE * pitch, np.arange(len(q)), q, right=0)
        self.log += [(t, f"M phrase {c:02X} {s}"), (t + 0.0004, "w 68 80"), (t + end, "w 68 00")]

    def write(self, d):
        d = Path(d)
        d.mkdir(parents=True, exist_ok=True)
        (d / "ears.txt").write_text("".join(f"{t:.5f} {s}\n" for t, s in self.log))
        wave(d / "all.wav", FS, np.stack([self.fm, self.wv], 1))
        wave(d / "fx.wav", XS, self.x)
        return d


@unittest.skipIf(np is None or build() is None, "numpy (the shared venv) and a V9990 build with its labels are needed")
class Ears(unittest.TestCase):
    def hear(self, fault, opl=1):
        with tempfile.TemporaryDirectory() as t:
            r = ears.Run(Game(build(), fault, opl).write(Path(t) / "g"))
            ears.ONE = {True: 5.0, False: 5.0}              # (this round 1 asks for few effects)
            with redirect_stdout(io.StringIO()) as out:
                bad = ears.verdict(ears.report([r], None))
            del r
            return bad, out.getvalue()

    def test_quiet(self):
        self.assertEqual(self.hear(None)[0], [])
        self.assertEqual(self.hear(None, 0)[0], [])

    def test_faults(self):
        for fault, word in (("soft", "softer"), ("silence", "no music"), ("click", "jumps"), ("tail", "a stop"), ("ring", "wrong samples"), ("clock", "stands still"), ("drag", "% slow for"), ("cut", "cut or refused"),
                            ("notes", "other notes"), ("psg", "PSG channel A"), ("voice", "$48 stopped"), ("phrase", "$48 is not the ROM's"), ("pitch", "$48 is not the ROM's"), ("side", "channel 3 to the left alone"),
                            ("pan", "PAN 7"),
                            ("tune", "has not there"), ("effect", "$25 is 6.0 dB softer"),
                            ("rough", "rough from end to end")):
            for opl in (1, 0):
                if fault in ("voice", "phrase", "pitch", "side", "pan") and not opl:       # (no OPL4's part)
                    continue
                with self.subTest(fault, opl=opl):
                    bad, _ = self.hear(fault, opl)
                    self.assertTrue(any((word if opl else word.replace("PSG channel A", "the FM is written")) in b for b in bad), f"{fault}: {bad}")
                    self.assertTrue(all("round 4" in b for b in bad), bad)

    def test_stumble(self):
        """an effect that stands still for a ring's length and goes on whole is told from one that is rough to its end"""
        for opl in (1, 0):
            with self.subTest(opl=opl):
                bad, out = self.hear("stumble", opl)
                self.assertTrue(any("$18 has" in b and "round 4" in b for b in bad) and len(bad) == 1, bad)
                self.assertIn("1 effects stand still for a moment and go on whole, later by: 4.1 ms ($18", out)
                self.assertNotIn("go on whole", self.hear("ring", opl)[1])

    def test_ring(self):
        """tools/v9k/eq2/earring.py: its table of the effects by what became of them, the effect that the music's tick silences, the drift tool's own long frame"""
        for fault, kind in ((None, None), ("stumble", "stood still"), ("rough", "rough"), ("silent", "rough")):
            with tempfile.TemporaryDirectory() as t, redirect_stdout(io.StringIO()) as out:
                d = str(Game(build(), fault, 0).write(Path(t) / "g"))
                ring.table([d], False)
                ring.race([d])
            row = next(l for l in out.getvalue().splitlines() if l.startswith("round 4 "))
            n = [int(x) for x in row[16:].split()]
            with self.subTest(fault):
                self.assertEqual(n[1:], [n[0] - (fault is not None)] + [int(k == kind) for k in ring.KINDS[1:]], out.getvalue())
                self.assertEqual("'silent': 1" in out.getvalue(), fault == "silent", out.getvalue())
        R, t = [], 5.0
        for lines in ((34, 68, 102, 136, 168, 200, 232, 246), (61, 95, 129, 163, 195, 227, 259, 273), (34, 68, 102, 136, 168, 200, 232, 246), (51, 85, 102, 136, 168, 200, 232, 246, 261)):
            for n, k in enumerate(lines):
                R.append((t + k * ring.LINE, (n + 1) % 8, k))
            t += (313 if lines[0] == 61 else 262) * ring.LINE
        l = ring.long_frames(R)
        self.assertEqual(len(l), 1, l)
        self.assertTrue(R[6][0] < l[0][0] < R[7][0] and R[16][0] < l[0][1] < R[19][0], (l, R))

    def test_holds(self):
        """tools/v9k/eq2/earholds.py: a line interrupt that waits 12 lines for the V9990's bands and one that waits 4 for the sound's bank, named and measured; the power-on's and the long frame's left out"""
        us = holds.LINE / 1e6
        log, t = [(0.2, "i v 246"), (0.9, "o v"), (0.9, "h v 700000 0700:3F:20"), (1.0, "s 1 1 0 0 0 0 0 3 1")], 2.0
        for n in range(12):
            long_ = n in (8, 9)                                 # (the drift tool's frame of 313 lines, blank to blank: 289 and 286)
            for k, line in enumerate((0, 50, 84, 118)):
                x = t + line * us
                w = 12 if (n, k) == (3, 1) else 4 if (n, k) == (5, 2) else 40 if long_ and k == 1 else 0.5
                log += [(x, f"i {'h' if k else 'v'} {line}"), (x + w * us, f"o {'h' if k else 'v'}")]
                if w > 2:
                    log.append((x + w * us, f"h h {w * holds.LINE:.0f} " + " ".join(["0701:3F:20" if w > 4 else "8810:3F:20"] * (int(w) - 2))))
                log += [(x + (w + 0.4) * us, f"R {k} {line}"), (x + (w + 6) * us, f"b 25 {0.5 * holds.LINE:.1f} {5 * holds.LINE:.1f}")]
                if n == 6 and k == 0:                           # (the refill at the music tick's end: no interrupt's)
                    log += [(x + 20 * us, "R 0 20"), (x + 24 * us, f"b 4 {0.5 * holds.LINE:.1f} {2 * holds.LINE:.1f}")]
            t += (289 if n == 8 else 286 if n == 9 else 262) * us
        with tempfile.TemporaryDirectory() as d, redirect_stdout(io.StringIO()) as out:
            g, argv = Path(d), sys.argv
            for f, l in (("", "SND_BANK:\tequ $003F\nmain_loop:\tequ $4100\n"), (".snd", "ps_refill:\tequ $8800\nother:\tequ $8900\n"), (".far31", "bw_w1:\tequ $0700\nsw1:\tequ $0800\n")):
                (g / f"b{f}.labels").write_text(l)
            (g / "run").mkdir()
            (g / "run/ears.txt").write_text(f"0.00000 M machine opl 1 mix stems rom {g / 'b'}\n" + "".join(f"{x:.6f} {e}\n" for x, e in sorted(log, key=lambda y: y[0])))
            sys.argv = ["earholds.py", str(g / "run")]
            try:
                holds.main()
            finally:
                sys.argv = argv
        o = out.getvalue()
        self.assertRegex(o, r"round 1 +line +\d+ +0\.5 +12\.0 +12\.0 +12\.0 +2 / 1 / 1 / 0")
        self.assertRegex(o, r"V9990 bw_w1 +1 +usual +12\.0 +longest +12\.0")
        self.assertRegex(o, r"sound ps_refill +1 +usual +4\.0 +longest +4\.0")
        self.assertRegex(o, r"event 1 +\d+ +start +0\.9 / 12\.4 / 12\.4 +first +1\.4 / 12\.9 / 12\.9 +last +5\.9 / 17\.4 / 17\.4 +samples 25")
        self.assertRegex(o, r"no interrupt's +1 +from its start to its last byte 2\.0")
        self.assertNotIn("?", o)

    def test_dip(self):
        """four seconds of a tune 6 dB softer than the tune's own way over the arcade's playing of it (the arcade's here: the game's own without the fault)"""
        for opl in (1, 0):
            arc, seen = None, {}
            for fault in (None, "dip"):
                with tempfile.TemporaryDirectory() as t, redirect_stdout(io.StringIO()):
                    r = ears.Run(Game(build(), fault, opl).write(Path(t) / "g"))
                    if arc is None:
                        arc = {"tune": {int(ears.TUNES[q][1:], 16): r.cut(r.music(), a, u) for a, u, q, _, _ in r.tunes()}}
                    ears.HOLE = {True: 2.2, False: 2.2}     # (without an OPL4 the reader allows 6 dB: the SCC's tunes are other arrangements; here both are one)
                    ears.levels([r], arc)
                    seen[fault] = [b for b in ears.verdict({"runs": [r]}) if "own way" in b]
                    del r
            with self.subTest(opl=opl):
                self.assertEqual(seen[None], [])
                self.assertTrue(len(seen["dip"]) == 1 and "round 4" in seen["dip"][0] and "for 4 s" in seen["dip"][0], seen["dip"])


if __name__ == "__main__":
    unittest.main()
