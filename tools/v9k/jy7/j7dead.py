#!/usr/bin/env python3
"""The vehicles' deaths in the arcade's captures (step jy7): where each vehicle, arm and claw is, every 8 ticks of its explosions.

    j7dead.py RUN [RUN ...]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "jy3"))
import jy3_state as T  # noqa: E402

for run in sys.argv[1:]:
    m = T.Moments(run)
    o = m.t.o
    last, gone = {}, {}
    ticks = [t for t in sorted(m.run.ticks) if m.run.ticks[t][0] == 1792]
    rows = {}
    for t in ticks:
        try:
            st = m.state(t)
        except Exception:
            continue
        r = {}
        for n, x, y, fl in st["objs"]:
            if isinstance(n, str):
                continue
            for k, c in (("VEH", 4), ("ARM", 2), ("CLAW", 4)):
                b = o[f"M4_{k}"]
                if b <= n < b + c:
                    i = n - b
                    nm = {"VEH": f"veh{i >> 1}", "ARM": f"arm{i}", "CLAW": f"claw{i >> 1}{i & 1}"}[k]
                    r[nm] = (x, y, fl, i & 1)
        rows[t] = r
        for k in r:
            last[k] = t
    print(run, "last seen", last, "ticks", ticks[0], ticks[-1])
    for v in (0, 1):
        e = last.get(f"veh{v}")
        if e is None:
            continue
        for t in list(range(e - 124, e + 3, 12)):
            print("  ", t, {k: q for k, q in rows.get(t, {}).items()})
