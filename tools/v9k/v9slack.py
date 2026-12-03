#!/usr/bin/env python3
"""The bands' slack (TM2E, 2026-12-03): each band entry's allowed lines (tools/v9k/v9win.py's windows, every camera of
map 1), the built order's slack, and the orders with the most slack and the fewest runs.

    v9slack.py GAMEDIR HUDDIR [--from L] [--search]

A band's k-th entry goes into the horizontal blank after line start + k (msx/v9k/v9r.asm bandw, one entry a line). An
entry's window [a, z]: the blank after line a at the earliest (a: the last line showing its old colour), after line z at
the latest (z + 1: the first line showing its new colour). Late slack: how many lines the band may start late with
every entry still in its window (its line interrupt held back by another interrupt's routine); early slack: how many
lines early. --search: for each band the exact order search (each entry once, one a line; dynamic programming over the
entries placed and the last one), the fewest runs for each late slack 2-6 and early slack 0-1; --from L starts MID and
MIDL at line L in the search (V9_BL_MID is theirs).
"""
import contextlib
import io
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import v9win  # noqa: E402


def windows(gamedir, huddir):
    """{band: (start, runs, {(bank, entry): (a, z)})} from v9win.plan's checks, and its verdict."""
    cap = {}
    orig = v9win.check

    def grab(name, start, runs, use, hud, classes, old, new, nb=4, late=0):
        ent = {}
        for b, e0, n in runs:
            for i in range(n):
                a, z = -999, 999
                for cls in classes:
                    lo, hi = old(cls, b, e0 + i), new(cls, b, e0 + i)
                    a = a if lo is None else max(a, lo)
                    z = z if hi is None else min(z, hi - 1)
                ent[(b, e0 + i)] = (a, z)
        cap[name] = (start, runs, ent)
        return orig(name, start, runs, use, hud, classes, old, new, nb, late)
    v9win.check = grab
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        rc = v9win.plan(gamedir, huddir)
    v9win.check = orig
    return cap, rc


def runs_of(order):
    out = []
    for b, e in order:
        if out and out[-1][0] == b and out[-1][1] + out[-1][2] == e:
            out[-1][2] += 1
        else:
            out.append([b, e, 1])
    return [tuple(r) for r in out]


def search(start, ent, late, early):
    """The order with the fewest runs that puts each entry on a line in [a + early, z - late], or None."""
    keys = sorted(ent)
    best = {}
    for i, k in enumerate(keys):
        if ent[k][0] + early <= start <= ent[k][1] - late:
            best[(1 << i, i)] = (1, None)
    for cnt in range(1, len(keys)):
        line = start + cnt
        for (mask, last), (r, _) in [kv for kv in best.items() if bin(kv[0][0]).count("1") == cnt]:
            for j, k in enumerate(keys):
                if mask >> j & 1 or not ent[k][0] + early <= line <= ent[k][1] - late:
                    continue
                lk = keys[last]
                nr = r + (0 if k[0] == lk[0] and k[1] == lk[1] + 1 else 1)
                key = (mask | 1 << j, j)
                if key not in best or best[key][0] > nr:
                    best[key] = (nr, (mask, last))
    full = (1 << len(keys)) - 1
    ends = [(v[0], (m, last)) for (m, last), v in best.items() if m == full]
    if not ends:
        return None
    r, st = min(ends)
    order = []
    while st:
        order.append(keys[st[1]])
        st = best[st][1]
    return r, runs_of(order[::-1])


def main(argv):
    gamedir, huddir = argv[1], argv[2]
    frm = int(argv[argv.index("--from") + 1]) if "--from" in argv else None
    cap, rc = windows(gamedir, huddir)
    worst = 99
    for name, (start, runs, ent) in cap.items():
        order = [(b, e0 + i) for b, e0, n in runs for i in range(n)]
        late = min(ent[e][1] - (start + k) for k, e in enumerate(order))
        early = min((start + k) - ent[e][0] for k, e in enumerate(order))
        worst = min(worst, late)
        print(f"{name}: line {start}, {len(order)} entries in {len(runs)} runs {runs}: slack {late} late, {early} early")
        print("   windows:", " ".join(f"b{b}e{e} {a}-{z}" for (b, e), (a, z) in sorted(ent.items(), key=lambda kv: kv[1][1])))
        if "--search" in argv and name != "CAR":
            s0 = frm if frm is not None and name in ("MID", "MIDL") else start
            for s in range(6, 1, -1):
                for e in (1, 0):
                    o = search(s0, ent, s, e)
                    if o:
                        print(f"   from {s0}, slack {s} late {e} early: {o[0]} runs {o[1]}")
                        break
    print(f"v9slack: the least late slack {worst} line(s); v9win's on-time plan {'fits' if rc == 0 else 'BREAKS'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
