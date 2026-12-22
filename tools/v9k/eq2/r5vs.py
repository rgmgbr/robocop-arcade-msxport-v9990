#!/usr/bin/env python3
"""r5vs.py (eq2r, 2026-12-21): the whole of round 5 beside the arcade's, every tick: what a player would see otherwise than in the arcade.

    r5vs.py RUN ROM MAMERUN [--from A] [--to B] [--sheet DIR] [--top N] [--min PX] [--nolimit] [--spoil KIND] [--json OUT]

RUN: a run by the keys of MAMERUN (tools/v9k/nf6/c5lab.tcl or nf5/r5p5.tcl, mode "sync") with every picture's record (tools/v9k/jy4/j4run.tcl: j4.bin)
and the pilot's log (r5_log.txt); ROM: the build's prefix (its labels). Both sides are drawn by step nf3's model with round 5's own cells and
colours: the port's from the rules' bytes of the picture (nf4/n4chk.py and nf6/c5chk.py hold the sprite table and the V9990's frames against the same
list), with the V9990's 16 sprites a line; the arcade's from MAME's sprite list, camera and layers of the same tick (nf3/nf3_state.py, which step nf3
found equal to MAME's snapshots), without a limit. So the loss of colours is on both sides and everything else that differs is told: a clump of pixels
(those within 8 px of each other), with the things that stand there on one side only, or in another order.
An episode: the same things differing in ticks in a row (3 ticks' pause at most). The table is by kind, the most seen (pixels x ticks) first.
--sheet DIR: a picture for each of the first N episodes: the arcade | the port | where, three times the size.
--spoil KIND (place, gone, order, frame): a fault put into the port's list at every 50th picture: each must be told."""
import collections
import json
import os
import sys
from pathlib import Path

import numpy as np

K = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(K / "tools/v9k" / d) for d in ("jy8", "nf4", "nf6", "nf8", "nf5")]
sys.path[:0] = [str(K / "tools/v9k/nf3")]
os.environ.setdefault("JY_RUNS", str(Path.home() / "msxports-work/v9k/nf1_runs/mame"))
os.environ.setdefault("NF_RUNS", os.environ["JY_RUNS"])
import c5win  # noqa: E402
import n4chk  # noqa: E402
import nf3_state as ST  # noqa: E402
from r5log5 import Log  # noqa: E402

FIRE = {"EBD", "EBF", "SPARK", "EB_", "FB", "FBF", "FBF2", "GR_", "SH_", "W1_", "W2", "W3"}


