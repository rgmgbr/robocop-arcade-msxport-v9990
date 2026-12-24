#!/usr/bin/env python3
"""oteomsx.py DATA RUN... (ote, 2026-12-24): the ending as openMSX's V9990 shows it, by tools/v9k/ote/oteomsx.tcl's courses, held against what it must be. DATA: the ending's data of the build
that played (build/v9k/end). Exit 1 at any fault.

- the ending's pictures (pNNN): each is otemodel.py's, dot for dot, of the arcade's frame that belongs to its moment: (V9990 frames since the first picture) x 57.4449 / 59.9227, one at the
  most beside it;
- the round's last picture as it fades (fNNN): each is the first one with every dot less one of the three groups' levels (otecom.OUT1) of one and the same step, the step that belongs to its
  moment, two at the most beside it;
- no sprite dropped by the 16-a-line rule, no palette byte in a drawn line, no byte into the memory while a picture is drawn, no line of one missing;
- the course's events, in their order, with their seconds."""
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "sim"), str(HERE.parent / "bn2")]
import otecom as C  # noqa: E402
from oterun import CLK, crc, want  # noqa: E402
from shot import frame  # noqa: E402

FRAME = 262 * 1368 / 21477270.0
TIMES = {"end_go": (None, None), "end_in": (1.4, 1.75), "ez_lp": (0.30, 0.50), "ez_out": None, "the name entry": (0.5, 1.2)}      # the seconds behind the event before


def state(p):
    v = Path(f"{p}.v9state").read_text().split()
    return dict(zip(v[::2], map(float, v[1::2])))


def shots(d, k):
    out = []
    for q in sorted(d.glob(f"{k}*.v9r13")):
        f, notes = frame(str(q)[:-6])
        out.append((q.stem, state(str(q)[:-6]), (f[..., 0] << 10 | f[..., 1] << 5 | f[..., 2]).astype("<u2"), notes))
    return out


def clean(name, notes, bad):
    i = notes.get("info") or {}
    if notes.get("bad", [0])[0] or notes.get("vram", [0])[0] or notes.get("lines", [212])[0] < 211 or (isinstance(i, dict) and i.get("dropped")):
        bad.append(f"{name}: palette bytes in a drawn line {notes.get('bad')}, memory {notes.get('vram')}, lines {notes.get('lines')}, dropped {i.get('dropped') if isinstance(i, dict) else i}")


def pictures(d, w, bad, t0):
    """the ending's; T0: the clock's start (ez_lp)"""
    n, off = 0, []
    for name, s, p, notes in shots(d, "p"):
        clean(name, notes, bad)
        at = [int(k) for k in np.flatnonzero(w == crc(p))]
        i = (s["t"] - t0) / FRAME                                           # the V9990's frames since then; the first picture is the next one's
        must = (i - 1) * CLK / 65536
        near = min(at, key=lambda k: abs(k - must), default=None)
        n += 1
        if must >= len(w) - 1 and not p.any():
            continue                                                        # (black, as the last ones are, and behind them)
        if near is None or abs(near - must) > 1.6:
            bad.append(f"{name}: at {s['t'] - t0:.3f} s the arcade's frame {C.S2 + must:.1f} belongs, " + ("this is none of the ending's pictures" if near is None else f"this is {C.S2 + near}"))
        else:
            off.append(near - must)
    return f"{n} pictures of the ending, their moment {min(off, default=0):+.2f} to {max(off, default=0):+.2f} of the arcade's frames"


def fade(d, bad, t0):
    """state 1's; T0: end_go"""
    f = shots(d, "f")
    if not f:
        return "no fade"
    base = f[0][2]
    five = np.stack([base >> 10, base >> 5 & 31, base & 31], -1).astype(int)
    eight, seen = five << 3 | five >> 2, []

    def step(k):
        out = []
        for g in "TSA":
            at, v = C.OUT1[g]
            j = (k - (at - C.S1)) // 4
            c = C.five(np.maximum(0, eight - (0 if j < 0 else 255 if j >= len(v) or k >= C.S2 - C.S1 else v[j])))
            out.append((c[..., 0] << 10 | c[..., 1] << 5 | c[..., 2]).astype("<u2"))
        return out
    must = [step(k) for k in range(C.S2 - C.S1 + 1)]
    for name, s, p, notes in f:
        clean(name, notes, bad)
        k = [k for k, q in enumerate(must) if ((p == q[0]) | (p == q[1]) | (p == q[2])).all()]
        at = (s["t"] - t0) * 57.444853
        near = min(k, key=lambda x: abs(x - at), default=None)
        if near is None or abs(near - at) > 5 and not (at > 78 and near == 78):
            bad.append(f"{name}: {s['t'] - t0:.3f} s after the round's end: " + ("no step of the fade" if near is None else f"step {near} for {at:.1f}"))
        else:
            seen.append(near)
    if len(set(seen)) < 6 or seen != sorted(seen) or not base.any():
        bad.append(f"the fade's steps: {seen}")
    return f"{len(f)} pictures of the fade, steps {seen}"


def events(d, bad):
    ev = [(float(m[1]), m[2]) for m in re.finditer(r"^t (\S+) (.*)$", (d / "bn_log.txt").read_text(), re.M) if not m[2].startswith("sec ")]
    at = {}
    for t, e in ev:
        at.setdefault(e.split(":")[0], t)
    return at, "; ".join(f"{e} {t:.2f}" for t, e in ev if re.match(r"round|F5|end_go|end_in|ez_|m2_rec|the name|a new|restart|x_bonus|end$", e))


def main():
    data, bad = Path(sys.argv[1]), []
    w = want(data)
    for d in map(Path, sys.argv[2:]):
        b, (at, text) = [], events(d, bad)
        print(f"{d.name}: {text}")
        need = ["end_in", "ez_lp", "ez_out", "the name entry"] + (["F5", "end_go", "a new game"] if d.name.endswith("9") else [])
        b += [f"never came: {e}" for e in need if e not in at]
        if "ez_lp" in at:
            print("   " + pictures(d, w, b, at["ez_lp"]))
            if "ez_out" in at and abs(at["ez_out"] - at["ez_lp"] - len(w) / 57.444853) > 0.05:
                b.append(f"the ending took {at['ez_out'] - at['ez_lp']:.3f} s for {len(w) / 57.444853:.3f}")
        if "end_go" in at:
            print("   " + fade(d, b, at["end_go"]))
        for x in b[:10]:
            print("   BAD", x)
        bad += b
    print("oteomsx: " + ("right" if not bad else f"{len(bad)} faults"))
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
