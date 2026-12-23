#!/usr/bin/env python3
"""otdeaths.py: RoboCop's deaths on map 7 and what is left after them (section i of step ot1's survey, 2026-12-23), after oc1's ocdeaths.py.

    otdeaths.py RUN [RUN ...]

By death: the tick and the frame his energy is 0 (or TIME is), where he stands, his last losses with what was nearest then (a shot by its type, an
object); the new life's first tick and frame, his place, the camera, his energy and weapon; who of $25, $26, $27, $28 and how many people and machines are
alive and how many shots fly before and after it, their energies; the ticks in which every object stands still (he draws his gun)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from otcom import J, PEOPLE, stretch  # noqa: E402

LAST = (0x25, 0x26, 0x27, 0x28)


def nearest(q):
    """What lies nearest to his body's middle at the tick: [(distance, name)]"""
    x, y = q["x"], q["y"] - 24
    out = [(abs(o["x"] - x) + abs(o["y"] - y) - (30 if o["type"] in (0x25, 0x17, 0x18) else 0), J.TYPES.get(o["type"], hex(o["type"]))) for o in q["objs"].values() if not o["dying"]]
    out += [(abs(int(p[3]) - x) + abs(int(p[4]) - y), f"shot type {p[1]}") for p in q["projs"]]
    return sorted(out)[:1]


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    for name in argv[1:]:
        tr = J.Run(name).trace
        ts = sorted(tr)
        i = 1
        while i < len(ts):
            q, p = tr[ts[i]], tr[ts[i - 1]]
            if q["st"] == 6 and p["st"] != 6:
                losses = [(b, tr[a]["en"] - tr[b]["en"], nearest(tr[a])) for a, b in zip(ts[max(0, i - 40):i], ts[max(0, i - 40) + 1:i + 1]) if tr[b]["en"] < tr[a]["en"]]
                print(f"{name}: dies at tick {ts[i]}, frame {q['frame']}, ({q['x']}, {q['y']}), camera ({q['cx']}, {q['cy']}), {stretch(q)}; his last losses (tick, how much, the nearest): "
                      + (", ".join(f"{t} -{n} {w[0][1] if w else '?'}" for t, n, w in losses[-3:]) or "none (TIME)"))
                j = i
                while j < len(ts) and tr[ts[j]]["st"] == 6:
                    j += 1
                if j == len(ts):
                    print("   no new life in the run")
                    break
                a, b = tr[ts[j - 1]], tr[ts[j]]
                alive = lambda z: (sum(o["type"] in PEOPLE | {0x1C} and not o["dying"] for o in z["objs"].values()), sum(not o["dying"] for o in z["objs"].values()))  # noqa: E731
                state = lambda z: {s: (o["type"], o["x"], o["y"], o["frame"], o["act"]) for s, o in z["objs"].items()}  # noqa: E731
                who = lambda z: ", ".join(f"${o['type']:02X} ({o['x']}, {o['y']}) frame {o['frame']} action {o['act']} energy {o['energy']}" for o in z["objs"].values() if o["type"] in LAST) or "none"  # noqa: E731
                still = [t2 for t1, t2 in zip(ts[j:], ts[j + 1:j + 90]) if state(tr[t1]) == state(tr[t2])]
                run = []
                for t2 in still:                    # the first long run of ticks in which no object changes
                    if run and t2 != run[-1] + 1 and len(run) > 12:
                        break
                    run = run + [t2] if run and t2 == run[-1] + 1 else [t2]
                shots = [len(z["projs"]) + sum(o["type"] in (0x1E, 0x26) for o in z["objs"].values()) for z in (a, b)]
                print(f"   the last tick before the new life {ts[j - 1]} (frame {a['frame']}); the new life: tick {ts[j]}, frame {b['frame']}, ({b['x']}, {b['y']}), camera ({b['cx']}, {b['cy']}), energy {b['en']}, weapon {b['wp']}")
                print(f"   people and dome robots, objects alive before {alive(a)}, after {alive(b)}; shots, grenades and missiles {shots[0]} / {shots[1]}; $25 to $28 before: {who(a)}; after: {who(b)}")
                print("   nothing on the map moves in " + (f"{run[0]}-{run[-1]}" if len(run) > 12 else "no run of ticks") + f"; the locks after it {b['lk']} {b['lk2']}, the boss sequence {a['bseq']} / {b['bseq']}")
                i = j
            i += 1


if __name__ == "__main__":
    main(sys.argv)
