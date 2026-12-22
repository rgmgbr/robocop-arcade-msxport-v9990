#!/usr/bin/env python3
"""tools/v9k/eq2/wavesheet.py (eq2a, 2026-12-22): sound effects as the SCC played them beside the ROM's samples: where a refill of the ring came late or
wrote over samples not played yet, the two part, and the panel says so.

    wavesheet.py OUT.png RUN@SECOND[+FROM_MS][:MS][=TITLE] ...      a panel each: the effect that begins nearest to SECOND, MS milliseconds of it (60) from FROM_MS on"""
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ears  # noqa: E402
from earlib import FX_RATE  # noqa: E402
from earsheet import FAINT, INK, PAPER, S, SOFT, font  # noqa: E402

ROM, HEARD, BAD = "#9a9a9a", "#257de0", "#fde3d9"


def panel(d, r, at, frm, ms, title, y, W, L, R, H):
    f = min((f for f in ears.effects_of(r) if f.z is not None), key=lambda f: abs(f.z - at))
    g, bad, first, gain, dl = next((n, b, i, g, dl) for x, n, b, i, g, dl in ears.ring_of(r) if x is f)
    q = ((r.rom.pcm(f.c)[:f.n].astype(np.int32) * (f.vol or 15)) >> 4).astype(np.float64)
    i0, n = int(frm * FX_RATE / 1000), int(ms * FX_RATE / 1000)
    n = min(n, len(q) - i0)
    t = f.z - r.t0 + (np.arange(i0, i0 + n) + 0.5 + dl) / FX_RATE
    j = (t * r.xs).astype(np.int64)
    y1 = r.x[np.clip(j, 0, len(r.x) - 1), 0].astype(np.float64) / gain
    y0 = q[i0:i0 + n]
    top = max(np.abs(y0).max(), np.abs(y1).max(), 1.0) * 1.08
    X = lambda k: (L + (W - L - R) * k / n) * S
    Y = lambda v: (y + 26 + H / 2 - H / 2 * v / top) * S
    wrong = np.abs(y0 - y1) > 0.75
    if i0 < 7:
        wrong[:7 - i0] = False                          # (the channel begins under them)
    for a, b in ((g[0], g[-1] + 1) for g in np.split(np.flatnonzero(wrong), np.flatnonzero(np.diff(np.flatnonzero(wrong)) > 1) + 1) if len(g)):
        d.rectangle((X(a), (y + 26) * S, X(b), (y + 26 + H) * S), fill=BAD)
    d.line((X(0), Y(0), X(n), Y(0)), fill=FAINT, width=S)
    for v, c, w in ((y0, ROM, 2), (y1, HEARD, 1.4)):
        d.line([p for k in range(n) for p in ((X(k), Y(v[k])), (X(k + 1), Y(v[k])))], fill=c, width=int(w * S))
    d.text((L * S, (y + 4) * S), title, font=font(13, True), fill=INK)
    d.text(((W - R) * S, (y + 6) * S), f"${f.c:02X} at {f.z:.3f} s of the run, {'from %d ms on' % frm if frm else 'from its start'}: {int(wrong.sum())} of {n} samples wrong"
           f" (the whole effect: {bad} of {g})", font=font(12), fill=SOFT, anchor="ra")
    for k in range(0, int(ms) + 1, 10):
        x = X(k * FX_RATE / 1000)
        if x <= X(n):
            d.line((x, (y + 26 + H) * S, x, (y + 30 + H) * S), fill=SOFT, width=S)
            d.text((x, (y + 32 + H) * S), f"{frm + k:.0f} ms", font=font(11), fill=SOFT, anchor="ma")


def main(argv):
    out, *what = argv
    W, L, R, H, GAP, TOP = 1500, 24, 24, 150, 62, 46
    im = Image.new("RGB", (W * S, (TOP + len(what) * (H + GAP)) * S), PAPER)
    d = ImageDraw.Draw(im)
    d.text((L * S, 10 * S), "Effects as they are heard (blue) over the ROM's own samples (grey); shaded: samples that are not the ROM's", font=font(15, True), fill=INK)
    runs = {}
    for k, a in enumerate(what):
        m = re.match(r"(.+?)@([\d.]+)(?:\+([\d.]+))?(?::([\d.]+))?(?:=(.*))?$", a)
        r = runs.setdefault(m[1], None) or ears.Run(m[1])
        runs[m[1]] = r
        panel(d, r, float(m[2]), float(m[3] or 0), float(m[4] or 60), m[5] or m[1], TOP + k * (H + GAP), W, L, R, H)
    im.resize((im.width // S, im.height // S), Image.LANCZOS).save(out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
