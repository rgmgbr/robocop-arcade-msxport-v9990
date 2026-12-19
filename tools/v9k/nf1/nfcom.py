#!/usr/bin/env python3
"""nfcom.py: what step nf1's measuring scripts of map 3 share (the arcade's round 5, the narcotics factory; 2026-12-19).

jy1's modules (tools/v9k/jy1: jycom.py's pictures, runs and trace, jylines.py's counting) with round 5's stage, types,
stretches and runs ($JY_RUNS, default ~/msxports-work/v9k/nf1_runs/mame; $JY_OUT, default beside it: out).

    nfcom.py <a script of jy1 without .py> [its arguments]      runs that script's main() on round 5's runs
"""
import importlib
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
WORK = Path.home() / "msxports-work/v9k/nf1_runs"
os.environ.setdefault("JY_RUNS", str(WORK / "mame"))
os.environ.setdefault("JY_OUT", str(WORK / "out"))
sys.path.insert(0, str(HERE.parent / "jy1"))
import jycom as J  # noqa: E402
import jylines as L  # noqa: E402

J.STAGE = 3                         # st_map: the round 5 of the player is the code's map 3
_tiles_world = J.world


def world(which):
    """Map 3 has one tile layer, the front: the back's block map ($304A8) holds no block, so the back's chip shows tile 0
    of palette 0 everywhere (its pens: one colour, palette number 768)."""
    if which == "back" and ("w", "back") not in J._gfx:
        t0 = J.tiles("back")[0].astype(np.int64)
        assert (t0 == t0[0, 0]).all(), "the back's tile 0 is not one colour"
        J._gfx[("w", "back")] = (np.full((1024, 2304), 768 + int(t0[0, 0]), np.int64), (0, 0, 2304, 1024),
                                 np.zeros((1024, 2304), np.int64))
    return _tiles_world(which)


J.world = world
J.TYPES.clear()
J.TYPES.update({0x01: "thug $01", 0x02: "thug $02", 0x03: "hostage taker $03", 0x04: "hostage $04", 0x09: "chainsaw man $09",
                0x0A: "flight $0A", 0x0E: "explosion $0E", 0x0F: "sniper $0F", 0x11: "bar $11", 0x12: "slab $12", 0x13: "clamp $13",
                0x14: "ball and chain $14", 0x15: "rail $15", 0x16: "cab $16", 0x19: "police car $19", 0x1D: "thrower $1D",
                0x1E: "grenade $1E", 0x2B: "thug $2B"})
STRETCH = [("A", "the street (he stands at y 992)"), ("B", "flights 1 and 2 and the floor at y 880"),
           ("C", "the left side's floors at y 752 and 624, flights 3 and 4"), ("D", "the right side's, flight 5, to flight 6's foot"),
           ("E", "flight 6 and the top floor (y 496)"), ("F", "the roof (y 480, from x 1296)"), ("G", "the crane (camera x 1536)")]
PEOPLE = {0x01, 0x02, 0x03, 0x04, 0x09, 0x0F, 0x1D, 0x2B}
LAYERS = {0x0A, 0x15, 0x16}         # the plan's section 3.1: the flights and the cab in layer A, the rail in layer B


def stretch(tr):
    cx, cy, x, y = tr["cx"], tr["cy"], tr["x"], tr["y"]
    if cx >= 1536:
        return "G"
    if cy < 512:
        return "E" if x < 1296 else "F"
    if cy > 512:
        return "A" if cy >= 752 else "B"
    return "D" if x >= (544 if y > 700 else 784) else "C"


L.STRETCH[:] = STRETCH
L.stretch = stretch
L.PEOPLE.clear()
L.PEOPLE.update(PEOPLE)


def kind(owner, code, tr):
    """(name for the lists, still, machine, person) as jylines.kind: "still" = in a layer by the plan (flights, cab, rail),
    "machine" = the solids (crates, drums, pickups) and the police car, which do not move."""
    if owner is None:
        return "?", False, False, False
    k = owner[0]
    if k in "rlph":
        return {"r": "RoboCop", "l": "lift", "p": "bullet", "h": "his shot"}[k], False, False, k == "r"
    if k == "c":
        return "crate/drum/pickup", False, True, False
    o = tr["objs"].get(int(owner[1:]))
    if o is None:
        return "gone", False, False, False
    t = o["type"]
    return J.TYPES.get(t, hex(t)), t in LAYERS, t == 0x19, t in PEOPLE


L.kind = kind
ALL = ["n5n", "n5q", "n5u", "n5s", "n5s3", "n5c", "n5c3", "n5w", "n5p", "n5kl", "n5kr", "n5ku", "n5x", "n5d1", "n5d2", "n5d3", "n5d4",
       "n5d5", "n5d6", "n5d7", "n5go", "n5o"]


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    importlib.import_module(sys.argv[1]).main([sys.argv[1]] + sys.argv[2:])
