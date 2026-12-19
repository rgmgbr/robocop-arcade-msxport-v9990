#!/usr/bin/env python3
"""The crane's two sounds in a recording of the effects' channel (nf5): tools/v9k/bn2/bnsnd.tcl's bq_ch3.wav and bq_snd.txt against the ROM's samples.

  python3 -I tools/v9k/nf5/r5snd.py <ROM prefix> <OUT> [command ...]       (hex; 1B 1C)

Each request of the sound: how long after it its samples begin, how well they match, and how long it plays against the room it has: the time to the
next request that takes the channel from it, by msx/sound.asm's rule (one on the same voice of the arcade's YM2203, as the crowd's shots $10 and
the hits' $1D are in the arcade too, or one of no lower priority). One with less than
0.1 s of room, one asked while a voice of higher priority speaks, and one that the recording does not hold whole are only counted.
tools/v9k/bn2/bnsnd.py looks as far as the next request of any sound, which is a millisecond behind when two things ask in one tick."""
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
    tab, pseudo = (int(re.search(rf"(?m)^{n}:\s+equ \$([0-9a-fA-F]+)", Path(pre + ".snd.labels").read_text())[1], 16) for n in ("sfx_tab", "pq_pseudo"))
    w = wave.open(str(out / "bq_ch3.wav"))
    fs = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2" if w.getsampwidth() == 2 else "u1").astype(float).reshape(-1, w.getnchannels())[:, 0]
    ev = [ln.split() for ln in open(out / "bq_snd.txt")]
    t0 = float(ev[0][0])
    asks = [(float(v[0]) - t0, int(v[1], 16)) for v in ev if re.fullmatch(r"[0-9A-F]{2}", v[1])]

    def row(c):
        if 0x50 <= c < 0x64:                                    # (a projectile's type, his weapon: their commands, msx/sound.asm pq_pseudo)
            c = rom[63 * 8192 + pseudo - 0x8000 + c - 0x50]
        return rom[63 * 8192 + tab - 0x8000 + 8 * c:][:8]
    bad = 0
    for cmd in cmds:
        r = row(cmd)
        n, at = r[3] | r[4] << 8, ((r[0] + 64) & 255) * 8192 + (r[1] | r[2] << 8) - 0xA000
        pcm = np.frombuffer(rom[at:at + n], dtype=np.int8).astype(float)
        ref = pcm[np.minimum(n - 1, (np.arange(int(n / RATE * fs)) * RATE / fs).astype(int))]
        rows, short = [], 0
        for t in (a for a, c in asks if c == cmd):
            room = n / RATE
            for a, c in asks:
                q = row(c)
                if a > t and (q[5] & 127 & r[5] or (q[3] | q[4] << 8 and q[6] >= r[6])):
                    room = min(room, a - t)
                    break
            for a, c in asks:
                q = row(c)
                if a < t < a + (q[3] | q[4] << 8) / RATE and q[6] > r[6]:
                    room = 0                                    # (a voice of higher priority is speaking: no OPL4)
            if room < 0.1 or int((t + 0.05 + n / RATE) * fs) > len(x):
                short += 1
                continue
            k, head = int(t * fs), int(min(0.08, room - 0.02) * fs)
            q, lag = max((corr(x[k + g:k + g + head], ref[:head]), g) for g in range(0, int(0.04 * fs), max(1, int(fs / RATE / 4))))
            s, p = 0, int(STEP * fs)
            while s + p <= len(ref) and (np.abs(ref[s:s + p]).max() < 4 or corr(x[k + lag + s:k + lag + s + p], ref[s:s + p]) > 0.7):
                s += p
            rows.append((q, lag / fs, s / fs, room))
        if not rows:
            print(f"${cmd:02X}: never asked with room ({short} without)")
            bad += 1
            continue
        fault = [v for v in rows if v[0] < 0.8 or v[2] < min(v[3] - 0.06, (n - 200) / RATE - 0.03)]
        bad += len(fault)
        print(f"${cmd:02X}: {n / RATE:.3f} s long; asked {len(rows)} times with room, {short} without; {len(fault)} faults; begins {min(v[1] for v in rows) * 1000:.0f}-"
              f"{max(v[1] for v in rows) * 1000:.0f} ms after, match {min(v[0] for v in rows):.2f}-{max(v[0] for v in rows):.2f}; seconds played of the room: "
              + " ".join(f"{v[2]:.2f}/{v[3]:.2f}" for v in rows))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
