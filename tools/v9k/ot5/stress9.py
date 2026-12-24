#!/usr/bin/env python3
"""stress9.py PREFIX KIND... [--every N] [--part I/N] [--opl 0|1] [--slow N] [--noise N] [--games N] [--from T] [--to T] [--bad OUT.png] [--show N] (ot5, 2026-12-24): round 9's last fight where
no recording goes, each picture of it held dot by dot by tools/v9k/ot2b/r9pix.py, frames in a row, and the machine's own notes (a write that the V9990 or the OPL4 may lose).

One game is played by tools/v9k/ot2/r9pilot.py's way `clear` from the round's start to its end; at every N-th tick from ten ticks before the boss point on it is copied as it stands,
and each copy goes its own way (KIND):
- die: he dies there: by the clock on odd copies, by the next blow on even ones (after 200 ticks without one by the clock), standing, crouched, walking or in a jump, the window closes and opens, and 90 ticks
  of his new life;
- live: the same, and then the fight and the rescue to the round's end;
- f5: the cheat build's key, to the round's end;
- chance: GAMES copies of the boss point's tick: 600 ticks by chance (the seed is the game's number: through ED-209, jumps, crouches, every aim, blows; its energy is kept up), then the fight, the
  way to the row's end and 200 ticks by chance beside the two men, the rescue.
What each copy met is told in sums, and every picture that is wrong."""
import argparse
import collections
import copy
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "ot2b")]
import r9pix  # noqa: E402
from r9pilot import Course9  # noqa: E402

AIM = ("LA", "RA", "UA", "ULA", "URA", "DA", "DLA", "DRA")


class Base(r9pix.Check):
    """the game that is copied"""
    every, first, last, copies = 7, 0, 10 ** 6, ()

    def poke(self, m, n):
        r = super().poke(m, n)
        if self.lock is None and not self.copies and self.first and n < self.first:
            return r
        ed = m.peek("ED_PH") or m.peek("cam_x", 2) + 256 >= 495 and m.peek("cam_y", 2) == 256
        if ed and self.first <= n <= self.last and not n % self.every:
            c = m.clone()
            for a in list(c.br):
                c.go_on(a)
            self.copies.append((n, c, copy.deepcopy(self.made), None if self.lock is None else self.lock - n))
        return r


class Copy(r9pix.Check):
    """one copy's pictures"""
    had = {}, None

    def begin(self, *a):
        super().begin(*a)
        self.made, self.lock = self.had
        for k in ("seen", "arn", "lost", "tint", "err"):
            setattr(self, k, collections.Counter())
        self.first, self.nwin, self.tints = {}, [], []

    def arrive(self, m):
        pass


