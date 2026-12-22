#!/usr/bin/env python3
"""e8arc.py (nf8, 2026-12-19): the crane's fight beside the arcade's, every tick's whole picture: what the port shows against what it would show had it
the arcade's own objects at that tick.

    e8arc.py RUN ROM MAMERUN [--off N] [--from K] [--to K] [--sheet OUT.png] [--top N] [--min PX] [--star] [--spoil]

RUN: a run by MAMERUN's keys (tools/v9k/nf6/c5lab.tcl) with every picture's record (tools/v9k/jy4/j4run.tcl, j4.bin). The port's side: step nf3's model of
the picture from the rules' bytes (tools/v9k/nf6/c5chk.py, which finds the V9990's frames equal to it). The arcade's side: the same model from MAME's
sprite list, camera and layers of the tick (tools/v9k/nf3/nf3_state.py, which step nf3 found equal to MAME's snapshots). So the colours are the same on
both sides, and what is left is who stands where, in which frame, in which order: RoboCop's legs, the sparks, the explosions, the bullets, the flash.
The HUD's letters are the port's on both sides. K: ticks from the crane's making. Prints the ticks that differ, by box, and what each side has there.
--star: the arcade's stars of a hit unmirrored, as the port draws his shots' (one tick each). --spoil: the arcade's side one tick later (the check must
then fail)."""
import collections
import os
import sys
from pathlib import Path

import numpy as np

K = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(K / "tools/v9k" / d) for d in ("jy8", "nf4", "nf6")]
sys.path[:0] = [str(K / "tools/v9k/nf3")]
os.environ.setdefault("JY_RUNS", str(Path.home() / "msxports-work/v9k/nf1_runs/mame"))
import c5win  # noqa: E402
import n4chk  # noqa: E402
import nf3_state as ST  # noqa: E402


def states(model):
    """{picture: the port's state for the model}, as c5win.Model draws it"""
    c, out = model.c, {}
    for n, (p, cam, objs, blink, left) in c.done.items():
        if p.b(c.L["ED_PH"]) < 2:
            continue
        roof = c.arena(p)
        st = {"cam": list(cam), "objs": objs, "behind": [bool(q[3] & 2) for q in objs], "blink": blink, "text": c.text(p),
              "late": bool((c.next.get(n) or p).b(n4chk.LATE)), "gone": c.gone(n, p), "cab": c.cab(p) if roof else None}
        out[n] = (p, st)
    return out


def blobs(d):
    """the boxes of a difference: [(pixels, x0, y0, x1, y1)], the largest first; what lies within 8 px is one"""
    at = collections.defaultdict(list)
    for y, x in zip(*np.nonzero(d)):
        at[(y // 8, x // 8)].append((x, y))
    out, left = [], set(at)
    while left:
        todo, pts = [left.pop()], []
        while todo:
            r, c = todo.pop()
            pts += at[(r, c)]
            for q in [(r + i, c + j) for i in (-1, 0, 1) for j in (-1, 0, 1)]:
                if q in left:
                    left.discard(q)
                    todo.append(q)
        xs, ys = [q[0] for q in pts], [q[1] for q in pts]
        out.append((len(pts), int(min(xs)), int(min(ys)), int(max(xs)) + 1, int(max(ys)) + 1))
    return sorted(out, reverse=True)


def near(objs, cam, box):
    """the objects of a state whose place is by a box (the window's)"""
    r = []
    for o in objs:
        x, y = o[1] - cam[0], o[2] - cam[1] - 36
        if box[1] - 60 <= x <= box[3] + 60 and box[2] - 20 <= y <= box[4] + 112:
            r.append((o[0], x, y, o[3] & 1))
    return r


def main(a):
    if len(a) < 4:
        print(__doc__)
        return 2
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d                                           # noqa: E731
    model = c5win.Model(a[1], a[2])
    v, L = model.c.L["tc_slot"] + 64, model.c.L
    m = ST.Moments(a[3])
    tr = m.run.trace
    t0 = next(t for t in sorted(tr) if any(o["type"] == 0x16 for o in tr[t]["objs"].values())) + int(opt("--off", 0))
    lo, hi, mn = int(opt("--from", 1)), int(opt("--to", 10 ** 6)), int(opt("--min", 1))
    bad, what, seen, sheet = [], collections.Counter(), 0, []
    star = model.c.e["V9_EB_BASE"] + 8 if hasattr(model.c, "e") else None
    k0 = None
    last = None
    for n, (p, st) in sorted(states(model).items()):
        k = p.w(v + 11)                                         # the crane's age: its ticks (1 at its first)
        if p.b(v) == 3:                                         # (gone: the age stands; the clear's own count goes on)
            k = (k0 or 0) + p.w(v + 17)
        elif p.b(v) == 2:
            k0 = k - p.w(v + 17) if k0 is None else k0
        if not lo <= k <= hi or p.b(L["flow"]) or p.b(L["V9_HOLD"]):
            continue
        t = t0 + k + ("--spoil" in a)
        if t not in tr or k == last:
            continue
        last = k
        try:
            w = m.state(t)
        except Exception as e:                                                                              # noqa: BLE001
            what[f"no state: {e}"] += 1
            continue
        if "--star" in a:                                       # (his shot's star: the port's is not mirrored, on every round)
            q0, his = range(m.t.spark, m.t.spark + 4), {(o[1], o[2]) for o in st["objs"] if o[0] == star}
            w["objs"] = [[m.t.spark if o[0] in q0 and (o[1] + 1, o[2] + 1) in his else o[0]] + list(o[1:]) for o in w["objs"]]
        w["text"] = st["text"]
        w["blink"] = st["blink"]
        w["late"] = st["late"]
        w.setdefault("cab", None)
        q = [(model.c.d.draw(s, limit=10 ** 3).rgb.astype(int) + 4) * 31 // 255 for s in (st, w)]
        d = (q[0] != q[1]).any(2)
        seen += 1
        if d.sum() >= mn:
            b = blobs(d)
            bad.append((k, t, n, int(d.sum()), b))
            sheet.append((k, t, n, q, d, b, st, w))
    print(f"{a[1]} beside {a[3]} (the crane at {t0}): {seen} ticks compared, {seen - len(bad)} the same in every pixel", dict(what) if what else "")
    runs = []
    for k, t, n, px, b in bad:
        if runs and k == runs[-1][1] + 1:
            runs[-1][1] = k
            runs[-1][2] += px
        else:
            runs.append([k, k, px, b[:3]])
    print("  the runs of ticks that differ (first, last, pixels in all, the first one's boxes):")
    for r in runs[:int(opt("--top", 60))]:
        print("   ", r)
    if opt("--sheet"):
        pick = sorted(sheet, key=lambda s: -s[5][0][0])
        got, use = set(), []
        for s in pick:                                          # (the largest of each run)
            r = next(i for i, q in enumerate(runs) if q[0] <= s[0] <= q[1])
            if r not in got:
                got.add(r)
                use.append(s)
        use = sorted(use[:15])
        for k, t, n, q, d, b, st, w in use:
            print(f"   tick {k} (MAME {t}, picture {n}) boxes {b[:3]}")
            print("      port  ", near(st["objs"], st["cam"], b[0])[:8])
            print("      arcade", near(w["objs"], w["cam"], b[0])[:8])
        c5win.W.F.sheet([x for s in use for x in (s[3][0], s[3][1], np.where(s[4][..., None], np.array([31, 0, 31]), s[3][1] // 3))],
                        [x for s in use for x in (f"port tick {s[0]}", f"arcade {s[1]}", "where")], 3, opt("--sheet"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
