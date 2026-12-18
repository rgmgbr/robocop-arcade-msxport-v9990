#!/usr/bin/env python3
"""passkeys.py: a walk's keys as MAMEWALK_PASS reads them (step jy1, 2026-12-18).

    python3 -I tools/v9k/jy1/passkeys.py <run folder> > <run folder>/passkeys.txt

tools/mamewalk.lua plays the rounds before the walk's by MAMEWALK_PASS, whose times count the play loop's passes; a run's
keys.txt counts logic ticks. This reads the run's trace.txt (a line a tick: its keys, `k`, and the lag passes before it,
`lg`) and writes the same keys by pass, so that the round plays again as it did and the run goes on into the next round
(map4.mk's j4e: round 4's end, its texts and round 5's intro)."""
import os
import re
import sys


def main():
    passes = 0
    last = None
    for line in open(os.path.join(sys.argv[1], "trace.txt")):
        m = re.match(r"T (\d+) .*? lg (\d+) id \d+ k (\S+) j ", line)
        if not m or m[1] == "0":
            continue
        passes += 1 + int(m[2])
        if m[3] != last:
            print(passes, m[3])
            last = m[3]


if __name__ == "__main__":
    main()
