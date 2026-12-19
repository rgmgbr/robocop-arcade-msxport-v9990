#!/usr/bin/env python3
"""r5pics.py (jy5, 2026-12-18): map 4's crowd gate in the game: a run's pictures over 16 sprites a line and who loses there, the holds.

Usage: r5pics.py [--rows N] [--holds N] LOG...     (tools/v9k/jy5/r4pics.tcl's lines in r4crowd.tcl's log)
A picture's sprite table is front to back: on a line past 16 the V9990 leaves out the 17th and the next ones. Each entry is given to
the enemy whose place (the log's "O" lines of the tick) it lies at, else to RoboCop, else "other" (machines, shots, bullets, solids).
"""
import argparse
import collections
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r5log

STR = (("A", 0), ("B", 608), ("C", 864), ("D", 1152), ("E", 1280), ("F", 1400), ("G", 1792))
H = 212


def stretch(cx):
    return [s for s, a in STR if cx >= a][-1]


def entries(h):
    b = bytes.fromhex(h)
    out = []
    for i in range(0, len(b), 4):
        y, p, x, f = b[i:i + 4]
        x |= (f & 3) << 8
        out.append(((y + 1) & 255, x - 1024 if x >= 512 else x, p, f))
    return out


def owner(e, objs, cx, cy, rob):
    y, x, p, f = e
    best = (99, "other")
    for o in objs:
        dx, dy = x + 8 - (o["x"] - cx), y + 8 - (o["y"] - cy - 36)
        if abs(dx) <= 30 and -100 <= dy <= 14:
            k = abs(dx) + (0 if -70 <= dy else 20)
            if k < best[0]:
                best = (k, f"${o['type']:02X}{'d' if o['dead'] else ''}@{o['slot']}")
    dx, dy = x + 8 - (rob[0] - cx), y + 8 - (rob[1] - cy - 36)
    if abs(dx) <= 30 and -70 <= dy <= 12 and abs(dx) < best[0]:
        best = (abs(dx), "robo")
    return best[1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("logs", nargs="+")
    ap.add_argument("--rows", type=int, default=0)
    ap.add_argument("--holds", type=int, default=0)
    a = ap.parse_args()
    for path in a.logs:
        lg = r5log.Log(path)
        for t in lg.T.values():                                 # (the log's camx is the port's: the view's left edge less 256)
            t["cx"] += 256
        pics, over, wait, came, us = 0, [], {}, {}, []
        hist = collections.Counter()
        by = collections.defaultdict(collections.Counter)
        last = None
        for ln in lg.path.read_text().splitlines():
            f = ln.split()
            if not f:
                continue
            if f[0] == "J":
                pics += 1
                last = [int(v) for v in f[1:]]
                cx = lg.T.get(last[0], {}).get("cx", 0)
                by[stretch(cx)]["pics"] += 1
                hist[last[1]] += 1
                if last[1] > 16:
                    by[stretch(cx)]["over"] += 1
            elif f[0] == "JW":
                over.append((last, f[2]))
            elif f[0] == "W":
                wait[int(f[3])] = [int(v) for v in f[1:]]
            elif f[0] == "w":
                came[int(f[3])] = [int(v) for v in f[1:]]
            elif f[0] == "WC":
                us.append((int(f[2]), int(f[3])))
        lost = collections.defaultdict(collections.Counter)
        rows = []
        for (n, m, l, o, ns), h in over:
            t = lg.T.get(n)
            if not t:
                continue
            es = entries(h)
            cnt = [0] * H
            who = collections.Counter()
            for e in es:
                for y in range(max(0, e[0]), min(H, e[0] + 16)):
                    if -16 < e[1] < 256:
                        cnt[y] += 1
                        if cnt[y] > 16:
                            who[owner(e, lg.O.get(n, []), t["cx"], t["cy"], (t["x"], t["y"]))] += 1
            s = stretch(t["cx"])
            for k in {("crowd" if w[0] == "$" else w) for w in who}:
                lost[k][s] += 1
            line = collections.Counter(owner(e, lg.O.get(n, []), t["cx"], t["cy"], (t["x"], t["y"])) for e in es if e[0] <= l < e[0] + 16 and -16 < e[1] < 256)
            rows.append((n, s, m, l, max(cnt), dict(who), dict(line)))
        w = {r: v[3] for r, v in came.items() if v[2] >= 0 and v[3] > 0}
        ts = sorted((v["t"], n, v["cx"]) for n, v in lg.T.items())      # ticks a second: the lowest over 60 ticks, by stretch
        slow = {}
        for i in range(60, len(ts)):
            if ts[i][1] - ts[i - 60][1] == 60:
                k, v = stretch(ts[i][2]), 60 / (ts[i][0] - ts[i - 60][0])
                slow[k] = min(slow.get(k, 99), v)
        st = " ".join(f"{s} {by[s]['over']}/{by[s]['pics']}" for s in "ABCDEFG" if by[s]["pics"])
        left = sorted(set(wait) - set(came))
        print(f"{lg.path.parent.name}: {len(lg.T)} ticks, {pics} pictures, over 16 in {len(over)} (the most {max(hist) if hist else 0}; {st}); "
              f"{len(w)} held, {sum(w.values())} refusals, the longest {max(w.values(), default=0)}; still waiting {left}; "
              + (f"a decision {sum(u[0] for u in us) / len(us):.0f} us, at most {max(u[1] for u in us)}" if us else ""))
        print("    ticks a second, the lowest over 60 ticks: " + " ".join(f"{k} {v:.1f}" for k, v in sorted(slow.items())))
        print("    who loses lines, pictures: " + ("; ".join(f"{k} " + " ".join(f"{s} {v[s]}" for s in sorted(v)) for k, v in sorted(lost.items(), key=lambda q: -sum(q[1].values()))) or "nobody"))
        for r, v in sorted(came.items(), key=lambda q: -q[1][3])[:a.holds]:
            n, q, rec, d, x = v
            b = wait.get(r)
            t = lg.T.get(n, {})
            print(f"    record {r} q{q}: {d} refusals, in at tick {n}" + (f" at x {x} (sx {x - t.get('cx', 0)})" if x != 65535 else " as recorded")
                  + (f"; {b[3]} on world line {b[4]} at tick {b[0]}" if b else ""))
        for n, s, m, l, c, who, line in rows[:a.rows]:
            print(f"    tick {n} {s} line {l}: {m} (table {c}): {line} | lose {who}")


if __name__ == "__main__":
    main()
