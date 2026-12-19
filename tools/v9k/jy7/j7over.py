#!/usr/bin/env python3
"""The lines over 16 of the running fight and who stands on them (step jy7): j7over.py RUNDIR [...] [--v]

From the real sprite table of every picture kept (tools/v9k/jy7/j7.tcl): the visible entries of each line, the HUD's first, and what
each belongs to (the objects in their order from the state, a record's cells one after the other). Prints the pictures, how many have a
line over 16, the most, whose entries stand on the worst line, and whose are lost (the 17th on, the list's order).
"""
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import j7cmp as J  # noqa: E402


def kind(o, e, d):
    if isinstance(e, str):
        return "robo"
    for k, c in (("VEH", 4), ("RIDER", 2), ("ARM", 2), ("CLAW", 8), ("TIP", 2), ("VCOV", 46), ("HELD", 12), ("EXPL", 36)):
        if o[f"M4_{k}"] <= e < o[f"M4_{k}"] + c:
            return {"RIDER": "crew", "VCOV": "cover", "EXPL": "expl"}.get(k, k.lower())
    g = d.e["V9_GR_BASE"]
    if g <= e < g + 4:
        return "gren"
    return "other"


def owners(s, d):
    """Each entry's owner: the HUD's, then the objects' cells that stand on the screen (put_s's own test), the covering cells."""
    o = d.o
    out = ["hud"] * s.st["hud"][0]
    part = "front"
    cov = s.st["m7_cvn"][0]
    for e in s.obj:
        if len(e) < 4:
            if e[0] == "R1":
                part = "r1"
            if e[0] == "L3":
                part = "l3"
            if e[0] == "L2":
                out += ["cover"] * cov
                part = "crowd"
            continue
        n = int(e[0]) if e[0].lstrip("-").isdigit() else e[0]
        k = kind(o, n, d)
        if k == "cover":
            continue
        if k == "other":
            k = "crowd" if part == "crowd" else "rider" if part in ("r1",) or isinstance(n, int) and 2510 <= n <= 2540 and part == "front" else "shot"
        for place, bank, flash, ox, oy in d.rec(d.number(n)):
            x, y = int(e[1]) + ox, int(e[2]) + oy
            if flash and (s.st["tk"][0] & 1):
                continue
            if -16 < x < 256 and -16 < y < 212:
                out.append(k)
    return out


def main(argv):
    d = J.P.Data()
    for run in [a for a in argv[1:] if not a.startswith("--")]:
        n, over, mx, lost, worst = 0, 0, 0, Counter(), []
        by = Counter()
        for f in sorted(Path(run).glob("p*.j7")):
            s = J.Shot(str(f)[:-3])
            own = owners(s, d)
            t = [(i, y, x, a) for i, y, p, x, a in s.table() if not a & 0x10]
            n += 1
            lines = {}
            for i, y, x, a in t:
                for k in range(16):
                    q = (y + k) & 255
                    if q < 212:
                        lines.setdefault(q, []).append(i)
            w = max(lines, key=lambda q: len(lines[q]))
            m = len(lines[w])
            if m > 16:
                over += 1
                g = [own[i] if i < len(own) else "?" for i in lines[w]]
                worst.append((m, f.stem, s.st["t"][0], w, dict(Counter(g)), dict(Counter(g[16:])), s.st["nsat"][0], len(own)))
                for q, l in lines.items():
                    for i in l[16:]:
                        lost[own[i] if i < len(own) else "?"] += 1
                by["with explosions" if "expl" in g else "without"] += 1
            mx = max(mx, m)
        print(f"{run}: {n} pictures, {over} with a line over 16 ({dict(by)}), the most {mx}; line-entries lost {dict(lost)}")
        for w in sorted(worst, reverse=True, key=lambda w: w[0])[:60 if "--v" in argv else 8]:
            print("  ", *w)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
