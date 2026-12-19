#!/usr/bin/env python3
"""r5log.py (jy5, 2026-12-18): a run's log of round 4 (tools/v9k/jy5/r4crowd.tcl, r4_log.txt) read, and its crowd's figures.

Usage: r5log.py LOG...       a line a run: its ticks, the records made, gone at once and never made, the enemies at once (the
                             most, its tick; the ticks with more than 2, 6 and 12), the waits (the queues' longest, the gate),
                             the explosions at once
The round's 62 records: 54 are enemies (the others its scenery, machines and the police car: tools/v9k/jy1's arcade.md 9.1).
"""
import sys
from pathlib import Path

CROWD = {1, 2, 3, 5, 8, 9, 0x0F, 0x12, 0x1D, 0x2B}
NOT_MADE = {1, 2, 8, 14, 15, 16, 17, 32}        # $19, $1A, $1B, $21: the port's own sets play them


class Log:
    def __init__(self, path):
        p = Path(path)
        if p.is_dir():
            p = p / "r4_log.txt"
        self.path = p
        self.T, self.O, self.X, self.N, self.V, self.C, self.U, self.K, self.S, self.Q, self.G, self.L, self.P, self.M, self.H, self.E = \
            {}, {}, {}, [], [], [], [], [], [], [], {}, {}, {}, {}, {}, {}
        self.I, self.Y = {}, []
        self.B = None
        self.err = []
        for ln in p.read_text().splitlines():
            f = ln.split()
            if not f:
                continue
            k = f[0]
            if k == "T":
                n = int(f[1])
                v = f[5:]
                self.T[n] = dict(t=float(f[2]), vbl=int(f[3]), keys=f[4], x=int(v[0]), y=int(v[1]), st=int(v[2]), aim=int(v[3]),
                                 close=int(v[4]), cx=int(v[5]), cy=int(v[6]), ed=int(v[7]), b4t=int(v[8]), ar=int(v[9]),
                                 clr=int(v[10]), en=int(v[11]), lives=int(v[12]), wp=int(v[13]), ammo=v[14], hp=int(v[15]),
                                 tmin=v[16], tsec=v[17], flow=int(v[18]))
            elif k == "O":
                self.O.setdefault(int(f[1]), []).append(
                    dict(slot=f[2], type=int(f[3]), var=int(f[4]), x=int(f[5]), y=int(f[6]), frame=int(f[7]), face=int(f[8]),
                         act=int(f[9]), hp=int(f[10]), dead=int(f[11])))
            elif k == "X":
                self.X.setdefault(int(f[1]), []).append(tuple(int(a) for a in f[2:]))
            elif k in "NVC" and len(k) == 1:
                getattr(self, k).append(tuple(int(a) for a in f[1:]))
            elif k in "UK" and len(k) == 1:
                getattr(self, k).append(tuple(int(a) for a in f[1:]))
            elif k == "I":
                self.I[int(f[1])] = int(f[3]) - int(f[2])
            elif k == "Y":
                self.Y.append((int(f[1]), int(f[2], 16) and int(f[2])))
            elif k == "S":
                self.S.append((int(f[1]), int(f[2], 16)))
            elif k == "Q":
                self.Q.append(ln[2:])
            elif k == "B":
                self.B = ln
            elif k == "ERR":
                self.err.append(ln)
            elif k in "GLPMHE":
                getattr(self, k).setdefault(int(f[1]), []).append([a for a in f[2:]])

    def crowd(self, n, types=CROWD):
        return [o for o in self.O.get(n, []) if o["type"] in types]


def line(lg):
    made = {r for _, r, s, *_ in lg.N}
    gone = [(n, r) for n, r, *_ in lg.V]
    never = sorted(set(range(62)) - made - NOT_MADE)
    best = (0, 0)
    n2 = n6 = n12 = 0
    for n in lg.T:
        c = len(lg.crowd(n))
        best = max(best, (c, -n))
        n2 += c > 2
        n6 += c > 6
        n12 += c > 12
    qm = max([sum(u[1:5]) for u in lg.U] or [0])
    xm = max([len(v) for v in lg.X.values()] or [0])
    return (f"{lg.path.parent.name}: {len(lg.T)} ticks, {len(made - NOT_MADE)} of 54 records made, gone at once {gone}, never {never}; "
            f"at once {best[0]} (tick {-best[1]}), over 2/6/12: {n2}/{n6}/{n12}; waiting at most {qm}; explosions {xm}; "
            f"{lg.Q[-1] if lg.Q else ''}{' ERR ' + lg.err[0] if lg.err else ''}")


if __name__ == "__main__":
    for a in sys.argv[1:]:
        print(line(Log(a)))
