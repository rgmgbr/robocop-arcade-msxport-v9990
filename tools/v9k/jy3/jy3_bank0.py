#!/usr/bin/env python3
"""jy3_bank0.py: palette bank 0 of map 4 by scene: both layers and the machines' sprite palettes 1, 2 and 14.

    fit(cuts, free, seeds) -> a dict: banks (4 x 16 x 3, 5 bits), the index images of the two layers, the pens of the
    machines' palettes, the loss

The scenes follow the camera's x alone (the camera goes up and down only between x 1280 and 1371, inside scene 1):
scene 0 from 256 (the street: the rollers, the presses), 1 from cuts[0] (the lift), 2 from cuts[1] (the upper street),
3 the arena, switched at the boss point (1792, 384: the vehicles). Cuts stand where no machine of bank 0 is in view.

A change of scene must not be seen. Each pixel of a layer keeps one entry over the whole map, so:
- an item is one arcade colour of one layer in one zone: the pixels seen in the same scenes and across the same cuts
  (from MAME's camera places, every frame of the runs, weighted by the frames);
- an entry is locked at a cut (its colour the same in both scenes) or free there; an item seen across a cut may only
  take an entry locked at it. `free` gives how many entries each cut may change. So no pixel changes colour at a cut;
- the machines' colours weigh at least MACH of the scenery's in their scene (jybanks.py's way).
The colours: v9conv.py's rule (hue weighted, lightness guarded), by a k-means whose centres are the best of all 32,768
colours, from several starts; layer B's pixels may also take entry 0, the backdrop's black."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jy3com as C  # noqa: E402

J, V = C.J, C.V
NS = 4
ALL5 = np.array([(r, g, b) for r in range(32) for g in range(32) for b in range(32)], np.int64)
MACH = 0.3                                  # a machine palette's least weight in its scene, of the scenery's
# the machines: (name, arcade palette) -> the scenes that show them
MACHINES = {("lift", 1): (1,), ("rollers", 2): (0,), ("press", 14): (0,), ("vehicle", 1): (3,), ("vehicle", 2): (3,)}
_lab_all = None


def cost_all(src8):
    """(n, 32768) float32: the rule's cost of each source colour shown as each 5-bit colour."""
    global _lab_all
    if _lab_all is None:
        _lab_all = V.lab(V.shown(ALL5))
    ls = V.lab(np.asarray(src8, np.float64))
    return np.concatenate([V.cost(ls[i:i + 8], _lab_all).astype(np.float32) for i in range(0, len(ls), 8)])


def cameras(runs=C.RUNS):
    """{(front x, y, back x, y): frames} over the runs."""
    cams = {}
    for r in runs:
        run = J.Run(r)
        u, n = np.unique(np.stack([run.fx, run.fy, run.bx, run.by], 1), axis=0, return_counts=True)
        for k, c in zip(map(tuple, u.tolist()), n.tolist()):
            cams[k] = cams.get(k, 0) + c
    return cams


def scene_of(cx, cuts):
    return 3 if cx >= C.CX1 else int(cx >= cuts[0]) + int(cx >= cuts[1])


def presence(cams, cuts, front, back):
    """The frames each layer's pixel is seen in, by scene, and whether it is seen across each cut."""
    h, w = front.shape
    Wf, Wb = np.zeros((NS, h, w), np.float32), np.zeros((NS, h, w), np.float32)
    Xf, Xb = np.zeros((3, h, w), bool), np.zeros((3, h, w), bool)
    r0, r1 = J.WIN0, J.WIN0 + J.WINH
    solid = front >= 0
    marks = (cuts[0], cuts[1], C.CX1)
    for (cx, cy, bx, by), n in cams.items():
        s = scene_of(cx, cuts)
        n = float(n) ** 0.5 if n > 1 else 1.0               # a long wait in one place counts less than a walk through it
        fr = np.s_[cy + r0:cy + r1, cx:cx + 256]
        br = np.s_[by + r0:by + r1, bx:bx + 256]
        seen = ~solid[fr]
        Wf[s][fr] += n
        Wb[s][br] += n * seen
        for b, m in enumerate(marks):
            if abs(cx - m) <= 8 or (b == 2 and cx >= C.CX1):
                Xf[b][fr] = True
                Xb[b][br] |= seen
    Wf *= solid
    Xf &= solid
    return Wf, Wb, Xf, Xb


