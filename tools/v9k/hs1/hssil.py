#!/usr/bin/env python3
"""tools/v9k/hs1/hssil.py (hs1, 2026-12-20): every silence of the OPL4 in a run of tools/v9k/hs1/hspass.tcl (OUT/opl4.wav: the FM left, the
wave part right, from second 1 on) longer than MIN seconds: when, how long, what ends it and how loud it comes.
Usage: ~/.venvs/msxports/bin/python hssil.py OUT [MIN]
The levels: openMSX's scale (each part's two channels summed by hs_pan): a phrase at TL 0, its peak at the chip's full scale (hsphr.py), peaks at -4.7 dBFS."""
import math
import re
import sys
import wave
from pathlib import Path

import numpy as np

d = Path(sys.argv[1])
least = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
w = wave.open(str(d / "opl4.wav"))
r = w.getframerate()
x = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2) / 32768.0
T0 = next(float(l.split(" ")[0]) for l in (d / "wire.txt").read_text().splitlines() if l.endswith(" M wav"))
marks = [(float(m.group(1)), m.group(2)) for m in re.finditer(r"^([\d.]+) M ((?:cmd|phrase|init|hold|release)[^\n]*)", (d / "wire.txt").read_text(), re.M)]
db = lambda v: 20 * math.log10(max(v, 1e-6))
n = r // 100
k = len(x) // n
lo = np.abs(x[:k * n]).reshape(k, n, 2).max(1)
quiet = lo.max(1) < 1e-4
print("silence from  for      ended by                       its part    first second RMS/peak   first 3 s RMS/peak (dBFS)")
i = 0
while i < k:
    if not quiet[i]:
        i += 1
        continue
    j = i
    while j < k and quiet[j]:
        j += 1
    if (j - i) * 0.01 >= least:
        t = T0 + j * 0.01
        if j < k:
            m = [b for a, b in marks if t - 0.1 < a < t + 0.05]
            held = sum(1 for a, b in marks if T0 + i * 0.01 < a < t and b.startswith("release"))
            what = (m[-1].split(" opl_on")[0] if m else "?") + ("  (a PAUSE held in it)" if held else "")
            p = 0 if lo[j:j + 5, 0].max() >= 1e-4 else 1
            s1, s3 = x[j * n:j * n + r, :], x[j * n:j * n + 3 * r, :]
            f = lambda s: f"{db(math.sqrt(float((s ** 2).sum(1).mean()))):6.1f} / {db(float(np.abs(s).max())):6.1f}"
            print(f"{T0 + i * 0.01:9.2f}  {(j - i) * 0.01:7.2f} s  {what:30s} {'FM' if p == 0 else 'wave':6s}  {f(s1)}      {f(s3)}")
        else:
            print(f"{T0 + i * 0.01:9.2f}  {(j - i) * 0.01:7.2f} s  (the run's end)")
    i = j
