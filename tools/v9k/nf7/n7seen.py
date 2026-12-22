#!/usr/bin/env python3
"""n7seen.py (nf7, 2026-12-19): what a player sees of a course of round 5, picture after picture: things that blink, strips that are missing, people who
vanish or come out of nothing.

    n7seen.py RUN ROM [--blink PIXELS] [--lost] [--gone] [--sheet OUT.png] [--pics A-B]

RUN, ROM: as tools/v9k/nf4/n4chk.py's. Every picture of the run is drawn by the model as the V9990 shows it (16 sprites a line; n4chk.py proves the model
by the sprite tables of every picture and the pixels of every Nth one), and once more without that limit.
  --blink N  holes: places where a picture (or two in a row) shows the wall or another colour while the pictures before and after are equal there and show
             somebody or something, the camera's step taken out: N pixels or more in one clump (default 40). Who stands there is told; his own blink (a
             new life), the green of a hit, muzzle flashes, bullets and explosions are counted apart. (What only passes over the wall is no hole.)
  --lost     what the limit takes, in pixels that would be seen: by object, the share of its seen pixels that is missing; episodes in a row
  --gone     a body of 150 seen pixels or more, away from the window's sides, of whose kind nothing stands within 40 px in the next picture (gone) or in
             the one before (out of nothing)
Exit 1 when --blink finds a clump that nothing explains."""
import collections
import sys
import zlib
from pathlib import Path

import numpy as np

K = Path(__file__).resolve().parents[3]
for d in ("tools/v9k/nf4",):
    sys.path.insert(0, str(K / d))
import n4chk  # noqa: E402

FIRE = {"EBD", "EBF", "SPARK", "EB_", "FB", "FBF", "FBF2", "GR_", "SH_", "W1_", "W2", "W3", "$0E", "BLAST", "HELP", "MARK"}


def clumps(m):
    """the clumps of a mask: pixels that touch, corners too"""
    left, out = set(zip(*(v.tolist() for v in np.nonzero(m)))), []
    while left:
        edge, one = [left.pop()], []
        while edge:
            y, x = edge.pop()
            one.append((y, x))
            for q in ((y + j, x + i) for j in (-1, 0, 1) for i in (-1, 0, 1)):
                if q in left:
                    left.discard(q)
                    edge.append(q)
        out.append(one)
    return out


class Course:
    def __init__(self, run, rom, span=None):
        self.c = c = n4chk.Check(run, rom)
        c.run(span)
        self.name = c.namer()
        self.ns = sorted(c.done)
        self.kept = collections.OrderedDict()

    def state(self, n):
        c = self.c
        p, cam, objs, blink, _ = c.done[n]
        roof = c.arena(p)
        st = {"cam": list(cam), "objs": objs, "behind": [bool(q[3] & 2) for q in objs], "blink": blink, "text": c.text(p),
              "late": bool((c.next.get(n) or p).b(n4chk.LATE)), "gone": c.gone(n, p), "red": c.red(p), "crate": c.crate.get(n)}
        if roof:
            st["cab"] = cab_of(c, p)
        return st

    def pic(self, n):
        """(the picture at 16 sprites a line, the same without the limit)"""
        if n not in self.kept:
            st = self.state(n)
            a = self.c.d.draw(st, limit=16)
            b = self.c.d.draw(st) if a.count.max() > 16 else a
            self.kept[n] = (a, b)
            while len(self.kept) > 8:
                self.kept.popitem(last=False)
        return self.kept[n]

    def window(self, n):
        return bool(self.c.done[n][0].b(self.c.L["V9_HOLD"]))


def cab_of(c, p):
    """the crane's cab in layer A, as the next picture's bytes leave it (None: it has not come)"""
    vn = c.L["tc_slot"] + 64
    if p.b(c.L["ED_PH"]) >= 2 and p.b(vn) == 1:
        return [p.w(vn + 2), 431, bool(p.b(vn + 14))]
    return None


def shifted(a, d, fill):
    """a (H, W) array of one picture seen from a camera d = (dx, dy) further on"""
    out = np.full_like(a, fill)
    h, w = a.shape[:2]
    dx, dy = d
    ys, xs = slice(max(0, dy), min(h, h + dy)), slice(max(0, dx), min(w, w + dx))
    yd, xd = slice(max(0, -dy), min(h, h - dy)), slice(max(0, -dx), min(w, w - dx))
    out[yd, xd] = a[ys, xs]
    return out


