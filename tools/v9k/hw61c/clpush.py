#!/usr/bin/env python3
"""clpush.py (hw61c, 2026-12-22): RoboCop beside round 5's closing clamps ($13), the arcade's rule and the port held to it, tick by tick.

  clpush.py rule [RUN ...]            the rule played on the arcade's own states (every walk without a name): the push from his x and a clamp's in the
                                      last tick's objects' pass ($1DB32, $1DB5A: |dy| <= 64, less than 16 px), then this tick's x by his state ($182D4,
                                      $18DDE, $1832C, $183DE) against the arcade's next x. The ticks by state, and those that go another way
  clpush.py port [--list] LOG:RUN ... a course's r5_log.txt (tools/v9k/nf2/r5pilot.tcl) beside the walk whose keys it played: the ticks in which a pair
                                      pushes or holds him, or did a tick before; where he stands elsewhere than the arcade's man, and by how much; how far
                                      he goes in a tick in the air
The walks: CL_RUNS, folders with RUN/raw.txt in them (tools/mamewalk.lua, step eq2r's raw states), ":" between them."""
import collections
import os
import sys
from pathlib import Path

RUNS = [Path(p) for p in os.environ.get("CL_RUNS", "").split(":") if p]


def s16(v):
    return v - 65536 if v > 32767 else v


def states(run):
    """{tick: his x (16.16), y, state, steering, slowing, knock's side, the clamps [(variant, x, y, flags +$3B, facing, dead)]}"""
    out = {}
    path = next((d / run / "raw.txt" for d in RUNS if (d / run / "raw.txt").exists()), None)
    if not path:
        sys.exit(f"clpush: no {run}/raw.txt in CL_RUNS")
    for ln in path.read_text().splitlines():
        if not ln.startswith("T "):
            continue
        f = ln.split("|")
        r = bytes.fromhex(f[1].replace("R", "").strip())                    # from $FFB234 on
        if len(r) < 0x28:
            continue
        w = lambda a: r[a - 0x34] << 8 | r[a - 0x33]                                                             # noqa: E731
        cl = []
        for o in f[2].replace("O", "").split():
            q = bytes.fromhex(o.split(":")[1])
            if q[0] == 0x13:
                cl.append((q[1], s16(q[2] << 8 | q[3]), s16(q[6] << 8 | q[7]), q[0x3B], q[0x14], q[0x16]))
        out[int(f[0].split()[1])] = dict(x=int.from_bytes(r[4:8], "big"), y=s16(w(0x3C)), st=r[0x40 - 0x34], steer=s16(w(0x5A)), slow=w(0x58), side=r[0x54 - 0x34], cl=cl)
    return out


def push(now, before):
    """$FFB3C8 after the objects' pass of a tick: his x is this tick's, a clamp's the one before its move, the tick before's"""
    p = 0
    for v, x, y, fl, face, dead in now["cl"]:
        was = [c[1] for c in before["cl"] if c[0] == v and abs(c[1] - x) < 40]
        if dead or not fl & 2 or not was or abs(now["y"] - y) > 64:
            continue
        d = (now["x"] >> 16) - was[0]
        if face == 0 and 0 <= d < 16:
            p = 16 - d
        elif face and -16 < d < 0:
            p = -(d + 16)
    return p


def rule(runs):
    cnt, other = collections.Counter(), []
    for run in runs or sorted({p.parent.name for d in RUNS for p in d.glob("*/raw.txt")}):
        s = states(run)
        for n in sorted(s):
            if n - 1 not in s or n - 2 not in s:
                continue
            p, c = push(s[n - 1], s[n - 2]), s[n]
            if not p:
                continue
            want = {0: p << 16, 1: (p << 16) + (c["steer"] << 8), 2: p << 16, 3: p << 16, 4: (p << 16) + (-1 if c["side"] == 2 else 1) * (c["slow"] << 8)}.get(c["st"], 0)
            got = c["x"] - s[n - 1]["x"]
            cnt[c["st"], got == want] += 1
            if got != want:
                other.append(f"{run} {n}: state {c['st']}, push {p}: {got / 65536:g} for {want / 65536:g}")
    for st in sorted({k[0] for k in cnt}):
        print(f"state {st}: {cnt[st, True]} ticks of {cnt[st, True] + cnt[st, False]} as the rule")
    print("\n".join(other))


def port(args):
    show, tot = "--list" in args, collections.Counter()
    for a in args:
        if a == "--list":
            continue
        log, run = a.rsplit(":", 1)
        m, p = states(run), {}
        for ln in Path(log).read_text().splitlines():
            f = ln.split()
            if ln.startswith("T "):
                p[int(f[1])] = int(f[5]), int(f[6]), int(f[7])
        c, far, worst = collections.Counter(), [], [0, 0]
        for n in sorted(m):
            if not {n, n - 1} <= p.keys() or n - 1 not in m:
                continue
            if not any(not q[5] and q[3] & 2 and abs((m[k]["x"] >> 16) - q[1]) < 24 and abs(m[k]["y"] - q[2]) <= 64 for k in (n, n - 1) for q in m[k]["cl"]):
                continue
            x, b = m[n]["x"] >> 16, m[n - 1]["x"] >> 16
            c["ticks"] += 1
            c["state", m[n]["st"]] += 1
            if x != p[n][0]:
                far.append(abs(x - p[n][0]))
                if show:
                    print(f"    {run} {n}: the arcade {m[n]['x'] / 65536:.2f},{m[n]['y']} state {m[n]['st']}, the port {p[n]}")
            if m[n]["st"] == 1:
                for i, d in enumerate((abs(x - b), abs(p[n][0] - p[n - 1][0]))):
                    c["way", i] += d
                    worst[i] = max(worst[i], d)
        if c["ticks"]:
            st = ", ".join(f"{c['state', k]} in state {k}" for k in range(7) if c["state", k])
            print(f"{Path(log).parent.name} ({run}): {c['ticks']} ticks ({st}); elsewhere in {len(far)}, {max(far, default=0)} px at the most"
                  + (f"; in the air the arcade {c['way', 0]} px, {worst[0]} a tick at the most, the port {c['way', 1]}, {worst[1]}" if c["state", 1] else ""))
        c["far"], c["runs"] = len(far), 1 if c["ticks"] else 0
        tot += c
    print(f"in all: {tot['runs']} runs, {tot['ticks']} ticks, {tot['state', 1]} in the air; elsewhere in {tot['far']};"
          f" in the air the arcade {tot['way', 0]} px, the port {tot['way', 1]}")
    return tot["far"]


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ("rule", "port") or not RUNS:
        sys.exit(__doc__)
    rule(sys.argv[2:]) if sys.argv[1] == "rule" else port(sys.argv[2:])
