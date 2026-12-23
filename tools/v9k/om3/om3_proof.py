#!/usr/bin/env python3
"""om3_proof.py: v9pic7.py's pictures against the arcade's at the same moments (step om3's proof; round 5's nf3_proof.py for round 7).

    om3_proof.py OUT.json [--every N] [--runs a,b,...] [--ticks N] [--jobs N]

The moments: every tick of a run with a snapshot (one in 20), none chosen; with --ticks every Nth tick of all. The arcade's picture is
jycom's way (the tile layers at the list's camera, every sprite cell in its order: om1's check finds it equal to MAME's snapshots), without the
text. Each of its pixels becomes the entry that the generator's maps give it: that is what the V9990's picture must hold there. A pixel that
differs is missing, out of place or of another object ("bad"); told apart are the hit flash's greens (the remap gives one of the three, not
always the arcade's), RoboCop's pieces on the HUD's top lines (N7_TMAP), what a hit flash has not reached yet in the arcade's list of that
very tick ("half a flash"), and the dot of a bullet that map 2's record has in a lighter red (DOT). A "hole" is the backdrop's black of ours
where the arcade's picture is not near black.

Then what stands in an entry that the HUD's bands hold on its line ("band"), what a sprite shows in one of the boss's entries under his band
("in his entries"), and the loss in colour: the mean CIELAB distance between the arcade's colour and ours by stretch and by object."""
import collections
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import om3com as C  # noqa: E402
import om3_sprites as S  # noqa: E402
import om3_state as ST  # noqa: E402
import v9pic7 as P  # noqa: E402
import jy3_proof as PR4  # noqa: E402

J, V = C.J, C.V
HOLE = 16                                                       # CIELAB's L from which a pixel of the arcade's is not near black
DOT = (256 + 16 * 4 + 3, 16 + 9)                                # a bullet's pen 3 of palette 4, and the entry that map 2's records give it
GREENS = (39, 40, 44)


class Arcade:
    """The arcade's pictures of a run, as palette numbers and as the entries they must become."""

    def __init__(self, m, d):
        self.m, self.run, self.d = m, m.run, d
        z = np.load(d.dir / "fit7.npz")
        self.A, self.B, self.scen, self.rows, self.bank_of = z["front"].astype(np.int64), z["back"].astype(np.int64), z["scen"].astype(np.int64), z["penmap"], z["bank_of"]
        self.boss, self.cells = z["boss"].astype(np.int64), J.cells()
        sys.path.insert(0, str(C.ROOT / "tools/v9k/m2i2"))
        import m2i2_extra as X2
        fb5 = np.load(C.C4.M2F / "fit.npz")["banks"].astype(np.int64)
        s2 = np.load(C.C4.M2F / "sprites2.npz", allow_pickle=True)
        X2.records(C.ROOT, s2["penmap"].astype(np.int64), s2["bank_of"], fb5)
        self.over = {t: {k: 16 * v[0] + v[1] for k, v in o.items()} for t, o in X2.OVERLAYS.items()}     # a solid's overlaid pens

    def entries(self, ow, typ, code, pal, t):
        r = S.pal_row(code, pal, typ)
        e = 16 * self.bank_of[r] + self.rows[r]
        if ow and ow[0] == "c":
            q = self.m.solids[t].get(int(ow[1:])) or self.m.solids.get(t - 1, {}).get(int(ow[1:]))   # (taken in this tick: drawn, then gone)
            for (p, pen), v in self.over.get(q[1] if q else None, {}).items():
                if p == pal:
                    e = e.copy()
                    e[pen] = v
        return e

    def picture(self, t, boss=None):
        """(palette numbers, the entries wanted, what each pixel is: the owner's index + 1, -1 layer A, -2 layer B, green, owners); boss: the state's."""
        cx, cy, ent = self.run.ticks[t]
        tr, here = self.run.trace[t], cx >= C.CX1
        win, bx = np.s_[cy + 36:cy + 248, cx:cx + 256], C.back_x(cx)
        bwin = np.s_[C.BWY + 36:C.BWY + 248, bx:bx + 256]
        f, b = J.world("front")[0][win], J.world("back")[0][bwin]
        pn = np.where(f >= 0, f, b)
        want = self.scen[4:216].copy() if here else np.where(f >= 0, self.A[win], self.B[bwin])
        who = np.full(pn.shape, -2) if here else np.where(f >= 0, -1, -2)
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
                w = self.entries(ow, typ, code, pal, t)[q]
                q, w = (q[:, ::-1], w[:, ::-1]) if fx else (q, w)
                q, w = (q[::-1], w[::-1]) if fy else (q, w)
                a0, a1, b0, b1 = max(0, sy), min(212, sy + 16), max(0, sx), min(256, sx + 16)
                q, w = (v[a0 - sy:a1 - sy, b0 - sx:b1 - sx].astype(np.int64) for v in (q, w))
                m, wh = q > 0, len(owners)
                if typ == 0x0A:
                    w, wh = (self.scen[4 + a0:4 + a1, b0:b1], -2) if here else (self.A[a0 + cy + 36:a1 + cy + 36, b0 + cx:b1 + cx], -1)
                elif typ == C.BOSS and boss:
                    pic, ox, oy = self.boss[8 * boss[2] + boss[3] - 1], boss[0] - 80 - cx, boss[1] - 144 - cy - 36
                    full = np.zeros((212 + 320, 256 + 320), np.int64)
                    full[oy + 160:oy + 320, ox + 160:ox + 320] = pic
                    w, wh = full[160 + a0:160 + a1, 160 + b0:160 + b1], -1
                pn[a0:a1, b0:b1][m] = 256 + 16 * pal + q[m]
                want[a0:a1, b0:b1][m] = w[m]
                who[a0:a1, b0:b1][m] = wh
                green[a0:a1, b0:b1][m] = pal == 15
        return pn, want, who, green, owners


