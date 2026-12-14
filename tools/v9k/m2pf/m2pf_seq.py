#!/usr/bin/env python3
"""tools/v9k/m2pf/m2pf_seq.py (m2pf, 2026-12-13): a course's routines in time order between T0 and T1: each run of
consecutive samples in one routine group (the routine, or its class with --cls) as "t0 t1 ms name", runs under MIN ms
merged into the gaps; for the phases of a sequence (the restart before READY?).

    m2pf_seq.py STEM PROF T0 T1 [--cls] [--min MS] [--frames T_REF]"""
import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import m2pf_prof as mp  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("stem")
ap.add_argument("prof")
ap.add_argument("t0", type=float)
ap.add_argument("t1", type=float)
ap.add_argument("--cls", action="store_true")
ap.add_argument("--min", type=float, default=5.0)
ap.add_argument("--frames", type=float, help="print times as frames (1/59.94 s) from this time")
ap.add_argument("--file", action="store_true", help="group by source file")
a = ap.parse_args()
every, defs = mp.src_defs()
name0 = mp.k4l_prof.namer(Path(a.stem), dict(every))
fix = mp.file_fixer(Path(a.stem), defs)
mp.init_ramrun(a.stem)
rules = mp.read_rules(HERE / "m2pf_classes.txt")
smp, pics, ticks = mp.load(a.prof, [(a.t0, a.t1)])
runs = []
for pcv, r0, sha, sh8, t in smp:
    area, rt = mp.rename(name0, pcv, r0, sha)
    fix.cur = area
    f = fix.get(rt, "")
    g = mp.cls_of(area, rt, f, rules) if a.cls else (f or area) if a.file else rt
    if runs and runs[-1][2] == g:
        runs[-1][1] = t
        runs[-1][3] += 1
    else:
        runs.append([t, t, g, 1])
out = []
for r in runs:
    ms = r[3] * mp.DT * 1000
    if out and (ms < a.min or out[-1][2] == r[2]):
        out[-1][1] = r[1]
        if out[-1][2] == r[2]:
            out[-1][3] += r[3]
        continue
    out.append(list(r))
fr = (lambda t: f"{(t - a.frames) * 59.94:7.1f}f") if a.frames is not None else (lambda t: f"{t:9.4f}")
for t0, t1, g, n in out:
    np_ = sum(1 for p in pics if t0 <= p[0] <= t1)
    nt = sum(1 for k in ticks if t0 <= k <= t1)
    print(f"{fr(t0)} {fr(t1)} {(t1 - t0) * 1000:7.1f} ms  {g}  (pictures {np_}, ticks {nt})")