def items_of(layer, name, W, X, pal):
    """The items of a layer: (rows {layer, colour, w by scene, cut flags}, the item number of each pixel)."""
    seen = W.any(0) & (layer >= 0)
    zone = sum((W[s] > 0).astype(np.int64) << s for s in range(NS)) + sum(X[b].astype(np.int64) << (4 + b) for b in range(3))
    c5 = V.to5(pal)
    cid = c5[:, 0] * 1024 + c5[:, 1] * 32 + c5[:, 2]
    key = np.where(seen, cid[np.maximum(layer, 0)] * 128 + zone, -1)
    u, inv = np.unique(key, return_inverse=True)
    inv = inv.reshape(key.shape)
    rows, num = [], np.full(len(u), -1)
    for i, k in enumerate(u):
        if k < 0:
            continue
        m = inv == i
        z, c = int(k) % 128, int(k) // 128
        num[i] = len(rows)
        src = pal[layer[m][0]]
        rows.append({"layer": name, "c5": (c >> 10, c >> 5 & 31, c & 31), "rgb": tuple(int(v) for v in src),
                     "w": [float(W[s][m].sum()) for s in range(NS)], "x": [bool(z >> 4 + b & 1) for b in range(3)]})
    return rows, num[inv]


def machine_items(pal, scen):
    """The machines' items from the sprite cells they show (the runs' pictures, every object's cells at one weight)."""
    cells = J.cells()
    codes = {("lift", 1): [0x4CC, 0x4CD], ("rollers", 2): list(range(0x4B2, 0x4C2)), ("press", 14): list(range(0x4DD, 0x4E8))}
    veh = {}
    z = np.load(Path.home() / "msxports-work/v9k/jy1_runs/out/objs.npz")
    import json
    for k, p in zip(z["keys"], z["pics"]):
        k = json.loads(str(k))
        if k[0] == "o" and k[1] in (0x22, 0x23, 0x24) and k[6] != 15:
            for c, p_, *_ in json.loads(str(p)):
                if p_ in (1, 2):
                    veh.setdefault(("vehicle", p_), set()).add(c)
    codes.update({k: sorted(v) for k, v in veh.items()})
    out = []
    for m, cs in codes.items():
        n = np.zeros(16)
        for c in cs:
            n += np.bincount(cells[c].ravel(), minlength=16)
        n[0] = 0
        for pen in np.nonzero(n)[0]:
            w = [0.0] * NS
            for s in MACHINES[m]:
                w[s] = float(n[pen] / n.sum() * MACH * scen[s])
            rgb = pal[256 + 16 * m[1] + int(pen)]
            out.append({"layer": m, "pen": int(pen), "c5": tuple(int(v) for v in V.to5(rgb)), "rgb": tuple(int(v) for v in rgb),
                        "w": w, "x": [False] * 3})
    return out


