#!/usr/bin/env python3
"""jy3_lines.py: the sprites on each line with map 4's records, the crowd gate off, on every tick of the seven runs; and the
pixels of the play that stand in a band's colour (step jy3).

    jy3_lines.py OUT.json [--every N] [--runs a,b,...] [--layers bodies|o5|o7]

A piece is a sprite on its 16 lines whether they show something or not, the HUD's sprites too (its text: the last dump before the
tick). --layers: what the arena's layers take: the vehicles' bodies (default), o5 the moving arm and claws too, o7 every part."""
import collections
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jy3com as C  # noqa: E402
import jy3_hud as HD  # noqa: E402
import jy3_proof as PR  # noqa: E402
import jy3_state as ST  # noqa: E402
import v9pic4 as P  # noqa: E402


def arena_objs(st, o, tr, layers, moved):
    """The state's objects as sprites once the arena's layers have taken theirs: a body's riders stay sprites."""
    out, own = [], []
    for q, w in zip(st["objs"], st["owners"]):
        n = q[0]
        if isinstance(n, int):
            if o["M4_VEH"] <= n < o["M4_VEH"] + 4:
                q = [o["M4_RIDER"] + (n - o["M4_VEH"]) // 2, *q[1:]]
            elif o["M4_ARM"] <= n < o["M4_ARM"] + 2 or o["M4_CLAW"] <= n < o["M4_CLAW"] + 4:
                side = n - o["M4_ARM"] if n < o["M4_ARM"] + 2 else (n - o["M4_CLAW"]) // 2
                if layers == "o7" or layers == "o5" and side == moved:
                    continue
        out.append(q)
        own.append(w)
    return dict(st, objs=out, owners=own)


def main(argv):
    out = argv[1]
    every = int(argv[argv.index("--every") + 1]) if "--every" in argv else 1
    runs = argv[argv.index("--runs") + 1].split(",") if "--runs" in argv else C.RUNS
    layers = argv[argv.index("--layers") + 1] if "--layers" in argv else "bodies"
    d = P.Data()
    o = d.o
    stat = collections.defaultdict(collections.Counter)                    # stretch: the most on a line -> ticks
    worst, bands = [], collections.defaultdict(lambda: [0, 0, []])
    hist = collections.defaultdict(collections.Counter)                    # stretch: who is on the lines over 16
    rows = {}
    for name in runs:
        m = ST.Moments(name)
        text, moved, last = None, None, {}
        for t in sorted(m.run.ticks):
            if t not in m.run.trace or t not in m.run.own:
                continue
            w = m.run.text(t)
            text = w if w is not None else text
            if t % every:
                continue
            st = m.state(t)
            if text is not None:
                st["text"] = [[i // 32, i % 32, int(v)] for i, v in enumerate(text[:1024]) if v & 0xFFF or v >> 12]
            tr = m.run.trace[t]
            s = HD.stretch(st["cam"][0])
            if s == "G":
                for q in tr["objs"].values():
                    if q["type"] == 0x22:
                        f = 1 if q["face"] else 0
                        if last.get(f, q["x"]) != q["x"]:
                            moved = f
                        last[f] = q["x"]
                st = arena_objs(st, o, tr, layers, moved)
            p = d.sprites(st)
            n, who = np.zeros((P.H,), np.int64), collections.defaultdict(lambda: np.zeros(P.H, np.int64))
            for x, y, q in d.hud(st):
                n[y:y + 16] += 1
                who["HUD"][y:y + 16] += 1
            near = False
            for sx, sy, place, bank, green, i, behind in p:
                a, b = max(0, sy), min(P.H, sy + 16)
                n[a:b] += 1
                who[(i, st["owners"][i])][a:b] += 1
                near |= a < 46 or b > 184
            k = int(n.max())
            stat[s][k] += 1
            rows.setdefault(name, []).append([t, k, int((n > 16).sum())])
            if k > 16:
                y = int(n.argmax())
                names = collections.Counter()
                for q, v in who.items():
                    if v[y]:
                        names["HUD" if q == "HUD" else PR.name_of(q[1], tr)] += int(v[y])
                hist[s][tuple(sorted(names.items()))] += 1
                worst.append([k, name, t, s, st["cam"], y, dict(names)])
            if near:
                q = d.draw(st)
                changed = (q.banks != q.play).any(-1)
                cars = [i + 1 for i, v in enumerate(st["objs"]) if v[0] in range(d.e["V9_CAR_BASE"], d.e["V9_CAR_BASE"] + 4)]
                band = changed[np.arange(P.H)[:, None], q.ent] & (q.ent > 0) & (q.who != P.HUD) & ~((q.ent >> 4 == 1) & np.isin(q.who, cars))
                for part, ys in (("top", slice(0, 60)), ("middle", slice(60, 184)), ("bottom", slice(184, 212))):
                    for v, c in collections.Counter(q.who[ys][band[ys]].tolist()).items():
                        z = bands[(part, PR.name_of(st["owners"][v - 1], tr) if v > 0 else "scenery")]
                        z[0] += 1
                        z[1] += c
                        z[2].append((c, name, t))
        print(name, flush=True)
    print("ticks by the most sprites on a line:")
    for s in sorted(stat):
        c = stat[s]
        tot, over = sum(c.values()), sum(v for k, v in c.items() if k > 16)
        print(f"  {s} {tot:6d} ticks, over 16: {over:5d} ({100 * over / tot:.2f} %), the most {max(c)}; ", {k: c[k] for k in sorted(c) if k > 14})
        for q, v in hist[s].most_common(5):
            print("      ", v, ", ".join(f"{k} {n}" for k, n in q))
    worst.sort(key=lambda r: (-r[0], r[1], r[2]))
    seen, ten = [], []
    for r in worst:                                                      # ten moments, not ten ticks of one
        if all(r[1] != q[1] or abs(r[2] - q[2]) > 60 for q in seen):
            seen.append(r)
            ten.append(r)
        if len(ten) == 10:
            break
    for r in ten:
        print("  ", r)
    print("pixels of the play in a band's colour: where, whose, ticks, pixels, the most:")
    for k, (n, px, ex) in sorted(bands.items(), key=lambda q: -q[1][1]):
        print("  ", *k, n, px, sorted(ex, reverse=True)[:4])
    Path(out).write_text(json.dumps({"layers": layers, "stat": {s: dict(c) for s, c in stat.items()}, "worst": ten, "rows": rows,
                                     "who": {s: [[list(k), v] for k, v in c.most_common()] for s, c in hist.items()},
                                     "bands": {" ".join(k): [n, px, sorted(ex, reverse=True)[:20]] for k, (n, px, ex) in bands.items()}}, indent=0))


if __name__ == "__main__":
    main(sys.argv)
