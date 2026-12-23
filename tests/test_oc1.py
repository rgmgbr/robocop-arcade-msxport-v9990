"""Step oc1: what the building steps of round 8 (the code's map 6, OMNI's own building) take from the arcade and the program's bytes
alone prove (the rest needs MAME's runs: tools/v9k/oc1/). With a build tree (BUILD, else build/): arcade/maincpu.bin; skipped without it.

- the 82 records by type; the layer's blocks, front and back;
- the lasers' and the spikes' cycles and boxes; whom his fist and his bullets reach, and what rings;
- the boxes of the dome robots and of both big robots; a cell of the ENEMY bar;
- the port's numbers of this map against the arcade's: what differs is in KNOWN, and the step that mends one takes it out;
- both big robots' walk and shots (tools/boss6sim.py) against MAME's ticks.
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
import boss6sim  # noqa: E402
import spawnlist  # noqa: E402

PROG = Path(os.environ.get("BUILD") or ROOT / "build") / "arcade" / "maincpu.bin"
STAGE = 6
FRONT_MAPS, BACK_MAPS = 0x20000, 0x20054        # longs by stage: 16 x 16 block numbers, 0 none
SPAWNS = 0xFF40                                 # map 6's spawn list
HIT, TOUCH = 0xD334, 0xCCD0                     # longs by type - 1, then by frame: the boxes, a count less one first
PUNCH, SOUND, ARMOUR = 0x4CF6, 0x4C90, 0x4B74   # bytes by type: his fist reaches it; 2: his bullets ring on it; 1: weapon 3 alone hurts it
WEAPONS = 0x4B70                                # bytes by weapon: what a shot takes
SPIKE_TIMES, LASER_TIMES = 0x8E86, 0x8F98       # longs by variant: the steps' ticks
BAR, SPIKE, LASER, ROBOT, TURRET, BIG, ED, BIG5 = 0x11, 0x17, 0x18, 0x1C, 0x1F, 0x2A, 0x2C, 0x2D

# {what: (the port's, the arcade's)}: build/archive/oc1/rules.md 1.1, 1.4 to 1.8. The arcade's last two are the most that MAME showed at once.
# (oc4 has taken out the dome robot's box and number, the bombs', weapon 3's on a bar and the ring of a laser's lamp.)
KNOWN = {"points a cell of the ENEMY bar": (6, 3), "the big robots' size, %": (80, 100)}
FLAGS = {"J4B": 0, "J5B": 1, "J7B": 0, "J78": 1, "J8B": 1, "J5S": 0, "V9K": 1, "V9R8": 1}      # map 6's type bank in this edition: msx/far52.asm (tools/mkrom.py)


def long(prog, at):
    return struct.unpack_from(">I", prog, at)[0]


def blocks(prog, table):
    at = long(prog, table + 4 * (STAGE - 1))
    return {(i % 16, i // 16) for i in range(256) if prog[at + i]}


def boxes(prog, table, typ, frame=1):
    at = long(prog, long(prog, table + 4 * (typ - 1)) + 4 * (frame - 1))
    return [struct.unpack_from(">4h", prog, at + 2 + 8 * i) for i in range(struct.unpack_from(">h", prog, at)[0] + 1)]


def cycles(prog, table, steps):
    """{variant: a whole cycle's ticks}: each step stays one tick more than its number says."""
    return {v: sum(n + 1 for n in struct.unpack_from(f">{steps}h", prog, long(prog, table + 4 * v))) for v in (1, 2, 3)}


def plain(src):
    """A source of msx/ as map 6 has it, without comments: the parts under a switch of another map's type bank left out."""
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
    return "\n".join(out)


def part(src, at, to):
    return re.search(rf"\n{at}:(.*?)\n{to}:", src, re.S)[1]


def data(src, label):
    """The db and dw values that follow a label, up to the next label."""
    text = re.search(rf"\n{label}:(.*?)(?=\n\w+:|\Z)", src, re.S)[1]
    return [v.strip() for q in re.findall(r"\bd[bw]\s+([^\n]+)", text) for v in q.split(",")]


def port(src):
    rules, fighters, solids, boss, robots, ram = (plain(src[n]) for n in ("far6.asm", "fighters.inc", "solids.asm", "boss6.asm", "boss6l.asm", "ram.inc"))
    step = re.search(r"\n\s+ld a,(\d+)\s*\n\s+ld \(b_step\),a", boss)       # (else the pair's energy, 50, by three shifts: hud_enemy_init's)
    num = lambda name: int(re.search(rf"\n{name}:\s+equ\s+(\d+)", ram)[1])        # noqa: E731
    return {"a dome robot's box": tuple(int(v) for v in data(rules, data(rules, data(rules, "tr_1c")[4])[0])[1:5]),
            "points a cell of the ENEMY bar": int(step[1]) if step else 50 >> 3,
            "the big robots' size, %": sum(abs(int(v)) for v in data(robots, "b6_bhd")),
            "weapon 3 breaks a bar": int("\nw3bar:" in solids), "a bullet on a laser's lamp rings": int("01Dh" in part(fighters, "ff_laser", "ff_punch")),
            "his fist on a spike or a turret": int("call ff_punch" in part(fighters, "ftu_hit", "ff_laser")),
            "dome robots at a time": min(10, 1 + num("XS_N2") + num("XS_N7")),        # (the crowd's places: msx/ram.inc XS7_A and XS7_B; six more in XS_BB)
            "bombs at a time": num("DBM_N6")}


def arcade(prog):
    size = sum(abs(v) for f in (1, 2, 3) for b in boxes(prog, HIT, BIG, f) for v in b)
    return {"a dome robot's box": boxes(prog, HIT, ROBOT)[0], "points a cell of the ENEMY bar": boss6sim.SPAWN[ED][3] >> 3, "the big robots' size, %": size,
            "weapon 3 breaks a bar": int(prog[ARMOUR + BAR] and prog[WEAPONS + 3] >= 8), "a bullet on a laser's lamp rings": int(prog[SOUND + LASER] == 2),
            "his fist on a spike or a turret": prog[PUNCH + SPIKE] | prog[PUNCH + TURRET], "dome robots at a time": 10, "bombs at a time": 9}


def differences(ours, theirs):
    size = "the big robots' size, %"
    ours, theirs = {**ours, size: round(100 * ours[size] / theirs[size])}, {**theirs, size: 100}
    return {k: (ours[k], theirs[k]) for k in theirs if ours[k] != theirs[k]}


def fight(ticks, him=(523, 480), cam=(387, 256)):
    """Both robots from the tick that makes them, 0: {kind: {tick: x at a stride}}, {shot: its ticks}."""
    bots = {k: boss6sim.Robot(k, x, y, v, hp) for k, (x, y, v, hp) in boss6sim.SPAWN.items()}
    strides, shots = {k: {} for k in bots}, {"shot": [], "lob": [], "shell": []}
    for t in range(1, ticks + 1):
        for k, b in bots.items():
            was = b.x
            for kind, _ in b.tick(*him, cam):
                if kind in shots:
                    shots[kind].append(t)
            if b.x != was:
                strides[k][t] = b.x
    return strides, shots


# MAME, run n8q (out/boss_n8q.csv), he at (523, 480): where a stride brings each, to its turns; each kind of shot's first ticks
STRIDES = {BIG: {121: 719, 130: 703, 193: 591, 203: 607, 275: 735, 285: 719}, ED: {49: 303, 58: 319, 121: 431, 131: 415, 203: 287, 213: 303, 285: 431}}
SHOTS = {"shot": [152, 188, 316, 352], "lob": [207, 371], "shell": [80, 84, 88, 274, 278, 282, 404, 408, 412]}
FILES = {n: ROOT / "msx" / n for n in ("far6.asm", "fighters.inc", "solids.asm", "boss6.asm", "boss6l.asm", "ram.inc")}


@unittest.skipUnless(PROG.exists(), "no build/arcade/maincpu.bin (make images)")
class ArcadeRound8(unittest.TestCase):
    def setUp(self):
        self.prog = bytearray(PROG.read_bytes())

    def test_the_records(self):
        want = {0x01: 10, 0x0F: 1, BAR: 6, SPIKE: 6, LASER: 6, ROBOT: 16, 0x1D: 2, TURRET: 34, 0x2B: 1}
        rows = spawnlist.records(self.prog, SPAWNS)
        self.assertEqual((len(rows), dict(Counter(r["type"] for r in rows))), (82, want))
        self.prog[SPAWNS + 24 * 5] ^= 1                                 # another type in record 5
        self.assertNotEqual(dict(Counter(r["type"] for r in spawnlist.records(self.prog, SPAWNS))), want)

    def test_the_layers(self):
        front = {(x, y) for x in (1, 2) for y in range(1, 5)}           # 512 x 1,024 px at (256, 256)
        self.assertEqual(blocks(self.prog, FRONT_MAPS), front)
        self.prog[long(self.prog, FRONT_MAPS + 4 * (STAGE - 1)) + 16 * 5 + 1] = 1
        self.assertEqual(blocks(self.prog, FRONT_MAPS) - front, {(1, 5)})

    def test_the_lasers_and_the_spikes(self):
        self.assertEqual((cycles(self.prog, LASER_TIMES, 13), cycles(self.prog, SPIKE_TIMES, 10)), ({1: 85, 2: 115, 3: 55}, {1: 118, 2: 88, 3: 58}))
        self.assertEqual((boxes(self.prog, HIT, LASER), boxes(self.prog, TOUCH, LASER, 2)), ([(0, -104, 8, 8)], [(0, -48, 8, 48)]))
        self.prog[long(self.prog, LASER_TIMES + 4 * 3) + 1] += 1
        self.assertEqual(cycles(self.prog, LASER_TIMES, 13)[3], 56)

    def test_whom_he_hurts(self):
        row = lambda t: (self.prog[ARMOUR + t], self.prog[PUNCH + t], self.prog[SOUND + t])      # noqa: E731
        self.assertEqual({t: row(t) for t in (BAR, SPIKE, LASER, ROBOT, TURRET, BIG, ED)},
                         {BAR: (1, 1, 2), SPIKE: (1, 0, 0), LASER: (1, 0, 0), ROBOT: (0, 1, 0), TURRET: (0, 0, 0), BIG: (0, 1, 0), ED: (0, 1, 2)})
        self.assertEqual(list(self.prog[WEAPONS:WEAPONS + 4]), [1, 1, 4, 12])
        self.prog[SOUND + BIG] = 2
        self.assertEqual(row(BIG), (0, 1, 2))

    def test_the_robots_boxes(self):
        self.assertEqual({tuple(boxes(self.prog, table, ROBOT, f)) for table in (HIT, TOUCH) for f in range(1, 10)}, {((0, -16, 8, 16),)})
        for table in (HIT, TOUCH):                                      # both big ones have round 7's boss's
            self.assertEqual([[boxes(self.prog, table, t, f) for f in range(1, 9)] for t in (BIG, ED)], [[boxes(self.prog, table, BIG5, f) for f in range(1, 9)]] * 2)
        self.assertEqual([boxes(self.prog, HIT, BIG, f) for f in (1, 2, 3)], [[(3, -86 - d, 16, 12), (7, -74 - d, 20, 16)] for d in (0, 3, 6)])
        self.assertEqual(max(dy + half for f in range(1, 9) for _, dy, _, half in boxes(self.prog, HIT, ED, f)), -58)      # his fist's top is at - 57
        self.prog[long(self.prog, long(self.prog, HIT + 4 * (ROBOT - 1))) + 5] ^= 1
        self.assertNotEqual(boxes(self.prog, HIT, ROBOT), [(0, -16, 8, 16)])

    def test_the_port_against_the_arcade(self):
        src = {n: p.read_text() for n, p in FILES.items()}
        self.assertEqual(differences(port(src), arcade(self.prog)), KNOWN)
        self.prog[PUNCH + TURRET] = 1                                   # another arcade: one difference more
        self.assertEqual(set(differences(port(src), arcade(self.prog))) - set(KNOWN), {"his fist on a spike or a turret"})
        real = arcade(PROG.read_bytes())
        mended = {**src, "boss6.asm": src["boss6.asm"].replace("        ld (b_step),a", "        ld a,3\n        ld (b_step),a")}       # ... and a port mended
        self.assertEqual(set(KNOWN) - set(differences(port(mended), real)), {"points a cell of the ENEMY bar"})
        for f, old, new, told in (("ram.inc", r"(\nDBM_N6:\s+equ\s+)9", r"\g<1>4", "bombs at a time"), ("ram.inc", r"(\nXS_N[27]:\s+equ\s+)\d", r"\g<1>2", "dome robots at a time"),
                                  ("far6.asm", r"if J78(\s*\ntb_1c:)", r"if J7B\1", "a dome robot's box"), ("solids.asm", r"\nw3bar:", "\nw3bax:", "weapon 3 breaks a bar"),
                                  ("fighters.inc", r"(\nflb1:\s+)jr flb2", r"\1ld a,01Dh", "a bullet on a laser's lamp rings")):       # ... and one spoilt again
            text, n = re.subn(old, new, src[f])
            self.assertGreater(n, 0, old)
            try:
                got = set(differences(port({**src, f: text}), real)) - set(KNOWN)
            except (TypeError, ValueError):                             # (no such label in map 6's sources any more)
                got = {told}
            self.assertEqual(got, {told}, told)

    def test_the_big_robots(self):
        self.assertEqual(boss6sim.check_tables(bytes(self.prog)), [])
        strides, shots = fight(420)
        self.assertEqual({k: {t: strides[k].get(t) for t in v} for k, v in STRIDES.items()}, STRIDES)
        self.assertEqual({k: v[:len(SHOTS[k])] for k, v in shots.items()}, SHOTS)
        self.assertNotEqual(fight(420, him=(300, 480))[1], shots)
        self.prog[0xBE06] ^= 1                                          # $2C's gun moved
        self.assertEqual(boss6sim.check_tables(bytes(self.prog)), ["$BE06"])


if __name__ == "__main__":
    unittest.main()
