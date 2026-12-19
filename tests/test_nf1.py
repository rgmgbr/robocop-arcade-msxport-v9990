"""Step nf1: what the building steps of round 5 (the code's map 3, the narcotics factory) take from the arcade and the program's
bytes alone prove, and the crane's rules held to MAME's ticks (the rest needs MAME's runs: tools/v9k/nf1/). With a build tree
(BUILD, else build/): arcade/maincpu.bin; skipped without it.

- the walls: the blocks of 256 x 256 px that hold any, and the back's map, which holds none (docs/V9990_ROUND5_PLAN.md 3.2);
- the doorways: the thugs $01 who come out of one, and how long each stays undrawn;
- the crane: msx/crane.asm's energy, losses and boxes against the arcade's. What would differ on purpose would be in KNOWN;
- the crane's key ticks (tools/v9k/nf1/cranerules.py), as MAME's run n5q showed them.
Each check is also given a program with a byte changed, and must notice."""
import os
import re
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/v9k/nf1")]
import spawnlist  # noqa: E402
from cranerules import Crane  # noqa: E402

PROG = Path(os.environ.get("BUILD") or ROOT / "build") / "arcade" / "maincpu.bin"
FRONT_MAPS, BACK_MAPS = 0x20000, 0x20054        # longs by stage: 16 x 16 block numbers, 0 none
SPAWNS = 0xE650                                 # map 3's spawn list
HIT, TOUCH = 0xD334, 0xCCD0                     # longs by type - 1, then by frame: the boxes, a count less one first
LOSS, KNOCK = 0x599C, 0x596E                    # bytes by type: what a touch costs him, how far it throws him
BOSS = 0xA518                                   # boss3_spawn: the cab, the ball, the operator
BALL, CAB = 0x14, 0x16

# {what: (the port's, the arcade's)}: build/archive/nf1/rules.md 1.5. None since step nf6 (it was the cab's energy, 15 for 30, the cab's touch, 1
# for 4, and the ball's box, 13 x 15 for 16 x 16: the MSX2 edition's)
KNOWN = {}


def long(prog, at):
    return struct.unpack_from(">I", prog, at)[0]


