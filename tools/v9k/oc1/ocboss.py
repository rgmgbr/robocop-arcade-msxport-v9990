#!/usr/bin/env python3
"""ocboss.py: the two robots of map 6, $2A v2 and $2C v2 (sections b, f and j of step oc1's survey, 2026-12-23).

    ocboss.py OUT.json RUN [RUN ...]

1. Their frames from the arcade's own tables (tools/enemy_frames.py frame_set, tools/msxenemies.py picture), in both facings: $2A has
   the frame records of round 7's boss $2D, $2C those of round 1's ED-209 with its three guns ($3AC0E, the gun's place by body frame
   at $BE06); a proof that the runs' sprite lists draw the same pens at the same place in every tick (the hit's palette 15 apart),
   which finds the gun's frame of every tick.
2. Their places in every tick modulo 16.
3. The 8 x 8 patterns of every picture for each of the 64 places of layer A's grid against the world's (one place for both robots:
   they share the layer's scroll), equal patterns once; the bodies with their guns drawn in; how many are byte for byte round 7's
   (build/v9k/r7: boss7.bin with the names and pens of fit7.npz).
4. The names a stride writes.
5. OUT_<run>.csv beside OUT.json: the fight by tick (both robots, RoboCop, the shots, the sounds, the ENEMY bar's energies); the
   summary of each fight: strides, shots, hits, turns, deaths."""
import collections
import json
import re
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from occom import BOSSES, J  # noqa: E402

sys.path.insert(0, str(J.REPO / "tools"))
import enemy_frames as EF  # noqa: E402
import msxenemies as ME  # noqa: E402

PAL = 1
GUNS, GUN_AT = 0x3AC0E, 0xBE06
NAME = {0x2A: "$2A v2", 0x2C: "$2C v2 (ED-209)"}
SIZE, AX, AY = 256, 128, 192                    # a picture's field, its object's place in it (multiples of 8)


def field(img, ax, ay):
    f = np.zeros((SIZE, SIZE), np.uint8)
    p = np.where(img > 0, img & 15, 0).astype(np.uint8)
    f[AY - ay:AY - ay + p.shape[0], AX - ax:AX - ax + p.shape[1]] = p
    return f


def frames():
    """{(type, frame, facing): field of arcade pens}, {(gun, facing): field}, {(body frame, facing): the gun's place}"""
    prog, cells = J.prog(), J.cells()
    body, gun, at = {}, {}, {}
    for typ in sorted(BOSSES):
        for f, a in enumerate(EF.frame_set(prog, typ)[:8], 1):
            for face in (0, 1):
                body[typ, f, face] = field(*ME.picture(prog, a, bool(face), cells, PAL))
    for g in range(3):
        a = struct.unpack_from(">I", prog, GUNS + 4 * g)[0]
        for face in (0, 1):
            gun[g + 1, face] = field(*ME.picture(prog, a, bool(face), cells, PAL))
    for f in range(8):
        dx, dy = struct.unpack_from(">hh", prog, GUN_AT + 4 * f)
        at[f + 1, 0], at[f + 1, 1] = (dx, dy), (-dx, dy)
    return body, gun, at


def shift(p, dx, dy):
    q = np.zeros_like(p)
    h, w = p.shape
    q[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)] = p[max(0, -dy):h + min(0, -dy), max(0, -dx):w + min(0, -dx)]
    return q


def armed(body, gun, at, sign, over=True):
    """{(frame, gun, facing): the body with the gun at its place}; over: the gun before the body"""
    out = {}
    for f in range(1, 9):
        for face in (0, 1):
            for g in (1, 2, 3):
                dx, dy = at[f, face]
                b, q = body[0x2C, f, face], shift(gun[g, face], sign[0] * dx, sign[1] * dy)
                out[f, g, face] = np.where(q > 0, q, b) if over else np.where(b > 0, b, q)
    return out


