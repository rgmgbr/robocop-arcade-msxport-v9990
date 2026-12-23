#!/usr/bin/env python3
"""occom.py: what step oc1's measuring scripts of map 6 share (the arcade's round 8, OMNI's own building; 2026-12-23).

jy1's modules (tools/v9k/jy1: jycom.py's pictures, runs and trace, jylines.py's counting), as step om1 used them, with round 8's
stage, types, stretches (the floors) and runs ($JY_RUNS, default ~/msxports-work/v9k/oc1_runs/mame; $JY_OUT, default beside it: out).

    occom.py <a script of jy1 without .py> [its arguments]      runs that script's main() on round 8's runs
    occom.py passkeys RUN                                        that run's keys by pass, each from the first lag pass before its tick
                                                                 (tools/mamewalk_map6.lua's walk "after")
"""
import importlib
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = Path.home() / "msxports-work/v9k/oc1_runs"
os.environ.setdefault("JY_RUNS", str(WORK / "mame"))
os.environ.setdefault("JY_OUT", str(WORK / "out"))
sys.path.insert(0, str(HERE.parent / "jy1"))
import numpy as np  # noqa: E402
import jycom as J  # noqa: E402
import jylines as L  # noqa: E402

J.STAGE = 6                         # st_map: the round 8 of the player is the code's map 6
J.TYPES.clear()
J.TYPES.update({0x01: "thug $01", 0x02: "falling $02", 0x0E: "explosion $0E", 0x0F: "sniper $0F", 0x11: "bar $11", 0x17: "spike $17", 0x18: "laser $18",
                0x1C: "robot $1C", 0x1D: "thrower $1D", 0x1E: "grenade $1E", 0x1F: "turret $1F", 0x2A: "boss $2A", 0x2B: "thug $2B",
                0x2C: "ED-209 $2C"})
STRETCH = [("1F", "the ground floor (his y over 1144)"), ("2F", "2F (over 1016)"), ("3F", "3F (over 888)"), ("4F", "4F (over 760)"),
           ("5F", "5F (over 632)"), ("6F", "6F (over 488)"), ("7F", "7F, to the boss point"), ("P", "the boss point, before the robots"),
           ("R", "the two robots"), ("G", "after them")]


def world(which):
    """jycom.world for a map that reaches down to y 1280 (jycom's own array ends at 1024)."""
    if ("w", which) not in J._gfx:
        grid, box = J.V.tile_words(J.prog(), J.STAGE, which)
        base = J.V.REGIONS[J.V.TABLES[which][2]][2]
        x0, y0, x1, y1 = box
        g = grid[y0 // 16:y1 // 16, x0 // 16:x1 // 16]
        t = J.tiles(which)
        pens = t[(g & 0xFFF) % len(t)].transpose(0, 2, 1, 3).reshape(g.shape[0] * 16, g.shape[1] * 16).astype(np.int64)
        pals = np.repeat(np.repeat(g >> 12, 16, 0), 16, 1)
        w = np.full((1536, 1024), -1, np.int64)
        num = base + pals * 16 + pens
        w[y0:y1, x0:x1] = np.where(pens > 0, num, -1) if which == "front" else num
        blk = np.repeat(np.repeat(grid[:96, :64], 16, 0), 16, 1)
        J._gfx[("w", which)] = (w, box, blk)
    return J._gfx[("w", which)]


J.world = world
PEOPLE = {0x01, 0x02, 0x0F, 0x1D, 0x2B}
BOSSES = {0x2A, 0x2C}
LAYER_A = {0x18, 0x17, 0x2A, 0x2C}  # the plan's 3.1: beams, spikes and both robots in layer A


def stretch(tr):
    b = [o for o in tr["objs"].values() if o["type"] in BOSSES]
    if b:
        return "R" if any(not o["dying"] for o in b) else "G"
    if tr["t02"]:
        return "G"
    if tr["bp"] or tr["boss"]:
        return "P"
    y = tr["y"]
    return "1F" if y > 1144 else "2F" if y > 1016 else "3F" if y > 888 else "4F" if y > 760 else "5F" if y > 632 else "6F" if y > 488 else "7F"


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
    """(name for the lists, still, machine, person) as jylines.kind: "still" = the lifts, the pickups; "machine" = the spikes, the
    lasers, the bars, the turrets, both robots."""
    nm, t = name_of(owner, tr)
    return nm, nm in ("lift", "crate/pickup"), t in (0x11, 0x17, 0x18, 0x1F, 0x2A, 0x2C), nm == "RoboCop" or t in PEOPLE or t == 0x1C


L.kind = kind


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
    importlib.import_module(sys.argv[1]).main([sys.argv[1]] + sys.argv[2:])
