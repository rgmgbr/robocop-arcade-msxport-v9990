#!/usr/bin/env python3
"""r9lock.py PREFIX [--chance N] [--opl 0|1] [--noise N] [--list] (ot2, 2026-12-23): the camera's stop at round 9's boss point, in the small machine (tools/v9k/sim), by every way over the line: walking
from an even and an odd dot, in a jump begun 0 to 66 dots before it, thrown over it by a hit, turned back 1 to 6 dots before it (by the stick and by a hit) and on again, and N times with keys by chance.
What must hold, picture by picture (the camera's place as msx/frame.asm `picture` finds it):
- cam_x is 255 at the most, then 259 (the arcade's 515), and nothing else until ED-209 is gone: 256, 257 and 258 are in no picture, and it does not go back when he does;
- the first picture at 259 is the boss point's own (ED_PH 1) and the first with part 2 asked for (msx/v9k/v9part9.asm m9_ask): a fight's picture with another camera, or that camera with the row's picture,
  is in no picture.
--list: each way's cam_x, tick by tick, round the line. As a module: ways(machine on the row) -> [Way]."""
import argparse
import collections
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "oc2"), str(HERE.parent / "om2"), str(HERE.parent / "sim")]
from machine import Build, Machine, enter  # noqa: E402
from r7pilot import KEYS  # noqa: E402
from r9pilot import Course9  # noqa: E402

LINE, STOP = 256, 259
Way = collections.namedtuple("Way", "name seen state step bad cams")
HIM = LINE + 256 + 136                                                      # his x when the camera comes to the line at a walk


def to_row(b, opl=1, noise=0, x=560):
    """a machine with round 9 played up to X on the top row"""
    m = Machine(b, opl, noise=noise)
    m.run(until=8.0)
    enter(m, 9)
    c = Course9(m, "quiet")
    c.legs = [c.lift(n, "U", "punch") for n in range(1, 8)] + [c.to(x)]
    if not c.play() or c.bad:
        raise RuntimeError(f"the row was not reached: {c.log[-3:]}")
    return m


def way(m0, name, keys, odd=0, after=70, limit=900):
    """from the row over the line: KEYS(tick, his x, the camera, his state, the machine) -> the stick; then AFTER ticks to the left"""
    m = m0.clone()
    f = m.b.far(55)
    x = m.peek("rx", 2)
    m.poke("rx", x + odd & 255, x + odd >> 8)
    seen, n, locked, how, was = [], 0, 0, None, x + odd
    m.stop_at("tk_go")
    m.stop_at("picture")
    tick, pic = m.b.g["tk_go"], m.b.g["picture"]
    while n < limit and locked < after:
        pc = m.run(4.0)
        if pc is None:
            break
        cam, x = m.peek("cam_x", 2), m.peek("rx", 2)
        if pc == pic:
            seen.append((cam, m.peek("ED_PH"), m.peek(f["m9_ask"])))
            if cam >= LINE and how is None:
                how = (m.peek("r_state"), x - was)
            locked += cam >= LINE
            continue
        if pc == tick:
            n += 1
            was = x
            m.poke("r_energy", m.peek("r_emax"))
            m.joystick(sum(KEYS[k] for k in ("L" if locked > 4 else keys(n, x, cam, m.peek("r_state"), m))))
    cams = [c for c, _, _ in seen]
    k = next((i for i, c in enumerate(cams) if c >= LINE), None)
    bad = [] if k is not None else ["the camera did not come to the line"]
    if k is not None:
        bad += [f"cam_x {c} in picture {i - k:+d}" for i, c in enumerate(cams) if i < k and c > 255 or i >= k and c != STOP]
        bad += [f"part {a}, phase {p} in picture {i - k:+d}" for i, (c, p, a) in enumerate(seen) if (a == 2) != (i >= k) or (p > 0) != (i >= k)]
    if m.notes():
        bad.append(m.notes()[:200])
    return Way(name, len(cams), *(how or (None, None)), bad, cams[max((k or 0) - 6, 0):(k or 0) + 5])


def ways(m, chance=0, some=False):
    """every way over the line from a machine on the row; SOME: one of a kind (the test's)"""
    out = []

    def walk(n, x, cam, st, q):
        return "R"
    for odd in (0, 1):
        s = "odd" if odd else "even"
        out.append(way(m, f"walking, {s}", walk, odd))
        for d in ((12,) if some else range(0, 67, 6)):
            out.append(way(m, f"a jump {d} dots before, {s}", lambda n, x, cam, st, q, d=d: "RJ" if x >= HIM - d and st == 0 and cam < LINE else "R", odd))
        for d in ((14,) if some else range(0, 31, 5)):
            def thrown(n, x, cam, st, q, d=d, done=[]):
                if x >= HIM - d and cam < LINE and not q.peek("ED_PH") and id(q) not in done:
                    done.append(id(q))
                    q.poke("r_kfrom", x - 20 & 255, x - 20 >> 8)
                    q.poke("r_knock", 32)
                return "" if id(q) in done and st == 4 else "R"
            out.append(way(m, f"thrown on {d} dots before, {s}", thrown, odd))
        for d, k in (((1, 12),) if some else ((1, 3), (2, 12), (3, 30), (5, 12), (6, 40))):
            def back(n, x, cam, st, q, d=d, k=k, left={}):
                if cam >= LINE - d:
                    left.setdefault(id(q), n + k)
                return "L" if n < left.get(id(q), 0) else "R"
            out.append(way(m, f"turned back {d} dots before for {k} ticks, {s}", back, odd))
        for d in ((2,) if some else (1, 2, 4)):
            def hit(n, x, cam, st, q, d=d, done=[]):
                if cam >= LINE - d and cam < LINE and id(q) not in done:
                    done.append(id(q))
                    q.poke("r_kfrom", x + 20 & 255, x + 20 >> 8)
                    q.poke("r_knock", 32)
                return "R"
            out.append(way(m, f"thrown back {d} dots before, {s}", hit, odd))
    for k in range(chance):
        r, now = random.Random(k), ["R", 0]

        def by_chance(n, x, cam, st, q, r=r, now=now):
            if n >= now[1]:
                now[:] = [r.choice(("R", "R", "R", "RJ", "RJ", "L", "LJ", "", "D", "A", "RA")), n + r.randint(1, 14)]
            return now[0]
        out.append(way(m, f"by chance {k}", by_chance, k & 1, limit=4000))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("prefix")
    ap.add_argument("--chance", type=int, default=0)
    ap.add_argument("--opl", type=int, default=1)
    ap.add_argument("--noise", type=int, default=0)
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    w = ways(to_row(Build(a.prefix), a.opl, a.noise), a.chance)
    bad = [q for q in w if q.bad]
    for q in (w if a.list else bad):
        print(f"{'FAULT' if q.bad else 'ok':5} {q.name}: over it in state {q.state} by a step of {q.step}, {q.seen} pictures; cam_x {' '.join(map(str, q.cams))}" + (f"; {q.bad[:3]}" if q.bad else ""))
    kinds = collections.Counter((q.state, q.step) for q in w)
    last = collections.Counter(max((c for c in q.cams if c < LINE), default=None) for q in w)
    print(f"{len(w)} ways over the line, {len(bad)} with a fault; his state and step there: {dict(kinds)}; the camera's place in the picture before: {dict(last)}")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
