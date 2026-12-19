#!/usr/bin/env python3
"""stand12.py (jystand, 2026-12-18): his deaths on rounds 1 and 2, every frame of two builds side by side.

    stand12.py OLD NEW [--sheet OUT.png] [NAME ...]

OLD, NEW: runs of tools/v9k/jystand/stand12.tcl with the same keys (OLD: a build whose rounds 1 and 2 run test ROM 54's bytes).
For each window, frame by frame: how many pixels differ and the box they lie in (screen pixels); it must be his own box, and only from
the opening on. Then NEW's own: from the opening on his pose (the RAM of the frame: r_body FFh, a pose of legs and torso) is the one
of the first tick of the new life, and he is drawn in the opening's picture: the pixels of his box there against the scenery's.
--sheet: the frames with the window open, before the play: OLD above, NEW below, a column a death. Exit 1 on a fault.
"""
import re
import sys
from pathlib import Path

import numpy as np

K = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(K / "tools/v9k/jy4"))
import fastp1 as F  # noqa: E402

R = {}


def labels(run):
    """the addresses of his variables (msx/ram.inc, the same in every build)"""
    if not R:
        for ln in (K / "build/rom").glob("game_v9k_test*_d4.labels"):
            for m in re.finditer(r"^(r_body|r_legs|r_torso|r_left|r_state|r_invul|rx|ry|cam_x|cam_y|V9_HOLD|lives):\s+equ\s+\$([0-9a-fA-F]+)",
                                 ln.read_text(), re.M):
                R[m[1]] = int(m[2], 16)
            break
    return R


class Ram:
    def __init__(self, m):
        self.m = m

    def b(self, name, o=0):
        a = labels(None)[name] + o
        return self.m[a] if a < 0x4000 else self.m[0x4000 + a - 0xC000]

    def w(self, name):
        return self.b(name) + 256 * self.b(name, 1)

    def pose(self):
        return tuple(self.b(k) for k in ("r_body", "r_legs", "r_torso", "r_left"))


def his_box(m):
    """his place on the screen: 64 x 80 round his feet's middle (window line = world y - cam_y - 36)"""
    x, y = m.w("rx") - m.w("cam_x") - 256, m.w("ry") - m.w("cam_y") - 36
    x = (x + 32768) % 65536 - 32768
    y = (y + 32768) % 65536 - 32768
    return x - 40, y - 72, x + 40, y + 12


def main(argv):
    sheet = None
    if "--sheet" in argv:
        i = argv.index("--sheet")
        sheet = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    old, new = Path(argv[1]), Path(argv[2])
    names = argv[3:] or [p.stem for p in sorted(new.glob("*.jyb"), key=lambda p: p.stat().st_mtime)]
    bad, cols = 0, []
    for n in names:
        a, b = F.burst(old / f"{n}.jyb"), F.burst(new / f"{n}.jyb")
        ma, mb = [Ram(x["m"]) for x in a], [Ram(x["m"]) for x in b]
        pa, pb = [F.frame(x)[0] for x in a], [F.frame(x)[0] for x in b]
        lit = [int(p.any(2).sum()) for p in pb]
        black = [i for i, v in enumerate(lit) if v == 0]
        first = black[-1] + 1 if black else 0            # the opening's first frame
        hold = [i for i, m in enumerate(mb) if m.b("V9_HOLD")]
        play = hold[-1] + 1 if hold else len(b)          # the play's first frame after the opening
        outside, inside, when = 0, 0, []
        for i in range(min(len(a), len(b))):
            d = (pa[i] != pb[i]).any(2)
            if not d.any():
                continue
            x0, y0, x1, y1 = his_box(mb[i])
            m = np.zeros_like(d)
            m[max(0, y0):max(0, y1), max(0, x0):max(0, x1)] = True
            o = int((d & ~m).sum())
            outside += o
            inside += int((d & m).sum())
            when.append((i, int(d.sum()), o))
        poses = {i: mb[i].pose() for i in range(first, len(b))}
        told = sorted(set(poses[i] for i in range(first, min(play + 1, len(b)))))
        was = sorted(set(ma[i].pose() for i in range(first, min(play + 1, len(a)))))
        full = max(first, play - 2)
        # is he in the opening's picture: his box in the last held frame against the same box two frames after, where he may blink
        x0, y0, x1, y1 = (max(0, v) for v in his_box(mb[full]))
        box = pb[full][y0:y1, x0:x1]
        seen = [int((box != pb[j][y0:y1, x0:x1]).any(2).sum()) for j in range(play, min(play + 8, len(b)))]
        early = [w for w in when if w[0] < first]
        stands = all(p[0] == 0xFF for p in told)
        ok = len(a) == len(b) and not early and stands and len(told) == 1
        bad += not ok
        print(f"{n:8s} frames {len(a)}/{len(b)} black {len(black)} opening {first}-{play - 1} differ {len(when)} frames "
              f"({when[0][0]}-{when[-1][0]}) in his box {inside} px, outside {outside} px" if when else f"{n:8s} frames {len(a)}/{len(b)}: no difference")
        print(f"         old pose {['%02X %02X %02X %d' % p for p in was]} new {['%02X %02X %02X %d' % p for p in told]}; blink after it {seen}"
              f"{'' if ok else '   FAULT'}")
        cols.append((n, pa[min(full, len(a) - 1)], pb[full]))
    if sheet:
        F.sheet([c[1] for c in cols] + [c[2] for c in cols], [f"old {c[0]}" for c in cols] + [f"new {c[0]}" for c in cols], len(cols), sheet)
    return bad > 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
