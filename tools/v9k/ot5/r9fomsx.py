#!/usr/bin/env python3
"""r9fomsx.py (ot5, 2026-12-24): round 9's last fight in openMSX beside the small machine (tools/v9k/sim), by the same keys in the same ticks: tools/v9k/ot2b/r9omsx.py with a course whose
length is spent in the fight, and pictures close together there.

    r9fomsx.py gen won|lost PREFIX OUT.tcl [--every N]   won: up the tower by fists, far from ED-209 until its missiles fly, dead by a blow there; the fight, dead by the clock while it falls;
                                                         beside the kidnapper, dead by his shot; the rescue, the talk, the round's end and what comes behind it (the ending)
                                                         lost: the same first death and one more, his last: the game's end and what comes behind it
    r9fomsx.py cmp PREFIX IN.tcl OUT [--sheet P]         the frames that the emulator took, each held against the small machine's
The emulator's half is tools/v9k/om2/r7omsx.tcl, with ::r7_map 7 and ::r7_key {1 0x02}. The kidnapper's own pause comes from the R register (msx/v9k/v9ed9.asm k7_n: the arcade's random
word), which differs from machine to machine: the course gives the emulator the small machine's, in the tick behind the one that chose it."""
import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "ot2b"), str(HERE.parent / "om2"), str(HERE.parent / "ot2")]
import r7omsx  # noqa: E402
import r9pix  # noqa: E402
from r9pilot import Course9, rules  # noqa: E402

r7omsx.ROUND, r7omsx.MAP, r7omsx.PIX = 9, 7, r9pix


class Fought(Course9):
    def __init__(self, m, kind):
        self.kind = kind
        super().__init__(m, "clear" if kind == "won" else "over")
        self.rec, self.now, self.pause, self.k7n, self.lock = [], [], 0, rules(m.b)["k7_n"], None
        poke, stick = m.poke, m.joystick

        def note(a, *v):
            a = m.b.g[a] if isinstance(a, str) else a
            self.now += [(a + i, x) for i, x in enumerate(v)]
            poke(a, *v)

        def keys(j):
            self.rec.append((self.x, self.y, self.st, self.cam, j, self.now))
            self.now = []
            stick(j)
        m.poke, m.joystick = note, keys

    def step(self):
        if self.ed:
            self.lock = self.lock or self.n
            n = self.m.peek(self.k7n)
            if n not in (self.pause, self.pause - 1 & 255):                 # (chosen anew: it counts down, and is FFh while he does not wait)
                self.m.poke(self.k7n, n)
            self.pause = n
        return super().step()

    def way(self, mode):
        def die(what=None, lives=3):
            leg, new = self.die(what), [True]

            def one(t):
                if new:
                    new.clear()
                    self.seen["back"] = self.seen["dying"] = self.seen["wait"] = 0
                    self.m.poke("lives", lives)
                return leg(t)
            return one
        up = [self.lift(n, "U", "punch") for n in range(1, 8)] + [self.to_boss("punch"), self.to(560), self.stand(150)]
        if self.kind == "lost":
            return up + [die(lives=2), self.stand(60), die(lives=1)]
        return up + [die(), self.fight_till(lambda: self.e5 and self.e5.die > 4), die("time"), self.fight, self.to(850, "walk"), self.stand(6, "R"), die(), self.rescue]


def gen(kind, prefix, out, every):
    m = r7omsx.Machine(r7omsx.Build(prefix), 1)
    m.run(until=8.0)
    r7omsx.enter(m, 9)
    c = Fought(m, kind)
    ok = c.play()
    rec = c.rec[:c.n - 12]                                                 # (behind the round's last tick there is none: what the emulator shows then is counted from twelve before)
    dead = [n for n in range(1, len(rec)) if rec[n - 1][2] == 6 and rec[n][2] != 6]
    shots = sorted(set(range(c.lock - 8, len(rec), every)) | {n + k for n in dead for k in (-60, -30, 2) if 0 < n + k <= len(rec)})
    rows = "\n".join("{%d %d %d %d %d {%s}}" % (*r[:5], " ".join(f"{a} {v}" for a, v in r[5])) for r in rec)
    Path(out).write_text(f"set ::r7_t {{\n{rows}\n}}\nset ::r7_s {{{' '.join(map(str, shots))}}}\nset ::r7_w {{{' '.join(map(str, dead))}}}\n")
    print(f"{out}: {len(rec)} ticks, {'to the end' if ok else 'NOT TO THE END'}, {len(dead)} deaths with a new life (at {dead}), {len(shots)} pictures; {'; '.join(c.log[-14:])}")
    return not (ok and len(dead) == (3 if kind == "won" else 1)) or bool(m.notes())


def behind(prefix, rec, out, seconds=16.0):
    """the frames that the emulator took in the seconds after the course's last tick (the round's last ticks and the ending, or the game's end and the front): each must be one that the small
    machine shows in those seconds too, by the same keys"""
    sys.path[:0] = [str(HERE.parent / "ote")]
    import numpy as np
    from oterun import Film
    from shot import frame
    course = r7omsx.read(rec)[0]
    shots = {q.stem: r7omsx.mark(r7omsx.rgb(frame(str(q)[:-6])[0]).astype(np.uint16)) for q in sorted(out.glob("a*.v9r13"))}
    m = r7omsx.Machine(r7omsx.Build(prefix), int("moonsound" in out.name))
    m.run(until=8.0)
    r7omsx.enter(m, 9)
    m.stop_at("tk_go")
    for (_, _, _, _, j), pk in course:
        assert m.run(12.0) is not None
        for a, v in zip(pk[::2], pk[1::2]):
            m.poke(a, v)
        m.joystick(j)
    m.go_on("tk_go")
    m.joystick(0)
    film, seen, n = Film(m), {}, 0
    while n < seconds * 60:
        for p in film.run(0.5)[1]:
            n += 1
            seen.setdefault(r7omsx.mark(p), n)
    late = [k for k, v in shots.items() if v not in seen]
    at = [seen.get(v) for v in shots.values()]
    print(f"   behind the course: {len(shots) - len(late)} of {len(shots)} pictures are the small machine's, of its frames {at}" + (f"; not: {late}" if late else ""))
    return bool(late)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="what", required=True)
    g, c = sub.add_parser("gen"), sub.add_parser("cmp")
    g.add_argument("kind", choices=("won", "lost"))
    for q in (g, c):
        q.add_argument("prefix")
        q.add_argument("rec", type=Path)
    g.add_argument("--every", type=int, default=12)
    c.add_argument("out", type=Path)
    c.add_argument("--sheet", type=Path)
    z = ap.parse_args()
    if z.what == "gen":
        return gen(z.kind, z.prefix, z.rec, z.every)
    a = r7omsx.cmp(z.prefix, z.rec, z.out, z.sheet)
    return behind(z.prefix, z.rec, z.out) or a


if __name__ == "__main__":
    sys.exit(main())