def blobs(d):
    """the boxes of a difference [(pixels, x0, y0, x1, y1)], the largest first; what lies within 8 px is one"""
    at = collections.defaultdict(list)
    for y, x in zip(*np.nonzero(d)):
        at[(y // 8, x // 8)].append((int(x), int(y)))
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
        out.append((len(pts), min(xs), min(ys), max(xs) + 1, max(ys) + 1))
    return sorted(out, reverse=True)


class Side:
    """The boxes and names of a state's things."""

    def __init__(self, model):
        self.c = model.c
        self.d = model.c.d
        self.nm = self.c.namer()
        self._box = {}

    def name(self, o):
        try:
            return self.nm(o)
        except Exception:                                                                                   # noqa: BLE001
            return str(o[0])

    def box(self, o, cam, blink):
        """the window box of a thing's pieces"""
        try:
            q = self.d.pieces(o[0], o[1] - cam[0], o[2] - cam[1] - 36, blink) if not isinstance(o[0], tuple) else []
        except Exception:                                                                                   # noqa: BLE001
            q = []
        q = [(p[0], p[1]) for p in q]
        if not q:
            x, y = o[1] - cam[0], o[2] - cam[1] - 36
            return x - 16, y - 80, x + 16, y
        return min(p[0] for p in q), min(p[1] for p in q), max(p[0] for p in q) + 16, max(p[1] for p in q) + 16


def read_log(run):
    """the pilot's log without nf6/c5end.tcl's lines "Z SECONDS VBL what", which nf5/r5log5.py takes for the clamps'"""
    import tempfile
    p = Path(run) / "r5_log.txt"
    s = [ln for ln in p.read_text().splitlines() if not (ln.startswith("Z ") and "." in ln.split()[1])]
    with tempfile.TemporaryDirectory() as d:
        q = Path(d) / "r5_log.txt"
        q.write_text("\n".join(s) + "\n")
        return Log(q)


def key(o):
    return (str(o[0]), o[1], o[2], o[3] & 1)


def touch(a, b, m=0):
    return a[0] - m < b[3] and b[1] < a[2] + m and a[1] - m < b[4] and b[2] < a[3] + m


def cause(side, st, w, b):
    """what differs within a clump's box: [(side, name, x, y, number)]; nothing: an order, a limit, a layer"""
    A, B = collections.Counter(key(o) for o in st["objs"]), collections.Counter(key(o) for o in w["objs"])
    out = []
    for tag, objs, other, s in (("port", st["objs"], B, st), ("arcade", w["objs"], A, w)):
        left = collections.Counter(other)
        for o in objs:
            k = key(o)
            if left[k] > 0:
                left[k] -= 1
                continue
            bx = side.box(o, s["cam"], s.get("blink", 0))
            if touch(bx, b, 1):
                out.append((tag, side.name(o), o[1], o[2], str(o[0]), o[3] & 1))
    return out


def kind(cs, st, w, b, lim):
    """one short word for a clump"""
    if lim:
        return "lost to the line's limit"
    if not cs:
        if st["cam"] != w["cam"]:
            return "camera"
        return "order, depth or layer"
    p, a = [c for c in cs if c[0] == "port"], [c for c in cs if c[0] == "arcade"]
    np_, na = sorted({c[1] for c in p}), sorted({c[1] for c in a})
    if np_ == na:
        if {(c[2], c[3]) for c in p} != {(c[2], c[3]) for c in a}:
            return "place: " + "+".join(np_)
        if {c[4] for c in p} != {c[4] for c in a}:
            return "picture: " + "+".join(np_)
        return "green: " + "+".join(np_)
    return "port has " + ("+".join(np_) or "-") + ", arcade " + ("+".join(na) or "-")


def main(a):
    if len(a) < 4:
        print(__doc__)
        return 2
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d                                           # noqa: E731
    model = c5win.Model(a[1], a[2])
    c = model.c
    side = Side(model)
    lg = read_log(a[1])
    ticks = sorted(lg.T)
    times = np.array([lg.T[n]["t"] for n in ticks])
    m = ST.Moments(a[3])
    tr = m.run.trace
    lo, hi, mn = int(opt("--from", 1)), int(opt("--to", 10 ** 6)), int(opt("--min", 1))
    spoil = opt("--spoil")
    seen = same = put = told = hidden = 0
    odd, eps, live, camoff, hisoff, lagged = [], [], {}, 0, 0, 0
    skipped = collections.Counter()
    last = None
    for n, (p, cam, objs, blink, left) in sorted(c.done.items()):
        i = int(np.searchsorted(times, p.t0, side="right")) - 1
        if i < 0:
            continue
        t = ticks[i] + 1                                        # (MAME's tick: the port's line of tick n is its state before it, a picture shows its state after it)
        if not lo <= t <= hi or t == last:
            continue
        if p.b(c.L["V9_HOLD"]) or p.b(c.L["flow"]):
            skipped["a window or the round's end"] += 1
            continue
        if t not in tr or t not in m.run.own:
            skipped["no tick of MAME's"] += 1
            continue
        last = t
        roof = c.arena(p)
        st = {"cam": list(cam), "objs": [list(o) for o in objs], "behind": [bool(q[3] & 2) for q in objs], "blink": blink, "text": c.text(p),
              "late": bool((c.next.get(n) or p).b(n4chk.LATE)), "gone": c.gone(n, p), "cab": c.cab(p) if roof else None, "crate": c.crate.get(n), "red": c.red(p)}
        try:
            w = m.state(t)
        except Exception as e:                                                                              # noqa: BLE001
            skipped[f"no state: {e!r}"[:60]] += 1
            continue
        w["text"], w["blink"], w["red"] = st["text"], st["blink"], st["red"]
        his = [o for o, ow in zip(w["objs"], w["owners"]) if ow == "r"]
        q0, q1 = tr.get(t - 1), tr[t]
        if his and q0 and "--lag" not in a:                     # (while the view moves the arcade draws him where he stood a tick before: 2 px, always; --lag: told)
            dx, dy = q1["x"] - q0["x"], q1["y"] - q0["y"]
            body = [o for o in his if (o[1], o[2]) == (q0["x"], q0["y"])]
            if (dx or dy) and body:
                lagged += 1
                for o in his:
                    o[1], o[2] = o[1] + dx, o[2] + dy
        w.setdefault("cab", None)
        plain = None
        if spoil and seen % 50 == 25 and len(st["objs"]) > 2:
            plain = c.d.draw({**st, "objs": [list(o) for o in st["objs"]], "behind": list(st["behind"])}, limit=16).rgb
            v = next((k for k in range(len(st["objs"])) if side.name(st["objs"][k]) not in FIRE and side.name(st["objs"][k]) != "RoboCop"), 0)
            if spoil == "gone":
                del st["objs"][v], st["behind"][v]
            elif spoil == "place":
                st["objs"][v][1] += 1
            elif spoil == "order":
                st["objs"] = st["objs"][::-1]
                st["behind"] = st["behind"][::-1]
            elif spoil == "frame" and isinstance(st["objs"][v][0], int):
                st["objs"][v][0] += 2
        arena = c.d.arena
        P = (c.d.draw(st, limit=10 ** 3 if "--nolimit" in a else 16).rgb.astype(int) + 4) * 31 // 255
        c.d.arena = arena
        A = (c.d.draw(w, limit=10 ** 3).rgb.astype(int) + 4) * 31 // 255
        if plain is not None:
            plain = (plain.astype(int) + 4) * 31 // 255
            put += 1
            told += bool(((P != A).any(2) != (plain != A).any(2)).any())
            hidden += bool((plain == P).all())                  # (the thing stood outside the window or wholly behind another: nothing to be seen)
        seen += 1
        camoff += st["cam"] != list(w["cam"])
        q = tr[t]
        hisoff += (p.w(c.L["rx"]), p.w(c.L["ry"])) != (q["x"], q["y"])
        d = (P != A).any(2)
        px = int(d.sum())
        if px < mn:
            same += px == 0
            now = {}
        else:
            U = (c.d.draw(st, limit=10 ** 3).rgb.astype(int) + 4) * 31 // 255 if "--nolimit" not in a else P
            now = {}
            for b in blobs(d):
                box = b[1:]
                lim = bool((P[b[2]:b[4], b[1]:b[3]] != U[b[2]:b[4], b[1]:b[3]]).any()) and not (U[b[2]:b[4], b[1]:b[3]] != A[b[2]:b[4], b[1]:b[3]]).any()
                cs = [] if lim else cause(side, st, w, b)
                kd = kind(cs, st, w, b, lim)
                e = now.setdefault(kd, [0, box, cs])
                if b[0] > e[0]:
                    now[kd] = [e[0] + b[0], box, cs]
                else:
                    e[0] += b[0]
            odd.append((t, n, px))
        for kd, (k, box, cs) in now.items():
            e = live.get(kd)
            if e and t - e["to"] <= 3:
                e["to"], e["ticks"], e["px"] = t, e["ticks"] + 1, e["px"] + k
                if k > e["most"]:
                    e.update(most=k, at=(t, n), box=box, cs=cs, pic=(P, A, d) if opt("--sheet") else None)
            else:
                if e:
                    eps.append(e)
                live[kd] = {"kind": kd, "from": t, "to": t, "ticks": 1, "px": k, "most": k, "at": (t, n), "box": box, "cs": cs, "pic": (P, A, d) if opt("--sheet") else None,
                            "cam": st["cam"]}
    eps += list(live.values())
    print(f"{a[1]} beside {a[3]}: {seen} ticks compared, {same} the same in every pixel ({100 * same / max(1, seen):.1f} %); the camera elsewhere in {camoff}, "
          f"he in {hisoff}; drawn a step behind himself by the arcade in {lagged}; left out: {dict(skipped)}")
    if spoil:
        print(f"  faults put in ({spoil}): {put}, told {told}, {hidden} of them not to be seen in the port's own picture")
    by = collections.defaultdict(list)
    for e in eps:
        by[e["kind"]].append(e)
    rows = sorted(by.items(), key=lambda q: -sum(e["px"] for e in q[1]))
    for kd, es in rows[:int(opt("--top", 60))]:
        b = max(es, key=lambda e: e["px"])
        print(f"  {kd}: {len(es)} times, {sum(e['ticks'] for e in es)} ticks, {sum(e['px'] for e in es)} px in all; the longest {max(e['ticks'] for e in es)}; "
              f"the most {b['most']} px at tick {b['at'][0]} (picture {b['at'][1]}) box {b['box']} {[c[:4] for c in b['cs']][:5]}")
    if opt("--json"):
        Path(opt("--json")).write_text(json.dumps([{k: v for k, v in e.items() if k != "pic"} for e in eps]))
    if opt("--sheet"):
        from PIL import Image, ImageDraw
        out = Path(opt("--sheet"))
        out.mkdir(parents=True, exist_ok=True)
        pick = sorted((max(es, key=lambda e: e["px"]) for _, es in rows), key=lambda e: -e["px"])[:int(opt("--pics", 24))]
        for i, e in enumerate(pick):
            P, A, d = e["pic"]
            row = np.concatenate([A, np.full((212, 4, 3), 31), P, np.full((212, 4, 3), 31), np.where(d[..., None], np.array([31, 0, 31]), A // 3)], 1)
            im = Image.fromarray(np.repeat(np.repeat((row * 255 // 31).astype(np.uint8), 2, 0), 2, 1))
            w_ = Image.new("RGB", (im.width, im.height + 16), (40, 0, 40))
            w_.paste(im, (0, 16))
            ImageDraw.Draw(w_).text((4, 2), f"arcade | port | where   {a[3]} tick {e['at'][0]} picture {e['at'][1]}  {e['kind']}  ({e['ticks']} ticks)", fill=(255, 255, 255))
            w_.save(out / f"{i:02d}_{e['at'][0]}.png")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
