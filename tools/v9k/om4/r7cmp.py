#!/usr/bin/env python3
"""r7cmp.py PREFIX RUN... (om4, 2026-12-22): round 7 of the port, played in the small machine (tools/v9k/sim) by the keys of a MAME run (step om1's: $JY_RUNS), against that run, tick by tick:
his place and state, the camera, every enemy's type, place, frame, energy and facing. tools/v9k/nf5/r5p5.tcl's mode "sync" and r5cmp5.py in one.

The port's state before its tick n is MAME's after tick n; its keys of tick n are MAME's of tick n + 1. The crowd's gate is off (W7_OFF 1: everybody at once, as MAME's crowd) unless --gate.
His energy is filled as the run's pilot did; a weapon that MAME's player is given (the run's pokes) comes the same tick, with its shots, and so does the boss's
energy where the pilot has set it (a fall of more than 12).
--die       he dies by the hit that killed MAME's player (his energy 1 before that tick, not filled till the new life); the arcade's 34 still ticks after its
            continue, in which he draws his gun, are left out of MAME's ticks (the port's new life has no gun draw: the user's decision)
--force     his place put to MAME's when it is off while he stands or walks in both (told: "forced")
--ep        by enemy: the runs of ticks in which it is missing, extra, or its place, frame, energy or facing differs
--expl      the explosions: the tick and place of each in both
--loss      the hits on him by tick (MAME's: his flash's count $FFB25C set)
--score     the points' gains
--shots     the enemies' shots by type: MAME's of each tick beside the port's (type, place, spark); the robots' bombs (type 4; the port's own four slots,
            msx/far27.asm) with their state (0 flies, 1 bursts) in the spark's place
--his       his own shots, by place
--sounds    every sound command by tick: MAME's (sound.txt: each write to the latch) beside what the port asks (sfx's A as msx/sound.asm pq_pseudo reads it)
--from A --to B, --types 1,2,.. (hexadecimal), --show N
As a module: play(prefix, run, ...) -> Log; compare(log, trace, ...) -> Counter by type.
"""
import argparse
import collections
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "om1"), str(HERE.parent / "om2"), str(HERE.parent / "sim")]
from machine import Build, Machine, enter, press  # noqa: E402
from r7pilot import KEYS, OBJ, Course  # noqa: E402

TYPES = {1, 2, 8, 0xF, 0x1C, 0x1D, 0x2B, 0x2D}
DRAW = 34                                                                       # the still ticks of the arcade's gun draw


def death(tr):
    """(the tick of the hit that kills MAME's player, his new life's first tick)"""
    a = next((k for k in sorted(tr) if not int(str(tr[k]["en"]), 16)), None)
    return a, a and next((k for k in sorted(tr) if k > a and int(str(tr[k]["en"]), 16)), None)


class Log:
    """the play: T {n: his state}, O {n: [its objects]}, X {n: [explosions]}, I {n: a hit on him (r_hurt raised)}, Y [(n, points)], J [(n, dx, dy)], Q [what else]"""

    def __init__(self):
        self.T, self.O, self.X, self.I, self.W, self.E, self.S, self.Y, self.J, self.Q = {}, {}, {}, {}, {}, {}, {}, [], [], []
        self.Z, self.M = [], []                                                 # the sounds asked [(n, command)], the music's [(n, mus_q)]
        self.end = ""