def solve(items, free, seeds, log=False):
    """The entries: lock[k][b]; the best of several starts -> (P (15, NS) as colour numbers, the items' entries 1-15, or 0:
    the backdrop's black for layer B)."""
    n = len(items)
    D = cost_all([i["rgb"] for i in items])
    W = np.array([i["w"] for i in items], np.float32)                        # (n, NS)
    X = np.array([i["x"] for i in items], bool)
    isb = np.array([i["layer"] == "back" for i in items])
    black = D[:, 0]
    best = None
    for seed in seeds:
        rng = np.random.default_rng(seed)
        lock = np.ones((15, 3), bool)
        for b in range(3):
            lock[rng.permutation(15)[:free[b]], b] = False
        # the segments of each entry: runs of scenes with one colour
        segs = []
        for k in range(15):
            g, cur = [], [0]
            for b in range(3):
                if lock[k, b]:
                    cur.append(b + 1)
                else:
                    g.append(cur)
                    cur = [b + 1]
            segs.append(g + [cur])
        allow = np.array([[all(lock[k, b] or not X[i, b] for b in range(3)) for k in range(15)] for i in range(n)])
        # the start: weighted picks
        P = np.zeros((15, NS), np.int64)
        tot = W.sum(1)
        cur_cost = np.full((n, NS), 1e5, np.float32)
        for k in rng.permutation(15):
            for g in segs[k]:
                wg = W[:, g].sum(1) * allow[:, k]
                gain = (np.minimum(cur_cost[:, g], 1e5) * W[:, g]).sum(1) * allow[:, k]
                p = gain / gain.sum() if gain.sum() > 0 else wg / max(wg.sum(), 1e-9)
                if not np.isfinite(p).all() or p.sum() <= 0:
                    i = int(rng.integers(n))
                else:
                    i = int(rng.choice(n, p=p / p.sum()))
                c = items[i]["c5"]
                P[k, g] = c[0] * 1024 + c[1] * 32 + c[2]
            ck = np.where(allow[:, k:k + 1], D[:, P[k]], 1e5)
            take = ((ck - cur_cost) * W).sum(1) < 0
            cur_cost[take] = ck[take]
        last = None
        for it in range(60):
            cst = np.zeros((n, 16), np.float64)
            for k in range(15):
                cst[:, k + 1] = (D[:, P[k]] * W).sum(1) + np.where(allow[:, k], 0, 1e12)
            cst[:, 0] = np.where(isb, black * W.sum(1), 1e15)
            a = cst.argmin(1)
            total = float(cst[np.arange(n), a].sum())
            if last is not None and total >= last - 1e-6:
                break
            last = total
            for k in range(15):
                m = np.nonzero(a == k + 1)[0]
                for g in segs[k]:
                    wg = W[m][:, g].sum(1)
                    if len(m) and wg.sum() > 0:
                        P[k, g] = int((wg[:, None] * D[m]).sum(0).argmin())
                    else:                                                  # an empty entry: the worst item it may take
                        i = int((cst[np.arange(n), a] * allow[:, k]).argmax())
                        c = items[i]["c5"]
                        P[k, g] = c[0] * 1024 + c[1] * 32 + c[2]
        if best is None or total < best[0]:
            best = (total, P.copy(), a.copy(), lock.copy(), seed)
            if log:
                print(f"  seed {seed}: {total / W.sum():.2f} after {it} turns", flush=True)
    return best


