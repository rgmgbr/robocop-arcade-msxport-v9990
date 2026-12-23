#!/usr/bin/env python3
"""otboss.py: $25, ED-209 with the missile pod, its missiles $26, the kidnapper $27 and the president $28 (sections b, f and j of step
ot1's survey, 2026-12-23), after oc1's ocboss.py (its helpers).

    otboss.py OUT.json RUN [RUN ...]

1. $25's frames from the arcade's own tables: 8 bodies ($3A70C...), ED-209's three guns ($3AC0E) at the body frame's place ($BE06), in both
   facings; a proof that the runs' sprite lists draw the same pens at the same place in every tick, which finds the gun of every tick.
2. The 8 x 8 patterns of every picture for each of the 64 places of layer A's grid, equal ones once; how many are patterns of round 8's
   robots $2C and $2A, of round 7's boss and of round 1's ED-209 $0B by the arcade's own pens, at any place; and through the entries of the
   streams the tree has (build/v9k/r8/rob8.bin with fit8.npz's duo_pens, r7/boss7.bin).
3. The names of a picture, of a stride; the gun alone.
4. OUT_<run>.csv beside OUT.json: from the boss point to the round's end by tick ($25, two $26, $27, $28, RoboCop, the shots, the states,
   the sounds); a summary of each run: strides, stops, turns, shots, missiles, hits, voices, deaths, the last scene's marks."""
import collections
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import otcom as O  # noqa: E402

J = O.J
BO = O.oc1("ocboss")
EF, ME = BO.EF, BO.ME
AX, AY, SIZE = BO.AX, BO.AY, BO.SIZE
POD, PLACES = 0x25, [(a, b) for a in range(8) for b in range(8)]


def bodies(typ, pal=1):
    prog, cells = J.prog(), J.cells()
    return {(f, face): BO.field(*ME.picture(prog, a, bool(face), cells, pal)) for f, a in enumerate(EF.frame_set(prog, typ)[:8], 1) for face in (0, 1)}


def proof(arms, runs):
    c, guns, bad = collections.Counter(), {}, []
    for r in runs:
        for t, tr in r.trace.items():
            if t not in r.ticks or t not in r.own:
                continue
            for s, o in tr["objs"].items():
                if o["type"] != POD or not o["frame"]:
                    continue
                k = int(o["face"] != 0)
                can, seen, pals, n = BO.drawn(r, t, s, o, tr)
                if not n:
                    c["no entry (not on the picture, or not drawn)"] += 1
                    continue
                if pals != {1}:
                    c["in palettes " + ",".join(map(str, sorted(pals)))] += 1
                eq = next((g for g in (1, 2, 3) if (arms[o["frame"], g, k][seen] == can[seen]).all()), 0)
                if not eq and o["dying"]:
                    for f in range(1, 9):                       # dying, the gun stays where the last living frame had it
                        eq = next((g for g in (1, 2, 3) if (KEPT[o["frame"], f, g, k][seen] == can[seen]).all()), 0)
                        if eq:
                            c[f"dying with the gun at the place of frame {f}"] += 1
                            break
                if eq:
                    guns[r.name, t] = eq
                c["equal" if eq else "differs"] += 1
                if not eq:
                    bad.append((r.name, t, o["frame"], k, o["dying"], int((can > 0).sum())))
    return c, guns, bad


KEPT = {}


