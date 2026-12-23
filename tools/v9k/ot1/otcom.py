#!/usr/bin/env python3
"""otcom.py: what step ot1's measuring scripts of map 7 share (the arcade's round 9, the OMNI tower; 2026-12-23).

jy1's modules (tools/v9k/jy1: jycom.py's pictures, runs and trace, jylines.py's counting), as step oc1 used them, with round 9's
stage, types, stretches and runs ($JY_RUNS, default ~/msxports-work/v9k/ot1_runs/mame; $JY_OUT, default beside it: out).

    otcom.py <a script of jy1 or oc1 without .py> [its arguments]      runs that script's main() on round 9's runs, oc1's with the
                                                                 constants of OC1 below in the place of round 8's
    otcom.py passkeys RUN                                        that run's keys by pass, each from the first lag pass before its tick
                                                                 (tools/mamewalk_map7.lua's walk "after")
"""
import importlib
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = Path.home() / "msxports-work/v9k/ot1_runs"
os.environ.setdefault("JY_RUNS", str(WORK / "mame"))
os.environ.setdefault("JY_OUT", str(WORK / "out"))
sys.path.insert(0, str(HERE.parent / "jy1"))
import numpy as np  # noqa: E402
import jycom as J  # noqa: E402
import jylines as L  # noqa: E402

J.STAGE = 7                         # st_map: the round 9 of the player is the code's map 7
J.TYPES.clear()
J.TYPES.update({0x01: "thug $01", 0x02: "falling $02", 0x0E: "explosion $0E", 0x11: "bar $11", 0x17: "spike $17", 0x18: "laser $18",
                0x1C: "robot $1C", 0x1D: "thrower $1D", 0x1E: "grenade $1E", 0x1F: "turret $1F", 0x25: "ED-209 $25", 0x26: "missile $26",
                0x27: "kidnapper $27", 0x28: "president $28"})
STRETCH = [("F1", "the ground floor (his y over 1656)"), ("F2", "the floor at 1648 (over 1528)"), ("F3", "the floor at 1520 (over 1400)"),
           ("F4", "the floor at 1392 (over 1272)"), ("F5", "the floor at 1264, the long lift's foot"), ("LL", "the long lift and its stops, 1256 to 760"),
           ("F6", "the floor at 752 (over 632)"), ("F7", "the floor at 624 (over 488)"), ("TR", "the top row, to the boss point"),
           ("P", "the boss point, before $25 moves"), ("E", "the fight with $25"), ("X", "$25's end, to the camera at 768"),
           ("K", "the kidnapper and the president"), ("T", "his death to the round's end")]


