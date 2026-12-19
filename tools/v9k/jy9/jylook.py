#!/usr/bin/env python3
"""jylook.py (jy9, 2026-12-18): the frames of a run as the screen shows them (tools/v9k/jy4/burst.tcl's .jyb), to be looked at.

  jylook.py strip OUT.png FILE.jyb[,FILE.jyb...] [--from T --to T] [--step N] [--box X,Y,W,H] [--scale S] [--cols C] [--max N]
        the pictures one after the other (a picture: the frames in a row that are the same), each with its time and its frames
  jylook.py blink OUT.png FILE.jyb[,...] [--from T --to T] [--min PX] [--top N] [--scale S]
        what is there for one picture only, or away for one: pixels that are the same in the pictures before and after and not
        in this one. The largest blobs, each with the three pictures beside one another
  jylook.py list FILE.jyb[,...]       a line a picture: its first frame's time, its frames, the pixels changed and their box
  jylook.py torn FILE.jyb[,...]       the frames whose memory changed while they were drawn, where that shows
T in the machine's seconds (the bursts' own); a .jyb file given as a run's folder: all of its f1.jyb, f2.jyb, ... in their order."""
import argparse
import pickle
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "jy4"))
import fastp1 as F  # noqa: E402


LOOK = Path.home() / "msxports-work/v9k/jy9_runs/look"         # the pictures of a burst, kept from one call to the next


def files(spec):
    out = []
    for s in spec.split(","):
        p = Path(s)
        out += sorted((q for q in p.glob("*.jyb")), key=lambda q: (len(q.stem), q.stem)) if p.is_dir() else [p]
    return out


def stream(path):
    """fastp1.burst, a frame at a time"""
    import struct
    import zlib
    v = cur = None
    with open(path, "rb") as f:
        while True:
            h = f.read(17)
            if len(h) < 17:
                return
            k, t, line, n = struct.unpack("<cdii", h)
            d = f.read(n)
            if k == b"R":
                if line == 0:
                    cur = {"t": t, "segs": [], "v0": None, "v1": None}
                cur["segs"].append((line, d[:64], d[64:]))
            elif k == b"V":
                if n:
                    if len(d) < n:                      # (a run that ended amid a burst)
                        return
                    v = np.frombuffer(zlib.decompress(d), np.uint8)
                cur["v0" if line == 0 else "v1"] = v
                if line:
                    yield cur


def pictures(spec, t0=0.0, t1=1e9):
    """[(time, frames, picture uint8 212 x 256 x 3 of 5 bits, most sprites a line)] and the frames torn [(time, pixels, box)]"""
    out, torn = [], []
    for f in files(spec):
        c = LOOK / f"{f.resolve().parent.name}_{f.stem}.look"
        if c.exists() and c.stat().st_mtime > f.stat().st_mtime:
            a, b = pickle.load(open(c, "rb"))
        else:
            a, b = [], []
            for x in stream(f):
                p, cnt = F.frame(x)
                p = p.astype(np.uint8)
                if x["v1"] is not x["v0"] and x["segs"][0][1][8] & 0x80:
                    q = F.draw(x["v1"], x["segs"])[0]
                    m = (p != q).any(2)
                    if m.any():
                        ys, xs = np.nonzero(m)
                        b.append((x["t"], int(m.sum()), (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))))
                if a and (a[-1][2] == p).all():
                    a[-1][1] += 1
                else:
                    a.append([x["t"], 1, p, int(cnt.max())])
            c.parent.mkdir(exist_ok=True)
            pickle.dump((a, b), open(c, "wb"), protocol=4)
        out += a
        torn += b
    return [x for x in out if t0 <= x[0] <= t1], [x for x in torn if t0 <= x[0] <= t1]


