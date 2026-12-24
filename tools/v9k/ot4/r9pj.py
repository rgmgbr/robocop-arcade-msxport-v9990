#!/usr/bin/env python3
"""r9pj.py PREFIX RUN... (ot4, 2026-12-23): every enemy shot, shell, lob, flame and bomb of round 9 beside a MAME run's of step ot1, played by its keys (tools/v9k/ot4/r9cmp.py), as flights:
the tick and place in which each begins and ends. What it prints: how many begin alike, how many of those end alike, and each that does not.
--to N         as far as tick N (the boss point)
--show N       so many lines a run (12)
--jobs N       runs side by side (3 at most)"""
import re
import subprocess
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent)]
import r9cmp  # noqa: E402

NAME = {1: "a thug's shot", 2: "a burst's shot", 4: "a robot's bomb", 5: "a shell", 6: "a flame", 7: "a lob", 0x1E: "a grenade"}


def flights(rows):
    """[(first tick, last tick, type, first place, last place)] of {tick: {key: (type, x, y)}}: a key is one flight as long as it is there every tick and does not leap (the port's
    places are taken again in the tick after)"""
    out, live = [], {}
    for n in sorted(rows):
        now = rows[n]
        for k in [k for k in live if k not in now or now[k][0] != live[k][2]]:
            out.append(live.pop(k))
        for k, (t, x, y) in now.items():
            if k in live and live[k][1] == n - 1 and abs(live[k][4][0] - x) < 25 and abs(live[k][4][1] - y) < 25:
                live[k] = (live[k][0], n, t, live[k][3], (x, y))
            else:
                if k in live:
                    out.append(live.pop(k))
                live[k] = (n, n, t, (x, y), (x, y))
    return sorted(out + list(live.values()))


def main():
    a = sys.argv[1:]
    runs = [v for v in a[1:] if v[:2] == "n9"]
    opt = lambda k, d: int(a[a.index(k) + 1]) if k in a else d
    show, to, jobs = opt("--show", 12), opt("--to", 0), min(3, opt("--jobs", 1))
    if len(runs) > 1:
        live = []
        for r in runs + [None] * jobs:
            while live and (r is None or len(live) >= jobs):
                print(live.pop(0).communicate()[0], end="", flush=True)
            if r:
                rest = [v for i, v in enumerate(a[1:], 1) if v[:2] != "n9" and v != "--jobs" and a[i - 1] != "--jobs"]
                live.append(subprocess.Popen([sys.executable, "-I", __file__, a[0], r, *rest], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True))
        return 0
    run = runs[0]
    his, his_n = {}, {}
    for ln in (r9cmp.occom.J.RUNS / run / "trace.txt").open():
        if not ln.startswith("T "):
            continue
        n, row = int(ln.split()[1]), {}
        for q in next((s.strip() for s in ln.split("|") if s.strip()[:2] in ("P ", "P")), "P")[1:].split(";"):
            f = q.split()
            if f and int(f[1], 16) in NAME:                                 # (with its spark or its burst: it holds its place in either)
                row[int(f[0]), f[-2], f[-1]] = int(f[1], 16), int(f[3]), int(f[4])
        for q in next((s.strip() for s in ln.split("|") if s.strip()[:2] in ("O ", "O")), "O")[1:].split(";"):
            f = q.split()
            if len(f) > 11 and f[1] == "1e" and f[11] == "0":               # (a thrower's grenade is an object there; burst, it stays two ticks more, not drawn)
                row["o" + f[0]] = 0x1E, int(f[3]), int(f[4])
        his[n], his_n[n] = row, re.search(r" np (\d+) ", ln)[1]
    ours, tag = {}, {}

    def look(m, n):
        g, row = m.b.g, {}
        at = [(g["eb_tab"] + 16 * i, 0) for i in range(g["EB_N"])] + [(g[f"DBM_S{i}"], 1) for i in range(g["DBM_N6"])]
        for j, (p, bomb) in enumerate(at):
            t = m.peek(p)
            if not t or bomb and t != g["DBM_T"]:
                continue
            row[j] = 4 if bomb else 0x1E if t >= 64 else t, m.peek(p + 3, 2), m.peek(p + 6, 2) + 7 * (t >= 64 and not bomb)     # (the port's grenade by its middle)
        ours[n] = row
    lg = r9cmp.play(a[0], run, None, force="--force" in a, poke=look, until=to or None)
    last = lg.n
    H = [f for f in flights({n: r for n, r in his.items() if n <= last}) if f[0] > 1]
    P = [f for f in flights(ours) if f[0] > 1]
    left = list(P)
    same, ends, out = 0, 0, []
    for f in H:
        k = next((p for p in left if p[0] == f[0] and p[2] == f[2] and p[3] == f[3]), None)
        if k is None:
            out.append((f[0], f"  {f[0]:5d}-{f[1]:<5d} {NAME[f[2]]} from {f[3]} to {f[4]}: in MAME alone ({his_n[f[0]]} in its table)"))
            continue
        left.remove(k)
        same += 1
        if k[1:] == f[1:]:
            ends += 1
        elif not (f[1] == last or k[1] == last):
            out.append((f[0], f"  {f[0]:5d}-{f[1]:<5d} {NAME[f[2]]} from {f[3]} to {f[4]}: the port's to {k[4]} at {k[1]}"))
    out += [(p[0], f"  {p[0]:5d}-{p[1]:<5d} {NAME.get(p[2], p[2])} from {p[3]} to {p[4]}: in the port alone (MAME's table {his_n.get(p[0])})") for p in left]
    print(f"{run}: {last} ticks; {len(H)} flights in MAME, {len(P)} in the port, {same} begin alike, {ends} of these end alike")
    for _, s in sorted(out)[:show]:
        print(s)
    return 0


if __name__ == "__main__":
    sys.exit(main())
