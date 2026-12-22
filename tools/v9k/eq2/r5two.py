#!/usr/bin/env python3
"""r5two.py (eq2r, 2026-12-22): two builds' films of the same play laid beside each other, picture by picture: what a mend has changed on the screen
beside what it was meant to change, and what it costs in pictures a second.

    r5two.py RUN_A RUN_B [--sheet OUT.png] [--pace] [--all]

RUN_A, RUN_B: two runs with every frame (ey.bin: tools/v9k/eq2/eyes.tcl) of the same course on two ROMs, from r5look.tcl or eyes' own courses; r5_log.txt
is the pilot's log. First the play itself: the logs must be the same tick for tick (else the first tick in which they part is told; from there on the
pictures say nothing). Then each film's row of different pictures (one that stands is one; the build's number in the score line is left out) is laid
beside the other film's by their dots. A picture without a partner goes with the one of the other film, of that stretch, from which it differs least.
Of the dots that differ there, those count whose two colours do not both stand at that place in the other film within six pictures: a letter that comes
a frame later, a shutter a step behind are the pace, no change. Nor is a pair with more than twelve kinds of change (a moment that one build has drawn
and the other has not): counted, told with --all. A kind of change (its commonest pair of colours) in three pictures or fewer of the whole film is seldom:
mostly a hit's flash that one build has caught and the other has not; look at it. Where the rules stand still (a text, a window) a change counts only if
it stands at the same place in more than three pictures: the cursor of a text that is being typed blinks by the clock.
  --sheet    the first picture of each change that counts: A, B, where
  --pace     pictures a second of both, how many frames they stood, and the stretches of 60 ticks in which one of them lost most
Exit 1 when a change counts. Found with it: test ROM 61's first roof (its build p5) closed behind STAGE CLEAR with sixteen pink lines."""
import bisect
import collections
import difflib
import hashlib
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r5film  # noqa: E402

film = r5film.film_of(None)                                     # step eq2v's film.py: beside this file, or where eq2r kept it
FAR = 4000                                                      # dots: more is another moment of the game, not another drawing of the same one
KINDS = 12                                                      # kinds of change in a pair: more is another moment too
SELDOM = 3                                                      # pictures: a kind of change in no more of them does not count
NEAR = 6                                                        # pictures to each side in which a dot's colour may come or go by the pace alone
NUMBER = (8, 24)                                                # the build's number: lines, columns


def dots(fr):
    a = film.to_rgb(fr.rgb).astype("uint32")[:, :256]
    a = a[..., 0] << 16 | a[..., 1] << 8 | a[..., 2]
    a[:NUMBER[0], :NUMBER[1]] = 0
    return a


def rgb(v):
    return int(v) >> 16, int(v) >> 8 & 255, int(v) & 255


def image(a):
    return np.dstack([a >> 16, a >> 8 & 255, a & 255]).astype("uint8")


def log(run):
    """the pilot's log: tick -> its second, tick -> the state without the clocks"""
    t, s = {}, {}
    p = Path(run) / "r5_log.txt"
    for ln in open(p) if p.exists() else ():
        f = ln.split()
        if f and f[0] == "T":
            t[int(f[1])], s[int(f[1])] = float(f[2]), tuple(f[4:])
    return t, s


class Reel:
    """a film's different pictures: rows [first frame's second, tick, hash, frames]; get(i): the dots of one, asked for in rising order"""

    def __init__(self, run):
        self.path, self.rows = Path(run) / "ey.bin", []
        for fr in self.frames():
            h = hashlib.md5(dots(fr).tobytes()).digest()
            if self.rows and self.rows[-1][2] == h:
                self.rows[-1][3] += 1
            else:
                self.rows.append([fr.t, fr.s["tick"], h, 1])
        self.k, self.kept, self.gen = -1, collections.OrderedDict(), self.frames()

    def frames(self):
        return film.Film(self.path).frames(0, 1e9, amid=False)

    def get(self, i):
        while self.k < min(i, len(self.rows) - 1):
            fr = next(self.gen)
            if fr.t >= self.rows[self.k + 1][0] - 1e-6:
                self.k += 1
                self.kept[self.k] = dots(fr)
                if len(self.kept) > 160:
                    self.kept.popitem(last=False)
        return self.kept.get(i)

    def beside(self, i):
        return [p for p in map(self.get, range(max(0, i - NEAR), min(len(self.rows), i + NEAR + 1))) if p is not None]


def pace(name, t, rows):
    a, b = t[min(t)], t[max(t)]
    r = [q for q in rows if a <= q[0] < b]
    n = collections.Counter(min(q[3], 9) for q in r)
    print(f"  {name}: {len(r) / (b - a):.2f} pictures a second; they stood (frames: pictures) " + ", ".join(f"{k}{'+' if k == 9 else ''}: {n[k]}" for k in sorted(n)))
    return [q[0] for q in r]


