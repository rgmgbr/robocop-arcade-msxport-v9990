"""Step om4 (2026-12-22), the rules' half: round 7, the OMNI headquarters (the code's map 5), plays by the arcade's rules. Every check here is also given
a wrong input, and must refuse it.

- the turrets' way to RoboCop against the arcade's own direction routine (dir16_up $11A46, its tables read from the program when it is there);
- the bridge's floor is a belt: standing on it he goes a pixel a tick, on the street none;
- the crowd's memory (the tile cache's second table) is clean at the round's first tick whatever the RAM held at power-on;
- the robots' saved block lies off the crates' bytes (msx/ram.inc m3_tkf to m3_pp): there it brought a broken crate back; tools/ramlint.py, which had not
  seen it, tells it now;
- with MAME's keys (step om1's runs, $JY_RUNS; skipped without them): RoboCop's place and state and the camera are the arcade's in every tick, his points
  come in the same ticks, his losses and everybody's places, pictures and energies as nearly as the figures below say (tools/v9k/om4/r7cmp.py tells why not wholly:
  docs/V9990_PLAN.md, OM4A)."""
import importlib.util
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools"), str(ROOT / "tools/v9k/sim"), str(ROOT / "tools/v9k/om2")]
from test_eq1w import labels, newest  # noqa: E402

BUILD = Path(os.environ.get("BUILD") or ROOT / "build")
PROG = BUILD / "arcade" / "maincpu.bin"
RUNS = Path.home() / "msxports-work/v9k/om1_runs/mame"
PRE = newest()
if PRE and "J7_SAV" not in labels(PRE + ".labels"):
    PRE = None                                                              # (a build from before round 7's rules)
