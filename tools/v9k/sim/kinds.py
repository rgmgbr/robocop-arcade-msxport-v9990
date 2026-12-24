#!/usr/bin/env python3
"""kinds.py (kn1, 2026-12-22): what a build asks of the V9990 and of the OPL4 that no real machine has done for this game yet (docs/HW_V9990.md rule 21).

    kinds.py --check PREFIX [--seconds S] [--games N]     exit 1 when a round does what stands neither in proven.txt nor in proven.py's LISTED
    kinds.py --table PREFIX [--seconds S] [--games N]     every kind of access and the rounds that have it, the unproven ones marked
    kinds.py --record PREFIX,PREFIX... [--seconds S] [--games N]    proven.txt made anew from a build that a real machine has shown right (--rounds: those that it showed; --sites: whole games of the
                                                          same code recorded by tools/v9k/hv1, for the bosses and the rounds' ends, which no game by chance comes to)

A kind of access is what the chip is asked to do, without the place in its memory and without the routine that asks: a copy from layer A's half to layer B's with transparent dots; a read of
the name tables while the picture is drawn; the sprites' attribute that puts them behind the front layer; the ninth bit of a scroll; a bit of a register of the OPL4's FM. Whole rounds are
played by chance in the small machine (machine.py) with its log on, the front and every round, and their kinds are held against those of test ROM 56, the last one that a real machine has
played (2026-12-20), in the rounds that it showed right: the front, 1, 2, the shooting range and 4. So a new round, or a change in an old one, that does something new to a chip is refused
until it is done in a proven way, or stands in proven.py's LISTED with its reason for a player to look at first. The bosses and the rounds' real ends come up in the recorded games of
tools/v9k/hv1, whose judge (chip.py, rule 21) asks the same table.

What it does not see: how long the real chip takes, and the order of two accesses that are each proven (the other rules of docs/HW_V9990.md and tools/v9k/hv1 look at those)."""
import argparse
import collections
import concurrent.futures as cf
import contextlib
import ctypes as C
import random
import re
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parent)]
from machine import Build, Machine, enter  # noqa: E402
from proven import LISTED, PROVEN, WRONG, command, proven  # noqa: E402

LG = np.dtype([("t", "<i8"), ("a", "<u4"), ("n", "<u4"), ("pc", "<u2"), ("k", "u1"), ("map", "u1"), ("rnd", "u1"), ("bk", "u1"), ("disp", "u1"), ("drawn", "u1"), ("busy", "u1"),
               ("r", "u1", 23)], align=True)
KN = np.dtype([("map", "<i4"), ("rnd", "<i4"), ("reg", "<u4", (29, 2, 256)), ("sat", "<u4", 256), ("lin", "<u4", 128), ("opl", "<u4", (3, 256, 256)), ("gap", "<i8", 3)], align=True)
ROOM, ROUNDS = 6_000_000, 16
F5, WAYS = (7, 1), (0x08, 0x08, 0x08, 0x08, 0x04, 0x01, 0x02, 0x09, 0x0A, 0x05, 0x06, 0x00)
NAME = {(0, 0): "front", (1, 1): "1", (2, 2): "2", (255, 3): "3", (4, 4): "4", (3, 5): "5", (255, 6): "6", (5, 7): "7", (6, 8): "8", (7, 9): "9", (255, 0): "the ending"}
SHOWN = ("front", "1", "2", "3", "4")                                    # the rounds that a real machine has shown right with test ROM 56
AREA = ("layer A's patterns", "the sprites' table", "layer B's patterns", "layer A's names", "layer B's names")
FM = ((0x20, 0x35, "20h (AM VIB EGT KSR MULT)"), (0x40, 0x55, "40h (KSL TL)"), (0x60, 0x75, "60h (AR DR)"), (0x80, 0x95, "80h (SL RR)"), (0xA0, 0xA8, "A0h (F-number)"),
      (0xB0, 0xB8, "B0h (key, block)"), (0xC0, 0xC8, "C0h (outputs, feedback)"), (0xE0, 0xF5, "E0h (waveform)"))
