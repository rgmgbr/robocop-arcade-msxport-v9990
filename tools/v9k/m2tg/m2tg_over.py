#!/usr/bin/env python3
"""tools/v9k/m2tg/m2tg_over.py (m2tg, 2026-12-14): the pictures with a line over 16 sprites in a course, and what is on
those lines (the crowd gate's item 1 and item 3 measure).

    m2tg_over.py COURSE [COURSE ...] [--ticks T0 T1] [--list N]

COURSE: a course folder with tools/v9k/k4m/k4m_go.tcl's k4m_pics.txt ("P t tick | LINECNT | OBJT | OBJI | types | SAT
y", every picture at sat_close's end). A sprite whose table y is Y covers window lines Y + 1 to Y + 16 (mod 256: the
table's y is the line less one). For each course: the pictures, those with a line over 16, the worst line, the ticks
(first, last), and for the worst line of each such picture the entries by object type (the object's slot type byte,
255 an entry of no slot: the HUD, RoboCop, his shots, the bullets, the props). With --list N the first N such pictures.
The counted LINECNT is checked against the table's own entries (a mismatch is printed)."""
import argparse
import collections
import os

NAMES = {0x01: "$01", 0x02: "$02", 0x03: "$03", 0x04: "$04", 0x05: "$05", 0x09: "$09", 0x1D: "$1D", 0x2B: "$2B",
         255: "other"}
CHARS = {0x01, 0x02, 0x03, 0x04, 0x05, 0x09, 0x1D, 0x2B}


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
        ty = [int(x) for x in f[4].split(",") if x.strip() != ""]
        ys = [int(x) for x in f[5].split(",") if x.strip() != ""]
        yield t, tick, lc, objt, ty, ys


def owner(objt, ty, n, e):
    """the entry's owner: "HUD" before the first object, else its object's class 1 type, "prop" (class 2) or
    "c0:XX" (class 0: RoboCop, his shots, the bullets; XX its id's type byte). An OBJT word is the object's first entry
    (low byte) and its class (high byte: msx/v9k/v9ovf.asm omk1)"""
    k = None
    for i, w in enumerate(objt):
        if (w & 255) <= e:
            k = i
    if k is None:
        return "HUD"
    c = objt[k] >> 8
    t = ty[k] if k < len(ty) else 255
    if c == 1:
        return NAMES.get(t, "t%02X" % t)
    if c == 2:
        return "prop"
    return "c0:%02X" % t


def course(d, t0, t1, nlist):
    pics = over = 0
    worst = 0
    ticks = []
    by_type = collections.Counter()
    who_worst = collections.Counter()
    mism = 0
    shown = 0
    for t, tick, lc, objt, ty, ys in parse(os.path.join(d, "k4m_pics.txt")):
        if t0 is not None and not (t0 <= tick <= t1):
            continue
        pics += 1
        m = max(lc[:212]) if lc else 0
        cnt = [0] * 256
        for y in ys:
            for k in range(1, 17):
                cnt[(y + k) & 255] += 1
        if any(cnt[i] != lc[i] for i in range(212)):
            mism += 1
        if m <= 16:
            continue
        over += 1
        worst = max(worst, m)
        ticks.append(tick)
        ln = max(range(212), key=lambda i: lc[i])
        on = collections.Counter()
        for e, y in enumerate(ys):
            if 1 <= ((ln - y) & 255) <= 16:
                on[owner(objt, ty, len(ys), e)] += 1
        for k, v in on.items():
            by_type[k] += v
        who_worst[" ".join(f"{k}x{v}" for k, v in sorted(on.items()))] += 1
        if shown < nlist:
            shown += 1
            lines = [i for i in range(212) if lc[i] > 16]
            print(f"  tick {tick} t {t:.3f}: most {m} on line {ln}, lines over 16 {lines[0]}-{lines[-1]} "
                  f"({len(lines)}); on line {ln}: " + ", ".join(f"{k} {v}" for k, v in sorted(on.items())))
    print(f"{d}: pictures {pics}, over 16 {over}, worst {worst}" +
          (f", ticks {ticks[0]}-{ticks[-1]}" if ticks else "") + (f", LINECNT unlike the table in {mism}" if mism else ""))
    if over:
        print("  entries on the worst line, summed over those pictures: " +
              ", ".join(f"{k} {v}" for k, v in by_type.most_common()))
        print("  the commonest mixes: " + "; ".join(f"{k} ({v})" for k, v in who_worst.most_common(5)))
    return pics, over, worst


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("courses", nargs="+")
    ap.add_argument("--ticks", nargs=2, type=int)
    ap.add_argument("--list", type=int, default=0)
    a = ap.parse_args()
    t0, t1 = (a.ticks if a.ticks else (None, None))
    for d in a.courses:
        course(d, t0, t1, a.list)


if __name__ == "__main__":
    main()
