#!/usr/bin/env python3
"""r5obj.py (jy5, 2026-12-18): the objects of a type near a place, MAME's and the port's, tick by tick.
Usage: r5obj.py LOG RUN TYPE[,TYPE] A B [XMIN XMAX]"""
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent.parent / "jy1"), str(Path(__file__).resolve().parent)]
import jycom  # noqa: E402
from r5log import Log  # noqa: E402
lg = Log(sys.argv[1])
tr = jycom.Run(sys.argv[2]).trace
ty = {int(x, 16) for x in sys.argv[3].split(",")}
a, b = int(sys.argv[4]), int(sys.argv[5])
x0, x1 = (int(sys.argv[6]), int(sys.argv[7])) if len(sys.argv) > 7 else (0, 9999)
for n in range(a, b + 1):
    if n not in tr or n not in lg.T:
        continue
    m = [f"{s}:{o['x']},{o['y']} a{int(str(o['act']), 16)} f{o['frame']} e{o['energy']} d{o['dying']} F{o['face']}" for s, o in tr[n]["objs"].items()
         if o["type"] in ty and x0 <= o["x"] <= x1]
    p = [f"{o['slot']}:{o['x']},{o['y']} a{o['act']} f{o['frame']} e{o['hp']} d{o['dead']} F{o['face']}" for o in lg.O.get(n, []) if o["type"] in ty and x0 <= o["x"] <= x1]
    t, q = lg.T[n], tr[n]
    print(n, f"he {q['x']},{q['y']} {q['st']} / {t['x']},{t['y']} {t['st']} | M", "; ".join(m), "| P", "; ".join(p))
