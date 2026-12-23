#!/usr/bin/env python3
"""swap.py PREFIX --as PREFIX [--first K] [--plays N] [--seconds S] [--rounds N,N] [--noise N] (oc0, 2026-12-23): the guard of what is closed when a change stands before the rounds, in the front and the set-ups.

Two builds whose front differs by a few microseconds come to a round's first tick a few microseconds apart, for the front's waits are loops that ask; and a tick that ends right at a frame's edge falls on the
other side of it once in some thousand times. Then a whole game goes another way, by chance, and tools/v9k/sim/chance.py --as cannot say whether the change is to blame. So here:
1. the same game (chance.py's: its seeds, its keys) on both builds to the round's first tick (msx/game.asm main; msx/far9.asm bn_loop). What the two machines hold there is compared byte for byte: the V9990's memory, registers and
   palette, the V9958's registers, the sound chips', and the main memory's segments, whose differences are listed by their places;
2. the other build's machine goes on with THIS build's ROM and THIS build's main memory in it, the other's processor and clocks, beside the other build's own: nothing but the change is left to differ, and every picture, every
   sample and every FM write must be the same to the last one, up to the next start out of the front (after a game over; what comes then is counted, not judged).
Told, with exit 1: a byte of the first comparison outside of what --mayhave names, and anything unlike in the second."""
import argparse
import ctypes as C
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "sim"), str(Path(__file__).resolve().parent)]
import chance  # noqa: E402
import guard  # noqa: E402
from machine import KEY, S, Build, Machine  # noqa: E402

SEGS = 32
RANGE = (3, 6)                                                              # the shooting range's rounds: a loop of their own (msx/far9.asm bn_loop)
CHIPS = {"the V9990's memory": (2, 0x80000), "its palette": (3, 256), "its registers": (4, 64), "the V9958's registers": (12, 64), "the PSG": (13, 16), "the SCC": (14, 256)}


class Stop(Exception):
    pass


def raw(m, k, n):
    return np.frombuffer(C.string_at(m.L.m_ptr(m.m, k), n), np.uint8).copy()


def places(a, b, base=0):
    """the runs of bytes that differ, gaps of 32 joined: "C598-C5B3 (12)" """
    d = np.flatnonzero(a != b)
    if not len(d):
        return []
    cut = [0, *(np.flatnonzero(np.diff(d) > 32) + 1), len(d)]
    return [(int(d[i]) + base, int(d[k - 1]) + base, int(k - i)) for i, k in zip(cut, cut[1:])]


def play(build, seed, sec, rnd, noise, first):
    """chance.game's play of SEED; FIRST(machine) at the first tick of round RND. (its result, the first tick's time, the time the front came again or None, the FM's sum there)"""
    kept = []

    class One(Machine):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            kept.append(self)
            self.one = self.two = self.fm2 = None
            self.main, self.front = build.far(9)["bn_loop"] if rnd in RANGE else build.g["main"], build.g["rs_front"]
            self.stop_at(self.main, build.g["FAR9_BANK"] if rnd in RANGE else None, lambda q: q.one is None and (rnd in RANGE or q.peek("st_round") == rnd))
            self.stop_at(self.front, None, lambda q: q.one is not None and q.two is None)

        def run(self, sec=None, until=None, **k):
            end = until if until is not None else self.t + sec
            while (a := super().run(until=end, **k)) is not None:
                if a == self.main:
                    self.one = self.t
                    first(self)
                else:
                    self.two, self.fm2 = self.t, self.fm()
                self.go_on(a)

        def samples(self):
            return guard.effects(self)

    chance.Machine = One
    try:
        got = chance.game(build, seed, sec, noise, rounds=[rnd])
    except Stop:
        got = None
    m = kept[0]
    return got, m.one, m.two, m.fm2 or m.fm()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("prefix")
    ap.add_argument("--as", dest="other", metavar="PREFIX", required=True)
    ap.add_argument("--first", type=int, default=0)
    ap.add_argument("--plays", type=int, default=3)
    ap.add_argument("--seconds", type=float, default=200.0)
    ap.add_argument("--rounds", type=lambda x: [int(k) for k in x.split(",")], default=[1, 2, 4, 5, 6, 7])
    ap.add_argument("--noise", type=int, default=0, help="1: other noise in the memories than chance.py's")
    a = ap.parse_args()
    new, old = Build(a.prefix), Build(a.other)
    chance.numbered(new, old)
    bad = 0
    for rnd in a.rounds:
        for seed in range(a.first, a.first + a.plays):
            noise, told, have = seed + 1 + 7000 * a.noise, [], {}

            def grab(m):
                have.update({k: raw(m, *v) for k, v in CHIPS.items()}, ram=raw(m, 9, 0x4000 * SEGS), sound=m.fm())
                raise Stop

            def swap(m):
                for k, v in CHIPS.items():
                    if (raw(m, *v) != have[k]).any():
                        told.append(f"{k}: {(raw(m, *v) != have[k]).sum()} bytes unlike at the first tick")
                ram = raw(m, 9, 0x4000 * SEGS)
                for s in range(SEGS):
                    p = places(ram[s * 0x4000:][:0x4000], have["ram"][s * 0x4000:][:0x4000], 0xC000 if s == 0 else 0)
                    if p:
                        seg[s] = p
                C.memmove(m.L.m_ptr(m.m, 9), have["ram"].tobytes(), 0x4000 * SEGS)
                C.memmove(m.b.buf, bytes(new.buf), len(new.rom))

            seg = {}
            play(new, seed, a.seconds, rnd, noise, grab)
            x = play(old, seed, a.seconds, rnd, noise, lambda m: None)
            y = play(Build(a.other), seed, a.seconds, rnd, noise, swap)
            f, g = x[0][2], y[0][2]
            t1, t2 = x[1], x[2] or 1e9
            n = min(len(f), len(g))
            un = f["h"][:n] != g["h"][:n]
            at = f["t"][:n] / S
            early, late = int((un & (at < t2)).sum()), int((un & (at >= t2)).sum())
            if early or len(f) != len(g) and t2 == 1e9:
                told.append(f"{early} pictures unlike from {at[np.flatnonzero(un)[0]]:.2f} s on" if early else f"{len(f)} and {len(g)} frames")
            line = t2 * S / guard.LN
            e, q = ([p for p in z if p[1] < line] for z in (x[0][3], y[0][3]))
            if e != q:
                told.append("the effects unlike")
            if x[3] != y[3]:
                told.append("the FM's writes unlike")
            told += [z for z in y[0][1] if z not in x[0][1]]
            bad += bool(told)
            print(f"round {rnd}, {x[0][0]}\n    first tick at {t1:.2f} s, " + (f"the front again at {t2:.2f} s ({late} pictures unlike after it)" if t2 < 1e9 else "no game over")
                  + f": {int((at[:n] > t1).sum() if t2 == 1e9 else ((at > t1) & (at < t2)).sum())} frames and {len(e)} effects held; main memory: "
                  + "; ".join(f"segment {s}: " + (" ".join(f"{i:04X}-{j:04X}" for i, j, _ in p[:8]) + (f" and {len(p) - 8} more" if len(p) > 8 else "")) for s, p in seg.items())
                  + "".join("\n    UNLIKE: " + z for z in told), flush=True)
    print(f"swap: {a.plays * len(a.rounds)} games, {bad} with something unlike")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
