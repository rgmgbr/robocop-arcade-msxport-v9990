#!/usr/bin/env python3
"""Round 8's last fight ($2A v2 and $2C v2) in the small machine beside MAME's recordings, tick by tick and field by field (step oc5).

    JY_RUNS=<recordings> python3 -I tools/v9k/oc5/fight8.py PREFIX [RUN ...] [--jobs 3] [--show 12] [--from N] [--to N]

PREFIX: a build's files (build/rom/game_v9k_test66_d4). Each recording's keys play the ROM from the round's start, his place put on MAME's at every
parting (tools/v9k/oc4/r8cmp.py play), and from the tick the two are made (t0) to the clear's order each tick is compared:
  the robots   x, y, frame, facing, action, timer, stride, energy, green, the pause of the touch, the punch's mark, weapon 2's and 3's mark; $2C's gun
               frame, direction and counter; dying: the script's step and its count (all of them words of the object's $48 bytes in raw.txt)
  the shots    types 5, 7 and 8 by their places; the explosions by their place and the tick they begin
  the sounds   $0A, $0B, $14 (the lob's alone), $1D, $20, $25, $28 and the voices, on MAME's own tick; what the port adds ($1F, $34, $36) is told apart
  the bar      the cells lit, from the energies of the tick before ($343A), and in MAME's text layer every 20 ticks
  him          his place and state, the camera, the hits on him, the points of each kill, the clear's tick
A line a run, then what differs. Exit code 1 when anything does."""
import collections
import os
import re
import struct
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "oc4")]
import r8cmp  # noqa: E402
from r8cmp import Build, death, occom, r7cmp  # noqa: E402

RUNS = "n8q n8n n8ka n8kb n8x n8w n8w3 n8f n8d5".split()
RUNDIR = Path(os.environ["JY_RUNS"])
VOICE = {0x42, 0x43, 0x44, 0x4E}
OWN = {0x1F, 0x34, 0x36}                                                        # the one slot's helpers: no command of the arcade's
FLD = "x y frame face act timer stride energy green cool punch mark gun dir count".split()


def raw(run):
    """{tick: {type: its 72 bytes}} of the two robots"""
    d = {}
    for ln in (RUNDIR / run / "raw.txt").read_text().splitlines():
        if ln.startswith("T "):
            f = ln.split("|")
            d[int(f[0].split()[1])] = {int(b[:2], 16): bytes.fromhex(b) for _, b in re.findall(r"(\d+):([0-9a-f]+)", f[2]) if b[:4] in ("2a02", "2c02")}
    return d


def mame(b):
    """the fields of an object's bytes, as the port names them (the green: 1 in the hit's own tick, 0 in the next, and drawn in both: tools/v9k/oc3/oc3_state.py; the port's byte counts the two)"""
    w = lambda o: b[o] << 8 | b[o + 1]
    d = dict(x=w(2), y=w(6), frame=b[0x12], face=b[0x14], act=b[0x18], timer=w(0x1A), stride=w(0x1C), energy=b[0x17], green=b[0x2B], cool=b[0x36], punch=b[0x31] & 1, mark=b[0x2A],
             gun=b[0x38], dir=b[0x45], count=b[0x46])
    d["dying"] = b[0x16]
    return d


def port(m, g, k):
    a, e = g["a6_x"] + 16 * k, g["e6_fq"] + 3 * k
    w = lambda o: m.peek(a + o, 2)
    d = dict(x=w(0), y=w(2), frame=m.peek(a + 4), face=m.peek(a + 5), act=m.peek(a + 6), timer=w(7), stride=m.peek(a + 9), energy=m.peek(a + 12), green=max(0, m.peek(e) - 1), punch=m.peek(e + 1),
             cool=m.peek(e + 2), mark=m.peek(e - 15), die=m.peek(a + 14), dw=m.peek(a + 15), gs=m.peek(e - 14), lf=m.peek(e - 13))
    if k:
        d.update(count=m.peek(a + 16), gun=m.peek(a + 17), dir=m.peek(a + 18))
    return d


