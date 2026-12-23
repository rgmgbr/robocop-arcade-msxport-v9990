"""Step om1: what the building steps of round 7 (the code's map 5, the OMNI headquarters) take from the arcade and the program's bytes
alone prove (the rest needs MAME's runs: tools/v9k/om1/). With a build tree (BUILD, else build/): arcade/maincpu.bin; skipped without it.

- the 84 records by type; the blocks of 256 x 256 px the front and the back have;
- the spikes' cycles; whom his fist reaches; the robots' and the boss's boxes;
- the port's records and boxes of this map against the arcade's: what differs is in KNOWN, and the step that mends one takes it out;
- the boss's walk (tools/boss5sim.py): where it turns, when it shoots.
Each check is also given a program with a byte changed, and must notice."""
import os
import re
import struct
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools")]
import spawnlist  # noqa: E402
from boss5sim import Boss  # noqa: E402

PROG = Path(os.environ.get("BUILD") or ROOT / "build") / "arcade" / "maincpu.bin"
STAGE = 5
FRONT_MAPS, BACK_MAPS = 0x20000, 0x20054        # longs by stage: 16 x 16 block numbers, 0 none
SPAWNS = 0xF748                                 # map 5's spawn list
HIT, TOUCH = 0xD334, 0xCCD0                     # longs by type - 1, then by frame: the boxes, a count less one first
PUNCH, OWN = 0x4CF6, 0x4D24                     # bytes by type: his fist reaches it, its own touch costs it 1
SPIKE_TIMES = 0x8E86                            # longs by variant: the ten steps' ticks
TROOPER, SPIKE, ROBOT, TURRET, BOSS = 0x08, 0x17, 0x1C, 0x1F, 0x2D
THUGS = (0, -30, 8, 30)

# {what: (the port's, the arcade's)}: build/archive/om1/rules.md 1.4 to 1.7. The MSX2 edition's numbers (om4 mended the troopers', the robots', the
# turrets' and the spikes')
KNOWN = {}                                                              # (the boss at 80 % of his size, mended by om5a)
FLAGS = {"J4B": 0, "J5B": 1, "J7B": 1, "J5S": 0}                         # map 5's type bank (msx/far48.asm; tools/mkrom.py)


def long(prog, at):
    return struct.unpack_from(">I", prog, at)[0]


