#!/usr/bin/env python3
"""The V9990's P1 picture by numpy (jy4, 2026-12-18), the same as tools/v9990screen.py's (check: that tool's picture of the same
dump, pixel by pixel), some 40 times faster: for whole stretches of frames (tools/v9k/jy4/burst.tcl's .jyb files).

    fastp1.py check PREFIX...            dumps of tools/v9k/bn2/bnshot.tcl drawn by both
    fastp1.py sheet OUT.png COLS FILE.jyb [FIRST-LAST[/STEP]]   frames of a burst (their first line's memory), full size
    fastp1.py list FILE.jyb              a line a frame: the pixels that are not black, that differ from the frame before
    fastp1.py window FILE.jyb FIRST-LAST REF ...   a window's frames: the pixels lit, those that came and went since the frame
                                         before, and the lit ones that are more than a step away from the frame REF's
"""
import struct
import sys
import zlib
from pathlib import Path

import numpy as np

W, H = 256, 212


class Pic:
    """regs (64), pal (256), vram (np.uint8, 512 KB): the picture of lines y0 to y1."""

    def __init__(self, vram):
        self.v = vram

    def layer(self, name, pat, sx, sy):
        v = self.v
        ys, xs = (np.arange(H) + sy) & 511, (np.arange(W) + sx) & 511
        nm = v[name:name + 0x2000].view("<u2").reshape(64, 64) & 0x1FFF
        n = nm[ys >> 3][:, xs >> 3].astype(np.int64)
        ad = pat + (n >> 5) * 1024 + ((ys & 7) * 128)[:, None] + (n & 31) * 4 + ((xs & 7) >> 1)[None]
        b = v[ad]
        return np.where(xs & 1, b & 15, b >> 4)

    def index(self, r):
        """(palette index, 255 the backdrop) with the sprites; the sprites a line."""
        ax, ay = int(r[19]) + 8 * int(r[20]), int(r[17]) + 256 * int(r[18] & 1)
        bx, by = int(r[23]) + 8 * int(r[24]), int(r[21]) + 256 * int(r[22] & 1)
        pa, pb = self.layer(0x7C000, 0, ax, ay), self.layer(0x7E000, 0x40000, bx, by)
        oa, ob = (int(r[13]) & 3) << 4, (int(r[13]) & 12) << 2
        out = np.where(pa > 0, pa + oa, np.where(pb > 0, pb + ob, 255)).astype(np.int64)
        info = (pa > 0).astype(np.int64)
        cnt = np.zeros(H, np.int64)
        if r[8] & 0x40:
            return out, cnt
        win = (int(r[25]) & 0x0E) << 14
        t = self.v[0x3FE00:0x3FE00 + 500].reshape(125, 4).astype(np.int64)
        for y, n, x, a in t:
            ys = (y + 1 + np.arange(16)) & 255
            ok = ys < H
            cntok = np.zeros(16, bool)
            cntok[ok] = cnt[ys[ok]] < 16
            cnt[ys[ok]] += 1
            if a & 0x10 or not cntok.any():
                continue
            sx = x + 256 * (a & 3)
            if sx > 1008:
                sx -= 1024
            base = win + 128 * (n & 0xF0) + 8 * (n & 15)
            b = self.v[base + np.arange(16)[:, None] * 128 + np.arange(8)[None]]
            px = np.empty((16, 16), np.int64)
            px[:, 0::2], px[:, 1::2] = b >> 4, b & 15
            x0, x1 = max(0, -sx), min(16, W - sx)
            if x0 >= x1:
                continue
            rows = np.nonzero(cntok)[0]
            p = px[rows][:, x0:x1]
            yy = ys[rows][:, None]
            xx = (sx + np.arange(x0, x1))[None]
            lev = 1 if a & 0x20 else 2
            cur = info[yy, xx]
            m = (p > 0) & (cur < lev)
            o = out[yy, xx]
            o[m] = p[m] + ((a >> 2) & 0x30)
            out[yy, xx] = o
            cur[p > 0] = 2
            info[yy, xx] = cur
        return out, cnt


def colours(pal):
    p = np.frombuffer(bytes(pal), np.uint8).reshape(64, 4)[:, :3] & 31
    return p.astype(np.int64)


def draw(vram, segs):
    """segs: [(first line, regs, pal)]: the picture (212, 256, 3) in 5 bits, the sprites a line."""
    pic, cnt = np.zeros((H, W, 3), np.int64), np.zeros(H, np.int64)
    p, done = Pic(vram), {}
    for k, (y0, r, pal) in enumerate(segs):
        y1 = segs[k + 1][0] if k + 1 < len(segs) else H
        c = colours(pal)
        bd = c[r[15] & 63]
        if not r[8] & 0x80:
            pic[y0:y1] = bd
            continue
        key = bytes([r[8] & 0x40, r[13], r[25]]) + bytes(r[17:25])
        if key not in done:
            done[key] = p.index(r)
        ix, n = done[key]
        pic[y0:y1] = np.where((ix[y0:y1] == 255)[..., None], bd, c[np.minimum(ix[y0:y1], 63)])
        cnt[y0:y1] = n[y0:y1]
    return pic, cnt


