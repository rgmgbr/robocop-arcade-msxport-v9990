#!/usr/bin/env python3
"""The order of the arena's objects in the arcade's captures (step jy7): for every tick of the fight, which of two things is in front,
counted over the runs.

    j7order.py RUN [RUN ...]"""
import collections
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "jy3"))
import jy3_state as T  # noqa: E402

o = None
cnt = collections.Counter()
ex = {}


def nm(n, o):
    if isinstance(n, str):
        return "robo"
    for k, c in (("VEH", 4), ("ARM", 2), ("CLAW", 4), ("HELD", 6), ("EXPL", 36)):
        b = o[f"M4_{k}"]
        if b <= n < b + c:
            i = n - b
            return {"VEH": f"veh{i >> 1}", "ARM": f"arm{i}", "CLAW": f"claw{i >> 1}{i & 1}", "HELD": "held", "EXPL": "expl"}[k]
    return f"other"


for run in sys.argv[1:]:
    m = T.Moments(run)
    o = m.t.o
    e = m.t.e
    for t in sorted(m.run.ticks):
        if m.run.ticks[t][0] != 1792:
            continue
        try:
            st = m.state(t)
        except Exception:
            continue
        ns = []
        for q in st["objs"]:
            n = nm(q[0], o)
            if n == "other" and isinstance(q[0], int):
                if e["V9_GR_BASE"] <= q[0] < e["V9_GR_BASE"] + 4:
                    n = "gren"
                else:
                    ow = st["owners"][len(ns)] if "owners" in st else ""
                    n = "o" + str(ow)[:8]
            ns.append(n)
        if not any(x.startswith("veh") for x in ns):
            continue
        for i, a in enumerate(ns):
            for b in ns[i + 1:]:
                if a != b:
                    cnt[(a, b)] += 1
                    ex.setdefault((a, b), (run, t))
done = set()
for (a, b), n in sorted(cnt.items()):
    if (b, a) in done or (a, b) in done:
        continue
    done.add((a, b))
    print(f"{a:14s} in front of {b:14s} {n:6d}   the reverse {cnt.get((b, a), 0):6d}   {ex.get((a, b))} {ex.get((b, a))}")
