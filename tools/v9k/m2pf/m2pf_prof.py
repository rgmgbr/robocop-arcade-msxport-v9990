#!/usr/bin/env python3
"""tools/v9k/m2pf/m2pf_prof.py (m2pf, 2026-12-13): the R800's time by class and routine in windows of a course, from
tools/v9k/m2pf/m2pf_prof.tcl's samples (K4l's way: tools/v9k/k4l/k4l_prof.py's namer).

    m2pf_prof.py STEM PROF [--win A B ...] [--auto5 T0 T1] [--top N] [--classes] [--json OUT]

STEM: the build's file stem (its .labels, .farNN.labels, .snd/.ram2/.ramx.labels); PROF: m2pf_prof.tcl's file of the
course (DIR/m2pf_NN.txt). Windows in emulated seconds: --win pairs, or --auto5 T0 T1 (5 s windows from T0, the last
shorter). For each window: its pictures (P lines: sat_close's entries), pictures a second, the logic's ticks a second
(K lines), the cells sent a picture, and the R800's time a picture by class and by routine (samples x 0.2 ms / the
window's pictures). The classes add up to the window's time a picture (its span / its pictures); the samples missing
from the window (a sampler gap) are printed, never spread over the classes.
"""
import argparse
import bisect
import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "k4l"))
import k4l_prof  # noqa: E402  (its namer and the source files' labels)

DT = 0.0002

# The brief's classes, by routine (first match) and then by source file. "?" lists what is left to name.
CLASS_ROUTINE = [
    # the waits: the main loop's wait for the next tick's frame, v9_pic's wait for the last picture's blank, the
    # command engine's waits
    ("wait", ("wait_tick", "cad_set", "vp0", "vpw", "v9_wcmd", "cmd_wait", "v9w", "vwait")),
    ("cells", ("cell_send", "cell_up", "cs_", "cu_", "cell_")),
    ("isr", ("ISR_RAM", "PCM_ISR", "ISR8_AT", "SW_RAM", "isr", "pcm_", "psg", "ps0", "ps1", "btv")),
]
CLASS_FILE = {
    "isr.asm": "isr", "isrfar.asm": "isr", "sound.asm": "isr", "opl4.asm": "isr",
}


def cls_of(area, rt, f, rules):
    if area == "snd" or rt in ("ISR_RAM", "PCM_ISR", "ISR8_AT", "SW_RAM"):
        return "isr"
    if area == "bios":
        return "bios"
    for c, pre in rules:
        for p in pre:
            if p[0] == "@":
                continue
            if rt == p or (p.endswith("*") and rt.startswith(p[:-1])):
                return c
    for c, pre in rules:
        if "@" + f in pre:
            return c
    if area == "snd":
        return "isr"
    if f in CLASS_FILE:
        return CLASS_FILE[f]
    if f.startswith("opl4"):
        return "isr"
    if area == "bios":
        return "bios"
    return "?" + (f or area)


LABDEF = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*):(.*)$")


def src_defs():
    """label -> its first source file, and label -> every file defining it (code labels only: "name: equ" lines,
    whatever their spacing, are constants; k4l_prof.src_files kept those with wide spacing, e.g. LV_CY, RJ_VY6)."""
    every, defs = {}, {}
    for f in sorted((k4l_prof.ROOT / "msx").rglob("*")):
        if f.suffix not in (".asm", ".inc"):
            continue
        for line in f.read_text(errors="replace").splitlines():
            m = LABDEF.match(line)
            if not m or re.match(r"\s*(equ|=|defl)\b", m.group(2), re.I):
                continue
            every.setdefault(m.group(1), f.name)
            defs.setdefault(m.group(1), [])
            if f.name not in defs[m.group(1)]:
                defs[m.group(1)].append(f.name)
    return every, defs


