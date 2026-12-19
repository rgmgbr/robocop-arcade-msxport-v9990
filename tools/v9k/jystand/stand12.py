#!/usr/bin/env python3
"""stand12.py (jystand, 2026-12-18): his deaths on rounds 1 and 2, every frame of two builds side by side.

    stand12.py OLD NEW [--sheet OUT.png] [NAME ...]

OLD, NEW: runs of tools/v9k/jystand/stand12.tcl with the same keys (OLD: a build whose rounds 1 and 2 run test ROM 54's bytes).
1. Each build by itself: every pixel of the closing's frames is black or the last picture's of the play, every pixel of the opening's
   frames black or the open window's (a window's garbage would be neither): "own" counts the others, and how many frames it looked at.
   The opening has some on the lines that open in that very frame, at most four (the scenery's line comes before the sprites' lines
   over it, as test ROM 54's does on these closed rounds). A frame is looked at with the memory of its first line and with that of its
   last one: what is written behind the raster as it goes (round 2's switch at the opening's end) is wrong in one of the two alone.
2. The two side by side, the closing to the first black frame and the opening with the play after it, each from its own start (the
   black between them may be a frame or two longer with him in the opening's picture): the pixels that differ in his own box; those
   outside it where one of the two is black (the window's edge, a line a frame apart) and where neither is.
3. NEW's own: from the opening's first frame to the play's first tick his pose in the RAM (r_body, r_legs, r_torso, r_left) is one, a
   standing one (r_body FFh); and he is in the opening's picture: the pixels of his box that change when his blink takes him away.
--sheet: the open window's last frame before the play: OLD above, NEW below, a column a death. Exit 1 on a fault.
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


def ends(run):
    """{name: the time its opening ended}"""
    return {m[2]: float(m[1]) for m in re.finditer(r"^t ([\d.]+) stand (\S+) open_end", (Path(run) / "bn_log.txt").read_text(), re.M)}


class Run:
    def __init__(self, run, name, end):
        fr = F.burst(Path(run) / f"{name}.jyb")
        self.ram = [Ram(x["m"]) for x in fr]
        self.pic = [F.frame(x)[0] for x in fr]
        self.alt = [p if x["v1"] is x["v0"] else F.draw(x["v1"], x["segs"])[0] for p, x in zip(self.pic, fr)]
        dark = [i for i, p in enumerate(self.pic) if not p.any()]
        self.dark, self.first = dark[0], dark[-1] + 1
        self.play = min([i for i, x in enumerate(fr) if x["t"] > end] + [len(fr) - 1])


    def own(self):
        """(frames, pixels neither black nor the play's last picture's) of the closing; the same of the opening"""
        k = self.dark - 1
        while k > 0:                                    # back to the last frame of the play that the closing stands on
            q = self.pic[k - 1]
            if ((self.pic[k] != q) & self.pic[k].any(2)[..., None]).any():
                break
            k -= 1
        bad = sum(int(((p != self.pic[k]).any(2) & p.any(2)).sum()) for p in self.pic[k:self.dark])
        ref, odd, rows = self.pic[self.play - 1], 0, 0
        for p, q in zip(self.pic[self.first:self.play], self.alt[self.first:self.play]):
            d = (p != ref).any(2) & p.any(2) & (q != ref).any(2) & q.any(2)
            odd += int(d.sum())
            rows = max(rows, int(d.any(1).sum()))
        return (self.dark - k, bad), (self.play - self.first, odd, rows)


def part(a, b, ia, ib, n):
    """n frames of a from ia on beside b's from ib on: [(frame of b, pixels in his box, outside with a black one, outside, their box)]"""
    out = []
    for k in range(n):
        p, q = a.pic[ia + k], b.pic[ib + k]
        d = (p != q).any(2)
        if not d.any():
            continue
        his = np.zeros_like(d)
        for r in (a.ram[ia + k], b.ram[ib + k]):
            x0, y0, x1, y1 = (max(0, v) for v in his_box(r))
            his[y0:y1, x0:x1] = True
        edge = d & ~his & (~p.any(2) | ~q.any(2))
        o = np.argwhere(d & ~his & ~edge)
        out.append((ib + k, int((d & his).sum()), int(edge.sum()), len(o), tuple(int(v) for v in (*o.min(0)[::-1], *o.max(0)[::-1])) if len(o) else None))
    return out


def main(argv):
    sheet = None
    if "--sheet" in argv:
        i = argv.index("--sheet")
        sheet = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    old, new = Path(argv[1]), Path(argv[2])
    ea, eb = ends(old), ends(new)
    names = argv[3:] or [p.stem for p in sorted(new.glob("*.jyb"), key=lambda p: p.stat().st_mtime)]
    bad, cols = 0, []
    for n in names:
        a, b = Run(old, n, ea[n]), Run(new, n, eb[n])
        parts = [("closing", part(a, b, 0, 0, min(a.dark, b.dark))),
                 ("opening", part(a, b, a.first, b.first, min(len(a.pic) - a.first, len(b.pic) - b.first)))]
        was, now = (sorted({r.ram[i].pose() for i in range(r.first, r.play + 1)}) for r in (a, b))
        full = b.play - 1
        x0, y0, x1, y1 = (max(0, v) for v in his_box(b.ram[full]))
        seen = [max(int((r.pic[r.play - 1][y0:y1, x0:x1] != r.pic[j][y0:y1, x0:x1]).any(2).sum())
                    for j in range(r.play, len(r.pic))) for r in (a, b)]
        own = [a.own(), b.own()]
        ok = len(now) == 1 and now[0][0] == 0xFF and not own[1][0][1] and own[1][1][2] <= 4
        bad += not ok
        print(f"{n}: old {a.dark} + {a.first - a.dark} black + {a.play - a.first} of the opening, new {b.dark} + {b.first - b.dark} + {b.play - b.first}"
              f"; old pose {' '.join('%02X.%02X.%02X.%d' % p for p in was)}, new {' '.join('%02X.%02X.%02X.%d' % p for p in now)}; "
              f"his box changes after it by up to {seen[0]} px, {seen[1]} px{'' if ok else '   LOOK'}")
        print("  own: " + "; ".join(f"{t} closing {c[0]} frames {c[1]} px, opening {o[0]} frames {o[1]} px, {o[2]} lines a frame at most"
                                    for t, (c, o) in zip(("old", "new"), own)))
        for name, p in parts:
            o = [x for x in p if x[3]]
            print(f"  {name}: {len(p)} frames differ, {sum(x[1] for x in p)} px in his box, outside it {sum(x[2] for x in p)} at the window's edge and "
                  f"{sum(x[3] for x in o)} others in {len(o)} frames" + "".join(f"\n    frame {f}: {k} px in {box}" for f, _, _, k, box in o[:6]))
        cols.append((n, a.pic[a.play - 1], b.pic[full]))
    if sheet:
        F.sheet([c[1] for c in cols] + [c[2] for c in cols], [f"old {c[0]}" for c in cols] + [f"new {c[0]}" for c in cols], len(cols), sheet)
    return bad > 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
