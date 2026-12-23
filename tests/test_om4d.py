"""Step om4d (2026-12-23): round 7's crowd beside everything else that stands on the street. The V9990 shows 16 sprites a line; the crowd's gate (msx/v9k/v9gate5.asm,
J7B) lets the next enemy in only where there is room beside the HUD, RoboCop, the crowd, the explosions and now the turrets, the spikes, the police car, the stairs'
covering cells, a man with the flamethrower and a window's second gunman to come; on a line that is fuller all the same the explosions, the grenades and the shots
stand behind everything else for that picture (msx/v9k/v9mach7.asm m7_end). Every check here is also given a wrong input, and must refuse it.

- the gate's rows are not under what the records of step om3 have on any line, for each of those things;
- each thing put there and taken away on a moment of a course: the lines' counts differ by its rows at its place, and by nothing else;
- played with a score over 100,000 points: nobody who walks, no machine and nothing of the HUD loses a line of its picture but in a handful of pictures; with the
  figures of this step taken out there are many;
- the table's order on such pictures is the model's (tools/v9k/om2/r7pix.py gives_way); with the ROM's moves taken out the check says so."""
import collections
import importlib.util
import itertools
import shutil
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools/v9k/sim"), str(ROOT / "tools/v9k/om2")]
from test_eq1w import labels, newest  # noqa: E402

PRE = newest()
FAR = labels(PRE + ".far47.labels") if PRE and Path(PRE + ".far47.labels").exists() else {}
if "g5_cov" not in FAR:
    PRE = None                                                              # (a build from before this step)
PAGE = 0x7000                                                               # the rules' page is a copy of FAR47's from 9000h on, at 2000h (msx/v9k/v9rul7.inc RS5_43)
TURRETS = ((535, 383), (439, 351), (583, 383), (727, 479), (743, 479), (759, 479), (1031, 335), (1095, 335), (1159, 335), (1383, 335), (1431, 335), (1479, 335), (1543, 335))
FLIGHTS = (929, 1440)                                                       # the first of each one's 7 columns of 16 dots
NEW = ("g5_1f", "g5_17", "g5_car", "g5_cov", "g5_82")                       # what this step counts


def steps(name, rom=None):
    """a gate's rows: [(place less 208: two lines each from the y, step)]"""
    b = labels(PRE + ".labels")["FAR47_BANK"] * 8192 + FAR[name] - 0xA000
    v = (rom or Path(PRE + ".rom").read_bytes())[b:b + 20]
    return [(v[1 + 2 * i] - 208, v[2 + 2 * i] - (v[2 + 2 * i] > 127) * 256) for i in range(v[0])]


def without(b, *names):
    """the ROM in the machine with those rows put to nothing"""
    for name in names:
        at = b.g["FAR47_BANK"] * 8192 + FAR[name] - 0xA000
        for i in range(b.rom[at]):
            b.buf[at + 2 + 2 * i] = 0


@unittest.skipUnless(PRE and (ROOT / "build/v9k/r7/v9h.bin").exists(), "no build with this step's gate")
@unittest.skipUnless(shutil.which("cc") or shutil.which("gcc") or shutil.which("clang"), "no C compiler")
@unittest.skipUnless(importlib.util.find_spec("numpy"), "no numpy (the shared venv's python has it)")
class Gate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import machine
        import r7pilot
        import r7pix
        cls.M, cls.P, cls.X = machine, r7pilot, r7pix


class Marks(unittest.TestCase):
    """The three groups that give way are found by marks in the list: a way past one of them would leave the last picture's, and m7_end would move entries by it."""
    ENDS = (("m7_bmb", "m7b1", "ld (g_ebe),a"),)                            # a routine, the label behind it, the mark that every way through it sets

    def ways(self, text, name, stop, mark):
        """the routine's own ways out before its mark is set"""
        out, on = [], False
        for ln in text.splitlines():
            code = ln.split(";")[0].rstrip()
            m = code.split(":")[0] if code and not code[0].isspace() else ""
            if m == name:
                on = True
            elif m == stop:
                break
            c = code[len(m) + 1 if m else 0:].strip()
            if on and c == mark:
                return out
            if on and c.split(" ")[0] in ("ret", "jp"):
                out.append(c)
        return out + ["no mark"]

    def test_no_way_past_a_mark(self):
        text = (ROOT / "msx/v9k/v9mach7.asm").read_text()
        for name, stop, mark in self.ENDS:
            self.assertEqual(self.ways(text, name, stop, mark), [], name)
            self.assertEqual(self.ways(text.replace("jr nz,m7b0", "ret nz"), name, stop, mark), ["ret nz"])          # (as two steps' work met here)
            self.assertEqual(self.ways(text.replace("m7b0:   ld a,(nsat) ", "m7b0:   ret         "), name, stop, mark)[:1], ["ret"])


