#!/usr/bin/env python3
"""tools/v9k/m2pf/m2pf_span.py (m2pf, 2026-12-13): each routine's first and last sample, its samples' ms and its
source file between T0 and T1, in order of first sample (the interrupts' classes left out unless --isr): the phases of
a sequence (the restart before READY?).

    m2pf_span.py STEM PROF T0 T1 [--min MS] [--isr] [--frames T_REF]"""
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
ap.add_argument("--min", type=float, default=2.0)
ap.add_argument("--isr", action="store_true")
ap.add_argument("--frames", type=float)
a = ap.parse_args()
every, defs = mp.src_defs()
name0 = mp.k4l_prof.namer(Path(a.stem), dict(every))
fix = mp.file_fixer(Path(a.stem), defs)
mp.init_ramrun(a.stem)
rules = mp.read_rules(HERE / "m2pf_classes.txt")
smp, pics, ticks = mp.load(a.prof, [(a.t0, a.t1)])
d = {}
for pcv, r0, sha, sh8, t in smp:
    area, rt = mp.rename(name0, pcv, r0, sha)
    fix.cur = area
    f = fix.get(rt, "")
    c = mp.cls_of(area, rt, f, rules)
    if c in ("isr", "bands") and not a.isr:
        continue
    e = d.setdefault((rt, f, c), [t, t, 0])
    e[1] = t
    e[2] += 1
fr = (lambda t: f"{(t - a.frames) * 59.94:7.1f}f") if a.frames is not None else (lambda t: f"{t:9.4f}")
for (rt, f, c), (t0, t1, n) in sorted(d.items(), key=lambda kv: kv[1][0]):
    ms = n * mp.DT * 1000
    if ms >= a.min:
        print(f"{fr(t0)} {fr(t1)} {ms:8.1f} ms  {rt:16s} {f:18s} {c}")
pp = [p[0] for p in pics]
print("pictures:", " ".join(fr(t) for t in pp[:12]), "..." if len(pp) > 12 else "")
print("ticks:", " ".join(fr(t) for t in ticks[:12]))