def play(prefix, tr, force=False, gate=False, until=None, opl=0, noise=0, poke=None, build=None, die=False):
    b = build or Build(prefix)
    g, lg = b.g, Log()
    m = Machine(b, opl, noise=noise)
    m.run(until=8.0)
    enter(m, 7)
    c = Course(m, "sync", fill=False)
    m.stop_at("tk_go")
    n, last, score = 0, max(tr) if until is None else until, 0
    m.stop_at("sfx", fn=lambda q: lg.Z.append((n + 1, q.L.m_get(q.m, 9))))      # (asked in the tick that runs: n's successor)
    end, new = death(tr) if die else (None, None)
    end, new = end or last + 9, new or last + 9
    hu = 0
    try:
        while n < last:
            if m.run(12.0) is None:
                lg.end = f"no tick for 12 s after tick {n}: flow {m.peek('flow')}, map {m.peek('st_map')}"
                break
            if m.peek("st_map") != 5:
                lg.end = f"map {m.peek('st_map')} at tick {n}"
                break
            n += 1
            c.n = n
            c.read()
            q = tr.get(n)
            en, mx = m.peek("r_energy"), m.peek("r_emax")
            hu, was = m.peek("r_hurt"), hu                                       # ($FFB25C: 8 at a hit, one less a tick)
            if hu == 8 or hu > was:
                lg.I[n] = hu
            if not end <= n < new:
                m.poke("r_energy", 1 if n == end - 1 else mx)
            if not gate:
                m.poke("W7_OFF", 1)
            if poke:
                poke(m, n)
            lg.W[n] = m.peek("W7_N")
            if q:
                if force and c.st == 0 and q["st"] == 0 and (c.x, c.y) != (q["x"], q["y"]):
                    lg.J.append((n, c.x - q["x"], c.y - q["y"]))
                    m.poke("rx", q["x"] & 255, q["x"] >> 8)
                    m.poke("ry", q["y"] & 255, q["y"] >> 8)
                    c.x, c.y = q["x"], q["y"]
                p = tr.get(n - 1, q)
                if q["wp"] and (q["wp"] != p["wp"] and q["wp"] != m.peek("wp_cur") or q["wp"] == m.peek("wp_cur") and int(q["ammo"], 16) > int(p["ammo"], 16)):
                    lg.Q.append(f"weapon {q['wp']} with {q['ammo']} shots at tick {n}")
                    m.poke("wp_cur", q["wp"])
                    m.poke("wp_ammo", int(q["ammo"], 16))
            if q and c.boss:                                                    # (the runs that end the fight: the pilot has set his energy)
                e0, e1 = ([o["energy"] for o in r["objs"].values() if o["type"] == 0x2D] for r in (tr.get(n - 1, q), q))
                if e0 and e1 and e0[0] - e1[0] > 12:
                    lg.Q.append(f"the boss's energy {e1[0]} at tick {n}")
                    m.poke(c.b5["b5_hp"], e1[0])
                    c.boss = c.boss._replace(hp=e1[0])
            lg.T[n] = dict(x=c.x, y=c.y, st=c.st, aim=c.aim, cx=c.cam, cy=c.w("cam_y"), wp=m.peek("wp_cur"), ammo=m.peek("wp_ammo"), ed=c.ed)
            if c.boss and c.boss.f and c.boss.die != 255:                       # (om5) the boss $2D, one object more (msx/boss5.asm: a state of his own)
                b5 = c.boss
                c.objs.append(OBJ("boss", 0x2D, 1, b5.x, b5.y, b5.f, b5.face, b5.act, b5.hp, b5.die))
            lg.O[n] = c.objs
            ex = g["EX7"]
            lg.X[n] = [(m.peek(a), m.peek(a + 2, 2), m.peek(a + 4, 2)) for a in range(ex, ex + 64, 8) if m.peek(a)]
            a, k = g["eb_tab"], g["EB_N"]
            lg.E[n] = [tuple(m.peek(a + 16 * i + j) for j in range(16)) for i in range(k) if m.peek(a + 16 * i)]
            lg.E[n] += [(4, 0, 0, m.peek(a + 3), m.peek(a + 4), 0, m.peek(a + 6), m.peek(a + 7), 0, 0, 0, 0, m.peek(a + 11) >> 7) for a in (g[f"DBM_S{i}"] for i in range(4)) if m.peek(a) == g["DBM_T"]]
            a = g["shots"]
            lg.S[n] = [(m.peek(a + 8 * i), m.peek(a + 8 * i + 2, 2), m.peek(a + 8 * i + 5, 2)) for i in range(3) if m.peek(a + 8 * i) != 255]
            s = int.from_bytes(bytes(m.peek(g["score"] + i) for i in range(4)), "big")
            if s != score:
                lg.Y.append((n, int(f"{s:x}") - int(f"{score:x}")))
                score = s
            nx = tr.get(n + 1)
            if not nx:
                break
            m.joystick(sum(KEYS.get(k, 0) for k in nx["k"]))
    except RuntimeError as e:
        lg.end = str(e)
    lg.notes = m.notes()
    lg.n = n
    lg.m, lg.c = m, c
    return lg


