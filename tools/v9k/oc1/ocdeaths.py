#!/usr/bin/env python3
"""ocdeaths.py: RoboCop's deaths on map 6 and what is left after them (section i of step oc1's survey; 2026-12-23), after om1's omdeaths.py.

    ocdeaths.py RUN [RUN ...]

By death: the tick and the frame his energy is 0, where he stands and who is near; the new life's first tick and frame, his place, the camera, his energy and
weapon; how many are alive and how many shots fly before and after it; the ticks in which every object stands still (he draws his gun)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from occom import J, PEOPLE, stretch  # noqa: E402


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    print("run | dies: tick (frame), where, stretch | from | the last tick before the new life | the new life: tick (frame), where, camera, energy, weapon | "
          "alive, shots and grenades before / after | the ticks in which nothing on the map moves")
    for name in argv[1:]:
        tr = J.Run(name).trace
        ts = sorted(tr)
        i = 1
        while i < len(ts):
            q, p = tr[ts[i]], tr[ts[i - 1]]
            if q["st"] == 6 and p["st"] != 6:
                t = ts[i]
                near = sorted(((abs(o["x"] - q["x"]) + abs(o["y"] - q["y"]), J.TYPES.get(o["type"], hex(o["type"])), o["x"], o["y"])
                               for o in q["objs"].values() if not o["dying"] and o["type"] in PEOPLE | {0x17, 0x18, 0x1C, 0x1E, 0x1F, 0x2A, 0x2C}))[:2]
                j = i
                while j < len(ts) and tr[ts[j]]["st"] == 6:
                    j += 1
                if j == len(ts):
                    print(f"{name} | {t} ({q['frame']}), ({q['x']}, {q['y']}), {stretch(q)} | no new life in the run")
                    break
                a, b = tr[ts[j - 1]], tr[ts[j]]
                alive = lambda z: sum(o["type"] in PEOPLE and not o["dying"] for o in z["objs"].values())  # noqa: E731
                state = lambda z: {s: (o["type"], o["x"], o["y"], o["frame"], o["act"]) for s, o in z["objs"].items()}  # noqa: E731
                still = [t2 for t1, t2 in zip(ts[j:], ts[j + 1:j + 90]) if state(tr[t1]) == state(tr[t2])]
                run = []
                for t2 in still:                    # the first long run of ticks in which no object changes
                    if run and t2 != run[-1] + 1 and len(run) > 12:
                        break
                    run = run + [t2] if run and t2 == run[-1] + 1 else [t2]
                shots = len(a["projs"]) + sum(o["type"] == 0x1E for o in a["objs"].values())
                left = len(b["projs"]) + sum(o["type"] == 0x1E for o in b["objs"].values())
                print(f"{name} | {t} ({q['frame']}), ({q['x']}, {q['y']}), {stretch(q)} | near: "
                      + ", ".join(f"{w} at ({x}, {y})" for _, w, x, y in near)
                      + f" | {ts[j - 1]} ({a['frame']}) | {ts[j]} ({b['frame']}), ({b['x']}, {b['y']}), camera ({b['cx']}, {b['cy']}), {b['en']}, {b['wp']} | "
                      + f"{alive(a)} / {alive(b)}; shots and grenades {shots} / {left} | " + (f"{run[0]}-{run[-1]}" if len(run) > 12 else "never"))
                i = j
            i += 1


if __name__ == "__main__":
    main(sys.argv)
