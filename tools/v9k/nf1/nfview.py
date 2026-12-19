#!/usr/bin/env python3
"""nfview.py: what part of map 3's world the window shows, frame by frame (section a of step nf1's survey; 2026-12-19).

    nfview.py RUN [RUN ...]

On every frame with a logic tick of play (the layers' registers as written, v9k_scroll.txt), layout A's window (raster lines
36-247):
1. the plan's section 3.2 (one name table of 64 rows a column: y / 8 mod 64): the frames that show a place with x under 1,024
   above y 512, or with x from 1,024 on below y 767, with the rows that would collide; the window's lowest and highest lines by
   the camera's x;
2. the camera's y by the floor he stands on (his state 0 and y unchanged for 8 ticks): its range, its resting places;
3. the camera's speed: the largest step a frame and a tick in x and y, by stretch and on the flights, up and down, and the ticks
   from a flight's foot to its top;
4. the sky (the empty part of the layer above the top floor): the first frame it shows, the camera's places with sky in view;
5. the layer itself: the tile RAM's words are not logged; the runs' proof (jyproof.py) rebuilds every snapshot from the block
   map of the ROM, so no cell changes in play; the palette RAM's writes in play (jy_pal.txt) and the priority register's."""
import collections
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nfcom import J, L  # noqa: E402

FLOORS = [992, 880, 752, 624, 496, 480]


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    tot = collections.Counter()
    low = {}
    rest = collections.defaultdict(collections.Counter)
    span = collections.defaultdict(lambda: [9999, -1])
    step = collections.defaultdict(int)
    w = J.world("front")[0]
    sky_first = {}
    sky_at = [9999, -1, 9999, -1]
    climbs = []
    for name in argv[1:]:
        run = J.Run(name)
        tr = run.trace
        ok = np.array([t in tr and t >= 0 for t in run.ftick])
        fx, fy = run.fx, run.fy
        for i in np.nonzero(ok)[0]:
            x0, y0 = int(fx[i]), int(fy[i]) + J.WIN0
            x1, y1 = x0 + 255, y0 + J.WINH - 1
            tot["frames"] += 1
            if x0 < 1024 and y0 < 512:
                tot["left part above 512"] += 1
                w0 = w[y0:512, x0:1024]
                tot["  of them with a picture there"] += bool((w0 >= 0).any())
            if x1 >= 1024 and y1 > 767:
                tot["right part below 767"] += 1
                w0 = w[768:y1 + 1, 1024:x1 + 1]
                tot["  of them with a picture there "] += bool((w0 >= 0).any())
            k = x0 // 64 * 64
            a = low.setdefault(k, [9999, -1])
            a[0], a[1] = min(a[0], y0), max(a[1], y1)
        # the floors
        ts = sorted(tr)
        for i, t in enumerate(ts):
            q = tr[t]
            if q["st"] == 0 and q["y"] in FLOORS and i >= 8 and all(tr[ts[i - j]]["y"] == q["y"] for j in range(8)):
                key = (q["y"], "left" if q["x"] < 768 else "right")
                rest[key][q["cy"]] += 1
                span[key][0], span[key][1] = min(span[key][0], q["cy"]), max(span[key][1], q["cy"])
        for a, b in zip(ts, ts[1:]):
            if b - a == 1:
                s = L.stretch(tr[b])
                step[s, "x", "tick"] = max(step[s, "x", "tick"], abs(tr[b]["cx"] - tr[a]["cx"]))
                step[s, "y up", "tick"] = max(step[s, "y up", "tick"], tr[a]["cy"] - tr[b]["cy"])
                step[s, "y down", "tick"] = max(step[s, "y down", "tick"], tr[b]["cy"] - tr[a]["cy"])
        idx = np.nonzero(ok)[0]
        for i, j in zip(idx, idx[1:]):
            if j == i + 1 and abs(int(fy[j]) - int(fy[i])) < 64 and abs(int(fx[j]) - int(fx[i])) < 64:
                s = L.stretch(tr[int(run.ftick[j])])
                step[s, "x", "frame"] = max(step[s, "x", "frame"], abs(int(fx[j]) - int(fx[i])))
                step[s, "y up", "frame"] = max(step[s, "y up", "frame"], int(fy[i]) - int(fy[j]))
                step[s, "y down", "frame"] = max(step[s, "y down", "frame"], int(fy[j]) - int(fy[i]))
        # the sky: the world above the top street's walls, x >= 1024, y under 368 (the plan's figure), checked here
        for i in idx:
            x0, y0 = int(fx[i]), int(fy[i]) + J.WIN0
            if x0 + 255 >= 1024 and y0 < 368:
                sky_first.setdefault(name, (int(run.ftick[i]), x0, int(fy[i])))
                sky_at = [min(sky_at[0], x0), max(sky_at[1], x0), min(sky_at[2], int(fy[i])), max(sky_at[3], int(fy[i]))]
        # the climbs: from the last standing tick at a floor to the first at the next
        last = None
        for t in ts:
            q = tr[t]
            if q["y"] in FLOORS and q["st"] == 0:
                if last and last[1] != q["y"] and t - last[0] > 20 and {last[1], q["y"]} != {496, 480}:
                    climbs.append((name, last[0], t, last[1], q["y"], tr[last[0]]["cy"], q["cy"]))
                last = (t, q["y"])
    print("1.", dict(tot))
    print("   the window's lines by the camera's x (64 px a column): " + "; ".join(f"{k}: {a}-{b}" for k, (a, b) in sorted(low.items())))
    print("2. the camera's y while he stands on a floor (y, side): range; the places and their ticks")
    for k in sorted(rest, reverse=True):
        print(f"   {k}: {span[k][0]}-{span[k][1]}; " + ", ".join(f"{a}: {n}" for a, n in rest[k].most_common(6)))
    print("3. the camera's largest steps, by stretch:")
    for s, _ in L.STRETCH:
        print(f"   {s}: " + ", ".join(f"{a} {step[s, a, b]} a {b}" for b in ("tick", "frame") for a in ("x", "y up", "y down")))
    by = collections.defaultdict(list)
    for n, a, b, y0, y1, c0, c1 in climbs:
        by[y0, y1].append((b - a, c0, c1, n, a))
    for k in sorted(by, reverse=True):
        v = by[k]
        print(f"   from the floor at {k[0]} to {k[1]}: {len(v)} times, ticks {min(x[0] for x in v)}-{max(x[0] for x in v)}; the camera {sorted({(x[1], x[2]) for x in v})}; "
              f"the first {v[0][3]} tick {v[0][4]}")
    print("4. the sky first in view (tick, camera's x, register y):", sky_first)
    print("   the camera's places with it in view: x %d-%d, register y %d-%d" % tuple(sky_at))
    print("5. the palette RAM in play:")
    for name in argv[1:]:
        ln = [x.split() for x in open(J.RUNS / name / "jy_pal.txt") if x[0] != "#"]
        pl = [x for x in ln if x[0] != "P" and int(x[1]) >= 1]
        pr = [x for x in ln if x[0] == "P"]
        chg = [x for x in pl if int(x[3])]
        print(f"   {name}: {len(pl)} frames with writes from tick 1 on, {len(chg)} of them change a word "
              + (str([' '.join(x) for x in chg[:4]]) if chg else "") + f"; the priority register's changes {[' '.join(x) for x in pr][:4]}")


if __name__ == "__main__":
    main(sys.argv)
