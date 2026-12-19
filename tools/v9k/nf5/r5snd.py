#!/usr/bin/env python3
"""The crane's two sounds in a recording of the effects' channel (nf5): tools/v9k/bn2/bnsnd.tcl's bq_ch3.wav and bq_snd.txt against the ROM's samples.

  python3 -I tools/v9k/nf5/r5snd.py <ROM prefix> <OUT> [command ...]       (hex; 1B 1C)

Each request of the sound: how long after it its samples begin, how well they match, and how much of it plays before another sound takes the
channel (the port's effects share one; the arcade's crane has the OKI chip's own channels). tools/v9k/bn2/bnsnd.py looks only as far as the next
request of any sound, which is a millisecond behind when two things ask in one tick."""
import re
import sys
import wave
from pathlib import Path

import numpy as np

RATE = 3579545 / 456
STEP = 0.02                                                     # the sound is followed in pieces of this length


def corr(a, b):
    a, b = a - a.mean(), b - b.mean()
    d = np.sqrt((a * a).sum() * (b * b).sum())
    return (a * b).sum() / d if d else 0.0


def main(argv):
    pre, out, cmds = argv[1], Path(argv[2]), [int(v, 16) for v in argv[3:]] or [0x1B, 0x1C]
    rom = Path(pre + ".rom").read_bytes()
    tab = int(re.search(r"(?m)^sfx_tab:\s+equ \$([0-9a-fA-F]+)", Path(pre + ".snd.labels").read_text())[1], 16)
    w = wave.open(str(out / "bq_ch3.wav"))
    fs = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2" if w.getsampwidth() == 2 else "u1").astype(float).reshape(-1, w.getnchannels())[:, 0]
    ev = [ln.split() for ln in open(out / "bq_snd.txt")]
    t0 = float(ev[0][0])
    bad = 0
    for cmd in cmds:
        r = rom[63 * 8192 + tab - 0x8000 + 8 * cmd:][:8]
        n, at = r[3] | r[4] << 8, ((r[0] + 64) & 255) * 8192 + (r[1] | r[2] << 8) - 0xA000
        pcm = np.frombuffer(rom[at:at + n], dtype=np.int8).astype(float)
        ref = pcm[np.minimum(n - 1, (np.arange(int(n / RATE * fs)) * RATE / fs).astype(int))]
        times = [float(v[0]) - t0 for v in ev if v[1] == f"{cmd:02X}"]
        rows = []
        for t in times:
            k, head = int(t * fs), int(0.08 * fs)
            best = max(((corr(x[k + lag:k + lag + head], ref[:head]), lag) for lag in range(0, int(0.04 * fs), max(1, int(fs / RATE / 4)))), default=(0, 0))
            q, lag = best
            s, p = 0, int(STEP * fs)
            while s + p <= len(ref) and (np.abs(ref[s:s + p]).max() < 4 or corr(x[k + lag + s:k + lag + s + p], ref[s:s + p]) > 0.7):
                s += p
            rows.append((q, lag / fs, s / fs))
        heard = [r for r in rows if r[0] > 0.8]
        bad += len(rows) - len(heard)
        print(f"${cmd:02X}: {n / RATE:.3f} s long, asked {len(rows)} times, heard {len(heard)}; begins {min(r[1] for r in rows) * 1000:.0f}-{max(r[1] for r in rows) * 1000:.0f} ms "
              f"after; match {min(r[0] for r in rows):.2f}-{max(r[0] for r in rows):.2f}; seconds played: " + " ".join(f"{r[2]:.2f}" for r in rows) if rows else f"${cmd:02X}: never asked")
        bad += not rows
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
