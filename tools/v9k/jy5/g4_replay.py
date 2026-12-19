#!/usr/bin/env python3
"""g4_replay.py (jy5, 2026-12-18): map 4's crowd gate replayed on the arcade's own runs (jy1's captures), with jy3's records:
which enemy waits, where, how long, and what is left over 16 sprites a line.

  g4_replay.py cache RUN [RUN ...]            each run's sprites by tick into $JY5_CACHE (build/v9k/jy5/g4c): about a minute a run
  g4_replay.py run [options] RUN [RUN ...]    the gate on them
     --margin S,U      the sprites a line kept free for what grows (the street's queue, the one up high); default 2,1
     --room now|life   the head's room: its type's pictures at its record's y, or every line its record was seen on in all runs
     --pat N           the refusals after which --room life falls back to now (default 30)
     --near N          an enemy already in but not yet in the view counts by its room while within N px of it (0: not)
     --die N           N sprites a line kept on the ground's lowest 16 lines for the next to die there
     --solids 0|1      the solids (crates, pickups) counted (1) or giving way (0, map 2's rule (c)); default 0
     --live K          who is in counts by more than his picture: 0 no; 1 his type's pictures at his y, all of them; 2 those on the ground's
                       lowest lines alone (he may die there: 4 a line, not 2); 3 the same as the game counts it: 2 more there ($0F 1)
     --robo 1          RoboCop by his room (map 1's cr0) in place of his picture; 2 as the game counts it: 1 more on his lines
     --bul N           N sprites a line kept for the bullets of each shooter in the view, on the lines of his pictures
     --more M          room kept too for (a sum): 1 a magnet near the view (2 a line from the top to its lowest place), 2 a slab in the air
                       (3 a line from its place to the ground), 4 the standing throwers of the next 64 px, 8 a trooper's bullets (2 on
                       his lines)
     --pat2 N          after N refusals a head counts the picture, those let in and not yet seen and the slabs alone, margin 1
     --slab N          the slabs never held: their whole fall's room (3 a line) kept from N ticks before the tick they fall
     --cap N           the slabs held, N ticks at most (with --slab: their room kept for them before and meanwhile)
     --off             no gate: the arcade's crowd
Never held: the throwers that stand on a ledge ($1D v2: they can come from nowhere else), and the slabs at their record's tick; a slab
waits above the view for room on its whole fall (3 a line) from the tick it is due to fall.
     --show N          the longest waits printed
The model: an enemy let in D ticks late plays his recorded life D ticks late (a street walker's places moved by the camera's move
meanwhile, as the port puts him at the edge; one up high at his recorded place). What he does to RoboCop and what RoboCop does to him
is not replayed, so a thug killed at tick t in the arcade dies D ticks late here: the crowd is thicker than the game's.
Needs jy3's tools and data: $JY3 (default ~/msxports-work/v9k/jy3)."""
import argparse
import collections
import os
import pickle
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
JY3 = Path(os.environ.get("JY3", Path.home() / "msxports-work/v9k/jy3"))
CACHE = Path(os.environ.get("JY5_CACHE", ROOT / "build/v9k/jy5/g4c"))
H = 212
GATED = {0x01, 0x02, 0x2B, 0x09, 0x0F, 0x1D, 0x08, 0x12}        # (never held: $05, $03, $04; the machines are not enemies)
UP = {(1, 4), (0x1D, 2), (8, 1), (8, 2)}                        # the queue up high (msx/enemies.asm sp_slot): type, variant
STR = (("A", 0), ("B", 608), ("C", 864), ("D", 1152), ("E", 1280), ("F", 1400), ("G", 1792))


SHOOT = {0x01, 0x02, 0x08, 0x0F}
CR0 = ((-127, -112, 1), (-111, -49, 3), (-48, -33, 4), (-32, -22, 5), (-21, -14, 3), (-13, 9, 2))      # (map 1's, from his y)
ROBG = (((-127, -112, 1), (-111, -49, 3), (-48, -33, 2), (-32, -22, 2), (-21, -14, 1)),
        ((-111, -49, 2), (-48, -22, 2)), ((-96, -22, 2),), ((-111, -49, 3), (-48, -22, 1)), ((-111, -49, 3), (-48, -22, 2)), ((-111, -22, 2), (-21, -1, 1)))
ORDER = ("hud", "boom", "press", "$12", "shot", "bullet", "robo", "lift", "roller", "veh", "rider", "bike", "crowd", "last", "pair", "magnet", "car", "solid")