def burst(path):
    """The frames of a .jyb: dicts t, segs, v0, v1 (the memory at the first and the last line), m (the RAM or None)."""
    f = open(path, "rb")
    out, v, cur = [], None, None
    while True:
        h = f.read(17)
        if len(h) < 17:
            break
        k, t, line, n = struct.unpack("<c d i i".replace(" ", ""), h)
        d = f.read(n)
        if k == b"R":
            if line == 0:
                cur = {"t": t, "segs": [], "v0": None, "v1": None, "m": None}
                out.append(cur)
            cur["segs"].append((line, d[:64], d[64:]))
        elif k == b"V":
            if n:
                v = np.frombuffer(zlib.decompress(d), np.uint8)
            cur["v0" if line == 0 else "v1"] = v
        elif k == b"M":
            cur["m"] = zlib.decompress(d)
    return [x for x in out if x["v1"] is not None]


def frame(x):
    """A burst's frame: the memory at its first line; from the line where the display comes on in it, the memory at its last line
    (what was written while it was off)."""
    p, cnt = draw(x["v0"], x["segs"])
    on = [line for (line, r, _), (_, q, _) in zip(x["segs"][1:], x["segs"]) if r[8] & 0x80 and not q[8] & 0x80]
    if on and x["v1"] is not x["v0"]:
        q, c = draw(x["v1"], x["segs"])
        p[on[-1]:], cnt[on[-1]:] = q[on[-1]:], c[on[-1]:]
    return p, cnt


def sheet(pics, names, cols, out):
    from PIL import Image, ImageDraw
    rows = -(-len(pics) // cols)
    im = Image.new("RGB", (cols * 260, rows * 226), (70, 0, 70))
    dr = ImageDraw.Draw(im)
    for i, (p, n) in enumerate(zip(pics, names)):
        x, y = i % cols * 260 + 2, i // cols * 226 + 1
        im.paste(Image.fromarray((p * 255 // 31).astype(np.uint8)), (x, y))
        dr.text((x, y + 213), n, fill=(255, 255, 255))
    im.save(out)


def span(s, n):
    if not s:
        return list(range(n))
    s, _, st = s.partition("/")
    a, _, b = s.partition("-")
    return list(range(int(a), min(n, int(b or a) + 1), int(st or 1)))


def main(argv):
    if argv[1] == "check":
        sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bn2"))
        import shot
        import v9990screen as S
        bad = 0
        for pre in argv[2:]:
            a, _ = shot.frame(pre)
            d = S.load(pre)
            segs = [(y, bytes(d.regs), bytes(p)) for y, p in d.bands] or [(0, bytes(d.regs), bytes(d.pal))]
            b, _ = draw(np.frombuffer(d.vram, np.uint8), segs)
            n = int((a != b).any(2).sum())
            bad += n > 0
            print(pre, n, "pixels differ")
        return bad > 0
    if argv[1] == "sheet":
        fr = burst(argv[4])
        ids = span(argv[5] if len(argv) > 5 else "", len(fr))
        sheet([frame(fr[i])[0] for i in ids], [f"{i} {fr[i]['t']:.3f}" for i in ids], int(argv[3]), argv[2])
        return 0
    if argv[1] == "list":
        last = None
        for i, x in enumerate(burst(argv[2])):
            p, cnt = frame(x)
            d = -1 if last is None else int((p != last).any(2).sum())
            last = p
            r = x["segs"][0][1]
            print(f"{i} t {x['t']:.4f} lit {int(p.any(2).sum())} differ {d} most {int(cnt.max())} R8 {r[8]:02X} R15 {r[15]} "
                  f"A {r[19] + 8 * r[20]},{r[17] + 256 * (r[18] & 1)} segs {len(x['segs'])}")
        return 0
    if argv[1] == "window":
        fr = burst(argv[2])
        ref = [(int(a), frame(fr[int(a)])[0]) for a in argv[4:]]
        prev = None
        for i in span(argv[3], len(fr)):
            p = frame(fr[i])[0]
            lit = p.any(2)
            odd = [int((lit & (np.abs(p - q) > 1).any(2)).sum()) for _, q in ref]
            off = int((prev & ~lit).sum()) if prev is not None else 0
            on = int((lit & ~prev).sum()) if prev is not None else 0
            print(f"{i} lit {int(lit.sum())} on {on} off {off}; lit and not as " + ", ".join(f"frame {k}: {n}" for (k, _), n in zip(ref, odd)))
            prev = lit
        return 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