def objs_m(q, types):
    """MAME's characters of a tick: (type, x, y, act, frame, energy, dying, face, slot)"""
    return [(o["type"], o["x"], o["y"], int(str(o["act"]), 16), o["frame"], o["energy"], o["dying"], o["face"] if o["type"] != 0x1C else 0, s)
            for s, o in q["objs"].items() if o["type"] in types and (o["frame"] or o["type"] == 0x1C)]


def objs_p(lg, n, types):
    """the port's; a robot $1C's picture is counted from 1 in the port, and it has no facing (draw_1c ignores it)"""
    return [(o.type, o.x, o.y, o.act, o.frame - 1 if o.type == 0x1C else o.frame, o.hp, o.dead, o.face if o.type != 0x1C else 0, o.slot)
            for o in lg.O.get(n, []) if o.type in types]


def match(a, b):
    """pairs of a MAME object and the port's, the nearest pairs of one type first; a killed $01 may still be $01 in one of them"""
    kin = {2: 1}
    c = sorted(((abs(p[1] - m[1]) + abs(p[2] - m[2])) * 2 + (m[0] != p[0]) * 8 + (m[6] != p[6]) * 4 + (m[4] != p[4]) + (m[7] & 1 != p[7] & 1), i, j)
               for i, m in enumerate(a) for j, p in enumerate(b) if kin.get(m[0], m[0]) == kin.get(p[0], p[0]))
    got, used = {}, set()
    for _, i, j in c:
        if i not in got and j not in used:
            got[i] = j
            used.add(j)
    return [(m, b[got[i]] if i in got else None) for i, m in enumerate(a)], [p for j, p in enumerate(b) if j not in used]


def what(m, p):
    return "missing" if p is None else "place" if p[1:3] != m[1:3] else "frame" if p[4] != m[4] else "energy" if p[5] != m[5] else "face" if (p[7] & 1) != (m[7] & 1) else "same"


def compare(lg, tr, ks, types=TYPES):
    stat = collections.defaultdict(collections.Counter)
    for n in ks:
        pairs, extra = match(objs_m(tr[n], types), objs_p(lg, n, types))
        for m, p in pairs:
            stat[m[0]]["ticks"] += 1
            stat[m[0]][what(m, p)] += 1
        for p in extra:
            stat[p[0]]["extra"] += 1
    return stat


def episodes(lg, tr, ks, types, show):
    live, out = {}, []
    for n in ks:
        pairs, extra = match(objs_m(tr[n], types), objs_p(lg, n, types))
        now = {(m[0], m[8], what(m, p)): (n, m, p) for m, p in pairs if what(m, p) != "same"}
        now.update({(p[0], p[8], "extra"): (n, None, p) for p in extra})
        for k, v in now.items():
            if k in live:
                live[k][1] = n
            else:
                live[k] = [n, n, v[1], v[2]]
        for k in [k for k in live if k not in now]:
            out.append((k, live.pop(k)))
    out += list(live.items())
    for (t, s, w), (a, b, m, p) in sorted(out, key=lambda e: e[1][0])[:show]:
        mt = f"M {m[1]},{m[2]} act {m[3]:X} fr {m[4]} en {m[5]} dy {m[6]} f {m[7]}" if m else "M -"
        pt = f"P {p[8]} {p[1]},{p[2]} act {p[3]:X} fr {p[4]} en {p[5]} dead {p[6]} f {p[7]}" if p else "P -"
        print(f"  {a}-{b} ({b - a + 1}) ${t:02X} {s} {w}: {mt} | {pt}")
    print(f"  {len(out)} runs of ticks in all")


