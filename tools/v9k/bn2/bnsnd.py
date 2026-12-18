#!/usr/bin/env python3
"""Each sound the bonus round asks, heard (bn2): bnsnd.tcl's recording of the effects' SCC channel against the ROM's own
samples of the sound asked. A request is heard when the recording, from the request on to the next one (0.12 s at most),
matches its samples (the best correlation over a start up to 40 ms late).

  python3 -I tools/v9k/bn2/bnsnd.py <ROM prefix> <OUT>
"""
import re
import sys
import wave
from collections import defaultdict
from pathlib import Path

import numpy as np

RATE = 3579545 / 456


def main(argv):
    pre, out = argv[1], Path(argv[2])
    rom = Path(pre + ".rom").read_bytes()
    tab = next(int(m.group(1), 16) for m in (re.match(r"sfx_tab:\s+equ \$([0-9a-fA-F]+)", ln) for ln in open(pre + ".snd.labels")) if m)
    w = wave.open(str(out / "bq_ch3.wav"))
    fs = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2" if w.getsampwidth() == 2 else "u1").astype(float)
    x = x.reshape(-1, w.getnchannels())[:, 0]
    ev = [(float(v[0]), v[1], v[2:]) for v in (ln.split() for ln in open(out / "bq_snd.txt"))]
    t0 = ev[0][0]
    tunes = [(t - t0, int(c[1:], 16), int(s[0])) for t, c, s in ev if c[0] == "m"]
    ev = [(t - t0, int(c, 16)) for t, c, _ in ev if c not in ("start", "end") and c[0] != "m"]
    res = defaultdict(list)
    for i, (t, c) in enumerate(ev):
        r = rom[63 * 8192 + tab - 0x8000 + 8 * c:][:8]
        n = r[3] | r[4] << 8
        if not n:
            res[c].append((0.0, 0.0, 0.0))
            continue
        at = ((r[0] + 64) & 255) * 8192 + (r[1] | r[2] << 8) - 0xA000
        pcm = np.frombuffer(rom[at:at + n], dtype=np.int8).astype(float)
        dur = min(0.12, n / RATE, (ev[i + 1][0] - t) if i + 1 < len(ev) else 9.0)
        k = np.arange(int(dur * fs))
        ref = pcm[np.minimum(n - 1, (k * RATE / fs).astype(int))]
        ref = ref - ref.mean()
        best = (0.0, 0.0, 0.0)
        for lag in range(0, int(0.040 * fs), max(1, int(fs / RATE / 4))):
            m = min(len(ref), len(x) - int(t * fs) - lag, int((dur + 0.040) * fs) - lag)
            m = len(ref) if i + 1 >= len(ev) else m
            seg = x[int(t * fs) + lag:int(t * fs) + lag + len(ref)]
            if len(seg) < len(ref):
                break
            s = seg - seg.mean()
            d = np.sqrt((s * s).sum() * (ref * ref).sum())
            q = (s * ref).sum() / d if d else 0.0
            if q > best[0]:
                best = (q, lag / fs, np.abs(seg).max())
        res[c].append(best)
    print(f"{out}: {len(x) / fs:.1f} s at {fs} Hz, {len(ev)} sounds asked, the channel's peak {np.abs(x).max():.0f}")
    for c in sorted(res):
        q = np.array([r[0] for r in res[c]])
        lag = np.array([r[1] for r in res[c]]) * 1000
        pk = np.array([r[2] for r in res[c]])
        print(f"  ${c:02X}: {len(q)} asked; correlation with its samples: median {np.median(q):.3f}, least {q.min():.3f}, "
              f"over 0.8 {int((q > 0.8).sum())}; starts {np.median(lag):.1f} ms after the request ({lag.min():.1f}-{lag.max():.1f}); "
              f"peak {np.median(pk):.0f}")
    if (out / "bq_mix.wav").exists():           # the tunes: the mix's level a second, with the effects' channel's out
        w = wave.open(str(out / "bq_mix.wav"))
        fm, ch = w.getframerate(), w.getnchannels()
        y = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(float).reshape(-1, ch).mean(1)
        for t, c, s in tunes:
            print(f"  tune {c:02X}h asked at {t:.3f} s (step {s})")
        lev = [np.sqrt(np.mean((y[int(k * fm):int((k + 1) * fm)] - y[int(k * fm):int((k + 1) * fm)].mean()) ** 2))
               for k in range(int(len(y) / fm))]
        fx = [np.abs(x[int(k * fs):int((k + 1) * fs)]).max() if int((k + 1) * fs) <= len(x) else 0 for k in range(len(lev))]
        print("  the mix, RMS a second (* no effect in it): " + " ".join(f"{v:.0f}" + ("*" if f < 300 else "") for v, f in zip(lev, fx)))


if __name__ == "__main__":
    main(sys.argv)