WAVE = ((0x08, "08h (wave)"), (0x20, "20h (F-number)"), (0x38, "38h (octave)"), (0x50, "50h (level)"), (0x68, "68h (key, pan)"), (0x80, "80h (LFO)"), (0x98, "98h (AR D1R)"), (0xB0, "B0h (DL D2R)"),
        (0xC8, "C8h (RC RR)"), (0xE0, "E0h (AM)"))


def group(part, r):
    if part == 2:
        return next((f"wave {n}" for lo, n in WAVE if lo <= r < lo + 24), f"wave {r:02X}h")
    return next((f"FM {n}" for lo, hi, n in FM if lo <= r <= hi), f"FM {part}{r:02X}h")


def commands(e):
    """the kinds of the log's commands: (map, round, kind, an example)"""
    r = e["r"].astype(np.int64)
    w = lambda i, m: r[:, i] | (r[:, i + 1] & m) << 8                                 # noqa: E731
    sx, sy, dx, dy, nx, ny, wm, fc = w(0, 7), w(2, 15), w(4, 7), w(6, 15), w(8, 15), w(10, 15), w(14, 255), w(16, 255)
    op, x, x0 = r[:, 20] >> 4, sx & 255, dx & 255
    cp = op == 4
    f = np.stack([e["map"], e["rnd"], op, np.where(cp, sx >> 9 & 1, 0), dx >> 9 & 1, r[:, 13], r[:, 12], cp & (sx >> 8 & 1 == 1), dx >> 8 & 1, cp & (x + nx > 256), x0 + nx > 256,
                  cp & ((sx ^ dx) & 1 == 1), cp & (sx >> 9 == dx >> 9) & (abs(x - x0) < nx) & (abs(sy - dy) < ny),
                  np.where(cp, 0, np.where((fc & 255) != fc >> 8, 2, (fc & 15) != (fc >> 4 & 15))), wm != np.where(dx >> 9 & 1, 0xFF00, 0x00FF), e["disp"]], 1).astype(np.int64)
    u, first = np.unique(f, axis=0, return_index=True)
    for q, i in zip(u, first):
        mp, rn, o, sh, dh, lop, arg, s8, d8, se, de, odd, over, col, mask, disp = map(int, q)
        t = [command(o, sh, dh, lop, arg), s8 and "the source's X over 255", d8 and "the destination's X over 255", se and "the source over the edge", de and "the destination over the edge",
             odd and "by an odd number of dots", over and "onto itself", ("", "a colour of two dots", "a colour of two bytes")[col], "the display on" if disp else "the display off"]
        ex = f"{e['pc'][i]:04X} bank {e['bk'][i]}: {sx[i]} {sy[i]} to {dx[i]} {dy[i]}, {nx[i]} x {ny[i]}, mask {wm[i]:04X}h"
        yield mp, rn, ", ".join(x for x in t if x), ex
        if mask:
            yield mp, rn, WRONG, ex


def runs(e, what):
    """the kinds of the log's runs of bytes at P#0"""
    a = e["a"].astype(np.int64)
    edge = [0x3FE00, 0x40000, 0x7C000, 0x7E000]
    f = np.stack([e["map"], e["rnd"], np.digitize(a, edge), np.digitize(a + e["n"] - 1, edge), e["drawn"], e["busy"], e["disp"]], 1).astype(np.int64)
    u, first = np.unique(f, axis=0, return_index=True)
    for q, i in zip(u, first):
        mp, rn, c0, c1, drawn, busy, disp = map(int, q)
        t = [f"{what} {AREA[c0]}", c1 != c0 and f"on into {AREA[c1]}", "the display off" if not disp else "the picture drawn" if drawn else "in the blank", busy and "a command running"]
        yield mp, rn, ", ".join(x for x in t if x), f"{e['pc'][i]:04X} bank {e['bk'][i]}: {a[i]:05X}h, {e['n'][i]} bytes"


