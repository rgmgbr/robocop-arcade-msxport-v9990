#!/usr/bin/env python3
"""j8made.py (jy8, 2026-12-18): round 4's men where they are made: on ground, in the air or inside the ground?

    j8made.py PROGRAM RUN...

PROGRAM: the arcade's program (build/arcade/maincpu.bin), for its ground cells (tools/ground.py probe). RUN: a run's folder with its
r4_log.txt (tools/v9k/jy5/r4crowd.tcl). For every man the crowd gate let in away from his record's place: where, the cell his feet are
in (his own line: solid = inside the ground or a wall) and the first ground under him. A man inside the ground stands sunk in it, or
falls through it: record 42, let in at the right edge while the camera stood at 1263, was put into the wall behind the lift (x 1520-1535)
and fell out of the map; record 43 after him stayed sunk in the street beside it. Exit 1 when there is one.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/v9k/jy5"), str(ROOT / "tools/v9k/jy4")]
import r5log  # noqa: E402
from ground import probe  # noqa: E402
from j4seen import CROWD_RECORDS, follow  # noqa: E402

STAGE = 4


def cells(prog, x, y):
    """(the cell his feet are in, the first solid line under his feet or None)"""
    at = probe(prog, STAGE, x, y)
    under = next((q for q in range((y + 1) & ~15, y + 64, 16) if probe(prog, STAGE, x, q) & 0x80), None)
    return at, under


def records(prog):
    """{record: (type, x, y)} of the round's list: 24 bytes a record from $F160 (docs/V9990_PLAN.md JY1)"""
    out = {}
    for r in range(62):
        a = 0xF160 + 24 * r
        w = [int.from_bytes(prog[a + i:a + i + 2], "big") for i in range(0, 24, 2)]
        out[r] = w
    return out


def main(argv):
    prog = Path(argv[1]).read_bytes()
    bad = 0
    for run in argv[2:]:
        lg = r5log.Log(run)
        moved = []
        for rec, n0, path in follow(lg):
            n, x, y, wx, fy, hp = path[0]
            at, under = cells(prog, x, y)
            t = next((o["type"] for o in lg.O.get(n, []) if o["x"] == x and o["y"] == y), None)
            if wx in (272, -16) or wx in range(266, 279) or wx in range(-22, -9):
                moved.append((rec, n0, t, x, y, wx, at, under))
            if at & 0x80 and t != 8:
                bad += 1
                print(f"  INSIDE THE GROUND {Path(run).name} record {rec} (type {t}) tick {n0}: ({x}, {y}), window x {wx}, cell {at:02X}; "
                      f"last seen at {path[-1][1:3]} in tick {path[-1][0]}")
        print(f"{Path(run).name}: {len(moved)} men made at an edge or beside it:",
              ", ".join(f"{r}@{x},{y}{'' if u is not None else ' AIR'}" for r, n0, t, x, y, wx, at, u in moved))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
