#!/usr/bin/env python3
"""tools/v9k/m2pf/m2pf_mat.py (m2pf, 2026-12-13): m2pf_prof.py's window tables as one matrix, a row a window: its
pictures a second, ms a picture, and each class's ms a picture (the classes add up to the ms a picture, less the
missing samples' share).

    m2pf_mat.py TABLE [TABLE ...] [--md]"""
import re
import sys

CL = ["logic", "ground", "gate", "isr", "bands", "crowd", "solids", "scroll", "cells", "hud", "render", "chip", "list4", "d3_green",
      "vanjob", "unpack", "opening", "wait", "bios"]


def rows(fn):
    out, cur = [], None
    for ln in open(fn):
        m = re.match(r"=== ([\d.]+)-([\d.]+) s: (\d+) pictures, ([\d.]+)/s, ticks ([\d.]+)/s, ([\d.]+) ms", ln)
        if m:
            cur = dict(w=f"{m.group(1)}-{m.group(2)}", pics=int(m.group(3)), pps=float(m.group(4)),
                       tps=float(m.group(5)), ms=float(m.group(6)), c={})
            out.append(cur)
            continue
        m = re.match(r"  (\S+)\s+([\d.]+) ms\s+([\d.]+) %", ln)
        if m and cur is not None and m.group(1) != "(sum)":
            k = m.group(1)
            k = k if k in CL else "other"
            cur["c"][k] = cur["c"].get(k, 0) + float(m.group(2))
    return out


md = "--md" in sys.argv
for fn in [a for a in sys.argv[1:] if a != "--md"]:
    print(f"# {fn.split('/')[-1]}")
    cols = CL + ["other"]
    hdr = ["window", "pic/s", "tick/s", "ms/pic"] + cols
    print(("| " + " | ".join(hdr) + " |") if md else " ".join(f"{h[:6]:>6s}" for h in hdr))
    if md:
        print("|" + "---|" * len(hdr))
    for r in rows(fn):
        v = [r["w"], f"{r['pps']:.1f}", f"{r['tps']:.1f}", f"{r['ms']:.1f}"] + [f"{r['c'].get(k, 0):.1f}" for k in cols]
        print(("| " + " | ".join(v) + " |") if md else " ".join(f"{x:>6s}" if i else f"{x:>13s}" for i, x in enumerate(v)))