def drawn(run, t, s, o, tr):
    """The robot's own entries of the tick drawn in a field of its own (what lies in the 256 x 256 the arcade can show)."""
    can, seen = np.zeros((SIZE, SIZE), np.uint8), np.zeros((SIZE, SIZE), bool)
    ox, oy = o["x"] - tr["cx"] - AX, o["y"] - tr["cy"] - AY
    pals, n = set(), 0
    for code, pal, fx, fy, x, y, _, ow in J.spr_cells(run.ticks[t][2], run.own[t][1]):
        if ow != f"o{s}":
            continue
        n += 1
        pals.add(pal)
        p = J.V.cell_pens(J.cells(), code, fx, fy)
        a, b = y - oy, x - ox
        if not (0 <= a <= SIZE - 16 and 0 <= b <= SIZE - 16):
            continue
        v = can[a:a + 16, b:b + 16]
        v[p > 0] = p[p > 0]
    x0, x1 = max(0, -ox), min(SIZE, 256 - ox)
    seen[max(0, -oy):SIZE, x0:max(x0, x1)] = True
    return can, seen, pals, n


def proof(body, gun, at, arms, runs):
    """Every tick's own entries against the tables: counts by type, the gun's frame by (run, tick), the ticks that differ."""
    c, guns, bad = collections.Counter(), {}, []
    for r in runs:
        for t, tr in r.trace.items():
            if t not in r.ticks or t not in r.own:
                continue
            for s, o in tr["objs"].items():
                if o["type"] not in BOSSES or not o["frame"]:
                    continue
                ty, k = o["type"], int(o["face"] != 0)
                can, seen, pals, n = drawn(r, t, s, o, tr)
                if not n:
                    c[ty, "no entry (not on the picture, or not drawn)"] += 1
                    continue
                if pals != {PAL}:
                    c[ty, "in palettes " + ",".join(map(str, sorted(pals)))] += 1
                if ty == 0x2A:
                    eq = (body[ty, o["frame"], k][seen] == can[seen]).all()
                else:
                    eq = False
                    for g in (1, 2, 3):
                        if (arms[o["frame"], g, k][seen] == can[seen]).all():
                            guns[r.name, t] = g
                            eq = True
                            break
                    for g, f in [(g, f) for f in (1, 2, 3) for g in (1, 2, 3)] if not eq and o["dying"] else ():
                        dx, dy = at[f, k]                   # dying, the gun stays where the last living frame had it
                        q = shift(gun[g, k], dx, dy)
                        if (np.where(q > 0, q, body[ty, o["frame"], k])[seen] == can[seen]).all():
                            guns[r.name, t], eq = g, True
                            c[ty, f"dying with the gun at the place of frame {f}"] += 1
                            break
                c[ty, "equal" if eq else "differs"] += 1
                if not eq:
                    bad.append((r.name, t, hex(ty), o["frame"], k, o["dying"], int((can > 0).sum())))
    return c, guns, bad


