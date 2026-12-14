#!/usr/bin/env python3
"""tools/v9k/m2y/m2y_fire.py (m2y, 2026-12-13): the van's riders' fire, the port's against MAME's, by rider.
The port: a course of tools/v9k/m2y/m2y_wp.tcl run with ::m2y_fire 1 (wp_for.txt's F lines: each eb_fire with the
working slot's shooter); a rider is type 01 variant 5, rider 1 (record 68) at the van's x - 40, rider 2 (69) at x - 16
(msx/van.asm vl_rider's callers): told by en_x - vn_x. MAME: a run's timeline.txt (tools/mamewalk.lua): the riders are
made by van_spawn+$40 (rider 1) and van_spawn+$66 (rider 2) in their object slots; a "fired" line names its shooter's
slot; a rider's life ends at its slot's "killed" or "gone" line.

    m2y_fire.py COURSE [COURSE ...] --mame RUN [RUN ...]
    m2y_fire.py --mame x --match COURSE RUN   (each port rider shot matched to a MAME fired line: tick +-1, source +-2
                                               px, direction; MAME's fired lines name a projectile slot, not the shooter;
                                               --dt N: MAME's tick + N, the van's own offset)"""
import re
import sys


def port(c, full=False):
    r = {1: [], 2: []}
    for ln in open(f"{c}/wp_for.txt"):
        w = ln.split()
        if not w or w[0] != "F":
            continue
        d = dict(zip(w[2::2], w[3::2]))
        if d["type"] != "01" or d["var"] != "5":
            continue
        dx = int(d["x"]) - int(d["vnx"])
        r[1 if dx < -28 else 2].append((int(w[1]), int(d["bx"]), int(d["by"]), int(d["dir"])) if full else int(w[1]))
    return r


DIRS = {"8": 8, "2": 2, "4": 4, "6": 6}


def mfired(run):
    out = []
    for ln in open(f"{run}/timeline.txt"):
        w = ln.rstrip("\n").split("\t")
        if len(w) >= 5 and w[3] == "fired":
            m = re.search(r"from \((-?\d+), (-?\d+)\) direction (\d+)", w[4])
            if m:
                out.append((int(w[0]), int(m.group(1)), int(m.group(2)), int(m.group(3))))
    return out


def match(c, run, dt=0):
    """each port rider shot against MAME's fired lines: the same tick (+-1), source (+-2 px) and direction"""
    p = port(c, True)
    mf = mfired(run)
    used = set()
    for k in (1, 2):
        hit, miss = [], []
        for t, x, y, d in p[k]:
            j = next((i for i, (mt, mx, my, md) in enumerate(mf) if i not in used and abs(mt + dt - t) <= 1
                      and abs(mx - x) <= 2 and abs(my - y) <= 2 and md == d), None)
            if j is None:
                miss.append(t)
            else:
                used.add(j)
                hit.append(t if mf[j][0] + dt == t else f"{t}/{mf[j][0]}")
        print(f"  {c} vs {run}: rider {k}: {len(p[k])} shots, {len(hit)} as MAME's {hit}; not in MAME {miss}")
    t0 = min((t for k in (1, 2) for t, *_ in p[k]), default=0)
    t1 = max((t for k in (1, 2) for t, *_ in p[k]), default=0)
    left = [(t, x, y, d) for i, (t, x, y, d) in enumerate(mf) if i not in used and t0 - 40 <= t + dt <= t1 + 40 and y >= 590 and x > 1340]
    print(f"  MAME's other shots from y >= 590 in the riders' window {t0 - 40}-{t1 + 40}: {left}")


def mame(run):
    slot, life, r = {}, {}, {1: [], 2: []}
    for ln in open(f"{run}/timeline.txt"):
        if ln.startswith("#"):
            continue
        w = ln.rstrip("\n").split("\t")
        if len(w) < 5:
            continue
        t, kind, rest = int(w[0]), w[3], w[4]
        m = re.search(r"slot (\d+)", rest)
        if kind == "made" and "van_spawn+$40" in rest and m:
            slot[int(m.group(1))] = 1
        elif kind == "made" and "van_spawn+$66" in rest and m:
            slot[int(m.group(1))] = 2
        elif kind in ("killed", "gone") and m and int(m.group(1)) in slot:
            life[slot.pop(int(m.group(1)))] = t
        elif kind == "fired" and m and int(m.group(1)) in slot:
            r[slot[int(m.group(1))]].append(t)
    return r, life


def main():
    a = sys.argv[1:]
    k = a.index("--mame")
    for c in a[:k]:
        p = port(c)
        print(f"{c}: rider 1 {len(p[1])} shots {p[1]}; rider 2 {len(p[2])} shots {p[2]}")
    if "--match" in a:
        j = a.index("--match")
        match(a[j + 1], a[j + 2], int(a[a.index("--dt") + 1]) if "--dt" in a else 0)
        return
    for run in a[k + 1:]:
        m, life = mame(run)
        print(f"MAME {run}: rider 1 {len(m[1])} shots {m[1]}; rider 2 {len(m[2])} shots {m[2]}; their ends {life}")


if __name__ == "__main__":
    main()
