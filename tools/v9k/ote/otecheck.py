#!/usr/bin/env python3
"""otecheck.py CAP [--every N] (step ote, 2026-12-23): the model (otemodel.py) against MAME's frames of the ending (CAP: endcap.lua's folder: every frame's picture, state.txt).

Each frame of states 2 to 6: MAME's lines 14 to 225, their colours to the chip's 5 bits, must be the model's dots; the port's own lines, which the arcade has not, are drawn into MAME's
picture first. Only data whose text adds no time can be held against the arcade's: OTE_OUT=folder mkv9end.py --portline "..." writes such, and OTE_OUT=folder takes them here. Reports the frames that differ, and the colours' distance (CIELAB) of the chip's 5 bits from the arcade's 8, by object."""
import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import otecom as C  # noqa: E402
import otemodel as O  # noqa: E402

FIRST = 946                                     # (endcap.lua: snap 0000 is END_AT - 4)


def lab(rgb):
    v = np.asarray(rgb, float) / 255
    v = np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)
    x = v @ np.array([[.4124564, .3575761, .1804375], [.2126729, .7151522, .0721750], [.0193339, .1191920, .9503041]]).T / np.array([.95047, 1, 1.08883])
    f = np.where(x > 216 / 24389, np.cbrt(x), (24389 / 27 * x + 16) / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


class Mame:
    def __init__(self, cap, model):
        self.cap, self.m = Path(cap), model
        a = model.arcade
        if a.ext:
            raise SystemExit(f"otecheck: these data's text makes state 4 {a.ext} frames longer than the arcade's")
        self.col = np.zeros((8 * len(a.rows), 8 * C.CW), int)               # the port's lines alone: their pens
        for r in range(a.first, a.first + 2 * len(a.lines), 2):
            self.col[8 * r:8 * r + 8] = np.concatenate([a.glyph(c) for c in a.rows[r]], 1)
        self.lut = np.zeros((16, 3), int)
        for p, c in C.E.PENS.items():
            self.lut[p] = c

    def frame(self, f, port=True):
        """MAME's picture of frame F, 240 x 256 x 3 of 8 bits, with the port's lines"""
        im = np.asarray(Image.open(self.cap / f"snap/robocop/{f - FIRST:04d}.png").convert("RGB")).astype(int)
        if port and f >= C.S4:
            s, _ = C.places(f)
            n = np.arange(C.PIC_H) + s
            ok = (n >= 0) & (n < len(self.col))
            pen = np.zeros((C.PIC_H, 8 * C.CW), int)
            pen[ok] = self.col[n[ok]]
            box = im[C.MAME_Y:C.MAME_Y + C.PIC_H, C.TEXT_X:C.TEXT_X + 8 * C.CW]
            box[pen > 0] = C.faded(self.lut, C.level("T", f))[pen[pen > 0]]
        return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cap")
    ap.add_argument("--every", type=int, default=1)
    o = ap.parse_args()
    m = O.Model()
    s = Mame(o.cap, m)
    bad, n, outside = [], 0, 0
    names = ("the car and RoboCop", "the skyline", "the letters")
    dist = {k: [0.0, 0, 0.0] for k in names}
    car = C.Arcade().car >= 0
    for f in range(C.S2, C.S0, o.every):
        im = s.frame(f)
        outside += int(im[:14].any() or im[226:].any())
        got, want = m.picture(f), O.pack15(C.five(im[14:226]))
        n += 1
        if (got != want).any():
            y, x = np.nonzero(got != want)
            q = np.stack([got >> 10, got >> 5 & 31, got & 31], -1).astype(int) - C.five(im[14:226])
            bad.append((f, len(y), int(abs(q).max()), (int(y.min()), int(y.max()), int(x.min()), int(x.max()))))
        if f % 40 == 0 and C.S3 <= f < C.S6:
            w = im[14:226]
            d = np.sqrt(((lab(w) - lab(C.five(w) * 255 / 31)) ** 2).sum(-1))
            box = np.zeros((212, 256), bool)
            box[C.WIN:C.WIN + C.PIC_H, :C.PIC_W] = car
            win = np.zeros((212, 256), bool)
            win[C.WIN:C.WIN + 107, :C.PIC_W] = ~car[:107]
            for k, w_ in zip(names, (box, win, ~box & ~win & w.any(-1))):
                if w_.any():
                    e = dist[k]
                    e[0] += d[w_].sum()
                    e[1] += int(w_.sum())
                    e[2] = max(e[2], d[w_].max())
    print(f"{n} frames of states 2 to 6: {n - len(bad)} equal dot for dot at the chip's 5 bits a channel; {len(bad)} not; "
          f"{outside} frames with anything outside the V9990's lines")
    fades = [b for b in bad if b[0] < C.S3 or b[0] >= C.S6]
    print(f"  of these {len(fades)} in the two fades, off by {max((b[2] for b in fades), default=0)} of 31 at the most")
    rest = [b for b in bad if b not in fades]
    for b in rest[:12]:
        print("  frame %d: %d dots, %d of 31 at the most, lines %d-%d, x %d-%d" % (*b[:3], *b[3]))
    for k, (t, c, w) in dist.items():
        print(f"  {k}: mean dE {t / max(c, 1):.2f}, the worst {w:.2f}")
    return len(rest) > 0 or max((b[2] for b in fades), default=0) > 1


if __name__ == "__main__":
    sys.exit(main())