def cells(e, step):
    n = 1 if e else 0
    e = max(0, e - step)
    while n and n < 8 and e >= step:
        n, e = n + 1, e - step
    return n


def text_cells(run, t):
    f = RUNDIR / run / f"v9k_text_{t:05d}.bin"
    if not f.exists():
        return None
    r = struct.unpack(">32H", f.read_bytes()[30 * 64:31 * 64])
    return sum(v == 0x2064 for v in r[13:21]) if r[8] == 0x2045 else -1


def fight(prefix, run, show=12, a=0, b=None, build=None):
    """(what was compared, a line; {what differs: how many times}; [the first SHOW of each])"""
    r8cmp.RUN[0] = run
    g = dict(Build(prefix).g)
    for n, v in re.findall(r"^(\w+):\s+equ \$(\w+)", Path(prefix + ".far29.labels").read_text(), re.M):
        g.setdefault(n, int(v, 16))                                             # (the robots' records: msx/boss6_eq.inc)
    R, tr = raw(run), occom.J.Run(run).trace
    r7cmp.CUT[0] = death(tr)[1] if run == "n8d5" else None                      # (he dies in it: his new life's still ticks of the gun draw left out)
    if r7cmp.CUT[0]:
        tr = {r7cmp.at(n): q for n, q in tr.items() if n <= r7cmp.CUT[0] or r7cmp.at(n)}
        R = {r7cmp.at(n): q for n, q in R.items() if n <= r7cmp.CUT[0] or r7cmp.at(n)}
    t0 = min(n for n in R if len(R[n]) == 2)
    P, bar, ph, lock = {}, {}, {}, {}

    def look(m, n):
        if n >= t0 - 1:
            P[n] = [port(m, g, k) for k in (0, 1)]
            bar[n], ph[n], lock[n] = (m.peek("b_on"), m.peek("b_hp"), m.peek("b_step")), m.peek("ED_PH"), m.peek("cam_blk")
    lg = r8cmp.play(prefix, tr, force=True, until=b, poke=look, die=run == "n8d5", build=build)
    snd = collections.defaultdict(list)
    for ln in (RUNDIR / run / "sound.txt").read_text().splitlines():
        f = ln.split()
        if ln[0] != "#":
            snd[r7cmp.at(int(f[2]))].append(int(f[3], 16))
    gone = next((n for n in sorted(R) if n > t0 and not R[n]), None)
    clr = min((n for n in snd if gone and n >= gone and 0xC0 in snd[n]), default=None)
    end = min(x for x in (clr, max(P), b) if x)
    poked = {int(q.rsplit(" ", 1)[1]) for q in lg.Q if "energy" in q}           # (the pilot set a robot's energy there: put into the port behind this look)
    ks = [n for n in range(max(t0, a or 0), end + 1) if n in R and n in P]
    out, bad = [], collections.Counter()

    def tell(n, what, *v):
        bad[what] += 1
        if bad[what] <= show:
            out.append((n, what, *v))
    same = 0
    for n in ks:                                                                # the robots
        for k, t in enumerate((0x2A, 0x2C)):
            p, q = P[n][k], R[n].get(t)
            if q is None or p["die"] == 255:
                if (q is None) != (p["die"] == 255):
                    tell(n, "there", f"${t:02X}", "MAME " + ("gone" if q is None else "there"))
                same += 1
                continue
            q = mame(q)
            q["mark"], p["mark"] = bool(q["mark"]), bool(p["mark"])             # (the arcade's shot has ten slots to be in, the port's three)
            names = [f for f in FLD if f in p and not (f == "energy" and n in poked)]
            if q["dying"]:                                                      # (the script's step and count in the action and the timer; the rest is at rest)
                names = "x y frame face energy green".split() if n not in poked else ["x"]
                p = dict(p, act=p["die"] - 1, timer=p["dw"])
                names += ["act", "timer"]
            d = [f"{f} {q[f]}/{p[f]}" for f in names if q[f] != p[f]]
            same += not d
            for f in d:
                tell(n, f"${t:02X} " + f.split()[0], f"(MAME/port) {f}")
    for n in ks:                                                                # his place, the camera
        q, p = tr[n], lg.T[n]
        if (q["cx"], q["cy"]) != (p["cx"], p["cy"]):
            tell(n, "the camera", f"MAME {q['cx'], q['cy']}, port {p['cx'], p['cy']}")
        if int(q["lk2"], 16) & 15 != lock[n] & 15 and n != clr:                 # ($FFB540)
            tell(n, "the locks", f"MAME {q['lk2']}, port {lock[n]:02x}")
        if (q["x"], q["y"], q["st"]) != (p["x"], p["y"], p["st"]):
            tell(n, "he", f"MAME {q['x'], q['y'], q['st']}, port {p['x'], p['y'], p['st']}")
    M = r7cmp.shots_m(run, ks[0], ks[-1])                                       # the shots
    shots = collections.Counter()
    for n in ks:
        x = collections.Counter(e[:3] for e in M.get(n, []) if e[0] in (5, 7, 8))
        y = collections.Counter((e[0], e[3] | e[4] << 8, e[6] | e[7] << 8) for e in lg.E.get(n, []) if e[0] in (5, 7, 8))
        shots.update(e[0] for e in x.elements())
        for e in (x - y).elements():
            tell(n, f"shot {e[0]}", "MAME alone", e[1:])
        for e in (y - x).elements():
            tell(n, f"shot {e[0]}", "port alone", e[1:])
    b0 = lambda d: {(n, x, y) for n in ks for (_, x, y) in d(n) if not any((x, y) == w[1:] for w in d(n - 1))}
    X, Y = (b0(lambda n: [(o["frame"], o["x"], o["y"]) for o in tr[n]["objs"].values() if o["type"] == 0x0E] if n in tr else []), b0(lambda n: lg.X.get(n, [])))
    for e in sorted(X - Y):
        tell(e[0], "explosion", "MAME alone", e[1:])
    for e in sorted(Y - X):
        tell(e[0], "explosion", "port alone", e[1:])
    Z = collections.defaultdict(collections.Counter)                            # the sounds: MAME's by the tick, the port's by the tick
    for n, s in lg.Z:
        Z[n][r7cmp.PSEUDO[s - 0x50] if 0x50 <= s < 0x64 else s] += 1
    heard, own = collections.Counter(), collections.Counter()
    lob = {n for n in ks if 0x14 in Z[n] and any(e[0] == 7 for e in lg.E.get(n, []))}
    for n in ks:
        for s in sorted({0x0A, 0x0B, 0x1D, 0x20, 0x25, 0x28} | VOICE | ({0x14} if n in lob else set())):
            x, y = snd[n].count(s), Z[n][s]
            heard[s] += bool(x)
            if bool(x) != bool(y):
                tell(n, f"sound ${s:02X}", "MAME alone" if x else "port alone")
        for s in OWN:
            own[s] += Z[n][s]
    seen = 0
    for n in ks[1:]:                                                            # the bar
        e = {t: R[n - 1][t][0x17] for t in R[n - 1]}
        want = cells(max(e.get(0x2A, 0), e.get(0x2C, 0)), 3) if n - 1 > t0 else 8
        on, hp, step = bar[n]
        have = cells(hp, step) if on else -1
        if e and have != want:
            tell(n, "bar", f"MAME {want} cells, port {have}")
        q = text_cells(run, n) if n + 1 in bar and (not r7cmp.CUT[0] or n < r7cmp.CUT[0] - 20) else None
        if q is not None:                                                       # (read once the next tick has written it)
            seen += 1
            on, hp, step = bar[n + 1]
            have = cells(hp, step) if on else -1
            if q != have and n != clr:                                          # (ENEMY goes with STAGE CLEAR here, as on every map; the arcade's stays, empty)
                tell(n, "bar's text", f"MAME {q}, port {have}")
    v = [(r7cmp.at(int(ln.split()[1])), int(re.search(r" pt (\w+)", ln)[1])) for ln in (RUNDIR / run / "trace.txt").read_text().splitlines() if ln.startswith("T ")]
    pm = [(n, q - p) for (_, p), (n, q) in zip(v, v[1:]) if q != p and n in range(ks[0], ks[-1] + 1)]
    pp = [y for y in lg.Y if ks[0] < y[0] <= ks[-1]]
    big = lambda a: [e for e in a if e[1] >= 1000]
    if big(pm) != big(pp):
        tell(0, "points", "MAME", big(pm), "port", big(pp))
    hits = set()
    was = 0
    for ln in (RUNDIR / run / "raw.txt").read_text().splitlines():
        f = ln.split("|")
        if len(f) > 1 and f[0].startswith("T"):
            r, n = bytes.fromhex(f[1].replace("R", "").strip()), r7cmp.at(int(f[0].split()[1]))
            if len(r) > 0x28:
                if (r[0x28] == 8 or r[0x28] > was) and n in range(ks[0], ks[-1] + 1):
                    hits.add(n)
                was = r[0x28]
    mine = {n for n in lg.I if ks[0] <= n <= ks[-1]}
    for n in sorted(hits ^ mine):
        tell(n, "hit on him", "MAME alone" if n in hits else "port alone")
    pc = next((n for n in sorted(ph) if n > t0 and ph[n] == 3), None)
    if clr and (not b or clr <= b) and (pc is None or abs(pc - clr) > 2):       # (the last explosion's turns: an object made ahead of others in the table takes the last one's)
        tell(clr, "the clear", f"MAME {clr}, port {pc}")
    line = (f"{run}: ticks {ks[0]} to {ks[-1]}: the robots the same in {same} of {2 * len(ks)}; shots {dict(shots)}; explosions {len(X)}; sounds "
          f"{ {f'${s:02X}': c for s, c in sorted(heard.items()) if c} }, the port's own { {f'${s:02X}': c for s, c in sorted(own.items())} }; hits on him {len(hits)}; "
          f"the bar's text {seen}; kills {[e for e in big(pm)]}; the clear {clr}, the port's {pc}; forced {len([j for j in lg.J if j[0] >= t0])}; {lg.Q}" + (f"; ended: {lg.end}" if lg.end and pc is None else ""))
    return line, dict(bad), out


def one(prefix, run, show, a, b):
    line, bad, out = fight(prefix, run, show, a, b)
    print(line)
    print("  differs:", bad or "nothing")
    for e in out:
        print("   ", *e)
    return 1 if bad else 0


def main():
    a = sys.argv[1:]
    opt = lambda k, d: int(a.pop(a.index(k) + 1)) if k in a and (a.index(k) + 1) < len(a) else d
    show, jobs, lo, hi = opt("--show", 12), opt("--jobs", 1), opt("--from", 0), opt("--to", 0)
    a = [v for v in a if v[:2] != "--"]
    runs = a[1:] or RUNS
    if len(runs) == 1:
        return one(a[0], runs[0], show, lo, hi or None)
    live, rc = [], 0
    for r in runs + [None] * jobs:
        while live and (r is None or len(live) >= min(3, jobs)):
            p = live.pop(0)
            print(p.communicate()[0], end="", flush=True)
            rc |= p.returncode != 0
        if r:
            live.append(subprocess.Popen([sys.executable, "-I", __file__, a[0], r, "--show", str(show)] + (["--from", str(lo)] if lo else []) + (["--to", str(hi)] if hi else []),
                                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True))
    return rc


if __name__ == "__main__":
    sys.exit(main())
