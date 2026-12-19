#!/usr/bin/env python3
"""nf3_lines.py: the sprites of each line and of the picture with round 5's records, the crowd gate off, on every tick of nf1's runs (step
nf3; for the gate's step).

    nf3_lines.py OUT.json [--every N] [--runs a,b,...]

A piece is a sprite on its 16 lines whether they show something or not, the HUD's sprites too (its text: the last dump before the tick). The
flights and the cab are layer A's, the rail layer B's. "Play only": the same without the HUD's bottom group (POWER, ENEMY), which stands on the
lines of everybody's feet. The stretches are nf1's (arcade.md): A the street, B flights 1 and 2 and the floor at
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
BOTTOM = 190                                           # the HUD's bottom group: the sprites of the HUD from this window line on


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
    """Ten situations, not ten ticks of one: none within 60 ticks of another of its run, nor with the same types at the same place (24 pixels) as one of
    another run (the runs meet the same records at the same triggers)."""
    out = []
    for r in sorted(rows, key=lambda r: (-r["n"], r["run"], r["tick"])):
        same = lambda q: (r["run"] == q["run"] and abs(r["tick"] - q["tick"]) <= 60                                     # noqa: E731
                          or all(abs(u - v) <= 24 for u, v in zip(r["camera"], q["camera"])) and {k for k in r["who"] if k[:3] != "HUD"} == {k for k in q["who"] if k[:3] != "HUD"})
        if not any(same(q) for q in out):
            out.append(r)
        if len(out) == 10:
            break
    return out


def told(r):
    """A moment in a line: how many, the run and its tick, the camera, the line, who."""
    who = ", ".join(f"{k} {v}" for k, v in sorted(r["who"].items(), key=lambda q: -q[1]))
    return f"{r['n']:3d}  {r['run'] + ' ' + str(r['tick']):10s} camera {r['camera'][0]},{r['camera'][1]}" + (f"  line {r['line']} ({r['lines']} over 16)" if "line" in r else "") + f": {who}"


def main(argv):
    out = argv[1]
    every = int(argv[argv.index("--every") + 1]) if "--every" in argv else 1
    runs = argv[argv.index("--runs") + 1].split(",") if "--runs" in argv else C.runs(C.ALL + C.LATER)
    d = P.Data()
    line, play, pic = (collections.defaultdict(collections.Counter) for _ in range(3))    # stretch: the most on a line (play only; in the picture) -> ticks
    hist = collections.defaultdict(collections.Counter)                                  # stretch: who stands on the fullest line over 16
    over, many, oplay, rows = [], [], [], {}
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
            bottom = np.zeros(P.H, np.int64)
            hud, pcs = d.hud(st), d.sprites(st)
            for x, y, q in hud:
                n[y:y + 16] += 1
                who["HUD"][y:y + 16] += 1
                if y >= BOTTOM:
                    bottom[y:y + 16] += 1
            for sx, sy, place, bank, green, i, behind in pcs:
                a, b = max(0, sy), min(P.H, sy + 16)
                n[a:b] += 1
                who[(i, st["owners"][i])][a:b] += 1
            k, total = int(n.max()), len(hud) + len(pcs)
            kp = int((n - bottom).max())
            line[s][k] += 1
            play[s][kp] += 1
            pic[s][total] += 1
            rows.setdefault(name, []).append([t, k, int((n > LINE).sum()), total, kp])
            lines_over[s] += n > LINE
            name_of = lambda q: "HUD" if q == "HUD" else PR.name_of(q[1], tr)                                 # noqa: E731
            for on, q, l in ((k, n, over), (kp, n - bottom, oplay)):
                if on <= LINE:
                    continue
                y = int(q.argmax())
                names = collections.Counter()
                for o, v in who.items():
                    names[name_of(o)] += int(v[y]) - (int(bottom[y]) if o == "HUD" and l is oplay else 0)
                names = {a: b for a, b in names.items() if b}
                if l is over:
                    hist[s][tuple(sorted(names.items()))] += 1
                l.append({"n": on, "run": name, "tick": t, "stretch": s, "camera": st["cam"], "line": y, "lines": int((q > LINE).sum()), "who": names})
            if total > 60:
                names = collections.Counter("HUD" for _ in hud)
                for q in pcs:
                    names[PR.name_of(st["owners"][q[5]], tr)] += 1
                many.append({"n": total, "run": name, "tick": t, "stretch": s, "camera": st["cam"], "who": dict(names)})
        print(name, flush=True)
    worst, fullest, wplay = ({s: ten([r for r in l if r["stretch"] == s]) for s in sorted(line)} for l in (over, many, oplay))
    print("ticks by the most sprites on a line (over 16), and of the picture (over 125):")
    tab = {}
    for s in sorted(line):
        c, q, f = line[s], pic[s], play[s]
        tot = sum(c.values())
        o, p = sum(v for k, v in c.items() if k > LINE), sum(v for k, v in q.items() if k > PICTURE)
        of = sum(v for k, v in f.items() if k > LINE)
        ys = np.nonzero(lines_over[s])[0]
        tab[s] = {"ticks": tot, "over_16": o, "over_16_pct": round(100 * o / tot, 2), "most_on_a_line": max(c), "over_125": p, "most_in_the_picture": max(q),
                  "play_over_16": of, "play_over_16_pct": round(100 * of / tot, 2), "play_most": max(f), "lines": [int(ys.min()), int(ys.max())] if len(ys) else None}
        print(f"  {s} {tot:6d} ticks; over 16: {o:5d} ({100 * o / tot:5.2f} %), the most {max(c):2d}, lines {tab[s]['lines']}; play only: {of:5d} ({100 * of / tot:5.2f} %), the most {max(f):2d}; "
              f"over 125: {p}, the most {max(q)}")
        for q, v in hist[s].most_common(4):
            print("      ", v, ", ".join(f"{k} {n}" for k, n in q))
    al = sum(t["ticks"] for t in tab.values())
    total = lambda k: sum(t[k] for t in tab.values())                                                            # noqa: E731
    print(f"  all {al} ticks; over 16: {total('over_16')} ({100 * total('over_16') / al:.2f} %); play only: {total('play_over_16')} ({100 * total('play_over_16') / al:.2f} %); over 125: {total('over_125')}")
    for nm, l in (("the worst ten moments of a line", worst), ("the worst ten of a line, play only", wplay), ("the ten fullest pictures", fullest)):
        for s in sorted(line):
            print(f"{nm}, stretch {s}:")
            for r in l[s]:
                print("  ", told(r))
    Path(out).write_text(json.dumps({"stretches": tab, "line": {s: dict(c) for s, c in line.items()}, "play": {s: dict(c) for s, c in play.items()},
                                     "picture": {s: dict(c) for s, c in pic.items()}, "worst": worst, "worst_play": wplay, "fullest": fullest,
                                     "rows": rows, "who": {s: [[list(k), v] for k, v in c.most_common(40)] for s, c in hist.items()}}, indent=0))


if __name__ == "__main__":
    main(sys.argv)
