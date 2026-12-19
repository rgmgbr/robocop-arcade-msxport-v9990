#!/usr/bin/env python3
"""nf3_lines.py: the sprites of each line and of the picture with round 5's records, the crowd gate off, on every tick of nf1's runs (step
nf3; for the gate's step).

    nf3_lines.py OUT.json [--every N] [--runs a,b,...]

A piece is a sprite on its 16 lines whether they show something or not, the HUD's sprites too (its text: the last dump before the tick). The
flights and the cab are layer A's, the rail layer B's. The stretches are nf1's (arcade.md): A the street, B flights 1 and 2 and the floor at
y 880, C the left side's floors, D the right side's, E flight 6 and the top floor, F the roof, G the crane (camera x 1536)."""
import collections
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nf3com as C  # noqa: E402
import nf3_proof as PR  # noqa: E402
import nf3_state as ST  # noqa: E402
import v9pic5 as P  # noqa: E402

LINE, PICTURE = 16, 125


def stretch(tr):
    """nf1's letter for a tick (its tools/v9k/nf1/nfcom.py's rule)."""
    cx, cy, x, y = tr["cx"], tr["cy"], tr["x"], tr["y"]
    if cx >= 1536:
        return "G"
    if cy < 512:
        return "E" if x < 1296 else "F"
    if cy > 512:
        return "A" if cy >= 752 else "B"
    return "D" if x >= (544 if y > 700 else 784) else "C"


def ten(rows):
    """Ten moments, not ten ticks of one: none within 60 ticks of another of its run."""
    out = []
    for r in sorted(rows, key=lambda r: (-r["n"], r["run"], r["tick"])):
        if all(r["run"] != q["run"] or abs(r["tick"] - q["tick"]) > 60 for q in out):
            out.append(r)
        if len(out) == 10:
            break
    return out


def main(argv):
    out = argv[1]
    every = int(argv[argv.index("--every") + 1]) if "--every" in argv else 1
    runs = argv[argv.index("--runs") + 1].split(",") if "--runs" in argv else C.runs()
    d = P.Data()
    line, pic = (collections.defaultdict(collections.Counter) for _ in range(2))          # stretch: the most on a line (in the picture) -> ticks
    hist = collections.defaultdict(collections.Counter)                                  # stretch: who stands on the fullest line over 16
    over, many, rows = [], [], {}
    lines_over = collections.defaultdict(lambda: np.zeros(P.H, np.int64))
    for name in runs:
        m = ST.Moments(name)
        text = None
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
            s = stretch(tr)
            n, who = np.zeros(P.H, np.int64), collections.defaultdict(lambda: np.zeros(P.H, np.int64))
            hud, pcs = d.hud(st), d.sprites(st)
            for x, y, q in hud:
                n[y:y + 16] += 1
                who["HUD"][y:y + 16] += 1
            for sx, sy, place, bank, green, i, behind in pcs:
                a, b = max(0, sy), min(P.H, sy + 16)
                n[a:b] += 1
                who[(i, st["owners"][i])][a:b] += 1
            k, total = int(n.max()), len(hud) + len(pcs)
            line[s][k] += 1
            pic[s][total] += 1
            rows.setdefault(name, []).append([t, k, int((n > LINE).sum()), total])
            lines_over[s] += n > LINE
            name_of = lambda q: "HUD" if q == "HUD" else PR.name_of(q[1], tr)                                 # noqa: E731
            if k > LINE:
                y = int(n.argmax())
                names = collections.Counter()
                for q, v in who.items():
                    names[name_of(q)] += int(v[y])
                names = {a: b for a, b in names.items() if b}
                hist[s][tuple(sorted(names.items()))] += 1
                over.append({"n": k, "run": name, "tick": t, "stretch": s, "camera": st["cam"], "line": y, "lines": int((n > LINE).sum()), "who": names})
            if total > 80:
                names = collections.Counter("HUD" for _ in hud)
                for q in pcs:
                    names[PR.name_of(st["owners"][q[5]], tr)] += 1
                many.append({"n": total, "run": name, "tick": t, "stretch": s, "camera": st["cam"], "who": dict(names)})
        print(name, flush=True)
    worst, fullest = ten(over), ten(many)
    print("ticks by the most sprites on a line (over 16), and of the picture (over 125):")
    tab = {}
    for s in sorted(line):
        c, q = line[s], pic[s]
        tot = sum(c.values())
        o, p = sum(v for k, v in c.items() if k > LINE), sum(v for k, v in q.items() if k > PICTURE)
        ys = np.nonzero(lines_over[s])[0]
        tab[s] = {"ticks": tot, "over_16": o, "over_16_pct": round(100 * o / tot, 2), "most_on_a_line": max(c), "over_125": p, "most_in_the_picture": max(q),
                  "lines": [int(ys.min()), int(ys.max())] if len(ys) else None}
        print(f"  {s} {tot:6d} ticks; over 16: {o:5d} ({100 * o / tot:5.2f} %), the most {max(c):2d}, lines {tab[s]['lines']}; over 125: {p}, the most {max(q)}")
        for q, v in hist[s].most_common(4):
            print("      ", v, ", ".join(f"{k} {n}" for k, n in q))
    al = sum(t["ticks"] for t in tab.values())
    print(f"  all {al} ticks; over 16: {sum(t['over_16'] for t in tab.values())} ({100 * sum(t['over_16'] for t in tab.values()) / al:.2f} %); over 125: {sum(t['over_125'] for t in tab.values())}")
    for nm, l in (("the worst ten moments of a line", worst), ("the ten fullest pictures", fullest)):
        print(nm)
        for r in l:
            print("  ", r)
    Path(out).write_text(json.dumps({"stretches": tab, "line": {s: dict(c) for s, c in line.items()}, "picture": {s: dict(c) for s, c in pic.items()}, "worst": worst, "fullest": fullest,
                                     "rows": rows, "who": {s: [[list(k), v] for k, v in c.most_common(40)] for s, c in hist.items()}}, indent=0))


if __name__ == "__main__":
    main(sys.argv)
