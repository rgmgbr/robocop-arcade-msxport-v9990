#!/usr/bin/env python3
"""r7omsx.py (om2b, 2026-12-23): round 7 in openMSX beside the small machine (tools/v9k/sim), by the same keys in the same ticks.

    r7omsx.py gen PREFIX OUT.tcl [--every N]     the clear course of r7pilot.py with four deaths on its way (the street, the spikes, the first flight, the boss's
                                                 place), played in the small machine and written down: a tick each, what the emulator must find and what it is given
    r7omsx.py cmp PREFIX IN.tcl OUT [--sheet P]  the frames that tools/v9k/om2/r7omsx.tcl took, each held against the small machine's frames of the same ticks at several
                                                 speeds of the processor: a frame is right when one of them is the same in every dot; a window's, when each dot is
                                                 one of the two pictures' or black
Told, with exit 1: a tick whose place, state or camera is not the course's, a frame that no speed shows, an entry over 16 a line that the chip dropped (as a note)."""
import argparse
import hashlib
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "sim"), str(HERE.parent / "bn2")]
import r7pix  # noqa: E402
from machine import Build, Machine, enter  # noqa: E402
from r7pilot import Course  # noqa: E402

NEAR = 4                                                        # ticks to either side: the picture on the screen is one or two ticks old, and the speeds differ
ROUND, MAP, PIX = 7, 5, r7pix                                   # (tools/v9k/oc2b/r8omsx.py: round 8's)


class Deaths(Course):
    """the clear course; at each of these places his energy is gone once, with three lives ahead"""
    PLACES = (lambda c: c.x >= 540 and not c.st, lambda c: c.x >= 700 and not c.st, lambda c: c.x >= 980 and not c.st, lambda c: c.boss and c.boss.x < 1790 and not c.st)

    def __init__(self, m):
        super().__init__(m, "clear")
        self.rec, self.now, self.left = [], [], list(self.PLACES)
        poke, stick = m.poke, m.joystick

        def note(a, *v):
            a = m.b.g[a] if isinstance(a, str) else a
            self.now += [(a + i, x) for i, x in enumerate(v)]
            poke(a, *v)

        def keys(j):
            self.rec.append((self.x, self.y, self.st, self.cam, j, self.now))
            self.now = []
            stick(j)
        m.poke, m.joystick, self.stick = note, keys, stick

    def step(self):
        if not self.fill and self.st != 6 and self.seen["dead"]:
            self.fill = True
        if self.st == 6:
            self.seen["dead"] = 1
        if self.left and self.fill and self.left[0](self):
            self.left.pop(0)
            self.fill, self.seen["dead"] = False, 0
            self.m.poke("r_energy", 0)
            self.m.poke("lives", 3)
        return super().step()