def name_of(ow, tr):
    return "flight's cover" if ow == "cover" else PR4.name_of(ow, tr)


def moments(m, argv):
    """The ticks to look at: those with a snapshot (none chosen), or with --ticks N every Nth."""
    if "--ticks" in argv:
        ts = sorted(m.run.ticks)[::int(argv[argv.index("--ticks") + 1])]
    else:
        every = int(argv[argv.index("--every") + 1]) if "--every" in argv else 1
        ts = sorted(int(p.stem[1:]) for p in (m.run.dir / "snap").glob("t*.png"))[::every]
    return [t for t in ts if t > 0 and t in m.run.ticks and t in m.run.trace and t in m.run.own]      # (tick 0: before the first spawns)


def one(job):
    """A run's part: (totals, rows, bands, loss, the boss's entries' ticks)."""
    name, argv = job
    d = P.Data()
    ST.from_data(d)
    labs = V.lab(C.pal().astype(np.float64))
    e0, ne = d.o["N7_BENT"], d.o["N7_BENTN"]
    m = ST.Moments(name)
    arc = Arcade(m, d)
    tot, rows, bands, loss = collections.Counter(), [], {}, {}
    for t in moments(m, argv):
        st = m.state(t)
        p = d.draw(st, hud=False)
        pn, want, who, green, owners = arc.picture(t, st["boss"])
        tr, place = m.run.trace[t], d.at_place(st)
        want = np.where(p.mapped, 16 + d.tmap[want & 15], want)                      # (his pieces on the HUD's top lines: N7_TMAP)
        diff = p.ent != want
        gd = diff & green & np.isin(p.ent, GREENS)
        dot = diff & (pn == DOT[0]) & (p.ent == DOT[1])
        lit = {o for o, q in zip(st["owners"], st["objs"]) if q[3] & 1}
        half = diff & ~green & np.isin(p.ent, GREENS) & np.isin(who, [i + 1 for i, o in enumerate(owners) if o in lit])
        bad = diff & ~gd & ~dot & ~half
        n = int(bad.sum())
        tot.update({"moments": 1, "pixels": bad.size, "equal": n == 0, "another green": int(gd.sum()), "the bullets' dot": int(dot.sum()), "half a flash": int(half.sum()),
                    "his through N7_TMAP": int(p.mapped.sum()), "moments whose list has remains of an older one": m.remains(t)})
        hole = (p.ent == 0) & (labs[pn][..., 0] > HOLE)                              # (nothing of ours where the arcade has a colour)
        tot.update({"holes": int(hole.sum()), "moments with a hole": bool(hole.any())})
        ka = np.array([str(o) for o in owners] + ["back", "front"])[np.where(who > 0, who - 1, who)]
        kb = np.array([str(o) for o in st["owners"]] + ["none", "back", "front"])[np.where(p.who > 0, p.who - 1, len(st["owners"]) + np.where(p.who == -1, 2, np.where(p.who == -2, 1, 0)))]
        # a covering cell is the flight; the backdrop's black at the boss's place is the scenery's
        kb = np.where(kb == "cover", "back" if place else "front", np.where((kb == "none") & place, "back", kb))
        other = int((bad & (ka != kb)).sum())
        odd = int(((ka != kb) & ~bad & (pn != 0)).sum())                             # (the right entry from another object: seen as right, told all the same)
        tot.update({"wrong object": other, "moments with a wrong object": other > 0, "other entry": n - other, "right entry, another owner": odd})
        held = np.zeros(p.ent.shape, bool)
        for x, y, q in p.hud:
            held[y:y + 16, x:x + 16] |= q > 0
        changed = (p.banks != p.play).any(-1)                                        # line x entry
        band = changed[np.arange(P.H)[:, None], p.ent] & ~held & (p.ent > 0)
        if band.any():
            tot.update({"band": int(band.sum()), "moments with band": 1})
            for part, ys in (("top", slice(0, 60)), ("middle", slice(60, 184)), ("bottom", slice(184, 212))):
                for v, k in collections.Counter(p.who[ys][band[ys]].tolist()).items():
                    o = st["owners"][v - 1] if v > 0 else {-1: "front", -2: "back"}[v]
                    z = bands.setdefault((part, name_of(o, tr) if v > 0 and o != "cover" else o), [0, 0, []])
                    z[0] += 1
                    z[1] += k
                    z[2] = sorted(z[2] + [(k, name, t)], reverse=True)[:8]
        if place:                                                                    # nobody but the boss in his entries where they are his
            his = (p.ent >= e0) & (p.ent < e0 + ne) & (p.who != -1) & (np.arange(P.H)[:, None] >= d.e["V9_BL_LT"] + 1 + p.ent - d.lt0)
            if his.any():
                tot.update({"in the boss's entries": int(his.sum()), "moments in the boss's entries": 1})
                for v, k in collections.Counter(p.who[his].tolist()).items():
                    o = name_of(st["owners"][v - 1], tr) if v > 0 and st["owners"][v - 1] != "cover" else "back" if v < 0 else "cover"
                    z = bands.setdefault(("the boss's entries", o), [0, 0, []])
                    z[0] += 1
                    z[1] += k
                    z[2] = sorted(z[2] + [(k, name, t)], reverse=True)[:8]
        r = {"run": name, "tick": t, "bad": n, "other": other, "green": int(gd.sum()), "notes": [str(q)[:200] for q in st["notes"]]}
        if n:
            ys, xs = np.nonzero(bad)
            r["box"] = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
            r["who"] = dict(collections.Counter(name_of(owners[v - 1], tr) if v > 0 else {-1: "front", -2: "back"}[v] for v in who[bad].tolist()))
            r["ours"] = dict(collections.Counter(st["owners"][v - 1] if v > 0 else {-1: "front", -2: "back", 0: "none"}[v] for v in p.who[bad].tolist()))
        if n or r["notes"]:
            rows.append(r)
        dist = np.sqrt(((labs[np.maximum(pn, 0)] - V.lab(p.rgb.astype(np.float64))) ** 2).sum(-1))
        s = C.stretch(tr)
        flash = bool(st["boss"] and st["boss"][4])
        for v in np.unique(who):
            k = {-1: ("the boss" if not flash else "the boss, hit") if place else "front", -2: "the boss's place" if place else "back"}.get(int(v)) or name_of(owners[int(v) - 1], tr)
            q = (who == v) & (~green | (k == "the boss, hit")) & (pn >= 0)
            if q.any():
                a = loss.setdefault((s, k), [0.0, 0])
                a[0] += float(dist[q].sum())
                a[1] += int(q.sum())
    return name, dict(tot), rows, bands, loss