def world(which):
    """jycom.world for a map that reaches down to y 1792 (jycom's own array ends at 1024)."""
    if ("w", which) not in J._gfx:
        grid, box = J.V.tile_words(J.prog(), J.STAGE, which)
        base = J.V.REGIONS[J.V.TABLES[which][2]][2]
        x0, y0, x1, y1 = box
        g = grid[y0 // 16:y1 // 16, x0 // 16:x1 // 16]
        t = J.tiles(which)
        pens = t[(g & 0xFFF) % len(t)].transpose(0, 2, 1, 3).reshape(g.shape[0] * 16, g.shape[1] * 16).astype(np.int64)
        pals = np.repeat(np.repeat(g >> 12, 16, 0), 16, 1)
        w = np.full((2048, 1280), -1, np.int64)
        num = base + pals * 16 + pens
        w[y0:y1, x0:x1] = np.where(pens > 0, num, -1) if which == "front" else num
        blk = np.repeat(np.repeat(grid[:128, :80], 16, 0), 16, 1)
        J._gfx[("w", which)] = (w, box, blk)
    return J._gfx[("w", which)]


PEOPLE = {0x01, 0x02, 0x1D, 0x27, 0x28}
BOSSES = {0x25}
LAYER_A = {0x18, 0x17, 0x25}        # the plan's 3.1: beams and spike in layer A during the climb, $25 in the fight


# The talk's box: talk_type ($1AB68) writes 14 x 7 cells $256C (palette 2, tile $56C: black) into the front layer's RAM in the tick
# in which $FFB235 goes from 4 to 6; nothing takes them away before the round's end.
TALK = (784, 288, 14, 7, 0x256C)
_world, _picture = world, J.picture
_box = [False]


def world_talk(which):
    w = _world(which)
    if which != "front" or not _box[0]:
        return w
    if "talk" not in J._gfx:
        x, y, n, m, word = TALK
        t = J.tiles("front")
        num = J.V.REGIONS[J.V.TABLES["front"][2]][2] + (word >> 12) * 16 + t[(word & 0xFFF) % len(t)].T.astype(np.int64)
        a = w[0].copy()
        a[y:y + 16 * m, x:x + 16 * n] = np.tile(np.where(num % 16 > 0, num, -1), (m, n))
        J._gfx["talk"] = (a,) + w[1:]
    return J._gfx["talk"]


def talk_tick(run):
    """The first tick with the talk's box on the picture (None: the run has no talk)."""
    if not hasattr(run, "_talk"):
        run._talk = next((t for t, tr in sorted(run.trace.items()) if tr["t02"] == 6), None)
    return run._talk


def picture(run, fi, sprite_tick, words, flash=True):
    t = talk_tick(run)
    _box[0] = t is not None and int(run.ftick[fi]) >= t
    try:
        return _picture(run, fi, sprite_tick, words, flash)
    finally:
        _box[0] = False


J.world, J.picture = world_talk, picture


def stretch(tr):
    kid = [o for o in tr["objs"].values() if o["type"] == 0x27]
    if tr["t02"] or (tr["bseq"] == 6):
        return "T"
    if tr["bp"]:
        b = [o for o in tr["objs"].values() if o["type"] == 0x25]
        if b:
            b = b[0]
            return "X" if b["dying"] else "P" if int(b["act"], 16) == 0 else "E"
        if tr["bseq"] >= 5 and tr["cx"] >= 768:
            return "T" if kid and kid[0]["dying"] else "K"
        return "P" if tr["bseq"] == 0 and kid and int(kid[0]["act"], 16) < 3 else "X"
    y = tr["y"]
    return ("F1" if y > 1656 else "F2" if y > 1528 else "F3" if y > 1400 else "F4" if y > 1272 else "F5" if y > 1256 else "LL" if y > 760
            else "F6" if y > 632 else "F7" if y > 488 else "TR")


L.STRETCH[:] = STRETCH
L.stretch = stretch
L.PEOPLE.clear()
L.PEOPLE.update(PEOPLE)


def name_of(owner, tr):
    """The name of an owner (jy_own.txt: r, l, pN, hN, cN, oN), its object's type (or None)."""
    if owner is None:
        return "?", None
    k = owner[0]
    if k in "rlphc":
        return {"r": "RoboCop", "l": "lift", "p": "bullet", "h": "his shot", "c": "crate/pickup"}[k], None
    o = tr["objs"].get(int(owner[1:]))
    return ("gone", None) if o is None else (J.TYPES.get(o["type"], hex(o["type"])), o["type"])


def kind(owner, code, tr):
    """(name for the lists, still, machine, person) as jylines.kind: "still" = the lifts, the pickups; "machine" = the spike, the
    lasers, the bar, the turrets, $25."""
    nm, t = name_of(owner, tr)
    return nm, nm in ("lift", "crate/pickup"), t in (0x11, 0x17, 0x18, 0x1F, 0x25), nm == "RoboCop" or t in PEOPLE or t == 0x1C


L.kind = kind


THINGS = ("lift", "laser $18", "spike $17", "bar $11", "turret $1F", "robot $1C", "ED-209 $25", "missile $26", "kidnapper $27", "president $28")
OC1 = {"ocdepth": {"THINGS": THINGS},   # the constants of oc1's scripts that name round 8's things
       "octimes": {"LIFTS": (480, 288, 384), "FLOORS": (1760, 1648, 1520, 1392, 1264, 1136, 1008, 880, 752, 624, 480)},
       "ocsound": {"ON_MAP": {
           0x05: "the coin", 0x0A: "weapon 3's shot", 0x0F: "a thug's pistol, the kidnapper's (projectile 1)", 0x11: "a thug's flamethrower (projectile 6)", 0x14: "a lob (projectiles 4 and 7: the dome robots' bombs, $25's)",
           0x20: "$25's stomp", 0x21: "$25's missile goes up", 0x25: "an explosion", 0x27: "a laser's beam", 0x28: "a shell (projectile 5: a turret's, $25's)", 0x29: "the spike comes up",
           0x37: "tune: the round's", 0x38: "tune: the fight's", 0x39: "tune: after $25's end", 0x3C: "tune: GAME OVER", 0x3D: "tune: the table of the best players",
           0x3F: "a person falls (the kidnapper's death too)", 0x41: "voice at camera 768 (the kidnapper stops)", 0x48: "voice of a person hit (the kidnapper's death too)", 0x4A: "his gun into the holster",
           0x42: "$25's voice", 0x43: "$25's voice (its bar at two cells or less)", 0x44: "$25's voice", 0x4E: "$25's voice", 0x4B: "voice in the talk, 227 to 257 ticks after the kidnapper's death (his name)", 0x4C: "voice in the end's state 2"}}}
# the marks of a run's timeline that jytimes.py (jy1) prints for round 9
MARKS = [(r"sound\t\$30", "the shutter's sound $30"), (r"sound\t\$4A", "the holster's sound $4A"), (r"sound\t\$37", "the round's tune $37"), (r"made\t\$27 v1", "the kidnapper and the president are made"),
         (r"the boss point \$FFB3D1 0 to 1", "the boss point"), (r"made\t\$25 v1", "$25 is made"), (r"\$FFB3CD 0 to 1", "the boss sequence 1 (the tune fades)"), (r"\$FFB3CD 1 to 2", "the boss sequence 2"),
         (r"sound\t\$38", "the tune $38"), (r"ENEMY bar", "the ENEMY bar"), (r"fired\tprojectile 5 .*(8[0-9][0-9]|7[0-9][0-9]),4", "$25's first shell"), (r"fired\tprojectile 7 ", "its first lob (type 7)"),
         (r"made\t\$26 v1", "its first missile"), (r"killed\t\$25 v1", "$25's energy 0"), (r"gone\t\$25 v1", "$25 gone"), (r"sound\t\$39", "the tune $39"), (r"sound\t\$41", "the voice $41 (camera 768)"),
         (r"killed\t\$27 v1", "the kidnapper hit"), (r"gone\t\$27 v1", "the kidnapper gone"), (r"\$FFB235 0 to 1", "the end's state 1"), (r"sound\t\$4C", "the voice $4C"), (r"\$FFB235 3 to 4", "the end's state 4: the president walks"),
         (r"\$FFB235 4 to 6", "the end's state 6: the talk"), (r"sound\t\$4B", "the voice $4B"), (r"\$FFB235 6 to 7", "the end's state 7: the round is over"), (r"his state \d to 6", "he dies")]


def oc1(name):
    """The module of oc1's script with round 9's common part and constants."""
    sys.modules["occom"] = sys.modules[__name__]
    if str(HERE.parent / "oc1") not in sys.path:
        sys.path.append(str(HERE.parent / "oc1"))
    m = importlib.import_module(name)
    for k, v in OC1.get(name, {}).items():
        assert hasattr(m, k), (name, k)
        setattr(m, k, v)
    if name == "octimes":
        importlib.import_module("jytimes").MARKS[:] = MARKS
    return m


def passkeys(run):
    import re
    passes, last = 0, None
    for line in open(J.RUNS / run / "trace.txt"):
        m = re.match(r"T (\d+) .*? lg (\d+) id \d+ k (\S+) j ", line)
        if m and m[1] != "0":
            if m[3] != last:
                print(passes + 1, m[3])
                last = m[3]
            passes += 1 + int(m[2])


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    if sys.argv[1] == "passkeys":
        sys.exit(passkeys(sys.argv[2]))
    if (HERE.parent / "oc1" / (sys.argv[1] + ".py")).exists():
        oc1(sys.argv[1]).main([sys.argv[1]] + sys.argv[2:])
    else:
        importlib.import_module(sys.argv[1]).main([sys.argv[1]] + sys.argv[2:])
