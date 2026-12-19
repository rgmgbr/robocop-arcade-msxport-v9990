#!/usr/bin/env python3
"""nf3_proof.py: v9pic5.py's pictures against the arcade's at the same moments (step nf3's proof; round 4's jy3_proof.py for round 5).

    nf3_proof.py OUT.json [--every N] [--runs a,b,...] [--ticks N]

The moments: every tick of a run with a snapshot (one in 20), none chosen; with --ticks every Nth tick of all. The arcade's picture is
jycom's way (the tile layer at the list's camera, every sprite cell in its order: nf1's check finds it equal to MAME's snapshots), without
the text. Each of its pixels becomes the entry that the generator's maps give it: that is what the V9990's picture must hold there. A pixel
that differs is missing, out of place or of another object ("bad"); told apart are the hit flash's greens (the remap gives one of the three,
not always the arcade's), what our records wear on purpose on POWER's lines (his boots, the things on the floor), RoboCop's pieces on the
HUD's top lines (N3_TMAP), what a hit flash has not reached yet in the arcade's list of that very tick ("half a flash": one of its cells is
green already, and our whole object is), the dot of a bullet that map 2's record has in a lighter red (DOT: rounds 1, 2 and 4 show it so), and a flight's
edge that the arcade shows a tick or four later than its place asks for (its trigger: "early"). A "hole" is the backdrop's black of ours where
the arcade's picture is not near black: what both the maps and the fit left out.

Then what stands in an entry that the HUD's bands hold on its line ("band"), and the loss in colour: the mean CIELAB distance between the
arcade's colour and ours by place and by object."""
import collections
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nf3com as C  # noqa: E402
import nf3_sprites as S  # noqa: E402
import nf3_state as ST  # noqa: E402
import v9pic5 as P  # noqa: E402
import jy3_proof as PR4  # noqa: E402

J, V = C.J, C.V
J.TYPES.update({0x0A: "flight $0A", 0x11: "bar $11", 0x13: "clamps $13", 0x14: "ball $14", 0x15: "rail $15", 0x16: "cab $16"})


HOLE = 16                                                       # CIELAB's L from which a pixel of the arcade's is not near black
DOT = (256 + 16 * 4 + 3, 16 + 9)                                # a bullet's pen 3 of palette 4, and the entry that map 2's records give it


class Arcade:
    """The arcade's pictures of a run, as palette numbers and as the entries they must become."""

    def __init__(self, m, d):
        self.m, self.run, self.d = m, m.run, d
        z = np.load(C.G3 / "fit3.npz")
        self.A, self.B, self.rows, self.bank_of = z["front"].astype(np.int64), z["back"].astype(np.int64), z["penmap"], z["bank_of"]
        self.cab, self.cab_green = z["cab"].astype(np.int64), z["cab_green"].astype(np.int64)
        self.car = {tuple(int(v) for v in k): img.astype(np.int64) for k, img in zip(z["car_keys"], z["car_cells"])}
        self.cells = J.cells()
        sys.path.insert(0, str(C.ROOT / "tools/v9k/m2i2"))
        import m2i2_extra as X2
        fb5 = np.load(C.C4.M2F / "fit.npz")["banks"].astype(np.int64)
        s2 = np.load(C.C4.M2F / "sprites2.npz", allow_pickle=True)
        X2.records(C.ROOT, s2["penmap"].astype(np.int64), s2["bank_of"], fb5)
        self.over = {t: {k: 16 * v[0] + v[1] for k, v in o.items()} for t, o in X2.OVERLAYS.items()}     # a solid's overlaid pens
        self.foot = S.boots(d.pal)
        self.to1 = np.zeros(16, np.int64)
        self.to1[1:] = V.nearest(V.shown(d.pal[2][1:]), d.pal[1][1:]) + 1

    def entries(self, ow, typ, code, pal, t):
        r = S.pal_row(code, pal, typ)
        e = 16 * self.bank_of[r] + self.rows[r]
        if ow and ow[0] == "c":
            q = self.m.solids[t].get(int(ow[1:])) or self.m.solids.get(t - 1, {}).get(int(ow[1:]))   # (taken in this tick: drawn, then gone)
            for (p, pen), v in self.over.get(q[1] if q else None, {}).items():
                if p == pal:
                    e = e.copy()
                    e[pen] = v
            if q and q[1] in S.ON_FLOOR:
                e = np.where((e >> 4 == 2) & np.isin(e & 15, S.BAR_ENT), 16 + self.to1[e & 15], e)
        return e

    def picture(self, t):
        """(palette numbers, the entries wanted, what each pixel is: the owner's index + 1, -1 layer A, -2 layer B, green, owners)"""
        cx, cy, ent = self.run.ticks[t]
        tr = self.run.trace[t]
        win = np.s_[cy + 36:cy + 248, cx:cx + 256]
        pn = J.world("front")[0][win].copy()
        want = self.B[win].copy()
        who = np.full(pn.shape, -2)
        green = np.zeros(pn.shape, bool)
        owners = []
        for ow, cs in self.m.groups(t):
            owners.append(ow)
            q0 = tr["objs"].get(int(ow[1:])) if ow and ow[0] == "o" else None
            typ = q0["type"] if q0 else None
            for code, pal, fx, fy, x, y, blink in cs:
                sx, sy = x - cx, y - cy - 36
                if sx <= -16 or sx >= 256 or sy <= -16 or sy >= 212:
                    continue
                q = self.cells[code]
                w = None
                if typ == 0x19 or pal == 5 and ow and ow[0] == "o":
                    w = self.car.get((code, pal))
                if w is None:
                    w = self.entries(ow, typ, code, pal, t)[q]
                q, w = (q[:, ::-1], w[:, ::-1]) if fx else (q, w)
                q, w = (q[::-1], w[::-1]) if fy else (q, w)
                a0, a1, b0, b1 = max(0, sy), min(212, sy + 16), max(0, sx), min(256, sx + 16)
                q, w = (v[a0 - sy:a1 - sy, b0 - sx:b1 - sx].astype(np.int64) for v in (q, w))
                m = q > 0
                wh = len(owners)
                if typ in (0x0A, 0x0B):
                    w, wh = self.A[a0 + cy + 36:a1 + cy + 36, b0 + cx:b1 + cx], -1
                elif typ == 0x15:
                    w, wh = self.B[a0 + cy + 36:a1 + cy + 36, b0 + cx:b1 + cx], -2
                elif typ == 0x16:
                    ox, oy = q0["x"] - 47 - cx, q0["y"] - 111 - cy - 36
                    pic = self.cab_green + 32 * (self.cab_green > 0) if pal == 15 else self.cab
                    full = np.zeros((212, 256), np.int64)
                    c0, c1, d0, d1 = max(0, oy), min(212, oy + pic.shape[0]), max(0, ox), min(256, ox + pic.shape[1])
                    if c0 < c1 and d0 < d1:
                        full[c0:c1, d0:d1] = pic[c0 - oy:c1 - oy, d0 - ox:d1 - ox]
                    w, wh = full[a0:a1, b0:b1], -1
                pn[a0:a1, b0:b1][m] = 256 + 16 * pal + q[m]
                want[a0:a1, b0:b1][m] = w[m]
                who[a0:a1, b0:b1][m] = wh
                green[a0:a1, b0:b1][m] = pal == 15 and typ != 0x16
        return pn, want, who, green, owners