def near(M, P, reach=2):
    """(on the same tick, within REACH ticks, M's alone, P's alone)"""
    left, lost, close = sorted(P - M), [], 0
    for n in sorted(M - P):
        k = min((x for x in left if abs(x - n) <= reach), key=lambda x: abs(x - n), default=None)
        if k is None:
            lost.append(n)
        else:
            left.remove(k)
            close += 1
    return len(M & P), close, lost, left


CUT = [None]                                                                    # --die: the tick his new life starts, the gun draw's still ticks after it left out


def at(n):
    """a run's tick as the port counts it; 0: one of the draw's still ticks"""
    return n if CUT[0] is None or n <= CUT[0] else 0 if n <= CUT[0] + DRAW else n - DRAW


def losses(lg, run, a, b, show):
    M, was = set(), 0
    for ln in (Path(os.environ["JY_RUNS"]) / run / "raw.txt").read_text().splitlines():
        f = ln.split("|")
        if len(f) > 1 and a <= at(int(f[0].split()[1])) <= b:
            r = bytes.fromhex(f[1].replace("R", "").strip())                     # ($FFB234 on)
            if len(r) > 0x28:
                if r[0x28] == 8 or r[0x28] > was:
                    M.add(at(int(f[0].split()[1])))
                was = r[0x28]
    P = {n for n in lg.I if a <= n <= b}
    same, close, lost, left = near(M, P)
    print(f"  hits on him: MAME {len(M)} ticks, the port {len(P)}; on the same tick {same}, within two ticks {close} more" + (f"; MAME only {lost[:show]}" if lost else "") + (f"; port only {left[:show]}" if left else ""))


def shots_m(run, a, b):
    """MAME's enemies' shots {tick: [(type, x, y, spark (type 4, the robots' bombs: its state), slot)]}"""
    d = {}
    for ln in (Path(os.environ["JY_RUNS"]) / run / "trace.txt").read_text().splitlines():
        if ln.startswith("T ") and a <= at(int(ln.split()[1])) <= b:
            v = [e.split() for e in re.search(r"\| P (.*?) \| H", ln)[1].split(";") if e.strip()]
            d[at(int(ln.split()[1]))] = [(int(e[1]), int(e[3]), int(e[4]), int(e[2] if e[1] == "4" else e[7]), int(e[0])) for e in v]
    return d


def shots(lg, run, ks, show):
    M, stat, out = shots_m(run, ks[0], ks[-1]), collections.defaultdict(collections.Counter), []
    for n in ks:
        a = M.get(n, [])
        b = [(e[0], e[3] | e[4] << 8, e[6] | e[7] << 8, e[12]) for e in lg.E.get(n, []) if e[0] < 16]
        left = list(b)
        for e in a:
            stat[e[0]]["n"] += 1
            if e[:4] in left:
                left.remove(e[:4])
                stat[e[0]]["same"] += 1
                continue
            q = min((p for p in left if p[0] == e[0]), key=lambda p: abs(p[1] - e[1]) + abs(p[2] - e[2]), default=None)
            d = q and abs(q[1] - e[1]) + abs(q[2] - e[2])
            k = "missing" if q is None or d > 12 else "spark" if d == 0 else "near"
            stat[e[0]][k] += 1
            if k != "missing":
                left.remove(q)
            out.append((n, k, "M", e, "P", q if k != "missing" else None))
        for p in left:
            stat[p[0]]["extra"] += 1
            out.append((n, "extra", "M", None, "P", p))
    for t, s in sorted(stat.items()):
        print(f"  shots of type {t}: {s['n']} shot-ticks in MAME, same {s['same']}, spark's count {s['spark']}, near {s['near']}, missing {s['missing']}, extra {s['extra']}")
    for e in out[:show]:
        print("   ", *e)