class file_fixer(dict):
    """label -> source file, the area's own where a label is defined in several files: each labels file's labels in
    its area (page 0: FAR31's 0100h-3FFFh; A000h-BFFFh for a far bank; 4000h-7FFFh the main code) vote for the files
    that define them alone; an ambiguous label takes the area's most voted file among its definitions."""

    def __init__(self, stem, defs):
        super().__init__()
        self.defs = defs
        self.area_files = {}
        tabs = [(".far31.labels", 0x0100, 0x4000, "render"), (".labels", 0x4000, 0x8000, "main"),
                (".snd.labels", 0x8000, 0xA000, "snd")]
        for k in [""] + [str(n) for n in range(2, 40)]:
            tabs.append((f".far{k}.labels", 0xA000, 0xC000, f"far{k}"))
        for suf, lo, hi, area in tabs:
            f = Path(str(stem) + suf)
            if not f.exists():
                continue
            votes = {}
            names = []
            for line in f.read_text().splitlines():
                p = line.split()
                if len(p) == 3 and p[1] == "equ" and p[0].endswith(":"):
                    n, v = p[0][:-1], int(p[2].lstrip("$"), 16)
                    if lo <= v < hi and n in defs:
                        names.append(n)
                        if len(defs[n]) == 1:
                            votes[defs[n][0]] = votes.get(defs[n][0], 0) + 1
            self.area_files[area] = votes
        self.cur = None

    def pick(self, area, rt):
        d = self.defs.get(rt)
        if not d:
            return ""
        if len(d) == 1:
            return d[0]
        v = self.area_files.get(area, {})
        return max(d, key=lambda f: v.get(f, 0))

    def get(self, rt, default=""):
        return self.pick(self.cur, rt) if self.cur else (self.defs.get(rt, [default])[0])


def read_rules(cp):
    """the class file's lines ("CLASS NAME ..."), before the built-in rules"""
    extra = []
    if cp.exists():
        for ln in cp.read_text().splitlines():
            w = ln.split("#")[0].split()
            if len(w) >= 2:
                extra.append((w[0], tuple(w[1:])))
    return extra + list(CLASS_ROUTINE)


# Code that runs in page 0's RAM buffers, copied there from a far bank: msx/v9k/v9van.asm's RAM part (vv_ram: VZ_RAM =
# SATBUF + 256 = 3500h, assembled there: FAR33's labels 3500h-35CBh) and msx/v9k/v9boot.asm's vs_key (VS_RAM = 3D00h,
# LINECNT's RAM: the store's keys). Without this, k4l_prof's namer gives them the last page-0 label below (REMAP3, lt_on).
RAMRUN = [(0x3500, 0x35CC, "far33"), (0x3D00, 0x3E00, "vs_key")]
_ramrun = {}


class _All:
    def __contains__(self, x):
        return True


def init_ramrun(stem):
    for lo, hi, src in RAMRUN:
        if src != "vs_key":
            _ramrun[src] = k4l_prof.labels(Path(str(stem) + f".{src}.labels"), _All(), lo, hi)


def rename(name0, pcv, r0, sha, stem=None):
    if r0 == 1:
        for lo, hi, src in RAMRUN:
            if lo <= pcv < hi:
                if src == "vs_key":
                    return "render", "vs_key@3D00"
                tab = _ramrun.get(src)
                if tab is None and stem is not None:
                    tab = _ramrun[src] = k4l_prof.labels(Path(str(stem) + f".{src}.labels"), None, lo, hi)
                if tab:
                    i = bisect.bisect_right(tab[0], pcv) - 1
                    if i >= 0:
                        return "render", tab[1][i]
                return "render", f"ramrun{lo:04x}"
    return name0(pcv, r0, sha)