def name_of(ow, tr):
    return PR4.name_of(ow, tr)


def moments(m, argv):
    """The ticks to look at: those with a snapshot (none chosen), or with --ticks N every Nth."""
    if "--ticks" in argv:
        ts = sorted(m.run.ticks)[::int(argv[argv.index("--ticks") + 1])]
    else:
        every = int(argv[argv.index("--every") + 1]) if "--every" in argv else 1
        ts = sorted(int(p.stem[1:]) for p in (m.run.dir / "snap").glob("t*.png"))[::every]
    return [t for t in ts if t > 0 and t in m.run.ticks and t in m.run.trace and t in m.run.own]      # (tick 0: before the first spawns)


def main(argv):
    out = argv[1]
    runs = argv[argv.index("--runs") + 1].split(",") if "--runs" in argv else C.runs(C.ALL + C.LATER)
    d = P.Data()
    rows, loss = [], collections.defaultdict(lambda: [0.0, 0])
    tot, bands = collections.Counter(), collections.defaultdict(lambda: [0, 0, []])
    labs = V.lab(C.pal().astype(np.float64))
    for name in runs:
        m = ST.Moments(name)
        arc = Arcade(m, d)
        ts = moments(m, argv)
        for t in ts:
            st = m.state(t)
            p = d.draw(st, hud=False)
            pn, want, who, green, owners = arc.picture(t)
            his = np.isin(who, [i + 1 for i, o in enumerate(owners) if o == "r"])
            low = np.where(p.mapped, 16 + d.tmap[arc.foot[want & 15]], 32 + arc.foot[want & 15])     # (his boots' other grey, in either bank)
            foot = his & (want >> 4 == 2)
            want = np.where(p.mapped, 16 + d.tmap[want & 15], want)                      # (his pieces on the HUD's top lines: N3_TMAP)
            diff = p.ent != want
            foot &= diff & (p.ent == low)
            gd = diff & green & np.isin(p.ent, (39, 40, 44))
            dot = diff & (pn == DOT[0]) & (p.ent == DOT[1])
            early = diff & (who == -2) & p.front
            lit = {o for o, q in zip(st["owners"], st["objs"]) if q[3] & 1}
            half = diff & ~green & np.isin(p.ent, (39, 40, 44)) & np.isin(who, [i + 1 for i, o in enumerate(owners) if o in lit])
            assert int(early.sum()) <= 7 * 160, (name, t, int(early.sum()))
            bad = diff & ~gd & ~foot & ~dot & ~early & ~half
            n = int(bad.sum())
            tot["moments"] += 1
            tot["pixels"] += bad.size
            tot["equal"] += n == 0
            tot["green"] += int(gd.sum())
            tot["his boots' other grey"] += int(foot.sum())
            tot["the bullets' dot"] += int(dot.sum())
            tot["half a flash"] += int(half.sum())
            tot["a flight early"] += int(early.sum())
            tot["moments with a flight early"] += bool(early.any())
            tot["his through N3_TMAP"] += int(p.mapped.sum())
            hole = (p.ent == 0) & (labs[pn][..., 0] > HOLE)                              # (nothing of ours where the arcade has a colour)
            tot["holes"] += int(hole.sum())
            tot["moments with a hole"] += bool(hole.any())
            ka = np.array([str(o) for o in owners] + ["back", "front"])[np.where(who > 0, who - 1, who)]
            kb = np.array([str(o) for o in st["owners"]] + ["none", "back", "front"])[np.where(p.who > 0, p.who - 1, len(st["owners"]) + np.where(p.who == -1, 2, np.where(p.who == -2, 1, 0)))]
            other = int((bad & (ka != kb)).sum())
            tot["wrong object"] += other
            tot["moments with a wrong object"] += other > 0
            tot["other entry"] += n - other
            tr = m.run.trace[t]
            held = np.zeros(p.ent.shape, bool)
            for x, y, q in p.hud:
                held[y:y + 16, x:x + 16] |= q > 0
            changed = (p.banks != p.play).any(-1)                                        # line x entry
            band = changed[np.arange(P.H)[:, None], p.ent] & ~held & (p.ent > 0)
            band &= ~((p.ent >> 4 == 1) & np.isin(p.who, [i + 1 for i, o in enumerate(st["objs"]) if o[0] in range(d.e["V9_CAR_BASE"], d.e["V9_CAR_BASE"] + 4)]))
            if band.any():
                tot["band"] += int(band.sum())
                tot["moments with band"] += 1
                for part, ys in (("top", slice(0, 60)), ("middle", slice(60, 184)), ("bottom", slice(184, 212))):
                    for v, k in collections.Counter(p.who[ys][band[ys]].tolist()).items():
                        o = st["owners"][v - 1] if v > 0 else {-1: "front", -2: "back"}[v]
                        z = bands[(part, name_of(o, tr) if v > 0 else o)]
                        z[0] += 1
                        z[1] += k
                        z[2].append((k, name, t))
            r = {"run": name, "tick": t, "bad": n, "other": other, "green": int(gd.sum()), "notes": [str(q)[:200] for q in st["notes"]]}
            if n:
                ys, xs = np.nonzero(bad)
                r["box"] = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
                r["who"] = dict(collections.Counter(name_of(owners[v - 1], tr) if v > 0 else {-1: "front", -2: "back"}[v] for v in who[bad].tolist()))
                r["ours"] = dict(collections.Counter(st["owners"][v - 1] if v > 0 else {-1: "front", -2: "back", 0: "none"}[v] for v in p.who[bad].tolist()))
            rows.append(r)
            dist = np.sqrt(((labs[np.maximum(pn, 0)] - V.lab(p.rgb.astype(np.float64))) ** 2).sum(-1))
            s = C.place(*st["cam"])
            for v in np.unique(who):
                k = {-1: "layer A", -2: "walls"}.get(int(v)) or name_of(owners[int(v) - 1], tr)
                q = (who == v) & ~green & (pn >= 0)
                if q.any():
                    a = loss[(s, k)]
                    a[0] += float(dist[q].sum())
                    a[1] += int(q.sum())
        print(name, "moments", len(ts), flush=True)
    print(dict(tot))
    worst = sorted(rows, key=lambda r: -r["bad"])
    for r in worst[:25]:
        if r["bad"]:
            print(r)
    print("pixels of the play in a band's colour: where, whose, moments, pixels, the most:")
    for k, (n, px, ex) in sorted(bands.items(), key=lambda q: -q[1][1]):
        print("  ", *k, n, px, sorted(ex, reverse=True)[:3])
    res = {"totals": dict(tot), "rows": rows, "bands": {" ".join(k): [n, px, sorted(ex, reverse=True)[:8]] for k, (n, px, ex) in bands.items()},
           "loss": {f"{s} {k}": [round(a / n, 2), n] for (s, k), (a, n) in sorted(loss.items())}}
    Path(out).write_text(json.dumps(res, indent=0, default=int))
    by = collections.defaultdict(dict)
    for (s, k), (a, n) in loss.items():
        by[k][s] = round(a / n, 1)
    print(" " * 22, " ".join(f"{s:>7s}" for s in C.PLACES))
    for k, v in sorted(by.items()):
        print(f"{k:22s}", " ".join(f"{v[s]:7.1f}" if s in v else "      -" for s in C.PLACES))


if __name__ == "__main__":
    main(sys.argv)
