#!/usr/bin/env python3
"""r8snd.py PREFIX RUN... (ocs, 2026-12-23): round 8's sounds in the port beside the arcade's, command by command: tools/v9k/om4/r7snd.py, its options and its columns, on the runs of round 8
(step oc1's: $JY_RUNS, else ~/msxports-work/v9k/oc1_runs/mame), which tools/v9k/oc2/r8cmp.py plays by their own keys. The runs in which he dies (n8d*, n8go) are played with his death."""
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
os.environ.setdefault("JY_RUNS", str(Path.home() / "msxports-work/v9k/oc1_runs/mame"))
sys.path[:0] = [str(HERE.parent / "oc2"), str(HERE.parent / "om4"), str(HERE.parent / "sim")]
import r8cmp  # noqa: E402  (first: it gives r7cmp the runs of round 8)
import r7snd  # noqa: E402

r8cmp.Machine = r7snd.Ear
r7snd.r7cmp.play = r8cmp.play
heard, capture, arcade, Rom, main = r7snd.heard, r7snd.capture, r7snd.arcade, r7snd.Rom, r7snd.main

if __name__ == "__main__":
    sys.exit(main())
