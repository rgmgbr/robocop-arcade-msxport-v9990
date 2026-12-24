#!/usr/bin/env python3
"""winview.py PREFIX ROUND... [--opl 0|1] [--slow N] [--phases 33] [--at S S...] [--fight N] [--course over|clear] [--beside PREFIX2] [--show N] (ot5, 2026-12-24): layer A's change of view in the windows of rounds 4
to 9 (msx/v9k/v9winv.asm), and what a player sees of it, wherever the two chips' frames stand to each other.

At S seconds into the round he loses a life by the clock, once for each of PHASES places of the V9990's frame against the V9958's (262 lines / PHASES apart): the window closes over the old life and
opens over the new one. --fight N: at N moments of rounds 8's and 9's last fight instead (the pilots' way `clear`). Told for each round:
- late: deaths in which a scroll (R#17 to R#24) is written with the display on and not on lines 212 to 233, from the VI to the frame's start (docs/HW_V9990.md rule 8);
- wrong: deaths in which a picture shown around a window's change of view is neither the one before it nor the one after it. The machine takes a Y scroll as openMSX does (machine.py latched());
- frames from the closing's begin to the first tick of the new life, how many deaths each. --beside: the same deaths on another build: how many have another length, and each frame of the two
  windows against that build's. A death in which only the other build is wrong is told apart. In the others a frame that differs is looked at dot by dot: `rows` are deaths in which it is nothing
  but dots of one line or two, each of them the frame before's or the frame after's in both builds (the V9990 is filling a row there as the beam passes: a few microseconds of the program decide
  where the beam meets it, in the old build as in the new); `else` are all others, and must be none.
--course: whole courses from the round's start, once for each place, in place of the deaths: `over` the round's opening, every life lost by the clock, the game over and the front again; `clear`
(a cheat build) the opening, the F5 key, the round's end with its texts, the next round's opening. Every frame of the course is held against the other build's, up to the first tick that comes
in another frame there: `parted` (behind a window the program meets the edge of a frame a few microseconds elsewhere, and from there on the crowd's own chance goes another way).
Rounds 1 and 2 have windows of their own (the last column's banks): the first two figures hold for them too. Exit 1 when a death is late or wrong, or not the other build's."""
import argparse
import collections
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / d) for d in ("ot2", "oc2", "om2", "ote", "sim")]
import machine  # noqa: E402
import numpy as np  # noqa: E402
from oterun import Film  # noqa: E402

SCROLLS, SPOT = range(17, 25), (0x1C20, 0x1C48)                              # (msx/v9k/v9ram4.inc M4_SW)


def bases(b, rnd, opl, slow, at, fight):
    """the game copied at each moment"""
    m = machine.Machine(b, opl, slow=slow)
    m.run(until=8.0)
    machine.enter(m, rnd)
    if fight:
        from r8pilot import Course8
        from r9pilot import Course9
        out = []

        class Upto(Course9 if rnd == 9 else Course8):
            there = 0

            def step(self):
                if self.m.peek("ED_PH"):
                    self.there += 1
                    if self.there % 23 == 5:
                        out.append(self.m.clone())
                return super().step() if len(out) < fight else None
        Upto(m, "clear").play()
        for c in out:
            for a in list(c.br):
                c.go_on(a)
        return out
    end = m.t + 40
    while not m.peek("t_run") and m.t < end:
        m.run(0.05)
    t0, out = m.t, []
    for s in at:
        m.run(until=t0 + s)
        out.append(m.clone())
    return out


def windows(c, seconds=7.0):
    """C, a game about to lose a life: ([(frame, line, the bank or RAM) of each late write], [(frame, line) of each change of view whose pictures are wrong], how many changes, frames from the
    closing's begin to the new life's first tick, their pictures' sums, the first one's number)"""
    c.L.m_set(c.m, 9, 0)
    c.L.m_set(c.m, 4, 1)
    c.latched()
    c.poke("t_min", 0)
    c.poke("t_sec", 1)
    c.poke("t_sub", 1)
    end, last, begin = c.t + seconds, None, None
    c.stop_at("tk_go")
    was = c.L.m_get(c.m, 7)
    while c.t < end:                                                        # (the closing and the opening hold the ticks for more than a second each)
        if c.run(until=end) is None:
            break
        now = c.L.m_get(c.m, 7)
        if now - was > 100:
            begin, last = was, now
            break
        was = now
    c.go_on("tk_go")
    c.run(0.2)
    ev, fr = c.events(), c.frames()
    h, late, wrong, seen = {int(n): int(x) for n, x in zip(fr["n"], fr["h"])}, [], [], set()
    on = next((not int(b) >> 7 for a, b, k in zip(ev["a"], ev["b"], ev["kind"]) if a == 8 and k == ord("R")), True)       # (the copy may be amid another life's end, the display off)
    for e in ev[ev["kind"] == ord("R")]:
        a, line, f, pc = int(e["a"]), int(e["line"]), int(e["frame"]), int(e["pc"])
        if a == 8:
            on = int(e["b"]) >> 7
        if a not in SCROLLS or not on:
            continue
        if not 212 <= line < 234:
            late.append((f, line, int(e["bk"]) if pc >= 0xA000 else hex(pc)))
        if (pc >= 0x4000 or SPOT[0] <= pc < SPOT[1]) and f not in seen:
            seen.add(f)
            n = f + (line >= 212)
            if any(h.get(k) not in (h.get(n - 1), h.get(n + 2)) for k in (n, n + 1)):
                wrong.append((f, line))
    return late, wrong, len(seen), None if last is None else last - begin, [] if last is None else [h.get(n) for n in range(begin, last + 1)], begin


