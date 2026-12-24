"""Step ot1: what the building steps of round 9 (the code's map 7, the OMNI tower) take from the arcade and the program's bytes alone prove
(the rest needs MAME's runs: tools/v9k/ot1/). With a build tree (BUILD, else build/): arcade/maincpu.bin; skipped without it.

- the 75 records by type, the thugs of the doors, the two men's trigger; the layer's blocks; the solids' list; the ground's blocks beside
  the shaft, which are not round 8's; the beams' and the spike's cycles; no weapon carried from one round into the next;
- whom his shots and his fist reach; the boxes of ED-209 $25, the kidnapper $27 and the president $28; the kidnapper's muzzle;
- the port's numbers of this map against the arcade's: what differs is in KNOWN, and the step that mends one takes it out;
- the port's model of ED-209 (tools/ed25sim.py) against MAME's ticks (run n9q).
Each check is also given a program or a source with something changed, and must notice."""
import re
import struct
import sys
import unittest
from collections import Counter
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(Path(__file__).resolve().parent)]
import ed25sim  # noqa: E402
import spawnlist  # noqa: E402
import test_oc1 as oc1  # noqa: E402  (round 8's readers of the program and of msx/)

PROG, HIT, TOUCH = oc1.PROG, oc1.HIT, oc1.TOUCH
SPAWNS, SOLIDS, GROUND, MUZZLES = 0x10708, 0x1B01A, 0x2008C, 0x6BB6
THUG, BAR, SPIKE, BEAM, ROBOT, THROWER, TURRET, POD, MISSILE, KIDNAPPER, PRESIDENT = 0x01, 0x11, 0x17, 0x18, 0x1C, 0x1D, 0x1F, 0x25, 0x26, 0x27, 0x28
FLAGS = oc1.FLAGS                                                           # the type bank of map 7 too, since ot4: msx/far52.asm

# {what: (the port's, the arcade's)}: build/archive/ot1/rules.md 1.1, 1.2, 1.4, 1.6 to 1.8, 2 and 3. The dome robots' number: the most that MAME showed at once.
# ED-209's, the missiles' and the kidnapper's are the MSX2 edition's files': this edition's are msx/v9k/v9ed9.asm (ot5), held against MAME by tools/v9k/ot5/fight9.py
KNOWN = {"dome robots at a time": (1, 8), "ED-209's guns and boxes, %": (80, 100),
         "his hits on ED-209 send $1D": (1, 0), "the clock stops at ED-209's end": (1, 0), "the missile's sound $21 is in the ROM": (0, 1), "the kidnapper's muzzle": ([(30, -47)] * 3 + [(46, -42)], [(36, -46)] * 2 + [(36, -47), (50, -46)]),
         "his fist kills the kidnapper": (0, 1), "the kidnapper's ticks of dying": (24, 29)}


def muzzle(prog, typ, kind=1):
    """obj_muzzle's records ($6B4A) of a type's first four frames: dx to the side he faces, dy, the shot's speed"""
    at = oc1.long(prog, oc1.long(prog, MUZZLES + 4 * (kind - 1)) + 4 * (typ - 1))
    return [struct.unpack_from(">2bB", prog, at + 4 * f) for f in range(4)]


def ground(prog, stage):
    """{y of a row's top: the ground's blocks at x 0, 256, 512, 768, 1024}, 0 none"""
    at = oc1.long(prog, GROUND + 4 * (stage - 1))
    rows = {256 * r: list(prog[at + 16 * r:at + 16 * r + 5]) for r in range(16)}
    return {y: r for y, r in rows.items() if any(r)}


def solids(prog, n=6):
    at = oc1.long(prog, SOLIDS + 4 * 6)
    return [struct.unpack_from(">HHBB", prog, at + 6 * i) for i in range(n)]


def nums(values):
    return [int(v) for v in values]


