#!/usr/bin/env python3
"""r9hooks.py PREFIX [--runs a,b,..] (ot4, 2026-12-24): the corrections of rounds 4, 5, 7 and 8 that round 9 needs, row by row: is each open there, and how often did it run while step ot1's runs of
MAME were played by their own keys (tools/v9k/ot4/r9cmp.py; $OT_RUNS), the crowd's gate off? tools/v9k/oc4/r8hooks.py with round 9's map and runs: rounds 8 and 9 have one copy of the gate's bank
(FAR51) and of the type bank (FAR52), so a place that asks for the map must let map 7 through. A row that is not open or never ran is told with "***" (exit 1), but for those that REST names."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "oc4")]
import r9cmp  # noqa: E402
import r8hooks as H  # noqa: E402

RUNS = "n9n,n9q,n9l,n9t,n9u,n9r,n9d1,n9d2,n9d3"
REST = {"f6_call": "the flying drum's way into the type bank, which no round of this edition starts: only that it names rounds 8 and 9's bank",
        "ow_v": "somebody who rises and moves to the side: nobody does on this map",
        "ai_2bj": "a record of type $2B: this map has none", "o2b4_tick": "a record of type $2B: this map has none",
        "g_spw+4": "the older rounds' queues, which nobody fills on this map"}


def main(argv):
    play = r9cmp.r8cmp.play

    def until_the_boss(pre, tr, die=False, poke=None, until=None):
        tr = r9cmp.trace(r9cmp.r8cmp.RUN[0])
        b = r9cmp.boss(tr)
        return play(pre, tr, die=die, poke=poke, until=b - 1 if b and not die else None)
    r9cmp.r8cmp.play = until_the_boss
    H.C = r9cmp.r8cmp
    H.REST.clear()
    H.REST.update(REST)
    if "--runs" not in argv:
        argv = argv + ["--runs", RUNS]
    return H.main(argv)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
