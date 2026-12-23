#!/usr/bin/env python3
"""fightblank.py PREFIX RUN... [--from A] [--to B] [--opl 0|1] [--drift D] [--noise N] [--narrow L] [--die] (oc5, 2026-12-23): the two big robots' names in the V9990, picture by picture, and what they
take of the blank and of the main program's time.

RUN: a MAME run (tools/v9k/oc2b/r8pix.py's), played by its keys; from tick A on the two chips' frames slip past one another by D lines a tick, so that the V9958's interrupts come at every place of the blank.
In every picture whose layer A is the robots':
  the names   as msx/v9k/v9boss8.asm m8_rob begins, the rules' bytes give both robots (robpix.py); when the blank of that picture has sent the rows (h8_end) the rows 45-59 of layer A's
              table, all 64 columns, on the window or not, hold oc3's names of the two and nothing else. A robot that waits (b8_k's fourth byte) has the names it had, whole; it has not waited
              in the picture before, and the other one has gone in this one
  the blank   the V9990's line as h8_nam begins and as it is over (the picture's last line is 211, the next one's first is 262), with the sprites that the table before it had
  the time    of m8_rob, interrupts and all
--narrow L: the blank is told to have L lines for names (m8_left), so that one of the two has to wait more often than it does."""
import argparse
import collections
import ctypes as C
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / d) for d in ("sim", "oc4", "oc2b")]
import r8pix  # noqa: E402
import r8cmp  # noqa: E402

ROWS = slice(45, 60)
NPIC = 0x3902                                                                       # (msx/v9k/v9ram.inc: the pictures built)


