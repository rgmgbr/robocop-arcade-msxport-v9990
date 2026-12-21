#!/usr/bin/env python3
"""tools/v9k/hs1/hslev.py (hs1, 2026-12-20): the level of every tune recorded alone by hstune.tcl.

  hslev.py DIR        one line a tune: the FM's level (the left channel) in dBFS as openMSX gives it
    first   the first 50 ms frame within 10 dB of the tune's median, from the request (s): how long the tune stays soft
    r1 p1   the RMS and the peak of the first second after the request; r3 p3: of the first three
    med     the median of the 50 ms frames' RMS over the tune
    peak    its highest sample; t(-6): the time to the first sample within 6 dB of map 1's highest peak (all tunes' reference)
    quiet   the longest stretch of 50 ms frames under -60 dBFS, and where it starts
"""
import sys
from pathlib import Path

import numpy as np


def wav(p):
    b = p.read_bytes()
    i = b.index(b"data") + 8
    ch = int.from_bytes(b[22:24], "little")
    fs = int.from_bytes(b[24:28], "little")
    n = (len(b) - i) // (2 * ch) * ch
    a = np.frombuffer(b, "<i2", n, i).reshape(-1, ch).astype(np.float64) / 32768
    return fs, a


def db(x):
    return 20 * np.log10(max(x, 1e-6))


NAMES = {1: "$33 map 1", 2: "$38 boss", 3: "$32 story", 4: "$3C game over", 5: "$31 attract", 6: "$35 map 2", 7: "$37 round 4",
         8: "$3A bonus", 9: "$39 last map", 10: "$3D name entry", 11: "$3B clear"}


def main():
    d = Path(sys.argv[1])
    rows = [l.split() for l in (d / "tunes.txt").read_text().splitlines()]
    data = {}
    for r in rows:
        fs, a = wav(d / f"tune_{r[0]}.wav")
        t0 = float(r[2]) - float(r[1])
        data[int(r[0])] = (fs, a[int(t0 * fs):, 0])
    ref = np.abs(data[1][1]).max() if 1 in data else 1.0
    print("tune             first   r1     p1     r3     p3     med    peak   t(-6)  t(-12) quiet(s)@")
    for k, (fs, x) in data.items():
        w = int(fs * 0.05)
        f = np.sqrt((x[: len(x) // w * w].reshape(-1, w) ** 2).mean(1))
        med = np.median(f)
        first = next((i for i, v in enumerate(f) if v > med / 10 ** 0.5), -1) * 0.05
        ab = np.abs(x)

        def rp(s):
            y = x[: int(s * fs)]
            return db(np.sqrt((y ** 2).mean())), db(np.abs(y).max())
        r1, p1 = rp(1)
        r3, p3 = rp(3)

        def tt(g):
            i = np.nonzero(ab > ref * 10 ** (-g / 20))[0]
            return f"{i[0] / fs:6.2f}" if len(i) else "  none"
        best, at, run = 0, 0, 0
        for i, v in enumerate(f):
            run = run + 1 if v < 1e-3 else 0
            if run > best:
                best, at = run, i - run + 1
        print(f"{k:2d} {NAMES[k]:14s} {first:5.2f} {r1:6.1f} {p1:6.1f} {r3:6.1f} {p3:6.1f} {db(med):6.1f} {db(ab.max()):6.1f} {tt(6)} {tt(12)}  {best * .05:5.2f}@{at * .05:.2f}")


main()
