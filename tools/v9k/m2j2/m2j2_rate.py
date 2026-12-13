#!/usr/bin/env python3
"""tools/v9k/m2j2/m2j2_rate.py (m2j2, 2026-12-13): map 2's picture rate in the van's arena by the van's phase.

    m2j2_rate.py COURSE [COURSE ...]

COURSE: a course folder of tools/v9k/m2c/m2c_pilot.tcl (k4i_pics.txt: "t tick most line" at each picture's sat_close
end; m2c_log.txt: "T n t keys x y st aim close camx camxw camy edph vqset vqt exj von vx vhp vnp ..." a line a tick,
"F n 1" FL_CLEAR). The phases (the van's vn_on, field von): T to the van (edph set, von 255), rocking (von 1, the
fight), rolling (von 2, D to S), stopped (von 3, S to FL_CLEAR, the passengers). For each: its ticks, seconds, the
pictures closed in it, pictures a second and ms a picture; then the van's moved ticks (vx changed) in the fight."""
import sys


def phases(course):
    ticks = {}
    t_clear = None
    for ln in open(f"{course}/m2c_log.txt"):
        w = ln.split()
        if not w:
            continue
        if w[0] == "T" and len(w) >= 20:
            ticks[int(w[1])] = (float(w[2]), int(w[12]), int(w[16]), int(w[17]))
        elif w[0] == "F" and t_clear is None:
            t_clear = int(w[1])
    ph = {}
    for n in sorted(ticks):
        t, edph, von, vx = ticks[n]
        if t_clear is not None and n > t_clear:
            break
        if edph == 0:
            continue
        name = {255: "T to the van", 0: "T to the van", 1: "rocking", 2: "rolling", 3: "stopped"}.get(von)
        if name is None:
            continue
        p = ph.setdefault(name, {"n0": n, "n1": n, "t0": t, "t1": t, "moved": 0, "last_vx": None})
        p["n1"], p["t1"] = n, t
        if p["last_vx"] is not None and vx != p["last_vx"]:
            p["moved"] += 1
        p["last_vx"] = vx
    pics = []
    for ln in open(f"{course}/k4i_pics.txt"):
        w = ln.split()
        if len(w) >= 2:
            pics.append((float(w[0]), int(w[1])))
    out = []
    for name in ("T to the van", "rocking", "rolling", "stopped"):
        if name not in ph:
            continue
        p = ph[name]
        n = sum(1 for t, k in pics if p["n0"] <= k <= p["n1"])
        sec = p["t1"] - p["t0"]
        rate = n / sec if sec > 0 else 0.0
        out.append((name, p["n0"], p["n1"], sec, n, rate, 1000.0 / rate if rate else 0.0, p["moved"]))
    return out


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    for c in argv[1:]:
        print(c)
        for name, n0, n1, sec, n, rate, ms, moved in phases(c):
            print(f"  {name:13s} ticks {n0}-{n1} ({n1 - n0 + 1}), {sec:7.2f} s, {n:4d} pictures, {rate:6.2f}/s, "
                  f"{ms:6.1f} ms a picture; the van moved in {moved} ticks")


if __name__ == "__main__":
    main(sys.argv)
