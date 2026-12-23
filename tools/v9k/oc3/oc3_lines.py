#!/usr/bin/env python3
"""oc3_lines.py: the sprites of each line and of the picture with round 8's records, the crowd gate off, on every tick of oc1's runs (step
oc3; for the crowd's step; round 7's om3_lines.py for round 8).

    oc3_lines.py OUT.json [--every N] [--runs a,b,...] [--jobs N]

A piece is a sprite on its 16 lines whether they show something or not, the HUD's sprites too (its text: the last dump before the tick). The
beams, the spikes and the big robots are layer A's: in no count. "Play only": the same without the HUD's bottom group (POWER, ENEMY), which on
every floor stands on the lines of everybody's feet. The stretches are oc1's (arcade.md): the floors by his height, P the boss point before the
robots are made, R the fight, G after it."""
import collections
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import oc3com as C  # noqa: E402
import oc3_proof as PR  # noqa: E402
import oc3_state as ST  # noqa: E402
import v9pic8 as P  # noqa: E402

LINE, PICTURE = 16, 125
BOTTOM = 190                                           # the HUD's bottom group: the sprites of the HUD from this window line on
STRETCH = PR.STRETCH


def worst(rows, most):
    """Situations, not ticks of one: none within 60 ticks of another of its run, nor with the same types at the same place (24 pixels) as one of another
    run (the runs meet the same records at the same triggers)."""
    out = []
    for r in sorted(rows, key=lambda r: (-r["n"], r["run"], r["tick"])):
        same = lambda q: (r["run"] == q["run"] and abs(r["tick"] - q["tick"]) <= 60                                     # noqa: E731
                          or all(abs(u - v) <= 24 for u, v in zip(r["camera"], q["camera"])) and {k for k in r["who"] if k[:3] != "HUD"} == {k for k in q["who"] if k[:3] != "HUD"})
        if not any(same(q) for q in out):
            out.append(r)
        if len(out) == most:
            break
    return out


def told(r):
    """A moment in a line: how many, the run and its tick, the camera, the line, who."""
    who = ", ".join(f"{k} {v}" for k, v in sorted(r["who"].items(), key=lambda q: -q[1]))
    return f"{r['n']:3d}  {r['run'] + ' ' + str(r['tick']):10s} {r['stretch']:2s} camera {r['camera'][0]},{r['camera'][1]}" + (f"  line {r['line']} ({r['lines']} over 16)" if "line" in r else "") + f": {who}"


def one(job):
    """A run's part."""
    name, every = job
    d = P.Data()
    ST.from_data(d)
    m, text, rows, over, many, oplay = ST.Moments(name), None, [], [], [], []
    lines_over, hist = collections.defaultdict(lambda: np.zeros(P.H, np.int64)), collections.Counter()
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
        s = C.stretch(tr)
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
        rows.append([t, k, int((n > LINE).sum()), total, kp, s])
        lines_over[s] += n > LINE
        name_of = lambda q: "HUD" if q == "HUD" else PR.name_of(q[1], tr)                                     # noqa: E731
        for on, q, l in ((k, n, over), (kp, n - bottom, oplay)):
            if on <= LINE:
                continue
            y = int(q.argmax())
            names = collections.Counter()
            for o, v in who.items():
                names[name_of(o)] += int(v[y]) - (int(bottom[y]) if o == "HUD" and l is oplay else 0)
            names = {a: b for a, b in names.items() if b}
            if l is over:
                hist[(s, tuple(sorted(names.items())))] += 1
            l.append({"n": on, "run": name, "tick": t, "stretch": s, "camera": st["cam"], "line": y, "lines": int((q > LINE).sum()), "who": names})
        if total > 60:
            names = collections.Counter("HUD" for _ in hud)
            for q in pcs:
                names[PR.name_of(st["owners"][q[5]], tr)] += 1
            many.append({"n": total, "run": name, "tick": t, "stretch": s, "camera": st["cam"], "who": dict(names)})
    return name, rows, over, many, oplay, dict(lines_over), hist


def main(argv):
    out = argv[1]
    every = int(argv[argv.index("--every") + 1]) if "--every" in argv else 1
    runs = argv[argv.index("--runs") + 1].split(",") if "--runs" in argv else C.runs(C.EVERY)
    jobs = int(argv[argv.index("--jobs") + 1]) if "--jobs" in argv else 3
    rows, over, many, oplay, lines_over, hist = {}, [], [], [], collections.defaultdict(lambda: np.zeros(P.H, np.int64)), collections.Counter()
    from multiprocessing import Pool
    with Pool(min(jobs, len(runs))) as pool:
        for name, r1, o1, m1, p1, l1, h1 in pool.imap(one, [(n, every) for n in runs], chunksize=1):
            rows[name] = r1
            over, many, oplay = over + o1, many + m1, oplay + p1
            for s, v in l1.items():
                lines_over[s] += v
            hist.update(h1)
    all_rows = [r for rs in rows.values() for r in rs]
    here = [s for s in STRETCH if any(r[5] == s for r in all_rows)]
    print("ticks by the most sprites on a line (over 16), and of the picture (over 125):")
    tab = {}
    for s in here + ["all"]:
        q = [r for r in all_rows if s in ("all", r[5])]
        tot, o, f, p = len(q), sum(r[1] > LINE for r in q), sum(r[4] > LINE for r in q), sum(r[3] > PICTURE for r in q)
        ys = np.nonzero(sum(lines_over.values()) if s == "all" else lines_over[s])[0]
        tab[s] = {"ticks": tot, "over_16": o, "over_16_pct": round(100 * o / tot, 2), "most_on_a_line": max(r[1] for r in q), "over_125": p, "most_in_the_picture": max(r[3] for r in q),
                  "play_over_16": f, "play_over_16_pct": round(100 * f / tot, 2), "play_most": max(r[4] for r in q), "lines": [int(ys.min()), int(ys.max())] if len(ys) else None}
        v = tab[s]
        print(f"  {s:3s} {tot:6d} ticks; over 16: {o:5d} ({v['over_16_pct']:5.2f} %), the most {v['most_on_a_line']:2d}, lines {v['lines']}; play only: {f:5d} ({v['play_over_16_pct']:5.2f} %), "
              f"the most {v['play_most']:2d}; over 125: {p}, the most {v['most_in_the_picture']}")
        for (_, k), n in collections.Counter({k: n for k, n in hist.items() if k[0] == s}).most_common(4):
            print("      ", n, ", ".join(f"{a} {b}" for a, b in k))
    res = {}
    for nm, key, l, most in (("the worst twenty moments of a line", "worst", over, 20), ("the worst twenty of a line, play only", "worst_play", oplay, 20),
                             ("the twenty fullest pictures", "fullest", many, 20)):
        res[key] = {"all": worst(l, most)}
        print(f"{nm}, all floors:")
        for r in res[key]["all"]:
            print("  ", told(r))
    for nm, key, l in (("the worst ten moments of a line", "worst", over), ("the ten fullest pictures", "fullest", many)):
        for s in here:
            res[key][s] = worst([r for r in l if r["stretch"] == s], 10)
            if res[key][s]:
                print(f"{nm}, {s}:")
            for r in res[key][s]:
                print("  ", told(r))
    Path(out).write_text(json.dumps({"stretches": tab, "rows": rows, "who": [[s, list(k), n] for (s, k), n in hist.most_common(400)], **res}, indent=0))


if __name__ == "__main__":
    main(sys.argv)
