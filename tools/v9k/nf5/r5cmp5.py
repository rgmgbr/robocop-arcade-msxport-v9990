#!/usr/bin/env python3
"""r5cmp5.py (nf5, 2026-12-19): a run of the port by a MAME run's keys (tools/v9k/nf5/r5p5.tcl, mode "sync", r5_off 1) against that run,
tick by tick: his place and state, the camera, every enemy's type, place, frame and energy. tools/v9k/jy5/r5cmp.py's way.

Usage: r5cmp5.py LOG RUN [--from A] [--to B] [--show N] [--ep] [--loss] [--types 1,2,..] [--expl] [--score] [--sounds]
(none)   by type: the object-ticks in MAME, how many the port has at the same place, frame and energy, the differences
--ep     by enemy: the runs of ticks in which it is missing, extra, or its place, frame, energy or facing differs
--loss   the hits on him by tick (MAME's: his flash's count $FFB25C set, 8 or 2 for a lost window of the clamps, raw.txt; nf1's pilots refill his energy, so its trace does not show them)
--expl   the explosions: the tick and the place of each in both
--score  the points' gains by tick, their number and their sum in both
--sounds the sound commands (MAME's sound.txt, the port's "S" lines), each with how many are within two ticks in both
The port's line of tick n is its state before tick n: MAME's after tick n.
"""
import argparse
import collections
import os
import re
import sys
from pathlib import Path
os.environ.setdefault("JY_RUNS", str(Path.home() / "msxports-work/v9k/nf1_runs/mame"))
sys.path[:0] = [str(Path(__file__).resolve().parent.parent / "jy1"), str(Path(__file__).resolve().parent)]
import jycom  # noqa: E402
from r5log5 import Log  # noqa: E402

jycom.STAGE = 3
TYPES = {1, 2, 3, 4, 9, 0xF, 0x12, 0x13, 0x1D, 0x2B}
OWN = {0x51: 0x0F, 0x52: 0x10, 0x53: 0x0A, 0x63: 0x0A, 0x60: 0x07}                # the port's own numbers for the arcade's commands


def objs_m(m, types):
    """MAME's characters of a tick: (type, x, y, act, frame, energy, dying, face, slot)"""
    return [(o["type"], o["x"], o["y"], int(str(o["act"]), 16), o["frame"], o["energy"], o["dying"], o["face"], s) for s, o in m["objs"].items()
            if o["type"] in types and o["frame"]]


def objs_p(lg, n, types):
    return [(o["type"], o["x"], o["y"], o["act"], o["frame"], o["hp"], o["dead"], o["face"], o["slot"]) for o in lg.O.get(n, [])
            if o["type"] in types]


def match(a, b):
    """pairs of a MAME object and the port's, the nearest pairs of one type first; a killed $01 may still be $01 in one of them"""
    kin = {2: 1}
    c = sorted(((abs(p[1] - m[1]) + abs(p[2] - m[2])) * 2 + (m[0] != p[0]) * 8 + (m[6] != p[6]) * 4 + (m[4] != p[4]) + (m[7] & 1 != p[7] & 1), i, j)
               for i, m in enumerate(a) for j, p in enumerate(b)
               if kin.get(m[0], m[0]) == kin.get(p[0], p[0]))
    got, used = {}, set()
    for _, i, j in c:
        if i not in got and j not in used:
            got[i] = j
            used.add(j)
    return [(m, b[got[i]] if i in got else None) for i, m in enumerate(a)], [p for j, p in enumerate(b) if j not in used]


def episodes(lg, tr, ks, show, types):
    live, out = {}, []
    for n in ks:
        pairs, extra = match(objs_m(tr[n], types), objs_p(lg, n, types))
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


def losses(lg, run, a, b, show):
    M, was = set(), 0
    for ln in (Path(os.environ["JY_RUNS"]) / run / "raw.txt").read_text().splitlines():
        f = ln.split("|")
        if len(f) > 1 and a <= int(f[0].split()[1]) <= b:
            r = bytes.fromhex(f[1].replace("R", "").strip())                     # ($FFB234 on)
            if len(r) > 0x28:
                if r[0x28] == 8 or r[0x28] > was:
                    M.add(int(f[0].split()[1]))
                was = r[0x28]
    P = {n for n in lg.I if a <= n <= b}
    left, lost, near = sorted(P - M), [], 0
    for n in sorted(M - P):
        k = min((x for x in left if abs(x - n) <= 2), key=lambda x: abs(x - n), default=None)
        if k is None:
            lost.append(n)
        else:
            left.remove(k)
            near += 1
    print(f"  hits on him: MAME {len(M)} ticks, the port {len(P)}; on the same tick {len(M & P)}, within two ticks {near} more")
    if lost or left:
        print(f"   MAME only {lost[:show]}; port only {left[:show]}")


def score(lg, run, a, b, show):
    """the points' gains: MAME's after tick n, the port's "Y" lines at the offset that most of them agree on"""
    def gains(v):
        return [(n, q - p) for (_, p), (n, q) in zip(v, v[1:]) if q != p]
    m = []
    for ln in (Path(os.environ["JY_RUNS"]) / run / "trace.txt").read_text().splitlines():
        if ln.startswith("T "):
            m.append((int(ln.split()[1]), int(re.search(r" pt (\w+)", ln).group(1))))
    M, P = [g for g in gains(m) if a <= g[0] <= b], [g for g in gains(lg.Y) if a <= g[0] <= b]
    off, same = max(((o, collections.Counter((n + o, v) for n, v in P) & collections.Counter(M)) for o in (-1, 0, 1, 2)), key=lambda e: sum(e[1].values()))
    print(f"  points: MAME {len(M)} gains, {sum(v for _, v in M)}; the port {len(P)}, {sum(v for _, v in P)}; on the same tick {sum(same.values())} (offset {off})")
    P = collections.Counter((n + off, v) for n, v in P)
    for k, d in (("MAME only", collections.Counter(M) - same), ("port only", P - same)):
        if d:
            print(f"   {k}", *sorted(d)[:show])


