#!/usr/bin/env python3
"""j8win.py (jy8, 2026-12-18): every frame of his deaths' windows on map 4: only the play's own picture and black.

    j8win.py RUN ROM [NAME ...] [--sheet OUT.png] [--all]

RUN: a run of tools/v9k/jy8/deaths.tcl (j4.bin, bn_log.txt, NAME.jyb); ROM: its prefix; NAME: the windows (default: every one of the log).
What is asked of each frame, taken with the memory at its first line and, when it changed, at its last one too (tools/v9k/jy4/fastp1.py):
  before   to the closing's sound and 9 frames after the opening: the model's picture (tools/v9k/jy4/j4chk.py) of the picture that the
           blank took
  closing  each pixel is the standing picture's, or black, and a black one stays so
  black    nothing but black, from the display's end to the opening's sound
  opening  each pixel is black or the new life's first picture's, and one that has come stays
The standing picture and the first one are the model's too. Prints a line a window, with the frames each part took; exit 1 on a fault.
"""
import re
import sys
from pathlib import Path

import numpy as np

K = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(K / "tools/v9k" / d) for d in ("jy4", "jy7")]
import fastp1 as F  # noqa: E402
import j4chk as J  # noqa: E402

FRAME = 262 * 1368 / 21477270.0


def looks(x):
    two = x["v1"] is not x["v0"]
    on = x["segs"][0][1][8] & 0x80
    out = [F.draw(x["v0"], x["segs"])[0]] if on or not two else []
    if two:
        out.append(F.draw(x["v1"], x["segs"])[0])
    return [np.asarray(p, np.int64) for p in out]


class Model:
    def __init__(self, run, rom, span=None):
        self.c = J.Check(run, rom, True)
        self.c.run(span)
        self.kept = {}

    def __call__(self, n):
        if n not in self.kept:
            c = self.c
            if n not in c.done:
                return None
            p, cam, objs, blink, left = c.done[n]
            c.arena(p)
            st = {"cam": list(cam), "objs": [q for i, q in enumerate(objs) if i not in left], "blink": blink, "text": c.text(p),
                  "nop": [k for k in (0, 1) if p.b(c.L["PRS"] + 11 * k) == 5]}
            self.kept = {n: (c.d.draw(st, limit=16).rgb.astype(int) + 4) * 31 // 255}
        return self.kept[n]


def events(run):
    out = {}
    for ln in (Path(run) / "bn_log.txt").read_text().splitlines():
        m = re.match(r"t ([\d.]+) win (\S+) (\S+)(.*)", ln)
        if m:
            out.setdefault(m[2], []).append((float(m[1]), m[3], m[4].strip()))
    return out


def box(b):
    ys, xs = np.nonzero(b)
    return int(b.sum()), (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))


def check(pics, first, last):
    """pics: looks() a frame; first: the last frame of the standing picture, last: the opening's last one. -> the first and the last black frame,
    the faults (what, frame, pixels, box), a name a frame between first and last"""
    shut = [i for i, q in enumerate(pics) if first < i <= last and not any(p.any() for p in q)]
    if not shut:
        return first, first, [("no black frame", first, 0, None)], {}
    b0, b1 = shut[0], shut[-1]
    faults, part = [], {}
    ref0, ref1 = pics[first][-1], pics[last][-1]
    lit = ref0.any(2)
    for i in range(first + 1, last + 1):
        part[i] = "closing" if i < b0 else "black" if i <= b1 else "opening"
        ref = ref0 if i < b0 else ref1
        for p in pics[i]:
            if part[i] == "black" and p.any():
                faults.append(("black: not black", i, *box(p.any(2))))
            bad = (p != ref).any(2) & p.any(2)
            if bad.any():
                faults.append((part[i] + ": neither the picture's nor black", i, *box(bad)))
        now = pics[i][-1].any(2)
        back = now & ~lit if i < b0 else lit & ~now if i > b1 + 1 else np.zeros_like(now)
        if back.any():
            faults.append((part[i] + (": come back" if i < b0 else ": gone again"), i, *box(back)))
        lit = now
    return b0, b1, faults, part


def window(run, name, ev, model):
    """(the line, the faults, the frames kept for a sheet)"""
    at = lambda what, k=0: [t for t, e, _ in ev if e == what][k]                                       # noqa: E731
    fr = list(J.frames(Path(run) / f"{name}.jyb"))
    t30, tblack, topen, tend = at("sound30"), at("black"), at("open"), at("end")
    pics = [looks(x) for x in fr]
    ts = [x["t"] for x in fr]
    first = max(i for i, t in enumerate(ts) if t < t30)                    # the standing picture's last frame: the rows begin after the sound
    last = max(i for i, t in enumerate(ts) if t < tend)                     # the opening's end
    b0, b1, faults, part = check(pics, first, last)
    for i in [k for k in range(len(pics)) if k not in part] + [first, last]:
        m = model(fr[i]["n"])
        what = {first: "the standing picture", last: "the first picture"}.get(i, "the play's")
        if m is None:
            faults.append((what + ": no picture known", i, fr[i]["n"], None))
        elif (pics[i][0 if i not in (first, last) else -1] != m).any():
            faults.append((what + " is not the model's", i, *box((pics[i][-1] != m).any(2) | (pics[i][0] != m).any(2))))
    n = {k: list(part.values()).count(k) for k in ("closing", "black", "opening")}
    q = model.c.done.get(fr[last]["n"])
    L = model.c.L
    line = (f"{name}: {len(fr)} frames, {first + 1} before; closing {n['closing']}, black {n['black']}, opening {n['opening']}, after "
            f"{len(fr) - 1 - last}; sound to black {(tblack - t30) / FRAME:.0f}, black to the second sound {(topen - tblack) / FRAME:.0f}"
            + (f"; he in the opening: body {q[0].b(L['r_body']):02X}h legs {q[0].b(L['r_legs']):02X}h, picture {fr[last]['n']}" if q else ""))
    pick = [first, first + 1, (first + b0) // 2, b0 - 1, b0, b1 + 1, (b1 * 2 + last) // 3, (b1 + last) // 2, last - 1, last, min(last + 2, len(fr) - 1), len(fr) - 1]
    return line, faults, [(pics[i][-1], f"{name} {i} {part.get(i, 'play')}") for i in pick]


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    names, out = [], None
    it = iter(argv[3:])
    for a in it:
        if a == "--sheet":
            out = next(it)
        elif not a.startswith("--"):
            names.append(a)
    ev = events(argv[1])
    model = Model(argv[1], argv[2])
    if model.c.err:
        print("  the tables:", dict(model.c.err), {k: v[:2] for k, v in model.c.first.items()})
    n, kept = len(model.c.err), []
    for name in names or ev:
        if not (Path(argv[1]) / f"{name}.jyb").exists():
            print(f"{name}: NO BURST ({[e for _, e, _ in ev[name]]})")
            n += 1
            continue
        line, faults, k = window(argv[1], name, ev[name], model)
        kept += k
        n += len(faults)
        print(line + (f"\n  WRONG {len(faults)}: {faults[:6]}" if faults else "; every frame right"), flush=True)
    if out and kept:
        F.sheet([p for p, _ in kept], [t for _, t in kept], 6, out)
    return 1 if n else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
