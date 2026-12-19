#!/usr/bin/env python3
"""j8over.py (jy8, 2026-12-18): round 4's lines over 16 sprites, as a player sees them: what is missing, where, how long.

    j8over.py ROM-PREFIX RUN...

RUN: a run with every picture's bytes (j4.bin) and frames (j4.jyb; tools/v9k/jy4/j4run.tcl). Each frame with a line of more than 16 is
drawn twice, as the V9990 does (the 17th sprite and on of a line are left out) and with all of them; what differs is missing on the
screen. For each object: the frames, the pixels, the lines, the stretch of the round. Then each stretch of pictures in a row."""
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / d) for d in ("tools/v9k/jy4", "tools/v9k/jy3", "tools/v9k/jy6")]
import fastp1 as F  # noqa: E402
import j4chk as J  # noqa: E402


THINGS = ["M4_" + k for k in "SPARK SOL HELP MARK HELD SLAB PMID PCAP PROD PCOL ROLL MAG LIFT VEH RIDER ARM CLAW CLAWF TIP W3 FB FBF GCOV VCOV".split()]


def owners(v, r, limit):
    """the table's entry that shows at each pixel (-1 none: a layer), as fastp1.Pic.index draws, `limit` sprites a line at most"""
    p = F.Pic(v)
    ax, ay = int(r[19]) + 8 * int(r[20]), int(r[17]) + 256 * int(r[18] & 1)
    info = (p.layer(0x7C000, 0, ax, ay) > 0).astype(np.int64)
    own, cnt = np.full((F.H, F.W), -1), np.zeros(F.H, np.int64)
    win = (int(r[25]) & 0x0E) << 14
    for i, (y, n, x, a) in enumerate(v[0x3FE00:0x3FE00 + 500].reshape(125, 4).astype(np.int64)):
        ys = (y + 1 + np.arange(16)) & 255
        ok = ys < F.H
        can = np.zeros(16, bool)
        can[ok] = cnt[ys[ok]] < limit
        cnt[ys[ok]] += 1
        if a & 0x10 or not can.any():
            continue
        sx = x + 256 * (a & 3)
        sx -= 1024 if sx > 1008 else 0
        b = v[win + 128 * (n & 0xF0) + 8 * (n & 15) + np.arange(16)[:, None] * 128 + np.arange(8)[None]]
        px = np.stack([b >> 4, b & 15], -1).reshape(16, 16)
        x0, x1 = max(0, -sx), min(16, F.W - sx)
        if x0 >= x1:
            continue
        rows = np.nonzero(can)[0]
        q, yy, xx = px[rows][:, x0:x1] > 0, ys[rows][:, None], (sx + np.arange(x0, x1))[None]
        cur = info[yy, xx]
        m = q & (cur < (1 if a & 0x20 else 2))
        o = own[yy, xx]
        o[m] = i
        own[yy, xx] = o
        cur[q] = 2
        info[yy, xx] = cur
    return own, cnt


def main(argv):
    for run in argv[2:]:
        c = J.Check(run, argv[1], hooks=True)
        c.run()
        eq = sorted([(v, k) for k, v in c.o.items() if k in THINGS] + [(v, k) for k, v in c.e.items() if re.fullmatch(r"V9_(SH|GR|SM|EB|EBD|EBF|W1|CAR|EXPL|W2)_BASE", k)])
        ety = sorted((b, f"a man of type ${t:02X}") for t, (b, n, fl) in c.ety.items() if fl & 0x80)

        def name(n):
            if isinstance(n, str):
                return "RoboCop"
            a = [x for x in eq if x[0] <= n][-1:] + [x for x in ety if x[0] <= n][-1:]
            return max(a)[1] if a else str(n)
        tot, spans, frames, over = defaultdict(lambda: [0, 0, 0, 999, 0]), [], 0, 0
        for fr in J.frames(Path(run) / "j4.jyb"):
            n = fr["n"]
            if n not in c.done or not fr["segs"][0][1][8] & 0x80:
                continue
            frames += 1
            p, cam, objs, blink, left = c.done[n]
            r = fr["segs"][0][1]
            a, cnt = owners(fr["v0"], r, 16)
            if cnt.max() <= 16:
                continue
            over += 1
            b, _ = owners(fr["v0"], r, 999)
            d = a != b
            c.nhud = c.hud_n(p, cam)
            real, exp, _, first = c.table(p, objs, cam, blink)
            exp = [q for q in exp if q[6] not in left]
            lost = defaultdict(int)
            for i, k in zip(*np.unique(b[d], return_counts=True)):
                who = "the HUD" if i < first else name(objs[exp[i - first][6]][0]) if i - first < len(exp) else "?"
                lost[who] += int(k)
                ys = np.nonzero(d & (b == i))[0]
                t = tot[who]
                t[1] += int(k)
                t[3], t[4] = min(t[3], int(ys.min())), max(t[4], int(ys.max()))
            for who, k in lost.items():
                tot[who][0] += 1
                tot[who][2] = max(tot[who][2], k)
            if spans and n - spans[-1][1] <= 12:
                spans[-1][1] = n
                spans[-1][3] += 1
            else:
                spans.append([n, n, cam, 1, defaultdict(int), 0])
            for who, k in lost.items():
                spans[-1][4][who] = max(spans[-1][4][who], k)
            spans[-1][5] = max(spans[-1][5], int(cnt.max()))
        print(f"{run}: {frames} frames drawn, {over} with a line over 16")
        for who, (f, k, most, y0, y1) in sorted(tot.items(), key=lambda q: -q[1][1]):
            print(f"   {who}: {f} frames, {k} pixels, at most {most} in one, lines {y0}-{y1}")
        for n0, n1, cam, k, who, most in spans:
            if max(who.values(), default=0) >= 16:
                print(f"     pictures {n0}-{n1} ({k} frames) camera {cam}: {most} on a line; at most " + ", ".join(f"{w} {v} px" for w, v in who.items()))


if __name__ == "__main__":
    main(sys.argv)
