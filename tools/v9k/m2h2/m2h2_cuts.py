#!/usr/bin/env python3
"""m2h2's cuts on map 2 against a MAME run, tick by tick (m2h2, 2026-12-13).

    m2h2_cuts.py COURSE MAME

COURSE: a course folder of tools/v9k/m2c/m2c_pilot.tcl run with tools/v9k/m2h2/m2h2_obs.tcl (m2h2_cut.txt, and
m2c_log.txt's "S tick code" sounds); MAME: a run of tools/mamewalk.lua with tools/mamewalk_map2.lua's pilot
(trace.txt). Ticks count from the round's start in both, as tools/v9k/m2c/m2c_ana.py counts them.

Prints:
- b11, the motorcycle's kill: each kill D, then the explosions and the wheels made after it, from D. The port's: BK
  (msx/bike.asm x_bk_death), X2 (map 2's second explosion, msx/far6.asm x7o1), WH (msx/bike2.asm x7_wheels) and its
  $25 sounds; MAME's: the motorcycle's (type 05) state set to 01, the explosions (type 0E) and wheels (type 06) made
  ("E +slot:type" events) and its $25 sounds, up to D + 16;
- b16, his shots' last place seen before they are freed, from the camera: by weapon, 0-based as the arcade's wp (the
  port's codes, msx/weapons.asm: 0-7 weapon 0, 8-15 weapon 2, 16-31 weapon 1; 48-63, weapon 3's, are not logged;
  MAME's: R's wp when the shot was first seen, a new shot told by its age, byte 12, starting again), the shots' count, the most and least dx and dy, and the count
  whose last dx lies beyond 263 (the bound maps 2-7 had before m2h2: camera + 263) and beyond 304 (the arcade's).
"""
import collections
import os
import sys


def port(d):
    cuts = [ln.split() for ln in open(os.path.join(d, "m2h2_cut.txt"))] \
        if os.path.exists(os.path.join(d, "m2h2_cut.txt")) else []
    s25 = []
    for ln in open(os.path.join(d, "m2c_log.txt")):
        f = ln.split()
        if len(f) == 3 and f[0] == "S" and f[2].upper() == "25":
            s25.append(int(f[1]))
    kills = []
    shots = collections.defaultdict(list)
    for f in cuts:
        if f[0] == "BK":
            kills.append({"D": int(f[1]), "slot": int(f[2]), "x": int(f[3]), "y": int(f[4]), "X2": [], "WH": []})
        elif f[0] in ("X2", "WH") and kills:
            kills[-1][f[0]].append(int(f[1]))
        elif f[0] == "SH":
            code, dx, dy = int(f[2]), int(f[3]), int(f[4])
            shots[0 if code < 8 else 2 if code < 16 else 1 if code < 32 else 3].append((dx, dy))
    return kills, s25, shots


def mame(d):
    kills, s25 = [], []
    shots = collections.defaultdict(list)
    live = {}                               # H idx -> (weapon, age, dx, dy) at the last line it was seen
    bike = {}                               # slot -> its last state byte
    for ln in open(os.path.join(d, "trace.txt")):
        if not ln.startswith("T "):
            continue
        f = ln.rstrip("\n").split(" | ")
        t = int(f[0].split()[1])
        p = {x.split(" ", 1)[0]: (x.split(" ", 1)[1] if " " in x else "") for x in f[1:]}
        cx, cy = (int(v) for v in p["cam"].split()[:2])
        if "25" in p.get("S", "").split():
            s25.append(t)
        ev = p.get("E", "").split()
        for item in p.get("O", "").split(";"):
            o = item.split()
            if len(o) > 5 and o[1] == "05":
                slot, st = int(o[0]), o[5]
                if st == "01" and bike.get(slot) not in (None, "01"):
                    kills.append({"D": t, "slot": slot, "x": int(o[3]), "y": int(o[4]), "ev": []})
                bike[slot] = st
        for k in kills:
            if 0 <= t - k["D"] <= 16:
                k["ev"] += [(t, e.split("/")[0]) for e in ev if e.startswith("+") and e.split(":")[1][:2] in ("0e", "06")]
        r = p["R"].split()
        wp = int(r[r.index("wp") + 1])
        seen = {}
        for item in p.get("H", "").split(";"):
            h = item.split()
            if len(h) < 4:
                continue
            i, age = int(h[0]), bytes.fromhex(h[3])[12]
            w = live[i][0] if i in live and age >= live[i][1] else wp   # the weapon held when the shot was made
            seen[i] = (w, age, int(h[1]) - cx, int(h[2]) - cy)
        for i, (w, age, dx, dy) in live.items():
            if i not in seen or seen[i][1] < age:      # gone, or a new shot in its place (its age starts again)
                shots[w].append((dx, dy))
        live = seen
    return kills, s25, shots


def shot_rows(shots):
    out = []
    for w in sorted(shots):
        v = shots[w]
        dx = [a for a, _ in v]
        dy = [b for _, b in v]
        out.append(f"  weapon {w}: {len(v)} shots; dx {min(dx)}..{max(dx)}, dy {min(dy)}..{max(dy)}; "
                   f"last dx over 263: {sum(1 for a in dx if a > 263)}, over 304: {sum(1 for a in dx if a > 304)}; "
                   f"last dy over 263: {sum(1 for b in dy if b > 263)}")
    return out or ["  none"]


def main(course, mrun):
    pk, ps, psh = port(course)
    mk, ms, msh = mame(mrun)
    print(f"b11, the motorcycle's kill ({course} against {mrun}):")
    for k in mk:
        evs = ", ".join(f"D+{t - k['D']} {e}" for t, e in k["ev"])
        snd = [t - k["D"] for t in ms if 0 <= t - k["D"] <= 16]
        print(f"  MAME: D {k['D']} slot {k['slot']} at ({k['x']}, {k['y']}): {evs or 'nothing made'}; "
              f"$25 at D+{snd}")
    if not mk:
        print("  MAME: no motorcycle killed")
    for k in pk:
        snd = [t - k["D"] for t in ps if 0 <= t - k["D"] <= 16]
        print(f"  port: D {k['D']} slot {k['slot']} at ({k['x']}, {k['y']}): second explosion at "
              f"D+{[t - k['D'] for t in k['X2']]}, the wheels at D+{[t - k['D'] for t in k['WH']]}; $25 at D+{snd}")
    if not pk:
        print("  port: no motorcycle killed")
    print("b16, his shots' last place seen before they are freed (dx, dy from the camera):")
    print("  MAME:")
    print("\n".join("  " + r for r in shot_rows(msh)))
    print("  port:")
    print("\n".join("  " + r for r in shot_rows(psh)))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
