#!/usr/bin/env python3
"""ot3_rows.py [--every N] [--runs a,b,...] [--by] [--jobs N]: how many sprites round 9's picture of each object has on a line, by the line's distance from
its y, the most over ot1's runs (step ot3; for the crowd's gate; round 8's oc3_rows.py with this round's modules).

    ot3_rows.py --his      RoboCop by picture: each of his records' most on a line, and the lines where one has five or more (from his y)"""
import collections
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ot3com as C  # noqa: E402
import ot3_state as ST  # noqa: E402
import v9pic9 as P  # noqa: E402
import oc3_rows as R8  # noqa: E402

R8.C, R8.ST, R8.P = C, ST, P
R8.SHOTS = R8.SHOTS + ("MISSILE", "FLAME", "BAR", "ROBOT", "CAGE", "SOL", "KID", "PRES", "TANK1", "TANK8", "T01", "T02")       # (every table that a number can fall into)
part = R8.one


def one(job):
    return part(job)


R8.one = one


def his(d):
    """{(table, number): lines from his y with their sprites} of every picture of his: the legs with a torso (ROBO), the bodies (BODY), weapon 3's (ROBO3)."""
    e, out = d.e, {}
    n = {"ROBO": (e["V9_BODY"] - e["V9_ROBO"]) // 2, "BODY": 0, "ROBO3": 110}
    at = e["V9_BODY"]
    while struct.unpack_from("<H", d.h, at + 2 * n["BODY"])[0] < e["V9_NREC"] and n["BODY"] < 64:
        n["BODY"] += 1
    for t, k in n.items():
        for i in range(k):
            no = d.o["N9_ROBO3"] + i if t == "ROBO3" else f"{t}+{i}"
            try:
                rec = d.rec(d.number(no))
            except AssertionError:
                continue
            v = np.zeros(160, np.int64)
            for place, bank, flash, ox, oy in rec:
                v[oy + 112:oy + 128] += 1
            out[t, i] = v
    return out


def main(argv):
    if "--his" not in argv:
        return R8.main(argv)
    d = P.Data()
    ST.from_data(d)
    tab = his(d)
    print("pictures", len(tab), "by the most on a line", dict(sorted(collections.Counter(int(v.max()) for v in tab.values()).items())))
    for (t, i), v in sorted(tab.items()):
        if v.max() >= 5:
            ys = np.flatnonzero(v >= 5) - 112
            print(f"  {t} {i}: {int(v.max())} on the lines {int(ys.min())} to {int(ys.max())} from his y ({len(ys)} lines)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
