#!/usr/bin/env python3
"""tools/v9k/cr2/cr2_mame.py (CR2, 2026-12-12): round 1's first pass, the port's run against MAME's on its keys, by stretch.

    cr2_mame.py RUN MAMEDIR

RUN: a tools/v9k/cr2/cr2_go.tcl run (k4m_pics.txt, k4i_keys.txt, cr2_log.txt); MAMEDIR: `make walk` (tools/mamewalk.lua)
on that run's keys (keys_mame.txt: k4i_keys.txt's tick and keys), its trace.txt. Each side by its own camera (MAME's is the
port's cam_x + 256): before the cross street (cam_x below 560), the cross street (560-999), after it (1000-1279), the
camera's end until ED-209 comes (the port's ED_PH 2, the arcade's first tick with a $2C object), its fight (to ED_PH 3, to
its last $2C tick). On the window: the port's enemies in each picture (k4m_pics.txt's types), the arcade's objects of those
types on its 256 columns each tick (as tools/v9k/cr1/cr1_ana.py window counts them, but each side over its own ticks, not
tick by tick, so that the stretches past the courses' parting count too). Also ED-209's tick on each side and the camera's
end tick.
"""
import re
import sys

ENEMY = {0x01, 0x02, 0x1D, 0x2B, 0x05, 0x03}
ORDER = ("before", "cross", "after", "end", "fight")


def stretch(c):                         # the port's cam_x
    return "before" if c < 560 else "cross" if c < 1000 else "after" if c < 1280 else "end"


def main(argv):
    run, mdir = argv[1], argv[2]
    pcam, last = {}, 0
    for ln in open(run + "/k4i_keys.txt"):
        p = ln.split()
        if len(p) == 3:
            pcam[int(p[0])] = int(p[2])
    ph = {}
    for ln in open(run + "/cr2_log.txt"):
        p = ln.split()
        if p and p[0] == "PH" and int(p[2]) > 0 and int(p[4]) not in ph:
            ph[int(p[4])] = int(p[2])
    pend = next((k for k in sorted(pcam) if pcam[k] >= 1280), None)
    port = {k: [0, 0] for k in ORDER}
    lastc = 0
    for ln in open(run + "/k4m_pics.txt"):
        f = ln.rstrip("\n").split(" | ")
        tick = int(f[0].split()[2])
        c = pcam.get(tick, lastc)
        if c < lastc - 200 or (3 in ph and tick >= ph[3]):
            break
        lastc = c
        s = stretch(c)
        if s == "end" and 2 in ph and tick >= ph[2]:
            s = "fight"
        port[s][0] += 1
        port[s][1] += sum(1 for v in f[4].split(",") if v and int(v) in ENEMY)
    arc = {k: [0, 0] for k in ORDER}
    rows = []
    for ln in open(mdir + "/trace.txt"):
        if not ln.startswith("T "):
            continue
        tick = int(ln.split()[1])
        m = re.search(r"\| cam (\d+) ", ln)
        cam = int(m.group(1)) if m else 0
        o = ln.split(" | O ")[1].split(" | ")[0] if " | O " in ln else ""
        n, ed = 0, False
        for e in o.split(";"):
            v = e.split()
            if len(v) < 5:
                continue
            typ, x = int(v[1], 16), int(v[3])
            ed |= typ == 0x2C
            if typ in ENEMY and 0 <= x - cam < 256:
                n += 1
        rows.append((tick, cam - 256, n, ed))
    aend = next((t for t, c, _, _ in rows if c >= 1280), None)
    aed = next((t for t, _, _, e in rows if e), None)
    agone = None
    if aed is not None:
        agone = next((t for t, _, _, e in rows if t > aed and not e), None)
    for t, c, n, e in rows:
        s = stretch(c)
        if s == "end" and aed is not None and t >= aed:
            s = "fight"
        if agone is not None and t >= agone:
            break
        arc[s][0] += 1
        arc[s][1] += n
    print(f"{run.rstrip('/').split('/')[-1]} vs {mdir.rstrip('/').split('/')[-1]}: the camera's end at tick {pend} (the "
          f"arcade's {aend}); ED-209 at tick {ph.get(2)} ({ph[2] - pend if 2 in ph and pend else '-'} after its end; the "
          f"arcade's {aed}, {aed - aend if aed and aend else '-'} after); gone at {ph.get(3)} (the arcade's {agone})")
    for k in ORDER:
        (pn, ps), (an, as_) = port[k], arc[k]
        print(f"  {k}: the arcade {as_ / an if an else 0:.2f} enemies on the window ({an} ticks), the port "
              f"{ps / pn if pn else 0:.2f} ({pn} pictures)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
