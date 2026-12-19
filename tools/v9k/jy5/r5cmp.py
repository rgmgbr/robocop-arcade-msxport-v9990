#!/usr/bin/env python3
"""r5cmp.py (jy5, 2026-12-18): a run of the port by a MAME run's keys (tools/v9k/jy5/r4sync.tcl, r5_off 1) against that run, tick by
tick: his place and state, the camera, every enemy's type, place, action, frame and energy.

Usage: r5cmp.py LOG RUN [--from A] [--to B] [--show N] [--ep] [--loss] [--boss]
--boss: the two vehicles' ($22) places and energies by tick, the runs of ticks in which they differ.
--loss: his energy's losses by tick in both (the pilots of both fill it at every tick: a loss shows for one).
--ep: by enemy, the runs of ticks in which its place, frame or energy differs (the actions are numbered otherwise in places).
The port's line of tick n is its state before tick n: MAME's after tick n (the round's first walking tick: 38 in both).
An enemy of MAME (types $01-$0F, $12, $1D, $2B, $29) is matched with the port's nearest of its type; the differences are counted by type.
"""
import argparse
import collections
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent.parent / "jy1"), str(Path(__file__).resolve().parent)]
import jycom  # noqa: E402
from r5log import Log  # noqa: E402

TYPES = {1, 2, 3, 4, 5, 8, 9, 0xF, 0x12, 0x1D, 0x2B, 0x29}


def objs_m(m):
    """MAME's characters of a tick: (type, x, y, act, frame, energy, dying, face)"""
    return [(o["type"], o["x"], o["y"], int(str(o["act"]), 16), o["frame"], o["energy"], o["dying"], o["face"], s) for s, o in m["objs"].items()
            if o["type"] in TYPES]


def objs_p(lg, n):
    return [(o["type"], o["x"], o["y"], o["act"], o["frame"], o["hp"], o["dead"], o["face"], o["slot"]) for o in lg.O.get(n, [])
            if o["type"] in TYPES]


def match(a, b):
    """pairs of a MAME object and the port's of the same type, the nearest first"""
    out, b = [], list(b)
    for m in sorted(a, key=lambda o: (o[0], o[1])):
        c = [(abs(p[1] - m[1]) + abs(p[2] - m[2]), i) for i, p in enumerate(b) if p[0] == m[0]]
        if c:
            d, i = min(c)
            out.append((m, b.pop(i)))
        else:
            out.append((m, None))
    return out, b


