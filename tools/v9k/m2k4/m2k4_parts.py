#!/usr/bin/env python3
"""A picture's parts around map 2's stretch switches (m2k4, 2026-12-13): m2k4_parts.py PROBE

PROBE: tools/v9k/m2k4/m2k4_probe.tcl's log with ::m2k4_pp's parts (P v9_pic, V its wait's end, H hud_build, G its rows'
build, Q hs_build, O obj_shots, Z sat_close) and S, W, B, C. A picture: from one P to the next. For each: its length
(frames), the head (V to H: the camera, scn_chk2 with m4_chk, the columns), the HUD (H to O), the rest (O to the next
P); G and Q seen; the blocks built ahead (B) and the bottom cells built by map 1's path (C) in it. Prints the five
before and after each switch picture (the one holding the S), and the course's medians.
"""
import statistics
import sys

FR = 1 / 59.94


def main():
    ev = [l.split() for l in open(sys.argv[1]) if l.strip()]
    pics = []
    cur = None
    for e in ev:
        k, t = e[0], float(e[-1])
        if k == "P":
            if cur:
                cur["end"] = t
                pics.append(cur)
            cur = {"P": t, "B": 0, "C": 0, "S": None}
        elif cur is None:
            continue
        elif k in ("V", "H", "G", "Q", "O", "Z"):
            cur.setdefault(k, t)
        elif k == "B":
            cur["B"] += 1
        elif k == "C":
            cur["C"] += 1
        elif k == "S":
            cur["S"] = int(e[1])
    pics = [p for p in pics if "H" in p and "O" in p and "V" in p]

    def parts(p):
        return ((p["end"] - p["P"]) / FR, (p["H"] - p["V"]) * 1000, (p["O"] - p["H"]) * 1000, (p["end"] - p["O"]) * 1000)

    allp = [parts(p) for p in pics]
    print(f"m2k4_parts: {len(pics)} pictures; medians: frames {statistics.median(a[0] for a in allp):.2f}, head "
          f"{statistics.median(a[1] for a in allp):.1f} ms, HUD {statistics.median(a[2] for a in allp):.1f} ms, rest "
          f"{statistics.median(a[3] for a in allp):.1f} ms; HUD with hs_build {statistics.median(parts(p)[2] for p in pics if 'Q' in p):.1f} ms"
          f" ({sum(1 for p in pics if 'Q' in p)} pictures), without {statistics.median(parts(p)[2] for p in pics if 'Q' not in p):.1f} ms")
    for i, p in enumerate(pics):
        if p["S"] is None:
            continue
        print(f"switch to stretch {p['S']} (picture {i}): frames / head ms / HUD ms / rest ms [G Q B C]")
        for j in range(i - 5, i + 6):
            if 0 <= j < len(pics):
                q = pics[j]
                f, h, u, r = parts(q)
                print(f"  {'*' if j == i else ' '}{j - i:+d}: {f:4.1f} / {h:5.1f} / {u:5.1f} / {r:5.1f}  "
                      f"[{'G' if 'G' in q else '-'} {'Q' if 'Q' in q else '-'} B{q['B']} C{q['C']}]")


if __name__ == "__main__":
    main()