def sums(q):
    """the kinds of one round's sums"""
    mp, rn = int(q["map"]), int(q["rnd"])
    for r in range(6, 29):
        for busy in (0, 1):
            v = np.nonzero(q["reg"][r][busy])[0]
            if busy and len(v):
                yield mp, rn, f"R#{r}, a command running", ""
            for b in range(8):
                w = v[(v >> b & 1) == 1]
                if len(w):
                    yield mp, rn, f"R#{r} bit {b}", f"{w[0]:02X}h"
    for v in np.nonzero(q["sat"])[0]:
        yield mp, rn, f"a sprite {'behind the front layer' if v & 0x20 else 'before both layers'}, palette {v >> 6}", ""
    if q["lin"][17:].any():
        yield mp, rn, "more than 16 sprites on a line", ""
    for part, r in np.argwhere(q["opl"].any(2)):
        v = np.nonzero(q["opl"][part][r])[0]
        g = group(int(part), int(r))
        yield mp, rn, f"OPL4 {g}", ""
        for b in range(8):
            w = v[(v >> b & 1) == 1]
            if len(w):
                yield mp, rn, f"OPL4 {g} bit {b}", f"{w[0]:02X}h"


def play(build, rnd, seed, sec):
    """round RND played by chance for SEC seconds, or the front (0): (its kinds {(map, round): {kind: example}}, the least gaps before a write to the OPL4's three parts in us)"""
    log, kn = np.zeros(ROOM, LG), np.zeros(ROUNDS, KN)
    r = random.Random(seed)
    m = Machine(build, 1, r.randrange(262), seed + 1)
    assert (m.L.m_size(3), m.L.m_size(4)) == (LG.itemsize, KN.itemsize)
    m.L.m_log.argtypes = [C.c_void_p, C.c_void_p, C.c_int, C.c_void_p]
    m.L.m_logn.argtypes = [C.c_void_p, C.c_int]
    m.L.m_log(m.m, log.ctypes.data, ROOM, kn.ctypes.data)
    if rnd:
        m.run(until=r.uniform(6, 20))
        enter(m, rnd)
        turn, end = m.t + r.uniform(40, 90) if seed // 100 & 1 else 1e9, m.t + sec              # (every second game walks on to the round's own end, the others go by F5)
        while m.t < end:
            m.joystick(r.choice(WAYS) | r.choice([0, 0x10, 0x10, 0x20, 0x30]))
            jump = m.t > turn and "CHEAT" in build.g
            if jump:
                turn = m.t + r.uniform(40, 90)
                m.key(*F5, True)
            m.run(r.choice([0.05, 0.07, 0.12, 0.2, 0.35, 0.6]))
            m.key(*F5, False)
    else:
        m.run(until=sec)
    n = m.L.m_logn(m.m, 0)
    if n > ROOM:
        raise RuntimeError("the log is full")
    log, out, gap = log[:n], collections.defaultdict(dict), {}
    kinds = [commands(log[log["k"] == ord("C")]), runs(log[log["k"] == ord("W")], "write"), runs(log[log["k"] == ord("R")], "read")] + [sums(q) for q in kn[:m.L.m_logn(m.m, 1)]]
    for k in kinds:
        for mp, rn, what, ex in k:
            out[mp, rn].setdefault(what, ex)
    for q in kn[:m.L.m_logn(m.m, 1)]:
        for p in range(3):
            if q["gap"][p]:
                gap[p] = min(gap.get(p, 1e9), q["gap"][p] / 42.95454)
    return out, gap


_builds = {}


def one(prefix, rnd, seed, sec):
    """play() of the build PREFIX, for a process of its own too"""
    return play(_builds.get(prefix) or _builds.setdefault(prefix, Build(prefix)), rnd, seed, sec)


