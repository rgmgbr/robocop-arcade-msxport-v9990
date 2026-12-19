#!/usr/bin/env python3
"""The sprites on a line while the first vehicle dies (step jy7), two ways: the left one of the two that are away from their rests as
sprites (jy3's rule), or the dying one's body in a layer (its crew still sprites).

    j7dlines.py RUN FIRST LAST [RUN FIRST LAST ...]"""
import collections
import copy
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "jy3"))
import jy3_state as T  # noqa: E402
import v9pic4 as P  # noqa: E402

d = P.Data()
o = d.o
a = sys.argv[1:]
for run, t0, t1 in zip(a[::3], a[1::3], a[2::3]):
    m = T.Moments(run)
    res = {"rule": [], "layer": [], "both": []}
    for t in range(int(t0), int(t1) + 1, 3):
        st = m.state(t)
        for w in res:
            s = copy.deepcopy(st)
            if w != "rule":
                keep = [(q, ow) for q, ow in zip(s["objs"], s["owners"])]
                out = []
                for q, ow in keep:
                    if isinstance(q[0], int) and o["M4_VEH"] <= q[0] < o["M4_VEH"] + 4 and (q[0] - o["M4_VEH"]) >> 1 != s["moving"]:
                        q = [o["M4_RIDER"] + ((q[0] - o["M4_VEH"]) >> 1), *q[1:]]
                    if w == "both" and isinstance(q[0], int) and o["M4_EXPL"] <= q[0] < o["M4_EXPL"] + 36:
                        continue
                    out.append((q, ow))
                s["objs"], s["owners"] = [q for q, _ in out], [w2 for _, w2 in out]
            p = d.draw(s)
            c = np.array(p.count)
            res[w].append((int(c.max()), int((c > 16).sum())))
    for w, r in res.items():
        over = [x for x in r if x[1]]
        print(run, t0, t1, w, "ticks over 16:", len(over), "of", len(r), "the most", max(x[0] for x in r), "lines over, mean", round(sum(x[1] for x in r) / len(r), 1))
