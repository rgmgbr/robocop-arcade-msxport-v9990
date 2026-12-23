#!/usr/bin/env python3
"""r9rooms.py PREFIX [MODE...] [--least N] [--segments 0,9,15] [--from8] [--setup] (ot2, 2026-12-23): the memory that round 9 leaves alone, exactly: the small machine (tools/v9k/sim/machine.c) built once more
with a mark for every byte of the RAM that the program reads, writes or runs, by the mapper's segment. The courses of tools/v9k/ot2/r9pilot.py (all of them, or MODE...), the marks of all of them together.

A byte without a mark from the round's first tick to its end (a death, its windows, the way out as far as msx/v9k/v9map7.asm r4_end) is one that these courses do not touch. THAT IS NOT YET A FREE ONE: the
interrupt's table at CD00h-CE00h (IM 2: a real machine's bus may give any of its 257 bytes), the stack's depth (CE52h-CFCEh), the code that the set-up copies into the RAM (D000h-D0FFh, D6A6h-DFFFh, EA00h-EE11h,
C300h-C4FFh), the own cells' pages (segments 1, 2, 3, 5, 6, 10) stand among them. Look up who names a place before it is taken. Told in ranges of --least bytes or more (16):
segment 0 the main memory (C000h-F37Fh), 9 page 0 of a picture, 15 page 0 of a tick, the others by their number (--segments: those alone; the default: every segment). "w" stands after a range that
the set-up writes (from the START key or round 8's end on to the first tick), so that what is laid there must be laid after it; --setup: such ranges are left out. A byte that is written in play and
read by nobody is told apart ("written, never read").
As a module: Rooms(prefix).course(mode) ...; .play, .setup: the marks (1 read, 2 written, 4 run), 32 x 16384."""
import argparse
import ctypes as C
import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "sim")]
import machine  # noqa: E402

MODES = ("clear", "back", "quiet", "lifts", "over", "die_foot", "die_lift", "die_long", "die_laser", "die_spike", "die_missile", "die_kid", "die_time", "die_time_fight", "die_time_rescue")
MARK = """static u8 MK[NSEG * 16384];
u8 *m_marks(void) { return MK; }
static inline void mark(M *m, u8 *p, int w) { i64 d = p - &m->ram[0][0]; if (d >= 0 && d < (i64)sizeof MK) MK[d] |= w; }
"""
HOW = (("static inline u8 rd(M *m, u16 a) { memcost(m, a); if (a == 0xFFFF && (m->a8 >> 6) == 3) return ~m->ss3; ", "mark(m, m->rm[a >> 13] + (a & 8191), 1); ", MARK),
       ("    u8 *p = m->wm[a >> 13];\n", "    if (p) mark(m, p + (a & 8191), 2);\n", ""),
       ("static inline u8 fetch(M *m) { u16 a = m->pc++; memcost(m, a); ", "mark(m, m->rm[a >> 13] + (a & 8191), 4); ", ""))


def marked():
    """machine.c with the marks, compiled: the library"""
    s = (HERE.parent / "sim" / "machine.c").read_text()
    for at, more, before in HOW:
        if s.count(at) != 1:
            raise SystemExit(f"r9rooms: machine.c has changed: {at[:60]}")
        s = s.replace(at, before + at + more)
    out = Path(os.environ.get("BUILD") or machine.ROOT / "build") / "sim" / f"rooms-{hashlib.sha256(s.encode()).hexdigest()[:12]}"
    if not out.with_suffix(".so").exists():
        cc = shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")
        out.parent.mkdir(parents=True, exist_ok=True)
        out.with_suffix(".c").write_text(s)
        subprocess.run([cc, "-O2", "-w", "-shared", "-fPIC", "-o", str(out.with_suffix(f".{os.getpid()}")), str(out.with_suffix(".c"))], check=True)
        out.with_suffix(f".{os.getpid()}").replace(out.with_suffix(".so"))
    real = machine.hashlib.sha256
    lib = None
    try:                                                                    # (machine.library() loads a file by the source's sum: it is given this one)
        want = f"machine-{real((HERE.parent / 'sim' / 'machine.c').read_bytes()).hexdigest()[:12]}.so"
        old, machine._lib = machine._lib, None
        load = machine.C.CDLL
        machine.C.CDLL = lambda p: load(str(out.with_suffix(".so")) if Path(p).name == want else p)
        lib = machine.library()
    finally:
        machine.C.CDLL = load
    lib.m_marks.restype = C.c_void_p
    assert old is None or old is not lib
    return lib


