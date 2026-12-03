#!/usr/bin/env python3
"""tools/v9k/k4i/k4i_mame.py (K4i, 2026-12-03): each enemy's entry tick, the port's against the arcade's on the same keys.

    k4i_mame.py RUN MAMEDIR [MAXTICK]

RUN: a tools/v9k/k4i/k4i_go.tcl run (OUT/k4f_log.txt "E t tick camxw slot rec": an enemy out of its queue into a slot;
OUT/k4i_keys.txt "tick keys cam_x"). MAMEDIR: tools/mamewalk.lua's run on that run's keys, tick by tick (MAMEWALK_KEYS
=@keys.txt from k4i_keys.txt, MAMEWALK_POKE=energy, MAMEWALK_ROUND=1), its trace.txt ("T tick ... | cam X Y | ... | E
+slot:type.variant@x,y/recN": obj_spawn of record N). The port's tick k is MAME's tick k (K3l). Only the round's first
pass (until the port's camera goes back) and the records both sides spawned are compared; a record the arcade spawned
and the port never let out of its queue in that pass is listed apart. Stretches by the arcade's camera at its spawn as
K4h's (below 560, 560-999, 1000 on) and the fight (the camera at its end: CAM_MAX 1280 + 256 = 1536 in MAME's terms, its
trace's cam being the port's cam_x + 256; K4j: K4i's 1536 + 256 was never reached, so no record counted there). Prints, by stretch: records, those later than the arcade, the late ticks summed, the
longest; and the tick where the two cameras first part by more than 8 pixels (the courses differ from there on).
"""
import re
import sys

ORDER = ("before", "cross", "after", "fight")


def stretch(cam):
    if cam >= 1536:
        return "fight"
    c = cam - 256
    return "before" if c < 560 else "cross" if c < 1000 else "after"


def main(argv):
    run, mdir = argv[1], argv[2]
    maxt = int(argv[3]) if len(argv) > 3 else 10 ** 9
    port, last = {}, 0
    for line in open(run + "/k4f_log.txt"):
        p = line.split()
        if p and p[0] == "E":
            tick, cam, rec = int(p[2]), int(p[3]), int(p[5]) & 127
            if cam < last - 200 or tick > maxt:
                break
            last = cam
            port.setdefault(rec, (tick, cam))
    pcam = {}
    for line in open(run + "/k4i_keys.txt"):
        p = line.split()
        if len(p) == 3:
            pcam[int(p[0])] = int(p[2]) + 256
    arc, mcam = {}, {}
    for line in open(mdir + "/trace.txt"):
        if not line.startswith("T "):
            continue
        tick = int(line.split()[1])
        if tick > maxt:
            break
        m = re.search(r"\| cam (\d+) ", line)
        if m:
            mcam[tick] = int(m.group(1))
        for rec_t, rec in re.findall(r"\+\d+:([0-9a-f]{2})\.\d+@-?\d+,-?\d+/rec(\d+)", line):
            arc.setdefault(int(rec), (tick, mcam.get(tick, 0), rec_t))
    part = next((t for t in sorted(mcam) if t in pcam and abs(mcam[t] - pcam[t]) > 8), None)
    tot = {k: [0, 0, 0, 0] for k in ORDER}
    never = []
    for rec, (mt, mc, ty) in sorted(arc.items()):
        if rec not in port:
            if mt < (max(t for t, _ in port.values()) if port else 0):
                never.append((rec, ty, mt))
            continue
        pt = port[rec][0]
        k = stretch(mc)
        d = pt - mt
        tot[k][0] += 1
        if d > 0:
            tot[k][1] += 1
            tot[k][2] += d
            tot[k][3] = max(tot[k][3], d)
    print(f"{run.rstrip('/').split('/')[-1]} vs {mdir.rstrip('/').split('/')[-1]}: records both spawned {sum(v[0] for v in tot.values())}; "
          f"the cameras part at tick {part}")
    print("  by stretch (records, later than the arcade, late ticks summed, longest): " +
          "; ".join(f"{k} {v[0]}, {v[1]}, {v[2]}, {v[3]}" for k, v in tot.items()))
    print(f"  spawned by the arcade, not let out by the port in that pass (before the port's last entry): {len(never)} "
          + " ".join(f"rec{r}:${t}@{m}" for r, t, m in never))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
