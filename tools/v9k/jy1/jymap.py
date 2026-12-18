#!/usr/bin/env python3
"""jymap.py: map 4's two tile layers and the camera (section a of step jy1's survey, 2026-12-18).

    jymap.py OUT.json RUN [RUN ...]

1. The layers: the block maps, the box of their blocks, the distinct 16 x 16 tiles and 8 x 8 patterns (each with its
   palette) in the part the camera can show and by stretch, the front's transparent share there.
2. The camera: its place by tick as the locks $FF8FA9 change, its stops, the largest step a frame of each layer, the
   rate of the back's scroll against the camera's (the formula that gives every frame's register value)."""
import collections
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jycom as J  # noqa: E402
import jylines as L  # noqa: E402

V = J.V


def patterns(which, x0, y0, x1, y1):
    """(distinct 16 x 16 tile words, distinct 8 x 8 (pens, palette) patterns, empty 8 x 8 cells' share) in a world box
    (16-aligned)."""
    blk = J.world(which)[2][y0:y1, x0:x1]
    words = np.unique(blk[::16, ::16])
    w = J.world(which)[0][y0:y1, x0:x1]
    h, v = w.shape
    c = w.reshape(h // 8, 8, v // 8, 8).transpose(0, 2, 1, 3).reshape(-1, 64)
    u = np.unique(c, axis=0)
    return len(words), len(u), round(100 * float((c == -1).all(1).mean()), 1), round(100 * float((w == -1).mean()), 1)


def main(argv):
    if len(argv) < 3:
        sys.exit(__doc__)
    rep = {}
    runs = [J.Run(n) for n in argv[2:]]
    st = collections.defaultdict(lambda: {"front": set(), "back": set()})
    box = {"front": [9999, 9999, -1, -1], "back": [9999, 9999, -1, -1]}
    step = {}
    bad = collections.Counter()
    for r in runs:
        play = np.array([t in r.trace and t >= 1 and r.trace[t]["t02"] == 0 for t in r.ftick])
        for lay, wx, wy in (("front", r.fx, r.fy), ("back", r.bx, r.by)):
            b = box[lay]
            x, y = wx[play], wy[play]
            b[0], b[1] = min(b[0], int(x.min())), min(b[1], int(y.min()) + J.WIN0)
            b[2], b[3] = max(b[2], int(x.max()) + 256), max(b[3], int(y.max()) + J.WIN0 + J.WINH)
            both = play[1:] & play[:-1]
            for ax, a in (("x", wx), ("y", wy)):
                d = np.abs(np.diff(a))[both]
                step[lay, ax] = max(step.get((lay, ax), 0), int(d.max()))
        # the back's register against the front's
        for i in np.nonzero(play)[0]:
            for ax, f, b in (("x", r.fx[i], r.bx[i]), ("y", r.fy[i], r.by[i])):
                for nm, v in (("f >> 2", f >> 2), ("(f + 3) >> 2", (f + 3) >> 2), ("(f + 2) >> 2", (f + 2) >> 2), ("(f + 1) >> 2", (f + 1) >> 2)):
                    bad[ax, nm, int((b - v) % 512)] += 1
            t = int(r.ftick[i])
            s = L.stretch(r.trace[t])
            for lay, wx, wy in (("front", r.fx, r.fy), ("back", r.bx, r.by)):
                st[s][lay].add((int(wx[i]) // 16, int(wy[i] + J.WIN0) // 16))
    print("the back's registers less the front's shifted (value mod 512: frames):")
    for ax in "xy":
        for nm in ("f >> 2", "(f + 1) >> 2", "(f + 2) >> 2", "(f + 3) >> 2"):
            print("  ", ax, nm, dict(collections.Counter({k[2]: v for k, v in bad.items() if k[:2] == (ax, nm)}).most_common(5)))
    print("the largest step a frame:", {f"{a} {b}": v for (a, b), v in step.items()})
    rep["step"] = {f"{a} {b}": v for (a, b), v in step.items()}
    for lay in ("front", "back"):
        _, wb, _ = J.world(lay)
        b = box[lay]
        a = [b[0] // 16 * 16, b[1] // 16 * 16, -(-b[2] // 16) * 16, -(-b[3] // 16) * 16]
        a = [max(a[0], 0), max(a[1], 0), a[2], a[3]]
        tw, n8, e8, tr = patterns(lay, *a)
        rep[lay] = {"blocks' box": wb, "shown": b, "tiles": tw, "patterns": n8, "empty cells %": e8, "transparent %": tr}
        print(f"{lay}: the blocks' box {wb}; shown in the window in these runs x {b[0]}-{b[2] - 1}, y {b[1]}-{b[3] - 1}: {tw} tile words "
              f"(tile and palette), {n8} distinct 8 x 8 patterns with their palette, {e8} % of the 8 x 8 cells empty, {tr} % of the pixels transparent")
        wf = J.world(lay)[2]
        x0, y0, x1, y1 = wb
        g = wf[y0:y1:16, x0:x1:16]
        print(f"   the whole box: {len(np.unique(g))} tile words, {len(np.unique(g & 0xFFF))} tiles; the palettes {sorted(set((g >> 12).reshape(-1).tolist()))}; "
              f"{patterns(lay, *wb)[1]} distinct 8 x 8 patterns")
    print("by stretch: tiles shown (words), front / back")
    for s, _ in L.STRETCH:
        if s not in st:
            continue
        o = {}
        for lay in ("front", "back"):
            ws, ps = set(), set()
            g = J.world(lay)[2][::16, ::16]
            for cx, cy in st[s][lay]:
                y0, y1, x0, x1 = max(0, cy), min(g.shape[0], cy + 15), max(0, cx), min(g.shape[1], cx + 17)
                ws |= set(g[y0:y1, x0:x1].reshape(-1).tolist())
            o[lay] = len(ws)
        rep.setdefault("stretch", {})[s] = o
        print(f"   {s}: {o['front']} / {o['back']}")
    for r in runs:
        print(f"\n{r.name}: the camera by the locks' changes (tick: locks, camera, RoboCop)")
        prev, rows = None, []
        for t in sorted(r.trace):
            q = r.trace[t]
            if q["lk"] != prev:
                rows.append((t, q["lk"], q["cx"], q["cy"], q["x"], q["y"]))
                prev = q["lk"]
        rep.setdefault("locks", {})[r.name] = rows
        print("   " + "; ".join(f"{t}: {k} ({cx}, {cy}) ({x}, {y})" for t, k, cx, cy, x, y in rows[:60]))
        # the stops: the camera still for 60 ticks or more
        ts = sorted(r.trace)
        i, stops = 0, []
        while i < len(ts):
            j = i
            while j + 1 < len(ts) and (r.trace[ts[j + 1]]["cx"], r.trace[ts[j + 1]]["cy"]) == (r.trace[ts[i]]["cx"], r.trace[ts[i]]["cy"]):
                j += 1
            if j - i >= 60:
                stops.append((ts[i], ts[j], r.trace[ts[i]]["cx"], r.trace[ts[i]]["cy"]))
            i = j + 1
        rep.setdefault("stops", {})[r.name] = stops
        print("   still for 60 ticks or more: " + "; ".join(f"{a}-{b} at ({x}, {y})" for a, b, x, y in stops))
    json.dump(rep, open(argv[1], "w"), indent=1, default=int)


if __name__ == "__main__":
    main(sys.argv)
