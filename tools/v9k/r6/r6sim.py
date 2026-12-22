#!/usr/bin/env python3
"""r6sim.py PREFIX [--from5] [--emax N] [--all] [--out DIR] (r6, 2026-12-22): the second shooting range (round 6) in the small machine of tools/v9k/sim, from its first text to what comes
after it, with nobody at the keys. PREFIX: a build with D4 and its label files.

--from5: by play from round 5, whose end is set as msx/far3.asm x_map_end sets it (STAGE CLEAR, the closing, its text, 40,000 points); else by the 6 key at START.
--emax N: the maximum of energy he brings (40 a new game's, 60 after a perfect first range). --all: every target counted as hit, the maximum then goes up by 20 (tools/v9k/r6/max80.lua
does the same in MAME). --out DIR: a PNG of each state's picture, in the colours of that moment: the range's two changes by the line
(msx/v9k/v9bonus.asm) are not in it, so its upper part may stand in the lower part's colours. For the picture as shown: tools/v9k/bn2/shot.py on openMSX's.

Told: a line a state: the time, the state, TIME, the energy, its maximum, the score, and the bottom line's cells (layer A's names of row 25, the pattern numbers)."""
import argparse
import ctypes as C
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sim"))
from machine import KEY, Build, Machine, clear, enter, png, press  # noqa: E402


class Range:
    """a machine in the range, and what its rules' variables say"""

    def __init__(self, build, from5=False, emax=40, energy=None, hit_all=False, opl=1):
        self.b, self.f9, self.m = build, build.far(9), Machine(build, opl=opl)
        m = self.m
        self.bank9, self.all = build.g["FAR9_BANK"], hit_all
        self.log, self.at = [], {}
        m.run(until=34.0)                                                   # (the title stands)
        self.carry = emax, emax if energy is None else energy
        if from5:
            enter(m, 5)
            self.until(lambda: m.peek("st_map") == 3 and m.peek("t_run") == 1, 40, "round 5's play")
            m.run(1.0)
            clear(m)
            self.until(lambda: m.peek("st_map") == 0xFF, 60, "round 6")
        else:                                                               # (the 6 key held till the start has read it; st_round comes with the range itself)
            m.key(*KEY[6], True)
            press(m)
            self.until(lambda: m.peek(build.g["st_carry"] + 5) == 6, 60, "round 6")
            m.key(*KEY[6], False)

    def until(self, f, sec, what, step=0.01):
        end = self.m.t + sec
        while not f():
            if self.m.t > end:
                raise RuntimeError(f"no {what} in {sec} s: st_round {self.m.peek('st_round')}, st_map {self.m.peek('st_map')}")
            self.m.run(step)
        return self.m.t

    def v(self, name, n=1):
        return self.m.peek(self.f9[name], n)

    def score(self):
        return int("%02x%02x%02x%02x" % tuple(self.m.peek(self.b.g["score"] + i) for i in range(4)))

    def row(self, r=25):
        """layer A's names of a row as the V9990 holds them: the numbers from B9_AH's page on (0 the empty cell)"""
        v = C.cast(self.m.L.m_ptr(self.m.m, 2), C.POINTER(C.c_uint8))
        a = 0x7C000 + r * 128
        return [(v[a + 2 * c] | v[a + 2 * c + 1] << 8) - 1024 for c in range(32)]

    def note(self, what):
        self.log.append((round(self.m.t, 3), what, self.v("bn_t"), self.v("bn_en"), self.v("bn_max"), self.score(), self.row()))
        self.at[what] = len(self.log) - 1, self.m.picture()

    def play(self):
        """to the range's end: a note at each new state, then the rating and what comes after it"""
        m, f9 = self.m, self.f9
        m.stop_at(f9["bn_init"], self.bank9)
        m.stop_at(f9["bn_over"], self.bank9)
        m.stop_at(f9["bn_next"], self.bank9)
        assert m.run(sec=20) == f9["bn_init"], "the range never came"
        m.poke("r_emax", self.carry[0])                                     # what he brings (msx/far9.asm bn_init reads them now)
        m.poke("r_energy", self.carry[1])
        last = None
        while True:
            pc = m.run(1 / 60)
            if pc == f9["bn_over"]:
                break
            st = self.v("bn_st"), self.v("bn_sub")
            if self.all and st == (2, 1):
                m.poke(f9["bn_nh"], *(m.peek(f9["bn_np"] + i) for i in (0, 1)))
            if st != last:
                last = st
                m.run(3 / 60)
                self.note("%d.%d" % st)
        self.note("over")
        assert m.run(sec=20) == f9["bn_next"], "the rating never ended"
        self.note("next")
        return self


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("prefix")
    ap.add_argument("--from5", action="store_true")
    ap.add_argument("--emax", type=int, default=40)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--out")
    a = ap.parse_args()
    r = Range(Build(a.prefix), a.from5, a.emax, None if not a.all else 24, a.all).play()
    m = r.m
    fr = {n: m.peek(n) for n in ("st_round", "st_map")}
    m.run(6.0)
    r.note("after")
    for t, what, tm, en, mx, sc, row in r.log:
        print(f"{t:8.3f} {what:6s} TIME {tm:3d} energy {en:3d}/{mx:3d} score {sc:8d} row 25: {' '.join('%d' % c if c else '.' for c in row)}")
    print("at the rating's end:", fr, "| six seconds on: st_round", m.peek("st_round"), "st_map", m.peek("st_map"), "front_mode", m.peek("front_mode"))
    print("noted:", m.notes()[:400] or "nothing")
    if a.out:
        Path(a.out).mkdir(parents=True, exist_ok=True)
        for what, (i, pic) in r.at.items():
            png(Path(a.out) / f"{i:02d}_{what}.png", pic)


if __name__ == "__main__":
    main()
