#!/usr/bin/env python3
"""omthings.py: what the arcade's list does not say of round 7's things, counted in the runs (section c of step om1's survey and
its rules; 2026-12-22).

    omthings.py RUN [RUN ...]

- the energy each type is born with, and the camera's x when a thing of the scenery comes;
- the floor spikes: how long each frame stays, the whole cycles, what his shots do on a raised one, by weapon, and what kills them;
- the turrets: the ticks between two shells;
- the robots: born, the camera then, their energy, their end; their bombs' flight; at what height his shots meet them or pass over;
- what each kind of shot costs him, and the most shots and living objects at once;
- how far to the right the $2B and the throwers went;
- run by run, the people alive at once and the shots (the bombs apart: the port has a table for them) with the grenades, against the
  port's 20 places (EB_N).

Only what the runs show: a thing none of them met is not listed."""
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from omcom import J  # noqa: E402

SCENERY = (0x0A, 0x17, 0x19, 0x1B, 0x1F)
SPIKE, ROBOT, TURRET = 0x17, 0x1C, 0x1F
PEOPLE = {0x01, 0x02, 0x08, 0x0F, 0x1C, 0x1D, 0x2B}


def name(t):
    return J.TYPES.get(t, f"${t:02X}").rsplit(" ", 1)[0]


def his_shots(run):
    """{tick: {slot: (x, y)}} of his live shots (the trace's H part)."""
    out = {}
    for ln in open(run.dir / "trace.txt"):
        if ln.startswith("T "):
            m = re.search(r"\| H (.*?) \| C", ln)
            q = [e.split() for e in m[1].split(";")] if m else []
            out[int(ln.split()[1])] = {e[0]: (int(e[1]), int(e[2])) for e in q if len(e) > 2}
    return out


def stays(seq):
    """[(value, from, to)] of [(tick, value)], a gap in the ticks ending a stay."""
    out = []
    for t, v in seq:
        if out and out[-1][0] == v and t == out[-1][2] + 1:
            out[-1][2] = t
        else:
            out.append([v, t, t])
    return out


