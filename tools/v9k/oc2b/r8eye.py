#!/usr/bin/env python3
"""r8eye.py PREFIX OUT.png SCALE RUN TICK [TICK ...] (oc2b, 2026-12-23): "the arcade | the ROM" at the same moments, one pair a row, to be looked at by eye.

The run of oc1 (MAME's, by its own keys) is played in the small machine as r8pix.py plays it with --arcade: the crowd's gate off, the rules' chance MAME's, so that both show the same
moment. The left side is the arcade's picture of that tick (tools/v9k/oc3/oc3_pair.py: its layers, its sprites, its text where our window has it), the right side what the V9990 shows of
the ROM (the first frame of the tick's picture). r8eye.py PREFIX --at RUN  prints the camera of every 50th tick, to choose from."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r8pix  # noqa: E402
import oc3_pair  # noqa: E402


class Eye(r8pix.Check):
    want = ()

    def __init__(self, *a, **k):
        self.got, self.cams = {}, {}
        super().__init__(*a, **k)

    def look(self, p, frames):
        super().look(p, frames)
        t = p.tick + 1
        t += r8pix.r7pix.r7cmp.DRAW if t > self.new else 0
        self.cams[t] = (p.w(self.L["cam_x"]) + 256, p.w(self.L["cam_y"]))
        if t in self.want:
            self.got[t] = frames[-1].copy()


def rgb(f):
    c = np.stack([f >> 10, f >> 5 & 31, f & 31], -1).astype(np.uint16)
    return (c * 255 // 31).astype(np.uint8)


def main(argv):
    prefix = argv[0]
    if argv[1] == "--at":
        c = Eye(prefix)
        c.play(argv[2], 1, None, 1, False, 0, 0, False, 0, True)
        print(" ".join(f"{t}:{x},{y}" for t, (x, y) in sorted(c.cams.items()) if t % 50 == 0))
        return
    out, scale, run, ticks = argv[1], int(argv[2]), argv[3], sorted(int(t) for t in argv[4:])
    c = Eye(prefix)
    c.want = set(ticks)
    c.play(run, max(1, ticks[0] - 5), ticks[-1] + 5, 1, False, 0, 0, False, 0, True)
    rows = []
    for t in ticks:
        if t not in c.got:
            near = min(c.cams, key=lambda k: abs(k - t))
            print(f"tick {t}: no picture of its own (the nearest: {near})")
            continue
        a = oc3_pair.two(run, t)[0]
        b = rgb(c.got[t])
        rows.append(np.concatenate([a, np.full((212, 4, 3), 255, np.uint8), b], 1))
        rows.append(np.full((4, 516, 3), 255, np.uint8))
        d = np.abs(a.astype(int) - b.astype(int)).max(-1)
        print(f"tick {t}: camera {c.cams[t]}, {(d > 40).mean():.1%} of the dots over 40 of 255 away from the arcade's")
    from PIL import Image
    im = np.concatenate(rows[:-1]).repeat(scale, 0).repeat(scale, 1)
    Image.fromarray(im).save(out)


if __name__ == "__main__":
    main(sys.argv[1:])