def load(prof, wins):
    lo = min(a for a, _ in wins)
    hi = max(b for _, b in wins)
    smp, pics, ticks = [], [], []
    with open(prof) as fh:
        for ln in fh:
            c = ln[0]
            if c == "M":
                continue
            p = ln.split()
            if c == "P":
                t = float(p[1])
                if lo <= t < hi:
                    pics.append((t, int(p[2])))
                continue
            if c == "K":
                t = float(p[1])
                if lo <= t < hi:
                    ticks.append(t)
                continue
            if len(p) != 5:
                continue
            t = float(p[4])
            if lo <= t < hi:
                smp.append((int(p[0], 16), int(p[1]), int(p[2]), int(p[3]), t))
    return smp, pics, ticks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stem")
    ap.add_argument("prof")
    ap.add_argument("--win", nargs="*", type=float, default=[])
    ap.add_argument("--auto5", nargs=2, type=float)
    ap.add_argument("--top", type=int, default=12)
    ap.add_argument("--inclass", type=int, default=6, help="the top routines printed in each class's line")
    ap.add_argument("--classes", default=str(HERE / "m2pf_classes.txt"))
    ap.add_argument("--json")
    a = ap.parse_args()
    wins = list(zip(a.win[::2], a.win[1::2]))
    if a.auto5:
        t = a.auto5[0]
        while t < a.auto5[1] - 0.05:
            wins.append((t, min(t + 5.0, a.auto5[1])))
            t += 5.0
    rules = read_rules(Path(a.classes))
    every, defs = src_defs()
    name0 = k4l_prof.namer(Path(a.stem), dict(every))
    fix = file_fixer(Path(a.stem), defs)
    init_ramrun(a.stem)

    def name(pcv, r0, sha):
        return rename(name0, pcv, r0, sha)

    every = fix
    smp, pics, ticks = load(a.prof, wins)
    out = []
    for w0, w1 in wins:
        s = [x for x in smp if w0 <= x[4] < w1]
        pc = [p for p in pics if w0 <= p[0] < w1]
        nt = sum(1 for t in ticks if w0 <= t < w1)
        span = w1 - w0
        npic = len(pc)
        want = round(span / DT)
        byc, byr = Counter(), Counter()
        for pcv, r0, sha, sh8, t in s:
            area, rt = name(pcv, r0, sha)
            every.cur = area
            f = every.get(rt, "")
            c = cls_of(area, rt, f, rules)
            byc[c] += 1
            byr[(c, area, rt, f)] += 1
        per = 1000.0 * DT / max(1, npic)
        row = dict(w0=w0, w1=w1, span=span, pics=npic, pps=npic / span, tps=nt / span,
                   cells=sum(p[1] for p in pc) / max(1, npic), samples=len(s), want=want,
                   ms_pic=1000.0 * span / max(1, npic),
                   classes={k: v * per for k, v in byc.items()},
                   routines=[(k, v * per) for k, v in byr.most_common(max(1, a.top))])
        out.append(row)
        print(f"=== {w0:.2f}-{w1:.2f} s: {npic} pictures, {row['pps']:.2f}/s, ticks {row['tps']:.2f}/s, "
              f"{row['ms_pic']:.2f} ms a picture, cells {row['cells']:.2f} a picture, samples {len(s)}/{want}")
        for k, v in sorted(row["classes"].items(), key=lambda kv: -kv[1]):
            tops = sorted(((rt, n * per) for (c, ar, rt, f), n in byr.items() if c == k), key=lambda x: -x[1])[:a.inclass]
            ins = " ".join(f"{rt} {x:.2f}" for rt, x in tops) if a.inclass else ""
            print(f"  {k:24s} {v:7.2f} ms  {100 * v / row['ms_pic']:5.1f} %  {ins}")
        print(f"  {'(sum)':24s} {sum(row['classes'].values()):7.2f} ms  (missing samples {want - len(s)})")
        for (c, area, rt, f), v in (row["routines"] if a.top else []):
            print(f"    {c[:10]:10s} {area[:7]:7s} {rt[:22]:22s} {f[:14]:14s} {v:7.2f}")
    if a.json:
        Path(a.json).write_text(json.dumps(out, indent=1, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