def count_patterns(idx, box, size=8):
    """The unique patterns (8 x 8, or 16 x 16 tiles) of a layer's box (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = box
    q = idx[y0:y1, x0:x1]
    h, w = q.shape
    c = q.reshape(h // size, size, w // size, size).transpose(0, 2, 1, 3).reshape(-1, size * size)
    return len(np.unique(c, axis=0))


def unify(items, P, a, lock, layer, num, off, box, limit):
    """Fewer patterns: a colour that takes several entries over a layer's zones makes the same arcade tile several
    patterns. The colours whose zones lose least by one common entry get it, as many as it takes for the layer's box to hold at
    most limit[0] patterns and limit[1] tiles of 16 x 16. Changes a in place; returns (patterns and tiles before, after, the
    colours joined, the mean cost it adds)."""
    D = {}
    by = {}
    for i, it in enumerate(items):
        if it["layer"] == layer:
            by.setdefault(it["c5"], []).append(i)
    todo = []
    for c, ix in by.items():
        if len({int(a[i]) for i in ix}) < 2:
            continue
        d = cost_all([items[ix[0]]["rgb"]])[0]
        W = np.array([items[i]["w"] for i in ix])
        ok = [k for k in range(15) if all(lock[k, b] or not items[i]["x"][b] for i in ix for b in range(3))]
        if not ok:
            continue
        one = min((float((d[P[k]][None] * W).sum()), k) for k in ok)
        now = sum(float((d[P[a[i] - 1]] * W[j]).sum()) if a[i] else float(d[0] * W[j].sum()) for j, i in enumerate(ix))
        todo.append((one[0] - now, one[1], ix))
    todo.sort(key=lambda q: q[0])

    def made(n):
        b = a.copy()
        for _, k, ix in todo[:n]:
            b[ix] = k + 1
        A = np.append(b, 0)
        idx = np.where(num >= 0, A[np.where(num >= 0, num + off, -1)], 0).astype(np.uint8)
        return b, (count_patterns(idx, box), count_patterns(idx, box, 16))
    before = made(0)[1]
    lo, hi = 0, len(todo)
    while lo < hi:
        mid = (lo + hi) // 2
        if all(v <= w for v, w in zip(made(mid)[1], limit)):
            hi = mid
        else:
            lo = mid + 1
    b, n = made(lo)
    a[:] = b
    return before, n, lo, round(sum(q[0] for q in todo[:lo]) / sum(sum(i["w"]) for i in items), 3)


def de(items, P, a, sel, s):
    """(mean dE76, 95th centile, % past K3b's guards) of the chosen items in scene s."""
    i = [k for k in range(len(items)) if sel(items[k]) and items[k]["w"][s] > 0]
    if not i:
        return None
    src = np.array([items[k]["rgb"] for k in i])
    dst = np.array([ALL5[P[a[k] - 1, s]] if a[k] else (0, 0, 0) for k in i])
    w = np.array([items[k]["w"][s] for k in i])
    f = V.figures(src, w, dst)
    return f["mean_dE"], f["p95_dE"], f["hue_swapped_pct"] + f["lightness_moved20_pct"]


FBOX, BBOX = (256, 256, 2048, 768), (256, 512, 896, 768)


def fit(cuts=(1088, 1600), free=(3, 3, 5), seeds=range(8), cams=None, log=False, limits=((800, 9999), (256, 255))):
    pal = J.Run("j4n").pal.astype(np.int64)
    front, back = J.world("front")[0], J.world("back")[0]
    cams = cams or cameras()
    Wf, Wb, Xf, Xb = presence(cams, cuts, front, back)
    fi, fn = items_of(front, "front", Wf, Xf, pal)
    bi, bn = items_of(back, "back", Wb, Xb, pal)
    scen = [sum(i["w"][s] for i in fi + bi) for s in range(NS)]
    mi = machine_items(pal, scen)
    items = fi + bi + mi
    total, P, a, lock, seed = solve(items, free, seeds, log)
    banks = np.zeros((NS, 16, 3), np.int64)
    for s in range(NS):
        banks[s, 1:] = ALL5[P[:, s]]
    joined = {"front": unify(items, P, a, lock, "front", fn, 0, FBOX, limits[0]),
              "back": unify(items, P, a, lock, "back", bn, len(fi), BBOX, limits[1])}
    A = np.append(a, 0)
    idxF = np.where(fn >= 0, A[np.where(fn >= 0, fn, -1)], 0).astype(np.uint8)
    nb = np.where(bn >= 0, bn + len(fi), -1)
    idxB = np.where(nb >= 0, A[nb], 0).astype(np.uint8)
    pens = {}
    for k, it in enumerate(mi):
        pens.setdefault(it["layer"], [0] * 16)[it["pen"]] = int(a[len(fi) + len(bi) + k])
    rep = {}
    for s in range(NS):
        rep[s] = {"scenery": de(items, P, a, lambda i: i["layer"] in ("front", "back"), s),
                  "front": de(items, P, a, lambda i: i["layer"] == "front", s),
                  "back": de(items, P, a, lambda i: i["layer"] == "back", s)}
        for m, ss in MACHINES.items():
            if s in ss:
                rep[s]["/".join(map(str, m))] = de(items, P, a, lambda i, m=m: i["layer"] == m, s)
    return {"banks": banks, "front": idxF, "back": idxB, "pens": pens, "lock": lock, "cuts": tuple(cuts), "free": tuple(free),
            "report": rep, "joined": joined, "cost": total, "seed": seed, "items": items, "a": a, "P": P, "seen_front": Wf.any(0), "seen_back": Wb.any(0)}


if __name__ == "__main__":
    import itertools
    import time
    t0 = time.time()
    cams = cameras()
    for cuts, free in [((1088, 1600), (3, 3, 4)), ((1088, 1600), (4, 3, 6))]:
        r = fit(cuts, free, range(4), cams, True)
        print(cuts, free, round(time.time() - t0, 1), "s; cost", round(r["cost"] / 1e6, 2), "items", len(r["items"]))
        for s, d in r["report"].items():
            print("  scene", s, d)
