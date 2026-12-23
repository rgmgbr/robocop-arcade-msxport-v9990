#!/usr/bin/env python3
"""ot3_eye.py: what the mean of the colours' loss does not tell (step ot3; round 8's oc3_eye.py with this round's modules): the pens of each object that a
player would see as another colour, and what the changes of colours alter on the screen.

    ot3_eye.py hue [--every N] [--runs a,b,...] [--floor F]      N: every Nth snapshot (4); F: one stretch alone (S0 ... S9, W, B, E)
    ot3_eye.py cuts [--runs a,b,...] [--wrong]                   --wrong: a colour more that changes, to see that the check notices

cuts: at each change of scene (bank 0's, bank 1's four) and of bank 3's owner (the walk's, the two men's, the robot's) the pictures just before and just
after it, each drawn in both sets of colours: the pixels that the change alone alters. They must be 0 (but for the robot's own in its last picture: its names
and its colours go in one blank)."""
import collections
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ot3com as C  # noqa: E402
import ot3_proof as PR  # noqa: E402
import ot3_state as ST  # noqa: E402
import v9pic9 as P  # noqa: E402
import oc3_eye as E8  # noqa: E402

E8.C, E8.PR, E8.ST, E8.P = C, PR, ST, P


def cuts(d, runs, wrong):
    if wrong:
        for s in d.scenes[1:]:
            s[2][1:14, 0] ^= 4
    n, tot, kinds = 0, 0, collections.Counter()
    scene, owner = d.scene, d.owner3
    three = lambda st: "robot" if owner(st) == "hit" else owner(st)                                                  # noqa: E731
    for name in runs:
        m, last = ST.Moments(name), None
        for t in sorted(m.run.ticks):
            if t < 1 or t not in m.run.trace or t not in m.run.own:
                continue
            x, y, _ = m.run.ticks[t]
            near = last is None or m.place(t) != "shaft" or abs(y - d.o["N9_SCNCY"]) < 8
            if not near:
                continue
            st = m.state(t)
            key = (scene(st["cam"]), three(st))
            if last is not None and key != last[0] and last[1] == t - 1:
                px = []
                for moment in (last[2], st):
                    pics = []
                    for s, o in (last[0], key):
                        d.scene, d.owner3 = (lambda cam, s=s: s), (lambda q, o=o: o)
                        pics.append(d.draw(moment, hud=False))
                    own = pics[0].who == -1 if moment["place"] == "fight" else False
                    px.append(int(((pics[0].rgb != pics[1].rgb).any(-1) & ~own).sum()) if own is not False else int((pics[0].rgb != pics[1].rgb).any(-1).sum()))
                d.scene, d.owner3 = scene, owner
                kinds[last[0], key, sum(px) > 0] += 1
                if sum(px):
                    print(f"{name} {t}: scene, bank 3's owner {last[0]} to {key}, camera {x}, {y}: {px[0]} pixels before, {px[1]} after")
                n, tot = n + 1, tot + sum(px)
            last = (key, t, st)
    for (a, b, w), k in sorted(kinds.items(), key=str):
        print(f"  scene {a[0]}, bank 3 {a[1]} -> scene {b[0]}, bank 3 {b[1]}: {k} times" + (", ALTERS THE PICTURE" if w else ""))
    print(f"{n} changes, {tot} pixels")
    return tot


def main(argv):
    runs = argv[argv.index("--runs") + 1].split(",") if "--runs" in argv else C.runs(C.EVERY)
    d = P.Data()
    ST.from_data(d)
    if argv[1:2] == ["hue"]:
        E8.hue(d, runs, int(argv[argv.index("--every") + 1]) if "--every" in argv else 4, argv[argv.index("--floor") + 1] if "--floor" in argv else None)
    elif argv[1:2] == ["cuts"]:
        return int(cuts(d, runs, "--wrong" in argv) > 0)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
