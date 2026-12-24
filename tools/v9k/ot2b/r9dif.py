#!/usr/bin/env python3
"""r9dif.py PREFIX RUN [RUN ...] (ot2b, 2026-12-24): what the ROM's list of things and MAME's own differ in on round 9 (or 8: n8n and its like), by kind, tick by tick (r9pix.py --arcade gives the counts alone).

1. The places and pictures: for each thing that stands in one list alone the nearest of its kind in the other one's rest: how far its picture's number, x, y and hit flash are away (the
   ROM's less MAME's), counted; "none": the other list has nobody left of that kind. A lift, its cage and RoboCop on it move with the ROM's tick before they are drawn, MAME's cells are the
   tick before's: 2 dots.
2. The depth: of the things that both lists hold, the dots where another one is in front, by pairs (who is in front in MAME, who in the ROM): in how many ticks (and of these with no line over 16 sprites: elsewhere it is what
   gives way), how many dots, the most in one."""
import argparse
import collections
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(1, str(Path(__file__).resolve().parents[1] / "oc2b"))
if any(a.startswith("n8") for a in sys.argv):                   # (a recording of round 8: that round's check)
    import r8pix as r9pix  # noqa: E402
else:
    import r9pix  # noqa: E402


class Dif(r9pix.Check):
    def begin(self, *a):
        super().begin(*a)
        self.d_off, self.d_offx, self.d_over, self.d_overx, self.d_masks = {}, {}, {}, {}, {}

    def lists(self, t, s, objs):
        super().lists(t, s, objs)
        a, b = ([v for v in map(lambda q: self.d_norm(q, s), w) if v] for w in (s["objs"], objs))
        ca, cb = collections.Counter(a), collections.Counter(b)
        left = collections.defaultdict(lambda: ([], []))
        for k, only in enumerate((ca - cb, cb - ca)):
            for q in only.elements():
                left[self.kind(q[0])][k].append(q)
        for kind, (m, r) in left.items():
            for q in list(r):
                if not m:
                    break
                u = min(m, key=lambda v: (abs(v[1] - q[1]) + abs(v[2] - q[2]), str(v[0]) != str(q[0])))
                m.remove(u)
                r.remove(q)
                n = self.d_num(q[0]) - self.d_num(u[0])
                self.d_count((kind, n, q[1] - u[1], q[2] - u[2], q[3] - u[3]), t, u)
            for q in m:
                self.d_count((kind, "MAME's alone"), t, q)
            for q in r:
                self.d_count((kind, "the ROM's alone"), t, q)
        self.fronts(t, s, a, b, ca & cb)

    def d_count(self, k, t, q):
        self.d_off[k] = self.d_off.get(k, 0) + 1
        self.d_offx.setdefault(k, []).append((t, q))

    def d_num(self, n):
        return int(n.split("+")[1]) if isinstance(n, str) else n

    def d_norm(self, q, s):
        n, dx, dy, (x, y, w, h) = self.alias[q[0], q[3] & 1]    # (r7pix.py lists has filled it)
        x, y = q[1] + x - s["cam"][0], q[2] + y - s["cam"][1] - 36
        return (n, q[1] + dx, q[2] + dy, q[3] & 1) if -w < x < 256 and -h < y < 212 else None

    def d_mask(self, n):
        if n not in self.d_masks:
            a = np.zeros((208, 208), bool)
            for pl, bk, bl, ox, oy in self.d.rec(self.d.number(n)):
                a[144 + oy:160 + oy, 96 + ox:112 + ox] |= self.d.cell(pl) > 0
            ys, xs = np.flatnonzero(a.any(1)), np.flatnonzero(a.any(0))
            self.d_masks[n] = (0, 0, a[:0, :0]) if not len(ys) else (int(xs[0]) - 96, int(ys[0]) - 144, a[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1])
        return self.d_masks[n]

    def fronts(self, t, s, a, b, common):
        tops = []
        for v in (a, b):
            left, top, seq = collections.Counter(common), np.full((212, 256), -1, np.int32), []
            for q in v:
                if left[q]:
                    left[q] -= 1
                    seq.append(q)
            for i in range(len(seq) - 1, -1, -1):
                n, x, y, _ = seq[i]
                ox, oy, w = self.d_mask(n)
                x, y = x + ox - s["cam"][0], y + oy - s["cam"][1] - 36
                y0, y1, x0, x1 = max(0, y), min(212, y + w.shape[0]), max(0, x), min(256, x + w.shape[1])
                if y0 < y1 and x0 < x1:
                    top[y0:y1, x0:x1][w[y0 - y:y1 - y, x0 - x:x1 - x]] = i
            tops.append((seq, top))
        (sa, ta), (sb, tb) = tops
        got = collections.Counter()
        for i, j in zip(*(v[(ta >= 0) | (tb >= 0)] for v in (ta, tb))):
            if sa[i] != sb[j]:
                got[self.kind(sa[i][0]), self.kind(sb[j][0])] += 1
        for k, n in got.items():
            u = self.d_over.setdefault(k, [0, 0, 0, 0])
            u[0] += 1
            u[1] += n
            u[3] += self.res[-1][7] <= 16
            if n > u[2]:
                u[2], self.d_overx[k] = n, t


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prefix")
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--gate", action="store_true")
    ap.add_argument("--most", type=int, default=60)
    z = ap.parse_args()
    for run in z.runs:
        c = Dif(z.prefix)
        c.play(run, 1, None, 1, z.gate, 0, 0, "d" in run or "go" in run, 0, True)
        print(f"{run}: {c.arc['ticks']} ticks; in both lists {sum(c.both.values())}")
        for k, v in sorted(c.d_off.items(), key=lambda q: (q[0][0], -q[1]))[:z.most]:
            print(f"  {k[0]:8s} {str(k[1:]):28s} {v:5d}; first", *c.d_offx[k][:2])
        for k, (n, d, m, f) in sorted(c.d_over.items(), key=lambda q: -q[1][1])[:24]:
            print(f"  in front: MAME {k[0]}, the ROM {k[1]}: {n} ticks ({f} with no full line), {d} dots, the most {m} at tick {c.d_overx[k]}")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
