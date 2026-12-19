#!/usr/bin/env python3
"""c5win.py (nf6, 2026-12-19): every frame of the windows at his deaths at the crane: only the fight's own picture and black.

    c5win.py RUN ROM [NAME ...] [--sheet OUT.png]

RUN: a run of tools/v9k/nf6/c5deaths.tcl (j4.bin, bn_log.txt, NAME.jyb); ROM: its prefix. tools/v9k/nf4/n4win.py with the crane: the cab in layer
A, the chain, the ball, the operator (tools/v9k/nf6/c5chk.py)."""
import sys
from pathlib import Path

K = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(K / "tools/v9k" / d) for d in ("jy8", "nf4", "nf6")]
import j8win as W  # noqa: E402
import n4chk  # noqa: E402
import c5chk as C  # noqa: E402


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
            roof = c.arena(p)
            st = {"cam": list(cam), "objs": objs, "behind": [bool(q[3] & 2) for q in objs], "blink": blink, "text": c.text(p),
                  "late": bool((c.next.get(n) or p).b(n4chk.LATE)), "cab": c.cab(p) if roof else None}
            if hasattr(c, "red"):
                st["red"] = c.red(p)
            self.kept = {n: (c.d.draw(st, limit=16).rgb.astype(int) + 4) * 31 // 255}
        return self.kept[n]


if __name__ == "__main__":
    W.Model = Model
    sys.exit(W.main(sys.argv))
