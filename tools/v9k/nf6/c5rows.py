#!/usr/bin/env python3
"""c5rows.py (nf6, 2026-12-19): V9990 frames in a row of the crane's fight (tools/v9k/nf6/c5end.tcl's bursts), each against nf3's model.

    c5rows.py RUN ROM NAME [NAME ...] [--sheet OUT.png] [--pick A,B,...] [--spoil WHAT]

Each frame must be one picture of the run whole (the model's, at the frame's first line and at its last one: a tear is told), none older than
the frame's before, none left out. Where the stage's clear writes its letters over the picture their cells are left out and counted. A frame
that is no picture of the fight (the closing, black, the texts) is counted apart: tools/v9k/jy9/jywin.py and the eyes look at those.
--sheet: the frames of --pick (default: each where something begins), three in a row, at full size."""
import sys
from pathlib import Path

import numpy as np

K = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(K / "tools/v9k" / d) for d in ("jy8", "nf4", "nf6")]
import c5win  # noqa: E402

W = c5win.W


def rows(run, name, model, spoil=None):
    fr = list(W.J.frames(Path(run) / f"{name}.jyb"))
    at, bad, dark, stay, torn, let, odd = None, [], 0, {}, 0, 0, []
    kept = []
    for i, x in enumerate(fr):
        pics = W.looks(x)
        if not any(p.any() for p in pics):
            dark += 1
            kept.append((i, pics[-1], "black"))
            continue
        best, hits = None, []
        for n in range(x["n"] - 1, x["n"] + 3):
            m = model(n)
            if m is None:
                continue
            hide = np.zeros(m.shape[:2], bool)
            for a, b in model.c.letters.get(n, ()):
                hide[b:b + 16, a:a + 16] = True
            d = [int(((p != m).any(2) & ~hide).sum()) for p in pics]
            if max(d) == 0:
                hits.append(n)
            if best is None or max(d) < best[1]:
                best = (n, max(d), d)
        # (two pictures in a row can be the same: the one that goes on from the frame before is taken)
        found = next((n for n in hits if at is not None and n in (at, at + 1) and n <= x["n"]), hits[0] if hits else None)
        if at in hits and at + 1 in hits and at + 1 <= x["n"]:
            found = at + 1
        let += found is not None and bool(model.c.letters.get(found))
        kept.append((i, pics[-1], f"picture {found}" if found is not None else f"no picture ({best})"))
        if found is None:
            if len(pics) > 1 and best and min(best[2]) == 0:
                torn += 1
            odd.append((i, x["n"], best))
            continue
        if at is not None and (found < at or found > at + 1):
            bad.append((i, at, found))
        at = found
        stay[found] = stay.get(found, 0) + 1
    h = {}
    for k in list(stay.values())[1:-1]:
        h[k] = h.get(k, 0) + 1
    long = [(k, v) for k, v in list(stay.items())[1:-1] if v > 3]
    return fr, dict(frames=len(fr), pictures=len(stay), stay=h, long=long, order=bad, black=dark, letters=let, torn=torn, odd=odd), kept


def main(a):
    if len(a) < 4:
        print(__doc__)
        return 2
    opt = lambda k: a[a.index(k) + 1] if k in a else None                                              # noqa: E731
    skip = {a.index(k) + 1 for k in ("--sheet", "--pick", "--spoil") if k in a}
    names = [x for i, x in enumerate(a) if i >= 3 and not x.startswith("--") and i not in skip]
    model = c5win.Model(a[1], a[2])
    if opt("--spoil"):
        model.c.spoil = opt("--spoil")
    sheet, n = [], 0
    for name in names:
        fr, r, kept = rows(a[1], name, model)
        odd = r.pop("odd")
        runs = []
        for i, q, b in odd:
            if runs and i == runs[-1][1] + 1:
                runs[-1][1] = i
            else:
                runs.append([i, i, q, b])
        print(name, r, "| frames that are no picture of the play:", [tuple(q) for q in runs[:12]], "..." if len(runs) > 12 else "")
        n += len(odd) + len(r["order"])
        pick = [int(q) for q in opt("--pick").split(",")] if opt("--pick") else sorted({0, *(q[0] for q in runs), *(q[1] for q in runs), len(fr) - 1})
        sheet += [(kept[i][1], f"{name} {i} {kept[i][2]}") for i in pick if i < len(kept)]
    if opt("--sheet") and sheet:
        W.F.sheet([p for p, _ in sheet], [t for _, t in sheet], 4, opt("--sheet"))
    return 1 if n else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
