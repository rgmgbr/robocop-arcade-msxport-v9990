#!/usr/bin/env python3
"""jy3_proof.py: v9pic4.py's pictures against the arcade's at the same moments (step jy3's proof).

    jy3_proof.py OUT.json [--every N] [--runs a,b,...] [--ticks N [--stretch S]]

The moments: every tick of a run with a snapshot (one in 20: jy1's captures), none chosen; with --ticks every Nth tick of all. The arcade's picture is jycom's, proved
equal to MAME's snapshots (jyproof.py): the layers at the list's camera, every sprite cell in its order; no text (the HUD has its own
check). Each pixel's palette number becomes the entry the generator's maps give it (bank, pen): that is what the V9990's picture must
hold there. A pixel that differs is missing, out of place or of another object. The hit flash's greens are told apart: the copy's
remap gives one of the three greens, not always the arcade's.

The HUD's bands change entries while the picture is drawn: a pixel of the play that the HUD does not hide and that stands in an entry
which holds the HUD's (or the car's) colour on its line is counted apart ("band"), with whose it is.

Then the loss in colour: the mean CIELAB distance between the arcade's colour and ours by stretch and by object."""
import collections
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jy3com as C  # noqa: E402
import jy3_sprites as S  # noqa: E402
import jy3_state as ST  # noqa: E402
import v9pic4 as P  # noqa: E402

J, V = C.J, C.V
NAMES = {"r": "RoboCop", "lift": "lift", "cover": "gantry"}


class Arcade:
    """The arcade's pictures of a run, as palette numbers and as the entries they must become."""

    def __init__(self, m, d):
        self.m, self.run, self.d = m, m.run, d
        z = np.load(C.G4 / "fit4.npz")
        self.front, self.back = z["front"], z["back"]
        self.penmap, self.bank_of = z["penmap"], z["bank_of"]
        self.cells = J.cells()
        self.car = {tuple(int(v) for v in k): img.astype(np.int64) for k, img in zip(z["car_keys"], z["car_cells"])}
        sys.path.insert(0, str(C.ROOT / "tools/v9k/m2i2"))
        import m2i2_extra as X2
        fb5 = np.load(C.M2F / "fit.npz")["banks"].astype(np.int64)
        s2 = np.load(C.M2F / "sprites2.npz", allow_pickle=True)
        X2.records(C.ROOT, s2["penmap"].astype(np.int64), s2["bank_of"], fb5)
        self.over = {t: {k: 16 * v[0] + v[1] for k, v in o.items()} for t, o in X2.OVERLAYS.items()}     # a solid's overlaid pens

    def entries(self, ow, code, pal, t):
        """A cell's entries by pen, or its picture where it is not by pen."""
        row = S.pal_row(code, pal)
        e = 16 * self.bank_of[row] + self.penmap[row]
        if ow and ow[0] == "c":
            q = self.m.solids[t].get(int(ow[1:]))
            for (p, pen), v in self.over.get(q[1] if q else None, {}).items():
                if p == pal:
                    e = e.copy()
                    e[pen] = v
        return e

    def picture(self, t):
        """(palette numbers, the entries wanted, what each pixel is: the owner's index + 1, -1 front, -2 back)"""
        cx, cy, ent = self.run.ticks[t]
        wy = np.arange(cy + 36, cy + 36 + 212)
        wx = np.arange(cx, cx + 256)
        bx, by = 192 + (cx >> 2), 384 + (cy >> 2) + 36
        fw, bw = J.world("front")[0], J.world("back")[0]
        f = fw[np.ix_(wy, wx)]
        b = bw[np.ix_(np.arange(by, by + 212), np.arange(bx, bx + 256))]
        pn = np.where(f >= 0, f, b)
        fi, bi = self.front[np.ix_(wy, wx)], self.back[np.ix_(np.arange(by, by + 212), np.arange(bx, bx + 256))]
        want = np.where(f >= 0, fi, bi).astype(np.int64)
        who = np.where(f >= 0, -1, -2)
        green = np.zeros(pn.shape, bool)
        owners = []
        for ow, cs in self.m.groups(t):
            owners.append(ow)
            for code, pal, fx, fy, x, y, blink in cs:
                sx, sy = x - cx, y - cy - 36
                if sx <= -16 or sx >= 256 or sy <= -16 or sy >= 212:
                    continue
                q = self.cells[code]
                car = self.car.get((code, pal)) if pal == 5 or ow and ow[0] == "o" and self.run.trace[t]["objs"].get(int(ow[1:]), {}).get("type") == 0x19 else None
                w = self.entries(ow, code, pal, t)[q] if car is None else car
                q, w = (q[:, ::-1], w[:, ::-1]) if fx else (q, w)
                q, w = (q[::-1], w[::-1]) if fy else (q, w)
                a0, a1, b0, b1 = max(0, sy), min(212, sy + 16), max(0, sx), min(256, sx + 16)
                q, w = (v[a0 - sy:a1 - sy, b0 - sx:b1 - sx].astype(np.int64) for v in (q, w))
                m = q > 0
                pn[a0:a1, b0:b1][m] = 256 + 16 * pal + q[m]
                want[a0:a1, b0:b1][m] = w[m]
                who[a0:a1, b0:b1][m] = len(owners)
                green[a0:a1, b0:b1][m] = pal == 15
        return pn, want, who, green, owners


