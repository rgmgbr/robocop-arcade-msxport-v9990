#!/usr/bin/env python3
"""n4win.py (nf4, 2026-12-19): every frame of round 5's windows at his deaths: only the play's own picture and black.

    n4win.py RUN ROM [NAME ...] [--sheet OUT.png]

RUN: a run of tools/v9k/nf4/n4deaths.tcl (j4.bin, bn_log.txt, NAME.jyb); ROM: its prefix. tools/v9k/jy8/j8win.py's check (what is asked of the
frames before, of the closing, the black and the opening stands there) with round 5's model: tools/v9k/nf4/n4chk.py's list of the picture, its
camera, what stands behind a flight, the flight that stands late, by nf3's pictures."""
import sys
from pathlib import Path

K = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(K / "tools/v9k" / d) for d in ("jy8", "nf4")]
import j8win as W  # noqa: E402
import n4chk as C  # noqa: E402


class Model:
    def __init__(self, run, rom, span=None):
        self.c = C.Check(run, rom)
        self.c.run(span)
        self.kept = {}

    def __call__(self, n):
        if n not in self.kept:
            c = self.c
            if n not in c.done:
                return None
            p, cam, objs, blink, left = c.done[n]
            c.arena(p)
            st = {"cam": list(cam), "objs": objs, "behind": [bool(q[3] & 2) for q in objs], "blink": blink, "text": c.text(p),
                  "late": bool((c.next.get(n) or p).b(C.LATE)), "gone": c.gone(n, p), "red": c.red(p), "crate": c.crate.get(n)}
            self.kept = {n: (c.d.draw(st, limit=16).rgb.astype(int) + 4) * 31 // 255}
        return self.kept[n]


if __name__ == "__main__":
    W.Model = Model
    sys.exit(W.main(sys.argv))