def dying(had, slow, k, phases):
    """a copy of HAD at the K-th place of the two chips' frames"""
    c = had.clone()
    c.L.m_set(c.m, 12, slow)
    c.shift(k * 262 // phases)
    c.run(0.1)
    return c


def film(c, to):
    """C's death again: {number: the frame as it is drawn}, up to number TO"""
    c.latched()
    c.poke("t_min", 0)
    c.poke("t_sec", 1)
    c.poke("t_sub", 1)
    f, out = Film(c), {}
    while f.at <= to:
        n = f.at
        for k, p in enumerate(f.run(0.5)[1]):
            out[n + k] = p
    return out


def one_row(a, b, i, j):
    """frame I of the film A and frame J of B: (their dots that differ, are they of two lines at the most, each of them the frame before's or after's in both?)"""
    d = a[i] != b[j]
    if not d.any():
        return 0, True
    ok = np.unique(np.nonzero(d)[0]).size <= 2
    for f, n in ((a, i), (b, j)):
        ok = ok and bool(((f[n] == f[n - 1]) | (f[n] == f[n + 1]))[d].all())
    return int(d.sum()), ok


def play(c, what, rnd, run):
    """the course WHAT of round RND; RUN(sec) runs C on"""
    machine.enter(c, rnd)
    end, since, key = c.t + 60, None, None
    while c.t < end:
        run(0.25)
        if key and c.t > key + 0.4:
            c.key(7, 1, False)
        if not c.peek("t_run") or c.peek("V9_HOLD"):                        # (the round's set-up, a window, a text)
            since = None
            continue
        since = since or c.t
        if c.t - since > 1.4 and what == "over":
            c.poke("t_min", 0)
            c.poke("t_sec", 1)
            c.poke("t_sub", 1)
            since, end = c.t + 2, c.t + 24
        elif c.t - since > 1.4 and not key:
            c.key(7, 1, True)
            key, end = c.t, c.t + 26


def course(had, what, rnd, slow, k, phases):
    """(late, and wrong: the first frame behind a change of view is neither the one before it nor the one after; how many changes of view; {number: the frame's sum}; the frame of each tick). Of
    the windows' own code alone (msx/v9k/v9shut4.asm, v9winv.asm): the front behind the game over scrolls by its own"""
    c, h, late, views, on, ticks = dying(had, slow, k, phases), {}, [], {}, [None], []
    own = [had.b.far(n)[f"FAR{n}_BANK"] for n in (37, 58)]
    c.latched()
    c.L.m_set(c.m, 4, 1)

    def run(sec):
        c.L.m_set(c.m, 9, 0)
        end = c.t + sec
        c.stop_at("tk_go")
        while c.run(until=end) is not None:
            ticks.append(c.L.m_get(c.m, 7))
        c.go_on("tk_go")
        fr, ev = c.frames(), c.events()
        h.update((int(n), int(x)) for n, x in zip(fr["n"], fr["h"]))
        for e in ev[ev["kind"] == ord("R")]:
            a, line, f, pc = int(e["a"]), int(e["line"]), int(e["frame"]), int(e["pc"])
            if a == 8:
                on[0] = int(e["b"]) >> 7
            if a in SCROLLS and on[0] and (SPOT[0] <= pc < SPOT[1] or pc >= 0xA000 and int(e["bk"]) in own):       # (the round's set-up switches the display off first)
                if not 212 <= line < 234:
                    late.append((f, line, int(e["bk"]) if pc >= 0xA000 else hex(pc)))
                views.setdefault(f, line)
    play(c, what, rnd, run)
    around = [(f, line, f + (line >= 212)) for f, line in views.items()]
    return late, [(f, line) for f, line, n in around if h.get(n) not in (h.get(n - 1), h.get(n + 1))], len(views), h, ticks


def filmed(had, what, rnd, slow, k, phases, want):
    """the course again: {number: the frame}, of the numbers WANT"""
    c, f, out = dying(had, slow, k, phases), [], {}
    c.latched()

    def run(sec):
        f[:] = f or [Film(c)]
        n = f[0].at
        out.update((n + i, p) for i, p in enumerate(f[0].run(sec)[1]) if n + i in want)
    play(c, what, rnd, run)
    return out


def courses(z, rnd, one, other):
    """--course: how many faults"""
    tot, told = collections.Counter(), []
    front = [machine.Machine(b, z.opl, slow=z.slow) for b in (one, other) if b]
    for m in front:
        m.run(until=8.0)
    for k in range(z.phases):
        a = course(front[0], z.course, rnd, z.slow, k, z.phases)
        tot.update({"courses": 1, "frames": len(a[3]), "changes of view": a[2], "late": bool(a[0]), "wrong": bool(a[1])})
        if a[0] or a[1]:
            told.append((k, a[0][:3], a[1][:3]))
        if not other:
            continue
        c = course(front[1], z.course, rnd, z.slow, k, z.phases)
        his = {q for f, _ in c[1] for q in range(f - 1, f + 5)}
        i = next((i for i, (x, y) in enumerate(zip(a[4], c[4])) if x != y), None)
        to = min(a[4][i], c[4][i]) if i is not None else 1 << 30
        off = [n for n in a[3] if n < to and a[3][n] != c[3].get(n)]
        tot.update({"the other's late": bool(c[0]), "the other's wrong": bool(c[1]), "held": sum(n < to for n in a[3]), "where the other is wrong": sum(n in his for n in off)})
        if i is not None:
            tot["parted"] += 1
            told.append((k, "parted", "a tick at", a[4][i], c[4][i], "the one before it at", a[4][i - 1]))
        off = [n for n in off if n not in his]
        look = {q for n in off[:60] for q in (n - 1, n, n + 1)}
        fa, fc = (filmed(m, z.course, rnd, z.slow, k, z.phases, look) for m in front) if off else ({}, {})
        for n in off[:60]:
            d, ok = one_row(fa, fc, n, n)
            tot["rows" if ok else "else"] += 1
            if not ok:
                told.append((k, n, d))
        tot["else"] += len(off[60:])
    print(f"round {rnd}, {z.course}, opl {z.opl}, slow {z.slow}: {dict(tot)} {told[:6]}")
    return tot["late"] + tot["wrong"] + tot["else"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prefix")
    ap.add_argument("rounds", nargs="+", type=int)
    for k, v in (("opl", 1), ("slow", 0), ("phases", 33), ("fight", 0), ("show", 0)):
        ap.add_argument("--" + k, type=int, default=v)
    ap.add_argument("--at", nargs="+", type=float, default=[4, 5, 7, 11, 15, 19])
    ap.add_argument("--beside")
    ap.add_argument("--course", choices=("over", "clear"))
    z, bad = ap.parse_args(), 0
    one, other = machine.Build(z.prefix), z.beside and machine.Build(z.beside)
    for rnd in z.rounds:
        if z.course:
            bad += courses(z, rnd, one, other)
            sys.stdout.flush()
            continue
        arg = (rnd, z.opl, z.slow, z.at, z.fight)
        had = bases(one, *arg)
        got = [windows(dying(m, z.slow, k, z.phases)) for m in had for k in range(z.phases)]
        late, wrong = sum(bool(q[0]) for q in got), sum(bool(q[1]) for q in got)
        who = collections.Counter(w for q in got for *_, w in q[0])
        long = collections.Counter(q[3] for q in got)
        print(f"round {rnd}{', the fight' if z.fight else ''}, opl {z.opl}, slow {z.slow}: {len(got)} deaths, {sum(q[2] for q in got)} changes of view with the display on; late {late}, wrong {wrong}; "
              f"frames without a tick {dict(sorted(long.items(), key=str))}; late by {dict(who.most_common(4))}")
        for q in [q for q in got if q[1]][:z.show]:
            print("   ", q)
        if z.beside:
            old = bases(other, *arg)
            two = [windows(dying(m, z.slow, k, z.phases)) for m in old for k in range(z.phases)]
            n = [(a[3], c[3], z.at[q // z.phases] if not z.fight else q // z.phases, q % z.phases) for q, (a, c) in enumerate(zip(got, two)) if a[3] != c[3]]
            rows, rest, his, dots = 0, [], 0, collections.Counter()
            for q, (a, c) in enumerate(zip(got, two)):
                off = [i for i, (x, y) in enumerate(zip(a[4], c[4])) if x != y]
                if off and c[1]:
                    his += 1
                elif off:
                    m, k = divmod(q, z.phases)
                    fa, fc = (film(dying(h[m], z.slow, k, z.phases), e[5] + max(off) + 1) for h, e in ((had, a), (old, c)))
                    r = [one_row(fa, fc, a[5] + i, c[5] + i) for i in off]
                    dots.update(x for x, _ in r)
                    rows += all(ok for _, ok in r)
                    rest += [(z.at[m] if not z.fight else m, k, i, x) for i, (x, ok) in zip(off, r) if not ok]
            print(f"    beside {z.beside}: late {sum(bool(q[0]) for q in two)}, wrong {sum(bool(q[1]) for q in two)}; {len(n)} deaths of another length {n}; "
                  f"{sum(len(a[4]) for a in got)} frames of the windows held together: {his} deaths differ where the other is wrong, rows {rows} (frames by dots {dict(sorted(dots.items()))}), "
                  f"else {len({x[:2] for x in rest})} {rest[:6]}")
            bad += len(n) + len(rest)
        sys.stdout.flush()
        bad += late + wrong
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