def main(argv):
    out = argv[1]
    runs = argv[argv.index("--runs") + 1].split(",") if "--runs" in argv else C.runs()
    jobs = int(argv[argv.index("--jobs") + 1]) if "--jobs" in argv else 4
    tot, rows, bands, loss = collections.Counter(), [], {}, collections.defaultdict(lambda: [0.0, 0])
    from multiprocessing import Pool
    with Pool(min(jobs, len(runs))) as pool:
        for name, t1, r1, b1, l1 in pool.imap_unordered(one, [(n, argv) for n in runs], chunksize=1):
            tot.update(t1)
            rows += r1
            for k, (a, b, ex) in b1.items():
                z = bands.setdefault(k, [0, 0, []])
                z[0], z[1], z[2] = z[0] + a, z[1] + b, sorted(z[2] + ex, reverse=True)[:8]
            for k, (a, b) in l1.items():
                loss[k][0] += a
                loss[k][1] += b
            print(name, t1["moments"], "moments, equal", t1["equal"], flush=True)
    print(dict(tot))
    for r in sorted(rows, key=lambda r: (-r["bad"], r["run"], r["tick"]))[:25]:
        if r["bad"] or r["notes"]:
            print(r)
    print("pixels of the play in a band's colour, or of another in the boss's entries: where, whose, moments, pixels, the most:")
    for k, (n, px, ex) in sorted(bands.items(), key=lambda q: -q[1][1]):
        print("  ", *k, n, px, ex[:3])
    res = {"totals": dict(tot), "rows": rows, "bands": {" ".join(k): [n, px, ex] for k, (n, px, ex) in bands.items()},
           "loss": {f"{s} {k}": [round(a / n, 2), n] for (s, k), (a, n) in sorted(loss.items())}}
    Path(out).write_text(json.dumps(res, indent=0, default=int))
    by = collections.defaultdict(dict)
    for (s, k), (a, n) in loss.items():
        by[k][s] = round(a / n, 1)
    print(" " * 22, " ".join(f"{s:>7s}" for s in C.STRETCH))
    for k, v in sorted(by.items()):
        print(f"{k:22s}", " ".join(f"{v[s]:7.1f}" if s in v else "      -" for s in C.STRETCH))


if __name__ == "__main__":
    main(sys.argv)
