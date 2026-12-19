#!/usr/bin/env python3
"""jywin.py (jy9, 2026-12-18): every window (a closing to the black, an opening after it) in a run's recordings, frame by frame, from
5 frames before its first black line to 5 after its last one: no pixel but the standing picture's, the opening's or black.

  jywin.py FILE.jyb [FILE.jyb ...]        (tools/v9k/jy4/burst.tcl's; the pictures by tools/v9k/jy7/j7shut.py's looks: a frame whose
                                          memory was written meanwhile twice, as it was at its first line and at its last one)
A line a window: its frames, the pixels that belong to neither, and how many of the frames around it differ from the standing picture
(the play's own, before the world stops and after it goes on)."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "jy7"))
import j7frm as R  # noqa: E402
import j7shut as S  # noqa: E402


def main(argv):
    bad = 0
    for name in argv[1:]:
        pics = [S.looks(x) for x in R.frames(Path(name))]
        none = [max(int((p == 0).all((1, 2)).sum()) for p in q) for q in pics]
        i = w = 0
        while True:
            start = next((k for k in range(i, len(pics)) if none[k]), None)
            if start is None:
                break
            black = next((k for k in range(start, len(pics)) if none[k] == 212), None)
            if black is None:
                print(f"{name}: a closing from frame {start} that never ends in black")
                bad += 1
                break
            end = next((k for k in range(black, len(pics)) if not none[k]), None)
            faults, worst = 0, 0
            for k in range(start, (end if end is not None else len(pics))):
                want = pics[start - 1][-1] if k <= black else pics[end][-1] if end is not None else np.zeros_like(pics[k][0])
                for p in pics[k]:
                    n = int(((p != want).any(2) & (p != 0).any(2)).sum())
                    faults += n > 0
                    worst = max(worst, n)
            w += 1
            dark = sum(1 for k in range(black, end or len(pics)) if none[k] == 212)
            if end is None and all(n == 212 for n in none[black:]):
                print(f"{Path(name).parent.name} {Path(name).stem}: window {w}: closing {start}-{black - 1}, then black to the recording's end ({dark}); "
                      f"wrong frames {faults} (worst {worst} px)")
                bad += faults
                break
            around = [sum((pics[k][-1] != pics[start - 1][-1]).any() for k in range(max(0, start - 5), start)),
                      sum((pics[k][-1] != pics[end][-1]).any() for k in range(end, min(len(pics), end + 5))) if end is not None else 0]
            print(f"{Path(name).parent.name} {Path(name).stem}: window {w}: closing {start}-{black - 1} ({black - start} frames), black {dark}, "
                  f"opening to {end}; wrong frames {faults} (worst {worst} px); of the 5 before and the 5 after, not the standing picture: {around}")
            bad += faults
            if end is None:
                break
            i = end + 1
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
