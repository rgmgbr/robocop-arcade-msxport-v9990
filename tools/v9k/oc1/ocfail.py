#!/usr/bin/env python3
"""ocfail.py: step oc1's checks made to fail on purpose (they read the runs of tools/v9k/map6.mk).

Each check runs as it is, then with one fault put in. A check that finds nothing in both is worth nothing: the exit code says so.
1. the pixel proof (occom.py jyproof), twelve snapshots of n8n: the layer one pixel aside; one tile of it another; one colour one step off;
   one sprite of RoboCop left out of the list;
2. both big robots against their tables (ocboss.py), n8q: one pixel of a body; the gun one pixel aside;
3. the port's model of them (tools/boss6sim.py), n8q: a turn 16 px sooner; the gun one pixel higher.

    ocfail.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import occom  # noqa: E402  (first: round 8's stage and runs)
import numpy as np  # noqa: E402
import jycom as J  # noqa: E402
import jyproof  # noqa: E402
import ocboss  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import boss6sim  # noqa: E402

bad = 0


def say(what, clean, broken, whole):
    global bad
    ok = clean == whole and broken < whole
    bad += not ok
    print(f"{'ok ' if ok else 'NOT'} {what}: {clean} of {whole} right as it is, {broken} with the fault")


def pixels():
    run = J.Run("n8n")
    ticks = [int(p.stem[1:]) for p in sorted((run.dir / "snap").glob("t*.png"))]
    ticks = [t for t in ticks if (r := jyproof.check(run, t)) and r[0] == 0][20::15][:12]
    count = lambda: sum(jyproof.check(run, t)[0] == 0 for t in ticks)                       # noqa: E731
    clean = count()
    rows = J.layer_rows
    J.layer_rows = lambda which, x, y: rows(which, x + (which == "front"), y)
    say("the layer one pixel to the left", clean, count(), len(ticks))
    J.layer_rows = rows
    world = J.world("front")[0]
    t = ticks[5]
    fi = int(np.nonzero(run.ftick == t)[0][0])
    x, y = (int(run.fx[fi]) + 128) // 16 * 16, (int(run.fy[fi]) + 120) // 16 * 16
    keep = world[y:y + 16, x:x + 16].copy()
    world[y:y + 16, x:x + 16] = np.roll(keep, 1, 1) if (np.roll(keep, 1, 1) != keep).any() else keep ^ 1
    say(f"one tile of it at ({x}, {y})", clean, count(), len(ticks))
    world[y:y + 16, x:x + 16] = keep
    pic, org = J.picture(run, fi, t, run.text(t))
    pen = int(np.bincount(pic[org == 1]).argmax())                                          # the colour most seen in the layer
    keep = run.pal[pen].copy()
    run.pal[pen] = keep ^ [0, 0, 8]
    say(f"colour {pen} one step off", clean, count(), len(ticks))
    run.pal[pen] = keep
    lists = {}
    for t in {u for t in ticks for u in (t - 1, t, t + 1)} & set(run.ticks):
        lists[t] = run.ticks[t]
        ent, own = run.ticks[t][2], run.own.get(t, [])
        i = next((i for i, o in enumerate(own) if o == "r"), 0)
        run.ticks[t] = (*lists[t][:2], [e for j, e in enumerate(ent) if j != i] if isinstance(ent, list) else np.delete(np.asarray(ent), i, 0), *lists[t][3:])
    say("one sprite of RoboCop left out", clean, count(), len(ticks))
    run.ticks.update(lists)


def robots():
    run = J.Run("n8q")
    body, gun, at = ocboss.frames()

    def count():
        best = None
        for sign in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            for over in (True, False):
                c, _, _ = ocboss.proof(body, gun, at, ocboss.armed(body, gun, at, sign, over), [run])
                n = {ty: c[ty, "equal"] for ty in (0x2A, 0x2C)}
                best = max(best or n, n, key=lambda q: q[0x2C])
        return best, sum(v for (ty, k), v in c.items() if k in ("equal", "differs") and ty == 0x2A), sum(v for (ty, k), v in c.items() if k in ("equal", "differs") and ty == 0x2C)

    clean, na, nc = count()
    key = (0x2A, 1, 1)
    ys, xs = np.nonzero(body[key] > 0)
    i = len(ys) // 2
    was = body[key][ys[i], xs[i]]
    body[key][ys[i], xs[i]] = was ^ 1
    say("one pixel of $2A's frame 1", clean[0x2A], count()[0][0x2A], na)
    body[key][ys[i], xs[i]] = was
    old = dict(at)
    for k in at:
        at[k] = (at[k][0], at[k][1] + 1)
    say("$2C's gun one pixel lower", clean[0x2C], count()[0][0x2C], nc)
    at.update(old)


def model():
    where = J.Run("n8q").dir

    def count():
        r = boss6sim.run(where)
        return sum(s[0] for s in r["state"].values()) + r["proj"][0], sum(s[1] for s in r["state"].values()) + r["proj"][2]

    clean, whole = count()
    was, boss6sim.TURN_2A = boss6sim.TURN_2A, [0, 224, 128]
    say("$2A turns 16 px sooner", clean, count()[0], whole)
    boss6sim.TURN_2A = was
    was, boss6sim.GUN_AT = boss6sim.GUN_AT, [(x, y - 1) for x, y in boss6sim.GUN_AT]
    say("$2C's gun one pixel higher", clean, count()[0], whole)
    boss6sim.GUN_AT = was


if __name__ == "__main__":
    pixels()
    robots()
    model()
    sys.exit(bool(bad))
