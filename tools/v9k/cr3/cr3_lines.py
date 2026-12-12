#!/usr/bin/env python3
"""tools/v9k/cr3/cr3_lines.py (CR3, 2026-12-12): what is on the street walkers' lines in CR1's pictures.

    cr3_lines.py RUN [RUN ...]

Reads RUN/k4m_pics.txt (tools/v9k/k4m/k4m_go.tcl: "P t tick | LINECNT | OBJT | OBJI | types | SAT y"). Each picture's
entries are split by object (OBJT: first entry, class; the entries before the first object are the HUD's): class 0 before
the first class-1 object = his shots, the spark and RoboCop (the last with 3 entries or more, as cr1-robo's g_robo), then
the bullets and ED-209 (obj_bullets); class 1 = the enemies by type (OBJI's block, its type byte); class 0 after them =
the boom; class 2 = the props. A cell covers its entry's y + 1 to y + 16 (y E0h: hidden). Prints, by the number of street
walkers ($01, $1D, $2B with a cell on the window) in the picture: pictures, the most a line, and on the line where the
most is reached the parts; the walkers' feet (their lowest cell's first line) by line; the most each part puts on a line
that carries a walker's lowest cell.
"""
import sys
from collections import Counter, defaultdict

WALK = {0x01, 0x1D, 0x2B}


def cells_lines(y):
    if y == 0xE0:
        return range(0)
    f = y + 1 if y < 241 else y + 1 - 256
    return range(max(0, f), min(212, f + 16))


def parse(ln):
    f = ln.rstrip("\n").split(" | ")
    h = f[0].split()
    lc = bytes.fromhex(f[1])
    ot = bytes.fromhex(f[2])
    ty = [int(v) for v in f[4].split(",") if v]
    ys = [int(v) for v in f[5].split(",") if v]
    objs = [(ot[2 * i], ot[2 * i + 1] & 0x3F, ty[i] if i < len(ty) else 255) for i in range(len(ot) // 2)]
    return float(h[1]), int(h[2]), lc, objs, ys


def parts(objs, ys):
    """[(part, type, [lines...])] one item per object (and the HUD)"""
    out = []
    n = len(ys)
    first = objs[0][0] if objs else n
    out.append(("hud", None, [l for y in ys[:first] for l in cells_lines(y)], []))
    seen1 = False
    pre = []
    for i, (e, c, t) in enumerate(objs):
        e2 = objs[i + 1][0] if i + 1 < len(objs) else n
        ent = ys[e:e2] if e2 > e else []
        lines = [l for y in ent for l in cells_lines(y)]
        if c == 1:
            seen1 = True
            p = "walker" if t in WALK else "gunman" if t == 0x02 else "bike" if t == 0x05 else "enemy"
        elif c == 2:
            p = "prop"
        elif seen1:
            p = "boom"
        else:
            p = "pre0"
        out.append([p, t, lines, ent])
        if p == "pre0":
            pre.append(len(out) - 1)
    robo = [k for k in pre if len(out[k][3]) >= 3]
    if robo:
        r = robo[-1]
        out[r][0] = "robo"
        for k in pre:
            if k < r:
                out[k][0] = "shot"
            elif k > r:
                out[k][0] = "bullet"
    return out


def main(runs):
    for run in runs:
        bywalk = defaultdict(list)
        feet = Counter()
        partmax_feet = defaultdict(Counter)
        mism = 0
        for ln in open(run + "/k4m_pics.txt"):
            if not ln.startswith("P "):
                continue
            t, tick, lc, objs, ys = parse(ln)
            ps = parts(objs, ys)
            cnt = [0] * 212
            per = defaultdict(lambda: [0] * 212)
            nw = 0
            flines = set()
            for p, ty, lines, ent in ps:
                for l in lines:
                    cnt[l] += 1
                    per[p][l] += 1
                if p == "walker" and lines:
                    nw += 1
                    vis = [y for y in ent if y != 0xE0]
                    lo = max((y + 1 if y < 241 else y + 1 - 256) for y in vis)
                    feet[lo] += 1
                    flines.add(lo)
            if cnt != list(lc):
                mism += 1
            m = max(cnt)
            l = cnt.index(m)
            bywalk[nw].append((m, l, t, tick, {k: v[l] for k, v in per.items() if v[l]}))
            for fl in flines:
                for k, v in per.items():
                    seg = v[fl:fl + 16]
                    if seg:
                        partmax_feet[k][max(seg)] += 1
        print(f"{run}: pictures {sum(len(v) for v in bywalk.values())}, reconstruction != LINECNT in {mism}")
        for nw in sorted(bywalk):
            rs = bywalk[nw]
            top = max(rs, key=lambda r: r[0])
            hist = Counter(r[0] for r in rs)
            print(f"  walkers {nw}: {len(rs)} pictures; the most a line {top[0]} (line {top[1]}, t {top[2]:.1f}, tick {top[3]}: "
                  f"{top[4]}); most-a-line histogram {dict(sorted(hist.items()))}")
        print("  walkers' lowest cell's first line (cells): " + " ".join(f"{k}:{v}" for k, v in sorted(feet.items())))
        print("  on a walker's lowest band (16 lines from its lowest cell), each part's most a line (pictures):")
        for k in sorted(partmax_feet):
            print(f"    {k}: " + " ".join(f"{a}:{b}" for a, b in sorted(partmax_feet[k].items())))


if __name__ == "__main__":
    main(sys.argv[1:])
