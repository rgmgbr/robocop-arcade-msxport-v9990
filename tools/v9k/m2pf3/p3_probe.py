#!/usr/bin/env python3
"""tools/v9k/m2pf3/p3_probe.py (m2pf3, 2026-12-13): tools/v9k/m2pf3/p3_probe.tcl's events by window.
    p3_probe.py PROBE.txt T0 T1 [T0 T1 ...]
A line a window: pictures; the HUD's entries and the objects' a picture; cell_up's calls a picture (the store's LMMM and
the CPU's uploads), the CPU keys seen before in the round (re-uploads) and new; FAR30's hs_build / hs_same / hud_cells
and FAR33's m3_cell / m3_top a picture."""
import sys
from collections import Counter


def main(argv):
    ev = []
    t = 0.0
    for ln in open(argv[1]):
        w = ln.split()
        if not w:
            continue
        if w[0] == "P" and len(w) >= 4:
            t = float(w[1])
            ev.append(("P", t, int(w[2]), int(w[3])))
        elif w[0] == "C" and len(w) >= 3:
            ev.append(("C", t, int(w[1]), int(w[2])))
        elif w[0] in ("H", "M"):
            ev.append((w[0] + w[1], t))
    wins = [float(x) for x in argv[2:]]
    for w0, w1 in zip(wins[::2], wins[1::2]):
        seen = set()
        for e in ev:
            if e[0] == "C" and e[1] < w0 and e[3]:
                seen.add(e[2])
        pics = [e for e in ev if e[0] == "P" and w0 <= e[1] < w1]
        n = max(1, len(pics))
        hud = sum(e[2] for e in pics) / n
        obj = sum(e[3] - e[2] for e in pics) / n
        c = Counter()
        keys = Counter()
        for e in ev:
            if not (w0 <= e[1] < w1):
                continue
            if e[0] == "C":
                if e[3]:
                    c["cpu"] += 1
                    c["re" if e[2] in seen else "new"] += 1
                    keys[e[2]] += 1
                    seen.add(e[2])
                else:
                    c["lmmm"] += 1
            elif e[0] != "P":
                c[e[0]] += 1
        print(f"{w0:.2f}-{w1:.2f}: {len(pics)} pictures; entries a picture: HUD {hud:.1f}, objects {obj:.1f}; cell_up a "
              f"picture: store {c['lmmm']/n:.2f}, CPU {c['cpu']/n:.2f} (re-uploads {c['re']/n:.2f}, new {c['new']/n:.2f}, "
              f"distinct keys {len(keys)}); HUD a picture: hs_build {c['Hb']/n:.2f}, hs_same {c['Hs']/n:.2f}, hud_cells "
              f"{c['Hc']/n:.2f}; m3_cell {c['Mc']/n:.2f}, m3_top {c['Mt']/n:.2f}")


if __name__ == "__main__":
    main(sys.argv)
