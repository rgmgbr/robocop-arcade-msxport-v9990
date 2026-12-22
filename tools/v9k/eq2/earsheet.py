#!/usr/bin/env python3
"""tools/v9k/eq2/earsheet.py (eq2a, 2026-12-21): a run of tools/v9k/eq2/ears.tcl drawn: how loud the music, the voices and the effects are, a quarter of a second
after another, over the passages, with each tune's start and each stretch without music.

    earsheet.py OUT.png RUN [--from=S] [--to=S] [--row=SECONDS] [--fxgain=G] [--mark=SECOND:TEXT,...]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ears  # noqa: E402
from earlib import HOP, TUNES, db  # noqa: E402

INK, SOFT, FAINT, PAPER, BAND = "#191919", "#666666", "#d9d9d9", "#ffffff", "#f3f3f1"
MUSIC, VOICES, EFFECTS = "#257de0", "#f47230", "#00b894"
S = 2                                               # drawn twice as large, then halved
LOW, HIGH = -66.0, -6.0
STEP = 25                                           # frames of 10 ms a point


def font(n, bold=False):
    for f, i in (("/System/Library/Fonts/Helvetica.ttc", 1 if bold else 0), ("/System/Library/Fonts/Supplemental/Arial.ttf", 0)):
        try:
            return ImageFont.truetype(f, n * S, index=i)
        except OSError:
            pass
    return ImageFont.load_default()


def draw(r, out, t0=None, t1=None, row=150.0, marks=()):
    t0, t1 = max(r.t0, t0 or 0), min(r.end, t1 or 1e9)
    rows = max(1, int(np.ceil((t1 - t0) / row - 0.02)))
    W, L, R, TOP, H, GAP = 1700, 56, 16, 74, 190, 64
    im = Image.new("RGB", (W * S, (TOP + rows * (H + GAP)) * S), PAPER)
    d = ImageDraw.Draw(im)
    f, fb, ft = font(12), font(12, True), font(17, True)
    text = lambda x, y, s, fnt=f, fill=SOFT, anchor="la": d.text((x * S, y * S), s, font=fnt, fill=fill, anchor=anchor)
    text(L, 10, f"{r.name}: {'an OPL4' if r.opl else 'no OPL4'}, {Path(r.prefix).name}", ft, INK)
    x = L
    for c, s in ((MUSIC, "the music" + (" (FM)" if r.opl else " (SCC and PSG)")), (VOICES, "the voices (wave part)" if r.opl else ""), (EFFECTS, "the effects" + ("" if r.opl else " and voices") + " (one SCC channel)")):
        if s:
            d.line([(x * S, 48 * S), ((x + 22) * S, 48 * S)], fill=c, width=3 * S)
            text(x + 28, 41, s, f, INK)
            x += 40 + int(d.textlength(s, font=f) / S) + 16
    text(W - R, 41, "loudness in dB under full scale (K weighted), a quarter of a second a point", f, SOFT, "ra")
    series = [(r.p("X"), EFFECTS)] + ([(r.p("R"), VOICES)] if r.opl else []) + [(r.music(), MUSIC)]
    quietly = ears.silences(r, 1.5)
    tn = r.tunes()
    w = W - L - R
    for k in range(rows):
        a, b = t0 + k * row, min(t0 + (k + 1) * row, t1)
        y0 = TOP + k * (H + GAP) + 18
        X = lambda t: L + (t - a) / row * w
        Y = lambda v: y0 + (HIGH - np.clip(v, LOW, HIGH)) / (HIGH - LOW) * H
        # the passages
        ts = [a] + [t for t, _ in r.states if a < t < b] + [b]
        spans = []
        for u, v in zip(ts, ts[1:]):
            p = r.place(u + 1e-4)
            if spans and spans[-1][2] == p:
                spans[-1][1] = v
            else:
                spans.append([u, v, p])
        for u, v, p in spans:
            if ears.ORDER.index(p) % 2 == 0 if p in ears.ORDER else False:
                d.rectangle([X(u) * S, y0 * S, X(v) * S, (y0 + H) * S], fill=BAND)
        for v in range(-60, 0, 10):
            d.line([(L * S, Y(v) * S), (X(b) * S, Y(v) * S)], fill=FAINT, width=S)
            text(L - 6, Y(v), f"{v}", f, SOFT, "rm")
        for u, v, p in spans:
            if X(v) - X(u) > d.textlength(p, font=fb) / S + 4:
                text(X(u) + 3, y0 - 15, p, fb, INK)
            d.line([(X(u) * S, (y0 - 14) * S), (X(u) * S, (y0 + H) * S)], fill=SOFT, width=S)
        for t in np.arange(np.ceil(a / 10) * 10, b, 10):
            d.line([(X(t) * S, (y0 + H) * S), (X(t) * S, (y0 + H + 4) * S)], fill=SOFT, width=S)
            if t % 30 == 0:
                text(X(t), y0 + H + 6, f"{t:.0f} s", f, SOFT, "ma")
        for u, v in quietly:
            if v > a and u < b:
                u, v = max(u, a), min(v, b)
                d.rectangle([X(u) * S, (y0 + H - 7) * S, X(v) * S, (y0 + H) * S], fill=SOFT)
                if X(v) - X(u) > 34:
                    text((X(u) + X(v)) / 2, y0 + H - 9, f"{v - u:.1f} s", f, SOFT, "md")
        for p, c in series:
            i = int((a - r.t0) / HOP)
            q = p[max(0, i):int((b - r.t0) / HOP)]
            n = len(q) // STEP
            if n < 2:
                continue
            v = db(q[:n * STEP].reshape(n, STEP).mean(1))
            pts = [(X(a + (j + 0.5) * STEP * HOP) * S, Y(v[j]) * S) for j in range(n)]
            d.line(pts, fill=c, width=2 * S, joint="curve")
        last = -99
        for t, u, q, p, why in tn:
            if a <= t < b:
                d.line([(X(t) * S, y0 * S), (X(t) * S, (y0 + H) * S)], fill=MUSIC, width=S)
                yy = y0 + 2 if X(t) - last > 40 else y0 + 16
                text(X(t) + 3, yy, TUNES[q], f, INK)
                last = X(t)
        for t, s in marks:
            if a <= t < b:
                d.line([(X(t) * S, (y0 + H) * S), (X(t) * S, (y0 + H + 22) * S)], fill=INK, width=S)
                text(X(t) + 3, y0 + H + 20, s, f, INK)
    im.resize((im.width // S, im.height // S), Image.LANCZOS).save(out)


def main(argv):
    opt = {a.split("=", 1)[0]: a.split("=", 1)[1] for a in argv if a.startswith("--")}
    out, run = [a for a in argv if not a.startswith("--")]
    ears.Run.fxg = float(opt.get("--fxgain", 1.0))
    marks = [(float(x.split(":", 1)[0]), x.split(":", 1)[1]) for x in opt["--mark"].split(",")] if "--mark" in opt else []
    draw(ears.Run(run), out, float(opt.get("--from", 0)) or None, float(opt.get("--to", 0)) or None, float(opt.get("--row", 150)), marks)


if __name__ == "__main__":
    main(sys.argv[1:])
