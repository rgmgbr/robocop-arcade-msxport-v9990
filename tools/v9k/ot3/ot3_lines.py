#!/usr/bin/env python3
"""ot3_lines.py: the sprites of each line and of the picture with round 9's records, the crowd gate off, on every tick of ot1's runs (step ot3; for the
crowd's step; round 8's oc3_lines.py with this round's modules).

    ot3_lines.py OUT.json [--every N] [--runs a,b,...] [--jobs N]

A piece is a sprite on its 16 lines whether they show something or not, the HUD's sprites too (its text: the last dump before the tick). The beams, the
spike, the lifts' cages in the shaft, the big robot and the talk are layer A's: in no count. "Play only": the same without the HUD's bottom group. The
stretches: S0 to S9 the shaft by floors of 128 lines from the ground up (his y), W the top row before the boss point, B the fight, E after it."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ot3com as C  # noqa: E402
import ot3_proof as PR  # noqa: E402
import ot3_state as ST  # noqa: E402
import v9pic9 as P  # noqa: E402
import oc3_lines as L8  # noqa: E402

L8.C, L8.PR, L8.ST, L8.P, L8.STRETCH = C, PR, ST, P, PR.STRETCH
part = L8.one


def one(job):
    return part(job)


L8.one = one
if __name__ == "__main__":
    L8.main(sys.argv)