def table(prefix, rounds, sec, games=1, seed=0, jobs=1):
    """({kind: {round's name: example}}, {part: the least gap}) over GAMES games of each round and of the front; PREFIX: one build or more, with commas"""
    out, gap, todo = {}, {}, [(p, rnd, seed + 100 * g + rnd, sec) for p in str(prefix).split(",") for g in range(games) for rnd in rounds]
    with cf.ProcessPoolExecutor(jobs) if jobs > 1 else contextlib.nullcontext() as pool:
        for k, d in (pool.map(one, *zip(*todo)) if pool else (one(*q) for q in todo)):
            for (mp, rn), kk in k.items():
                n = NAME.get((mp, rn)) or next((v for (a, b), v in NAME.items() if a == mp), f"map {mp}")          # (a round's texts come with the last one's number)
                for what, ex in kk.items():
                    out.setdefault(what, {}).setdefault(n, ex)
            for q, v in d.items():
                gap[q] = min(gap.get(q, 1e9), v)
    return out, gap


def unproven(t, gap):
    """[(kind, {round: example})] of the table T that stand nowhere, and the gaps shorter than the proven ones"""
    k, g = proven()
    return [(w, by) for w, by in sorted(t.items()) if w not in k and w not in LISTED] + [(f"a gap of {v:.2f} us before a write to the OPL4's part {p}, proven {g.get(p, 0):.2f}", {}) for p, v in sorted(gap.items()) if v < g.get(p, 1e9) - 0.6]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    way = ap.add_mutually_exclusive_group(required=True)
    for n in ("--check", "--table", "--record"):
        way.add_argument(n, metavar="PREFIX")
    ap.add_argument("--seconds", type=float, default=100.0)
    ap.add_argument("--games", type=int, default=1)
    ap.add_argument("--rounds", default="0,1,2,3,4,5,6,7,8,9,10")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--sites", nargs="*", default=[], metavar="FOLDER")
    a = ap.parse_args()
    t, gap = table(a.check or a.table or a.record, [int(x) for x in a.rounds.split(",")], a.seconds, a.games, a.seed, a.jobs)
    if a.record:
        t.pop(WRONG, None)
        for f in a.sites:
            for ln in (Path(f) / "chip.sites").read_text().splitlines():
                q = ln.split()
                if q[0] == "C" and NAME.get(tuple(map(int, q[1].split(".")))) in SHOWN:
                    v = dict(re.match(r"(op|h|lop|arg|s)([0-9A-F]+)$", x).groups() for x in q[5:14] if re.match(r"(op|h|lop|arg|s)([0-9A-F]+)$", x))
                    w = command(int(v["op"], 16) >> 4, int(v["s"]), int(v["h"]), int(v["lop"], 16), int(v["arg"]))
                    if not any(w == x or x.startswith(w + ",") for x in t):
                        t[w + ", the display on"] = {NAME[tuple(map(int, q[1].split(".")))]: ""}
        head = PROVEN.read_text().split("\n\n")[0] if PROVEN.exists() else "# (no head)"
        PROVEN.write_text(head + "\n\n" + "".join(f"gap {p} {v:.2f}\n" for p, v in sorted(gap.items())) + "".join(f"{w} | {' '.join(sorted(by))}\n" for w, by in sorted(t.items())))
        print(f"proven.txt: {len(t)} kinds")
        return 0
    if a.table:
        k, _ = proven()
        for w, by in sorted(t.items()):
            print(f"{' ' if w in k else 'L' if w in LISTED else 'N'} {w} | {' '.join(sorted(by))}")
    bad = unproven(t, gap)
    for w, by in bad:
        print(f"no real machine has shown this: {w}" + "".join(f"\n    round {n}: {ex}" for n, ex in sorted(by.items())))
    print(f"kinds: {len(t)} of them, {len(bad)} that stand nowhere")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
