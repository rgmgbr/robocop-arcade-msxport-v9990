#!/usr/bin/env python3
"""shellear.py PREFIX RUN... (fx72, 2026-12-30): ED-209's shells in the recordings of round 1's fight (tools/v9k/fx72/fx72_omsx.tcl's sg and ss, in stems) of the build PREFIX.

How many were asked for, how many begin, in the wave part or in the effects' slot; with an OPL4 each one's samples in the recording against the ROM's (r: how well they fit, 1 the same), their level against the
voices' of the same fight (at full scale: TL 0) and against the tune's."""
import collections
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "eq2"))
import earlib  # noqa: E402

SHELL, VOICES, FP = 0x28, (0x42, 0x44, 0x4E), 7848.8            # (the wave part's pitch: 44,100 x 1458 / 8192)


def fit(m, fs, t, p, span=0.006):
    """(the level of the samples P in the recording from T on, how well they fit): least squares over the lag"""
    n = int(len(p) / FP * fs)
    q, best = np.diff(np.interp(np.arange(n) / fs, np.arange(len(p)) / FP, p)), (0, 0)
    for i in range(max(0, int((t - span) * fs)), min(int((t + 0.05) * fs), len(m) - n)):
        s = np.diff(m[i:i + n])
        r = (q @ s) / np.sqrt((q @ q) * (s @ s) + 1e-9)
        if r > best[1]:
            best = (q @ s) / (q @ q), r
    return best


def main():
    rom = earlib.Rom(sys.argv[1])
    pcm = lambda c: rom.pcm(c).astype(float)[:int(0.26 * FP)]
    for d in map(Path, sys.argv[2:]):
        ev = [ln.split() for ln in open(d / "ears.txt")]
        t0 = next(float(e[0]) for e in ev if e[1:3] == ["M", "wav"])
        a, z = (next(float(e[0]) for e in ev if e[1:3] == ["X", w]) for w in ("boss", "over"))
        asked = [float(e[0]) for e in ev if e[1] == "Q" and rom.command(int(e[2], 16)) == SHELL and a < float(e[0]) < z]
        slot = [float(e[0]) for e in ev if e[1] == "Z" and int(e[2], 16) == SHELL and a < float(e[0]) < z]
        ph = [(float(e[0]), int(e[3], 16)) for e in ev if e[1:3] == ["M", "phrase"] and a < float(e[0]) < z]
        mine = [t for t, c in ph if c == SHELL]
        print(f"{d.name}: the fight {a:.1f} to {z:.1f} s; {len(asked)} shells asked for, {len(mine)} begin on the wave part, {len(slot)} in the effects' slot")
        if not mine:
            continue
        fs, x = earlib.wav(d / "all.wav")
        x = np.asarray(x, float)
        cut = [min([u - t for u, _ in ph if u > t] + [0.25]) for t in mine]                    # (each ends with the next phrase of its slot)
        k = [fit(x[:, 1], fs, t - t0, pcm(SHELL)[:int(c * FP) - 40]) for t, c in zip(mine, cut)]
        alone = [not any(c != SHELL and u < t + e and u + rom.row(c)[2] / FP > t for u, c in ph) for t, e in zip(mine, cut)]      # (no voice on the other slots meanwhile: the recording adds them up)
        v = [f for f in (fit(x[:, 1], fs, t - t0, pcm(c)) for t, c in ph if c in VOICES) if f[1] > 0.9]
        tune = x[int((a + 3 - t0) * fs):int((z - t0) * fs), 0]
        g = float(np.median([f[0] for f in k]))
        r = [f[1] for f, o in zip(k, alone) if o]
        print(f"  the ROM's samples in {sum(q > 0.99 for q in r)} of the {len(r)} that sound with no voice beside them (r {min(r):.3f} at the least); "
              f"{20 * np.log10(g / np.median([f[0] for f in v])):.2f} dB from the voices ({len(v)} of them); {20 * np.log10((pcm(SHELL) * g).std() / tune.std()):.1f} dB from the tune")
        print("  the phrases of the fight:", dict(collections.Counter(f"${c:02X}" for _, c in ph)))


if __name__ == "__main__":
    main()
