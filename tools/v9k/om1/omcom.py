#!/usr/bin/env python3
"""omcom.py: what step om1's measuring scripts of map 5 share (the arcade's round 7, the OMNI headquarters; 2026-12-22).

jy1's modules (tools/v9k/jy1: jycom.py's pictures, runs and trace, jylines.py's counting), as step nf1 used them, with round 7's
stage, types, stretches and runs ($JY_RUNS, default ~/msxports-work/v9k/om1_runs/mame; $JY_OUT, default beside it: out).

    omcom.py <a script of jy1 without .py> [its arguments]      runs that script's main() on round 7's runs
"""
import importlib
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = Path.home() / "msxports-work/v9k/om1_runs"
os.environ.setdefault("JY_RUNS", str(WORK / "mame"))
os.environ.setdefault("JY_OUT", str(WORK / "out"))
sys.path.insert(0, str(HERE.parent / "jy1"))
import jycom as J  # noqa: E402
import jylines as L  # noqa: E402

J.STAGE = 5                         # st_map: the round 7 of the player is the code's map 5
J.TYPES.clear()
J.TYPES.update({0x01: "thug $01", 0x02: "gunman $02", 0x08: "trooper $08", 0x0A: "flight $0A", 0x0E: "explosion $0E", 0x0F: "sniper $0F",
                0x17: "spike $17", 0x19: "police car $19", 0x1B: "scenery $1B", 0x1C: "robot $1C", 0x1D: "thrower $1D", 0x1E: "grenade $1E",
                0x1F: "turret $1F", 0x2B: "thug $2B", 0x2D: "boss $2D"})
STRETCH = [("A", "the street to the spikes (camera x 256-607)"), ("B", "the crates, to flight 1's foot (608-831)"),
           ("C", "the bridge, with both flights (832-1391)"), ("D", "flight 2's foot, to the boss point (1392-1535)"),
           ("E", "the boss point, before the boss (1536)"), ("F", "the boss (1536)"), ("G", "after it (1536)")]
PEOPLE = {0x01, 0x02, 0x08, 0x0F, 0x1D, 0x2B}
LAYER_A = {0x0A}                    # the plan's 3.1: the flights and the boss in layer A
BOSS = 0x2D
BOXES = {0x17, 0x1B}                # the spikes and the scenery, drawn into layer A by the plan


def stretch(tr):
    cx = tr["cx"]
    if cx >= 1536:
        b = [o for o in tr["objs"].values() if o["type"] == BOSS]
        return "F" if b and not b[0]["dying"] else "G" if b or tr["boss"] or tr["t02"] else "E"
    return "A" if cx < 608 else "B" if cx < 832 else "C" if cx < 1392 else "D"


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
    """(name for the lists, still, machine, person) as jylines.kind: "still" = the flights, the crates and pickups, the car, the
    scenery; "machine" = the spikes, the turrets, the boss."""
    nm, t = name_of(owner, tr)
    return nm, t in (0x0A, 0x19, 0x1B) or nm == "crate/pickup", t in (0x17, 0x1F, 0x2D), nm == "RoboCop" or t in PEOPLE or t == 0x1C


L.kind = kind
ALL = ["n7n", "n7q", "n7t", "n7s", "n7f", "n7r", "n7p", "n7x", "n7kr", "n7w2", "n7w3", "n7d1", "n7d2", "n7d3", "n7d4", "n7d5", "n7d6",
       "n7go", "n7o"]


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    importlib.import_module(sys.argv[1]).main([sys.argv[1]] + sys.argv[2:])