def port(src):
    with mock.patch.dict(oc1.FLAGS, FLAGS):
        types, ed, kid, end = (oc1.plain(src[n]) for n in ("far6.asm", "ed25.asm", "kid27.asm", "kid27e.asm"))
    box = nums(oc1.data(types, oc1.data(types, oc1.data(types, "tr_1c")[4])[0])[1:5])
    guns = [abs(v) for lb in ("e5_gun_at", "e5_muzzle", "e5_tubes", "e5_bhd") for v in nums(oc1.data(ed, lb))]
    dx, dy = (nums(re.findall(rf"\n\s+ld {r},(-\d+)", oc1.part(kid, "k7_fire", "k7f0"))) for r in "cb")
    shell = re.search(r"\nj7_sp:.*?\n\s+if J8B.*?\n\s+ld a,\(ix\+7\)\n\s+cp (\d+).*?\n\s+cp 7\n\s+ret nz\n\s+ld a,\(ix\+6\)\n\s+cp (\d+)-256\n", "\n".join(ln.split(";")[0].rstrip() for ln in src["v9gate5.asm"].split("\n")), re.S)
    cut = {int(v, 16) for v in re.findall(r"^CMD = (0x[0-9A-Fa-f]+)", src["samples"], re.M)} | {int(v, 16) for v in re.findall(r"0x[0-9A-Fa-f]{2}", re.search(r"STAGE_CMDS = \{(.*?)\}", src["samples"], re.S)[1])}
    door = oc1.data(types, "o1_maps")[6]
    return {"thugs come out of its doors": int(FLAGS.get(door, door)), "dome robots at a time": int(re.search(r'environ\.get\("RB_CAP", "(\d+)"\)', src["mkrom.py"])[1]),
            "a dome robot's box": tuple(box), "ED-209's guns and boxes, %": sum(guns), "his hits on ED-209 send $1D": int("01Dh" in oc1.part(ed, "e5_hits", "e5_touch")),
            "the clock stops at ED-209's end": int("ld (t_run),a" in oc1.part(ed, "e5_fight", "e5f_die")), "the missile's sound $21 is in the ROM": int(0x21 in cut),
            "the kidnapper's muzzle": [(-dx[0], dy[0])] * 3 + [(-dx[1], dy[1])], "his fist kills the kidnapper": int("fist_box" in oc1.part(end, "x_k7h", "xk7_box")),
            "the kidnapper's ticks of dying": 1 + int(re.search(r"ld a,(\d+)\n\s+ld \(k7_n\),a", oc1.part(end, "x_k7h", "xk7_box"))[1]), "the lowest y of a turret's shell": 380 if int(shell[2]) > 387 else 256 * int(shell[1])}      # (map 7's own line: shells at 380 to 387 are the top row's turrets')


def arcade(prog):
    size = sum(abs(v) for t in (ed25sim.GUN_AT, ed25sim.MUZZLE, ed25sim.TUBES) for q in t for v in q) + sum(abs(v) for f in (1, 2, 3) for b in oc1.boxes(prog, HIT, POD, f) for v in b)
    return {"thugs come out of its doors": int(any(door(r) for r in spawnlist.records(prog, SPAWNS))), "dome robots at a time": 8, "a dome robot's box": oc1.boxes(prog, HIT, ROBOT)[0], "ED-209's guns and boxes, %": size,
            "his hits on ED-209 send $1D": int(prog[oc1.SOUND + POD] == 2), "the clock stops at ED-209's end": 0, "the missile's sound $21 is in the ROM": 1,
            "the kidnapper's muzzle": [m[:2] for m in muzzle(prog, KIDNAPPER)], "his fist kills the kidnapper": prog[oc1.PUNCH + KIDNAPPER], "the kidnapper's ticks of dying": 29, "the lowest y of a turret's shell": 380}


def differences(ours, theirs):
    size = "ED-209's guns and boxes, %"
    ours, theirs = {**ours, size: round(100 * ours[size] / theirs[size])}, {**theirs, size: 100}
    return {k: (ours[k], theirs[k]) for k in theirs if ours[k] != theirs[k]}


def door(r):
    """A thug who comes out of a door: his record's first action is FFh"""
    return r["type"] == THUG and r["rest"][6] == 0xFF


