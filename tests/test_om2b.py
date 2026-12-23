"""Step om2b (2026-12-22): round 7, the OMNI headquarters (the code's map 5), drawn from its own data. Every check here is also given a wrong input, and must
refuse it.

- the head's type table: every man that a hit turns green (msx/enemies.asm en_damage) is one whose cells the renderer remaps;
- STAGE CLEAR's borrowed pens (msx/v9k/v9text.asm sc_map) are worn by nothing that stands on this map as it is shown;
- the pieces that are laid over the renderer's copy for this round (FAR45's list and FAR49's rooms) meet nowhere;
- the places of the turrets and the spikes in the drawing's table (msx/v9k/v9mach7.asm m7_fit) are the rules' (tools/mkrom.py's ff_tab.inc);
- played in the small machine (tools/v9k/sim) by tools/v9k/om2/r7pix.py: the ROM's picture is the model's in every dot, over a course from the start to the
  boss's end with STAGE CLEAR, and over a death with its windows, whose every dot is the picture's or black; the bridge's lights run on through a death; a
  picture that still waits as a closing starts leaves the window black at the boss's place too."""
import importlib.util
import re
import shutil
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools/v9k/sim"), str(ROOT / "tools/v9k/om2")]
from test_eq1w import labels, newest  # noqa: E402

PRE = newest()
if PRE and not Path(PRE + ".far49.labels").exists():
    PRE = None                                                              # (a build from before round 7's pictures)
V9 = ROOT / "msx" / "v9k"
R7 = ROOT / "build/v9k/r7"


# --- the hit flash
def not_green(table, flashed):
    """the types that a hit turns green but whose cells stay as they are: TABLE four bytes a type (base, frames, flags), bit 5 the remap"""
    return [t for t in flashed if not table[4 * t + 3] & 0x20]


@unittest.skipUnless(PRE and (R7 / "v9h.bin").exists(), "no build with round 7's pictures")
class Flash(unittest.TestCase):
    MEN = (0x02, 0x08, 0x0F, 0x1D, 0x2B)                                    # who is drawn through the table on this map, but $01, which en_damage leaves out

    def test_every_man_who_is_hit(self):
        at = int(re.search(r"^V9_ETYPE:\s*equ\s*(\d+)", (R7 / "v9k.inc").read_text(), re.M)[1])
        rom, lab = Path(PRE + ".rom").read_bytes(), labels(PRE + ".far49.labels")
        self.assertRegex((ROOT / "msx/enemies.asm").read_text(), r"en_damage:(?:.*\n)+?\s+ld a,\(en_type\).*\n\s+dec a\n\s+jr z,edm0")
        self.assertEqual(not_green(rom[lab["V9H7_BANK"] * 8192 + at:], self.MEN), [])
        self.assertEqual(not_green((R7 / "v9h.bin").read_bytes()[at:], self.MEN), [2])                      # (step om3's own table)


# --- the pieces laid over the renderer's copy
def pieces(bank, at):
    """a list of m4_lay's: [(place, length)] from its first word on; a place 0 ends it"""
    out = []
    while True:
        to, n = (int.from_bytes(bank[at + k:at + k + 2], "little") for k in (0, 2))
        if not to:
            return out
        out.append((to, n))
        at += 4 + n


def meet(rows, top=0x4000):
    s = sorted(rows)
    return [f"{a:04X}h and {c:04X}h" for (a, n), (c, _) in zip(s, s[1:]) if a + n > c] + [f"{a:04X}h: past page 0" for a, n in s if a + n > top or not n]


