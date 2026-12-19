#!/usr/bin/env python3
"""r5log5.py (nf5, 2026-12-19): a run's log of round 5 (tools/v9k/nf5/r5p5.tcl, r5_log.txt) read, and its crowd's figures.

Usage: r5log5.py LOG...      a line a run: its ticks, the records made and never made, the enemies at once (the most, its tick; the
                             ticks with more than 2, 6 and 12), the waits (the list's longest, the ticks with one waiting), the
                             explosions at once, the last word of the pilot
Round 5's 118 records: 107 are made by the spawner; the others are the police car (0), the six flights (1, 9, 29, 59, 68, 79), the bar (92),
the rail (110), which stand already, the hostage (105, made with her taker) and the crane's operator (117, the crane's).
"""
import sys
from pathlib import Path

PEOPLE = {1, 2, 3, 4, 9, 0x0F, 0x1D, 0x2B}
CROWD = PEOPLE | {0x12, 0x13}
SCENE = {0, 1, 9, 29, 59, 68, 79, 92, 110, 105, 117}


class Log:
    def __init__(self, path):
        p = Path(path)
        if p.is_dir():
            p = p / "r5_log.txt"
        self.path = p
        self.T, self.O, self.X, self.Z, self.W, self.I, self.K, self.H, self.E = {}, {}, {}, {}, {}, {}, {}, {}, {}
        self.N, self.U, self.S, self.Q, self.Y, self.J, self.D, self.G, self.err = [], [], [], [], [], [], [], [], []
        self.B = None
        for ln in p.read_text().splitlines():
            f = ln.split()
            if not f:
                continue
            k = f[0]
            if k == "T":
                v = f[5:]
                self.T[int(f[1])] = dict(t=float(f[2]), vbl=int(f[3]), keys=f[4], x=int(v[0]), y=int(v[1]), st=int(v[2]), aim=int(v[3]),
                                         close=int(v[4]), cx=int(v[5]), cy=int(v[6]), ed=int(v[7]), cqt=int(v[8]), en=int(v[9]),
                                         lives=int(v[10]), wp=int(v[11]), ammo=v[12], hp=int(v[13]), tmin=v[14], tsec=v[15], flow=int(v[16]))
            elif k == "O":
                self.O.setdefault(int(f[1]), []).append(
                    dict(slot=f[2], type=int(f[3]), var=int(f[4]), x=int(f[5]), y=int(f[6]), frame=int(f[7]), face=int(f[8]),
                         act=int(f[9]), hp=int(f[10]), dead=int(f[11])))
            elif k in ("X", "Z", "K"):
                getattr(self, k).setdefault(int(f[1]), []).append(tuple(int(a) for a in f[2:]))
            elif k == "W":
                self.W[int(f[1])] = tuple(int(a) for a in f[2:])
            elif k in ("N", "U", "D"):
                getattr(self, k).append(tuple(int(a) for a in f[1:]))
            elif k == "J":
                self.J.append(tuple(int(a) for a in f[1:]))
            elif k == "I":
                self.I[int(f[1])] = int(f[3]) - int(f[2])
            elif k == "Y":
                self.Y.append((int(f[1]), int(f[2])))
            elif k == "S":
                if len(f) > 2:
                    self.S.append((int(f[1]), int(f[2], 16)))
            elif k == "Q":
                self.Q.append(ln[2:])
            elif k == "G":
                self.G.append((int(f[1]), " ".join(f[2:])))
            elif k == "B":
                self.B = ln
            elif k == "ERR":
                self.err.append(ln)
            elif k in "HE":
                getattr(self, k).setdefault(int(f[1]), []).append(f[2:])

    def crowd(self, n, types=CROWD):
        return [o for o in self.O.get(n, []) if o["type"] in types]


def line(lg):
    made = [r for _, r, *_ in lg.N]
    last = max(lg.T) if lg.T else 0
    never = sorted(set(range(118)) - set(made) - SCENE)
    twice = sorted({r for r in made if made.count(r) > 1})
    best = (0, 0)
    n2 = n6 = n12 = 0
    for n in lg.T:
        c = len(lg.crowd(n))
        best = max(best, (c, -n))
        n2 += c > 2
        n6 += c > 6
        n12 += c > 12
    wm = max([len(w) for w in lg.W.values()] or [0])
    ks = sorted(lg.W) + [last]
    wt = sum(b - a for a, b in zip(ks, ks[1:]) if lg.W[a])
    xm = max([len(v) for v in lg.X.values()] or [0])
    return (f"{lg.path.parent.name}: {len(lg.T)} ticks, {len(set(made) - SCENE)} of 107 records made, twice {twice}, never {never}; at once "
            f"{best[0]} (tick {-best[1]}), over 2/6/12: {n2}/{n6}/{n12}; waiting at most {wm}, {wt} ticks; explosions {xm}; old queues {max([sum(u[1:]) for u in lg.U] or [0])}; "
            f"{lg.Q[-1] if lg.Q else ''}{' ERR ' + lg.err[0] if lg.err else ''}")


if __name__ == "__main__":
    for a in sys.argv[1:]:
        print(line(Log(a)))