SIM = (shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")) and importlib.util.find_spec("numpy")


SLOPES = (50, 171, 383, 1287)                                               # the arcade's, x 256 ($11AD4)


def steps(dx, dy, whole=True):
    """how many of the slopes |dy| / |dx| reaches: the arcade divides |dy| by |dx| and then the remainder, not the remainder x 65536, so the fraction is lost"""
    q = abs(dy) // abs(dx) * 256 if whole else abs(dy) * 256 // abs(dx)
    return sum(q >= s for s in SLOPES)


def way(dx, dy):
    """the arcade's dir16_up: RoboCop at (dx, dy) from it -> 0 up, 4 right, 8 down, 12 left"""
    if dx == 0:
        return 0 if dy < 0 else 4
    if dy == 0:
        return 4 if dx > 0 else 8
    n = steps(dx, dy)                                                       # 0 level, 1 to 3 the ways between, 4 straight up or down
    if n == 4:
        return 0 if dy < 0 else 8
    return ((4 if dx > 0 else 12) + (n if (dy > 0) == (dx > 0) else -n)) % 16


@unittest.skipUnless(PRE and SIM, "no build with round 7's rules, no C compiler or no numpy")
class Played(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import machine
        import r7pilot
        cls.S, cls.P, cls.b = machine, r7pilot, machine.Build(PRE)

    def first_tick(self, noise=0, opl=0):
        m = self.S.Machine(self.b, opl, noise=noise)
        m.run(until=8.0)
        self.S.enter(m, 7)
        m.stop_at("tk_go")
        self.assertIsNotNone(m.run(60.0), "no tick")
        return m

    def called(self, m, at, bank, **regs):
        """A after a routine of a bank, called at a tick's start with no interrupt"""
        c = m.clone()
        L, back = c.L, self.b.g["restart"]                                  # (its return address: a place that this run never comes to by itself)
        c.stop_at(back)
        sp = L.m_get(c.m, 1) - 2
        for k, v in ((15, 0), (11, bank), (1, sp), (19, regs["de"]), (20, regs["hl"]), (0, at)):
            L.m_set(c.m, k, v)
        c.poke(sp, back & 255, back >> 8)
        self.assertEqual(c.run(0.1), back)
        return L.m_get(c.m, 9)

    def test_the_turrets_way(self):
        m = self.first_tick()
        f = self.b.far(28)
        at, bank, rx, ry = f["ff_dir16"], f["FAR28_BANK"], m.peek("rx", 2), m.peek("ry", 2)
        places = [(dx, dy) for dx in (-250, -131, -97, -60, -31, -16, -7, -3, -1, 0, 1, 2, 5, 9, 17, 40, 66, 120, 251)
                  for dy in (-190, -150, -96, -95, -64, -33, -18, -6, -1, 0, 1, 4, 12, 31, 32, 63, 65, 97, 145, 191)]
        got = {(dx, dy): self.called(m, at, bank, hl=(rx - dx) & 0xFFFF, de=(ry - dy) & 0xFFFF) for dx, dy in places}
        self.assertEqual({p: (got[p], way(*p)) for p in places if got[p] != way(*p)}, {})
        self.assertGreater(sum(steps(*p) != steps(*p, whole=False) for p in places if p[0] and p[1]), 40)      # (with the fraction it is another way at many places)

    @unittest.skipUnless(PROG.exists(), "no arcade program (make images)")
    def test_the_slopes_are_the_arcades(self):
        self.assertEqual(struct.unpack_from(">4H", PROG.read_bytes(), 0x11AD4), SLOPES)

    def test_the_belt(self):
        m = self.first_tick()
        m.go_on("tk_go")
        c = self.P.Course(m, "quiet")
        rd, at = c.read, {}

        def read():
            rd()
            for name, x in (("street", 560), ("belt", 1120)):
                if name not in at and c.x >= x and c.st == 0:
                    at[name] = m.clone()
            if len(at) == 2:
                raise StopIteration
        c.read = read
        self.assertRaises(StopIteration, c.play)
        for name, a_tick in (("street", 0), ("belt", 1)):
            k = at[name]
            k.joystick(0)
            k.stop_at("tk_go")
            xs = []
            for _ in range(48):
                k.poke("r_energy", k.peek("r_emax"))
                self.assertIsNotNone(k.run(3.0))
                if k.peek("r_state") == 0:
                    xs.append(k.peek("rx", 2))
            went = [b - a for a, b in zip(xs[8:], xs[9:])]
            self.assertGreater(len(went), 20, name)
            self.assertEqual(max(set(went), key=went.count), a_tick, (name, xs))

    def test_the_crowds_memory_at_the_first_tick(self):
        g = self.b.g
        for noise in (3, 8):
            m = self.first_tick(noise)
            on = [a for run, n in ((g["XS7_A"], 9), (g["XS7_B"], 6)) for a in range(run, run + n * g["SL_LEN"], g["SL_LEN"]) if m.peek(a)]
            self.assertEqual((on, [m.peek(a) for a in range(g["EX7"], g["J7_GX"] + 3)], m.peek("W7_N"), m.peek("W7_OFF")),
                             ([], [0] * (g["J7_GX"] + 3 - g["EX7"]), 0, 0), noise)
            m.stop_at("tk_go")
            self.assertIsNotNone(m.run(3.0))
            c = self.P.Course(m, "idle")
            c.read()
            self.assertLessEqual({q.type for q in c.objs}, {0x08, 0x1D, 0x2B}, noise)          # (the first records: a trooper, a thrower, two thugs)
            self.assertTrue(all(300 < q.x < 700 and 300 < q.y < 500 for q in c.objs), c.objs)


class Memory(unittest.TestCase):
    @unittest.skipUnless(PRE, "no build with round 7's rules")
    def test_the_robots_saved_block(self):
        g, f = labels(PRE + ".labels"), labels(PRE + ".far23.labels")
        block = range(f["RB_SAV"], f["RB_SAV"] + g["SL_LEN"])
        crates = [g[k] for k in ("m3_tkf", "m3_fli", "m3_flt", "m3_pc", "m3_pp")]
        self.assertEqual([a for a in crates if a in block], [])
        self.assertTrue([a for a in crates if a in range(0xC8C0, 0xC8C0 + g["SL_LEN"])])         # (the MSX2 edition's place of the block)

    def test_the_ram_check_tells_it(self):
        now = "RB_SAV:    equ J7_SAV           ; J7_SAV (om4):"
        for line, told in ((now, False), ("RB_SAV:    equ 0C8C0h           ; SL_LEN:", True)):
            with tempfile.TemporaryDirectory() as d:
                msx = Path(d) / "msx"
                shutil.copytree(ROOT / "msx", msx)
                s = (msx / "far23.asm").read_text(encoding="latin-1")
                self.assertEqual(s.count(now), 1)
                (msx / "far23.asm").write_text(s.replace(now, line), encoding="latin-1")
                r = subprocess.run([sys.executable, "-I", "-c", CHECK, str(ROOT / "tools"), str(msx), str(ROOT)], capture_output=True, text=True, timeout=120)
            self.assertEqual((r.returncode, "m3_pc" in r.stdout), (0, told), (line, r.stdout[-300:], r.stderr[-600:]))


CHECK = """                                                                 # (what tools/ramlint.py says of RB_SAV, on the sources of argv[2])
import sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import ramlint
ramlint.DEFS.update(M6_ON=1, M7_ON=1)
root = Path(sys.argv[3])
hits = ramlint.Lint(Path(sys.argv[2]), 1, build=root / "build", makefile=root / "Makefile", known=root / "tools" / "ramlint_known.txt").run()
print("\\n".join(ramlint.describe(h) for h in hits if "RB_SAV" in ramlint.describe(h)))
"""


# a recording of MAME's played by its keys: (his place or state off, the camera off: ticks), the least share of the enemies' ticks the same, his losses in the
# same tick at least, whether his points must be the same in sum
FIGURES = {"n7t": (0, 98.0, 230, True), "n7s": (0, 96.0, 280, False), "n7p": (0, 97.0, 85, True)}


@unittest.skipUnless(PRE and SIM and all((RUNS / r / "trace.txt").exists() for r in FIGURES), "no build with round 7's rules, or not step om1's runs of MAME")
class Arcade(unittest.TestCase):
    """round 7 by MAME's keys against MAME (tools/v9k/om4/r7cmp.py, the crowd's gate off)"""

    def compared(self, run, *more):
        r = subprocess.run([sys.executable, str(ROOT / "tools/v9k/om4/r7cmp.py"), PRE, run, "--loss", "--score", *more], capture_output=True, text=True,
                           timeout=300, env={**os.environ, "JY_RUNS": str(RUNS)})
        self.assertEqual(r.returncode, 0, r.stderr[-800:])
        t = r.stdout
        him, cam = map(int, re.search(r"his place or state differs at (\d+), .*?; the camera at (\d+)", t).groups())
        share = float(re.search(r"all: \d+, same \d+ \((\d+\.\d) %\)", t)[1])
        losses = int(re.search(r"on the same tick (\d+), within", t)[1])
        a, b = map(int, re.search(r"points: MAME \d+ gains, (\d+); the port \d+, (\d+)", t).groups())
        return him, cam, share, losses, (a, b)

    def test_the_recordings(self):
        for run, (off, share, losses, points) in FIGURES.items():
            him, cam, got, hit, (a, b) = self.compared(run)
            self.assertEqual((him, cam), (off, 0), run)
            self.assertGreaterEqual(got, share, run)
            self.assertGreaterEqual(hit, losses, run)
            if points:
                self.assertEqual(a, b, run)

    def test_the_gate_is_seen(self):
        """(a wrong input: with the crowd's gate on not everybody comes at the arcade's tick)"""
        self.assertLess(self.compared("n7s", "--gate")[2], FIGURES["n7s"][1])


if __name__ == "__main__":
    unittest.main()