def who_at(course, n, mask):
    """the objects of picture n under a mask, the most pixels first"""
    a, _ = course.pic(n)
    objs = course.c.done[n][2]
    k = collections.Counter(a.who[mask].tolist())
    out = []
    for w, v in k.most_common(4):
        if v * 8 < mask.sum():
            continue
        out.append("HUD" if w == n4chk.v9pic5.HUD else "flight" if w == -1 else "wall" if w <= 0 else course.name(objs[w - 1]) + ("*" if objs[w - 1][3] & 1 else ""))
    return out


def kinds(course, n, who):
    """a number for the kind of who stands at each pixel of picture n (0: the wall, a flight, the HUD)"""
    k = np.zeros(1001, np.int64)
    for i, q in enumerate(course.c.done[n][2]):
        k[i + 1] = zlib.crc32(course.name(q).encode())
    return k[np.clip(who, 0, 1000)]


def blinks(course, least):
    out = []
    ns = [n for n in course.ns if not course.window(n)]
    for gap in (2, 3):
        for a, z in zip(ns, ns[gap:]):
            if z - a != gap:
                continue
            ca, cz = course.c.done[a][1], course.c.done[z][1]
            pa, pz = course.pic(a)[0], course.pic(z)[0]
            sz = shifted(pz.rgb, (ca[0] - cz[0], ca[1] - cz[1]), 255)
            wz = shifted(pz.who, (ca[0] - cz[0], ca[1] - cz[1]), n4chk.v9pic5.HUD)
            same = (pa.rgb == sz).all(2) & (pa.who != n4chk.v9pic5.HUD) & (wz != n4chk.v9pic5.HUD)
            diff = same.copy()
            for m in range(a + 1, z):
                cm = course.c.done[m][1]
                pm = course.pic(m)[0]
                sm = shifted(pm.rgb, (ca[0] - cm[0], ca[1] - cm[1]), 255)
                wm = shifted(pm.who, (ca[0] - cm[0], ca[1] - cm[1]), n4chk.v9pic5.HUD)
                diff &= (sm != pa.rgb).any(2) & (wm != n4chk.v9pic5.HUD)
            diff &= (pa.who > 0) & (wz > 0)                 # somebody before and after
            for m in range(a + 1, z):                       # between: the wall, a flight, or the same thing in another colour
                cm = course.c.done[m][1]
                wm = shifted(course.pic(m)[0].who, (ca[0] - cm[0], ca[1] - cm[1]), n4chk.v9pic5.HUD)
                sm = shifted(course.pic(m)[0].rgb, (ca[0] - cm[0], ca[1] - cm[1]), 255)
                far = np.abs(sm.astype(int) - pa.rgb).sum(2) > 150       # (a slab's chequered grain moves by a pixel: no hole)
                diff &= (wm <= 0) | (kinds(course, m, wm) == kinds(course, a, pa.who)) & far
            if diff.sum() < least:
                continue
            for one in clumps(diff):
                size = len(one)
                if size < least:
                    continue
                m = np.zeros_like(diff)
                ys, xs = np.array(one).T
                m[ys, xs] = True
                mid = a + 1
                cm = course.c.done[mid][1]
                there = shifted(m, (cm[0] - ca[0], cm[1] - ca[1]), False)
                out.append((a, gap, int(size), (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())), who_at(course, a, m), who_at(course, mid, there)))
    return out


def explained(b):
    """why a clump came and went: his new life's blink, a flash, fire"""
    _, _, _, _, a, m = b
    names = [w.rstrip("*") for w in a + m]
    if any(w.endswith("*") for w in a + m):
        return "green"
    if names and all(w in FIRE or w in ("wall", "flight") for w in names) and any(w in FIRE for w in names):
        return "fire"
    return ""


def lost(course):
    """{n: [(object's index, name, pixels missing, pixels it would show)]}"""
    out = {}
    for n in course.ns:
        if course.window(n):
            continue
        a, b = course.pic(n)
        if a is b:
            continue
        miss = (a.who != b.who) & (b.who > 0)
        if not miss.any():
            continue
        objs, row = course.c.done[n][2], []
        for w, k in collections.Counter(b.who[miss].tolist()).items():
            ys, xs = np.nonzero(miss & (b.who == w))
            row.append((w - 1, course.name(objs[w - 1]), k, int((b.who == w).sum()), tuple(objs[w - 1][1:3]), (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))))
        out[n] = row
    return out


def episodes(table, reach=3):
    """rows of --lost joined over pictures: [(name, [(n, pixels, seen, place, box)])]"""
    live, done = [], []
    for n in sorted(table):
        for i, nm, k, seen, at, box in table[n]:
            for e in live:
                m, _, _, b, _ = e[1][-1]
                if e[0] == nm and 0 < n - m <= reach and abs(b[0] - at[0]) < 24 and abs(b[1] - at[1]) < 24:
                    e[1].append((n, k, seen, at, box))
                    break
            else:
                live.append((nm, [(n, k, seen, at, box)]))
        for e in live[:]:
            if n - e[1][-1][0] > reach:
                live.remove(e)
                done.append(e)
    return done + live


