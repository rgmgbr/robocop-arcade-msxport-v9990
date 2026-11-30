#!/usr/bin/env python3
"""The lines over 16 sprites of a run (K4a, 2026-11-30), from tools/v9k/v9lines.tcl's logs.

    v9lines.py RUNDIR [--map N] [--worst K]

Prints, for the pictures of map N (default 1), the street and ED-209's fight apart (ed_ph 0 or not):
- the pictures, those with a line over 16, the sprite-lines over 16 (the sprites the V9990 drops) and the most on a line;
- the lines over 16 by 8-line band;
- the groups on those lines (the HUD, RoboCop's shots, RoboCop, the bullets, each enemy type eXX, the crates' explosion,
  the crates, ED-209's smoke, gun and body): the mean sprites a line, and the lines a group's removal would bring to 16;
- the worst K pictures, with their lines and groups.
Exit 1 when a picture of map N has a line over 16.
"""
import argparse
import collections
import os


def groups_of(marks, n):
    """Each table entry's group, from the marks (name, nsat at the group's start), in v9_pic's order."""
    names = {"obj_shots": "shots", "obj_robo": "robo", "obj_bullets": "bullets", "obj_boom": "boom",
             "obj_crates": "crates", "obj_ed": "ed_smoke", "oe_ns": "ed_gun", "oe_body": "ed_body"}
    out = ["hud"] * n
    for name, at in marks:
        g = names.get(name) or ("e" + name[1:3] if name.startswith("s") else name)
        for i in range(at, n):
            out[i] = g
    return out


def parse(path, want_map):
    pics = []
    for line in open(path):
        if not line.startswith("P "):
            continue
        head, marks, sat, lc = [p.strip() for p in line.split("|")]
        _, npic, t, camx, edph, smap = head.split()
        if int(smap) != want_map:
            continue
        m = marks.split()
        marks = [(m[k], int(m[k + 1])) for k in range(0, len(m), 2)]
        sat = bytes.fromhex(sat)
        n = len(sat) // 4
        grp = groups_of(marks, n)
        ys = []
        for i in range(n):
            y = (sat[4 * i] + 1) & 255
            ys.append(y - 256 if y >= 240 else y)
        lc = bytes.fromhex(lc)
        over = {}
        for ln in range(212):
            if lc[ln] > 16:
                c = collections.Counter(grp[i] for i in range(n) if ys[i] <= ln < ys[i] + 16)
                over[ln] = (lc[ln], c)
        pics.append(dict(npic=int(npic), t=float(t), camx=int(camx), ed=int(edph) != 0, over=over))
    return pics


def secs(path, want_map):
    """The pictures of map N in all, from the per-second lines (the count at the last second of the map)."""
    first = last = None
    for line in open(path):
        p = line.split()
        if p[0] != "S":
            continue
        if int(p[4]) == want_map:
            if first is None:
                first = (float(p[1]), int(p[2]))
            last = (float(p[1]), int(p[2]), int(p[3]))
    return first, last


def report(title, pics, worst):
    sl = sum(c - 16 for p in pics for c, _ in p["over"].values())
    mx = max((c for p in pics for c, _ in p["over"].values()), default=0)
    nl = sum(len(p["over"]) for p in pics)
    print(f"{title}: {len(pics)} pictures with a line over 16; {nl} lines over 16; {sl} sprite-lines over 16; most {mx}")
    if not pics:
        return
    bands = collections.Counter(ln // 8 * 8 for p in pics for ln in p["over"])
    print("  lines (band: lines over 16):", " ".join(f"{b}-{b + 7}:{v}" for b, v in sorted(bands.items())))
    tot = collections.Counter()
    fix = collections.Counter()
    for p in pics:
        for c, g in p["over"].values():
            tot.update(g)
            for k, v in g.items():
                if c - v <= 16:
                    fix[k] += 1
    print("  groups (mean sprites on a line over 16; lines its removal brings to 16):",
          ", ".join(f"{k} {tot[k] / nl:.1f} ({fix[k]})" for k in sorted(tot, key=lambda k: -tot[k])))
    for p in sorted(pics, key=lambda p: -max(c for c, _ in p["over"].values()))[:worst]:
        lines = sorted(p["over"])
        c, g = p["over"][max(lines, key=lambda ln: p["over"][ln][0])]
        print(f"  t {p['t']:.2f} pic {p['npic']} camx {p['camx']}: lines {lines[0]}-{lines[-1]} ({len(lines)}), most {c}:",
              " ".join(f"{k}{v}" for k, v in sorted(g.items(), key=lambda kv: -kv[1])))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--map", type=int, default=1)
    ap.add_argument("--worst", type=int, default=6)
    a = ap.parse_args()
    pics = parse(os.path.join(a.run, "v9l_pic.txt"), a.map) if os.path.exists(os.path.join(a.run, "v9l_pic.txt")) else []
    first, last = secs(os.path.join(a.run, "v9l_sec.txt"), a.map)
    if last:
        print(f"map {a.map}: t {first[0]:.0f}-{last[0]:.0f} s, about {last[1] - first[1]} pictures"
              f" (pictures with a line over 16 to then: {last[2]})")
    report("the street (ED-209 not on)", [p for p in pics if not p["ed"]], a.worst)
    report("ED-209's fight", [p for p in pics if p["ed"]], a.worst)
    return 1 if pics else 0


if __name__ == "__main__":
    raise SystemExit(main())
