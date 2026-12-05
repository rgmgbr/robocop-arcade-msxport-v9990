#!/usr/bin/env python3
"""tools/v9k/ym4/hseg.py (YM4, 2026-12-05): the 8-16 kHz band by segment of a 16-bit WAV (stereo is averaged to mono),
in hfloor.py's 0.25-s Hann frames, in absolute dBFS (0 dBFS = an RMS of 32768), so that the segments of one recording
compare directly: each segment's RMS; the band's floor (the 10th percentile of its frames), its median, the floor minus
the median (near 0 = a steady floor, a noise; well below 0 = it follows the notes); the median of the band against the
frame's whole RMS (the brightness). Usage: hseg.py WAV LABEL:T0:T1 [LABEL:T0:T1 ...]  (seconds into the file)"""
import sys, wave
import numpy as np

w = wave.open(sys.argv[1]); sr, ch = w.getframerate(), w.getnchannels()
x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64)
if ch > 1:
    x = x.reshape(-1, ch).mean(axis=1)
n = int(sr * 0.25); f = np.fft.rfftfreq(n, 1 / sr); win = np.hanning(n); mw = np.mean(win ** 2)
hb = (f >= 8000) & (f <= 16000)
def db(v): return 20 * np.log10(max(v, 1e-12) / 32768)
print("%s: %d Hz, %d ch, %.1f s" % (sys.argv[1].split("/")[-1], sr, ch, len(x) / sr))
for seg in sys.argv[2:]:
    lab, t0, t1 = seg.split(":"); a, b = int(float(t0) * sr), min(int(float(t1) * sr), len(x))
    hf, br = [], []
    for i in range(a, b - n + 1, n):
        fr = x[i:i + n]; s = np.abs(np.fft.rfft(fr * win)) ** 2
        bandrms = np.sqrt(2 * s[hb].sum() / (n * n * mw)); hf.append(db(bandrms))
        br.append(db(bandrms) - db(np.sqrt(np.mean(fr ** 2))))
    hf, br = np.array(hf), np.array(br)
    p10, med = np.percentile(hf, 10), np.median(hf)
    print("  %-12s %6.1f-%6.1f s  rms %6.1f dBFS | hf floor %6.1f med %6.1f dBFS, floor-med %5.1f | hf-rms med %6.1f dB"
          % (lab, float(t0), float(t1), db(np.sqrt(np.mean(x[a:b] ** 2))), p10, med, p10 - med, np.median(br)))
