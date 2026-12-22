#!/usr/bin/env python3
"""r5pass.py (eq2r, 2026-12-21): a passage of the port beside the arcade's, from one moment on both sides: a death's window, a round's end and start, GAME OVER.

    r5pass.py RUN MAMERUN OUT.png --port S --arcade F [--step SECONDS] [--count N] [--cols N] [--scale N]
        pairs every STEP seconds (0.1) from the port's second S and the arcade's frame F on
    r5pass.py RUN --marks          the port's marks: where the display, the window (V9_HOLD), the round's flow, his state 6 begin and end, the round changes
    r5pass.py MAMERUN --amarks     the arcade's: his state 6, the mode, the sounds asked while the recorder ran, the frames that are black

RUN: a course with ey.bin (tools/v9k/eq2/r5look.tcl); MAMERUN: one with snap/rec (every frame of a passage, a frame 1/57.4 s: tools/mamewalk.lua's recorder)."""
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path[:0] = [str(Path(__file__).resolve().parent)]
from r5film import film_of  # noqa: E402

MAME = Path(os.environ.get("JY_RUNS", Path.home() / "msxports-work/v9k/nf1_runs/mame"))
AF = 1 / 57.4122                                                    # (the arcade's frame, dec0: 57.41 Hz)


def arcade(run):
    """[(frame, tick, state, the snapshot that stands, sounds)]"""
    out, last = [], None
    for ln in (MAME / run / "rec.txt").read_text().splitlines():
        f = ln.split()
        if not f or f[0] == "#" or not f[0].isdigit():
            continue
        if f[6] != "=":
            last = f[6]
        out.append((int(f[0]), f[1], f[2], f[5], last, " ".join(f[7:])))
    return out


def amarks(run):
    was = None
    dark = {}
    for fr, tick, mode, st, snap, snd in arcade(run):
        if snap and snap not in dark:
            p = MAME / run / "snap/rec" / f"{snap}.png"
            dark[snap] = p.exists() and int(np.asarray(Image.open(p).convert("RGB")).max()) < 24
        now = (mode, st, dark.get(snap))
        if now != was or snd:
            print(f"frame {fr} ({(fr) * AF:.3f} s) tick {tick} mode {mode} state {st} {'black' if now[2] else ''} {('sounds ' + snd) if snd else ''}")
        was = now


def marks(run, F):
    was = None
    for fr in F.Film(run / "ey.bin").frames(amid=False):
        s = fr.s
        now = (s["map"], s["round"], s["flow"], s["hold"], s["rstate"] == 6, bool(fr.on), int(fr.rgb.max()) == 0)
        if now != was:
            print(f"{fr.t:.3f} s: map {now[0]} round {now[1]} flow {now[2]} window {now[3]} {'dying ' if now[4] else ''}{'' if now[5] else 'display off '}{'black' if now[6] else ''} "
                  f"lives {s['lives']} at {s['rx']},{s['ry']} camera {s['camx']},{s['camy']}")
        was = now


def main(a):
    if len(a) < 3:
        print(__doc__)
        return 2
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d                                           # noqa: E731
    if "--amarks" in a:
        amarks(a[1])
        return 0
    F = film_of(opt("--film"))
    run = Path(a[1])
    if "--marks" in a:
        marks(run, F)
        return 0
    s0, f0 = float(opt("--port")), int(opt("--arcade"))
    step, count, cols, sc = float(opt("--step", 0.1)), int(opt("--count", 24)), int(opt("--cols", 4)), int(opt("--scale", 1))
    want = [s0 + step * i for i in range(count)]
    ours, k, last = [], 0, None
    for fr in F.Film(run / "ey.bin").frames(max(0, s0 - 0.05), want[-1] + 0.05, amid=False):
        while k < count and fr.t > want[k] + 1e-6 and last is not None:
            ours.append(last)
            k += 1
        last = F.to_rgb(fr.rgb)
    rec = arcade(a[2])
    by = {r[0]: r for r in rec}
    cw, ch = 516 * sc + 6, 240 * sc + 14
    im = Image.new("RGB", (cols * cw, -(-count // cols) * ch), (60, 0, 60))
    dr = ImageDraw.Draw(im)
    for i in range(min(count, len(ours))):
        x, y = (i % cols) * cw, (i // cols) * ch
        fr = f0 + round(step * i / AF)
        r = by.get(fr)
        dr.text((x + 3, y + 1), f"+{step * i:.2f} s: the arcade's frame {fr} | the port {want[i]:.2f} s", fill=(255, 255, 0))
        p = MAME / a[2] / "snap/rec" / f"{r[4]}.png" if r and r[4] else None
        if p and p.exists():
            im.paste(Image.open(p).convert("RGB").resize((256 * sc, 240 * sc), 0), (x, y + 13))
        im.paste(Image.fromarray(ours[i]).resize((256 * sc, 212 * sc), 0), (x + 260 * sc, y + 13 + 28 * sc))
    im.save(a[3])
    print(a[3], im.size)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
