#!/usr/bin/env python3
"""jyproof.py: the pixel proof of step jy1's data (section 4 of its brief; 2026-12-18).

    jyproof.py OUT.json RUN [RUN ...]        ($JY_RUNS, $JY_SET, $JY_PROG: jycom.py)

Every snapshot of a run (snap/tNNNNN.png, one every 20 ticks) is rebuilt by jycom.picture from the program's block maps,
the set's tiles and cells, the palette RAM's dump of tick 40, the scroll registers as written, the tick's sprite list
and its text dump, and compared pixel by pixel with no mask at all. A snapshot's frame is not logged: the frames of the
tick and the one before, with the list of the tick before, the tick or the next, with the blinking entries (word 2's bit
11: shown on every other frame) and without them, are tried and the best kept.
Prints the snapshots compared, those equal in every pixel, and the worst ones with where they differ."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jycom as J  # noqa: E402


def check(run, t):
    snap = np.asarray(Image.open(run.dir / "snap" / f"t{t:05d}.png").convert("RGB"))
    words = run.text(t)
    same = np.nonzero(run.ftick == t)[0]
    if words is None or not len(same):
        return None
    best = None
    for fi in [int(i) for i in same[:3]] + ([int(same[0]) - 1] if same[0] > 0 else []):
        for st, fl in ((t, True), (t, False), (t - 1, True), (t - 1, False), (t + 1, True), (t + 1, False)):
            pic, org = J.picture(run, fi, st, words, fl)
            bad = (J.rgb(pic, run.pal) != snap).any(-1)
            n = int(bad.sum())
            if best is None or n < best[0]:
                ys, xs = np.nonzero(bad)
                best = (n, fi - int(same[0]), st - t, [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if n else None,
                        {str(k): int((bad & (org == k)).sum()) for k in range(4)} if n else None, [int((org == k).sum()) for k in range(4)], fl)
            if n == 0:
                return best
    return best


def main(argv):
    if len(argv) < 3:
        sys.exit(__doc__)
    rep = {}
    total = equal = 0
    for name in argv[2:]:
        run = J.Run(name)
        rows = []
        for p in sorted((run.dir / "snap").glob("t*.png")):
            t = int(p.stem[1:])
            r = check(run, t)
            if r is None:
                continue
            rows.append({"tick": t, "bad": r[0], "frame": r[1], "list": r[2], "box": r[3], "kinds": r[4], "pixels": r[5], "blink": r[6]})
        rep[name] = rows
        e = sum(1 for r in rows if not r["bad"])
        total += len(rows)
        equal += e
        print(f"{name}: {len(rows)} snapshots, {e} equal; the others:",
              [(r["tick"], r["bad"], r["box"], r["kinds"]) for r in rows if r["bad"]][:12])
    print(f"jyproof: {equal} of {total} snapshots equal in every pixel ({total * 240 * 256} pixels compared)")
    json.dump(rep, open(argv[1], "w"), indent=0)


if __name__ == "__main__":
    main(sys.argv)
