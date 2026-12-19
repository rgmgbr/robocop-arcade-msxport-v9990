#!/usr/bin/env python3
"""j4seen.py (jy4, 2026-12-18): map 4's men, one by one: is every man made also seen?

    j4seen.py RUN... [--arcade DIR] [--no-waits]

RUN: a run's folder (its r4_log.txt, written by tools/v9k/jy5/r4crowd.tcl and tools/v9k/jy4/j4wait.tcl) or the log itself. --arcade:
the MAME runs of step jy1 (default ~/msxports-work/v9k/jy1_runs/mame): the men its round makes in the first tick, and where.

A record "made" is not yet a man the player meets: at the round's opening two gunmen came in at the left edge, where the map had not
begun, and fell out of the world (jy5's gate until this step; "all 54 made" held). So each man is followed from the tick he is made to
his end:
  seen     his middle has been on the window, his feet or his head too (how many ticks after he was made)
  behind   never: RoboCop went on, or up the lift, before he came in; alive to his end, beside or under the view
  FLED     never: he went away from the view faster than it from him. A fault (put on the last pixels of his girder he turned round)
  killed   never: he died just out of the view, by a shot that flew on (the arcade's do it too: j4n's record 18 at window x 261)
  LOST     never: he fell out of the map. A fault
A record of the crowd never made (NOT MADE), or gone in the tick it was made (GONE: too far from the view), is a fault too.

Then the waits: the gate holds a man only while there is no place for him or no room on his lines. For each record, the ticks it
waited, in a queue or apart, while the crowd had a free place; and those of them in which no line of the last picture had more than
ROOM sprites, so that he had room wherever he came in: over LONGEST of these is a fault (until this step four men waited 1,066
ticks with nobody to ask for them: eight others had emptied their queue in one tick). Read from the RAM by j4wait.tcl; a log without
its lines is a fault too, unless --no-waits says that it is meant.

Last, the opening: the men on the window in the first tick, against the arcade's. Exit 1 on any fault.
"""
import argparse
import os
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / d) for d in ("jy5", "jy1")]
import r5log  # noqa: E402

WIN_TOP, WIN_H = 36, 212                # the window's first line from the camera's y; its lines
TALL = 48                               # a man, at least
BOTTOM = 800                            # the map's last rows end at 768: a man whose feet are here has fallen out of it
CROWD_RECORDS = [r for r in range(62) if r not in r5log.NOT_MADE]
PLACES = 15                             # the crowd's slots (msx/ram.inc XS_N2T)
ROOM = 10                               # sprites on the fullest line: the widest man (5 a line) comes in under it anywhere
LONGEST = 240                           # ticks, 8 s: the gate's own most (G4_MAX, msx/v9k/v9gate4.asm)


def place(o, t):
    """a man's middle and his feet on the window (the log's x: the arcade's; its camera: the port's, 256 less)"""
    return o["x"] - 256 - t["cx"], o["y"] - t["cy"] - WIN_TOP


def follow(lg):
    """[(record, tick made, [(tick, x, y, window x, feet's line, energy)])], every man of the round"""
    ticks = sorted(lg.T)
    by = {}                             # slot -> its ticks with somebody in it
    for n in ticks:
        for o in lg.O.get(n, []):
            if o["slot"][0] in "SCH":   # (the hostage's slot H is 7)
                by.setdefault(int(o["slot"][1:] or 7), {})[n] = o
    made = {}
    for e in sorted(lg.N):
        made.setdefault(e[2], []).append((e[0], e[1]))
    out, done = [], set()
    for slot, es in made.items():
        for i, (n0, rec) in enumerate(es):
            if rec not in CROWD_RECORDS:
                continue
            end = es[i + 1][0] if i + 1 < len(es) else ticks[-1] + 1
            path, gap = [], 0
            for n in range(n0, end):
                o = by.get(slot, {}).get(n)
                if n not in lg.T:
                    continue
                if o is None:
                    gap += 1
                    if path or gap > 4:
                        break
                    continue
                path.append((n, o["x"], o["y"], *place(o, lg.T[n]), o["hp"]))
            if path and rec not in done:    # (the boss's parts come under record 0 again, in slots of their own)
                done.add(rec)
                out.append((rec, n0, path))
    return sorted(out)