class Blank(r8pix.Check):
    def measure(self, run, a=1, b=None, opl=0, drift=0.0, noise=0, narrow=None, spoil=None, die=False, late=0):
        S, F = self.build.far(50), self.build.far(53)
        self.seen, self.pics, self.wrong, self.waited, self.far = collections.Counter(), [], [], [], 0
        now, shown, state = {}, [None, None], {"n": 0, "waited": [0, 0]}
        ours = lambda m: m.peek(S["H8_ROB"]) == 0xC3 and m.peek(S["M8_SEND"], 2) == 0xB77E and m.peek("st_map") == 6                # (the pictures' page 0, not the rules')  # noqa: E731

        def line(m):
            n = m.L.m_get(m.m, 6)
            return n if n >= 200 else n + 262

        class Now:                                                                  # (the memory as it stands)
            pass

        def made(m):
            q = Now()
            q.b, q.w = m.peek, lambda a: m.peek(a, 2)
            if narrow is not None:
                m.poke(S["m8_left"], narrow)
            now.clear()
            now.update(t=m.t, robots=self.robots(q), empty=m.peek(S["m8_vp"]) != 0, room=m.peek(S["m8_left"]), cy=m.peek("cam_y", 2), queue=m.peek(S["m8_qp"], 2) - S["M8_NQ"])
            return False

        def done(m):
            if "t" not in now:
                return False
            now["us"] = (m.t - now.pop("t")) * 1e6
            if now["empty"]:
                shown[:] = [None, None]
            wait = [m.peek(F["b8_k"] + 4 * k + 3) for k in (0, 1)]
            new = [now["robots"].get(k) for k in (0, 1)]
            went = [k for k in (0, 1) if not wait[k] and new[k] != shown[k]]
            for k in (0, 1):
                if wait[k]:
                    self.waited.append((state["n"], k, now["room"], now["cy"]))
                    if state["waited"][k] or not went:
                        self.wrong.append((state["n"], f"robot {k} waits twice, or for nobody"))
                elif shown[k] and new[k]:
                    self.far = max(self.far, abs(new[k][1] - shown[k][1]))
                if not wait[k]:
                    shown[k] = new[k]
            state["waited"] = wait
            now["want"] = self.d.table_r({"robots": [r for r in shown if r]})[ROWS]
            now["n"] = len(went)
            return False

        def start(m):
            if ours(m):
                now["a"], now["rows"], now["sat"] = line(m), m.peek(F["b8_n"]), m.peek(S["sat_n"])
                m.L.m_shift(m.m, 0, -late * 2736)                                    # (tests/test_oc5.py: lines lost, which the check must see)
            return False

        def end(m):
            if not ours(m):
                return False
            if "want" in now and "a" in now and "n" in now:
                if spoil:
                    spoil(m, state["n"])
                have = np.frombuffer(C.string_at(C.cast(m.L.m_ptr(m.m, 2), C.c_void_p).value + 0x7C000, 8192), "<u2").reshape(64, 64)[ROWS]
                if (have != now["want"]).any():
                    self.wrong.append((state["n"], f"{int((have != now['want']).sum())} names"))
                self.pics.append((state["n"], now.pop("n"), now["rows"], now["a"], line(m), now["sat"], now["cy"], now["us"], now["queue"]))
            now.pop("a", None)
            return False

        def poke(m, n):
            state["n"] = n
            if n >= a and m.peek("st_map") == 6:
                state["p"] = state.get("p", [])[:1] + [m.peek(NPIC, 2)]
            if n == max(1, a):
                for k, fn in (("m8_rob", made), ("m8_robe", done), ("h8_nam", start), ("h8_end", end)):
                    m.stop_at(F[k], F["FAR53_BANK"] if F[k] >= 0xA000 else None, fn)             # (the bank with it: another one's code goes by the same address)
            if drift and n >= a:                                                    # (not in the walk: the crowd's chances follow the time, and the recorded keys then lead him elsewhere)
                m.L.m_shift(m.m, 0, int(drift * 2736))
        r8cmp.RUN[0] = run
        tr = r8cmp.occom.J.Run(run).trace
        if die:                                                                     # (as r8pix.py's play)
            cm = r8cmp.r7cmp
            new = cm.death(tr)[1]
            tr = {n - (cm.DRAW if n > new else 0): q for n, q in tr.items() if not new < n <= new + cm.DRAW}
        self.lg = r8cmp.play(self.prefix, tr, until=b, opl=opl, noise=noise, poke=poke, build=self.build, die=die)
        self.built = (state["p"][-1] - state["p"][0]) & 0xFFFF                      # (by the ROM's own count, from tick A on, the walk's layer and all: what must not slip past the check)
        return self

    def tell(self, run):
        if not self.pics:
            return f"{run}: no picture with the robots' layer in it, the last tick {self.lg.n}"
        by = collections.defaultdict(list)
        for p in self.pics:
            by[p[1]].append(p)
        out = [f"{run}: {len(self.pics)} pictures of the robots' layer, the last tick {self.lg.n}: the names wrong in {len(self.wrong)}; a robot waits in {len(self.waited)}; the longest way in a picture "
               f"{self.far} dots; before them the queue has {max(p[8] for p in self.pics)} bytes at the most"]
        for n, q in sorted(by.items()):
            late, lines = max(q, key=lambda p: p[4]), [p[4] - p[3] for p in q]
            out.append(f"  {n} of the two changed: {len(q)} pictures, {min(p[2] for p in q)}-{max(p[2] for p in q)} rows; begun on line {min(p[3] for p in q)}-{max(p[3] for p in q)}, over on "
                       f"{min(p[4] for p in q)}-{late[4]} (tick {late[0]}, {late[5]} sprites): {min(lines)}-{max(lines)} lines; the main program {sum(p[7] for p in q) / len(q):.0f} us, "
                       f"{max(p[7] for p in q):.0f} at the most")
        out += [f"  WRONG at tick {n}: {what}" for n, what in self.wrong[:8]] + [f"  waits (tick, robot, the blank's lines, camera y): {self.waited[:6]}"] * bool(self.waited)
        if self.lg.notes:
            out.append(f"  notes: {self.lg.notes}")
        return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prefix")
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--from", dest="a", type=int, default=2380)
    ap.add_argument("--to", dest="b", type=int)
    ap.add_argument("--opl", type=int, default=0)
    ap.add_argument("--drift", type=float, default=0.37)
    ap.add_argument("--noise", type=int, default=0)
    ap.add_argument("--narrow", type=int)
    ap.add_argument("--die", action="store_true")
    z = ap.parse_args()
    bad = 0
    for run in z.runs:
        c = Blank(z.prefix).measure(run, z.a, z.b, z.opl, z.drift, z.noise, z.narrow, die=z.die)
        print(c.tell(run), flush=True)
        bad += len(c.wrong)
    return int(bool(bad))


if __name__ == "__main__":
    sys.exit(main())
