#!/usr/bin/env python3
"""tools/v9k/cr6/cr6_mame.py (CR6, 2026-12-12): map 1's record 48 (the last gunman up high, $02 v2 at (1743, 359), trigger
x 1727) in a MAME walk (tools/mamewalk.lua's trace.txt and walkline.py's timeline.txt, `make walk WALKROUND=1`).

    cr6_mame.py WALKDIR [WALKDIR ...]

For each walk: the camera's end (the first tick with camera x 1536), ED-209's arrival (the first tick with a $2C object),
its energy 0 (the timeline's last hit on the $2C) and its last tick; record 48's spawn (the timeline's spawn line: its tick
and camera), the gunmen up high alive then ($02 at y 359 or 327 on the 256 columns of the view), and his life: his frames
and his y tick by tick (a fall shows as y changing), his last tick and why (killed: the timeline's kill line). A tick is
the arcade's logic tick (task loop pass; 27-28 a second in these walks)."""
import re
import sys


def walk(d):
    rows = []
    for ln in open(d + "/trace.txt"):
        if not ln.startswith("T "):
            continue
        t = int(ln.split()[1])
        cam = int(re.search(r"\| cam (\d+) ", ln).group(1))
        o = ln.split(" | O ")[1].split(" | ")[0] if " | O " in ln else ""
        objs = [e.split() for e in o.split(";") if len(e.split()) > 9]
        rows.append((t, cam, objs))
    tl = [ln.rstrip("\n").split("\t") for ln in open(d + "/timeline.txt") if not ln.startswith("#")]
    end = next((t for t, c, _ in rows if c >= 1536), None)
    ed = next((t for t, _, o in rows if any(v[1] == "2c" for v in o)), None)
    edl = max((t for t, _, o in rows if any(v[1] == "2c" for v in o)), default=None)
    sp = next((r for r in tl if len(r) > 4 and r[3] == "spawn" and r[4].startswith("record 48 ")), None)
    hits = [r for r in tl if len(r) > 4 and r[3] == "hit" and "$2C" in r[4]]
    e0 = next((int(r[0]) for r in hits if re.search(r"to 0 at", r[4])), None)
    print(f"{d.rstrip('/').split('/')[-1]}: the camera's end at tick {end}; ED-209 from tick {ed} ({ed - end if ed and end else '-'} "
          f"after the end), energy 0 at {e0} (its fight {e0 - ed if e0 and ed else '-'} ticks), last seen {edl}")
    if not sp:
        print("  record 48: no spawn")
        return
    st = int(sp[0])
    print(f"  record 48 spawned at tick {st} ({st - end if end else '-'} from the camera's end, {st - ed if ed else '-'} from "
          f"ED-209's arrival): {sp[4]}")
    life, prev, last, slot = [], None, None, re.search(r"slot (\d+)", sp[4]).group(1)
    for t, cam, o in rows:
        if t < st:
            continue
        g = [v for v in o if v[0] == slot and v[1] == "02" and v[2] == "2"]
        if t == st:
            up = sorted(f"{v[3]},{v[4]}" for v in o if v[1] == "02" and v[4] in ("359", "327") and 0 <= int(v[3]) - cam < 256)
            print(f"  the gunmen up high on the view then: {up}")
        if not g:
            if last is not None:
                break
            continue
        v = g[0]
        s = (v[4], v[7], v[9])
        if s != prev:
            life.append(f"t{t} y{v[4]} fr{v[7]} hp{v[9]}")
            prev = s
        last = t
    fired = sum(1 for r in tl if len(r) > 4 and r[3] == "fired" and re.search(r"from \(17[56]\d, 3[67]\d\)", r[4]) and int(r[0]) >= st)
    kill = next((r for r in tl if len(r) > 4 and r[3] == "killed" and "(1743, 359)" in r[4]), None)
    print(f"  his life: {' '.join(life[:24])}{' ...' if len(life) > 24 else ''}")
    print(f"  last tick {last}; shots fired from his muzzle (x 1750-1769, y 360-379) {fired}; killed: {kill[0] + ' ' + kill[4] if kill else 'no'}")
    for t, cam, o in rows:
        if ed and t in (ed, ed + 300, ed + 600):
            up = sorted(f"{v[3]},{v[4]}" for v in o if v[1] == "02" and v[4] in ("359", "327") and 0 <= int(v[3]) - cam < 256)
            print(f"  tick {t} (ED-209 +{t - ed}): gunmen up high on the view {up}")


if __name__ == "__main__":
    for a in sys.argv[1:]:
        walk(a)
