"""Step hw63d (2026-12-22): what lies in front of what in round 5, the narcotics factory (the code's map 3), and when. With a build tree only; every check here is also
given the code of the day before, or a fault, and must refuse it.

- the edges of flights 3 and 5 (msx/v9k/v9r5.asm m5_edg, m5_col): the arcade makes a flight as its trigger comes into the window (the spawner $27BC), so a strip of 8
  dots of flight 3 pops in with the camera at x 439 or less on the floor y 880, one of flight 5 with it at 535 or more. FAR41's own code in a small Z80
  (tools/v9k/nf0/z80mini.py) as the camera goes, the ring of names kept as msx/v9k/v9r.asm cols_queue keeps it: what stands in the window is the arcade's in every
  picture, on ways of 1 to 3 dots a tick, back and forth, with a new life anywhere on them; and one column more is asked for, twice a round. Behind the strips stands the wall, as in the arcade: the map had left
  its cells empty, for the flights hide them."""
import os
import re
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = Path(os.environ.get("BUILD") or ROOT / "build")
ROM = BUILD / "rom"
sys.path[:0] = [str(ROOT / "tools/v9k/nf0")]
import z80mini  # noqa: E402


def built():
    """the newest V9990 build's prefix that has map 3's bank, or None"""
    f = [p for p in ROM.glob("game_v9k*.far41.labels") if p.with_name(p.name[:-len(".far41.labels")] + ".rom").exists()] if ROM.is_dir() else []
    return ROM / max(f, key=lambda p: p.stat().st_mtime).name[:-len(".far41.labels")] if f else None


def labels(path):
    out = {}
    for m in re.finditer(r"(?m)^(\w+):\s+equ\s+\$([0-9a-fA-F]+)", Path(path).read_text()):
        out.setdefault(m[1], int(m[2], 16))
    return out


def lists(bank, at):
    """a list of pieces (msx/v9k/v9lay4.inc m4_lay): [(place, bytes)]"""
    out, i = [], at - 0xA000
    while struct.unpack_from("<H", bank, i)[0]:
        p, n = struct.unpack_from("<HH", bank, i)
        out.append((p, bank[i + 4:i + 4 + n]))
        i += 4 + n
    return out


class Mem:
    def __init__(self):
        self.b = bytearray(0x10000)

    def rd(self, a):
        return self.b[a & 0xFFFF]

    def wr(self, a, v):
        self.b[a & 0xFFFF] = v & 255

    def w(self, a, v):
        self.wr(a, v)
        self.wr(a + 1, v >> 8)


class Cpu(z80mini.Z80):
    """the words between the memory and BC, DE, SP too"""

    def ed(self, op):
        if op & 0xC7 == 0x43:
            a, k = self.imm2(), ("BC", "DE", "HL", "SP")[op >> 4 & 3]
            if op & 8:
                self.setp(k, self.m.rd(a) | self.m.rd(a + 1) << 8)
            else:
                self.m.wr(a, self.pair(k) & 255)
                self.m.wr(a + 1, self.pair(k) >> 8)
        else:
            super().ed(op)


