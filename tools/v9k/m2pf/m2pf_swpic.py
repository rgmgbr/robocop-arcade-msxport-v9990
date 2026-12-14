#!/usr/bin/env python3
"""tools/v9k/m2pf/m2pf_swpic.py (m2pf, 2026-12-13): the pictures around a stretch switch by class (m2i3's item 7).

    m2pf_swpic.py STEM COURSE PROF T_SWITCH [--before N] [--after N]

COURSE: the m2c course folder (k4i_pics.txt: each picture's sat_close end); T_SWITCH: m2k4_sw.py's switch time (LOW's
run switched, W). A picture's span is from the last picture's sat_close end to its own (m2k4_sw.py's rule); the switch
picture is the last to end before T_SWITCH. Each picture: its frames and its time by class (m2pf_prof.py's classes),
with the routines over 1 ms."""
import argparse
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ap = argparse.ArgumentParser()
ap.add_argument("stem")
ap.add_argument("course")
ap.add_argument("prof")
ap.add_argument("tsw", type=float)
ap.add_argument("--before", type=int, default=1)
ap.add_argument("--after", type=int, default=2)
a = ap.parse_args()
ends = [float(l.split()[0]) for l in open(f"{a.course}/k4i_pics.txt") if l.strip()]
k = max(i for i, t in enumerate(ends) if t < a.tsw)
win = []
for i in range(k - a.before, k + a.after + 1):
    win += [ends[i - 1], ends[i]]
print(f"switch at {a.tsw:.3f}: the switch picture ends {ends[k]:.4f} ({(ends[k] - ends[k - 1]) * 59.94:.2f} frames)")
subprocess.run([sys.executable, "-I", str(HERE / "m2pf_prof.py"), a.stem, a.prof, "--win", *map(str, win), "--top", "0",
                "--inclass", "4"], check=True)
