#!/usr/bin/env python3
"""fightomsx.py (oc5, 2026-12-23): round 8's last fight in openMSX, its frames in a row, beside the small machine (tools/v9k/sim) by the same keys in the same ticks.

    fightomsx.py gen PREFIX OUT.tcl [--seed N] [--frames N]     the course meleeN of tools/v9k/oc5/fightwalk.py (up all six lifts, 1,200 ticks by chance between the robots, then both destroyed),
                                    the crowd without its gate (which goes by the pictures' lines, so by the time), played in the small machine and written down: a tick each, what the emulator
                                    must find and what it is given; two stretches of N frames (2,000), one behind the other, from the robots' first tick on
    fightomsx.py cmp PREFIX IN.tcl OUT [--sheet P]              the frames that tools/v9k/oc5/fightomsx.tcl took, every one of them
A frame is right when
  - it is the picture of one moment: the V9990's memory at its first line and at its last one give the same dots (else it is torn);
  - it is, in every dot, a frame that the small machine shows within four ticks of the same tick, at one of several speeds of its processor, its pictures counted from an even or an odd number
    (which pictures are built is a question of speed; the flash at his gun stands in the first one behind a shot, and some pieces stand in every other one);
  - the pictures come in their order: none of an earlier tick behind one of a later.
Told, with exit 1: whatever is not so, and a tick whose place, state or camera is not the course's."""
import argparse
import collections
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "sim"), str(HERE.parent / "jy4"), str(HERE.parent / "jy7"), str(HERE.parent / "oc2b"), str(HERE.parent / "oc2")]
import r8pix  # noqa: E402
import fastp1  # noqa: E402
import j7frm  # noqa: E402
from fightwalk import Melee  # noqa: E402
from machine import Build, Machine, enter  # noqa: E402

NEAR = 4
NPIC = 0x3902                                                                       # (msx/v9k/v9ram.inc: the pictures built; 4 on: the pictures shown)


class Noted(Melee):
    """the course, with what it gives and what it finds at each tick written down"""
    def __init__(self, m, mode):
        super().__init__(m, mode)
        self.rec, self.now, self.first = [], [], 0
        poke, stick = m.poke, m.joystick

        def note(a, *v):
            a = m.b.g[a] if isinstance(a, str) else a
            self.now += [(a + i, x) for i, x in enumerate(v)]
            poke(a, *v)

        def keys(j):
            self.rec.append((self.x, self.y, self.st, self.cam - 256, self.cy, j, self.now))
            self.now = []
            stick(j)
        m.poke, m.joystick = note, keys

    def step(self):
        if self.ed == 2 and not self.first:
            self.first = self.n
        self.m.poke("W8_OFF", 1)
        return super().step()


def gen(prefix, out, seed, frames):
    m = Machine(Build(prefix), 1)
    m.run(until=8.0)
    enter(m, 8)
    c = Noted(m, f"melee{seed}")
    ok = c.play()
    rec = c.rec[:c.n]
    rows = "\n".join("{%d %d %d %d %d %d {%s}}" % (*r[:6], " ".join(f"{a} {v}" for a, v in r[6])) for r in rec)
    Path(out).write_text(f"set ::fo_t {{\n{rows}\n}}\nset ::fo_b {{{c.first - 6} {frames} {c.first - 6 + frames // 2 + 8} {frames}}}\n")
    print(f"{out}: {len(rec)} ticks, {'to the end' if ok else 'NOT TO THE END'}; the robots from tick {c.first} on; {'; '.join(c.log[-4:])}")
    return not ok or bool(m.notes())


def read(path):
    s = Path(path).read_text()
    rec = [(tuple(map(int, q[0].split())), tuple(map(int, q[1].split()))) for q in re.findall(r"^\{([\d ]+) \{([\d ]*)\}\}$", s, re.M)]
    return rec, [int(k) for k in re.search(r"::fo_b \{([\d ]*)\}", s)[1].split()]


def rgb(f):
    return (f[..., 0] << 10 | f[..., 1] << 5 | f[..., 2]).astype("<u2")


