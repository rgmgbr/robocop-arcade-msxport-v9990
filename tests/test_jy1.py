"""Step jy1: facts of the arcade's map 4 that its building steps rely on and that the program's data alone proves (the rest
needs MAME's runs: tools/v9k/jy1/). With a build tree (BUILD, else build/): arcade/maincpu.bin; skipped without it.

- the conveyor: its ground cells $8C, and the steps RoboCop takes on the belts' cells ($18374 by a cell's low nibble);
- the sniper's fireball has no cell that weapon 3's shot has not, so one set of cells serves both;
- by type: what his punch reaches ($4CF6: not a press, not a magnet) and what its own touch costs an enemy ($4D24).
Each check is also given a program with one byte changed, and must notice."""
import os
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import ground  # noqa: E402

PROG = Path(os.environ.get("BUILD") or ROOT / "build") / "arcade" / "maincpu.bin"
RIGHT, LEFT = 0x8C, 0x8D
STEPS = 0x18374
FIREBALL = 0x3897A                              # longs: across twice, the slopes, down; each six frames
WEAPON3 = 0x1590E                               # longs by direction 0-15; each six frames
PUNCH_OK, OWN_LOSS = 0x4CF6, 0x4D24             # bytes by type
TROOPER, SLAB, PRESS, MAGNET, VEHICLE = 0x08, 0x12, 0x1A, 0x21, 0x22


def belts(prog, stage):
    """{(cell, y): (first x, last x)} of a stage's belts."""
    bx, by, cols, rows = ground.front_box(prog, stage)
    out = {}
    for y in range(256 * by, 256 * (by + rows), 16):
        for x in range(256 * bx, 256 * (bx + cols), 16):
            v = ground.probe(prog, stage, x, y)
            if v in (RIGHT, LEFT):
                a, b = out.get((v, y), (x, x))
                out[v, y] = (min(a, x), max(b, x + 15))
    return out


def long(prog, at):
    return struct.unpack_from(">I", prog, at)[0]


def fireball_cells(prog):
    cells = set()
    for d in range(6):
        for f in range(6):
            at = long(prog, long(prog, FIREBALL + 4 * d) + 4 * f)
            for i in range(struct.unpack_from(">H", prog, at)[0]):
                tall, _, code = struct.unpack_from(">BbH", prog, at + 2 + 6 * i)
                cells |= {code, code + 1} if tall & 8 else {code}
    return cells


def weapon3_cells(prog):
    cells = set()
    for d in range(16):
        for f in range(6):
            at = long(prog, long(prog, WEAPON3 + 4 * d) + 4 * f)
            for i in range(9):
                w0, _, _, _, code = struct.unpack_from(">HhhHH", prog, at + 12 * i)
                if w0 == 0xFFFF:
                    break
                cells.add(code)
    return cells


@unittest.skipUnless(PROG.exists(), "no build/arcade/maincpu.bin (make images)")
class ArcadeFacts(unittest.TestCase):
    def setUp(self):
        self.prog = bytearray(PROG.read_bytes())

    def test_the_conveyor(self):
        self.assertEqual(belts(self.prog, 4), {(RIGHT, 704): (512, 735)})
        # the cell at x 512 taken away
        block = self.prog[long(self.prog, 0x2008C + 12) + (704 >> 8) * 16 + (512 >> 8)]
        self.prog[long(self.prog, 0x2001C + 12) + 256 * (block - 1) + (704 & 0xF0)] = 0x81
        self.assertEqual(belts(self.prog, 4), {(RIGHT, 704): (528, 735)})

    def test_the_other_maps(self):
        self.assertEqual({s: b for s in range(1, 8) if s != 4 and (b := belts(self.prog, s))}, {5: {(RIGHT, 416): (1056, 1439)}})

    def test_his_steps_on_the_belts(self):
        steps = struct.unpack_from("14b", self.prog, STEPS)
        self.assertEqual({i | 0x80: v for i, v in enumerate(steps) if v}, {RIGHT: 1, LEFT: -1})

    def test_the_fireball_is_made_of_weapon_3s_cells(self):
        self.assertEqual(fireball_cells(self.prog) - weapon3_cells(self.prog), set())
        # one cell of its first frame across made another
        at = long(self.prog, long(self.prog, FIREBALL))
        struct.pack_into(">H", self.prog, at + 4, 0x0001)
        self.assertEqual(fireball_cells(self.prog) - weapon3_cells(self.prog), {1})

    def test_his_punch_and_their_touch(self):
        reach = lambda: {t for t in (TROOPER, SLAB, PRESS, MAGNET) if self.prog[PUNCH_OK + t]}  # noqa: E731
        self.assertEqual(reach(), {TROOPER, SLAB})
        self.assertEqual({t: self.prog[OWN_LOSS + t] for t in (TROOPER, SLAB, PRESS, MAGNET, VEHICLE)},
                         {TROOPER: 1, SLAB: 0, PRESS: 0, MAGNET: 0, VEHICLE: 1})
        self.prog[PUNCH_OK + PRESS] = 1
        self.assertEqual(reach(), {TROOPER, SLAB, PRESS})


if __name__ == "__main__":
    unittest.main()
