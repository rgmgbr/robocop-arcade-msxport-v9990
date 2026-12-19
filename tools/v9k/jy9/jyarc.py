#!/usr/bin/env python3
"""jyarc.py (jy9, 2026-12-18): what the port's screen shows in the arena beside the arcade's own picture of the same tick, no model between.

    jyarc.py RUN MAMERUN [--off N] [--from TICK --to TICK] [--min PX] [--top N] [--sheet OUT.png] [--scale S] [--pairs]

RUN: a run of tools/v9k/jy5/r4sync.tcl with the keys of jy1's MAMERUN, its frames in a row (tools/v9k/jy4/burst.tcl: f1.jyb, f2.jyb ...) and
jyarc.tcl's jyarc.txt. The arcade's picture of a tick is jycom.py's (layers, sprite list, palette; proved equal to MAME's snapshots), its raster
lines 36 to 247 = the port's 212; its text layer is left out and so are the port's pixels under its HUD's sprites.
The port's colours are not the arcade's, so each pair (the arcade's palette number, the port's colour) is counted over the whole run: a pixel is
"other" where its pair is rare for that number (under 2 % of it) and the port's colour is far from the arcade's (CIELAB, over 18).
Prints the pairs that are common and yet far (--pairs: what is always drawn in another colour), then the largest blobs of other pixels, each
with its tick, its box, and who has cells there in the arcade's list."""
import argparse
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "jy1"), str(HERE.parent / "jy4"), str(HERE)]
import fastp1 as F  # noqa: E402
import jycom as J  # noqa: E402
from jylook import label, stream  # noqa: E402

TOP = 28                                                        # the picture's row (raster 36) that is the port's line 0