def losers(who):
    """{who loses lines: how many (line, sprite) pairs}: what stands past the 16th, in the list's order (front to back)"""
    n, out = np.zeros(H, np.int16), collections.Counter()

    def rank(k):
        c = "$12" if k.startswith("$12") else "crowd" if k[0] == "$" and "r" in k else k
        return ORDER.index(c) if c in ORDER else 12
    for k in sorted(who, key=rank):
        a = np.maximum(n, 16)
        n = n + who[k]
        z = int(np.maximum(n - a, 0)[n > 16].sum())
        if z:
            out[k] += z
    return out


def stretch(cx):
    return [s for s, a in STR if cx >= a][-1]


def records(run_dir):
    """{record: (type, variant, x, y, tick made, slot, tick gone)} of a run's timeline"""
    recs, slot = {}, {}
    for ln in open(run_dir / "timeline.txt"):
        if ln[0] == "#" or ln.count("\t") < 4:
            continue
        t, fr, sec, kind, what = ln.rstrip("\n").split("\t")
        m = re.match(r"record (\d+) \(\$\w+\) \$(\w+) v(\d+) at \((-?\d+), (-?\d+)\) trigger \((-?\d+), (-?\d+)\) slot (\d+)", what)
        if kind == "spawn" and m:
            r = int(m[1])
            recs[r] = [int(m[2], 16), int(m[3]), int(m[4]), int(m[5]), int(t), int(m[8]), 10 ** 6]
            slot[int(m[8])] = r
        m = re.match(r"\$(\w+) v\d+ slot (\d+)", what)
        if kind == "gone" and m and int(m[2]) in slot:
            recs[slot.pop(int(m[2]))][6] = int(t)
    return recs


def type_rooms(d=None):
    """{type: {a line from its y: the most cells any of its pictures has there}} of jy3's records"""
    for p in (JY3 / "tools/v9k/jy3", ROOT / "tools/v9k/jy3"):
        if p.is_dir() and str(p) not in sys.path:
            sys.path.insert(0, str(p))
    import jy3_state as ST
    import v9pic4 as P
    d = d or P.Data()
    room = {}
    for typ in sorted(GATED - {0x12}):
        base, nf, fl = ST._tables.ety[typ] if ST._tables else ST.Tables().ety[typ]
        best = collections.Counter()
        for i in range(nf * (4 if fl & 0x40 else 3 if fl & 1 else 1) * 6):
            if base + i >= len(d.ent) or d.ent[base + i] == 0xFFFF:
                continue
            c = collections.Counter()
            for place, bank, flash, ox, oy in d.rec(d.ent[base + i]):
                for q in range(16):
                    c[oy + q] += 1
            for k, v in c.items():
                best[k] = max(best[k], v)
        room[typ] = dict(best)
    c = collections.Counter()
    for place, bank, flash, ox, oy in d.rec(d.number(d.o["M4_SLAB"])):
        for q in range(16):
            c[oy + q] += 1
    room[0x12] = dict(c)
    return room


