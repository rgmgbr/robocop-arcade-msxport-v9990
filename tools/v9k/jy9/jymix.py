#!/usr/bin/env python3
"""jymix.py (jy9, 2026-12-18): the level of a run's mix (tools/v9k/bn2/bnsnd.tcl's bq_mix.wav), a tenth of a second at a time, with the tunes
asked and the states of tools/v9k/jy9/jyflow.tcl beside it: what still sounds after a death, a game over, the round's end.

  jymix.py OUT [--from T] [--to T] [--quiet N]     T in the machine's seconds; the stretches under N (default 20) of RMS are named"""
import argparse
import wave
from pathlib import Path

import numpy as np


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--from", dest="a", type=float, default=0)
    ap.add_argument("--to", dest="b", type=float, default=1e9)
    ap.add_argument("--quiet", type=float, default=20)
    z = ap.parse_args()
    out = Path(z.out)
    t0 = float(open(out / "bq_snd.txt").readline().split()[0])
    w = wave.open(str(out / "bq_mix.wav"))
    fs, ch = w.getframerate(), w.getnchannels()
    y = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float).reshape(-1, ch)
    ev = []
    for ln in open(out / "jysnd.txt"):
        p = ln.split()
        if p[3] == "M" or (p[3] == "F" and p[4] in ("flow", "disp", "AR_ST", "ED_PH", "lives")) or (p[3] == "Q" and p[4] in ("01", "30", "3E", "4C")):
            ev.append((float(p[0]), " ".join(p[3:])))
    n = int(0.1 * fs)
    quiet = None
    for k in range(len(y) // n):
        t = t0 + k * 0.1
        if not z.a <= t <= z.b:
            continue
        s = y[k * n:(k + 1) * n]
        v = float(np.sqrt(((s - s.mean(0)) ** 2).mean()))
        here = [e for a, e in ev if t <= a < t + 0.1]
        if v < z.quiet and quiet is None:
            quiet = t
        if v >= z.quiet and quiet is not None:
            print(f"  silence {quiet:.1f}-{t:.1f} s ({t - quiet:.1f})")
            quiet = None
        if here or k % 10 == 0:
            print(f"{t:7.1f} {v:7.0f} {'; '.join(here)}")
    if quiet is not None:
        print(f"  silence {quiet:.1f} s to the end")


if __name__ == "__main__":
    main()
