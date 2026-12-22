#!/usr/bin/env python3
"""r5seen.py (eq2r, 2026-12-22): tools/v9k/nf7/n7seen.py with the crane: what blinks, what the line's limit takes, who comes out of nothing, over a
whole course of round 5, the fight on the roof too.

    r5seen.py RUN ROM [--blink PIXELS] [--lost] [--gone] [--sheet OUT.png] [--pics A-B]      n7seen.py's options and answers

n7seen.py draws from nf4/n4chk.py's list, which has no crane: in the fight the chain, the ball and the operator were missing from its pictures ("WRONG:
the table has more"). Here the list is nf6/c5chk.py's."""
import sys
from pathlib import Path

K = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(K / "tools/v9k" / d) for d in ("nf4", "nf6", "nf7")]
import c5chk  # noqa: E402
import n4chk  # noqa: E402

n4chk.Check = c5chk.Check
import n7seen  # noqa: E402

if __name__ == "__main__":
    sys.exit(n7seen.main(sys.argv))