def blocks(prog, table, stage=3):
    at = long(prog, table + 4 * (stage - 1))
    return {(i % 16, i // 16) for i in range(256) if prog[at + i]}


def doorways(prog):
    """{record: the ticks it stays undrawn}: the thugs made with the action $FF."""
    return {i: max(1, r["rest"][5]) for i, r in enumerate(spawnlist.records(prog, SPAWNS)) if r["type"] == 1 and r["rest"][6] == 0xFF}


def boxes(prog, table, typ, frame=1):
    at = long(prog, long(prog, table + 4 * (typ - 1)) + 4 * (frame - 1))
    return [struct.unpack_from(">4h", prog, at + 2 + 8 * i) for i in range(struct.unpack_from(">h", prog, at)[0] + 1)]


def arcade_crane(prog):
    return {"the cab's energy": prog[BOSS + 11], "the cab's touch": prog[LOSS + CAB], "the ball's touch": prog[LOSS + BALL],
            "the cab's throw": prog[KNOCK + CAB], "the ball's throw": prog[KNOCK + BALL],
            "the window": boxes(prog, HIT, CAB)[0], "the cab's touch boxes": boxes(prog, TOUCH, CAB), "the ball's box": boxes(prog, TOUCH, BALL)[0]}


def v9k(src):
    """A source's lines as this edition assembles them, without their comments: the other side of its "if V9K"s left out."""
    out, on = [], []
    for ln in src.split("\n"):
        ln = ln.split(";")[0].rstrip()
        word = " ".join(ln.split())
        if word.startswith("if "):
            on.append({"if V9K": True, "if V9K == 0": False}.get(word))         # (None: another condition, both its sides)
        elif word == "else":
            on[-1] = None if on[-1] is None else not on[-1]
        elif word == "endif":
            on.pop()
        elif False not in on:
            out.append(ln)
    return "\n".join(out)


def port_crane(src):
    src = v9k(src)
    num = lambda pat, text: [tuple(map(int, m)) if isinstance(m, tuple) else int(m) for m in re.findall(pat, text)]     # noqa: E731
    part = lambda at, to: re.search(rf"\n{at}:(.*?)\n{to}:", src, re.S)[1]    # noqa: E731
    box = r"ld hl,(-?\d+)\s+ld de,(-?\d+)\s+ld bc,(\d+)\*256\+(\d+)\s+(?:call|jp) cn_box"
    cab, ball, knock = part("cn_hits", "cn_damage"), part("cf_ball", "cf_op"), part("cn_knock", "cs_one")
    loss, throw = num(r"ld a,(\d+)\*DAMAGE_X\s+call robo_loss", knock)[0], num(r"ld a,(\d+)\s+ld \(r_knock\),a", knock)[0]
    asks = lambda text: bool(re.search(r"(?:call|jp) cn_knock\b", text))       # noqa: E731
    return {"the cab's energy": num(r"\nCN_HP:\s+equ (\d+)", src)[0], "the cab's touch": loss if asks(cab) else None,
            "the ball's touch": loss if asks(ball) else None, "the cab's throw": throw, "the ball's throw": throw,
            "the window": num(box, part("cn_win", "cn_free"))[0], "the cab's touch boxes": num(box, cab),
            "the ball's box": (0, 0) + num(r"ld bc,(\d+)\*256\+(\d+)", part("bl_box", "cr_end"))[0]}


def differences(port, arcade):
    return {k: (port[k], arcade[k]) for k in arcade if port[k] != arcade[k]}


def fight(prog, ticks, late=()):
    """The fight's first ticks: {tick: the cab's x} where it turns, the ticks of $1B and of $1C, {tick: the ball's place}. late: the ticks
    before which the arcade lost a pass: its count goes on, and the chain goes by it."""
    c, turns, snd, ball = Crane(prog), {}, {"$1B": [], "$1C": []}, {}
    for t in range(1, ticks + 1):
        v = c.vx
        c.tick(lag=t in late)
        if c.vx != v:
            turns[t] = c.x >> 8
        for s in c.snd:
            snd[s].append(t)
        ball[t] = c.bx, c.by
    return turns, snd["$1B"], snd["$1C"], ball


# MAME, run n5q (tick 0 = the tick that makes the crane): nfcrane.py --table
TURNS = {91: 1632, **{t: (1768, 1632)[i & 1] for i, t in enumerate(range(147, 1438, 70))}}
CHAIN_OUT = [266, 336, 408, 548, 618, 688, 830, 900, 970, 1112, 1182, 1252, 1392]
CHAIN_OUT_LATE = [265, 335, 409, 547, 617]      # run n5z, 660 ticks: a pass lost right after the crane's coming
LOWEST = [1, 33, 65, 97, 129, 161, 193, 228, 263, 298, 333, 369, 406, 441, 476, 511, 545, 580, 615, 650, 685, 721, 758, 793, 828, 863, 897,
          932, 967, 1002, 1037, 1073, 1110, 1145, 1180, 1215, 1249, 1284, 1319, 1354, 1389, 1425]
PLACES = {17: (1738, 408), 48: (1743, 403), 81: (1578, 408), 210: (1560, 403), 280: (1649, 443), 350: (1531, 441), 416: (1650, 448),
          493: (1551, 401), 632: (1529, 443), 739: (1723, 396), 1162: (1710, 401)}


@unittest.skipUnless(PROG.exists(), "no build/arcade/maincpu.bin (make images)")
class ArcadeRound5(unittest.TestCase):
    def setUp(self):
        self.prog = bytearray(PROG.read_bytes())

    def test_the_walls(self):
        walls = {(4, 1), (5, 1), (6, 1), (1, 2), (2, 2), (3, 2), (4, 2), (1, 3), (2, 3)}
        self.assertEqual(blocks(self.prog, FRONT_MAPS), walls)
        self.assertEqual(blocks(self.prog, BACK_MAPS), set())
        self.assertEqual(len(blocks(self.prog, BACK_MAPS, 1)), 3)      # (map 1's back has three: the table is the back's)
        self.prog[long(self.prog, FRONT_MAPS + 8) + 16 + 3] = 1         # a block over the left side, where the windows meet
        self.assertEqual(blocks(self.prog, FRONT_MAPS) - walls, {(3, 1)})

    def test_the_doorways(self):
        want = {10: 1, 11: 32, 12: 64, 13: 1, 14: 32, 21: 1, 22: 32, 23: 64, 24: 96, 25: 64, 26: 96, 38: 1, 39: 32, 46: 1, 47: 32, 48: 1, 49: 32,
                62: 1, 63: 32, 75: 1, 76: 32, 91: 1, 97: 1, 98: 32}
        self.assertEqual(len(spawnlist.records(self.prog, SPAWNS)), 117)
        self.assertEqual(doorways(self.prog), want)
        self.prog[SPAWNS + 24 * 5 + 16] = 0xFF                          # one of the four gunmen over the street
        self.assertEqual(set(doorways(self.prog)) - set(want), {5})

    def test_the_crane_of_the_port(self):
        src = (ROOT / "msx/crane.asm").read_text()
        port = port_crane(src)
        self.assertEqual(differences(port, arcade_crane(self.prog)), KNOWN)
        for was, now, what in (("CN_HP:     equ 30", "CN_HP:     equ 15", {"the cab's energy": (15, 30)}),
                               ("ld a,4*DAMAGE_X", "ld a,1*DAMAGE_X", {"the cab's touch": (1, 4), "the ball's touch": (1, 4)}),
                               ("ld bc,16*256+16", "ld bc,13*256+15", {"the ball's box": ((0, 0, 13, 15), (0, 0, 16, 16))})):
            self.assertIn(was, v9k(src))
            self.assertEqual(differences(port_crane(src.replace(was, now)), arcade_crane(self.prog)), what)
        self.prog[KNOCK + BALL] = 48
        self.assertEqual(differences(port, arcade_crane(self.prog))["the ball's throw"], (32, 48))

    def test_the_cranes_ticks(self):
        turns, out, lowest, ball = fight(self.prog, 1437)
        self.assertEqual((turns, out, lowest), (TURNS, CHAIN_OUT, LOWEST))
        self.assertEqual({t: ball[t] for t in PLACES}, PLACES)
        self.assertEqual(fight(self.prog, 660, late={1})[1], CHAIN_OUT_LATE)
        self.prog[0xA496 + 2 * 45 + 1] ^= 4                             # a word of the pendulum's table
        self.assertNotEqual(fight(self.prog, 1437)[3], ball)

    def test_the_chain(self):
        c, n = Crane(self.prog), set()
        for _ in range(600):
            c.tick()
            n.add((c.r, len(c.links())))
            self.assertEqual(c.links()[0], (c.px, c.py))
        self.assertEqual(n, {(r, r // 8 - 1) for r in range(88, 137, 8)})
        self.prog[0xA496 + 2 * 45 + 1] ^= 4                             # a word of the pendulum's table: other places
        d, moved = Crane(self.prog), False
        e = Crane(PROG.read_bytes())
        for _ in range(600):
            d.tick()
            e.tick()
            moved = moved or d.links() != e.links()
        self.assertTrue(moved)


if __name__ == "__main__":
    unittest.main()