def gen(prefix, out, every):
    m = Machine(Build(prefix), 1)
    m.run(until=8.0)
    enter(m, ROUND)
    c = Deaths(m)
    ok = c.play()
    rec = c.rec[:c.n]
    dead = [n for n in range(1, len(rec)) if rec[n - 1][2] == 6 and rec[n][2] != 6]
    shots = sorted(set(range(every // 2, len(rec), every)) | {n + k for n in dead for k in (-90, -60, -30, 2, 12) if 0 < n + k <= len(rec)})
    rows = "\n".join("{%d %d %d %d %d {%s}}" % (*r[:5], " ".join(f"{a} {v}" for a, v in r[5])) for r in rec)
    Path(out).write_text(f"set ::r7_t {{\n{rows}\n}}\nset ::r7_s {{{' '.join(map(str, shots))}}}\nset ::r7_w {{{' '.join(map(str, dead))}}}\n")
    print(f"{out}: {len(rec)} ticks, {'to the end' if ok else 'NOT TO THE END'}, {len(dead)} deaths (at {dead}), {len(shots)} pictures; {'; '.join(c.log)}")
    return not (ok and len(dead) == len(c.PLACES)) or bool(m.notes())


def read(path):
    s = Path(path).read_text()
    rec = [(tuple(map(int, q[0].split())), tuple(map(int, q[1].split()))) for q in re.findall(r"^\{([\d ]+) \{([\d ]*)\}\}$", s, re.M)]
    return rec, *([int(k) for k in re.search(rf"::{v} \{{([\d ]*)\}}", s)[1].split()] for v in ("r7_s", "r7_w"))


def rgb(f):
    return f[..., 0] << 10 | f[..., 1] << 5 | f[..., 2]


def mark(f):
    return hashlib.blake2b(f.astype("<u2").tobytes(), digest_size=12).digest()


def replay(prefix, rec, want, opl, slow, after=16.0):
    """the course again, by the written keys: {a frame's mark: its ticks}, the frames near the wanted ticks, the ticks that differ"""
    c = PIX.Check(prefix)
    c.begin("omsx", 1, 10 ** 6, 1, None)
    c.arcm, all_, near, bad = None, {}, {}, []

    def look(p, frames):
        for f in frames:
            all_.setdefault(mark(f), set()).add(p.tick)
            if p.tick in want:
                near.setdefault(p.tick, []).append(f.copy())
    c.look = look
    m = Machine(c.build, opl, slow=slow)
    m.run(until=8.0)
    enter(m, ROUND)
    m.stop_at("tk_go")
    n, w = 0, lambda a: m.peek(a, 2)
    while n < len(rec) and m.run(12.0) is not None and m.peek("st_map") == MAP:
        (x, y, st, cam, j), pk = rec[n]
        n += 1
        if (w("rx"), w("ry"), m.peek("r_state"), w("cam_x") + 256) != (x, y, st, cam):
            bad.append(n)
        c.poke(m, n)
        for a, v in zip(pk[::2], pk[1::2]):
            m.poke(a, v)
        m.joystick(j)
    m.go_on("tk_go")
    m.joystick(0)
    end = m.t + after
    while m.t < end:
        m.run(1.0)
        if m.L.m_get(m.m, 7) - c.cap0 >= c.WIN - c.TAIL:
            c.flush(m)
            c.open(m)
    c.flush(m, True)
    return all_, near, bad


def cmp(prefix, rec, out, sheet):
    from shot import frame
    course, shots, wins = read(rec)
    log = (out / "log.txt").read_text()
    differ = int((re.search(r"ticks that differ (\d+)", log) or [0, -1])[1])
    print(f"{out}: {len(course)} ticks; those that differ {differ}; " + log.strip().splitlines()[-1])
    want = {n + k for n in shots + wins for k in range(-NEAR, NEAR + 1)}
    opl = "moonsound" in out.name
    runs = [replay(prefix, course, want, opl, s) for s in (0, 5, 10, 15)]
    print("   the small machine's ticks that differ, by its speed: " + ", ".join(str(len(r[2])) for r in runs))
    got = [(q.stem[0], int(q.stem[1:6]), mark(rgb(frame(str(q)[:-6])[0]).astype(np.uint16))) for q in sorted(out.glob("p*.v9r13"))]
    for s in (1, 2, 3, 4, 6, 7, 8, 9, 11, 12, 13, 14):          # (a picture that none of the four builds at that tick: other speeds)
        if all(any(abs(t - n) <= NEAR for r in runs for t in r[0].get(k, ())) for _, n, k in got):
            break
        runs.append(replay(prefix, course, want, opl, s))
    rows, tally, bad = [], {"right": 0, "wrong": 0, "windows right": 0, "windows wrong": 0, "after: right": 0, "after: not the same moment": 0}, []
    drops = 0
    for q in sorted(out.glob("*.v9r13")):
        f, notes = frame(str(q)[:-6])
        a, kind = rgb(f).astype(np.uint16), q.stem[0]
        drops += bool(notes.get("info", {}).get("dropped")) if isinstance(notes.get("info"), dict) else 0
        n = int(q.stem[1:6]) if kind in "pw" else None
        if kind == "a":
            same = any(mark(a) in r[0] for r in runs) or not a.any()
            tally["after: right" if same else "after: not the same moment"] += 1
            continue
        same = any(any(abs(t - n) <= NEAR for t in r[0].get(mark(a), ())) for r in runs)
        if kind == "p":
            tally["right" if same else "wrong"] += 1
        else:
            pics = [v for r in runs for t in range(n - NEAR, n + NEAR + 1) for v in r[1].get(t, []) if (v != 0).mean() > 0.3]
            same = same or any(not (a[a != v]).any() for v in pics)
            tally["windows right" if same else "windows wrong"] += 1
        if not same:
            pool = [(int((a != v).sum()), t, v) for r in runs for t in range(n - NEAR, n + NEAR + 1) for v in r[1].get(t, [])]
            d, t, v = min(pool, key=lambda k: k[0], default=(-1, 0, a))
            bad.append(f"{q.stem}: {d} dots from tick {t}'s")
            rows.append((n, (0, 0), a, v))
    print("   " + ", ".join(f"{k} {v}" for k, v in tally.items()) + (f"; pictures with entries dropped {drops}" if drops else ""))
    for s in bad[:12]:
        print("   " + s)
    if sheet and rows:
        r7pix.sheet(rows[:8], sheet)
    return bool(bad) or differ != 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=("gen", "cmp"))
    ap.add_argument("prefix")
    ap.add_argument("rec", type=Path)
    ap.add_argument("out", type=Path, nargs="?")
    ap.add_argument("--every", type=int, default=40)
    ap.add_argument("--sheet", type=Path)
    z = ap.parse_args()
    return gen(z.prefix, z.rec, z.every) if z.what == "gen" else cmp(z.prefix, z.rec, z.out, z.sheet)


if __name__ == "__main__":
    sys.exit(main())