def replay(prefix, rec, opl, slow, odd, a, keep=()):
    """the course again by the written keys: ({a frame's bytes, hashed: its ticks} from tick A on, the ticks that differ, {tick: frames} of KEEP); ODD: the pictures' number one more from then on"""
    c = r8pix.Check(prefix)
    c.begin("omsx", a, 10 ** 6, 1, None)
    c.arcm, marks, near, bad = None, {}, {}, []

    def look(p, frames):
        for f in frames:
            marks.setdefault(hash(f.astype("<u2").tobytes()), set()).add(p.tick)
            if p.tick in keep:
                near.setdefault(p.tick, []).append(f.copy())
    c.look = look
    m = Machine(c.build, opl, slow=slow)
    m.run(until=8.0)
    enter(m, 8)
    m.stop_at("tk_go")
    n, w = 0, lambda a: m.peek(a, 2)
    while n < len(rec) and m.run(12.0) is not None and m.peek("st_map") == 6:
        (x, y, st, cam, cy, j), pk = rec[n]
        n += 1
        if (w("rx"), w("ry"), m.peek("r_state"), w("cam_x"), w("cam_y")) != (x, y, st, cam, cy):
            bad.append(n)
        if odd and n >= a - 30 and w(NPIC) == w(NPIC + 4):                          # (every picture built has been shown)
            for q in (NPIC, NPIC + 4):
                m.poke(q, *(w(q) + 1).to_bytes(2, "little"))
            odd = 0
        c.poke(m, n)
        for q, v in zip(pk[::2], pk[1::2]):
            m.poke(q, v)
        m.joystick(j)
    def on(_):                                                                      # (the ticks behind the course's last)
        c.tk += m.peek("st_map") == 6
        return False
    m.go_on("tk_go")
    m.stop_at("tk_go", None, on)
    m.joystick(0)
    for _ in range(6):
        m.run(1.0)
        if m.L.m_get(m.m, 7) - c.cap0 >= c.WIN - c.TAIL:
            c.flush(m)
            c.open(m)
    c.flush(m, True)
    return marks, bad, near


def cmp(prefix, rec, out, sheet):
    course, at = read(rec)
    log = (out / "log.txt").read_text()
    differ = int((re.search(r"ticks that differ (\d+)", log) or [0, -1])[1])
    print(f"{out}: {len(course)} ticks; those that differ {differ}; " + log.strip().splitlines()[-1])
    ticks = np.array([[float(v) for v in ln.split()] for ln in (out / "ticks.txt").read_text().splitlines()])
    opl, runs = int("moonsound" in out.name), {}

    def small(s):
        if s not in runs:
            runs[s] = replay(prefix, course, opl, *s, at[0] - 10)
        return runs[s]

    def near(g, s):
        return {t for t in small(s)[0].get(g[1], ()) if abs(t - g[0]) <= NEAR}
    bad = differ != 0
    for a in at[::2]:
        got, torn = [], []
        for i, x in enumerate(j7frm.frames(out / f"b{a}.jyb")):
            f = rgb(fastp1.draw(x["v0"], x["segs"])[0])
            if x["v1"] is not x["v0"] and (rgb(fastp1.draw(x["v1"], x["segs"])[0]) != f).any():
                torn.append(i)
            n = int(ticks[max(0, np.searchsorted(ticks[:, 1], x["t"]) - 1), 0])
            got.append((n, hash(f.tobytes()), f if sheet else None))
        left = set(range(len(got)))
        for s in [(s, odd) for s in (0, -8, 3, -12, 5, -4, 10, 1, 15, 2, 4, 6, 8, 12) for odd in (0, 1)]:
            left = {i for i in left if not near(got[i], s)}
            if not left and len(runs) >= 8:
                break
        last, back = 0, []
        for i, g in enumerate(got):                                                 # (a frame that stands in several ticks: any of them may be meant)
            when = set().union(*(near(g, s) for s in runs))
            q = [t for t in when if t >= last]
            if q:
                last = min(q)
            elif when:
                back.append(i)
        pics = len({g[1] for g in got})
        print(f"   from tick {a} on: {len(got)} frames in a row, {pics} pictures, ticks {got[0][0]}-{got[-1][0]}: torn {len(torn)} {torn[:8]}; not the small machine's {len(left)} "
              f"{[(i, got[i][0]) for i in sorted(left)[:8]]}; an older picture behind a newer one {len(back)} {back[:8]}")
        bad |= bool(torn or left or back)
        if sheet and left:
            keep = {got[i][0] + k for i in sorted(left)[:4] for k in range(-NEAR, NEAR + 1)}
            by = replay(prefix, course, opl, 0, 0, at[0] - 10, keep)[2]
            rows = []
            for i in sorted(left)[:4]:
                pool = [(int((got[i][2] != v).sum()), t, v) for t in range(got[i][0] - NEAR, got[i][0] + NEAR + 1) for v in by.get(t, [])]
                d, t, v = min(pool, key=lambda k: k[0], default=(-1, 0, got[i][2]))
                print(f"   frame {i}: {d} dots from tick {t}'s")
                rows.append((got[i][0], (0, 0), got[i][2], v))
            r8pix.r7pix.sheet(rows, sheet)
    print("   the small machine's own ticks that differ, by its speed: " + ", ".join(f"{s[0]}{' odd' * s[1]}: {len(r[1])}" for s, r in sorted(runs.items())))
    return bad


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=("gen", "cmp"))
    ap.add_argument("prefix")
    ap.add_argument("rec", type=Path)
    ap.add_argument("out", type=Path, nargs="?")
    ap.add_argument("--seed", type=int, default=6)
    ap.add_argument("--frames", type=int, default=2000)
    ap.add_argument("--sheet", type=Path)
    z = ap.parse_args()
    return gen(z.prefix, z.rec, z.seed, z.frames) if z.what == "gen" else cmp(z.prefix, z.rec, z.out, z.sheet)


if __name__ == "__main__":
    sys.exit(main())