class Rooms:
    def __init__(self, prefix):
        self.lib = marked()
        self.b = machine.Build(prefix)
        self.at = np.ctypeslib.as_array(C.cast(self.lib.m_marks(), C.POINTER(C.c_uint8)), (32, 16384))
        self.play, self.setup = np.zeros((32, 16384), np.uint8), np.zeros((32, 16384), np.uint8)

    def course(self, mode, noise=0, from8=False):
        import r9pilot
        m = machine.Machine(self.b, 1, noise=noise)
        m.run(until=8.0)
        self.at[:] = 0
        if from8:
            r9pilot.from8(m, [])
        else:
            machine.enter(m, 9)
            m.stop_at("tk_go")
            m.run(40.0)
            m.go_on("tk_go")
        self.setup |= self.at
        self.at[:] = 0
        c = r9pilot.Course9(m, mode, hold=400)
        if mode == "over":                                                  # (to the last life's last tick: behind it the front clears everything)
            read = c.read

            def tick():
                read()
                self.play |= self.at
            c.read = tick
        c.play()
        if mode != "over":
            self.play |= self.at
        return c

    def free(self, seg, lo=0, hi=16384):
        """[(from, up to, written by the set-up)] of the bytes without a mark in play"""
        f = np.concatenate([[False], self.play[seg, lo:hi] == 0, [False]])
        e = np.flatnonzero(f[1:] != f[:-1])
        return [(lo + int(a), lo + int(b), bool((self.setup[seg, lo + a:lo + b] & 2).any())) for a, b in zip(e[::2], e[1::2])]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("prefix")
    ap.add_argument("modes", nargs="*", default=list(MODES))
    ap.add_argument("--least", type=int, default=16)
    ap.add_argument("--segments", type=lambda x: [int(k) for k in x.split(",")], default=list(range(32)))
    ap.add_argument("--from8", action="store_true")
    ap.add_argument("--setup", action="store_true")
    ap.add_argument("--save", type=Path)
    a = ap.parse_args()
    r = Rooms(a.prefix)
    for i, k in enumerate(a.modes or MODES):
        c = r.course(k, noise=i, from8=a.from8 and i % 2 == 1)
        print(f"{k}: {c.n} ticks", flush=True)
    if a.save:
        np.savez_compressed(a.save, play=r.play, setup=r.setup)
    for s in a.segments:
        lo, hi, base = (0, 0x3380, 0xC000) if s == 0 else (0, 16384, 0)
        q = [(x, y, w) for x, y, w in r.free(s, lo, hi) if y - x >= a.least and not (a.setup and w)]
        if q == [(0, 16384, False)]:
            print(f"segment {s}: nothing of it is touched")
            continue
        print(f"segment {s}: {sum(y - x for x, y, _ in q)} B not touched: " + " ".join(f"{base + x:04X}-{base + y - 1:04X}({y - x}{'w' if w else ''})" for x, y, w in q))
        v = (r.play[s, lo:hi] == 2)
        e = np.flatnonzero(np.diff(np.concatenate([[0], v.astype(int), [0]])))
        t = [(int(x), int(y)) for x, y in zip(e[::2], e[1::2]) if y - x >= a.least]
        if t:
            print("    written, never read: " + " ".join(f"{base + x:04X}-{base + y - 1:04X}" for x, y in t))
    return 0


if __name__ == "__main__":
    sys.exit(main())