def verdict(path):
    """(what became of him, the ticks from his making to his first one on the window or None)"""
    for n, _, _, x, y, _ in path:
        if 0 <= x < 256 and 0 < y < WIN_H + TALL:
            return "seen", n - path[0][0]
    (_, xa, _, wa, _, _), (_, xb, yb, wb, _, hp) = path[0], path[-1]
    if yb >= BOTTOM:
        return "LOST", None
    if hp == 0:
        return "killed", None
    own, cam = xb - xa, (xb - wb) - (xa - wa)
    if all(w < 0 for _, _, _, w, _, _ in path) and -own > max(cam, 0) or all(w >= 256 for _, _, _, w, _, _ in path) and own > max(-cam, 0):
        return "FLED", None
    return "behind", None


def waits(lg):
    """{record: [ticks he waited with a free place in the crowd, those of them with room on every line]}; None: none logged"""
    out, seen = {}, False
    for ln in lg.path.read_text().splitlines():
        if ln.startswith("JQ "):
            f = ln.split()
            seen = True
            free = sum(o["slot"][0] == "C" for o in lg.O.get(int(f[1]), [])) < PLACES
            for r in ",".join(a for a in f[5:] if a != "-").split(","):
                w = out.setdefault(int(r), [0, 0])
                w[0] += free
                w[1] += free and int(f[2]) <= ROOM
    return out if seen else None


def opening(lg, arcade):
    """(the port's men on the window in the first tick of its log, the arcade's in the same tick): {(x, y)}"""
    os.environ["JY_RUNS"] = str(arcade)
    import jycom
    n = min(k for k in lg.O if lg.crowd(k))
    m = jycom.Run("j4n").trace[n]
    port = {(o["x"], o["y"]) for o in lg.crowd(n) if 0 <= place(o, lg.T[n])[0] < 256}
    return port, {(o["x"], o["y"]) for o in m["objs"].values() if o["type"] in r5log.CROWD and 0 <= o["x"] - m["cx"] < 256}


def report(path, arcade, look=True):
    """a run's lines; True when it is all right"""
    lg = r5log.Log(path)
    men = follow(lg)
    got, late = {}, []
    for rec, n0, p in men:
        what, d = verdict(p)
        got.setdefault(what, []).append((rec, n0, p))
        if what == "seen":
            late.append((d, rec))
    came = {r for r, _, _ in men}
    gone = sorted({e[1] for e in lg.V} | {e[1] for e in lg.N} & set(CROWD_RECORDS) - came)
    missing = sorted(set(CROWD_RECORDS) - came - set(gone))
    name = lg.path.parent.name
    print(f"{name}: {len(men)} men made, {len(got.get('seen', []))} seen (the longest way to the window: {max(late)[0] if late else 0} ticks, record "
          f"{max(late)[1] if late else '-'}); left behind {[r for r, _, _ in got.get('behind', [])]}; killed out of the view "
          f"{[r for r, _, _ in got.get('killed', [])]}")
    ok = True
    for rec, n0, p in got.get("LOST", []):
        ok = False
        print(f"  LOST record {rec}: made in tick {n0} at ({p[0][1]}, {p[0][2]}), window x {p[0][3]}; fell out of the map by tick {p[-1][0]}")
    for rec, n0, p in got.get("FLED", []):
        ok = False
        print(f"  FLED record {rec}: made in tick {n0} at ({p[0][1]}, {p[0][2]}), window x {p[0][3]}; gone at {p[-1][3]} in tick {p[-1][0]}")
    if gone:
        ok = False
        print(f"  GONE in the tick they were made: {gone}")
    if missing:
        ok = False
        print(f"  NOT MADE: {missing}")
    w = waits(lg) if look else {}
    if w is None:
        ok = False
        print("  NO WAITS in this log: run it with tools/v9k/jy4/j4wait.tcl")
    elif w:
        a, b = (max((v[i], r) for r, v in w.items()) for i in (0, 1))
        print(f"  the longest wait with a free place: {a[0]} ticks (record {a[1]}); with room on every line too: {b[0]} (record {b[1]})")
        for r in sorted(r for r, v in w.items() if v[1] > LONGEST):
            ok = False
            print(f"  FORGOTTEN record {r}: it waited {w[r][1]} ticks with a free place and no line over {ROOM} sprites")
    if (Path(arcade) / "j4n").is_dir():
        port, want = opening(lg, arcade)
        if port != want:
            ok = False
        print(f"  the opening: {len(port)} men on the window, {'the arcade' + chr(39) + 's' if port == want else f'NOT the arcade{chr(39)}s'} "
              f"{sorted(want)}" + ("" if port == want else f"; the port's {sorted(port)}"))
    return ok


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--arcade", default=str(Path.home() / "msxports-work/v9k/jy1_runs/mame"))
    ap.add_argument("--no-waits", action="store_true")
    a = ap.parse_args(argv[1:])
    return 0 if all([report(r, a.arcade, not a.no_waits) for r in a.runs]) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