def main(a):
    if len(a) < 3:
        print(__doc__)
        return 2
    every = "--all" in a
    (ta, sa), (tb, sb) = log(a[1]), log(a[2])
    both = sorted(set(sa) & set(sb))
    part = next((n for n in both if sa[n] != sb[n]), None)
    print(f"A {a[1]}\nB {a[2]}\nthe play: {len(both)} ticks of both, " + ("the same in every tick" if part is None else f"they part at tick {part}: {sa[part]} | {sb[part]}"), flush=True)
    A, B = Reel(a[1]), Reel(a[2])
    ops = difflib.SequenceMatcher(None, [r[2] for r in A.rows], [r[2] for r in B.rows], autojunk=False).get_opcodes()
    told, moment, lone, first = collections.defaultdict(list), 0, [0, 0], {}
    ticks = [r[1] for r in A.rows]
    for o, a0, a1, b0, b1 in ops:
        if o == "equal":
            continue
        if o != "replace":
            lone[0] += a1 - a0
            lone[1] += b1 - b0
            continue
        for i in range(a0, a1):
            t = A.rows[i][0] - A.rows[a0][0] + B.rows[b0][0]
            near = [j for j in range(b0, b1) if abs(B.rows[j][0] - t) < 0.2]
            p, q = A.get(i), {j: B.get(j) for j in near}
            q = {j: v for j, v in q.items() if v is not None}
            if p is None or not q:
                moment += 1
                continue
            j = min(q, key=lambda j: int((p != q[j]).sum()))
            r, d = q[j], p != q[j]
            if not d.any():
                continue
            if d.sum() <= FAR:                                  # (a dot whose colours both stand there in the other film too, a little earlier or later: the pace)
                d[d] = ~(np.any([p[d] == v[d] for v in B.beside(j)], axis=0) & np.any([r[d] == v[d] for v in A.beside(i)], axis=0))
            c = collections.Counter(zip(p[d].tolist(), r[d].tolist()))
            if not c:
                continue
            if (d.sum() > FAR or len(c) > KINDS) and not every:
                moment += 1
                continue
            ys, xs = np.where(d)
            box = (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))
            still = len(set(ticks[max(0, i - 2 * NEAR):i + 2 * NEAR + 1])) == 1
            key = (c.most_common(1)[0][0], box if still else None)
            told[key].append((i, j, int(d.sum()), box, c.most_common(3)))
            if key not in first and len(first) < 200:
                first[key] = (p, r, d)
    count = sorted((k for k in told if len(told[k]) > SELDOM or every), key=lambda k: -len(told[k]))
    seldom = [k for k in told if k not in count and k[1] is None]
    print(f"{len(A.rows)} and {len(B.rows)} different pictures; changes that count: {len(count)}; the pace: {moment} of A have no near partner, {lone[0]} of A and {lone[1]} of B stand alone, "
          f"{sum(len(told[k]) for k in told if k not in count and k[1])} of a text or a window are a step apart")
    for k in count + seldom:
        (x, y), v = k[0], told[k]
        print(f"  {'seldom: ' if k in seldom else ''}{len(v)} pictures, most of it {rgb(x)} -> {rgb(y)}{' at one place' if k[1] else ''}")
        for i, j, n, box, c in v if every else v[:3]:
            print(f"    {A.rows[i][0]:.3f} s, tick {A.rows[i][1]} | {B.rows[j][0]:.3f} s, tick {B.rows[j][1]}: {n} dots, box {box[0]},{box[1]}-{box[2]},{box[3]}: "
                  + "; ".join(f"{rgb(x)} -> {rgb(y)} {m}" for (x, y), m in c))
    if "--pace" in a and ta and tb:
        xa, xb = pace("A", ta, A.rows), pace("B", tb, B.rows)
        low = []
        for n in range(both[0], both[-1] - 60, 60):
            if n in ta and n + 60 in ta and n in tb and n + 60 in tb:
                v = [(bisect.bisect(x, t[n + 60]) - bisect.bisect(x, t[n])) / (t[n + 60] - t[n]) for x, t in ((xa, ta), (xb, tb))]
                low.append((v[1] - v[0], n, v))
        for name, r in (("where B lost most", sorted(low)[:6]), ("where A lost most", sorted(low, reverse=True)[:3])):
            print(f"  {name}: " + ", ".join(f"ticks {n}-{n + 60} A {v[0]:.1f} B {v[1]:.1f}" for _, n, v in r))
    if "--sheet" in a and count:
        from PIL import Image
        bar, r = np.full((212, 4, 3), 90, "uint8"), []
        for x, y, d in [first[k] for k in count if k in first][:10]:
            m = image(y) // 4
            m[d] = (255, 0, 255)
            r.append(np.hstack([image(x), bar, image(y), bar, m]))
        Image.fromarray(np.vstack(r)).save(a[a.index("--sheet") + 1])
    return 1 if count else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
