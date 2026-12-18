#!/usr/bin/env python3
"""tools/v9k/m2lim/lim_who.py (m2lim, 2026-12-18): the entries on each line over 16 of a course's pictures, by owner.

    lim_who.py COURSE [--ticks T0 T1] [--line N] [--all]

COURSE: a course folder with k4m_pics.txt (tools/v9k/k4m/k4m_go.tcl: "P t tick | LINECNT | OBJT | OBJI | types | SAT
y"). Each object's id (OBJI) is named by its RAM block: an enemy bullet (eb_tab, its record number), RoboCop's shots
(shots), RoboCop (shots + NSHOTS * SHOT_LEN), a character's slot (its object type byte), a prop (class 2), the HUD
(entries before the first object). Without --all only the pictures with a line over 16; --line N: that line in every
picture of the ticks."""
import argparse
import collections
import os

EB_TAB, EB_N, EB_LEN = 0xE480, 20, 16
SHOTS, NSHOTS, SHOT_LEN = 0xE0C8, 3, 8
NAMES = {0x01: "$01", 0x02: "$02", 0x03: "$03", 0x04: "$04", 0x05: "$05", 0x09: "$09", 0x1D: "$1D", 0x2B: "$2B"}


def words(h):
    return [int(h[i + 2:i + 4] + h[i:i + 2], 16) for i in range(0, len(h), 4)]


def parse(path):
    for line in open(path):
        if not line.startswith("P "):
            continue
        f = line.split("|")
        head = f[0].split()
        t, tick = float(head[1]), int(head[2])
        lc = bytes.fromhex(f[1].strip())
        objt = words(f[2].strip())
        obji = words(f[3].strip())
        ty = [int(x) for x in f[4].split(",") if x.strip() != ""]
        ys = [int(x) for x in f[5].split(",") if x.strip() != ""]
        yield t, tick, lc, objt, obji, ty, ys


def name(objt, obji, ty, k):
    c = objt[k] >> 8
    i = obji[k] if k < len(obji) else 0
    if EB_TAB <= i < EB_TAB + EB_N * EB_LEN:
        return "bullet"
    if SHOTS <= i < SHOTS + NSHOTS * SHOT_LEN:
        return "shot"
    if i == SHOTS + NSHOTS * SHOT_LEN:
        return "RoboCop"
    if c == 2:
        return "prop"
    t = ty[k] if k < len(ty) else 255
    if c == 1:
        return NAMES.get(t, "t%02X" % t) + "@%04X" % i
    return "c%d@%04X" % (c, i)


def owners(objt, obji, ty, ys, ln):
    on = collections.Counter()
    for e, y in enumerate(ys):
        if not (1 <= ((ln - y) & 255) <= 16):
            continue
        k = None
        for j, w in enumerate(objt):
            if (w & 255) <= e:
                k = j
        on["HUD" if k is None else name(objt, obji, ty, k)] += 1
    return on


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("course")
    ap.add_argument("--ticks", nargs=2, type=int)
    ap.add_argument("--line", type=int)
    ap.add_argument("--all", action="store_true")
    a = ap.parse_args()
    for t, tick, lc, objt, obji, ty, ys in parse(os.path.join(a.course, "k4m_pics.txt")):
        if a.ticks and not (a.ticks[0] <= tick <= a.ticks[1]):
            continue
        m = max(lc[:212]) if lc else 0
        if a.line is not None:
            ln = a.line
        else:
            if m <= 16 and not a.all:
                continue
            ln = max(range(212), key=lambda i: lc[i])
        on = owners(objt, obji, ty, ys, ln)
        over = [i for i in range(212) if lc[i] > 16]
        print(f"tick {tick} t {t:.3f} most {m} line {ln} ({lc[ln]})" +
              (f" over 16 on {over[0]}-{over[-1]}" if over else "") + ": " +
              ", ".join(f"{k} {v}" for k, v in sorted(on.items())))


if __name__ == "__main__":
    main()
