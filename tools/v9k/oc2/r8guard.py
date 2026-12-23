#!/usr/bin/env python3
"""r8guard.py NEW OLD [--rounds 1,2,4,5,6,7] [--games N] [--ticks N] (oc2, 2026-12-23): the guard of the closed rounds, tick by tick. tools/v9k/sim/chance.py --as gives two builds the same keys at
the same MOMENTS: where a set-up of the new one takes some microseconds more, a tick can fall on the other side of a frame's edge and the two games part for good without any fault. Here the keys go
by the TICK (at tk_go) and what is compared is the rules' own memory, tick for tick: every byte of C000h-F37Fh but the interrupts' counters, the stack's room and what TIMES names below. The rounds
differ in nothing else if that is equal and their banks are (tests/test_oc2.py compares the banks).
It tells, by round, the ticks compared and the first tick and the places that differ. Exit 1: some do. The shooting range has no tk_go: --rounds 6 plays it by chance.py's way."""
import argparse
import ctypes as C
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sim"))
from machine import Build, Machine, S, enter  # noqa: E402

LOW, HIGH = 0xC000, 0xF380
LATE = []                                                                   # by game: how much later the new build's first tick came, in microseconds
WAYS = (0x08, 0x08, 0x08, 0x08, 0x04, 0x01, 0x02, 0x09, 0x0A, 0x05, 0x06, 0x00)


def play(builds, rnd, seed, ticks):
    """for each build the memory at each tick, one row a tick, and what its machine noted. The set-ups differ by some microseconds (msx/v9k/v9gate4.asm r47_on asks for one map more), and a tick
    that ends at a frame's edge would fall on the other side of it: at the first tick the machine that is ahead waits for the other (told: LATE)"""
    r = random.Random(seed)
    opl, phase = r.randrange(2), r.randrange(262)
    ms = [Machine(b, opl, phase, 0, 0) for b in builds]
    for m in ms:
        m.run(until=8.0)
        enter(m, rnd)
        m.stop_at("tk_go")
        m.run(20.0)
    t = [m.L.m_t(m.m) for m in ms]
    for m, a in zip(ms, t):
        m.L.m_set(m.m, 13, max(t) - a)
    LATE.append((t[0] - t[1]) / S * 1e6)
    out = []
    for m in ms:
        ram = np.ctypeslib.as_array(C.cast(m.L.m_ptr(m.m, 9), C.POINTER(C.c_uint8)), (0x4000,))     # (page 3: the mapper's segment 0)
        q, rows, way, fire, left, go = random.Random(seed + 1), [], 0, 0, 0, True
        while go and len(rows) < ticks and m.peek("st_map"):
            rows.append(ram[LOW - 0xC000:HIGH - 0xC000].copy())
            if left == 0:
                way, fire, left = q.choice(WAYS), q.choice([0, 0x10, 0x10, 0x20, 0x30]), q.randrange(2, 20)
            left -= 1
            m.joystick(way | (fire if left & 2 else 0))
            go = m.run(20.0) is not None
        out.append((np.array(rows), m.notes()))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("new")
    ap.add_argument("old")
    ap.add_argument("--rounds", type=lambda x: [int(k) for k in x.split(",")], default=[1, 2, 4, 5, 7])
    ap.add_argument("--games", type=int, default=2)
    ap.add_argument("--ticks", type=int, default=900)
    ap.add_argument("--all", action="store_true", help="tell every place that differs, those left out too")
    a = ap.parse_args()
    b, bad = [Build(a.new), Build(a.old)], 0
    out, left = left_out(b[0]), np.zeros(HIGH - LOW, bool)
    left[b[0].g["ZT_AT"] - LOW:b[0].g["ZT_END"] - LOW] = True              # the front's unpacker (msx/v9k/v9zt.asm): what its code leaves there, until a round writes it
    for rnd in a.rounds:
        for g in range(a.games):
            (x, nx), (y, ny) = play(b, rnd, 100 * rnd + g, a.ticks)
            n = min(len(x), len(y))
            d = x[:n] != y[:n]
            if not a.all:
                d[:, out] = False
                d[:, left] &= np.maximum.accumulate((x[:n] != x[0]) | (y[:n] != y[0]), 0)[:, left]
            at = np.flatnonzero(d.any(0))
            t = np.flatnonzero(d.any(1))
            ok = not len(at) and len(x) == len(y) and nx == ny
            bad += not ok
            print(f"round {rnd}, game {g}: {n} ticks ({len(x)}, {len(y)}), {LATE[-1]:+.1f} us: " + ("the same" if ok else f"{len(at)} places, from tick {t[0] if len(t) else '-'}: " + " ".join(f"{LOW + k:04X}" for k in at[:24])), flush=True)
    return bool(bad)


TIMES = (("pcm_t0", 4), ("pcm_ev", 2), ("pcm_s", 16), ("LAST_R19", 1), ("an_dat", 2))   # the effects' clocks (the turbo R's counter), the line of the last interrupt, a place in FAR2's code


def left_out(b):
    """the places that are no rule's: the stack's room under STK_TOP and what TIMES names"""
    o = np.zeros(HIGH - LOW, bool)
    for at, n in [(b.g["STK_TOP"] - 0xC0, 0xC0)] + [(b.g[k], n) for k, n in TIMES]:
        o[at - LOW:at - LOW + n] = True
    return o


if __name__ == "__main__":
    sys.exit(main())