def cache(names):
    sys.path.insert(0, str(JY3 / "tools/v9k/jy3"))
    import jy3_state as ST
    import v9pic4 as P
    d = P.Data()
    CACHE.mkdir(parents=True, exist_ok=True)
    room = type_rooms(d)
    pickle.dump(room, open(CACHE / "room.pkl", "wb"))
    for name in names:
        m = ST.Moments(name)
        recs = records(m.run.dir)
        by = collections.defaultdict(list)
        for r, v in recs.items():
            by[v[5]].append((v[4], v[6], r))
        text, out = None, {}
        for t in sorted(m.run.ticks):
            if t not in m.run.trace or t not in m.run.own:
                continue
            w = m.run.text(t)
            text = w if w is not None else text
            st = m.state(t)
            if text is not None:
                st["text"] = [[i // 32, i % 32, int(v)] for i, v in enumerate(text[:1024]) if v & 0xFFF or v >> 12]
            tr = m.run.trace[t]

            def rec_of(ow):
                if not ow or ow[0] != "o":
                    return None
                s = int(ow[1:])
                for a, b, r in by.get(s, ()):
                    if a <= t <= b and recs[r][0] in GATED and s in tr["objs"] and tr["objs"][s]["type"] in GATED:
                        return r
                return None
            en = collections.defaultdict(list)
            for (n, x, y, fl), ow in zip(st["objs"], st["owners"]):
                r = rec_of(ow)
                if r is not None:
                    en[r] += [(x + ox, y + oy) for place, bank, flash, ox, oy in d.rec(d.number(n))]
            s2 = d.arena(st)[0] if "moving" in st else st
            fix = collections.defaultdict(lambda: np.zeros(H, np.int16))
            for x, y, q in d.hud(st):
                fix["hud"][y:y + 16] += 1
            for sx, sy, place, bank, green, i, behind in d.sprites(s2):
                ow = s2["owners"][i]
                if rec_of(ow) is not None:
                    continue
                typ = tr["objs"].get(int(ow[1:]), {}).get("type") if ow and ow[0] == "o" else None
                k = {"r": "robo", "l": "lift", "c": "solid" if ow != "cover" else "press", "h": "shot", "p": "bullet"}.get(ow[0], "?") if ow else "?"
                if typ is not None:
                    k = {0x0E: "boom", 0x1E: "bullet", 0x1A: "press", 0x1B: "roller", 0x21: "magnet", 0x19: "car", 0x22: "veh", 0x23: "veh", 0x24: "veh",
                         0x1D: "rider", 3: "pair", 4: "pair", 5: "bike", 6: "bike", 0x29: "last"}.get(typ, f"${typ:02X}")
                a, b = max(0, sy), min(H, sy + 16)
                fix[k][a:b] += 1
            out[t] = (*st["cam"], {k: v for k, v in fix.items()}, dict(en), {r: tuple(tr["objs"][recs[r][5]][k] for k in ("x", "y", "dying")) for r in en})
        pickle.dump({"recs": recs, "ticks": out}, open(CACHE / f"{name}.pkl", "wb"))
        print(name, len(out), "ticks,", len(recs), "records", flush=True)


def life_rooms(names):
    """{record: {world line: the most cells of it there in any run}}"""
    out = collections.defaultdict(collections.Counter)
    for f in CACHE.glob("*.pkl"):
        if f.stem == "room":
            continue
        q = pickle.load(open(f, "rb"))
        for t, (cx, cy, fix, en, pos) in q["ticks"].items():
            for r, cells in en.items():
                c = collections.Counter()
                for x, y in cells:
                    for k in range(16):
                        c[y + k] += 1
                for k, v in c.items():
                    if v > out[r][k]:
                        out[r][k] = v
    return out


def replay(name, a, room, life):
    q = pickle.load(open(CACHE / f"{name}.pkl", "rb"))
    recs, ticks = q["recs"], q["ticks"]
    ts = sorted(ticks)
    cam = {t: ticks[t][0] for t in ts}
    ms, mu = a.margin
    queue = {0: [], 1: [], 2: []}
    came, wait, refused, why = {}, {}, collections.Counter(), {}
    STILL = {(0x1D, 2)} | ({(0x12, 1), (0x12, 2), (0x12, 0)} if a.slab and not a.cap else set())
    start = {}                                                  # (a slab: the tick it begins to fall in the arcade)
    for r, v in recs.items():
        if v[0] == 0x12:
            f = [t for t in ts if r in ticks[t][3] and ticks[t][4][r][1] > 512]
            start[r] = f[0] if f else 10 ** 9
    due = sorted((start.get(r, v[4]), r) for r, v in recs.items() if v[0] in GATED)
    nxt = 0
    stat, over, rows = collections.defaultdict(collections.Counter), collections.Counter(), []
    crowd = collections.Counter()
    lost = collections.defaultdict(collections.Counter)
    last = pict = np.zeros(H, np.int16)
    lastwho = {}
    end = min((t for t in ts if cam[t] >= 1792), default=10 ** 9)
    for t in ts:
        cx, cy, fix, en0, pos0 = ticks[t]
        while nxt < len(due) and due[nxt][0] <= t:
            r = due[nxt][1]
            v = recs[r]
            if (v[0], v[1]) in STILL and not a.off:
                came[r], wait[r] = t - (start[r] - v[4] if r in start else 0), 0
            else:
                queue[2 if v[0] == 0x12 else 1 if (v[0], v[1]) in UP else 0].append(r)
            nxt += 1
        fixed = np.zeros(H, np.int16)
        fix = {k: v for k, v in fix.items() if k != "solid" or a.solids}
        for k, v in fix.items():
            fixed += v
        entered = False
        for k in (2, 0, 1):
            while queue[k]:
                r = queue[k][0]
                typ, var, x, y, t0, slot, gone = recs[r]
                if a.off:
                    ok = True
                elif entered:
                    ok = False
                else:
                    # its lines: the last picture's counts + its room
                    w = life[r] if a.room == "life" and refused[r] < a.pat else {y + dy: n for dy, n in room[typ].items()}
                    if k == 2:
                        w = {l: 3 for l in range(512, 754)}
                    if a.more & 8 and typ == 0x08:
                        w = {l: n + (2 if l - y >= -36 else 0) for l, n in w.items()}
                    late = refused[r] >= a.pat2
                    lim = 16 - (1 if late else mu if k else ms)
                    cnt = pict if late else last
                    ok, bad = True, None
                    for wl, n in w.items():
                        l = wl - cy - 36
                        if 0 <= l < H:
                            c = cnt[l] + n + (a.die if 170 <= l < 190 else 0)
                            if c > lim and (bad is None or c > bad[0]):
                                ok, bad = False, (int(c), l)
                    if not ok and r not in why:
                        why[r] = (bad, {k2: int(v2[bad[1]]) for k2, v2 in lastwho.items() if v2[bad[1]]})
                if not ok and k == 2 and a.cap and refused[r] >= a.cap:
                    ok = True
                if not ok:
                    refused[r] += 1
                    break
                queue[k].pop(0)
                came[r] = t - (start[r] - t0 if r in start else 0)
                wait[r] = came[r] - t0
                if wait[r]:
                    entered = True
        # the picture of this tick
        who = dict(fix)
        n = fixed.copy()
        nv = 0
        extra = np.zeros(H, np.int16)
        must = np.zeros(H, np.int16)
        for r, tc in came.items():
            typ, var, x0, y0, t0, slot, gone = recs[r]
            tt = t - (tc - t0)
            if tt > gone or tt not in ticks or r not in ticks[tt][3]:
                continue
            dx = 0 if typ == 0x12 or (typ, var) in STILL else cam[tc] - cam.get(t0, cam[tc])
            w = np.zeros(H, np.int16)
            vis = False
            for x, y in ticks[tt][3][r]:
                sx, sy = x + dx - cx, y - cy - 36
                if -16 < sx < 256 and -16 < sy < H:
                    w[max(0, sy):sy + 16] += 1
                    vis = True
            if vis:
                nv += 1
                n += w
                who[f"${typ:02X}r{r}"] = w
                px, py, dy = ticks[tt][4][r]
                g = np.zeros(H, np.int16)
                if a.live and not dy:
                    for d2, c in room[typ].items():
                        l = py + d2 - cy - 36
                        if 0 <= l < H and a.live == 3 and -15 <= d2 <= 0:
                            g[l] = {0x01: 2, 0x2B: 2, 0x09: 2, 0x1D: 2, 0x0F: 1}.get(typ, 0)
                        elif 0 <= l < H and a.live < 3 and (a.live == 1 or d2 >= -15):
                            g[l] = max(0, c - w[l])
                if a.more & 8 and typ == 0x08 and not dy:
                    for d2 in range(-36, 1):
                        l = py + d2 - cy - 36
                        if 0 <= l < H:
                            g[l] += 2
                if a.more & 2 and typ == 0x12:
                    b = max(0, py - cy - 36 - 15)
                    g[b:min(H, 754 - cy - 36)] = 3
                    g = np.maximum(g - w, 0)
                if a.bul and typ in SHOOT and not dy:
                    g[w > 0] += a.bul
                extra += g
            elif a.near:
                px, py, dy = ticks[tt][4][r]
                if -a.near <= px + dx - cx < 256 + a.near and not dy:
                    for d2, c in room[typ].items():
                        l = py + d2 - cy - 36
                        if 0 <= l < H:
                            must[l] += c
        if a.more:
            for mx, my in () if not a.more & 1 else ((487, 715), (711, 715), (1239, 715)):           # (the magnets: their lowest y)
                if -40 < mx - cx < 296 and my - cy - 36 > 0:
                    g = np.zeros(H, np.int16)
                    g[:min(H, my - cy - 36)] = 2
                    extra += np.maximum(g - fix.get("magnet", 0), 0)
            for r, v in recs.items():
                if v[0] == 0x12 and a.slab and r not in came and start[r] - t < a.slab and -24 < v[2] - cx < 256 + 24:
                    must[:max(0, min(H, 754 - cy - 36))] += 3
                if a.more & 4 and v[0] != 0x12 and (v[0], v[1]) in STILL and r not in came and 0 <= v[2] - cx - 256 < 64 + 32:
                    for d2, c in room[v[0]].items():
                        l = v[3] + d2 - cy - 36
                        if 0 <= l < H:
                            extra[l] += c
        if a.robo and "robo" in fix:
            x9, y9 = q["robo"][t] if "robo" in q else (0, None)
            g = np.zeros(H, np.int16)
            yl = int(np.nonzero(fix["robo"])[0].max()) if fix["robo"].any() else None
            if yl is not None:
                if a.robo >= 3:
                    for a0, b0, c in ROBG[a.robo - 3]:
                        extra[max(0, yl - 9 + a0):max(0, yl - 9 + b0 + 1)] += c
                elif a.robo == 2:
                    extra[max(0, yl - 9 - 48):yl + 1] += 1
                else:
                    for a0, b0, c in CR0:
                        g[max(0, yl - 9 + a0):max(0, yl - 9 + b0 + 1)] = c
                    extra += np.maximum(g - fix["robo"], 0)
        s = stretch(cx)
        k = int(n.max())
        ls = losers(who) if k > 16 else {}
        for q2, v2 in ls.items():
            lost["crowd" if q2[0] == "$" and not q2.startswith("$12") else q2[:3] if q2[0] == "$" else q2][s] += 1
        stat[s][min(k, 40)] += 1
        crowd[nv] += 1
        if k > 16:
            l = int(n.argmax())
            rows.append((t, s, k, l, {q2: int(v2[l]) for q2, v2 in who.items() if v2[l]}, dict(ls)))
        last, lastwho, pict = n + must + extra, who, n + must
    return stat, rows, wait, {r: queue[k] for k in queue for r in queue[k]}, recs, why, crowd, end, came, lost


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["cache", "run"])
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--margin", default="2,1")
    ap.add_argument("--room", default="now")
    ap.add_argument("--pat", type=int, default=30)
    ap.add_argument("--near", type=int, default=0)
    ap.add_argument("--die", type=int, default=0)
    ap.add_argument("--solids", type=int, default=0)
    ap.add_argument("--more", type=int, default=0)
    ap.add_argument("--live", type=int, default=0)
    ap.add_argument("--pat2", type=int, default=10 ** 6)
    ap.add_argument("--robo", type=int, default=0)
    ap.add_argument("--bul", type=int, default=0)
    ap.add_argument("--slab", type=int, default=0)
    ap.add_argument("--cap", type=int, default=0)
    ap.add_argument("--off", action="store_true")
    ap.add_argument("--show", type=int, default=0)
    ap.add_argument("--rows", type=int, default=0)
    ap.add_argument("--who", default="")
    a = ap.parse_args()
    if a.what == "cache":
        return cache(a.runs)
    a.margin = tuple(int(v) for v in a.margin.split(","))
    room = pickle.load(open(CACHE / "room.pkl", "rb"))
    life = life_rooms(a.runs) if a.room == "life" else None
    for name in a.runs:
        stat, rows, wait, left, recs, why, crowd, end, came, lost = replay(name, a, room, life)
        tot = sum(sum(c.values()) for c in stat.values())
        ov = {s: sum(v for k, v in c.items() if k > 16) for s, c in stat.items()}
        most = max(max(c) for c in stat.values())
        held = {r: w for r, w in wait.items() if w > 0}
        late = [r for r, t in came.items() if t >= end]
        print(f"{name}: over 16 in {sum(ov.values())} of {tot} ticks (the most {most}; " + " ".join(f"{s} {ov[s]}" for s in sorted(ov)) + f"); "
              f"{len(held)} held, {sum(held.values())} ticks in all, the longest {max(held.values(), default=0)}; never in {len(left)}"
              + (f" {sorted(left)}" if left else "") + (f"; in after the boss point {len(late)}" if late else ""))
        print("    ticks in which somebody loses a line: " + ("; ".join(f"{k} " + " ".join(f"{s} {v[s]}" for s in sorted(v)) for k, v in sorted(lost.items(), key=lambda q: -sum(q[1].values()))) or "none"))
        for r, w in sorted(held.items(), key=lambda q: -q[1])[:a.show]:
            v = recs[r]
            print(f"    record {r} ${v[0]:02X} v{v[1]} ({v[2]}, {v[3]}) due {v[4]}: {w} ticks, "
                  + (f"{why[r][0][0]} on line {why[r][0][1]}: " + ", ".join(f"{k} {n}" for k, n in sorted(why[r][1].items(), key=lambda q: -q[1])) if r in why else "behind another"))
        for t, s, k, l, w, ls in [r for r in rows if not a.who or any(q.startswith(a.who) for q in r[5])][:a.rows]:
            print(f"    over: tick {t} {s} line {l}: {k}: " + ", ".join(f"{q} {n}" for q, n in sorted(w.items(), key=lambda q: -q[1]))
                  + " | lose: " + ", ".join(f"{q} {n}" for q, n in ls.items()))


if __name__ == "__main__":
    main()