def crowd(rn):
    """One run's line: the most people alive (and with the dying, in the window), the most shots with the grenades, the ticks over 20."""
    r, most, shots, n2, n7, full, n = J.Run(rn), (0,), (0,), 0, 0, 0, 0
    for t, tr in sorted(r.trace.items()):
        ob = tr["objs"].values()
        live = [o for o in ob if o["type"] in PEOPLE and not o["dying"]]
        k = sum(p[1] != "4" for p in tr["projs"]) + sum(o["type"] == 0x1E for o in ob)
        most = max(most, (len(live), sum(o["type"] in PEOPLE for o in ob), sum(0 <= o["x"] - tr["cx"] + 8 < 272 for o in live), t))
        shots = max(shots, (k, t))
        n, n2, n7, full = n + 1, n2 + (len(live) > 2), n7 + (len(live) > 7), full + (k > 20)
    return (f"   {rn}: alive {most[0]} (tick {most[3]}; {most[1]} with the dying, {most[2]} in the window), more than 2 in {100 * n2 / n:.0f} % of the ticks, "
            f"than 7 in {100 * n7 / n:.0f} %; shots and grenades {shots[0]} (tick {shots[1]}), over 20 in {full} ticks")


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    born, cam = defaultdict(Counter), defaultdict(set)
    hold, period, spk, spk_end = defaultdict(Counter), defaultdict(Counter), Counter(), []
    gap, robots, bombs = Counter(), [], []
    over, met, beside = Counter(), Counter(), []
    cost, most, at_once, living = defaultdict(Counter), Counter(), (0, ""), (0, "")
    right = defaultdict(lambda: (0, ""))
    for rn in argv[1:]:
        r = J.Run(rn)
        shots, T = his_shots(r), sorted(r.trace)
        by, seen, last, prev_p, flying, life = defaultdict(list), {}, {}, set(), {}, {}
        for i, t in enumerate(T):
            tr, nx = r.trace[t], r.trace.get(t + 1)
            for s, o in tr["objs"].items():
                ty = o["type"]
                if seen.get(s) != (ty, o["v"]):
                    born[ty][o["energy"]] += 1
                    if ty in SCENERY:
                        cam[ty, o["x"]].add(tr["cx"])
                    if ty == ROBOT:
                        life[s] = [rn, t, o["x"], tr["cx"], o["energy"], None]
                        robots.append(life[s])
                if ty == SPIKE:
                    by[s, o["v"]].append((t, o["frame"]))
                    if o["dying"] and not any(e[:2] == (rn, o["x"]) for e in spk_end):
                        spk_end.append((rn, o["x"], t, tr["wp"]))
                if ty == ROBOT and s in life:
                    life[s][4] = min(life[s][4], o["energy"])
                    if o["dying"] and life[s][5] is None:
                        life[s][5] = t
                if ty in (0x2B, 0x1D) and o["x"] > right[ty][0]:
                    right[ty] = (o["x"], f"{rn} {t}")
            seen = {s: (o["type"], o["v"]) for s, o in tr["objs"].items()}
            n = len(tr["objs"])
            living = max(living, (n, f"{rn} {t}"))
            up = [abs(o["x"] - tr["x"]) for o in tr["objs"].values() if o["type"] == SPIKE and 1 <= o["frame"] <= 5]
            if up and min(up) <= 30:                # (his attack beside a raised spike: a shot, never the fist)
                beside += [min(up)] * len(set(shots.get(t, {})) - set(shots.get(t - 1, {})))
            # his shots against raised spikes and robots
            for k, (x, y) in shots.get(t, {}).items():
                q = shots.get(t + 1, {}).get(k)
                for o in tr["objs"].values():
                    if o["type"] == SPIKE and o["frame"] and abs(x - o["x"]) <= 12 and o["y"] - 16 * o["frame"] <= y <= o["y"]:
                        spk[tr["wp"], "goes on" if q and q != (x, y) and abs(q[0] - x) <= 16 else "ends"] += 1
            for s, o in tr["objs"].items():         # (a robot's box is 16 wide, a shot moves 12 to 16 px a tick)
                if o["type"] != ROBOT or o["hit"] != "07":
                    continue
                o2, near = (nx or tr)["objs"].get(s, o), {}
                for u in (t, t + 1):
                    for k, (x, y) in shots.get(u, {}).items():
                        if abs(x - o["x"]) <= 24 and -100 < y - o["y"] < 0:
                            near.setdefault(k, []).append((x, y - o["y"]))
                for k, v in near.items():
                    if o2["type"] == ROBOT and o2["energy"] < o["energy"]:
                        met[v[-1][1]] += nx["en"] == tr["en"]        # (his own loss in the tick: the robot's touch did it)
                    elif len(v) == 2 and (v[0][0] - o["x"]) * (v[1][0] - o["x"]) <= 0 and v[0][0] != v[1][0]:
                        over[v[1][1]] += 1
            # the enemies' shots
            cur, kinds = {}, Counter()
            for p in tr["projs"]:
                cur[p[0]] = (p[1], int(p[3]), int(p[4]))
                kinds[p[1]] += 1
            for k, v in kinds.items():
                most[k] = max(most[k], v)
            at_once = max(at_once, (len(cur), f"{rn} {t}: " + ", ".join(f"type {k} {v}" for k, v in sorted(kinds.items()))))
            for k, (ty, x, y) in cur.items():
                if ty == "5" and k not in prev_p:
                    tu = [(abs(o["x"] - x) + abs(o["y"] - y), s) for s, o in tr["objs"].items() if o["type"] == TURRET]
                    if tu and min(tu)[0] < 40:
                        s = min(tu)[1]
                        if s in last:
                            gap[t - last[s]] += 1
                        last[s] = t
                if ty == "4":
                    flying.setdefault(k, []).append((t, x, y))
            for k in [k for k in flying if k not in cur or cur[k][0] != "4"]:
                bombs.append((rn, flying.pop(k)))
            prev_p = {k for k, v in cur.items() if v[0] == "5"}
            if nx and nx["en"] < tr["en"]:
                near = {p[1] for p in tr["projs"] if abs(int(p[3]) - tr["x"]) < 40 and -90 < int(p[4]) - tr["y"] < 24}
                if len(near) == 1 and not any(abs(o["x"] - tr["x"]) < 40 and o["type"] not in (0x0E,) for o in tr["objs"].values()):
                    cost[near.pop()][tr["en"] - nx["en"]] += 1
        for (s, v), q in by.items():
            rr = stays(q)
            for a in rr[1:-1]:
                hold[a[0]][a[2] - a[1] + 1] += 1
            up = [a[1] for a, b in zip(rr[1:], rr) if a[0] == 1 and b[0] == 0]
            for a, b in zip(up, up[1:]):
                period[v][b - a] += 1
    print("1. energy at birth:", "; ".join(f"{name(t)} {dict(c.most_common(3))}" for t, c in sorted(born.items())))
    print("   the camera when it comes:", "; ".join(f"{name(t)} {x}: {'-'.join(str(v) for v in sorted({min(c), max(c)}))}"
                                                    for (t, x), c in sorted(cam.items(), key=lambda e: e[0][1])))
    print("2. spikes: ticks a frame stays:", {f: dict(c.most_common(3)) for f, c in sorted(hold.items())})
    print("   whole cycles by variant:", {v: dict(c.most_common(2)) for v, c in sorted(period.items())}, "in all", sum(sum(c.values()) for c in period.values()))
    print("   his shots on a raised one (weapon, what):", dict(spk), "; destroyed (run, x, tick, weapon):", spk_end,
          "; shots he made within 30 px of a raised one, at", sorted(beside))
    print("3. turrets: ticks between two shells:", dict(gap.most_common(4)), "of", sum(gap.values()))
    print("4. robots (run, born, x, the camera, least energy, dead):", *[tuple(q) for q in robots][:24])
    full = [b for _, b in bombs if len(b) > 5]
    print("   bombs:", len(bombs), "; from their start: ticks to the top",
          dict(Counter(min(b, key=lambda q: q[2])[0] - b[0][0] for b in full).most_common(3)), ", top y", dict(Counter(min(q[2] for q in b) for b in full).most_common(3)),
          ", ticks in all", dict(Counter(b[-1][0] - b[0][0] + 1 for b in full).most_common(4)), ", to the side", dict(Counter(abs(b[-1][1] - b[0][1]) for b in full).most_common(4)))
    print("   his shots by their y less the robot's: beside it as it lost energy", dict(sorted(met.items())), "; crossed its x and took nothing", dict(sorted(over.items())))
    print("5. what a shot costs him, alone beside him (type: loss):", {k: dict(c.most_common(3)) for k, c in sorted(cost.items())})
    print("   the most at once by type", dict(sorted(most.items())), "; all together", at_once, "; living objects", living)
    print("6. the farthest to the right:", {name(k): v for k, v in right.items()})
    print("7. at once:", *map(crowd, argv[1:]), sep="\n")


if __name__ == "__main__":
    main(sys.argv)
