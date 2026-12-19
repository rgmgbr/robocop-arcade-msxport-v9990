#!/usr/bin/env python3
"""n4load.py (nf4, 2026-12-19): what the screen showed while a round was loaded: how long black, letters, the window's opening.

    n4load.py RUN... [--sheet OUT.png]

RUN: a run with tools/v9k/nf4/n4load.tcl (load.jyb, load.txt). Each frame taken is black (no pixel lit), letters (at most four colours and
under a tenth of the screen) or a picture; frames in a row of one kind are one line: when it began, how long it stood (to a tenth of a second),
the most pixels lit. Then the sums: black, letters, from the last letters to the first picture, from the first one to the round's first tick."""
import sys
from pathlib import Path

import numpy as np

K = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(K / "tools/v9k/jy4")]
import fastp1 as F  # noqa: E402


def kind(pic):
    lit = pic.any(2)
    n = int(lit.sum())
    if not n:
        return "black", 0
    c = pic[lit]
    few = len(np.unique(c[:, 0] << 10 | c[:, 1] << 5 | c[:, 2])) <= 4
    return ("letters" if few and n < lit.size // 10 else "picture"), n


def spans(frames):
    """[(time, kind, lit pixels, the picture)] -> [[the first's time, the last's, kind, the most lit, the middle's picture]]"""
    out = []
    for t, k, n, p in frames:
        if not out or out[-1][2] != k:
            out.append([t, t, k, n, p])
        out[-1][1] = t
        if n > out[-1][3]:
            out[-1][3:] = [n, p]
    return out


def sums(sp, end):
    """seconds: black, letters, from the last letters to the first picture after them, all; a span lasts to the next one's start"""
    ts = [s[0] for s in sp] + [end]
    long = [(s[2], ts[i + 1] - ts[i]) for i, s in enumerate(sp)]
    last = max((i for i, s in enumerate(sp) if s[2] == "letters"), default=-1)
    back = next((i for i in range(last + 1, len(sp)) if sp[i][2] == "picture"), None)
    return {k: sum(d for q, d in long if q == k) for k in ("black", "letters")} | \
        {"after the last letters": ts[back] - ts[last + 1] if back is not None else None, "all": end - ts[0]}


def main(argv):
    runs, out, kept = [], None, []
    it = iter(argv[1:])
    for a in it:
        if a == "--sheet":
            out = next(it)
        else:
            runs.append(a)
    if not runs:
        print(__doc__)
        return 2
    for run in runs:
        d = Path(run)
        at = {ln.split()[0]: float(ln.split()[1]) for ln in (d / "load.txt").read_text().splitlines()}
        fr = []
        for x in F.burst(d / "load.jyb"):
            p = F.frame(x)[0]
            fr.append((x["t"], *kind(p), p))
        sp, tick = spans(fr), at.get("tick")
        print(f"{run}: {len(fr)} frames from {at['from']:.1f} s; the round's first tick at + {tick - at['from']:.1f} s" if tick else f"{run}: no tick")
        for a, b, k, n, p in sp:
            print(f"  + {a - at['from']:5.1f} s  {k:8s} {b - a + 0.1:5.1f} s  {n:6d} pixels")
            kept.append((p, f"{d.name} {a - at['from']:.1f} {k}"))
        s = sums(sp, tick or fr[-1][0])
        print("  " + ", ".join(f"{k} {v:.1f} s" for k, v in s.items() if v is not None))
    if out:
        F.sheet([p for p, _ in kept], [t for _, t in kept], 6, out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
