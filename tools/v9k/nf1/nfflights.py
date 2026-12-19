#!/usr/bin/env python3
"""nfflights.py: where map 3's big still pieces stand in the world, and which slab, clamp or explosion is over which flight, by
spawn record (sections a and b of step nf1's survey; 2026-12-19).

    nfflights.py RUN [RUN ...]

1. The six flights $0A, the rail $15 and the bar $11 at its full length: the box of their cells in world pixels (from the
   sprite lists and the camera), their opaque pixels, the 8 x 8 and 16 x 16 cells with a pixel, and the pairs that overlap.
   The cab $16, the ball $14 and each clamp's frame: the box about the object's place.
2. For each slab and clamp record that crosses a flight: over or under it in each run (the arcade's order is the slots')."""
import collections
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nfcom import J  # noqa: E402

BIG = (0x0A, 0x15, 0x11)
ABOUT = (0x16, 0x14, 0x13, 0x12, 0x11)


def records(name):
    """{(slot, first tick): record}: what timeline.txt says of the spawns."""
    out = collections.defaultdict(list)
    for ln in open(J.RUNS / name / "timeline.txt"):
        m = re.match(r"(\d+)\t.*\tspawn\trecord (\d+) \(\$\w+\) (\$\w+) v(\d+) at \((-?\d+), (-?\d+)\) trigger .*? slot (\d+)", ln)
        if m:
            out[int(m[7])].append((int(m[1]), int(m[2]), int(m[3][1:], 16)))
    return out