@unittest.skipUnless(built(), "no build tree")
class Page0(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pre = pre = built()
        rom = Path(f"{pre}.rom").read_bytes()
        cls.lab = {n: labels(f"{pre}.far{n}.labels") for n in (35, 37, 41)}
        cls.bank = {n: rom[cls.lab[n][f"FAR{n}_BANK"] * 8192:][:8192] for n in cls.lab}
        g = cls.lab[41]
        cls.v5m = rom[g["V5M_BANK"] * 8192:][:8192]
        cls.pieces = lists(cls.bank[41], g["r4_ovl"]) + lists(cls.bank[37], cls.lab[37]["m5_ovl"])

    def mem(self, n=41):
        m = Mem()
        for p, d in self.pieces:
            m.b[p:p + len(d)] = d
        m.b[0x8000:0xA000] = self.v5m
        m.b[0xA000:0xC000] = self.bank[n]
        return m


L3, L5 = 440, 784                       # the edges' first dots: the strip of 8 dots of flight 3 (its right end), of flight 5 (its left end)
CQ = 2                                  # the columns that the engine queues a picture in round 5 (msx/v9k/v9r.asm mp_cqc, tools/v9k/m2d/v9mt.py V9_CQMAX)


class Edges(Page0):
    """the camera's way through the round's floors, a picture a step"""

    def column(self, m, c, layer=0):
        """the 64 names that m4_col makes of a layer's column"""
        g = self.lab[41]
        m.wr(g["cqd"], c)
        m.wr(g["cqf"], layer)
        cpu = Cpu(m)
        cpu.sp = 0xF000
        cpu.push(0xD000)                                                    # (the queue's entry: the names' place)
        cpu.traps = {g["map8"]: lambda q: None}
        cpu.pc = g["m4_col"]
        while cpu.pc != g["X31_cq_have"]:
            cpu.step()
        self.assertEqual(cpu.sp, 0xF000)
        return bytes(m.b[0xD000:0xD080])

    def whole(self, c, late):
        """the same column by the tile map in the ROM, with every flight (but the late one, flight 4, until it is there)"""
        g, b = self.lab[41], self.v5m
        t = c >> 1
        if late and 0 <= t - g["N3_LATE_C"] < g["N3_LATE_CN"]:
            t += g["V5_FLATE"] - g["N3_LATE_C"]
        elif t >= g["V5_FCOL"]:
            t = g["V5_FCOL"] - 1
        out = b""
        for k in b[g["V5_FMAP_A"] - 0x8000 + 32 * t:][:32]:
            out += b[g["V5_FTIL_A"] - 0x8000 + 8 * k + 4 * (c & 1):][:4]
        return out

    def walk(self, way, m=None, die=()):
        """way: the camera's places, a picture each. [(picture, x, the layer's columns in the window that are not the arcade's)], the most columns asked for in a picture"""
        g = self.lab[41]
        m = m or self.mem()
        ring, last, wrong, most, three, five, owed = {}, None, [], 0, False, False, False
        for i, (x, y) in enumerate(way):
            if i in die:                                                    # a new life: the rings empty, the round's variables kept
                m.b[g["RING_F"]:g["RING_F"] + 64] = b"\xff" * 64
                m.wr(g["X31_cq_more"], 1)
            m.w(g["cam_x"], x - 256)
            m.w(g["cam_y"], y)
            cpu = Cpu(m)
            cpu.sp = 0xF000
            cpu.call(g["m4_cam"])
            three = three or (x <= 439 and y <= 640)                        # the arcade's: a flight comes once
            five = five or (x >= 535 and y <= 512)
            asked = 0
            if x >> 3 != last or m.rd(g["X31_cq_more"]):                    # msx/v9k/v9r.asm cols_queue, cq_layer
                full = i == 0 or i in die                                   # (a set-up takes them all before the display goes on)
                for w in range((x >> 3) - 1, (x >> 3) + 35):
                    c = w - 32
                    if 0 <= c < 192 and m.rd(g["RING_F"] + (w & 63)) != w & 255 and (full or asked < CQ):
                        m.wr(g["RING_F"] + (w & 63), w)
                        ring[w & 63] = self.column(m, c)
                        asked += not full
                last = x >> 3
                m.wr(g["X31_cq_more"], int(asked >= CQ))
            most = max(most, asked)
            late = bool(m.rd(g["m5_late"]))
            rows = [2 * (r & 63) + k for r in range(y + 36 >> 3, (y + 36 + 211 >> 3) + 1) for k in (0, 1)]
            for w in range(x >> 3, (x + 255 >> 3) + 1):
                want = bytearray(self.whole(w - 32, late))
                if w == L3 >> 3 and not three or w == L5 >> 3 and not five:
                    want[2 * 10:2 * 30] = bytes(40)                         # y 592-751
                if any(ring[w & 63][k] != want[k] for k in rows):
                    wrong.append((i, x, w * 8))
        return wrong, most

    @staticmethod
    def way(step, back=0):
        """the round's cameras from the street to flight 6, step dots a picture; back: he turns back at each edge and goes on"""
        def go(a, b, y):
            s = step if b > a else -step
            return [(x, y) for x in range(a, b, s)] + [(b, y)]

        def up(x, a, b):
            return [(x, y) for y in range(a, b, -2)] + [(x, b)]
        out = go(256, 512, 752) + up(512, 752, 640)
        out += (go(512, 439 + 2, 640) + go(441, 470, 640) if back else []) + go(470 if back else 512, 256, 640)
        out += (go(256, 460, 640) + go(460, 256, 640) if back else []) + up(256, 640, 512)
        out += (go(256, 533, 512) + go(533, 500, 512) + go(500, 545, 512) + go(545, 510, 512) if back else []) + go(510 if back else 256, 583, 512)
        return out + go(583, 761, 512) + go(761, 697, 512) + go(697, 1024, 512)

    def test_a_flights_edge_comes_when_the_arcade_makes_it(self):
        for step in (1, 2, 3):
            for back in (0, 1):
                wrong, most = self.walk(self.way(step, back))
                self.assertEqual(wrong, [], (step, back))
                self.assertLessEqual(most, 2, (step, back))                 # (the camera's own column, and the flight's in two pictures of the round)

    def test_a_new_life_keeps_what_was_there(self):
        way = self.way(3, 1)
        edges = [i for i, (x, y) in enumerate(way) if y <= 640 and (432 <= x <= 448 or 526 <= x <= 542)]
        self.assertGreater(len(edges), 20)
        for i in edges:
            self.assertEqual(self.walk(way, die=(i,))[0], [], (i, way[i]))

    def test_the_street_does_not_make_flight_3(self):
        g, m = self.lab[41], self.mem()
        self.assertEqual(self.walk([(x, 752) for x in range(256, 513, 3)], m)[0], [])
        self.assertEqual(m.rd(g["m5_ec"]), 0)
        for y in (640, 512):
            m = self.mem()
            self.walk([(439, y)], m)
            self.assertEqual(m.rd(g["m5_ec"]), g["M5_EC5"] - g["M5_EC3"])

    # the cells of the wall that the strips hide, which the map has empty, and a place where the map has the same picture of the arcade's (its own twin)
    WALL = {(440, 744): (504, 616), (784, 592): (720, 592), (784, 600): (720, 600), (784, 608): (560, 608), (784, 616): (560, 616), (784, 624): (768, 624)}

    def test_the_wall_stands_behind_the_strips(self):
        """layer B's two columns have the wall there, always (the flights' cells are whole): the names that the map has at the twins; every other name is the map's"""
        g, m = self.lab[41], self.mem()
        m.wr(g["H4_COL"], 0xC9)
        old = {c: self.column(m, c, 0x80) for c in range(192)}
        at = lambda x, y: ((x - 256) // 8, y % 512 // 8 * 2)                                             # noqa: E731
        for ec in (0, g["M5_EC5"] - g["M5_EC3"], g["M5_ECX"]):
            m = self.mem()
            m.wr(g["m5_ec"], ec)
            for c in range(192):
                want = bytearray(old[c])
                for (x, y), (u, v) in self.WALL.items():
                    (k, r), (n, s) = at(x, y), at(u, v)
                    if k == c:
                        self.assertEqual(bytes(want[r:r + 2]), b"\0\0", (x, y))
                        self.assertNotEqual(old[n][s:s + 2], b"\0\0", (u, v))
                        want[r:r + 2] = old[n][s:s + 2]
                self.assertEqual(self.column(m, c, 0x80), bytes(want), (c, ec))

    def test_a_flights_strip_hides_the_wall(self):
        """once a strip is there none of its dots lets the wall through: its names are none of the empty one"""
        m = self.mem()
        m.wr(self.lab[41]["m5_ec"], self.lab[41]["M5_ECX"])
        for x, y in self.WALL:
            self.assertNotEqual(self.column(m, (x - 256) // 8)[y % 512 // 8 * 2:][:2], b"\0\0")

    def test_the_day_befores_code_is_told(self):
        """without the hook the strips stand in the window as soon as the camera reaches them: 440-447 and 528-534"""
        g, m = self.lab[41], self.mem()
        m.wr(g["H4_COL"], 0xC9)
        wrong, _ = self.walk(self.way(1), m)
        self.assertEqual({x for _, x, _ in wrong}, set(range(440, 448)) | set(range(529, 535)))
        m = self.mem()                                                      # and one that asks for the column a dot late
        i = m.b.index(struct.pack("<BH", 0x11, 65536 - 440), g["M5_ED"])
        m.w(i + 1, 65536 - 439)
        self.assertNotEqual(self.walk(self.way(1), m)[0], [])


if __name__ == "__main__":
    unittest.main()
