#!/usr/bin/env python3
"""Two films (tools/v9k/eq2/eyes.tcl) of the same keys on two builds, laid side by side picture by picture (eq2v, 2026-12-22): what did a change of the program change on the screen?

    beside.py OLD NEW [--from T] [--to T] [--out OUT.png]      OLD, NEW: the runs' folders; T: seconds of NEW

Each picture of NEW is held against OLD's pictures of the same place in the game: the same round, the same count of screens put on since the power-on, the game's tick within one (in the front, which has no ticks: the time
since the screen came on, within four frames; there a picture that OLD's front shows at any time is the same), and of those the one with the most dots alike. So a picture that comes a frame sooner or later, or stands a frame longer, is no difference; a colour, a cell or a line that OLD never
shows there is one. The test's number (top left) is left out. Printed: the pictures by round, then what differs in groups (their times in both films, the most dots, the box round them, the commonest changes of colour);
--out draws the biggest picture of each of the first twelve groups: OLD's, NEW's, the dots that differ.

look.py finds what is wrong by itself; this finds what is new, whatever it is. The pink bar under round 5's closing (a build on the way to test ROM 61) is none of look.py's kinds: a blind's colour that was wrong all the time it was shown."""
import sys
import zlib
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
from film import H, W, Film, png, to_rgb  # noqa: E402
from look import place  # noqa: E402

NUMBER = (0, 0, 25, 9)                      # the test's number: x0, y0, x1, y1
FRONT = 4                                   # frames that the front's pictures may be off


def pictures(run, t0=0.0, t1=1e9):
    """every picture that is not the one before it: (key, time, crc, the dots packed); the key is (round, screens put on, tick or None, frames since the screen came on)"""
    ons, since, on = 0, 0, False
    for fr in Film(Path(run) / "ey.bin").frames(amid=False):
        if fr.on and not on:
            ons, since = ons + 1, fr.n
        fresh = fr.fresh or fr.on != on
        on = fr.on
        if not fr.on or not fresh or not t0 <= fr.t < t1:
            continue
        p = fr.rgb.astype(np.uint16)        # (a copy)
        x0, y0, x1, y1 = NUMBER
        p[y0:y1, x0:x1] = 0
        b = p.tobytes()
        s = fr.s
        yield (place(s), ons, s["tick"] if s["round"] else None, fr.n - since), fr.t, zlib.crc32(b), zlib.compress(b, 1)


def dots(z):
    return np.frombuffer(zlib.decompress(z), np.uint16).reshape(H, W)


def beside(old, new, t0=0.0, t1=1e9):
    """count: round -> Counter(same, differ, alone); events: (NEW's time, OLD's time or None, dots, box, colours, OLD's and NEW's pictures packed, round)"""
    by, front = defaultdict(list), set()
    for (at, ons, tick, since), t, crc, z in pictures(old):
        by[(at, ons, tick if tick is not None else since)].append((t, crc, z))
        if tick is None:
            front.add(crc)
    count, events = defaultdict(Counter), []
    for (at, ons, tick, since), t, crc, z in pictures(new, t0, t1):
        near = range(tick - 1, tick + 2) if tick is not None else range(since - FRONT, since + FRONT + 1)
        l = [x for k in near for x in by.get((at, ons, k), [])]
        if any(x[1] == crc for x in l) or tick is None and crc in front:
            count[at]["same"] += 1
            continue
        if not l:
            count[at]["alone"] += 1
            events.append((t, None, W * H, (0, 0, W, H), (), None, z, at))
            continue
        p = dots(z)
        n, i = min((int((dots(x[2]) != p).sum()), i) for i, x in enumerate(l))
        q = dots(l[i][2])
        d = q != p
        ys, xs = np.nonzero(d)
        count[at]["differ"] += 1
        events.append((t, l[i][0], n, (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1), Counter(zip(q[d].tolist(), p[d].tolist())).most_common(4), l[i][2], z, at))
    return count, events


def groups(events, gap=0.5):
    """what comes in one piece: the same round, less than GAP seconds between two of them, a partner or none"""
    g = []
    for e in events:
        if g and e[7] == g[-1][-1][7] and e[0] - g[-1][-1][0] < gap and (e[1] is None) == (g[-1][-1][1] is None):
            g[-1].append(e)
        else:
            g.append([e])
    return g


def colour(c):
    return "(%d,%d,%d)" % (c >> 10, c >> 5 & 31, c & 31)


def main(argv):
    opt = dict(zip(argv[2::2], argv[3::2]))
    old, new = argv[:2]
    count, events = beside(old, new, float(opt.get("--from", 0)), float(opt.get("--to", 1e9)))
    for at, c in count.items():
        print(f"round {at}: {sum(c.values())} pictures; the same dot for dot {c['same']}, differ {c['differ']}, with no partner {c['alone']}")
    gs = groups(events)
    for g in gs:
        m = max(g, key=lambda e: e[2])
        if m[1] is None:
            print(f"  round {m[7]}: {g[0][0]:.3f}-{g[-1][0]:.3f} s: {len(g)} pictures with no partner")
            continue
        box = tuple(f(e[3][i] for e in g) for i, f in enumerate((min, min, max, max)))
        print(f"  round {m[7]}: {g[0][0]:.3f}-{g[-1][0]:.3f} s ({len(g)} pictures), the most {m[2]} dots at {m[0]:.3f} s (the old film's {m[1]:.3f} s), in {box}: "
              + ", ".join(f"{colour(a)} -> {colour(b)} {n}" for (a, b), n in m[4]))
    if "--out" in opt:
        pics, names = [], []
        for g in sorted((g for g in gs if g[0][1] is not None), key=lambda g: -max(e[2] for e in g))[:12]:
            m = max(g, key=lambda e: e[2])
            p, q = dots(m[5]), dots(m[6])
            d = to_rgb(q) // 4
            d[p != q] = 255
            pics += [to_rgb(p), to_rgb(q), d]
            names += [f"old {m[1]:.3f} s, round {m[7]}", f"new {m[0]:.3f} s", f"{m[2]} dots"]
        if pics:
            png(pics, opt["--out"], 3, names=names)
            print(opt["--out"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