# MAME, run n9q from the tick that makes ED-209, 0: RoboCop's x by tick (he walks 2 px a tick between two stands), the three hits of 1 he lands
HIM = [(0, 651), (137, 648), (153, 618), (179, 616), (195, 586), (481, 584), (497, 554)]
HITS = (136, 178, 480)
TURNS = {180: 624, 318: 832, 480: 624, 618: 832, 780: 624, 918: 832}                          # its walk's ends: 208 px
SHOTS = {"shell": [63, 67, 71, 111, 115, 119, 159, 163, 167], "lob": [128, 172, 207, 251, 428, 472, 507, 772, 807], "m26": [295, 339, 384, 551, 595, 639, 684, 728, 851]}


def fight(ticks, him=HIM):
    """({tick: its x where its walk turns}, {what it fires: the ticks}) of the port's model"""
    b, xs, shots = ed25sim.Boss(), [], {k: [] for k in SHOTS}
    for t in range(ticks):
        i = max(i for i, (at, _) in enumerate(him) if at <= t)
        (t0, x0), (t1, x1) = him[i], him[min(i + 1, len(him) - 1)]
        x = x0 + (x1 - x0) * (t - t0) // (t1 - t0) if 0 < t1 - t0 < 20 else x0
        if t in HITS:
            b.hit(1)
        for k, _ in b.tick(x, 480, (515, 256)):
            if k in shots:
                shots[k].append(t)
        if not xs or b.x != xs[-1][1]:
            xs.append((t, b.x))
    return {t: x for (_, a), (t, x), (_, c) in zip(xs, xs[1:], xs[2:]) if (x - a) * (c - x) < 0}, shots


def sources():
    files = {n: (ROOT / "msx" / n).read_text() for n in ("far6.asm", "ed25.asm", "kid27.asm", "kid27e.asm")}
    files["v9gate5.asm"] = (ROOT / "msx/v9k/v9gate5.asm").read_text()
    files["mkrom.py"] = (ROOT / "tools/mkrom.py").read_text()
    files["samples"] = "\n".join(p.read_text() for p in [ROOT / "tools/msxsfx.py", *sorted((ROOT / "tools/v9k").glob("*/mkr*sfx.py"))])
    return files


