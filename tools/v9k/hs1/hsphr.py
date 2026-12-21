#!/usr/bin/env python3
"""tools/v9k/hs1/hsphr.py (hs1, 2026-12-20): how loud each OKI phrase ($3E-$4F) is on the OPL4's wave part, by its samples and its TL:
with the table's own TL (test ROMs 35 to 39) and as FX1 plays it (OPL_UP 22 steps of 0.75 dB up, 0 dB at most; test ROM 40 on).
Usage: ~/.venvs/msxports/bin/python hsphr.py [CONV]   (CONV: build/conv with sfx.bin, sfx_tab.inc, oki_tab.inc)"""
import math
import re
import sys
from pathlib import Path

import numpy as np

C = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[3] / "build/conv"
UP = 22
rows = {}
for l in (C / "sfx_tab.inc").read_text().splitlines():
    m = re.match(r"\s*db\s+(\d+(?:,\d+){7})\s*;\s*\$([0-9A-F]{2})\s*$", l)
    if m:
        rows[int(m.group(2), 16)] = [int(x) for x in m.group(1).split(",")]
oki = [int(m.group(1)) for m in re.finditer(r"^\s*db\s+(\d+)", (C / "oki_tab.inc").read_text(), re.M)]
pcm = np.frombuffer((C / "sfx.bin").read_bytes(), np.int8).astype(float) / 128
db = lambda x: 20 * math.log10(max(x, 1e-6))


def best(x, n):
    return max(math.sqrt(float((x[i:i + n] ** 2).mean())) for i in range(0, max(1, len(x) - n + 1), 20))


print("phrase slot  sec   TL table/FX1  peak table/FX1   best 20 ms RMS table/FX1   best 100 ms RMS table/FX1  (dBFS)")
for i, o in enumerate(oki):
    c = 0x3E + i
    r = rows.get(c)
    if not r or not r[3] + r[4]:
        print(f"${c:02X}  (not in sfx.bin)")
        continue
    a = r[0] * 8192 + (r[1] + 256 * r[2] - 0xA000)
    x = pcm[a:a + r[3] + 256 * r[4]]
    tl = (o & 63) * 0.75
    t2 = max(0, (o & 63) - UP) * 0.75
    p, s, m = db(np.abs(x).max()), db(best(x, 157)), db(best(x, 785))
    print(f"${c:02X}   {o >> 6}   {len(x) / 7849.9:5.2f}   {tl:4.1f} / {t2:3.1f}   {p - tl:6.1f} / {p - t2:5.1f}   {s - tl:6.1f} / {s - t2:5.1f}"
          f"         {m - tl:6.1f} / {m - t2:5.1f}")
