#!/usr/bin/env python3
"""r9eye.py PREFIX OUT.png SCALE RUN TICK [TICK ...] (ot2b, 2026-12-24): "the arcade | the ROM" at the same moments of round 9, one pair a row, to be looked at by eye (tools/v9k/oc2b/r8eye.py
with this round's model: tools/v9k/ot2b/r9pix.py, tools/v9k/ot3/ot3_pair.py).

The run of ot1 (MAME's, by its own keys) is played in the small machine as r9pix.py plays it with --arcade: the crowd's gate off, the rules' chance MAME's, so that both show the same
moment. The left side is the arcade's picture of that tick, the right side what the V9990 shows of the ROM (the last frame of the tick's picture). r9eye.py PREFIX --at RUN  prints the
camera of every 50th tick, to choose from.

The arcade's side is made in a process of its own (--arcade RUN OUT.npz TICK ...): its modules and the play's keep different rounds' maps in one store."""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path[:0] = [str(HERE.parents[1] / "oc2b"), str(HERE.parents[1] / "ot3"), str(HERE.parent)]


def arcade(run, out, ticks):
    import numpy as np
    import ot3_pair
    np.savez(out, **{f"t{t}": ot3_pair.two(run, t)[0] for t in ticks})


class Pair:
    """oc3_pair's place in r8eye"""
    @staticmethod
    def two(run, t):
        import numpy as np
        return np.load(Pair.at)[f"t{t}"], None


def main():
    if sys.argv[1] == "--arcade":
        return arcade(sys.argv[2], sys.argv[3], [int(t) for t in sys.argv[4:]])
    import r8pix  # noqa: F401
    sys.modules["oc3_pair"] = Pair
    import r8eye
    import r9pix

    class Eye(r8eye.Eye, r9pix.Check):
        """(r8eye's look over r9pix's check)"""
    r8eye.Eye = Eye
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as d:
        if sys.argv[2] != "--at":
            Pair.at = str(Path(d) / "a.npz")
            subprocess.run([sys.executable, "-I", str(HERE), "--arcade", sys.argv[4], Pair.at, *sys.argv[5:]], check=True)
        r8eye.main(sys.argv[1:])


if __name__ == "__main__":
    main()