class Rows(Gate):
    def under(self, name, figures, rows=None):
        """the places (two lines each from the y) where the gate's rows are under the most sprites that a picture of FIGURES, each of so many numbers, has on a line"""
        c = self.c
        most = collections.Counter()
        for figure, blink in itertools.product(figures, (0, 1)):
            n = collections.Counter(line for k in figure for _, oy, *_ in c.pieces(k, 100, 100, blink) for line in range(oy - 100, oy - 84))
            for line, v in n.items():
                most[line // 2] = max(most[line // 2], v)
        self.assertGreater(max(most.values()), 0, name)
        ours = {i: sum(s for at, s in rows or steps(name) if at <= i) for i in range(-48, 48)}
        return [i for i in sorted(most) if ours[i] < most[i]]

    def test_every_thing_has_the_room_that_its_pictures_need(self):
        self.c = c = self.X.Check(PRE)
        o = c.d.o
        N = lambda k, n: [(o["N7_" + k] + i,) for i in range(n)]                                              # noqa: E731
        burning = [(a, f) for (a,), (f,) in itertools.product(N("ROBOT", 9), N("RFIRE", 2))]
        one, two = N("TANK1", o["N7_TANK2"] - o["N7_TANK1"]), N("TANK2", o["N7_FLAME"] - o["N7_TANK2"])        # (two a frame, his two sides; he dies in 10-12, in 3-5)
        self.assertEqual((len(one), len(two)), (32, 14))
        things = {"g5_1f": N("TURRET", 7), "g5_17": N("SPIKE", 5), "g5_car": N("CAR", 4), "g5_1c": burning, "g5_01": one[:18] + one[24:], "g5_82": two[:4] + two[10:],
                  "g5_dy": one[18:24] + two[4:10]}
        for name, figures in things.items():
            self.assertEqual(self.under(name, figures), [], name)
            at, s = steps(name)[0]
            self.assertTrue(self.under(name, figures, [(at, s - 1)] + steps(name)[1:]), name)                  # (a wrong input: a sprite fewer)
        self.assertEqual(self.under("g5_17", N("SPIKE", 5), [(-24, 1), (1, -1)]), list(range(-40, -24)))      # (this step's first draft: the picture of the way up)

    def test_the_covering_cells(self):
        """all of a flight's cells at once, by its grid's rows"""
        c = self.X.Check(PRE)
        for cells in c.d.cov:
            n = collections.Counter(line for _, cy, _ in cells for line in range(cy, cy + 16))
            top = min(n)
            self.assertIn(top, (384, 400))
            ours = {line: sum(s for at, s in steps("g5_cov") if 400 + 2 * at <= line) for line in range(300, 520)}
            self.assertEqual([line for line in sorted(n) if line < 480 and ours[line // 2 * 2] < 1], [])
            self.assertLessEqual(max(ours.values()), max(n.values()))                                          # (as many as stand behind each other's rows)


class Count(Gate):
    """GWORK: the sprites on the window's lines, two a byte, as the gate has them once a tick"""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.b = b = cls.M.Build(PRE)
        g = cls.g = {**FAR, **b.g}
        m = cls.M.Machine(b, 0)
        m.run(until=8.0)
        cls.M.enter(m, 7)
        c, cls.at = cls.P.Course(m, "quiet"), {}

        def asked(q):
            if q.L.m_get(q.m, 0) == FAR["g5_base"] - PAGE:
                cls.at.setdefault((q.peek("cam_x", 2) + 256) // 32, q.clone())
            return False
        m.stop_at(FAR["g5_base"] - PAGE, None, asked)
        c.play(limit=1500)
        cls.slots = [g["sl_blk"] + i * g["SL_LEN"] for i in range(2)] + [g["fo_blk"] + i * g["SL_LEN"] for i in range(5)] + [g["XG_A"] + i * g["SL_LEN"] for i in range(g["XS_N2"])] \
            + [g["XS_BB"] + i * g["SL_LEN"] for i in range(g["XS_N2B"])] + [g["XG_C"] + i * g["SL_LEN"] for i in range(g["XG_NC"])]

    def moment(self, cam):
        """the machine as the gate begins to count, somewhere on the round, the street empty and the camera set"""
        q = self.at[min(self.at, key=lambda k: abs(k * 32 - cam))].clone()
        q.br = {}
        g = self.g
        for a in self.slots + [g["XG_EX"] + i * g["EX4_L"] for i in range(g["EX4_N"])] + [g["SB_ON"] + i for i in range(g["SB_N"])] + [g["rp_tab"], g["rp_tab"] + 2, g["sp_q"] + 2 * g["SPQ_LEN"]]:
            q.poke(a, 0)
        for i in range(len(TURRETS)):
            q.poke(g["FF_ST"] + i, 0xFF)
        q.poke("score", 0, 5, 0x34, 0x12)
        q.poke("cam_x", cam - 256 & 255, cam - 256 >> 8)
        q.poke("rx", cam + 20 & 255, cam + 20 >> 8)
        q.poke("ry", 480 & 255, 480 >> 8)
        self.assertEqual(q.peek("cam_y", 2), 256)
        return q

    def counts(self, q, *pokes):
        q = q.clone()
        q.br = {}
        for a, *v in pokes:
            q.poke(a, *v)
        q.stop_at(FAR["g5_lv"] - 1 - PAGE)                                  # (g5_base's end)
        self.assertIsNotNone(q.run(0.1))
        return [q.peek(self.g["GWORK"] + i) for i in range(106)]

    def rows(self, name, y=None, at=None):
        """what NAME's rows add to the counts with its y there"""
        at, out = (y - 256 - 36 + 96) // 2 if at is None else at, [0] * 107
        for place, s in steps(name):
            out[max(0, min(106, at + place - 48))] += s
        return list(itertools.accumulate(out))[:106]

    def differ(self, q, there, gone=(), *rows):
        """THERE less GONE is the sum of ROWS"""
        a, b = self.counts(q, *there), self.counts(q, *gone)
        self.assertEqual([x - y for x, y in zip(a, b)], [sum(v) for v in zip(*rows)] if rows else [0] * 106)
        return a, b

    def man(self, k, type_, x, y, dead=0, gun=1):
        g, a = self.g, self.slots[k]
        o = {n: g["en_" + n] - g["en_on"] for n in ("type", "x", "y", "dead", "f1e")}
        return [(a, 1), (a + o["type"], type_), (a + o["x"], x & 255, x >> 8), (a + o["y"], y & 255, y >> 8), (a + o["dead"], dead), (a + o["f1e"], gun)]

    def test_the_empty_street(self):
        """the HUD's two groups and RoboCop, nobody else"""
        q = self.moment(700)
        n = self.counts(q)
        self.assertEqual(n, [sum(v) for v in zip(self.rows("g5_hud", at=48), self.rows("g5_hub", at=48 + 98), self.rows("g5_r", 480))])
        self.assertEqual((n[0], n[8], n[16]), (8, 6, 0))

    def test_a_million_points(self):
        self.differ(self.moment(700), [("score", 1)], [], self.rows("g5_hum", at=48))

    def test_the_turrets_and_the_spikes(self):
        """each from 8 px out of the left edge to 120 px out of the right one, while it is there"""
        seen = set()
        for cam in range(256, 1537, 64):
            q = self.moment(cam)
            for i, (x, y) in enumerate(TURRETS):
                near = -8 <= x - cam < 256 + 120
                name = "g5_17" if y == 479 else "g5_1f"
                self.differ(q, [(self.g["FF_ST"] + i, 1)], [], self.rows(name, y) if near else [0] * 106)
                seen.add((i, near))
        self.assertEqual(len(seen), 2 * len(TURRETS))
        f9, rom = labels(PRE + ".far49.labels"), self.b.rom                                                   # (the drawing's own places: tests/test_om2b.py holds them to the rules')
        at = self.g["FAR49_BANK"] * 8192 + f9["m7_fit"] - 0xA000
        self.assertEqual([tuple(int.from_bytes(rom[at + 4 * i + k:][:2], "little") for k in (0, 2)) for i in range(13)], list(TURRETS))

    def test_the_police_car(self):
        q = self.moment(335)
        n = [self.counts(q, ("cam_x", cam - 256 & 255, cam - 256 >> 8)) for cam in (335, 336)]
        self.assertEqual([a - b for a, b in zip(*n)], self.rows("g5_car", 479))

    def test_the_men(self):
        """by type and gun; a trooper who has swooped down keeps his place up there; the dying by one figure; nobody far from the view"""
        cam = 560                                                            # (no flight within reach)
        q = self.moment(cam)
        for (t, gun), name in {(1, 1): "g5_01", (1, 6): "g5_01", (2, 1): "g5_02", (2, 6): "g5_82", (8, 1): "g5_08", (0x1D, 1): "g5_1d", (0x2B, 1): "g5_2b"}.items():
            for k in (0, 3, 8, 17, 21):
                self.differ(q, self.man(k, t, cam + 100, 303, gun=gun), [], self.rows(name, 303))
        self.differ(q, self.man(8, 8, cam + 100, 303) + self.man(9, 2, cam + 60, 367), [], self.rows("g5_08", 303), self.rows("g5_02", 367))
        self.differ(q, self.man(8, 8, cam + 100, 420), [], self.rows("g5_08", 420), self.rows("g5_08", 335))
        self.differ(q, self.man(8, 8, cam + 100, 343), [], self.rows("g5_08", 343))
        self.differ(q, self.man(8, 1, cam + 100, 420, dead=1), [], self.rows("g5_dy", 420))
        for x in (cam - 65, cam + 256 + 64):
            self.differ(q, self.man(8, 1, x, 420))
        for x in (cam - 64, cam + 256 + 63):
            self.differ(q, self.man(8, 1, x, 420), [], self.rows("g5_01", 420))

    def test_an_explosion(self):
        a, g = self.g["XG_EX"] + 3 * self.g["EX4_L"], self.g
        self.differ(self.moment(700), [(a, 1), (a + g["EX4_X"], 800 & 255, 800 >> 8), (a + g["EX4_Y"], 400 & 255, 400 >> 8)], [], self.rows("g5_0e", 400))

    def test_a_windows_second_gunman(self):
        """from the first one's death on: 25 ticks in rp_tab, then in the field slots' queue, till he comes up"""
        q, g = self.moment(1300), self.g
        one = self.rows("g5_02", 303)
        self.differ(q, [(g["rp_tab"], 49, 5)], [], one)
        self.differ(q, [(g["rp_tab"], 49, 5, 53, 20)], [], one, one)
        self.differ(q, [(g["sp_q"] + 2 * g["SPQ_LEN"], 1)], [], one)
        self.differ(q, self.man(2, 2, 1311, 303), [], one)                                                     # (in his slot: the same room)

    def test_a_flight(self):
        """its covering cells count once somebody on the ground stands behind it, or it lies between two who do; on the other side of both, or up high: no"""
        cov = self.rows("g5_cov", at=FAR["G5_FL0"])
        self.assertGreater(sum(cov), 0)
        for cam, x0 in ((860, FLIGHTS[0]), (1400, FLIGHTS[1])):
            q = self.moment(cam)
            he = lambda x: ("rx", x & 255, x >> 8)                                                             # noqa: E731
            self.differ(q, [he(x0 + 50)], [he(x0 - 60)], cov)
            man = lambda x, y=479: self.man(8, 1, x, y)                                                        # noqa: E731
            for a, b, hidden in ((x0 - 60, x0 + 50, True), (x0 - 60, x0 + 150, True), (x0 - 60, x0 - 30, False), (x0 + 150, x0 + 170, False), (x0 + 150, x0 - 30, True)):
                self.differ(q, [he(a), *man(b)], [he(x0 - 60)], self.rows("g5_01", 479), *([cov] if hidden else []))
            self.differ(q, [he(x0 - 60), *man(x0 + 50, 303)], [he(x0 - 60)], self.rows("g5_01", 303))


class Play(Gate):
    """courses with 123,400 points, in the small machine"""

    def course(self, mode, noise, patch=None, **k):
        """r7pix.py's Check over a course; its .cut: the pictures in which somebody who does not give way loses a line, by who, its .full: those with a line over 16"""
        c = self.X.Check(PRE)
        if patch:
            patch(c.build)
        c.cut, c.full, poke, look = collections.Counter(), 0, c.poke, c.look

        def score(m, n):
            if n == 5:
                m.poke(c.L["score"], 0, 0x12, 0x34, 0)
            poke(m, n)

        def lines(p, frames):
            cam, blink = (p.w(c.L["cam_x"]) + 256, p.w(c.L["cam_y"])), p.n & 1
            objs = c.objects(p)
            behind = {id(q) for q, f in zip(objs, c.behind(objs)) if f} if c.boss(p) else ()
            objs = c.covers(p, objs, cam, blink)
            gives = {id(q) for a, b in c.groups for q in objs[a:b]}
            objs = c.gives_way(p, objs, cam, blink)
            real, exp, _ = c.table7(p, objs, cam, blink, 0, [id(q) in behind for q in objs])
            first, n, cut = len(real) - len(exp), collections.Counter(), set()                                 # (the HUD's entries stand first)
            for i, (_, y, *_) in enumerate(real):
                at = range(max(0, y), min(212, y + 16))
                if any(n[q] >= 16 for q in at) and (i < first or id(objs[exp[i - first][5]]) not in gives):
                    cut.add("HUD" if i < first else c.kind(objs[exp[i - first][5]][0]))
                n.update(at)
            c.cut.update(cut)
            c.cut["pictures"] += bool(cut)
            c.full += max(n.values()) > 16
            if k.get("dots"):
                look(p, frames)
        c.poke, c.look = score, lines
        return c.course(mode, noise=noise, step=k.get("step", 1), a=k.get("a", 1), b=k.get("b", 10 ** 6))

    def test_nobody_loses_a_line(self):
        """(quiet: till the boss is made, 663 ticks after the point: from then on nothing gives way; a fight in which people come in: tests/test_ck7c.py)"""
        for mode, noise, b in (("quiet", 5, 1375), ("clear", 3, 10 ** 6)):
            c = self.course(mode, noise, b=b)
            self.assertGreater(c.full, 25, mode)                             # (there are such lines: whose shots and explosions they cut)
            self.assertLessEqual(c.cut["pictures"], 6, (mode, c.cut))         # (clear: 4 or 5: which ticks show a picture hangs on some cycles more or less)
            self.assertEqual(c.cut["HUD"], 0)

    def test_without_the_new_figures(self):
        c = self.course("quiet", 5, lambda b: without(b, *NEW))
        self.assertGreater(c.cut["pictures"], 12, c.cut)

    def test_the_order(self):
        """the model's to the last entry; and with the ROM's moves taken out the check says so"""
        c = self.course("quiet", 5, a=700, b=1100, dots=True)
        self.assertGreater(c.seen["the explosions give way"] + c.seen["the shots give way"], 5)
        self.assertEqual(([q[1] for q in c.res if q[3] or q[4] is not None], dict(c.err)), ([], {}))
        f9 = labels(PRE + ".far49.labels")

        def still(b):                                                        # (m7_end: the marks of the groups found on a full line put to nothing)
            at = b.rom.index(bytes((0x3A, f9["m7_n0"] & 255, f9["m7_n0"] >> 8, 0x1F)), b.g["FAR49_BANK"] * 8192, (b.g["FAR49_BANK"] + 1) * 8192)
            b.buf[at:at + 3] = bytes((0xAF, 0xC9, 0))
        c = self.course("quiet", 5, still, a=700, b=1100, dots=True)
        self.assertIn("the table", c.err)


if __name__ == "__main__":
    unittest.main()