def episodes(lg, tr, ks, show):
    live, out = {}, []
    for n in ks:
        pairs, extra = match(objs_m(tr[n]), objs_p(lg, n))
        now = {}
        for m, p in pairs:
            w = "missing" if p is None else "place" if p[1:3] != m[1:3] else "frame" if p[4] != m[4] else "energy" if p[5] != m[5] else \
                "face" if (p[7] & 1) != (m[7] & 1) else None
            if w:
                now[(m[0], m[8], w)] = (n, m, p)
        for p in extra:
            now[(p[0], p[8], "extra")] = (n, None, p)
        for k, v in now.items():
            if k in live:
                live[k][1] = n
            else:
                live[k] = [n, n, v[1], v[2]]
        for k in [k for k in live if k not in now]:
            out.append((k, live.pop(k)))
    out += list(live.items())
    for (t, s, w), (a, b, m, p) in sorted(out, key=lambda e: e[1][0])[:show]:
        mt = f"M {m[1]},{m[2]} act {m[3]} fr {m[4]} en {m[5]} dy {m[6]} f {m[7]}" if m else "M -"
        pt = f"P {p[8]} {p[1]},{p[2]} act {p[3]} fr {p[4]} en {p[5]} dead {p[6]} f {p[7]}" if p else "P -"
        print(f"  {a}-{b} ({b - a + 1}) ${t:02X} {s} {w}: {mt} | {pt}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("log")
    ap.add_argument("run")
    ap.add_argument("--from", dest="a", type=int, default=1)
    ap.add_argument("--to", dest="b", type=int, default=10 ** 6)
    ap.add_argument("--show", type=int, default=20)
    ap.add_argument("--ep", action="store_true")
    ap.add_argument("--loss", action="store_true")
    ap.add_argument("--boss", action="store_true")
    z = ap.parse_args()
    lg = Log(z.log)
    tr = jycom.Run(z.run).trace
    ks = [n for n in sorted(lg.T) if n in tr and z.a <= n <= z.b]
    him = [n for n in ks if (lg.T[n]["x"], lg.T[n]["y"], lg.T[n]["st"]) != (tr[n]["x"], tr[n]["y"], tr[n]["st"])]
    cam = [n for n in ks if (lg.T[n]["cx"] + 256, lg.T[n]["cy"]) != (tr[n]["cx"], tr[n]["cy"])]
    print(f"{z.run}: ticks {ks[0]}-{ks[-1]}; his place or state differs at {len(him)}, first {him[:6]}; the camera at {len(cam)}, first {cam[:6]}")
    if z.boss:
        live, same, off = {}, 0, 0
        for n in ks + [10 ** 9]:
            now = {}
            if n in lg.G:
                m = [(o["x"], o["energy"], o["dying"]) for o in tr[n]["objs"].values() if o["type"] == 0x22]
                for g in lg.G[n]:
                    if int(g[1]) == 1 and m:
                        p = (int(g[2]), int(g[5]))
                        q = min(m, key=lambda o: abs(o[0] - p[0]))
                        if q[:2] == p:
                            same += 1
                        else:
                            off += 1
                            now[(g[0], "energy" if q[1] != p[1] else "x")] = (n, q, p)
            for k, v in now.items():
                if k in live:
                    live[k][1] = n
                else:
                    live[k] = [n, n, v[1], v[2]]
            for k in [k for k in live if k not in now]:
                a, b, q, p = live.pop(k)
                if z.show > 0:
                    z.show -= 1
                    print(f"  {a}-{b} ({b - a + 1}) vehicle {k[0]} {k[1]}: MAME {q}, the port {p}")
        print(f"  the vehicles' ticks: the same {same}, not {off}")
        return None
    if z.loss:
        mx = max(t["en"] for t in tr.values())
        M, best = {}, 0
        for n in sorted(tr):
            best = max(best, tr[n]["en"]) if tr[n]["en"] > best or n < 3 else best
            if tr[n]["en"] < best and n in ks:
                M[n] = best - tr[n]["en"]
        P = {n: e for n, e in lg.I.items() if n in ks}
        print(f"  his losses: MAME {len(M)} ticks, {sum(M.values())} points (maximum {mx}); the port {len(P)}, {sum(P.values())}")
        for n in sorted(set(M) | set(P))[:z.show]:
            print(f"  {n}: MAME {M.get(n, 0)}, the port {P.get(n, 0)}{'' if M.get(n, 0) == P.get(n, 0) else '  <--'}")
        return None
    if z.ep:
        return episodes(lg, tr, ks, z.show)
    stat = collections.defaultdict(collections.Counter)
    shown = 0
    cm = cp = 0
    for n in ks:
        pairs, extra = match(objs_m(tr[n]), objs_p(lg, n))
        cm += len(pairs)
        for m, p in pairs:
            s = stat[m[0]]
            s["ticks"] += 1
            if p is None:
                s["missing"] += 1
                w = "missing"
            elif (p[1], p[2]) != (m[1], m[2]):
                s["place"] += 1
                w = "place"
            elif p[3] != m[3]:
                s["action"] += 1
                w = "action"
            elif p[4] != m[4]:
                s["frame"] += 1
                w = "frame"
            elif p[5] != m[5]:
                s["energy"] += 1
                w = "energy"
            else:
                s["same"] += 1
                continue
            if shown < z.show:
                shown += 1
                print(f"  {n} {w}: M ${m[0]:02X} slot {m[8]} {m[1]},{m[2]} act {m[3]} fr {m[4]} en {m[5]} dy {m[6]} | P", p and f"{p[8]} {p[1]},{p[2]} act {p[3]} fr {p[4]} en {p[5]} dead {p[6]}")
        for p in extra:
            stat[p[0]]["extra"] += 1
            if shown < z.show:
                shown += 1
                print(f"  {n} extra: P ${p[0]:02X} {p[8]} {p[1]},{p[2]} act {p[3]} fr {p[4]} en {p[5]} dead {p[6]}")
    for t, s in sorted(stat.items()):
        print(f"  ${t:02X}: {s['ticks']} object-ticks in MAME, same {s['same']}, place {s['place']}, action {s['action']}, frame {s['frame']}, energy {s['energy']},"
              f" missing {s['missing']}, extra {s['extra']}")


if __name__ == "__main__":
    main()