def sounds(lg, run, a, b, show):
    M, P = collections.defaultdict(list), collections.defaultdict(list)
    for ln in (Path(os.environ["JY_RUNS"]) / run / "sound.txt").read_text().splitlines():
        f = ln.split()
        if not ln.startswith("#") and a <= int(f[2]) <= b and int(f[3], 16) < 0xC0:      # ($C0 up: the steps of the music's fade)
            M[int(f[3], 16)].append(int(f[2]))
    for t, c in lg.S:
        if a <= t <= b:
            P[OWN.get(c, c)].append(t)
    for c in sorted(set(M) | set(P)):
        left, off, lost = P[c][:], collections.Counter(), []
        for t in M[c]:
            q = min((q for q in left if abs(q - t) <= 2), key=lambda q: abs(q - t + 1), default=None)
            if q is None:
                lost.append(t)
            else:
                left.remove(q)
                off[q - t] += 1
        print(f"  ${c:02X}: MAME {len(M[c])}, the port {len(P[c])}, within two ticks {sum(off.values())} {dict(off)}"
              f"{f'; MAME only {lost[:show]}' if lost else ''}{f'; port only {left[:show]}' if left else ''}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("log")
    ap.add_argument("run")
    ap.add_argument("--from", dest="a", type=int, default=1)
    ap.add_argument("--to", dest="b", type=int, default=10 ** 6)
    ap.add_argument("--show", type=int, default=20)
    ap.add_argument("--types", default="")
    for o in ("ep", "loss", "expl", "score", "sounds"):
        ap.add_argument("--" + o, action="store_true")
    z = ap.parse_args()
    types = {int(t, 16) for t in z.types.split(",") if t} or TYPES
    lg = Log(z.log)
    tr = jycom.Run(z.run).trace
    ks = [n for n in sorted(lg.T) if n in tr and z.a <= n <= z.b]
    him = [n for n in ks if (lg.T[n]["x"], lg.T[n]["y"], lg.T[n]["st"]) != (tr[n]["x"], tr[n]["y"], tr[n]["st"])]
    cam = [n for n in ks if (lg.T[n]["cx"] + 256, lg.T[n]["cy"]) != (tr[n]["cx"], tr[n]["cy"])]
    print(f"{z.run}: ticks {ks[0]}-{ks[-1]}; his place or state differs at {len(him)}, first {him[:8]}; the camera at {len(cam)}, first {cam[:8]}")
    if z.loss:
        return losses(lg, z.run, ks[0], ks[-1], z.show)
    if z.score or z.sounds:
        return (score if z.score else sounds)(lg, z.run, max(1, ks[0]), min(z.b, ks[-1] - 1), z.show)
    if z.expl:
        def starts(d):                                          # (the arcade's shows its second picture first when its place in the table comes after its maker's)
            return {(n, x, y) for n, v in d.items() for (p, x, y) in v if not any((x, y) == w[1:] for w in d.get(n - 1, []))}
        M = {n: [(o["frame"], o["x"], o["y"]) for o in tr[n]["objs"].values() if o["type"] == 0x0E] for n in ks}
        P = {n: [(v[1], v[3], v[4]) for v in lg.X.get(n, [])] for n in ks}
        m, p = starts(M), starts(P)
        print(f"  explosions begun: MAME {len(m)}, the port {len(p)}, the same tick and place {len(m & p)}")
        for e in sorted(m ^ p)[:z.show]:
            print("  ", "MAME only" if e in m else "port only", e)
        return None
    if z.ep:
        return episodes(lg, tr, ks, z.show, types)
    stat = collections.defaultdict(collections.Counter)
    shown = 0
    for n in ks:
        pairs, extra = match(objs_m(tr[n], types), objs_p(lg, n, types))
        for m, p in pairs:
            s = stat[m[0]]
            s["ticks"] += 1
            w = "missing" if p is None else "place" if p[1:3] != m[1:3] else "frame" if p[4] != m[4] else "energy" if p[5] != m[5] else "same"
            s[w] += 1
            if w != "same" and shown < z.show:
                shown += 1
                print(f"  {n} {w}: M ${m[0]:02X} slot {m[8]} {m[1]},{m[2]} act {m[3]} fr {m[4]} en {m[5]} dy {m[6]} | P",
                      p and f"{p[8]} {p[1]},{p[2]} act {p[3]} fr {p[4]} en {p[5]} dead {p[6]}")
        for p in extra:
            stat[p[0]]["extra"] += 1
            if shown < z.show:
                shown += 1
                print(f"  {n} extra: P ${p[0]:02X} {p[8]} {p[1]},{p[2]} act {p[3]} fr {p[4]} en {p[5]} dead {p[6]}")
    tot = collections.Counter()
    for t, s in sorted(stat.items()):
        tot.update(s)
        print(f"  ${t:02X}: {s['ticks']} object-ticks in MAME, same {s['same']}, place {s['place']}, frame {s['frame']}, energy {s['energy']},"
              f" missing {s['missing']}, extra {s['extra']}")
    print(f"  all: {tot['ticks']}, same {tot['same']} ({100 * tot['same'] / max(1, tot['ticks']):.1f} %), missing {tot['missing']}, extra {tot['extra']}")


if __name__ == "__main__":
    main()