def rgb(p):
    return (p.astype(np.int64) * 255 // 31).astype(np.uint8)


def label(m):
    """the blobs of a mask, its points 6 apart at the most: [(pixels, x0, y0, x1, y1)]"""
    g = 6
    h, w = m.shape
    c = np.zeros((-(-h // g), -(-w // g)), bool)
    ys, xs = np.nonzero(m)
    c[ys // g, xs // g] = True
    seen = np.zeros_like(c)
    out = []
    for y, x in zip(*np.nonzero(c)):
        if seen[y, x]:
            continue
        st, pts = [(y, x)], []
        seen[y, x] = True
        while st:
            a, b = st.pop()
            pts.append((a, b))
            for i in range(max(0, a - 1), min(c.shape[0], a + 2)):
                for j in range(max(0, b - 1), min(c.shape[1], b + 2)):
                    if c[i, j] and not seen[i, j]:
                        seen[i, j] = True
                        st.append((i, j))
        z = np.zeros_like(c)
        for a, b in pts:
            z[a, b] = True
        k = z[ys // g, xs // g]
        out.append((int(k.sum()), int(xs[k].min()), int(ys[k].min()), int(xs[k].max()), int(ys[k].max())))
    return sorted(out, reverse=True)


def sheet(tiles, names, cols, out, pad=14):
    from PIL import Image, ImageDraw
    if not tiles:
        print("nothing")
        return
    w, h = max(t.size[0] for t in tiles) + 4, max(t.size[1] for t in tiles) + pad
    im = Image.new("RGB", (cols * w, -(-len(tiles) // cols) * h), (70, 0, 70))
    dr = ImageDraw.Draw(im)
    for i, (t, n) in enumerate(zip(tiles, names)):
        x, y = i % cols * w + 2, i // cols * h
        im.paste(t, (x, y))
        dr.text((x, y + t.size[1]), n, fill=(255, 255, 255))
    im.save(out)
    print(out, len(tiles), im.size)


def tile(p, box, s):
    from PIL import Image
    x, y, w, h = box
    return Image.fromarray(rgb(p[y:y + h, x:x + w])).resize((w * s, h * s), Image.NEAREST)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["strip", "blink", "list", "torn"])
    ap.add_argument("a", nargs="+")
    ap.add_argument("--from", dest="t0", type=float, default=0.0)
    ap.add_argument("--to", dest="t1", type=float, default=1e9)
    ap.add_argument("--step", type=int, default=1)
    ap.add_argument("--box", default="0,0,256,212")
    ap.add_argument("--scale", type=int, default=1)
    ap.add_argument("--cols", type=int, default=6)
    ap.add_argument("--max", type=int, default=60)
    ap.add_argument("--min", type=int, default=24)
    ap.add_argument("--top", type=int, default=24)
    z = ap.parse_args()
    box = tuple(int(v) for v in z.box.split(","))
    spec = z.a[-1]
    pics, torn = pictures(spec, z.t0, z.t1)
    if z.what == "torn":
        print(len(torn), "frames changed under the beam where it shows")
        for t in torn[:60]:
            print(f"  {t[0]:.4f} {t[1]} px {t[2]}")
        return
    if z.what == "list":
        last = None
        for t, n, p, c in pics:
            d = ""
            if last is not None:
                m = (p != last).any(2)
                ys, xs = np.nonzero(m)
                d = f"{int(m.sum())} px x {xs.min()}-{xs.max()} y {ys.min()}-{ys.max()}" if m.any() else "same"
            last = p
            print(f"{t:.4f} {n} frames, lit {int(p.any(2).sum())}, most {c}; {d}")
        return
    if z.what == "strip":
        sel = pics[::z.step][:z.max]
        sheet([tile(p, box, z.scale) for _, _, p, _ in sel], [f"{t:.3f} x{n}" for t, n, _, _ in sel], z.cols, z.a[0])
        return
    found = []
    for i in range(1, len(pics) - 1):
        a, b, c = pics[i - 1][2], pics[i][2], pics[i + 1][2]
        m = (a == c).all(2) & (a != b).any(2)
        if m.sum() < z.min:
            continue
        for n, x0, y0, x1, y1 in label(m):
            if n >= z.min:
                found.append((n, i, x0, y0, x1, y1))
    found.sort(reverse=True)
    print(f"{len(pics)} pictures, {len(found)} things of {z.min} px or more there, or away, for one picture")
    tiles, names = [], []
    for n, i, x0, y0, x1, y1 in found[:z.top]:
        x, y = max(0, min(x0 - 12, 256 - 96)), max(0, min(y0 - 12, 212 - 72))
        w, h = max(96, min(256 - x, x1 - x + 13)), max(72, min(212 - y, y1 - y + 13))
        print(f"  {pics[i][0]:.4f} x{pics[i][1]} {n} px x {x0}-{x1} y {y0}-{y1}; most sprites {pics[i - 1][3]} {pics[i][3]} {pics[i + 1][3]}")
        for k in (i - 1, i, i + 1):
            tiles.append(tile(pics[k][2], (x, y, w, h), z.scale))
            names.append(f"{pics[k][0]:.3f} x{pics[k][1]}" + (f" <- {n} px" if k == i else ""))
    if len(z.a) > 1:
        sheet(tiles, names, 6, z.a[0])


if __name__ == "__main__":
    main()
