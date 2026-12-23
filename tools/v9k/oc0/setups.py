#!/usr/bin/env python3
"""setups.py PREFIX --as PREFIX [--noise N] [--opl 0|1] [--ways a,b] (oc0, 2026-12-23): every way into a round's set-up, on two builds by the same keys at the same moments, in the small machine
(tools/v9k/sim/machine.py): at the end of each set-up (msx/v9k/v9rset.asm v9_mapset) the V9990's memory, registers and palette and the main memory's segments held byte for byte
against the other build's; the set-up's own time and its moment; the longest stretch with the interrupts off on the way; then the pictures from there on, frame by frame, to two
seconds after the round's window is open.

A way: the power-on; START on the title, at moments of BEST PLAYERS (the film's unpacking under way), of PRIME DIRECTIVES, in the film, on the logo and COMMAND.COM, and in the second attract;
no key at all for two rounds of the attract (every picture, effect and FM write); the test keys' rounds; a new game after a game over (the energy taken away), in the attract and out of the name entry; a new game after a round played by a test key.
Told, with exit 1: a byte of the V9990 that differs, a picture that differs, a set-up whose end moves by more than --most ms. The segments that differ are listed (the packed patterns' own)."""
import argparse
import re
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "sim"), str(Path(__file__).resolve().parent)]
from chance import numbered  # noqa: E402
from guard import alike, effects  # noqa: E402
from machine import KEY, S, Build, Machine, png  # noqa: E402
import ctypes as C  # noqa: E402

SEGS = 32


class Watch:
    """a machine whose set-ups are kept: [(the map asked, begun at, ended at, V9990 memory, registers, palette, the main memory's segments)]"""

    def __init__(self, build, **k):
        self.m = Machine(build, **k)
        self.b, self.got, self.off, self.seen = build, [], [], []
        f, self.bank = build.far(30), build.g["FAR30_BANK"]
        self.at = f["v9_mapset"]
        self.m.stop_at(self.at, self.bank)

    def raw(self, k, n, dt=np.uint8):
        return np.frombuffer(C.string_at(self.m.L.m_ptr(self.m.m, k), n), dt).copy()

    def go(self, sec):
        """SEC seconds on, each set-up on the way kept"""
        end = self.m.t + sec
        while self.m.run(until=end) == self.at:
            m = self.m
            a, t0, sp = m.L.m_get(m.m, 9), m.t, m.L.m_get(m.m, 1)
            back = m.peek(sp, 2)
            m.stop_at(back, None, lambda q, sp=sp: q.L.m_get(q.m, 1) == sp + 2)
            m.run(sec=3.0)
            m.go_on(back)
            self.got.append((a, t0, m.t, self.raw(2, 0x80000), self.raw(4, 64), self.raw(3, 256), self.raw(9, 0x4000 * SEGS).reshape(SEGS, 0x4000)))


def longest(m):
    """the longest stretch with the interrupts off since the last call: (ms, the instruction after it)"""
    got = (m.L.m_get64(m.m, 0) / S * 1e3, m.L.m_get(m.m, 18))
    m.L.m_set(m.m, 6, 0)
    return got


def start(w, key=None, wait=26.0):
    """START (with a round's test key held till its set-up); the stretches with the interrupts off counted anew from here"""
    w.off.append(longest(w.m))
    if key:
        w.m.key(*KEY[key], True)
    w.m.key(8, 0, True)
    w.go(0.9)
    w.m.key(8, 0, False)
    w.go(wait)
    if key:
        w.m.key(*KEY[key], False)


def over(w, sec, score=0):
    """the game to its end: the last life's energy taken away till the round is left (with a SCORE, its first digits, for the table: round 2 on have the name entry), then SEC
    seconds; the picture there kept for --png"""
    end = w.m.t + 15
    while w.m.t < end and w.m.peek("st_round"):
        w.m.poke("lives", 1)
        w.m.poke("r_energy", 0)
        if score:
            w.m.poke("score", score)
        w.go(0.1)
    w.go(sec)
    w.seen.append((w.m.t, w.m.picture()))


def tap(w, sec):
    """the trigger again and again for SEC seconds: the name entry's letters, then a new game as the attract begins"""
    end = w.m.t + sec
    while w.m.t < end:
        w.m.key(8, 0, True)
        w.go(0.15)
        w.m.key(8, 0, False)
        w.go(0.35)


