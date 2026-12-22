"""om0 (2026-12-22): the front's two large pictures packed (tools/v9k/om0/mkfront.py, msx/v9k/v9zt.asm): the title and the attract's film leave 14 banks to round 7.

- the title as runs of bytes gives its picture back, whatever lies at its edges; a film that is not runs and an end is refused;
- in the newest build every stream, read over the ends of the effects' banks, gives the converter's own bytes;
- in the small machine (tools/v9k/sim), with an OPL4 and without: the title is written inside the time that the front's clock keeps, with 20 ms to spare; the film lies whole in its six
  segments long before it begins, though an effect plays through all of PRIME DIRECTIVES; page 0 is the BIOS's again after both;
- with no turn for the thread at all, as if an effect played from the attract's start, the film is still whole when its first command is read: then it is unpacked at once."""
import ctypes as C
import importlib.util
import random
import re
import shutil
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools"), str(ROOT / "tools/v9k/om0"), str(ROOT / "tools/v9k/sim")]
import mkfront  # noqa: E402
import mkrom  # noqa: E402
import zx0  # noqa: E402
from test_eq1w import labels, newest  # noqa: E402

NAMES = [f"ZTF{k}" for k in range(mkfront.FILM_N)] + ["ZTT0"]


def parts(prefix):
    """{name: what the stream NAME must give} from the converters' files beside this build, or None"""
    conv = Path(prefix).parent.parent / "conv"
    f = [conv / n for n in ("film1.bin", "film2.bin", "title.bin")]
    if not all(p.exists() for p in f):
        return None
    d = [p.read_bytes() for p in f]
    return {n.upper(): v for n, v in mkfront.pieces(d[0] + d[1], d[2]).items()}


class Runs(unittest.TestCase):
    def test_every_picture_comes_back(self):
        rnd = random.Random(5)
        for pic in (bytes(500), b"\1" * 700, b"\1" + bytes(498) + b"\2", bytes(255) + b"\3" * 256, b"\0" * 11 + b"\4" + b"\0" * 11 + b"\5",
                    bytes(rnd.choice((0, 0, 0, 0, 0, 7, 9)) for _ in range(27136))):
            t = mkfront.title_film(pic)
            self.assertEqual(mkfront.played(t, len(pic)), pic)
        self.assertEqual([len(b) for _, b in mkfront.runs(b"\1" * 700)], [255, 255, 190])
        self.assertEqual(len(mkfront.runs(b"\1" + bytes(mkfront.GAP - 1) + b"\1")), 1)
        self.assertEqual(len(mkfront.runs(b"\1" + bytes(mkfront.GAP) + b"\1")), 2)

    def test_another_film_is_refused(self):
        t = mkfront.title_film(b"\1" * 300 + bytes(212))
        for bad in (t[:-1] + b"\6", t + b"\0"):
            with self.assertRaises(ValueError):
                mkfront.played(bad, 512)
        with self.assertRaisesRegex(ValueError, "are 7 pieces, not 6"):
            mkfront.pieces(bytes(6 * 16384 + 1), bytes(27136))


class Built(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = newest()
        if not cls.p or not Path(cls.p + ".rom").exists():
            raise unittest.SkipTest("no build with its label files")
        cls.want = parts(cls.p)
        if not cls.want:
            raise unittest.SkipTest("no converters' files beside the build")
        cls.g = labels(cls.p + ".labels")
        cls.rom = Path(cls.p + ".rom").read_bytes()

    def stream(self, name):
        g = self.g
        return b"".join(self.rom[at:at + n] for at, _, n in mkrom.tail_pieces(g[f"{name}_BANK"], g[f"{name}_AT"] - 0x8000, g[f"{name}_LEN"]))

    def test_streams(self):
        for n in NAMES:
            self.assertEqual(zx0.unpack(self.stream(n)), self.want[n], n)

    def test_the_code_names_them_all(self):
        t = re.sub(r";.*", "", (ROOT / "msx/v9k/v9zt.asm").read_text())
        self.assertEqual(re.findall(r"db ZT_SEG(?:\+(\d))?,(\w+)_BANK\s+dw (\w+)_AT", t), [("" if k == 0 else str(k), f"ZTF{k}", f"ZTF{k}") for k in range(mkfront.FILM_N)] + [("", "ZTT0", "ZTT0")])


class Played(Built):
    test_streams = test_the_code_names_them_all = None

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        if not (shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")):
            raise unittest.SkipTest("no C compiler")
        if not importlib.util.find_spec("numpy"):
            raise unittest.SkipTest("no numpy (the shared venv's python has it)")
        import machine
        cls.mc, cls.b = machine, machine.Build(cls.p)
        cls.f3, cls.f30 = cls.b.far(3), cls.b.far(30)

    def at(self, m, label, far, sec):
        """the time when LABEL of that far bank is next run"""
        lab, bank = {3: (self.f3, self.g["FAR3_BANK"]), 30: (self.f30, self.g["FAR30_BANK"])}[far]
        m.run(1e-6)
        m.stop_at(lab[label], bank)
        self.assertEqual(m.run(sec=sec), lab[label], label)
        m.go_on(lab[label])
        return m.t

    def segments(self, m):
        ram = C.cast(m.L.m_ptr(m.m, 9), C.POINTER(C.c_uint8))
        k = self.g["ZT_SEG"]
        return [bytes(ram[(k + i) * 16384:(k + i) * 16384 + len(self.want[f"ZTF{i}"])]) for i in range(mkfront.FILM_N)]

    def film(self, opl, hold=False):
        m = self.mc.Machine(self.b, opl=opl, noise=11)
        t0 = self.at(m, "v9b_fview", 30, 20)
        home = [m.peek(a) for a in range(256)]                              # (page 0: the BIOS)
        self.assertLess((self.at(m, "v9b_ftw", 30, 1) - t0) * 1000, self.f30["FV_W2D"] * 14 / 3579.545 - 20, "the title came too late for the front's clock")
        self.assertEqual([m.peek(a) for a in range(256)], home, "page 0 is not the BIOS's after the title")
        t1 = self.at(m, "fr_cycle", 3, 5)
        done = None
        if hold:                                                            # (3: a job that fr_wait gives no turn)
            m.run(0.002)
            self.assertEqual(m.peek("ZT_ON"), 1)
            m.poke("ZT_ON", 3)
        while m.t < t1 + 30:
            m.stop_at(self.f3["fr_film"], self.g["FAR3_BANK"])
            if m.run(sec=0.02) is not None:
                break
            if done is None and m.peek("ZT_ON") == 2:
                done = m.t
        m.go_on(self.f3["fr_film"])
        t2 = m.t
        self.assertLess(t2, t1 + 25, "the film never came")
        if hold:
            m.poke("ZT_ON", 1)
        self.at(m, "ffm_go", 3, 3)
        self.assertEqual(self.segments(m), [self.want[f"ZTF{i}"] for i in range(mkfront.FILM_N)])
        self.at(m, "lg_prep", 3, 20)                                        # (the film's end)
        self.assertEqual([m.peek(a) for a in range(256)], home, "page 0 is not the BIOS's after the film")
        return done and t2 - done

    def test_ready_in_time(self):
        for opl in (1, 0):
            self.assertGreater(self.film(opl) or 0, 10.0, f"OPL4 {opl}: the film was not ready 10 s before it began")

    def test_without_a_turn(self):
        self.assertIsNone(self.film(0, hold=True))


if __name__ == "__main__":
    unittest.main()