def name_of(ow, tr):
    if ow in NAMES:
        return NAMES[ow]
    if ow == "l":
        return "lift"
    if ow and ow[0] == "o":
        q = tr["objs"].get(int(ow[1:]))
        return J.TYPES.get(q["type"], f"${q['type']:02X}") if q else "?"
    return {"c": "solids", "h": "his shots", "p": "bullets"}.get(ow[0] if ow else "?", "?")


def main(argv):
    out = argv[1]
    every = int(argv[argv.index("--every") + 1]) if "--every" in argv else 1
    runs = argv[argv.index("--runs") + 1].split(",") if "--runs" in argv else C.RUNS
    d = P.Data()
    import jy3_hud as HD
    rows, loss = [], collections.defaultdict(lambda: [0.0, 0])
    tot, bands = collections.Counter(), collections.defaultdict(lambda: [0, 0, []])
    for name in runs:
        m = ST.Moments(name)
        arc = Arcade(m, d)
        labs = V.lab(m.run.pal.astype(np.float64))
        ts = sorted(int(p.stem[1:]) for p in (m.run.dir / "snap").glob("t*.png"))[::every]
        if "--ticks" in argv:
            ts = sorted(m.run.ticks)[::int(argv[argv.index("--ticks") + 1])]
            if "--stretch" in argv:
                ts = [t for t in ts if HD.stretch(m.run.ticks[t][0]) == argv[argv.index("--stretch") + 1]]
        for t in ts:
            if t not in m.run.ticks or t not in m.run.trace or t not in m.run.own:
                continue
            st = m.state(t)
            p = d.draw(st, hud=False)
            st = p.state                                                                  # (in the arena: what the layers leave)
            pn, want, who, green, owners = arc.picture(t)
            want = np.where(p.mapped, 16 + d.tmap[want & 15], want)                      # (his head in the top HUD band: M4_TMAP)
            diff = p.ent != want
            tot["his through M4_TMAP"] += int(p.mapped.sum())
            gd = diff & green & np.isin(p.ent, (39, 40, 44))
            bad = diff & ~gd
            n = int(bad.sum())
            tot["moments"] += 1
            tot["pixels"] += bad.size
            tot["equal"] += n == 0
            tot["green"] += int(gd.sum())
            # of those: the same object there with another entry (its own record's pens), or another object, a hole, a pixel too many
            ka = np.array(["l" if o == "l" else str(o) for o in owners] + ["back", "front"])[np.where(who > 0, who - 1, who)]
            ow = [{"lift": "l", "cover": "front"}.get(o, str(o)) for o in st["owners"]]
            kb = np.array(ow + ["none", "back", "front"])[np.where(p.who > 0, p.who - 1, len(ow) + np.where(p.who == -1, 2, np.where(p.who == -2, 1, 0)))]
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
                r["ours"] = dict(collections.Counter(st["owners"][v - 1] if v > 0 else {-1: "front", -2: "back", 0: "none"}[v]
                                                     for v in p.who[bad].tolist()))
            rows.append(r)
            dist = np.sqrt(((labs[pn] - V.lab(p.rgb.astype(np.float64))) ** 2).sum(-1))
            s = HD.stretch(st["cam"][0])
            for v in np.unique(who):
                k = {-1: "scenery", -2: "scenery"}.get(int(v)) or name_of(owners[int(v) - 1], tr)
                q = who == v
                q &= ~green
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
    res = {"totals": dict(tot), "rows": rows, "bands": {" ".join(k): [n, px, sorted(ex, reverse=True)[:8]] for k, (n, px, ex) in bands.items()}, "loss": {f"{s} {k}": [round(a / n, 2), n] for (s, k), (a, n) in sorted(loss.items())}}
    Path(out).write_text(json.dumps(res, indent=0))
    by = collections.defaultdict(dict)
    for (s, k), (a, n) in loss.items():
        by[k][s] = round(a / n, 1)
    for k, v in sorted(by.items()):
        print(f"{k:22s}", " ".join(f"{s} {v[s]:5.1f}" if s in v else f"{s}     -" for s in HD.STRETCHES))


if __name__ == "__main__":
    main(sys.argv)
