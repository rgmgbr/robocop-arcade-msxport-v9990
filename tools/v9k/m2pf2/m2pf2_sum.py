#!/usr/bin/env python3
"""tools/v9k/m2pf2/m2pf2_sum.py (m2pf2, 2026-12-13): per build, the van's windows of tools/v9k/m2pf2/m2pf2_tab.sh's
van_clr.txt and van_cls.txt (T to the van, the fight's first 5 s, the passengers' second 5 s): pictures and ticks a
second, the logic's ms a tick (classes logic + solids + ground, and m2pf's scroll-classed m4_sbx), and chosen routines'
ms a second.

    m2pf2_sum.py RUNS_DIR ... [--r sdt1,sdt2,...]"""
import re
import sys

WIN = ["T to the van", "fight 1st 5 s", "passengers 2nd 5 s"]


def parse(f, routs):
    out = []
    cur = None
    for ln in open(f):
        m = re.match(r"^=== ([\d.]+)-([\d.]+) s: (\d+) pictures, ([\d.]+)/s, ticks ([\d.]+)/s, ([\d.]+) ms a picture", ln)
        if m:
            cur = {"pps": float(m.group(4)), "tps": float(m.group(5)), "cls": {}, "r": {}}
            out.append(cur)
            continue
        m = re.match(r"^  (\w+)\s+([\d.]+) ms", ln)
        if m and cur is not None:
            cur["cls"][m.group(1)] = float(m.group(2))
            continue
        m = re.match(r"^    (\w+)\s+\w+\s+(\S+)\s+\S+\s+([\d.]+)", ln)
        if m and cur is not None and (m.group(2) in routs or (m.group(2) == "m4_sbx")):
            cur["r"][m.group(2)] = cur["r"].get(m.group(2), 0) + float(m.group(3))
    return out


def main():
    routs = []
    args = sys.argv[1:]
    if "--r" in args:
        routs = args[args.index("--r") + 1].split(",")
        args = args[:args.index("--r")]
    for d in args:
        for mach, f in (("GT", "van_clr.txt"), ("ST", "van_cls.txt")):
            for name, w in zip(WIN, parse(f"{d}/t/{f}", routs)):
                lg = sum(w["cls"].get(c, 0) for c in ("logic", "solids", "ground")) + w["r"].get("m4_sbx", 0)
                per_tick = lg * w["pps"] / w["tps"]
                rr = " ".join(f"{r} {w['r'].get(r, 0) * w['pps']:.1f}" for r in routs)
                print(f"{d.rstrip('/').split('/')[-1]:7s} {mach} {name:19s} {w['pps']:6.2f}/s ticks {w['tps']:5.2f}/s "
                      f"logic {lg * w['pps']:6.1f} ms/s = {per_tick:5.2f} ms a tick | {rr}")


if __name__ == "__main__":
    main()