class Way(Course9):
    def __init__(self, m, mode, fill=True, seed=0, clock=False, **k):
        self.seed, self.clock, self.r, self.keys, self.until, self.did = seed, clock, random.Random(seed), "", 0, collections.Counter()
        self.air = ("", "LJ", "J", "RJ", "D", "R", "L")[seed // 2 % 7]       # (what he does until he dies)
        super().__init__(m, mode, True)

    def way(self, mode):
        if mode == "f5":
            return [self.f5()]
        if mode == "chance":
            return [self.melee(600), self.fight, self.beside(200), self.rescue]
        return [self.killed] + ([self.on, self.fight, self.rescue] if mode == "live" else [])

    def on(self, t):
        self.fill = True
        return None

    def killed(self, t):
        m, s = self.m, self.seen
        if s["back"]:
            s["back"] += 1
            return None if s["back"] > 90 else ""
        if s["dying"]:
            if self.st != 6 and not m.peek("flow"):
                s["back"], self.fill = 1, True
            return ""
        s["wait"] += 1
        if self.st == 6:
            s["dying"], self.fill = 1, False
            self.when = (self.n, "clock" if self.clock else "blow", f"ED-209 {self.on5}", f"action {self.e5.act}" if self.e5 else "", f"dying {self.e5.die}" if self.e5 and self.e5.die else "", f"{self.flying} missiles",
                         f"kidnapper {self.kid.act if self.kid else '-'}", f"end {self.kid.end if self.kid else '-'}")
            return ""
        if self.kid and self.kid.end:                                       # (the clock stands from the kidnapper's end on, and nobody is left who could: he lives)
            self.when = (self.n, "nobody can kill him", f"end {self.kid.end}")
            return None
        if self.clock or s["wait"] > 200:
            self.fill, self.clock = False, True
            m.poke("t_min", 0)
            m.poke("t_sec", 1)
            m.poke("t_sub", 1)
        else:
            self.fill = False
            if m.peek("r_energy"):                                          # (at 0 he is dead already: he stays it)
                m.poke("r_energy", 1)
        if s["wait"] > 600:
            self.bad = True
            return None
        return self.air if self.n % 24 < 6 else self.air.replace("J", "")

    def by_chance(self):
        r = self.r
        if self.n < self.until:
            return self.keys if "A" not in self.keys or self.n % 4 < 2 else self.keys.replace("A", "")
        w = r.random()
        if w < 0.45:
            self.keys, k = r.choice(AIM), r.randint(8, 40)
        elif w < 0.6 and self.e5:                                           # into him or through him
            self.keys = "R" if self.x < self.e5.x else "L"
            k = min(90, abs(self.x - self.e5.x) // 2 + r.randint(1, 30))
        else:
            self.keys, k = r.choice(("L", "R", "LJ", "RJ", "J", "D", "", "B", "LB", "RB")), r.randint(2, 40)
        self.keys = "".join(c for c in self.keys if c in "LRUDAJ")
        self.until = self.n + k
        return self.keys

    def melee(self, long):
        def leg(t):
            self.did["ticks"] += 1
            if self.did["ticks"] >= long:
                return None
            if self.on5 == 2 and self.e5 and self.e5.hp < 12 and not self.e5.die:
                self.m.poke(self.f55["e5_hp"], 60)
            self.did["missiles"] = max(self.did["missiles"], self.flying)
            return self.by_chance()
        return leg

    def beside(self, long):
        def leg(t):
            self.did["there"] += 1
            return None if self.did["there"] >= long or self.kid.act >= 9 else self.by_chance()
        return leg


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prefix")
    ap.add_argument("kinds", nargs="+", choices=("die", "live", "f5", "chance"))
    for k, v in (("every", 7), ("opl", 1), ("slow", 0), ("noise", 0), ("games", 20), ("from", 0), ("to", 10 ** 6), ("show", 6), ("seed", 0)):
        ap.add_argument("--" + k, type=int, default=v, dest="a" if k == "from" else "b" if k == "to" else k)
    ap.add_argument("--part", default="0/1")
    ap.add_argument("--far", action="store_true", help="the game that is copied: he stands far from ED-209 for 900 ticks, where its missiles come")
    ap.add_argument("--bad", type=Path)
    z = ap.parse_args()
    i, n = map(int, z.part.split("/"))
    base = Base(z.prefix)
    base.slow, base.copies, base.first, base.last = z.slow, [], z.a, z.b
    base.every = z.every if z.kinds != ["chance"] else 1


    class Upto(Course9):
        def way(self, mode):
            return [self.lift(k, "U", "punch") for k in range(1, 8)] + [self.to_boss("punch")] + ([self.to(560), self.stand(900)] if z.far else [])
    if z.far:
        base.course("quiet", a=10 ** 6, noise=z.noise, opl=z.opl, pilot=Upto)
    elif z.kinds == ["chance"]:
        base.last = 1
        base.course("quiet", a=10 ** 6, noise=z.noise, opl=z.opl, pilot=Upto)
        m = base.lg.m
        for a in list(m.br):
            m.go_on(a)
        base.copies = [(base.lg.n, m, copy.deepcopy(base.made), None if base.lock is None else base.lock - base.lg.n)]
    else:
        base.course("clear", a=10 ** 6, noise=z.noise, opl=z.opl)
    if base.lg.notes:
        print("the game that is copied:", base.lg.notes[:300])
    c, fail = Copy(z.prefix), 0
    for kind in z.kinds:
        jobs = [(q, z.seed + g) for g in range(z.games) for q in base.copies[:1]] if kind == "chance" else [(q, k) for k, q in enumerate(base.copies)]
        jobs = jobs[i::n]
        tot, seen, lost, wrong, met = collections.Counter(), collections.Counter(), collections.Counter(), [], collections.Counter()
        for (at, m, made, lock), k in jobs:
            c.had, ways = (copy.deepcopy(made), lock), []

            def pilot(m, mode, fill=True):
                ways.append(Way(m, mode, seed=k, clock=k % 2 == 1))
                return ways[-1]
            try:
                c.course(kind, bad=8 if z.bad else 0, pilot=pilot, machine=m.clone())
                end = c.lg.end
            except (RuntimeError, AssertionError) as e:
                c.lg = r9pix.r7pix.r7cmp.Log()
                c.lg.notes, c.lg.end, end = "", "", str(e)
                c.err[f"a fault: {str(e)[:200]}"] += 1
            w = ways[-1]
            bad = [q for q in c.res if q[3]]
            known = [q for q in bad if q[8].startswith("x 113-14") and q[8].endswith("y 16-30")]          # (the clock's red pen in the picture in which the pilot sets the clock: r9pix.py's known one)
            bad = [q for q in bad if q not in known]
            tot.update({"copies": 1, "pictures": len(c.res), "frames": sum(q[5] for q in c.res), "wrong": len(bad), "the clock's": len(known), "over 16": sum(q[7] > 16 for q in c.res), "round over": bool(getattr(w, "ended", 0))})
            seen.update(c.seen)
            lost.update(c.lost)
            when = getattr(w, "when", ())
            met.update(when[1:] or [end[-60:]] if kind != "chance" else [f"{w.did['missiles']} missiles at once"])
            if bad or c.err or c.lg.notes or w.bad:
                wrong.append((at, k, when, [(q[1], q[2], q[3], q[8]) for q in bad[:3]], dict(c.err), {k: v[:1] for k, v in c.first.items()}, c.lg.notes[:200], end[-200:] if w.bad else ""))
                if z.bad and c.sheet:
                    r9pix.r7pix.sheet(c.sheet, z.bad.with_name(f"{z.bad.stem}_{kind}{at}_{k}.png"))
        fail += len(wrong)
        print(f"{kind}, part {z.part}, opl {z.opl}, slow {z.slow}, noise {z.noise}: {dict(tot)}; {len(wrong)} copies with a fault")
        for q in wrong[:z.show]:
            print("   ", str(q)[:900])
        print("  met:", dict(sorted(met.items(), key=str)))
        print("  past a line's 16th:", dict(lost))
        print("  seen:", {k: v for k, v in sorted(seen.items()) if v})
        sys.stdout.flush()
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
