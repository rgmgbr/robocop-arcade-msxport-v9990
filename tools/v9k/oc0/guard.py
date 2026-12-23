#!/usr/bin/env python3
"""guard.py PREFIX --as PREFIX [chance.py's arguments] (oc0, 2026-12-23): tools/v9k/sim/chance.py's guard of what is closed, whole games by chance on two builds, with the effects held against each other
one by one: what each sent to the converter, byte for byte, and the line it began on (at most LINES apart). chance.py compares the whole run of samples: between two effects the line
interrupt goes on feeding the converter its middle value, so one line more or less in a front's wait tells every effect after it as unlike, though none is."""
import ctypes as C
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sim"))
import chance  # noqa: E402
from machine import LN, Machine  # noqa: E402

LINES = 3
whole = chance.unlike


def effects(m):
    """[(the effect, the line it began on, its samples)]"""
    n, smp = m.L.m_get(m.m, 13), Machine.samples(m)
    p = np.ctypeslib.as_array(C.cast(m.L.m_ptr(m.m, 6), C.POINTER(C.c_int)), (n, 6)).copy() if n else np.zeros((0, 6), int)
    return [(int(e), int(at), smp[a:b if b >= 0 else None]) for e, a, b, _, at, _ in p]


def alike(p, q):
    """whether two plays of an effect sent the same: a sample more or less at either end is the line that the effect was asked in, or cut off in"""
    n = min(len(p[2]), len(q[2])) - 1
    return (p[0] == q[0] and abs(p[1] - q[1]) <= LINES and abs(len(p[2]) - len(q[2])) <= 2
            and any(p[2][i:i + n - 1] == q[2][j:j + n - 1] for i, j in ((0, 0), (0, 1), (1, 0))) or n < 2 and p[0] == q[0])


def unlike(a, b):
    """chance.unlike, the effects one by one"""
    out = whole((*a[:3], 0, a[4]), (*b[:3], 0, b[4]))
    x, y = a[3], b[3]
    if len(x) != len(y):
        out.append(f"{len(x)} and {len(y)} effects")
    k = next((k for k, (p, q) in enumerate(zip(x, y)) if not alike(p, q)), None)
    if k is not None:
        p, q = x[k], y[k]
        out.append(f"effect {k + 1} of {len(x)} unlike: {p[0]:04X}h and {q[0]:04X}h, {len(p[2])} and {len(q[2])} samples, begun {p[1] - q[1]:+d} lines apart")
    guard.effects += len(x)
    return out


def guard():
    """chance.main() with the effects taken one by one"""
    class One(Machine):                                                         # (chance.game asks its machine for the samples at the end)
        def samples(self):
            return effects(self)

    chance.Machine, chance.unlike = One, unlike
    guard.effects = 0
    bad = chance.main()
    print(f"guard: {guard.effects} effects held one by one")
    return bad


if __name__ == "__main__":
    sys.exit(guard())