@unittest.skipUnless(PROG.exists(), "no build/arcade/maincpu.bin (make images)")
class ArcadeRound9(unittest.TestCase):
    def setUp(self):
        self.prog = bytearray(PROG.read_bytes())

    def test_the_records(self):
        want = {THUG: 12, BAR: 1, SPIKE: 1, BEAM: 9, ROBOT: 11, THROWER: 4, TURRET: 35, KIDNAPPER: 1, PRESIDENT: 1}
        rows = spawnlist.records(self.prog, SPAWNS)
        self.assertEqual((len(rows), dict(Counter(r["type"] for r in rows))), (75, want))
        self.assertEqual({i: r["spawn"] for i, r in enumerate(rows) if door(r)}, {**dict.fromkeys((8, 9), (407, 1759)), **dict.fromkeys((16, 17, 18, 23, 24), (359, 1391))})
        self.assertEqual([(r["trigger"], r["spawn"]) for r in rows[73:]], [((720, 479), (736, 479))] * 2)     # both men: when the camera is at 464
        self.assertEqual(len({r["spawn"][1] for r in rows if r["type"] in (THUG, THROWER, ROBOT)}), 9)         # floors with people or robots
        self.prog[SPAWNS + 24 * 8 + 16] = 0                             # record 8 walks in like the others
        self.assertEqual(sum(door(r) for r in spawnlist.records(self.prog, SPAWNS)), 6)

    def test_the_layers(self):
        front = {(1, y) for y in range(1, 7)} | {(2, 1), (3, 1)}        # the shaft at x 256-511, y 256-1791; the top row to x 1023
        with mock.patch.object(oc1, "STAGE", 7):
            self.assertEqual((oc1.blocks(self.prog, oc1.FRONT_MAPS), oc1.blocks(self.prog, oc1.BACK_MAPS)), (front, {(x, 1) for x in range(1, 5)}))
            self.prog[oc1.long(self.prog, oc1.FRONT_MAPS + 4 * 6) + 16 * 6 + 2] = 1
            self.assertEqual(oc1.blocks(self.prog, oc1.FRONT_MAPS) - front, {(2, 6)})

    def test_the_solids_and_the_ground(self):
        want = [(503, 1511, 0, 128), (263, 1383, 1, 128), (263, 1255, 4, 128), (495, 1247, 9, 3), (495, 863, 7, 1), (271, 735, 8, 2)]
        self.assertEqual(solids(self.prog), want)
        self.assertEqual(ground(self.prog, 7), {256: [7, 6, 7, 7, 7], 512: [2, 5, 2, 0, 0], 768: [2, 4, 2, 0, 0], 1024: [2, 3, 2, 0, 0], 1280: [2, 2, 2, 0, 0], 1536: [1, 1, 1, 0, 0]})
        same = lambda st: all(r[0] == r[1] and r[3] == r[2] for r in ground(self.prog, st).values())           # noqa: E731
        self.assertEqual((same(6), same(7)), (True, False))             # the rule of msx/v9k/v9gate5.asm's j5i_gp for map 6: x 0-255 and 768-1023 as their neighbours
        self.prog[oc1.long(self.prog, SOLIDS + 4 * 6) + 6 * 3 + 4] = 7
        self.assertNotEqual(solids(self.prog), want)

    def test_the_beams_and_the_spike(self):
        rows = spawnlist.records(self.prog, SPAWNS)
        self.assertEqual({t: Counter(r["variant"] for r in rows if r["type"] == t) for t in (BEAM, SPIKE)}, {BEAM: {1: 3, 2: 3, 3: 3}, SPIKE: {3: 1}})
        self.assertEqual((oc1.cycles(self.prog, oc1.LASER_TIMES, 13), oc1.cycles(self.prog, oc1.SPIKE_TIMES, 10)[3]), ({1: 85, 2: 115, 3: 55}, 58))
        self.prog[oc1.long(self.prog, oc1.SPIKE_TIMES + 4 * 3) + 1] += 1
        self.assertEqual(oc1.cycles(self.prog, oc1.SPIKE_TIMES, 10)[3], 59)

    def test_no_weapon_is_carried_between_rounds(self):
        """player_vars $3A74 zeroes $FFB236 to $FFB271, his weapon $FFB247 among them; its two calls are a stage's start and the continue"""
        clear = bytes.fromhex("41f900ffb236 7000 7e0e 20c0 51cffffc")   # lea $FFB236,a0; moveq #0,d0; moveq #14,d7; move.l d0,(a0)+; dbra d7
        calls = lambda: [at for at in range(0, 0x20000, 2) if self.prog[at:at + 2] == b"\x4e\xba" and at + 2 + struct.unpack_from(">h", self.prog, at + 2)[0] == 0x3A74]     # noqa: E731
        self.assertEqual((self.prog[0x3A74:0x3A74 + len(clear)], calls()), (clear, [0x3964, 0x3DF8]))
        self.assertIn(0xFFB247, range(0xFFB236, 0xFFB236 + 4 * 15))
        self.prog[0x3964 + 3] ^= 2                                      # the stage's start calls something else
        self.assertEqual(calls(), [0x3DF8])

    def test_whom_he_hurts(self):
        row = lambda t: (self.prog[oc1.ARMOUR + t], self.prog[oc1.PUNCH + t], self.prog[oc1.SOUND + t])        # noqa: E731
        want = {BAR: (1, 1, 2), SPIKE: (1, 0, 0), BEAM: (1, 0, 0), ROBOT: (0, 1, 0), TURRET: (0, 0, 0), POD: (0, 1, 0), MISSILE: (0, 1, 0), KIDNAPPER: (0, 1, 1), PRESIDENT: (0, 0, 1)}
        self.assertEqual({t: row(t) for t in want}, want)
        self.prog[oc1.SOUND + POD] = 2
        self.assertEqual(row(POD), (0, 1, 2))

    def test_the_boxes_and_the_muzzle(self):
        self.assertEqual([oc1.boxes(self.prog, HIT, POD, f) for f in (1, 2, 3)], [[(3, -86 - d, 16, 12), (7, -74 - d, 20, 16)] for d in (0, 3, 6)])
        self.assertEqual(max(dy + half for f in range(1, 9) for _, dy, _, half in oc1.boxes(self.prog, HIT, POD, f)), -58)      # his fist's top is at - 57
        self.assertEqual({tuple(oc1.boxes(self.prog, HIT, KIDNAPPER, f)) for f in (1, 2, 3)}, {((-2, -28, 6, 28), (8, 44, 24, 4))})
        self.assertEqual((oc1.boxes(self.prog, HIT, KIDNAPPER, 4), {tuple(oc1.boxes(self.prog, HIT, PRESIDENT, f)) for f in range(1, 7)}), ([(8, -24, 8, 24), (24, -44, 24, 4)], {((0, -24, 4, 24),)}))
        self.assertEqual(muzzle(self.prog, KIDNAPPER), [(36, -46, 22)] * 2 + [(36, -47, 22), (50, -46, 22)])
        self.prog[oc1.long(self.prog, oc1.long(self.prog, MUZZLES) + 4 * (KIDNAPPER - 1)) + 12] -= 4
        self.assertEqual(muzzle(self.prog, KIDNAPPER)[3], (46, -46, 22))

    def test_the_port_against_the_arcade(self):
        src = sources()
        self.assertEqual(differences(port(src), arcade(self.prog)), KNOWN)
        self.prog[oc1.SOUND + POD] = 2                                  # another arcade: one difference less
        self.assertEqual(set(KNOWN) - set(differences(port(src), arcade(self.prog))), {"his hits on ED-209 send $1D"})
        real = arcade(PROG.read_bytes())
        for f, old, new, told in (("far6.asm", r"(\no1_maps:\s+if M6_ON[^\n]*\n\s+db 0, 1, J5B, 1, 1, 1, )J8B", r"\g<1>0", "thugs come out of its doors"), ("far6.asm", r"(\ntbx1c:\s+db 1, 0,)-16", r"\g<1>-30", "a dome robot's box"),
                                  ("v9gate5.asm", r"cp 396-256", "cp 380-256", "the lowest y of a turret's shell")):                                # what is mended, spoilt again
            text, n = re.subn(old, new, src[f])
            self.assertEqual(n, 1, old)
            self.assertEqual(set(differences(port({**src, f: text}), real)) - set(KNOWN), {told}, told)
        for f, old, new, told in (("mkrom.py", r'"RB_CAP", "1"', '"RB_CAP", "8"', "dome robots at a time"), ("ed25.asm", r"01Dh", "0", "his hits on ED-209 send $1D"),
                                  ("ed25.asm", r"ld \(t_run\),a", "nop", "the clock stops at ED-209's end"), ("samples", r"\Z", "\nCMD = 0x21\n", "the missile's sound $21 is in the ROM"),
                                  ("kid27e.asm", r"\n\s+ld a,23(\n\s+ld \(k7_n\),a)", r"\n        ld a,28\1", "the kidnapper's ticks of dying"), ("kid27e.asm", r"(\nxk7h1:)", r"\n        call fist_box\1", "his fist kills the kidnapper")):    # ... and each mended in turn
            text, n = re.subn(old, new, src[f])
            self.assertGreater(n, 0, old)
            self.assertEqual(set(KNOWN) - set(differences(port({**src, f: text}), real)), {told}, told)

    def test_ed209(self):
        self.assertEqual(ed25sim.check_tables(bytes(self.prog)), [])
        turns, shots = fight(960)
        self.assertEqual(turns, TURNS)
        self.assertEqual({k: v[:9] for k, v in shots.items()}, SHOTS)
        self.assertNotEqual(fight(960, [(0, 554)])[1]["lob"][:9], SHOTS["lob"])               # he elsewhere: other shots
        self.prog[0xBE06 + 1] ^= 1                                      # its gun moved
        self.assertEqual(ed25sim.check_tables(bytes(self.prog)), ["GUN_AT $BE06"])


if __name__ == "__main__":
    unittest.main()