WAYS = {
    "power-on": lambda w: w.go(5.0),
    "title": lambda w: (w.go(34.0), start(w)),
    "BEST PLAYERS, the film unpacking": lambda w: (w.go(5.62), start(w)),
    "BEST PLAYERS": lambda w: (w.go(11.0), start(w)),
    "PRIME DIRECTIVES": lambda w: (w.go(18.0), start(w)),
    "the film": lambda w: (w.go(26.5), start(w)),
    "COMMAND.COM": lambda w: (w.go(42.0), start(w)),
    "the second attract": lambda w: (w.go(60.0), start(w)),
    "no key: two rounds of the attract": lambda w: w.go(112.0),
    **{f"round {k}'s key": lambda w, k=k: (w.go(12.0), start(w, k)) for k in (2, 4, 5, 7)},
    "a game over, a new game in the attract": lambda w: (w.go(12.0), start(w), over(w, 20.0), start(w)),
    "round 2's key, a game over, the name entered, a new game at once": lambda w: (w.go(12.0), start(w, 2), over(w, 3.0, 0x20), tap(w, 24.0), w.go(24.0)),
    "round 4's key, a game over, a new game": lambda w: (w.go(12.0), start(w, 4), over(w, 8.0), start(w)),
}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("prefix")
    ap.add_argument("--as", dest="other", required=True, metavar="PREFIX")
    ap.add_argument("--noise", type=int, default=0)
    ap.add_argument("--opl", type=int, default=1)
    ap.add_argument("--slow", type=int, default=0)
    ap.add_argument("--ways", type=lambda s: s.split(","))
    ap.add_argument("--most", type=float, default=0.5)
    ap.add_argument("--png", metavar="FOLDER", help="the pictures after a game over, one file for each build")
    a = ap.parse_args()
    new, old = Build(a.prefix), Build(a.other)
    numbered(new, old)
    bad = 0
    for name, way in WAYS.items():
        if a.ways and not any(x in name for x in a.ways):
            continue
        w = [Watch(b, opl=a.opl, noise=a.noise, slow=a.slow) for b in (new, old)]
        for q in w:
            longest(q.m)
            way(q)
            q.off.append(longest(q.m))
        off = "; ".join(f"{x[0]:.3f} ms (to {x[1]:04X}h), the other's {y[0]:.3f} ms ({y[1]:04X}h)" for x, y in zip(w[0].off, w[1].off))
        print(f"{name}: {len(w[0].got)} and {len(w[1].got)} set-ups; the longest stretch with the interrupts off, from start to START and after it: {off}")
        bad += len(w[0].got) != len(w[1].got)
        for x, y in zip(w[0].got, w[1].got):
            v = [int((x[k] != y[k]).sum()) for k in (3, 4, 5)]
            seg = [(s, int((x[6][s] != y[6][s]).sum())) for s in range(SEGS) if (x[6][s] != y[6][s]).any()]
            dt = (x[2] - y[2]) * 1e3
            print(f"   map {x[0]} at {x[1]:.4f} s, {(x[2] - x[1]) * 1e3:.3f} ms; the other's {(y[2] - y[1]) * 1e3:.3f} ms; ended {dt:+.3f} ms; unlike: V9990 memory {v[0]}, registers {v[1]}, palette {v[2]}; "
                  f"segments {' '.join(f'{s}:{n}' for s, n in seg)}")
            bad += any(v) + (abs(dt) > a.most)
        f = [q.m.frames() for q in w]
        n = min(map(len, f))
        d = np.flatnonzero((f[0]["h"][:n] != f[1]["h"][:n]) & (f[0]["t"][:n] > 2.5 * S))
        e = [effects(q.m) for q in w]
        like = len(e[0]) == len(e[1]) and all(alike(p, q) for p, q in zip(*e))
        print(f"   {n} frames, {len(d)} pictures unlike" + (f" from {f[0]['t'][d[0]] / S:.2f} s to {f[0]['t'][d[-1]] / S:.2f} s" if len(d) else "")
              + f", {len(e[0])} effects" + ("" if like else " UNLIKE") + ("" if w[0].m.fm() == w[1].m.fm() else "; FM unlike"))
        bad += (len(d) > 0) + (not like) + (w[0].m.fm() != w[1].m.fm())
        for i, q in enumerate(w):
            for t, pic in q.seen if a.png else []:
                png(f"{a.png}/{re.sub('[^a-z0-9]+', '_', name)}_{t:.1f}_{'no'[i]}.png", pic)
            if q.m.notes():
                print("   noted:", q.m.notes()[:200].replace("\n", " | "))
                bad += 1
    print("setups:", "nothing unlike" if not bad else f"{bad} faults")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