def rec_of(recs, slot, tick, typ):
    best = None
    for t, r, ty in recs.get(slot, ()):
        if t <= tick and ty == typ:
            best = r
    return best


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    place, pix, seen = {}, collections.defaultdict(dict), collections.Counter()
    about = {}
    cross = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0]))
    cells = J.cells()
    for name in argv[1:]:
        run = J.Run(name)
        tr, recs = run.trace, records(name)
        for t in sorted(run.ticks):
            if t not in tr or t not in run.own:
                continue
            q, (_, own) = tr[t], run.own[t]
            lst = J.spr_cells(run.ticks[t][2], own)
            got = collections.defaultdict(list)
            for code, pal, fx, fy, x, y, _e, ow in lst:
                if ow and ow[0] == "o":
                    got[int(ow[1:])].append((code, pal, fx, fy, x, y))
            boxes = {}
            for slot, cs in got.items():
                o = q["objs"].get(slot)
                if o is None:
                    continue
                r = rec_of(recs, slot, t, o["type"])
                xs, ys = [c[4] for c in cs], [c[5] for c in cs]
                boxes[slot] = (min(xs), min(ys), max(xs) + 16, max(ys) + 16)
                if o["type"] in BIG and r is not None and (o["type"] != 0x11 or o["frame"] == 5):
                    for c in cs:
                        wx, wy = c[4] + q["cx"], c[5] + q["cy"]
                        pix[o["type"], r][wx, wy] = (c[0], c[1], c[2], c[3])
                        seen[o["type"], r, wx, wy] += 1
                    place[o["type"], r] = (o["x"], o["y"], o["v"], o["frame"])
                if o["type"] in ABOUT and o["flash"] in ("00", "0"):
                    key = (o["type"], o["v"], o["frame"])
                    if len(cs) > len(about.get(key, ())):       # the tick with the most of its cells, in the arcade's order
                        about[key] = [((c[4] + q["cx"] - o["x"], c[5] + q["cy"] - o["y"]), c[:4]) for c in cs]
            fl = [(s, b) for s, b in boxes.items() if q["objs"][s]["type"] == 0x0A]
            for s, b in boxes.items():
                o = q["objs"][s]
                if o["type"] not in (0x12, 0x13):
                    continue
                for fs, fb in fl:
                    if b[0] < fb[2] and fb[0] < b[2] and b[1] < fb[3] and fb[1] < b[3]:
                        key = (rec_of(recs, fs, t, 0x0A), hex(o["type"]), rec_of(recs, s, t, o["type"]))
                        cross[key][name][0 if s > fs else 1] += 1

    def draw(cs):
        cs = list(cs.items()) if isinstance(cs, dict) else cs
        x0, y0 = min(x for (x, _), _ in cs), min(y for (_, y), _ in cs)
        x1, y1 = max(x for (x, _), _ in cs) + 16, max(y for (_, y), _ in cs) + 16
        pic = np.zeros((y1 - y0, x1 - x0), np.int64)
        for (x, y), (code, pal, fx, fy) in cs:
            p = J.V.cell_pens(cells, code, fx, fy)
            pic[y - y0:y - y0 + 16, x - x0:x - x0 + 16] = np.where(p > 0, pal * 16 + p, pic[y - y0:y - y0 + 16, x - x0:x - x0 + 16])
        yy, xx = np.nonzero(pic)
        tight = (x0 + int(xx.min()), y0 + int(yy.min()), x0 + int(xx.max()) + 1, y0 + int(yy.max()) + 1)
        return pic, (x0, y0, x1, y1), tight

    for (typ, r), cs in pix.items():                # a cell seen on a few ticks only is another object's (jy_own's slips)
        for at in [a for a in cs if seen[(typ, r) + a] < 10]:
            del cs[at]
    pics = {}
    print("piece | record | its place | variant, frame | the cells' box in the world (x0, y0, x1, y1) | the pixels' box | opaque pixels | 8 x 8 world cells with a pixel | 16 x 16 cells drawn")
    for key in sorted(pix):
        pic, box, tight = draw(pix[key])
        pics[key] = (pic, box)
        ox, oy = box[0] % 8, box[1] % 8
        pad = np.pad(pic, ((oy, (-pic.shape[0] - oy) % 8), (ox, (-pic.shape[1] - ox) % 8)))
        n8 = int((pad.reshape(pad.shape[0] // 8, 8, pad.shape[1] // 8, 8).max((1, 3)) > 0).sum())
        x, y, v, f = place[key]
        print(f"{J.TYPES[key[0]]} | {key[1]} | ({x}, {y}) | v{v}, frame {f} | {box} | {tight} | {int((pic > 0).sum())} | {n8} | {len(pix[key])}")
    print("the pieces that overlap (pixels of both):")
    ks = [k for k in sorted(pics) if k[0] == 0x0A]
    none = True
    for i, a in enumerate(ks):
        for b in ks[i + 1:]:
            (pa, ba), (pb, bb) = pics[a], pics[b]
            x0, y0, x1, y1 = max(ba[0], bb[0]), max(ba[1], bb[1]), min(ba[2], bb[2]), min(ba[3], bb[3])
            if x0 < x1 and y0 < y1:
                n = int(((pa[y0 - ba[1]:y1 - ba[1], x0 - ba[0]:x1 - ba[0]] > 0) & (pb[y0 - bb[1]:y1 - bb[1], x0 - bb[0]:x1 - bb[0]] > 0)).sum())
                none = False
                print(f"   records {a[1]} and {b[1]}: boxes ({x0}, {y0})-({x1}, {y1}), {n} pixels")
    if none:
        print("   none")
    print("about the object's place: type, variant, frame | cells' box | pixels' box | opaque pixels")
    for key in sorted(about):
        pic, box, tight = draw(about[key])
        print(f"{J.TYPES[key[0]]} v{key[1]} frame {key[2]} | {box} | {tight} | {int((pic > 0).sum())}")
    print("\nflight's record | crossed by (type, record) | ticks over / under in each run (boxes that overlap)")
    for key in sorted(cross, key=lambda k: (k[0] if k[0] is not None else -1, k[1], k[2] if k[2] is not None else -1)):
        rs = cross[key]
        over, under = sum(1 for a, b in rs.values() if a and not b), sum(1 for a, b in rs.values() if b and not a)
        print(f"{key[0]} | {key[1]} {key[2]} | over in {over} runs, under in {under}: " + ", ".join(f"{n} {a}/{b}" for n, (a, b) in rs.items()))


if __name__ == "__main__":
    main(sys.argv)
