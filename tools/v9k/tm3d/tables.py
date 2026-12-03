#!/usr/bin/env python3
"""TM3D: alloc.py's JSON as the report's tables (markdown): every changed colour by element and every lost colour.

    tables.py ALLOC.json > OUT.md
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import alloc as AL  # noqa: E402

NAMES = {"A": "A, the HUD gives way", "B": "B, the scenery gives way", "C": "C, a mix: the score, TIME and the bars exact"}


def cams(rs):
    s = ", ".join(f"{p}-{q}" if p != q else f"{p}" for p, q in rs[:5])
    return s + (f" (+{len(rs) - 5} spans)" if len(rs) > 5 else "")


def main(argv):
    js = json.load(open(argv[1]))
    for k, a in js["allocations"].items():
        print(f"\n### {NAMES[k]}: every changed colour\n")
        lay = {n: v for n, v in a["layers"].items()}
        hx = {int(b): [tuple(c) for c in v] for b, v in (a["H"] or {}).items()}
        hs = "; ".join(f"bank {b}: {len(v)} ({', '.join(map(str, v))})" for b, v in sorted(hx.items())) or \
            "none (every HUD element in the characters' bank 2 or 3)"
        print(f"Banks: layer A in bank {lay['A']['bank']} ({lay['A']['free']} entries of its own a picture), layer B in "
              f"bank {lay['B']['bank']} ({lay['B']['free']} of its own); the HUD's exact colours: {hs}.\n")
        print("| Element | Arcade (test ROM 26) | New | dE | Reads as another colour? | Cameras | Pixels (sum over cameras or HUD snapshots) |")
        print("|---|---|---|---|---|---|---|")
        for r in sorted(a["changes"], key=lambda r: (r["element"], -r["dE"])):
            print(f"| {r['element']} | {tuple(r['arcade'])} | {tuple(r['new'])} | {r['dE']} | "
                  f"{'; '.join(r['flags']) if r['flags'] else '-'} | {cams(r['cameras'])} | {r['pixels']} |")
        by = {}
        for r in a["changes"]:
            by.setdefault(r["element"], []).append(r)
        print("\nBy element: " + "; ".join(f"{e}: {len(rs)} (worst dE {max(r['dE'] for r in rs)}, "
                                            f"{sum(bool(r['flags']) for r in rs)} flagged)" for e, rs in sorted(by.items())) + ".")
        print(f"\n**Lost colours** (distinct arcade colours shown as one in the same picture; the characters' 30 counted as "
              f"always on screen): **at most {a['lost_max']} in one picture**, {len(a['lost'])} groups. The worst member's "
              f"dE tells a near-invisible loss (under 3) from a visible one.\n")
        print("| Arcade colours | Shown as | Worst dE | Cameras |")
        print("|---|---|---|---|")
        for g in a["lost"]:
            w = max(AL.de(tuple(c), tuple(g["new"])) for c in g["arcade"])
            print(f"| {', '.join(str(tuple(c)) for c in g['arcade'])} | {tuple(g['new'])} | {w:.1f} | {cams(g['cameras'])} |")


if __name__ == "__main__":
    main(sys.argv)