def bodies(course, n):
    a, _ = course.pic(n)
    objs = course.c.done[n][2]
    cnt = np.bincount(a.who[a.who > 0].ravel(), minlength=len(objs) + 1)
    return [(course.name(q), q[1], q[2], int(cnt[i + 1])) for i, q in enumerate(objs)]


def once(course):
    """things drawn in a picture, not in the next, and again in the one after (or left out of two): [(picture, kind, place, pixels)]"""
    out, ns = [], [n for n in course.ns if not course.window(n)]
    near = lambda q, r, d: q[0] == r[0] and abs(q[1] - r[1]) <= d and abs(q[2] - r[2]) <= d                  # noqa: E731
    kept = {}
    for n in ns:
        kept[n] = bodies(course, n)
        kept.pop(n - 4, None)
        for gap in (2, 3):
            if n - gap not in kept or any(m not in kept for m in range(n - gap, n)):
                continue
            for q in kept[n - gap]:
                if q[3] < 60 or q[0] in FIRE:
                    continue
                if any(near(q, r, 12) and r[3] >= 60 for r in kept[n]) and not any(near(q, r, 24) and r[3] for m in range(n - gap + 1, n) for r in kept[m]):
                    out.append((n - gap + 1, gap - 1, *q))
    return out


def gone(course):
    out, ns = [], [n for n in course.ns if not course.window(n)]
    for a, b in zip(ns, ns[1:]):
        if b - a != 1:
            continue
        A, B = bodies(course, a), bodies(course, b)
        ca, cb = course.c.done[a][1], course.c.done[b][1]
        for what, P, Q, cam in (("gone", A, B, ca), ("out of nothing", B, A, cb)):
            for nm, x, y, k in P:
                if nm in FIRE or k < 150 or nm == "RoboCop" or nm == "ROBO3":
                    continue
                if not 24 <= x - cam[0] < 232:
                    continue
                if not any(m == nm and abs(u - x) <= 40 and abs(v - y) <= 40 for m, u, v, _ in Q):
                    out.append((b, what, nm, x, y, x - cam[0], y - cam[1] - 36, k))
    return out


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    opt = lambda k, d=None: argv[argv.index(k) + 1] if k in argv else d                                      # noqa: E731
    span = opt("--pics")
    c = Course(argv[1], argv[2], tuple(int(v) for v in span.split("-")) if span else None)
    name, bad = Path(argv[1]).name, 0
    print(f"{name}: {len(c.ns)} pictures; {c.c.gate()}" + (f"; WRONG {dict(c.c.err)}" if c.c.err else ""))
    if "--blink" in argv:
        bl = blinks(c, int(opt("--blink", 40)))
        why = collections.Counter(explained(b) for b in bl)
        print(f"  blink: {len(bl)} clumps; green {why['green']}, fire {why['fire']}, others {why['']}")
        on = once(c)
        his = [q for q in on if q[2] in ("RoboCop", "ROBO3")]
        print(f"  left out of a picture or two, there before and after: {len(on)}, himself {len(his)} (a new life's blink)")
        for q in on:
            if q not in his:
                bad += 1
                print(f"    picture {q[0]} ({q[1]}): {q[2]} at ({q[3]},{q[4]}), {q[5]} px")
        for b in bl:
            if not explained(b):
                bad += 1
                print(f"    picture {b[0] + 1}{'-' + str(b[0] + b[1] - 1) if b[1] > 2 else ''}: {b[2]} px at {b[3]}: {b[4]} -> {b[5]}")
    if "--lost" in argv:
        t = lost(c)
        ep = episodes(t)
        ep.sort(key=lambda e: -sum(q[1] for q in e[1]))
        print(f"  lost: {len(t)} pictures with a seen pixel missing ({100 * len(t) / max(1, len(c.ns)):.1f} %), {len(ep)} episodes")
        for nm, v in ep[:int(opt("--show", 25))]:
            z = max(v, key=lambda q: q[1] / max(1, q[2]))
            print(f"    {v[0][0]}-{v[-1][0]} {nm} at {z[3]}: {len(v)} pictures, at most {z[1]} of its {z[2]} seen pixels ({100 * z[1] // max(1, z[2])} %) at {z[4]}")
    if "--gone" in argv:
        g = gone(c)
        print(f"  gone or out of nothing: {len(g)}")
        for q in g:
            print(f"    picture {q[0]} {q[1]}: {q[2]} ({q[3]},{q[4]}) window ({q[5]},{q[6]}), {q[7]} px")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