@unittest.skipUnless(PRE, "no build with round 7's pictures")
class Pieces(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rom = Path(PRE + ".rom").read_bytes()
        cls.rows = []
        for n, q in ((45, "r4_ovl"), (49, "m7_ovl")):
            lab = labels(f"{PRE}.far{n}.labels")
            cls.rows.append((n, pieces(rom[lab[f"FAR{n}_BANK"] * 8192:][:8192], lab[q] - 0xA000)))

    def test_they_meet_nowhere(self):
        for n, rows in self.rows:
            self.assertGreater(len(rows), 2, n)
            self.assertEqual(meet(rows), [], f"FAR{n}")
        self.assertEqual(meet(self.rows[0][1] + self.rows[1][1]), ["15B0h and 15B3h", "1900h and 1903h"])     # (M2JT's and the hooks' tables: FAR49's own over FAR45's)

    def test_a_longer_one_is_told(self):
        rows = sorted(self.rows[0][1])
        i = min(range(len(rows) - 1), key=lambda k: rows[k + 1][0] - rows[k][0] - rows[k][1])
        self.assertTrue(meet(rows[:i] + [(rows[i][0], rows[i + 1][0] - rows[i][0] + 1)] + rows[i + 1:]))


# --- the fixed fighters' places
def places(text):
    """ff_tab.inc's record of map 5: [(type, x, y)], 13 bytes a record"""
    v = [int(k) for k in re.findall(r"\d+", re.sub(r"\b(?:db|dw)\b", " ", re.search(r"ff_m5:(.*?)\nff_m6:", text, re.S)[1]))]
    return [(v[1 + 9 * i], v[3 + 9 * i], v[4 + 9 * i]) for i in range(v[0])]


@unittest.skipUnless(PRE and (ROOT / "build/rom/ff_tab.inc").exists(), "no build with round 7's pictures")
class Fixed(unittest.TestCase):
    def wrong(self, text):
        lab, rom = labels(PRE + ".far49.labels"), Path(PRE + ".rom").read_bytes()
        at = lab["FAR49_BANK"] * 8192 + lab["m7_fit"] - 0xA000
        mine = [(int.from_bytes(rom[at + 4 * i:at + 4 * i + 2], "little"), int.from_bytes(rom[at + 4 * i + 2:at + 4 * i + 4], "little")) for i in range(13)]
        rows = places(text)
        spikes = [i for i, q in enumerate(rows) if q[0] == 0x17]
        return [i for i in range(13) if i >= len(rows) or mine[i] != rows[i][1:]] + [q for q in rows if q[0] not in (0x17, 0x1F)] + ([] if spikes == [3, 4, 5] and len(rows) == 13 else ["which are the spikes"])

    def test_the_drawing_has_the_rules_places(self):
        text = (ROOT / "build/rom/ff_tab.inc").read_text()
        self.assertEqual(self.wrong(text), [])
        self.assertEqual(self.wrong(text.replace("dw 439, 351", "dw 440, 351", 1)), [1])
        self.assertIn("which are the spikes", self.wrong(text.replace("db 23, 2", "db 31, 2", 1)))


# --- the picture
@unittest.skipUnless(PRE and (R7 / "v9h.bin").exists(), "no build with round 7's pictures")
@unittest.skipUnless(shutil.which("cc") or shutil.which("gcc") or shutil.which("clang"), "no C compiler")
@unittest.skipUnless(importlib.util.find_spec("numpy"), "no numpy (the shared venv's python has it)")
class Picture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import r7pix
        cls.X = r7pix

    def course(self, mode, spoil=None, patch=None, **k):
        c = self.X.Check(PRE)
        c.spoil = spoil
        if patch:
            patch(c.build)
        return c.course(mode, **k)

    def wrong(self, c):
        return [q[1] for q in c.res if q[3]], dict(c.err)

    def test_a_whole_round(self):
        c = self.course("clear", step=5, noise=11, opl=1, after=14.0)
        self.assertEqual(self.wrong(c), ([], {}))
        self.assertGreater(len(c.res), 400)                                  # (every fifth; how many are left out goes by the crowd)
        cams = [q[2][0] for q in c.res]
        self.assertEqual((min(cams), max(cams)), (256, 1536))                # (from the start to the boss's place)
        for what in ("covering cells", "RoboCop", "weapon 0", "bullet", "flash", "spark", "grenade", "explosion", "solid", "$01", "$02", "$08", "$08 green", "$0F", "$1D", "$2B",
                     "STAGE CLEAR") + tuple(q for q in self.OWN if q not in self.SHORT):
            self.assertGreater(c.seen[what], 0, what)
        self.assertEqual(c.lg.notes, "")
        self.assertEqual(c.seen["gun kind 6 of another type"], 0)            # (h7_om8 asks for the gun, then for the two types)

    OWN = ("car", "turret", "shell", "shell's spark", "spike", "light", "dial", "flamethrower $01", "flamethrower $02", "flame", "robot", "robot's fire", "bomb", "bomb's burst",
           "fireball", "fireball's flash", "turret green")
    SHORT = ("shell's spark", "robot's fire", "bomb's burst", "fireball's flash", "turret green")   # (some pictures long: every fifth may miss them; the next test looks at all)

    def test_each_of_the_rounds_own_objects_is_missed(self):
        """one of each kind left out of the model's list, in a picture of its own: the ROM has drawn it, and the check says so"""
        c = self.X.Check(PRE)
        left, at, look = set(self.OWN), {}, c.look

        def without(p, frames):
            if not left:
                return
            out = c.objects(p)
            for what in sorted(left):
                q = next((out[i] for i, w in c.said.items() if w == what and c.shows(p, out[i])), None)
                if q:
                    c.spoil = lambda objs, q=q: objs.remove(q)
                    look(p, frames)
                    c.spoil = None
                    left.discard(what)
                    at[what] = p.n
                    break
        c.look = without
        c.course("clear", noise=13)
        self.assertEqual(left, set())
        self.assertEqual({k: n for k, n in at.items() if not any(q[0] == n and q[4] is not None for q in c.res)}, {})

    def test_the_pens_that_stage_clear_borrows(self):
        """bank 2's 7 and 12: only the solids' pictures 0 and 6 wear them, and no solid of this map is one"""
        c = self.X.Check(PRE)
        d, g, sol, there = c.d, c.build.g, c.d.o["N7_SOL"], set()

        def wears(n):
            return any(bank == 2 and {7, 12} & set(d.cell(pl).ravel().tolist()) for pl, bank, *_ in d.rec(d.number(n)))
        look = c.look

        def seen(p, frames):
            there.update(p.b(g["PAL_RAM"] + g["SDR_OBJ"] + 16 * i) & 15 for i in range(p.b(g["cr_jk"] + 1)))
            look(p, frames)
        c.look = seen
        c.course("quiet", step=50)
        borrowed = {k for k in range(16) if wears(sol + k)}
        self.assertEqual(borrowed, {0, 6})
        self.assertGreater(len(there), 3)
        self.assertFalse(there & borrowed)
        self.assertRegex((V9 / "v9text.asm").read_text(), r"(?s)sc_pens:.{0,900}db 2, 12, 7, 4")         # (map 4's row, which is map 5's too)

    def test_a_fault_is_told(self):
        def first(objs, f):
            return next((i for i, q in enumerate(objs) if f(q)), None)
        cover = self.X.Data().o["N7_COVER"]
        he = lambda q: isinstance(q[0], str)                                 # noqa: E731

        def moved(objs):
            i = first(objs, he)
            if i is not None:
                objs[i][1] += 1

        def gone(objs):
            i = first(objs, he)
            if i is not None:
                del objs[i]

        def green(objs):
            i = first(objs, he)
            if i is not None:
                objs[i][3] ^= 1

        def back(objs):                                                      # (he in front of the flight)
            i, j = first(objs, he), first(objs, lambda q: not isinstance(q[0], str) and cover <= q[0] < cover + 40)
            if i is not None and j is not None:
                objs.insert(0, objs.pop(i))
        for name, f, a, b in (("moved", moved, 60, 200), ("gone", gone, 60, 200), ("green", green, 60, 200), ("in front of the flight", back, 700, 1100)):
            with self.subTest(name):
                bad, err = self.wrong(self.course("clear", f, a=a, b=b, step=20))
                self.assertTrue(bad, name)
                self.assertEqual(bool(err), name != "green", name)            # (his copies' cells stand in his own bank: the dots tell it, the table does not)

    def test_a_death_and_its_windows(self):
        c = self.course("die_street", noise=12, opl=0)
        self.assertEqual(self.wrong(c), ([], {}))
        self.assertGreater(len(c.nwin), 150)                                 # (closing, black, opening: their frames)
        self.assertGreater(len(set(c.nwin)), 1)

        def lit(b):                                                          # the boss's light's run not put out: FAR49's h7_ltz takes the lit bytes
            lab = labels(PRE + ".far49.labels")
            at = b.rom.index(bytes((0x21, lab["h7_ltb"] & 255, lab["h7_ltb"] >> 8)), lab["FAR49_BANK"] * 8192, (lab["FAR49_BANK"] + 1) * 8192)
            b.buf[at + 1:at + 3] = bytes((lab["h7_ltp"] & 255, lab["h7_ltp"] >> 8))
        c = self.course("die_boss", patch=lit, a=1200, step=1)
        self.assertTrue(self.wrong(c)[0])


    def test_the_lights_run_on_through_a_death(self):
        """(MAME n7d4: the bridge's lights keep their round through his death and into the new life)"""
        def again(m, n):                                                     # (a wrong input: the round begins anew as he dies)
            if m.peek("r_state") == 6:
                at = 9 * 16384 + c.L["m7_bx"]
                c.ram[at:at + 3] = 0
        for spoil in (None, again):
            c = self.X.Check(PRE)
            c.L.update({"m7_bx": labels(PRE + ".far49.labels")["m7_bx"]})
            poke = c.poke
            c.poke = lambda m, n: (poke(m, n), spoil and spoil(m, n))
            c.course("die_flight", noise=7, opl=1)
            self.assertGreater(c.seen["light"], 100)
            self.assertEqual(bool(self.wrong(c)[0]), spoil is not None)

    def test_a_picture_that_waits_as_the_closing_starts(self):
        """at the boss's place his band writes the windows' pen: the last picture's blank comes before the pen is black, or the window would be dark grey"""
        l5, bank = labels(PRE + ".far45.labels"), labels(PRE + ".far49.labels")["FAR45_BANK"]

        def hasty(b):                                                        # (a wrong input: r4_lcl does not wait)
            at = b.rom.index(bytes((0x3A, l5["v9_ready"] & 255, l5["v9_ready"] >> 8, 0xB7)), bank * 8192 + l5["r4_lcl"] - 0xA000)
            b.buf[at:at + 3] = bytes((0xAF, 0, 0))
        for spoil in (None, hasty):
            c = self.X.Check(PRE)
            if spoil:
                spoil(c.build)
            poke, came = c.poke, []

            def waits(m):
                came.append(m.peek(l5["v9_ready"]))
                m.poke(l5["v9_ready"], 1)
                return False

            def first(m, n):
                poke(m, n)
                if n == 1:
                    m.stop_at(l5["r4_lcl"], bank, waits)
            c.poke = first
            c.course("die_boss", noise=3, opl=0, a=1200)
            self.assertEqual(len(came), 1)
            self.assertEqual(bool(self.wrong(c)[0]), spoil is not None)


if __name__ == "__main__":
    unittest.main()
