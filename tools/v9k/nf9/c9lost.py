#!/usr/bin/env python3
"""c9lost.py (nf9, 2026-12-19): the lines lost in two runs of one course of round 5, before and after the roof's crate went into layer A.

    c9lost.py BEFORE ROM1 AFTER ROM2

The runs (tools/v9k/jy4/j4run.tcl) and their ROMs' prefixes. Who loses lines is tools/v9k/nf5/g5_lost.py's count (what stands past a line's 16th
sprite). The rules are the same tick by tick, the pictures fall on other ticks now and then: so beside the totals the pictures of the same tick
are compared, and the roof's alone (camera x 1280 on, above y 300), where the crate can be seen."""
import collections
import sys
from pathlib import Path

K = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(K / "tools/v9k/nf5"))
import g5_lost as G  # noqa: E402

CRATE = (1568, 463)


def one(run, rom):
    """{tick: (picture, camera, {group: lines}, the crate's lines)}"""
    c = G.Lost(run, rom)
    c.run()
    name, out, tick, was = c.namer(), {}, 0, None
    for n in sorted(c.order):
        t = c.done[n][0].b(c.L["cr_tk"])
        tick += (t - was) & 255 if was is not None else 0
        was = t
        objs, exp, cnt, cam = c.order[n]
        g, crate = collections.Counter(), 0
        for i, k in (G.lost_of(objs, exp, cnt).items() if cnt.max() > 16 else ()):
            if isinstance(objs[i][0], int) and tuple(objs[i][1:3]) == CRATE and name(objs[i]) == "SOL":
                crate += k
            else:
                g[G.group(name(objs[i]))] += k
        out[tick] = (n, cam, g, crate)
    return out


def main(argv):
    if len(argv) != 5:
        print(__doc__)
        return 2
    a, b = one(argv[1], argv[2]), one(argv[3], argv[4])
    roof = lambda q: q[1][0] >= 1280 and q[1][1] < 300                                                        # noqa: E731
    both = sorted(set(a) & set(b))
    print(f"{Path(argv[3]).name}: {len(a)} pictures before, {len(b)} after, {len(both)} of the same ticks")
    for what, f in (("the whole course", lambda q: True), ("the roof", roof)):
        for who, sel in (("all its pictures", lambda d: [d[t] for t in sorted(d) if f(d[t])]), ("those of the same ticks", lambda d: [d[t] for t in both if f(d[t])])):
            p, q = sel(a), sel(b)
            s = lambda v, k: f"{sum(x[2][k] for x in v)} in {sum(1 for x in v if x[2][k])}"                     # noqa: E731
            c = lambda v: f"{sum(x[3] for x in v)} in {sum(1 for x in v if x[3])}"                             # noqa: E731
            print(f"  {what}, {who} ({len(p)}, {len(q)}): lines lost, before > after: people {s(p, 'people')} > {s(q, 'people')}; the crate {c(p)} > {c(q)}; "
                  f"other still things {s(p, 'props')} > {s(q, 'props')}; fire {s(p, 'fire')} > {s(q, 'fire')}")
    more = [(t, a[t][0], b[t][0], a[t][2]["people"], b[t][2]["people"]) for t in both if b[t][2]["people"] > a[t][2]["people"]]
    print(f"  same tick, people lose more after than before: {more[:6] or 'never'}")
    return 1 if more or any(v[3] for v in b.values()) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