PSEUDO = bytes.fromhex("0A0F100A142811140A140000300000000718090A")                  # (msx/sound.asm pq_pseudo: proj_sounds by type, his weapons'; weapon 3's
                                                                                # $0A lies in row $04 there, louder)


def sounds(lg, run, ks, show):
    M, P = collections.Counter(), collections.Counter()
    for ln in (Path(os.environ["JY_RUNS"]) / run / "sound.txt").read_text().splitlines():
        f = ln.split()
        if ln[0] != "#" and ks[0] <= at(int(f[2])) <= ks[-1]:
            M[at(int(f[2])), int(f[3], 16)] += 1
    for n, a in lg.Z:
        if ks[0] <= n <= ks[-1]:
            P[n, PSEUDO[a - 0x50] if 0x50 <= a < 0x64 else a] += 1
    left, rows = collections.Counter(P), collections.defaultdict(lambda: [0, 0, 0, 0, []])
    for k in sorted(M):                                                         # (the latch's first write of a command by tick; a repeat in one tick is one sound)
        rows[k[1]][0] += 1
        d = next((d for d in (0, 1, -1, 2, -2) if left.get((k[0] + d, k[1]))), None)
        if d is None:
            rows[k[1]][4].append(f"-{k[0]}")
        else:
            rows[k[1]][1 if not d else 2] += 1
            del left[k[0] + d, k[1]]
    for k in sorted(left):
        rows[k[1]][3] += 1
        rows[k[1]][4].append(f"+{k[0]}")
    print("  sounds, by command: MAME's ticks, the port on the same tick, within two, the port alone; the ticks (- MAME alone, + the port alone)")
    for c, (a, b, d, e, w) in sorted(rows.items()):
        print(f"    ${c:02X}: {a:4d} {b:4d} {d:3d} {e:3d}  {' '.join(sorted(w, key=lambda v: int(v[1:]))[:show])}")