def tiles(p, gx, gy):
    """The field's 8 x 8 tiles with the object's place at (gx, gy) of the grid: {(column, row) from the object: bytes}"""
    q = shift(p, gx, gy)                        # (the field's own corner is a multiple of 8 from the place)
    v = q.reshape(SIZE // 8, 8, SIZE // 8, 8).transpose(0, 2, 1, 3)
    on = v.any((2, 3))
    return {(int(c) - AX // 8, int(r) - AY // 8): v[r, c].tobytes() for r, c in zip(*np.nonzero(on))}


def round7(body):
    """Round 7's boss as this edition has him: ({(frame, facing): (pen -> entry, the place's corner in his grid)}, his patterns' set)"""
    z = np.load(J.REPO / "build/v9k/r7/fit7.npz", allow_pickle=True)
    raw = np.frombuffer((J.REPO / "build/v9k/r7/boss7.bin").read_bytes(), np.uint8)
    px = np.stack([raw >> 4, raw & 15], -1).reshape(-1, 256)          # rows of 32 patterns: 256 dots a line
    pats = px.reshape(-1, 8, 32, 8).transpose(0, 2, 1, 3).reshape(-1, 64)
    have = {p.tobytes() for p in pats if p.any()}
    pen = {}
    for face in (0, 1):
        for f in range(1, 9):
            a = z["boss"][8 * face + f - 1]                          # 160 x 160, his place at (80, 144)
            b = body[0x2A, f, face][AY - 144:AY + 16, AX - 80:AX + 80]
            assert ((a > 0) == (b > 0)).all(), ("the shapes", f, face)
            for p in np.unique(b[b > 0]):
                v = np.unique(a[b == p])
                assert len(v) == 1 and pen.setdefault(int(p), int(v[0])) == int(v[0]), ("a pen with two entries", p, v)
    return pen, have, pats


def spans(ts):
    out = []
    for t in ts:
        if out and t == out[-1][1] + 1:
            out[-1][1] = t
        else:
            out.append([t, t])
    return out


def fight(r, guns, path):
    extra = {}
    for ln in open(r.dir / "trace.txt"):
        if ln.startswith("T "):
            t = int(ln.split()[1])
            m = re.search(r"\| H (.*?) \| C .*?\| S (.*?) \| E", ln)
            q = re.search(r"\| O (.*?) \| P", ln)[1].split(";")
            extra[t] = (len([1 for e in m[1].split(";") if e.strip()]), m[2].split(), {int(e.split()[0]): e.split() for e in q if e.strip()})
    head = "tick,since they came,video frame"
    for n in ("2A", "2C"):
        head += f",{n} x,y,frame,facing,action,timer,energy,hit,flash,dying"
    head += ",2C gun,he x,y,state,facing/aim,energy,his shots,shots slot:type@x/y,grenades,explosions,sounds\n"
    rows, first, prev = [], None, {}
    ev = collections.defaultdict(list)
    seen_p = set()
    for t in sorted(r.trace):
        tr = r.trace[t]
        b = {o["type"]: (s, o) for s, o in tr["objs"].items() if o["type"] in BOSSES}
        if not b and first is None:
            continue
        first = t if first is None else first
        n, snd, raw = extra[t]
        row = [t, t - first, tr["frame"]]
        for ty in (0x2A, 0x2C):
            if ty not in b:
                row += [""] * 10
                continue
            s, o = b[ty]
            f = raw[s]
            row += [o["x"], o["y"], o["frame"], o["face"], f[5], f[6], o["energy"], o["hit"], o["flash"], o["dying"]]
            p = prev.get(ty)
            if p:
                if o["x"] != p["x"]:
                    ev[ty, "strides"].append((t, o["x"] - p["x"], o["frame"], o["face"]))
                if o["face"] != p["face"]:
                    ev[ty, "turns"].append((t, o["x"], o["face"], tr["x"]))
                if o["energy"] < p["energy"]:
                    ev[ty, "hits"].append((t, p["energy"] - o["energy"], o["energy"]))
                if o["frame"] != p["frame"]:
                    ev[ty, "frames"].append((t, o["frame"]))
                if o["dying"] and not p["dying"]:
                    ev[ty, "dying"].append((t, o["x"], o["frame"]))
        for ty in list(prev):
            if ty not in b:
                ev[ty, "gone"].append(t)
        prev = {ty: q[1] for ty, q in b.items()}
        pj = [(int(p[0]), int(p[1], 16), int(p[3]), int(p[4])) for p in tr["projs"]]
        for a, k, x, y in pj:
            if (a, k) not in seen_p:
                own = min(((abs(o["x"] - x), ty) for ty, (s, o) in b.items()), default=(0, 0))
                ev[own[1], "shots"].append((t, k, x, y, b[own[1]][1]["x"] if own[1] else 0, b[own[1]][1]["frame"] if own[1] else 0, b[own[1]][1]["face"] if own[1] else 0))
        seen_p = {(a, k) for a, k, _, _ in pj}
        row += [guns.get((r.name, t), ""), tr["x"], tr["y"], tr["st"], tr["aim"], tr["en"], n, " ".join(f"{a}:{k}@{x}/{y}" for a, k, x, y in pj),
                sum(o["type"] == 0x1E for o in tr["objs"].values()), sum(o["type"] == 0x0E for o in tr["objs"].values()), " ".join(snd)]
        rows.append(row)
    with open(path, "w") as h:
        h.write(head)
        for q in rows:
            h.write(",".join(str(v).replace(",", "/") for v in q) + "\n")
    return first, rows, ev


def main(argv):
    if len(argv) < 3:
        sys.exit(__doc__)
    runs = [J.Run(n) for n in argv[2:]]
    body, gun, at = frames()
    rep = {}
    # which way the gun's place goes, and whether it lies before the body: the runs say it
    r0 = runs[0]
    pick = [(t, s, o) for t, tr in r0.trace.items() if t in r0.ticks and t in r0.own for s, o in tr["objs"].items() if o["type"] == 0x2C and o["frame"] and not o["dying"]][::9]
    best = None
    for sx in (1, -1):
        for sy in (1, -1):
            for over in (True, False):
                a = armed(body, gun, at, (sx, sy), over)
                n = 0
                for t, s, o in pick:
                    can, seen, _, _ = drawn(r0, t, s, o, r0.trace[t])
                    n += any((a[o["frame"], g, int(o["face"] != 0)][seen] == can[seen]).all() for g in (1, 2, 3))
                if best is None or n > best[0]:
                    best = (n, sx, sy, over, a)
    arms = best[4]
    print(f"the gun's place: sign ({best[1]}, {best[2]}), the gun {'before' if best[3] else 'behind'} the body: {best[0]} of {len(pick)} ticks equal")
    c, guns, bad = proof(body, gun, at, arms, runs)
    print("1. the runs' sprite lists against the tables, by tick:")
    for ty in sorted(BOSSES):
        print(f"   {NAME[ty]}: " + ", ".join(f"{k} {v}" for (q, k), v in sorted(c.items()) if q == ty))
    print("   ticks that differ (run, tick, type, frame, facing, dying, pixels):", bad[:8], len(bad))
    combos = collections.Counter()
    for r in runs:
        for t, tr in r.trace.items():
            for o in tr["objs"].values():
                if o["type"] == 0x2C and (r.name, t) in guns:
                    combos[o["frame"], guns[r.name, t], int(o["face"] != 0)] += 1
    print(f"   body frame / gun / facing seen: {len(combos)} of 48: " + ", ".join(f"{f}/{g}/{k} {v}" for (f, g, k), v in sorted(combos.items())))
    frs = {ty: collections.Counter((o["frame"], int(o["face"] != 0)) for r in runs for tr in r.trace.values() for o in tr["objs"].values() if o["type"] == ty) for ty in BOSSES}
    print("   frame/facing seen: " + "; ".join(f"{NAME[ty]}: " + ", ".join(f"{f}/{k} {v}" for (f, k), v in sorted(q.items())) for ty, q in frs.items()))
    # sizes
    print("frame, facing | size | its corner from the object (x, y) | opaque pixels")
    for (ty, f, k), p in sorted(body.items()):
        ys, xs = np.nonzero(p)
        print(f"{NAME[ty]} {f}/{k} | {xs.max() - xs.min() + 1} x {ys.max() - ys.min() + 1} | ({xs.min() - AX}, {ys.min() - AY}) | {(p > 0).sum()}")
    for (g, k), p in sorted(gun.items()):
        ys, xs = np.nonzero(p)
        print(f"gun {g}/{k} | {xs.max() - xs.min() + 1} x {ys.max() - ys.min() + 1} | ({xs.min() - AX}, {ys.min() - AY}) from its place | {(p > 0).sum()}")
    print("the gun's place from the body's, by body frame (facing 0): " + ", ".join(f"{f}: ({best[1] * at[f, 0][0]}, {best[2] * at[f, 0][1]})" for f in range(1, 9)))
    # 2. the places
    pl = collections.defaultdict(collections.Counter)
    for r in runs:
        for tr in r.trace.values():
            for o in tr["objs"].values():
                if o["type"] in BOSSES | {0x17, 0x18}:
                    pl[o["type"]][o["x"] % 16, o["y"] % 16] += 1
    print("2. the places in every tick, (x mod 16, y mod 16): ticks:", {f"${k:02X}": dict(v) for k, v in sorted(pl.items())})
    both = collections.Counter()
    for r in runs:
        for tr in r.trace.values():
            x = [o["x"] for o in tr["objs"].values() if o["type"] in BOSSES]
            if len(x) == 2:
                on = [-60 < q - tr["cx"] < 316 for q in x]
                both["both on the picture" if all(on) else "one" if any(on) else "none"] += 1
    print("   both alive or dying:", dict(both))
    # 3. the patterns
    pics = {("2A", f, k): body[0x2A, f, k] for f in range(1, 9) for k in (0, 1)}
    pic2c = {("2C", f, k, 0): body[0x2C, f, k] for f in range(1, 9) for k in (0, 1)}
    comb = {("2C", f, k, g): arms[f, g, k] for f, g, k in arms}
    seen_comb = {("2C", f, k, g): arms[f, g, k] for f, g, k in combos if g}
    only = {("gun", g, k): p for (g, k), p in gun.items()}
    T = {key: {(gx, gy): tiles(p, gx, gy) for gx in range(8) for gy in range(8)} for key, p in {**pics, **pic2c, **comb}.items()}
    # the gun as names of its own, before the body: its place in the grid follows the body's frame
    TG = {(f, g, k): {(gx, gy): tiles(shift(gun[g, k], best[1] * at[f, k][0], best[2] * at[f, k][1]), gx, gy) for gx in range(8) for gy in range(8)}
          for f in range(1, 9) for g in (1, 2, 3) for k in (0, 1)}
    uni = lambda keys, g: set().union(*[set(T[k][g].values()) for k in keys])   # noqa: E731
    grid = {}
    for g in [(a, b) for a in range(8) for b in range(8)]:
        a, b, d, e = uni(pics, g), uni(pic2c, g), uni(comb, g), uni(seen_comb, g)
        grid[g] = (len(a), len(b), len(d), len(a | d), len(e), len(a | e))
    order = sorted(grid, key=lambda g: grid[g][3])
    print("3. the 8 x 8 patterns by the place of an object in layer A's grid (its x and y modulo 8 there): $2A's 16 pictures | $2C's 16 bodies without the gun | "
          "$2C's 48 with the gun | both together | $2C's pictures seen | both together, those seen")
    for g in order[:4] + [(0, 0), (7, 7), (7, 0), (5, 1), (3, 7)]:
        print(f"   {g}: " + " | ".join(map(str, grid[g])))
    rep["grid"] = {f"{a},{b}": v for (a, b), v in grid.items()}
    pen, have, _ = round7(body)
    lut = np.zeros(16, np.uint8)
    for p, e in pen.items():
        lut[p] = e
    print(f"   round 7's boss: {len(have)} patterns in boss7.bin; the arcade's pen -> his entry in the bank there: {pen}")
    turn = lambda b: lut[np.frombuffer(b, np.uint8)].tobytes()                 # noqa: E731
    allg = [(a, b) for a in range(8) for b in range(8)]
    share = {}
    for g in allg:
        s = uni(pics, g)
        share[g] = (len({t for t in s if turn(t) in have}), len(s), sum(all(turn(t) in have for t in T[k][g].values()) for k in pics))
    top = sorted(share, key=lambda g: -share[g][0])[:4]
    print("   $2A's patterns that are his byte for byte when they take his entries: " + "; ".join(f"the place {g}: {share[g][0]} of {share[g][1]}, {share[g][2]} of 16 pictures whole" for g in top))
    g = top[0]
    print(f"   at the place {g}: " + ", ".join(f"{f}/{k}: {sum(turn(t) in have for t in set(T['2A', f, k][g].values()))} of {len(set(T['2A', f, k][g].values()))}" for _, f, k in pics))
    print(f"   both together there: {grid[g]}")
    # what the ROM needs beside round 7's streams, both robots with the guns, everything through his entries
    flip = lambda b: np.frombuffer(b, np.uint8).reshape(8, 8)[:, ::-1].tobytes()   # noqa: E731
    dead = {("2C", 1, k, g, f): np.where(q > 0, q, body[0x2C, 1, k]) for k in (0, 1) for g in (1, 2, 3) for f in (2, 3) for q in [shift(gun[g, k], *at[f, k])]}
    TD = {key: tiles(p, *g) for key, p in dead.items()}
    a, d, e = ({turn(t) for t in uni(ks, g)} for ks in (pics, comb, pic2c))
    dd = {turn(t) for v in TD.values() for t in v.values()}
    rep["rom"] = {}
    for what, s in (("$2A", a), ("$2C's bodies without the gun", e), ("$2C with the gun", d), ("both", a | d), ("both, and $2C's death with the gun kept at another frame's place", a | d | dd)):
        new = s - have
        once = {min(t, flip(t)) for t in new if flip(t) not in have}
        rep["rom"][what] = (len(s), len(new), len(once))
        print(f"   at {g}, through his entries: {what}: {len(s)} patterns, {len(s & have)} of them in his streams, new {len(new)} ({32 * len(new)} bytes raw); "
              f"new when a mirrored one counts once: {len(once)}")
    print(f"   patterns that both robots have: {len(a & d)}; each with entries of its own: {len(a)} + {len(d)} = {len(a) + len(d)} patterns in the V9990's memory")
    rep["share7"] = {f"{a},{b}": v for (a, b), v in share.items()}
    rep["pen7"] = pen
    # the gun on names of its own
    for g in (order[0], top[0]):
        s = {q for k in TG for q in TG[k][g].values()}
        off = [(f, gg, k) for f, gg, k in TG if any(c in T["2C", f, k, 0][g] for c in TG[f, gg, k][g])]
        cells = max(len(TG[k][g]) for k in TG)
        same = max(sum(c in T["2C", f, k, 0][g] for c in TG[f, gg, k][g]) for f, gg, k in TG)
        print(f"   the gun alone at the grid's place {g}: {len(s)} patterns, at most {cells} names; {len(off)} of 48 of its pictures share a name's cell with the body (at most {same} cells)")
    # 4. the names of a stride
    for ty, keys in (("2A", list(pics)), ("2C", list(comb))):
        w = [len(T[k][order[0]]) for k in keys]
        cs = [q for k in keys for q in T[k][order[0]]]
        xs, ys = [q[0] for q in cs], [q[1] for q in cs]
        print(f"4. ${ty}: names in a picture {min(w)}-{max(w)}; every picture lies within columns {min(xs)}..{max(xs)}, rows {min(ys)}..{max(ys)} from its place's cell "
              f"({max(xs) - min(xs) + 1} x {max(ys) - min(ys) + 1} names)")
    # 5. the fights
    print("5. the fights")
    rep["fights"] = {}
    for r in runs:
        first, rows, ev = fight(r, guns, Path(argv[1]).with_name(Path(argv[1]).stem + f"_{r.name}.csv"))
        if first is None:
            continue
        print(f"\n{r.name}: they come at tick {first}")
        rep["fights"][r.name] = {f"{ty:02X} {k}": v for (ty, k), v in ev.items()}
        for ty in sorted(BOSSES):
            st = ev[ty, "strides"]
            gaps = collections.Counter(b[0] - a[0] for a, b in zip(st, st[1:]))
            sh = collections.Counter(q[1] for q in ev[ty, "shots"])
            print(f"   {NAME[ty]}: x {sorted({q[3 if ty == 0x2A else 13] for q in rows if q[3 if ty == 0x2A else 13] != ''})[:1]}..{sorted({q[3 if ty == 0x2A else 13] for q in rows if q[3 if ty == 0x2A else 13] != ''})[-1:]}; "
                  f"strides {dict(collections.Counter(q[1] for q in st))}, ticks between {dict(gaps.most_common(4))}; turns {len(ev[ty, 'turns'])}; shots nearest to it by type {dict(sh)}; "
                  f"hits {dict(collections.Counter(q[1] for q in ev[ty, 'hits']))}; dying {ev[ty, 'dying'][:2]}; gone {ev[ty, 'gone'][:2]}")
        hold = spans([q[0] for q in rows if q[26] not in (0, 1, 2, 3)])
        print("   RoboCop in another state than 0-3:", ", ".join(f"{a}-{b}" for a, b in hold[:12]))
    json.dump(rep, open(argv[1], "w"), indent=0, default=int)


if __name__ == "__main__":
    main(sys.argv)