def stream(path):
    raw = np.frombuffer(path.read_bytes(), np.uint8)
    raw = raw[:len(raw) // 1024 * 1024]
    px = np.stack([raw >> 4, raw & 15], -1).reshape(-1, 256)              # rows of 32 patterns: 256 dots a line
    return {p.tobytes() for p in px.reshape(-1, 8, 32, 8).transpose(0, 2, 1, 3).reshape(-1, 64) if p.any()}


def extra(run):
    """{tick: (his shots, sounds, {slot: raw fields}, projectiles' raw text)}"""
    out = {}
    for ln in open(run.dir / "trace.txt"):
        if ln.startswith("T "):
            m = re.search(r"\| H (.*?) \| C .*?\| S (.*?) \| E", ln)
            q = re.search(r"\| O (.*?) \| P", ln)[1].split(";")
            out[int(ln.split()[1])] = ([e.split() for e in m[1].split(";") if e.strip()], m[2].split(), {int(e.split()[0]): e.split() for e in q if e.strip()})
    return out


HEAD = ("tick,since the boss point,video frame,camera x,end state,sub-state"
        ",25 x,y,frame,gun,facing,action,timer,energy,hit,flash,dying,26a x,y,frame,26b x,y,frame"
        ",27 x,y,frame,facing,action,timer,energy,hit,flash,dying,28 x,y,frame,facing,action,hit"
        ",he x,y,state,aim,energy,his shots x/y,shots slot:type@x/y,explosions,sounds\n")


def table(r, guns, path):
    ex, first, rows = extra(r), None, []
    ev = collections.defaultdict(list)
    prev, seen_p = {}, set()
    for t in sorted(r.trace):
        tr = r.trace[t]
        if first is None:
            if not tr["bp"]:
                continue
            first = t
        hs, snd, raw = ex[t]
        by = collections.defaultdict(list)
        for s, o in sorted(tr["objs"].items()):
            by[o["type"]].append((s, o))
        row = [t, t - first, tr["frame"], tr["cx"], tr["t02"], tr["bseq"]]
        cur = {}
        if by[POD]:
            s, o = by[POD][0]
            f = raw[s]
            row += [o["x"], o["y"], o["frame"], guns.get((r.name, t), ""), o["face"], f[5], f[6], o["energy"], o["hit"], o["flash"], o["dying"]]
            cur[POD] = o
        else:
            row += [""] * 11
        for k in range(2):
            row += [by[0x26][k][1][q] for q in ("x", "y", "frame")] if len(by[0x26]) > k else [""] * 3
        if by[0x27]:
            s, o = by[0x27][0]
            f = raw[s]
            row += [o["x"], o["y"], o["frame"], o["face"], f[5], f[6], o["energy"], o["hit"], o["flash"], o["dying"]]
            cur[0x27] = o
        else:
            row += [""] * 10
        if by[0x28]:
            s, o = by[0x28][0]
            row += [o["x"], o["y"], o["frame"], o["face"], raw[s][5], o["hit"]]
            cur[0x28] = o
        else:
            row += [""] * 6
        pj = [(int(p[0]), int(p[1], 16), int(p[3]), int(p[4])) for p in tr["projs"]]
        row += [tr["x"], tr["y"], tr["st"], tr["aim"], tr["en"], " ".join(f"{e[1]}/{e[2]}" for e in hs if len(e) > 2), " ".join(f"{a}:{k}@{x}/{y}" for a, k, x, y in pj), len(by[0x0E]), " ".join(snd)]
        rows.append(row)
        for a, k, x, y in pj:
            if (a, k) not in seen_p:
                ev["shot " + str(k)].append((t, x, y))
        seen_p = {(a, k) for a, k, _, _ in pj}
        slots = {s for s, _ in by[0x26]}
        for s in slots - prev.get("m", set()):
            o = tr["objs"][s]
            ev["missile"].append((t, o["x"], o["y"]))
        for s in prev.get("m", set()) - slots:
            ev["missile gone"].append((t,))
        for ty, o in cur.items():
            p = prev.get(ty)
            n = f"{ty:02X} "
            if p:
                if o["x"] != p["x"]:
                    ev[n + "moves"].append((t, o["x"] - p["x"], o["frame"], o["face"], o["x"]))
                if o["face"] != p["face"]:
                    ev[n + "turns"].append((t, o["x"], o["face"], tr["x"]))
                if o["energy"] < p["energy"]:
                    ev[n + "hits"].append((t, p["energy"] - o["energy"], o["energy"]))
                if o["frame"] != p["frame"]:
                    ev[n + "frames"].append((t, o["frame"]))
                if o["act"] != p["act"]:
                    ev[n + "actions"].append((t, o["act"], o["x"]))
                if o["dying"] and not p["dying"]:
                    ev[n + "dying"].append((t, o["x"], o["frame"]))
            else:
                ev[n + "comes"].append((t, o["x"], o["y"], o["frame"], o["face"], o["energy"]))
        for ty in (POD, 0x27, 0x28):
            if ty in prev and ty not in cur:
                ev[f"{ty:02X} gone"].append((t,))
        for k in ("t02", "bseq"):
            if prev and prev[k] != tr[k]:
                ev[{"t02": "end state", "bseq": "sub-state"}[k]].append((t, tr[k], tr["cx"]))
        for q in snd:
            ev["sound"].append((t, q))
        prev = {**cur, "m": slots, "t02": tr["t02"], "bseq": tr["bseq"]}
    if rows:
        with open(path, "w") as h:
            h.write(HEAD)
            for q in rows:
                h.write(",".join(str(v).replace(",", "/") for v in q) + "\n")
    return first, rows, ev


def main(argv):
    if len(argv) < 3:
        sys.exit(__doc__)
    runs = [J.Run(n) for n in argv[2:]]
    body, gun, at = BO.frames()
    as2c = {(0x2C, f, k): v for (_, f, k), v in body.items()}
    arms = BO.armed(as2c, gun, at, (1, 1), True)
    for f in range(1, 9):
        for k in (0, 1):
            for f2 in range(1, 9):
                for g in (1, 2, 3):
                    q = BO.shift(gun[g, k], *at[f2, k])
                    KEPT[f, f2, g, k] = np.where(q > 0, q, as2c[0x2C, f, k])
    rep = {}
    c, guns, bad = proof(arms, runs)
    print("1. $25: the runs' sprite lists against the tables (8 bodies, ED-209's guns before them), by tick:", dict(c.most_common()))
    print("   ticks that differ (run, tick, frame, facing, dying, pixels):", bad[:8], len(bad))
    combos = collections.Counter((o["frame"], guns[r.name, t], int(o["face"] != 0)) for r in runs for t, tr in r.trace.items() for o in tr["objs"].values() if o["type"] == POD and (r.name, t) in guns)
    print(f"   body frame / gun / facing seen: {len(combos)} of 48: " + ", ".join(f"{f}/{g}/{k} {v}" for (f, g, k), v in sorted(combos.items())))
    print("frame, facing | size | its corner from the object (x, y) | opaque pixels")
    for (_, f, k), p in sorted(body.items()):
        ys, xs = np.nonzero(p)
        print(f"$25 {f}/{k} | {xs.max() - xs.min() + 1} x {ys.max() - ys.min() + 1} | ({xs.min() - AX}, {ys.min() - AY}) | {(p > 0).sum()}")
    for (g, k), p in sorted(gun.items()):
        ys, xs = np.nonzero(p)
        print(f"gun {g}/{k} | {xs.max() - xs.min() + 1} x {ys.max() - ys.min() + 1} | ({xs.min() - AX}, {ys.min() - AY}) from its place | {(p > 0).sum()}")
    print("the gun's place from the body's, by body frame (facing 0):", {f: at[f, 0] for f in range(1, 9)})
    # 2. the patterns
    T = {(f, g, k): {p: BO.tiles(a, *p) for p in PLACES} for (f, g, k), a in arms.items()}
    TB = {(f, k): {p: BO.tiles(a, *p) for p in PLACES} for (_, f, k), a in body.items()}
    uni = lambda src, keys, p: set().union(*[set(src[q][p].values()) for q in keys])   # noqa: E731
    seen = [q for q in combos if q in T]
    grid = {p: (len(uni(TB, TB, p)), len(uni(T, T, p)), len(uni(T, seen, p))) for p in PLACES}
    order = sorted(grid, key=lambda p: grid[p][1])
    print("2. the 8 x 8 patterns by the place of the object in layer A's grid (its x and y modulo 8 there): the 16 bodies without the gun | the 48 pictures with it | those seen")
    for p in order[:4] + [(0, 7), (0, 0), (7, 0), (3, 7)]:
        print(f"   {p}: " + " | ".join(map(str, grid[p])))
    rep["grid"] = {f"{a},{b}": v for (a, b), v in grid.items()}
    others = {"round 8's $2C": 0x2C, "round 8's $2A (round 7's boss's records)": 0x2A, "round 1's ED-209 $0B": 0x0B}
    flip = lambda b: np.frombuffer(b, np.uint8).reshape(8, 8)[:, ::-1].tobytes()       # noqa: E731
    print("   by the arcade's own pens (the colours apart), the 48 pictures' patterns that the other robot's 16 bodies with the guns have too, both at the same place of the grid (the best of the other's 64 places):")
    rep["share"] = {}
    for what, ty in others.items():
        ob = bodies(ty)
        if ty != 0x2A:
            ob = {(f, g, k): a for (f, g, k), a in BO.armed({(0x2C, f, k): v for (f, k), v in ob.items()}, gun, at, (1, 1), True).items()}
        for p in ((0, 7), order[0], (3, 7)):
            mine = uni(T, T, p)
            best = max(((len(mine & set().union(*[set(BO.tiles(a, *q).values()) for a in ob.values()])), q) for q in PLACES), key=lambda e: e[0])
            his = set().union(*[set(BO.tiles(a, *best[1]).values()) for a in ob.values()])
            leg = {t for q in T for (_, row), t in T[q][p].items() if row >= -7}                 # (the lines from 56 px over his feet down)
            rep["share"][f"{what} at {p}"] = (best[0], len(mine), best[1])
            print(f"   {what}: $25 at {p}: {best[0]} of {len(mine)} (the other at {best[1]}); of the {len(leg)} below y - 56: {len(leg & his)}; a mirrored one counted too: {len({t for t in mine if t in his or flip(t) in his})}")
        same = [(f, k) for f in range(1, 9) for k in (0, 1) if any((bodies_cache(ty)[f, k] == BO.shift(body[POD, f, k], dx, dy)).all() for dx in range(-2, 3) for dy in range(-3, 4))]
        print(f"      whole bodies equal (at most 3 px apart): {same}")
    # through the streams' entries
    B = J.REPO / "build/v9k"
    z8 = np.load(B / "r8/fit8.npz", allow_pickle=True)
    have8 = stream(B / "r8/rob8.bin")
    lut8 = np.asarray(z8["duo_pens"], np.uint8)
    pen7, have7, _ = BO.round7({(0x2A, f, k): a for (f, k), a in bodies(0x2A).items()})
    lut7 = np.zeros(16, np.uint8)
    for p, e in pen7.items():
        lut7[p] = e
    turn = lambda b, lut: lut[np.frombuffer(b, np.uint8)].tobytes()                    # noqa: E731
    for what, have, lut, ty in (("round 8's streams (rob8.bin)", have8, lut8, 0x2C), ("round 7's boss's (boss7.bin)", have7, lut7, 0x2A)):
        ob = {k: v for k, v in bodies(ty).items()}
        own = max(PLACES, key=lambda q: sum(turn(t, lut) in have for a in ob.values() for t in BO.tiles(a, *q).values()))
        n = [sum(turn(t, lut) in have for a in ob.values() for t in BO.tiles(a, *own).values()), sum(len(BO.tiles(a, *own)) for a in ob.values())]
        best = max(PLACES, key=lambda q: len({turn(t, lut) for t in uni(T, T, q)} & have))
        for p in (best, (0, 7)):
            s = {turn(t, lut) for t in uni(T, T, p)}
            new = s - have
            once = {min(t, flip(t)) for t in new if flip(t) not in have}
            rep["share"][f"{what} at {p}"] = (len(s), len(s & have), len(new), len(once))
            print(f"   {what}: {len(have)} patterns there (its own robot found again at the place {own}: {n[0]} of {n[1]} names); $25 at {p} through its entries: {len(s)} patterns, {len(s & have)} of them there already, "
                  f"new {len(new)} ({32 * len(new)} bytes raw); a mirrored one once: {len(once)}")
    # 3. the names
    for p in ((0, 7), order[0]):
        w = [len(T[q][p]) for q in T]
        cs = [e for q in T for e in T[q][p]]
        print(f"3. at {p}: names in a picture {min(w)}-{max(w)}, within columns {min(c for c, _ in cs)}..{max(c for c, _ in cs)}, rows {min(r for _, r in cs)}..{max(r for _, r in cs)} from its place's cell")
        g = {q: BO.tiles(BO.shift(gun[q[1], q[2]], *at[q[0], q[2]]), *p) for q in T}
        s = {t for q in g for t in g[q].values()}
        over = max(sum(cell in TB[f, k][p] for cell in g[f, gg, k]) for f, gg, k in g)
        print(f"   the gun alone: {len(s)} patterns, at most {max(map(len, g.values()))} names, at most {over} of them over cells of the body")
    # 4. the tables
    print("4. from the boss point on")
    rep["runs"] = {}
    for r in runs:
        first, rows, ev = table(r, guns, Path(argv[1]).with_name(Path(argv[1]).stem + f"_{r.name}.csv"))
        if first is None:
            continue
        rep["runs"][r.name] = {k: v for k, v in ev.items()}
        st = ev["25 moves"]
        print(f"\n{r.name}: the boss point at tick {first}, {len(rows)} ticks from there")
        if ev["25 comes"]:
            gaps = collections.Counter(b[0] - a[0] for a, b in zip(st, st[1:]))
            by = collections.Counter(b[0] - a[0] for a, b in zip(st, st[1:]) if a[2] in (1, 5))
            xs = [q[4] for q in st]
            t5, m = ev["shot 5"], ev["missile"]
            bursts = [q[0] for i, q in enumerate(t5) if i == 0 or q[0] - t5[i - 1][0] > 12]
            print(f"   $25 comes at {ev['25 comes'][0]}; x {min(xs, default='-')}..{max(xs, default='-')}; strides {dict(collections.Counter(q[1] for q in st))}, ticks between two {dict(gaps.most_common(4))}, after a stomp's frame {dict(by.most_common(3))}; "
                  f"turns {[(q[0], q[1], q[2]) for q in ev['25 turns']][:8]}")
            print(f"   the gun's bursts: {len(bursts)}, ticks between {dict(collections.Counter(b - a for a, b in zip(bursts, bursts[1:])).most_common(4))}; shells {len(t5)}; lobs (type 7) {len(ev['shot 7'])}; missiles {len(m)}: {m[:6]}")
            print(f"   hits {dict(collections.Counter(q[1] for q in ev['25 hits']))}, first {ev['25 hits'][:1]}, last {ev['25 hits'][-1:]}; dying {ev['25 dying']}, gone {ev['25 gone']}")
        for n in ("27", "28"):
            print(f"   ${n}: comes {ev[n + ' comes']}; actions {ev[n + ' actions'][:14]}; hits {ev[n + ' hits']}; dying {ev[n + ' dying']}; gone {ev[n + ' gone']}")
        print(f"   sub-states {ev['sub-state']}; end states {ev['end state']}")
        print("   sounds:", " ".join(f"{t}:{s}" for t, s in ev["sound"] if s not in ("28", "20", "18", "19"))[:900])
    json.dump(rep, open(argv[1], "w"), indent=0, default=int)


_bodies = {}


def bodies_cache(ty):
    if ty not in _bodies:
        _bodies[ty] = bodies(ty)
    return _bodies[ty]


if __name__ == "__main__":
    main(sys.argv)
