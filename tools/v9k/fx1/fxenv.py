#!/usr/bin/env python3
"""FX1: fxenv.py DIR: runs c (test ROM 40) and d (test ROM 39) without an OPL4 (tools/v9k/fx1/fxrun.tcl), their sound
compared: the 50 ms RMS envelopes (windows over 20 dB) and, each second, the best lag within 2 ms and the residual
after it. Equal effects at times a few microseconds apart (FX1's opl_on test in pq_take) differ by sample-level
timing only."""
import sys, wave
import numpy as np

root = sys.argv[1]


def load(r):
    w = wave.open("%s/%s/snd.wav" % (root, r))
    x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64)
    return x.reshape(-1, w.getnchannels()).mean(axis=1), w.getframerate()


c, fs = load("c")
d, _ = load("d")
n = min(len(c), len(d))
c, d = c[:n], d[:n]
win = int(0.05 * fs)
m = n // win


def env(x):
    e = np.sqrt((x[:m * win].reshape(m, win) ** 2).mean(axis=1))
    return 20 * np.log10(np.maximum(e, 1e-9))


ec, ed = env(c), env(d)
loud = ed > 20
diff = np.abs(ec - ed)[loud]
print("windows", m, "loud", int(loud.sum()), "envelope difference: max %.3f dB, 99th pct %.3f dB, mean %.4f dB"
      % (diff.max(), np.percentile(diff, 99), diff.mean()))
lags = []
L = int(0.002 * fs)
for s in range(0, n - fs, fs):
    a, b = c[s:s + fs], d[s:s + fs]
    if np.sqrt((b ** 2).mean()) < 10:
        continue
    best = max(range(-L, L + 1), key=lambda k: float(np.dot(a[L + k:fs - L + k], b[L:fs - L])))
    res = a[L + best:fs - L + best] - b[L:fs - L]
    lags.append((s // fs, best, 20 * np.log10(np.sqrt((res ** 2).mean()) + 1e-9)
                 - 20 * np.log10(np.sqrt((b ** 2).mean()))))
print("seconds checked", len(lags), "lags (samples) seen", sorted(set(l for _, l, _ in lags)))
print("worst residual after the best lag (s, lag, dB re signal):",
      [(s, l, round(float(r), 1)) for s, l, r in sorted(lags, key=lambda t: -t[2])[:5]])
