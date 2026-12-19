#!/usr/bin/env python3
"""c5rows.py (nf6, 2026-12-19): V9990 frames in a row of the crane's fight (tools/v9k/nf6/c5end.tcl's bursts), each against nf3's model.

    c5rows.py RUN ROM NAME [NAME ...] [--end] [--sheet OUT.png] [--pick A,B,...] [--spoil WHAT]

Each frame must be one picture of the run whole (the model's, at the frame's first line and at its last one: a tear is told), none older than
the frame's before, none left out. STAGE CLEAR's letters are MAME's own pixels (run n5x, ticks 3120 and 3160: what the text changes), 20 lines
up as the HUD's top group is in this edition's window; a burst called "clear..." must show them 300 frames or more, but for an F5. A frame that is no
picture of the fight (the closing, black, the texts) is counted apart:
--end judges them: the closing (every line the last picture's, its nearly black (2,2,1) black from the start on, or black; none lit again), black, the texts (a letter after the other: nothing lit
that the whole text has not, but for the writer's mark, one cell), black; the whole text is MAME's (run n5e, its last frame) in every pixel lit.
--sheet: the frames of --pick (default: each where something begins), three in a row, at full size."""
import os
import sys
from pathlib import Path

import numpy as np

K = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(K / "tools/v9k" / d) for d in ("jy8", "nf4", "nf6")]
import c5win  # noqa: E402

W = c5win.W


def letters():
    """[(line, column, colour)]: the pixels of STAGE CLEAR, the arcade's."""
    from PIL import Image
    d = Path(os.environ.get("JY_RUNS", Path.home() / "msxports-work/v9k/nf1_runs/mame")) / "n5x" / "snap"
    a, b = [(np.array(Image.open(d / f"t{t:05d}.png").convert("RGB")).astype(int) + 4) * 31 // 255 for t in (3120, 3160)]
    return [(y - 20, x, b[y, x]) for y, x in zip(*np.where((a != b).any(2))) if 108 <= y < 124 and 80 <= x < 184]


def rows(run, name, model, spoil=None):
    text = letters()
    n = next((int(q[-1]) for q in map(str.split, open(Path(run) / "r5_log.txt")) if q[:1] == ["Z"] and q[3:5] == ["burst", name]), None)
    fr = list(W.J.frames(Path(run) / f"{name}.jyb"))[:n]        # (behind the burst's own come those of ::j4_every)
    at, bad, dark, stay, torn, let, odd = None, [], 0, {}, 0, 0, []
    kept, had = [], set()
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
            if model.c.letters.get(n):
                m = m.copy()
                for y, c, rgb in text:
                    m[y, c + (spoil == "text")] = rgb
            d = [int((p != m).any(2).sum()) for p in pics]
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
        # (the frame before can be any of its equal pictures)
        if at is not None and not any(h in (found - 1, found) for h in had):
            bad.append((i, at, found))
        at, had = found, {found, *(h for h in hits if h <= x["n"])}
        stay[found] = stay.get(found, 0) + 1
    h = {}
    for k in list(stay.values())[1:-1]:
        h[k] = h.get(k, 0) + 1
    long = [(k, v) for k, v in list(stay.items())[1:-1] if v > 3]
    return fr, dict(frames=len(fr), pictures=len(stay), stay=h, long=long, order=bad, black=dark, letters=let, torn=torn, odd=odd), kept


def end(fr, kept, spoil=None):
    """The round's end behind its last picture of play: [(what, first frame, last frame)], [faults]."""
    from PIL import Image
    last = max(i for i, _, t in kept if t.startswith("picture"))
    pics = [W.looks(x)[-1] for x in fr]
    if spoil == "closing":
        pics[last + 20] = pics[last]
    if spoil == "texts":
        pics[last + 150][100, 10] = pics[last + 150][20, 200] = 28
    ref, lit, out, bad = pics[last], pics[last].any(2).any(1), [("the last picture", last, last)], []
    i = last + 1
    while i < len(pics) and pics[i].any():                      # the closing
        now = pics[i].any(2).any(1)
        if (now & ~lit).any() or ((pics[i] != ref).any(2) & now[:, None] & ~((ref.max(2) <= 2) & (pics[i].max(2) == 0))).any():
            bad.append(("closing", i))
        lit, i = now, i + 1
    out.append(("the closing", last + 1, i - 1))
    b = i
    while i < len(pics) and not pics[i].any():
        i += 1
    out.append(("black", b, i - 1))
    t0 = i
    while i < len(pics) and pics[i].any():
        i += 1
    if i > t0:                                                  # the texts
        full = pics[i - 1].any(2) if i < len(pics) else pics[-1].any(2)
        d = Path(os.environ.get("JY_RUNS", Path.home() / "msxports-work/v9k/nf1_runs/mame")) / "n5e" / "snap" / "rec"
        m = ((np.array(Image.open(d / f"f{9314 + 954:06d}.png").convert("RGB")).astype(int) + 4) * 31 // 255)[28:240].any(2)
        at = next((k for k in range(i - 1, t0, -1) if (pics[k].any(2) == m).all()), None)
        if at is None:
            bad.append(("the whole text is not MAME's", i - 1))
        full, had = m, np.zeros_like(m)
        for k in range(t0, i):
            now = pics[k].any(2)
            ys, xs = np.where(now & ~full)
            if (had & ~now).any() or len(ys) and (ys.max() - ys.min() > 7 or xs.max() - xs.min() > 7):
                bad.append(("texts", k))
            had = now & full
        out.append(("the texts", t0, i - 1))
        b = i
        while i < len(pics) and not pics[i].any():
            i += 1
        out.append(("black", b, i - 1))
    return out, bad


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
        fr, r, kept = rows(a[1], name, model, opt("--spoil"))
        odd = r.pop("odd")
        runs = []
        for i, q, b in odd:
            if runs and i == runs[-1][1] + 1:
                runs[-1][1] = i
            else:
                runs.append([i, i, q, b])
        print(name, r, "| frames that are no picture of the play:", [tuple(q) for q in runs[:12]], "..." if len(runs) > 12 else "")
        n += len(r["order"])
        if name.startswith("clear") and r["letters"] < 300 and "F5 down" not in (Path(a[1]) / "r5_log.txt").read_text():    # (5.5 s of it)
            print("   STAGE CLEAR over the play in", r["letters"], "frames: A FAULT")
            n += 1
        if "--end" in a:
            parts, bad = end(fr, kept, opt("--spoil"))
            print("  ", "; ".join(f"{w} {q}-{z} ({z - q + 1})" for w, q, z in parts), "| faults:", bad[:8], len(bad))
            n += len(bad) + sum(i <= parts[0][1] for i, *_ in odd)
        else:
            n += len(odd)
        pick = [int(q) for q in opt("--pick").split(",")] if opt("--pick") else sorted({0, *(q[0] for q in runs), *(q[1] for q in runs), len(fr) - 1})
        sheet += [(kept[i][1], f"{name} {i} {kept[i][2]}") for i in pick if i < len(kept)]
    if opt("--sheet") and sheet:
        W.F.sheet([p for p, _ in sheet], [t for _, t in sheet], 4, opt("--sheet"))
    return 1 if n else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
