#!/usr/bin/env python3
"""jydepth.py: who stands in front of whom on map 4, read in MAME's own pixels (section b of step jy1's survey,
2026-12-18).

    jydepth.py PROOF.json OUT.json       (jyproof.py's output: the snapshots equal to our picture in every pixel)

Only snapshots that jyproof.py rebuilt without one wrong pixel count. In each, wherever opaque pixels of two objects lie
on one place with different colours, the object MAME shows is in front: the pixel is the evidence. Prints, for every
pair of kinds, the snapshots and the pixels where the first hides the second, and the pairs seen both ways (the order
inside one list: the slots'). The same for the two tile layers and the text."""
import collections
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jycom as J  # noqa: E402
import jyobjs as O  # noqa: E402

GANTRY = set(range(0x4DD, 0x4E3))


def kind(o, tr, ex, code):
    if o == "r":
        return "RoboCop, held" if tr["st"] == 3 else "RoboCop"
    if o == "l":
        return "lift platform"
    c, p, _ = ex
    if o[0] == "o":
        b = tr["objs"].get(int(o[1:]))
        if b is None:
            return None
        if b["type"] == 0x1A:
            return "press's gantry" if code in GANTRY else "press's platform and rods"
        if b["type"] == 0x22:
            return "vehicle $22, dying" if b["dying"] else "vehicle $22"
        if b["type"] == 0x1D and b["v"] == 2 and b["list"] == 3:
            return "vehicle's rider $1D"
        return J.TYPES.get(b["type"], hex(b["type"]))
    if o[0] == "c":
        return "solid (crate, drum, pickup)"
    return {"p": "enemy bullet", "h": "his shot"}.get(o[0])


def main(argv):
    if len(argv) != 3:
        sys.exit(__doc__)
    proof = json.load(open(argv[1]))
    cells = J.cells()
    over = collections.defaultdict(lambda: [0, 0, None])          # (front, behind) -> snapshots, pixels, one place
    shots = 0
    for name, rows in proof.items():
        run = J.Run(name)
        ex = O.trace_extra(run)
        for q in rows:
            if q["bad"]:
                continue
            t = q["tick"] + q["list"]
            if t not in run.own or t not in run.trace or t not in run.ticks:
                continue
            shots += 1
            ent = run.ticks[t][2]
            stack = []                                            # (kind, mask, colours), back to front
            for code, pal, fx, fy, x, y, i, ow in J.spr_cells(ent, run.own[t][1]):
                if not q["blink"] and ent[i][1] & 0x0800:
                    continue
                k = kind(ow, run.trace[t], ex[t], code & 0x1FFF) if ow else None
                if k is None:
                    continue
                p = J.V.cell_pens(cells, code, fx, fy)
                ry = y - J.VIS0
                a0, a1, b0, b1 = max(0, ry), min(J.ROWS, ry + 16), max(0, x), min(256, x + 16)
                if a0 >= a1 or b0 >= b1:
                    continue
                w = p[a0 - ry:a1 - ry, b0 - x:b1 - x]
                stack.append((k, (a0, a1, b0, b1), np.where(w > 0, 256 + pal * 16 + w.astype(np.int64), -1)))
            kinds = sorted({s[0] for s in stack})
            ix = {k: n for n, k in enumerate(kinds)}
            top = np.full((J.ROWS, 256), -1, np.int64)
            who = np.full((J.ROWS, 256), -1, np.int64)
            colour = run.pal.astype(int)
            seen = collections.Counter()
            for k, (a0, a1, b0, b1), c in stack:
                tp, wh = top[a0:a1, b0:b1], who[a0:a1, b0:b1]
                m = c >= 0
                both = m & (tp >= 0) & (wh != ix[k])
                if both.any():
                    diff = both & (colour[np.maximum(c, 0)] != colour[np.maximum(tp, 0)]).any(-1)
                    for n in np.unique(wh[diff]):
                        seen[(k, kinds[int(n)])] += int((wh[diff] == n).sum())
                tp[m] = c[m]
                wh[m] = ix[k]
            for pair, n in seen.items():
                r = over[pair]
                r[0] += 1
                r[1] += n
                if r[2] is None or n > r[2][2]:
                    r[2] = (name, t, n)
    print(f"jydepth: {shots} snapshots equal in every pixel read")
    print("in front | behind | snapshots | pixels | the clearest")
    names = sorted({k for p in over for k in p})
    for a in sorted(names, key=lambda k: (not k.startswith("RoboCop"), k)):
        for b in names:
            if (a, b) in over:
                r = over[(a, b)]
                back = over.get((b, a))
                print(f"{a} | {b} | {r[0]} | {r[1]} | {r[2][0]} t {r[2][1]}, {r[2][2]} px" + (f" | also the other way in {back[0]}" if back else ""))
    json.dump({f"{a} > {b}": v for (a, b), v in over.items()}, open(argv[2], "w"), indent=0)


if __name__ == "__main__":
    main(sys.argv)