def blocks(prog, table):
    at = long(prog, table + 4 * (STAGE - 1))
    return {(i % 16, i // 16) for i in range(256) if prog[at + i]}


def boxes(prog, table, typ, frame=1):
    at = long(prog, long(prog, table + 4 * (typ - 1)) + 4 * (frame - 1))
    return [struct.unpack_from(">4h", prog, at + 2 + 8 * i) for i in range(struct.unpack_from(">h", prog, at)[0] + 1)]


def cycles(prog):
    """{variant: the ticks of a spike's whole cycle}: each step stays one tick more than its number says."""
    out = {}
    for v in (1, 2, 3):
        at = long(prog, SPIKE_TIMES + 4 * v)
        out[v] = sum(n + 1 for n in struct.unpack_from(">10h", prog, at))
    return out


def plain(src):
    """msx/far6.asm as map 5 has it, without comments: the parts of other maps (if J4B, if J5S, if J7B == 0) left out."""
    out, on = [], []
    for ln in src.split("\n"):
        ln = ln.split(";")[0].rstrip()
        word = " ".join(ln.split())
        if word.startswith("if "):
            names = set(re.findall(r"[A-Za-z_]\w*", word[3:]))          # (None: another condition, both its sides)
            on.append(bool(eval(word[3:], {"__builtins__": {}}, FLAGS)) if names and names <= set(FLAGS) else None)
        elif word == "else" and on:
            on[-1] = None if on[-1] is None else not on[-1]
        elif word == "endif" and on:
            on.pop()
        elif False not in on:
            out.append(ln)
    return "\n".join(out)                                               # (a label stands on its own line there)


def data(src, label):
    """The db and dw values that follow a label, up to the next label."""
    text = re.search(rf"\n{label}:(.*?)(?=\n\w+:|\Z)", src, re.S)[1]
    return [v.strip() for q in re.findall(r"\bd[bw]\s+([^\n]+)", text) for v in q.split(",")]


def port(rules, fighters, boss):
    rules, boss = plain(rules), plain(boss)
    trooper, robot = data(rules, "tr_08"), data(rules, "tr_1c")
    first = data(rules, data(rules, robot[4])[0])
    fist = lambda at, to: int(bool(re.search(r"\n\s+call ff_punch\b", re.search(rf"\n{at}:(.*?)\n{to}:", fighters, re.S)[1])))    # noqa: E731
    size = [abs(int(v)) for v in data(boss, "b5_bhd")]
    return {"his fist on a trooper": int("TF_NOPUNCH" not in trooper[1]), "what a touch takes from a trooper": int(trooper[8]),
            "a robot's box": tuple(int(v) for v in first[1:5]), "his fist on a turret": fist("ftu_hit", "ff_spike"),
            "his fist on a spike": fist("ff_spike", "ff_laser"), "the boss's size, %": size}


def arcade(prog):
    size = [abs(v) for f in (1, 2, 3) for b in boxes(prog, HIT, BOSS, f) for v in b]
    return {"his fist on a trooper": prog[PUNCH + TROOPER], "what a touch takes from a trooper": prog[OWN + TROOPER],
            "a robot's box": boxes(prog, HIT, ROBOT)[0], "his fist on a turret": prog[PUNCH + TURRET], "his fist on a spike": prog[PUNCH + SPIKE],
            "the boss's size, %": size}


def differences(ours, theirs):
    ours = {**ours, "the boss's size, %": round(100 * sum(ours["the boss's size, %"]) / sum(theirs["the boss's size, %"]))}
    theirs = {**theirs, "the boss's size, %": 100}
    return {k: (ours[k], theirs[k]) for k in theirs if ours[k] != theirs[k]}


def walk(ticks, x=1856, him=1600):
    """The boss's first ticks, the tick that makes it 0: {tick: x} at each stride, the ticks of the cannon and of the lob."""
    b, strides, shots = Boss(x), {}, {"shot": [], "lob": []}
    for t in range(1, ticks + 1):
        was = b.x
        for kind, _ in b.tick(him, (1536, 256)):
            if kind in shots:
                shots[kind].append(t)
        if b.x != was:
            strides[t] = b.x
    return strides, shots["shot"], shots["lob"]


# MAME, run n7q (out/boss_n7q.csv): where a stride brings it, to the left end and back, twice
STRIDES = {65: 1840, 70: 1824, 130: 1632, 136: 1648, 141: 1664, 201: 1856, 207: 1840, 272: 1632, 278: 1648}


@unittest.skipUnless(PROG.exists(), "no build/arcade/maincpu.bin (make images)")
class ArcadeRound7(unittest.TestCase):
    def setUp(self):
        self.prog = bytearray(PROG.read_bytes())

    def test_the_records(self):
        want = {0x01: 5, 0x02: 18, 0x08: 26, 0x0A: 2, 0x0F: 1, 0x17: 3, 0x19: 1, 0x1B: 3, 0x1C: 2, 0x1D: 7, 0x1F: 10, 0x2B: 6}
        rows = spawnlist.records(self.prog, SPAWNS)
        self.assertEqual((len(rows), dict(Counter(r["type"] for r in rows))), (84, want))
        self.prog[SPAWNS + 24 * 5] ^= 1                                 # another type in record 5
        self.assertNotEqual(dict(Counter(r["type"] for r in spawnlist.records(self.prog, SPAWNS))), want)

    def test_the_layers(self):
        front, back = {(x, 1) for x in range(1, 7)}, {(x, 1) for x in range(1, 5)}
        self.assertEqual((blocks(self.prog, FRONT_MAPS), blocks(self.prog, BACK_MAPS)), (front, back))
        self.prog[long(self.prog, BACK_MAPS + 4 * (STAGE - 1)) + 16 + 5] = 1        # a back under the boss's place
        self.assertEqual(blocks(self.prog, BACK_MAPS) - back, {(5, 1)})

    def test_the_spikes(self):
        self.assertEqual(cycles(self.prog), {1: 118, 2: 88, 3: 58})
        self.assertEqual([boxes(self.prog, table, SPIKE, f) for table in (HIT, TOUCH) for f in range(1, 6)],
                         [[(0, -8 * f, 8, 8 * f)] for f in range(1, 6)] * 2)
        self.prog[long(self.prog, SPIKE_TIMES + 4 * 3) + 1] += 1
        self.assertEqual(cycles(self.prog)[3], 59)

    def test_the_robots_are_32_px_tall(self):
        self.assertEqual({tuple(boxes(self.prog, table, ROBOT, f)) for table in (HIT, TOUCH) for f in range(1, 10)}, {((0, -16, 8, 16),)})
        self.assertEqual(boxes(self.prog, HIT, ROBOT - 1), [THUGS])     # ($1B's entry, one place before: what was taken for theirs)

    def test_the_bosss_boxes(self):
        self.assertEqual([boxes(self.prog, HIT, BOSS, f) for f in (1, 2, 3)],
                         [[(3, -86 - d, 16, 12), (7, -74 - d, 20, 16)] for d in (0, 3, 6)])
        self.assertEqual([len(boxes(self.prog, TOUCH, BOSS, f)) for f in range(1, 9)], [3, 3, 4, 4] * 2)

    def test_the_port_against_the_arcade(self):
        src = [(ROOT / "msx" / n).read_text() for n in ("far6.asm", "fighters.inc", "boss5.asm")]
        self.assertEqual(differences(port(*src), arcade(self.prog)), KNOWN)
        self.prog[OWN + TROOPER] = 99                                   # the MSX2 edition's loss and its fist on a turret: two differences more
        self.prog[PUNCH + TURRET] = 1
        self.assertEqual(set(differences(port(*src), arcade(self.prog))) - set(KNOWN), {"what a touch takes from a trooper", "his fist on a turret"})
        old = src[0].replace("dw tb_1c, 0 ", "dw tb_0f, 0 ")             # ... and the thugs' box on a robot
        self.assertNotEqual(old, src[0])
        self.assertIn("a robot's box", differences(port(old, *src[1:]), arcade(self.prog)))

    def test_the_bosss_walk(self):
        strides, cannon, lob = walk(500)
        self.assertEqual({t: strides.get(t) for t in STRIDES}, STRIDES)
        self.assertEqual({t + 142: x for t, x in strides.items() if 65 <= t < 207}, {t: x for t, x in strides.items() if 207 <= t < 349})
        self.assertEqual((cannon[:6], lob[:4]), ([80, 100, 120, 222, 242, 262], [141, 161, 283, 303]))
        self.assertNotEqual(walk(500, x=1840)[0], strides)


if __name__ == "__main__":
    unittest.main()
