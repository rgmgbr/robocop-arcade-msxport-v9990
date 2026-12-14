#!/usr/bin/env python3
"""tools/v9k/m2pf/m2pf_bins.py (m2pf, 2026-12-13): a course's time in bins (pictures, ticks, the top routines), for
events the windows cannot show (the restart before READY?, the opening's hold, a switch's picture).

    m2pf_bins.py STEM PROF T0 T1 [--bin S] [--top N]

Per bin: its pictures (P), logic ticks (K), the cells sent, and its N top routines by samples (ms in the bin)."""
import argparse
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import m2pf_prof as mp  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("stem")
ap.add_argument("prof")
ap.add_argument("t0", type=float)
ap.add_argument("t1", type=float)
ap.add_argument("--bin", type=float, default=0.5)
ap.add_argument("--top", type=int, default=4)
a = ap.parse_args()
every, defs = mp.src_defs()
name0 = mp.k4l_prof.namer(Path(a.stem), dict(every))
fix = mp.file_fixer(Path(a.stem), defs)
mp.init_ramrun(a.stem)
rules = mp.read_rules(mp.HERE / "m2pf_classes.txt")
smp, pics, ticks = mp.load(a.prof, [(a.t0, a.t1)])
nb = int(round((a.t1 - a.t0) / a.bin))
for i in range(nb):
    b0, b1 = a.t0 + i * a.bin, a.t0 + (i + 1) * a.bin
    s = [x for x in smp if b0 <= x[4] < b1]
    c = Counter()
    k = Counter()
    for pcv, r0, sha, sh8, t in s:
        area, rt = mp.rename(name0, pcv, r0, sha)
        fix.cur = area
        c[rt] += 1
        k[mp.cls_of(area, rt, fix.get(rt, ""), rules)] += 1
    np_ = sum(1 for p in pics if b0 <= p[0] < b1)
    nt = sum(1 for t in ticks if b0 <= t < b1)
    tops = " ".join(f"{r} {n * mp.DT * 1000:.0f}" for r, n in c.most_common(a.top))
    cls = " ".join(f"{r} {n * mp.DT * 1000:.0f}" for r, n in k.most_common(3))
    print(f"{b0:8.2f} pics {np_:2d} ticks {nt:2d} | {cls} | {tops}")