def lab(c):
    c = np.asarray(c, float) / 255
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    x = c @ np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]]).T / np.array([0.9505, 1.0, 1.089])
    f = np.where(x > 0.008856, np.cbrt(x), 7.787 * x + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def shown(run):
    """[(time from which it is shown, tick, HUD's sprites)] in their order"""
    out, e = [], None
    for ln in open(run / "jyarc.txt"):
        p = ln.split()
        if p[0] == "E":
            e = (int(p[2]), int(p[3]))
        elif p[0] == "S" and e:
            out.append((float(p[1]), *e))
            e = None
    return out


def arcade(run, t, flash=True):
    fi = run.first_frame(t)
    if fi is None or t not in run.ticks:
        return None
    return J.picture(run, fi, t, None, flash)[0][TOP:TOP + 212]


def owners(run, t, box):
    """who has cells in the box (port's lines) at the tick"""
    x0, y0, x1, y1 = box
    c = Counter()
    own = run.own.get(t)
    for code, pal, fx, fy, x, y, k, ow in J.spr_cells(run.ticks[t][2], own[1] if own else None):
        a, b = x, y - J.VIS0 - TOP
        if a < x1 + 1 and a + 16 > x0 and b < y1 + 1 and b + 16 > y0:
            c[ow] += 1
    return dict(c.most_common(4))


def name(run, t, ow):
    """an owner's code as a name (the trace's objects)"""
    tr = run.trace.get(t)
    if tr and ow and ow[0] == "o" and ow[1:].isdigit() and int(ow[1:]) in tr["objs"]:
        o = tr["objs"][int(ow[1:])]
        return f"{J.TYPES.get(o['type'], hex(o['type']))}{'*' if o['flash'] not in ('0', '00') else ''}"
    return str(ow)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run", type=Path)
    ap.add_argument("mame")
    ap.add_argument("--off", type=int)
    ap.add_argument("--from", dest="t0", type=int, default=0)
    ap.add_argument("--to", dest="t1", type=int, default=10 ** 9)
    ap.add_argument("--min", type=int, default=24)
    ap.add_argument("--top", type=int, default=40)
    ap.add_argument("--sheet")
    ap.add_argument("--scale", type=int, default=2)
    ap.add_argument("--cols", type=int, default=2)
    ap.add_argument("--pairs", action="store_true")
    ap.add_argument("--step", type=int, default=1)
    a = ap.parse_args()
    run = J.Run(a.mame)
    pal = np.asarray(run.pal)[:, :3].astype(int)
    plab = lab(pal)
    sh = shown(a.run)
    times = np.array([s[0] for s in sh])
    pics, last, seen = [], None, 0
    for f in sorted(a.run.glob("f*.jyb"), key=lambda q: (len(q.stem), q.stem)):
        for x in stream(f):
            i = int(np.searchsorted(times, x["t"], side="right")) - 1
            if i < 0 or i == last or not x["segs"][0][1][8] & 0x80:
                continue
            last = i
            seen += 1
            if seen % a.step:
                continue
            tick, hud = sh[i][1], sh[i][2]
            if not a.t0 <= tick <= a.t1:
                continue
            p = F.frame(x)[0].astype(np.int64)
            m = np.zeros((212, 256), bool)                      # the HUD's sprites
            tb = x["v0"][0x3FE00:0x3FE00 + 4 * hud].reshape(-1, 4).astype(int)
            for y, n, sx, at in tb:
                xx = sx + 256 * (at & 3)
                xx -= 1024 if xx > 1008 else 0
                yy = (y + 1) & 255
                if yy < 212 and not at & 0x10:
                    m[yy:yy + 16, max(0, xx):max(0, xx + 16)] = True
            pics.append((tick, x["t"], ((p[..., 0] << 10) | (p[..., 1] << 5) | p[..., 2]).astype(np.uint16), m))
    if not pics:
        sys.exit("no picture of the arena in the run's frames")
    clab = lab(np.stack([np.arange(32768) >> 10, (np.arange(32768) >> 5) & 31, np.arange(32768) & 31], -1) * 255 / 31)
    off = a.off
    if off is None:                                             # the tick that fits best, over a sample
        w = Counter()
        for tick, t, p, m in pics[:: max(1, len(pics) // 60)]:
            e = {}
            for o in (-1, 0, 1, 2, 3):
                q = arcade(run, tick + o)
                if q is not None:
                    e[o] = float(np.linalg.norm(plab[np.maximum(q, 0)] - clab[p], axis=-1)[~m].mean())
            if e:
                w[min(e, key=e.get)] += 1
        off = w.most_common(1)[0][0]
        print("the port's tick + N is the arcade's:", dict(w), "->", off)
    pair = defaultdict(int)
    tot = Counter()
    keep = []
    for tick, t, p, m in pics:
        best = None
        for fl in (True, False):
            q = arcade(run, tick + off, fl)
            if q is None:
                break
            e = np.linalg.norm(plab[np.maximum(q, 0)] - clab[p], axis=-1)
            e[m] = 0
            s = float(e.sum())
            if best is None or s < best[0]:
                best = (s, q, e)
        if best is None:
            continue
        _, q, e = best
        k, n = np.unique(q[~m] * 32768 + p[~m].astype(np.int64), return_counts=True)
        for kk, nn in zip(k.tolist(), n.tolist()):
            pair[kk] += nn
            tot[kk >> 15] += nn
        keep.append((tick, t, p, m, q.astype(np.int16), np.minimum(e, 255).astype(np.uint8)))
    print(f"{len(keep)} pictures of the port, ticks {keep[0][0]}-{keep[-1][0]}, beside {a.mame}'s")
    if a.pairs:
        rows = []
        for kk, nn in pair.items():
            n, c = kk >> 15, kk & 32767
            d = float(np.linalg.norm(plab[n] - clab[c]))
            if nn >= 400 and d > 18 and nn > 0.02 * tot[n]:
                rows.append((nn, n, c, d))
        print("common pairs that are far (pixels, the arcade's number and its colour -> the port's colour, dE, the share of the number):")
        for nn, n, c, d in sorted(rows, reverse=True)[:60]:
            print(f"  {nn:7d}  {n:4d} {tuple(int(v) for v in pal[n])} -> {tuple(int(v) * 255 // 31 for v in (c >> 10, (c >> 5) & 31, c & 31))}  dE {d:.0f}  {100 * nn / tot[n]:.0f} %")
    out = []
    n_other = 0
    for tick, t, p, m, q, e in keep:
        k, inv = np.unique(q.astype(np.int64) * 32768 + p, return_inverse=True)
        sh_ = np.array([pair.get(int(x), 0) / max(1, tot[int(x) >> 15]) for x in k])
        bad = (sh_[inv.reshape(q.shape)] < 0.02) & (e > 18) & ~m
        n_other += int(bad.sum())
        for b in label(bad) if bad.any() else []:
            if b[0] >= a.min:
                out.append((b[0], tick, t, b[1:], p, q, bad))
    out.sort(key=lambda r: -r[0])
    print(f"other pixels: {n_other} of {sum(int((~r[3]).sum()) for r in keep)}; blobs of {a.min} or more: {len(out)}")
    who = Counter()
    for n, tick, t, box, *_ in out:
        for ow in owners(run, tick + off, box):
            who[name(run, tick + off, ow)] += 1
    print("who stands in those blobs in the arcade:", dict(who.most_common(14)))
    for n, tick, t, box, *_ in out[:a.top]:
        print(f"  {n:5d} px  tick {tick + off} (port {tick}, {t:.3f} s)  x {box[0]}-{box[2]} y {box[1]}-{box[3]}  "
              f"{ {name(run, tick + off, o): c for o, c in owners(run, tick + off, box).items()} }")
    if a.sheet:
        done, cells = set(), []
        for n, tick, t, box, p, q, bad in out:
            if tick in done:
                continue
            done.add(tick)
            A = pal[np.maximum(q, 0)].astype(np.uint8)
            c = p.astype(int)
            B = (np.stack([c >> 10, (c >> 5) & 31, c & 31], -1) * 255 // 31).astype(np.uint8)
            C = (B // 3).astype(np.uint8)
            C[bad] = (255, 0, 255)
            im = Image.fromarray(np.concatenate([A, np.zeros((212, 4, 3), np.uint8), B, np.zeros((212, 4, 3), np.uint8), C], 1))
            im = im.resize((im.width * a.scale, im.height * a.scale), 0)
            g = Image.new("RGB", (im.width + 8, im.height + 16), (64, 0, 64))
            g.paste(im, (0, 0))
            ImageDraw.Draw(g).text((2, im.height + 2), f"arcade tick {tick + off} | the port, {t:.3f} s | {n} px", fill=(255, 255, 255))
            cells.append(g)
            if len(cells) == a.top:
                break
        if cells:
            w, h = cells[0].size
            rows = -(-len(cells) // a.cols)
            s = Image.new("RGB", (w * a.cols, h * rows))
            for i, g in enumerate(cells):
                s.paste(g, (w * (i % a.cols), h * (i // a.cols)))
            s.save(a.sheet)
            print(a.sheet, s.size)


if __name__ == "__main__":
    main()