def his(lg, run, ks, show):
    """his own shots: MAME's of each tick beside the port's, by place"""
    stat, out = collections.Counter(), []
    for ln in (Path(os.environ["JY_RUNS"]) / run / "trace.txt").read_text().splitlines():
        if not ln.startswith("T ") or at(int(ln.split()[1])) not in lg.S or not ks[0] <= at(int(ln.split()[1])) <= ks[-1]:
            continue
        n = at(int(ln.split()[1]))
        a = [tuple(int(v) for v in e.split()[1:3]) for e in re.search(r"\| H (.*?) \| C", ln)[1].split(";") if e.strip()]
        b = [e[1:3] for e in lg.S[n]]
        for e in list(a):
            stat["n"] += 1
            if e in b:
                a.remove(e)
                b.remove(e)
                stat["same"] += 1
        for e in a:
            q = min(b, key=lambda p: abs(p[0] - e[0]) + abs(p[1] - e[1]), default=None)
            if q and abs(q[0] - e[0]) + abs(q[1] - e[1]) <= 12:
                b.remove(q)
                stat["near"] += 1
            else:
                q = None
                stat["missing"] += 1
            out.append((n, "M", e, "P", q))
        stat["extra"] += len(b)
        out += [(n, "M", None, "P", q) for q in b]
    print(f"  his shots: {stat['n']} shot-ticks in MAME, same {stat['same']}, near {stat['near']}, missing {stat['missing']}, extra {stat['extra']}")
    for e in out[:show]:
        print("   ", *e)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prefix")
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--from", dest="a", type=int, default=1)
    ap.add_argument("--to", dest="b", type=int)
    ap.add_argument("--show", type=int, default=20)
    ap.add_argument("--types", default="")
    for o in ("ep", "loss", "expl", "score", "shots", "his", "sounds", "force", "gate", "die"):
        ap.add_argument("--" + o, action="store_true")
    z = ap.parse_args()
    from omcom import J
    types = {int(t, 16) for t in z.types.split(",") if t} or TYPES
    for run in z.runs:
        tr = J.Run(run).trace
        CUT[0] = death(tr)[1] if z.die else None
        if CUT[0]:
            new = CUT[0]
            tr = {n - (DRAW if n > new else 0): q for n, q in tr.items() if not new < n <= new + DRAW}
        lg = play(z.prefix, tr, z.force, z.gate, z.b, die=z.die)
        ks = [n for n in sorted(lg.T) if n in tr and z.a <= n <= (z.b or n)]
        him = [n for n in ks if (lg.T[n]["x"], lg.T[n]["y"], lg.T[n]["st"]) != (tr[n]["x"], tr[n]["y"], tr[n]["st"])]
        cam = [n for n in ks if (lg.T[n]["cx"], lg.T[n]["cy"]) != (tr[n]["cx"], tr[n]["cy"])]
        print(f"{run}: ticks {ks[0]}-{ks[-1]} of {max(tr)}; his place or state differs at {len(him)}, first {him[:8]}; the camera at {len(cam)}, first {cam[:8]}; forced {len(lg.J)}, first {lg.J[:4]}; {lg.Q}"
              + (f"; ended: {lg.end}" if lg.end else "") + (f"; notes: {lg.notes[:200]}" if lg.notes else ""))
        if z.loss:
            losses(lg, run, ks[0], ks[-1], z.show)
        if z.shots:
            shots(lg, run, ks, z.show)
        if z.his:
            his(lg, run, ks, z.show)
        if z.sounds:
            sounds(lg, run, ks, z.show)
        if z.score:
            v = [(int(ln.split()[1]), int(re.search(r" pt (\w+)", ln)[1])) for ln in (Path(os.environ["JY_RUNS"]) / run / "trace.txt").read_text().splitlines() if ln.startswith("T ")]
            M = [(n, q - p) for (_, p), (n, q) in zip(v, v[1:]) if q != p and ks[0] <= n <= ks[-1]]
            P = [y for y in lg.Y if ks[0] < y[0] <= ks[-1]]
            same = collections.Counter(M) & collections.Counter(P)
            print(f"  points: MAME {len(M)} gains, {sum(x for _, x in M)}; the port {len(P)}, {sum(x for _, x in P)}; on the same tick {sum(same.values())}")
            print("   MAME only", *sorted((collections.Counter(M) - same))[:z.show], "\n   port only", *sorted((collections.Counter(P) - same))[:z.show])
        if z.expl:
            def starts(d):                                          # (the arcade's shows its second picture first when its place in the table comes after its maker's)
                return {(n, x, y) for n, v in d.items() for (p, x, y) in v if not any((x, y) == w[1:] for w in d.get(n - 1, []))}
            M = starts({n: [(o["frame"], o["x"], o["y"]) for o in tr[n]["objs"].values() if o["type"] == 0x0E] for n in ks})
            P = starts({n: lg.X.get(n, []) for n in ks})
            print(f"  explosions begun: MAME {len(M)}, the port {len(P)}, the same tick and place {len(M & P)}")
            for e in sorted(M ^ P)[:z.show]:
                print("   ", "MAME only" if e in M else "port only", e)
        if z.ep:
            episodes(lg, tr, ks, types, z.show)
        tot = collections.Counter()
        for t, s in sorted(compare(lg, tr, ks, types).items()):
            tot.update(s)
            print(f"  ${t:02X}: {s['ticks']} object-ticks in MAME, same {s['same']}, place {s['place']}, frame {s['frame']}, energy {s['energy']}, facing {s['face']}, missing {s['missing']}, extra {s['extra']}")
        print(f"  all: {tot['ticks']}, same {tot['same']} ({100 * tot['same'] / max(1, tot['ticks']):.1f} %), missing {tot['missing']}, extra {tot['extra']}")


if __name__ == "__main__":
    main()
