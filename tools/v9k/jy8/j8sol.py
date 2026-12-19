#!/usr/bin/env python3
"""j8sol.py [--map2] ROM RUN...: the still things (crates, drums, pickups) that a course's pictures leave out, each asked why.

tools/v9k/jy4/j4chk.py takes a still thing left out whole as the props' rule and asks nothing. Here the rule itself runs over the
course's pictures (j4run.tcl's records) and must leave out the same things in the same pictures (msx/v9k/v9gate4.asm t4_16, g4_sol): a
thing stays while all that its lines have past 16 sprites, the enemies' bullets not counted, comes to less than one column of it; past
that it goes whole, and it comes back with the twelfth picture in a row whose lines all have room (msx/v9k/v9gate.asm s16_sol).
--map2: map 2's rule, which was round 4's until step jy8: it goes for one line of 17. Run it in the tree whose build made the ROM.
Exit 1: a picture where the two differ."""
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / f"tools/v9k/{d}") for d in ("jy4", "jy3")]
HOLD = 12
LINES = 212


def lines(y):
    return range(max(0, y), min(LINES, y + 16))


class Rule:
    """The rule over pictures in a row. picture(): count, the lines' sprites before the still things, changed in place (those that stay
    are added); bullets, the enemies' bullets' part of it; things, in the table's order: (key, their pieces' first lines). Returns the
    keys left out."""

    def __init__(self, map2=False, hold=HOLD):
        self.map2, self.hold, self.state, self.kept = map2, hold, {}, []

    def picture(self, n, count, bullets, things):
        out = []
        for key, ys in things:
            if not ys:
                continue
            was, last = self.state.get(key, (0, None))
            map2 = self.map2 or was > 0                      # (one that is out, also when it comes back into the window: map 2's)
            if last != n - 1:
                was = 0                                      # (not in the last picture: it begins in)
            own = defaultdict(int)
            for y in ys:
                for ln in lines(y):
                    own[ln] += 1
            past = sum(max(0, count[ln] + k - 16) for ln, k in own.items())
            less = sum(max(0, count[ln] - bullets[ln] + k - 16) for ln, k in own.items())
            if was:
                was = 1 if past else was + 1                 # (out: its pictures with room in a row, and one)
                was = 0 if was > self.hold else was
            elif past if map2 else less >= max(y + 16 for y in ys) - min(ys):
                was = 1
            elif less:
                self.kept.append((n, less))
            self.state[key] = (was, n)
            if was:
                out.append(key)
            else:
                for ln, k in own.items():
                    count[ln] += k
        return out


def course(run, rom, map2):
    import numpy as np
    import j4chk as J
    c = J.Check(run, rom, hooks=True)
    c.run()
    o, rule, differ, outs, why = c.o, Rule(map2), [], 0, []
    for n in sorted(c.done):
        p, cam, objs, blink, left = c.done[n]
        c.arena(p)
        c.nhud = c.hud_n(p, cam)
        sat, count, bullets = p.e(0x3400, 4 * c.nhud), np.zeros(LINES, int), np.zeros(LINES, int)
        for i in range(c.nhud):
            y = sat[4 * i] + 1 & 255
            count[[*lines(y - 256 if y > 240 else y)]] += 1
        its = [[q[1] for q in c.pieces(nm, x - cam[0], y - cam[1] - 36, blink)] for nm, x, y, f in objs]
        # whose each one is (a crate's marker goes with the crate, also when it stands over the pickup of a broken one)
        ones, mine = [(tuple(s[:3]), k) for s, k in zip(c.solids(p), c.who)], defaultdict(list)
        for i, (nm, *_) in enumerate(objs):
            k = next((k for s, k in ones if s == tuple(objs[i][:3])), None)
            if k is not None:
                mine[k].append(i)
            elif not (isinstance(nm, int) and o["M4_GCOV"] <= nm < o["M4_VCOV"]):
                for y0 in its[i]:
                    count[[*lines(y0)]] += 1
                    if not isinstance(nm, str) and c.bullet(nm):
                        bullets[[*lines(y0)]] += 1
        things = [(k, sum((its[i] for i in ii), []), ii) for k, ii in mine.items()]
        was = {k for k, _ in rule.state.items() if rule.state[k][0]}
        out = rule.picture(n, count, bullets, [t[:2] for t in things])
        why += [(n, "drum" if k == 17 else objs[mine[k][-1]][1:3]) for k in out if k not in was]
        want = {i for k, ys, ii in things if k in out for i in ii if its[i]}
        outs += len(out)
        if want != {i for i in left if its[i]}:
            differ.append((n, sorted(want), sorted(left)))
    return len(c.done), outs, why, rule.kept, differ


def main():
    a, bad = sys.argv[1:], 0
    map2 = a[0] == "--map2"
    for run in a[map2 + 1:]:
        n, outs, why, kept, differ = course(run, a[map2], map2)
        most = max((k for _, k in kept), default=0)
        print(f"{Path(run).name}: {n} pictures; a still thing left out in {outs} (it goes {len(why)} times: {why[:6]}); kept with lines past"
              f" 16 in {len(kept)} (at most {most} sprite lines); not as the rule has it: {len(differ)} {differ[:4]}")
        bad |= bool(differ)
    return bad


if __name__ == "__main__":
    sys.exit(main())
