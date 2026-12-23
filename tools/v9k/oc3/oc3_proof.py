#!/usr/bin/env python3
"""oc3_proof.py: v9pic8.py's pictures against the arcade's at the same moments (step oc3's proof; rounds 5's and 7's for round 8).

    oc3_proof.py OUT.json [--every N] [--runs a,b,...] [--ticks N] [--jobs N] [--fault KIND]

The moments: every tick of a run with a snapshot (one in 20), none chosen; with --ticks every Nth tick of all. The arcade's picture is
jycom's way (the tile layer at the list's camera, every sprite cell in its order: oc1's check finds it equal to MAME's snapshots), without the
text. Each of its pixels becomes the entry that the generator's maps give it: that is what the V9990's picture must hold there. A pixel that
differs is missing, out of place or of another object ("bad"); told apart are the hit flash's greens (the remap gives one of the three, not
always the arcade's), RoboCop's pieces on the HUD's top lines (N8_TMAP), his boots' other grey on POWER's lines, what a hit flash has not reached
yet in the arcade's list of that very tick ("half a flash"), the dot of a bullet that map 2's record has in a lighter red (DOT), and the ITEM marker
at the picture's right edge, where the arcade's x word borrows from the palette's bits and shows it in palette 6 in place of 7 ("the marker's
edge"). The big robots' own hit has no such allowance: every pixel of theirs must be its own green. A "hole" is the backdrop's black of ours
where the arcade's picture is not near black.

The colours: every entry's colour on its line must be the one that its wearer was drawn for ("other colour": bank 1's four by scene, bank 3's by the
fight, and the HUD's bands but for the pixels told as "band"). Then what stands in an entry that the HUD's bands hold on its line ("band"); what a
sprite shows in bank 3 while that is the robots' ("in the robots' colours"), or in one of bank 1's four entries that change by scene ("the four by
scene": whose, in which scene). The HUD: where the run has the text RAM, each of its pixels in the rows of the two groups against the arcade's text
(missing, too many, the distance of the colour by the arcade's pen; but for the lives, which stand where the arcade has 1UP). And the loss in
colour: the mean CIELAB distance between the arcade's colour and ours by floor and by object.

--fault: the check on purpose made to see one fault of each kind: FAULTS below."""
import collections
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import oc3com as C  # noqa: E402
import oc3_sprites as S  # noqa: E402
import oc3_state as ST  # noqa: E402
import v9pic8 as P  # noqa: E402
import jy3_proof as PR4  # noqa: E402
import nf3_sprites as S5  # noqa: E402

J, V = C.J, C.V
HOLE = 16                                                       # CIELAB's L from which a pixel of the arcade's is not near black
DOT = (256 + 16 * 4 + 3, 16 + 9)                                # a bullet's pen 3 of palette 4, and the entry that map 2's records give it
GREENS = (39, 40, 44)
MARK = (0x165, 0x166)                                           # the ITEM marker's cells: palette 7
STRETCH = ("1F", "2F", "3F", "4F", "5F", "6F", "7F", "P", "R", "G")
LAYERS = {-1: "layer A", -2: "scenery", -3: "$2A", -4: "ED-209"}         # what a pixel is, but for the sprites (their owner's number)
FAULTS = {"scroll": "the scenery a line lower", "cell": "a piece of RoboCop left out", "record": "a thug's next picture", "object": "the front object left out",
          "bank": "the robots drawn with the walk's bank 3", "flash": "a robot's hit not shown", "both": "the other robot turns green too", "gun": "ED-209's gun a picture on",
          "depth": "everybody before layer A", "beam": "a beam's next frame", "scene": "the other scene's four colours", "low": "the walk's bottom group in the fight"}


class Arcade:
    """The arcade's pictures of a run, as palette numbers and as the entries they must become."""

    def __init__(self, m, d):
        self.m, self.run, self.d = m, m.run, d
        z = np.load(d.dir / "fit8.npz")
        self.B, self.rows, self.bank_of = z["scen"].astype(np.int64), z["penmap"], z["bank_of"]
        self.duo, self.duo_green = 48 + z["duo_pens"].astype(np.int64), 48 + z["duo_green"].astype(np.int64)[z["duo_pens"]]
        self.cells = J.cells()
        sys.path.insert(0, str(C.ROOT / "tools/v9k/m2i2"))
        import m2i2_extra as X2
        fb5 = np.load(C.C4.M2F / "fit.npz")["banks"].astype(np.int64)
        s2 = np.load(C.C4.M2F / "sprites2.npz", allow_pickle=True)
        X2.records(C.ROOT, s2["penmap"].astype(np.int64), s2["bank_of"], fb5)
        self.over = {t: {k: 16 * v[0] + v[1] for k, v in o.items()} for t, o in X2.OVERLAYS.items()}     # a solid's overlaid pens
        to = {tuple(int(v) for v in q[:3]): q[3:].astype(np.int64) for q in z["solids"]}
        self.solid = {(i, c % len(self.cells)): to[i, x, y] for i in {k[0] for k in to}                                      # (i + 16: the fight's)
                      for c, p, fx, fy, x, y, b in C.MK.mxc06_cells(X2._solid_ents(J.prog(), i % 16), 0, 0)}
        self.foot = S5.boots(d.pal)
        four = C.C3.Map4().banks()                              # the colours each wearer was drawn for: round 4's banks 1 to 3, bank 0 by the fit
        base = np.stack([z["banks"][0].astype(np.int64)] + [np.asarray(four[b]).astype(np.int64) for b in (1, 2, 3)]).reshape(64, 3)
        base[::16] = 0
        rob, first, late = base.copy(), base.copy(), base.copy()
        rob[48:] = z["duo_bank"]
        late[17:32] = z["last1"][1:]
        base[[16 + e for e in S.FREE1]] = -1                    # nobody but the sniper (first), the dome robots and 6F's solids in the fight (late) wears
        c = np.stack([base, first, late, rob])                  # bank 1's four
        self.colour = np.stack([c] * len(z["banks"]))           # bank 0 by scene, the picture's camera says which
        self.colour[1:, :, 1:16] = z["banks"][1:, None, 1:]
        self.cuts = d.js["scenes"]["cuts"]

    def entries(self, ow, typ, code, pal, t, tur=None, fight=False):
        """A cell's entries by pen. tur: a turret or a dome robot on the HUD's lines; fight: the robots' layer is on (the solids of 6F have their other records)."""
        if ow and ow[0] == "c":
            q = self.m.solids[t].get(int(ow[1:])) or self.m.solids.get(t - 1, {}).get(int(ow[1:]))   # (taken in this tick: drawn, then gone)
            if q and pal != 15:
                e = self.solid.get((q[1] + 16, code)) if fight else None
                e = self.solid.get((q[1], code)) if e is None else e
                if e is not None:
                    return e
        if typ == ST.LASER or typ == ST.SPIKE:
            r = S.ROW_FIRE if typ == ST.LASER else S.ROW_SPIKE
        else:
            r = {0x1F: S.ROW_TURTOP, 0x1C: S.ROW_ROBTOP}[typ] if tur and pal not in (4, 15) else S.pal_row(code, 7 if code in MARK and pal == 6 else pal, typ)
        e = 16 * self.bank_of[r] + self.rows[r]
        if ow and ow[0] == "c":
            for (p, pen), v in self.over.get(q[1] if q else None, {}).items():
                if p == pal:
                    e = e.copy()
                    e[pen] = v
        return e

    def picture(self, t):
        """(palette numbers, the entries wanted, what each pixel is: the owner's index + 1 or LAYERS' number, green, owners, his boots' lines)"""
        cx, cy, ent = self.run.ticks[t]
        tr, o = self.run.trace[t], self.d.o
        fight = self.m.fight(t) and cy < o["N8_FIGHT_CY"]
        win = np.s_[cy + 36:cy + 248, cx:cx + 256]
        pn, want = J.world("front")[0][win].copy(), self.B[win].copy()
        who, green = np.full(pn.shape, -2), np.zeros(pn.shape, bool)
        self.edge = np.zeros(pn.shape, bool)                                        # (the marker in palette 6)
        owners = []
        for ow, cs in self.m.groups(t):
            owners.append(ow)
            q0 = tr["objs"].get(int(ow[1:])) if ow and ow[0] == "o" else None
            typ = q0["type"] if q0 else None
            tur = False
            if typ == 0x1F and 1 <= q0["frame"] <= 7:                               # (the turret by the lines its piece stands on)
                (_, _, _, _, oy), = self.d.rec(self.d.number(o["N8_TURRET"] + q0["frame"] - 1))
                sy = q0["y"] + oy - cy - 36
                tur = sy < o["N8_TUR_Y0"] or sy + 15 > o["N8_TUR_Y1"]
            elif typ == 0x1C:                                                       # (the dome robot by its place)
                tur = q0["y"] - cy - 36 < o["N8_ROB_Y0"]
            for code, pal, fx, fy, x, y, blink in cs:
                sx, sy = x - cx, y - cy - 36
                if sx <= -16 or sx >= 256 or sy <= -16 or sy >= 212:
                    continue
                q = self.cells[code]
                if typ in C.BOSSES and pal in (1, 15):
                    w, wh = (self.duo if pal == 1 else self.duo_green)[q], -3 if typ == C.OLIVE else -4
                else:
                    w, wh = self.entries(ow, typ, code, pal, t, tur, fight)[q], -1 if typ in ST.GRID else len(owners)
                q, w = (q[:, ::-1], w[:, ::-1]) if fx else (q, w)
                q, w = (q[::-1], w[::-1]) if fy else (q, w)
                a0, a1, b0, b1 = max(0, sy), min(212, sy + 16), max(0, sx), min(256, sx + 16)
                q, w = (v[a0 - sy:a1 - sy, b0 - sx:b1 - sx].astype(np.int64) for v in (q, w))
                m = q > 0
                pn[a0:a1, b0:b1][m] = 256 + 16 * pal + q[m]
                want[a0:a1, b0:b1][m] = w[m]
                who[a0:a1, b0:b1][m] = wh
                green[a0:a1, b0:b1][m] = pal == 15
                self.edge[a0:a1, b0:b1][m] = code in MARK and pal == 6
        return pn, want, who, green, owners


def name_of(ow, tr):
    return {"r": "RoboCop", "lift": "the cages", "l": "the cages"}.get(ow) or PR4.name_of(ow, tr)


def moments(m, argv):
    """The ticks to look at: those with a snapshot (none chosen), or with --ticks N every Nth."""
    if "--ticks" in argv:
        ts = sorted(m.run.ticks)[::int(argv[argv.index("--ticks") + 1])]
    else:
        every = int(argv[argv.index("--every") + 1]) if "--every" in argv else 1
        ts = sorted(int(p.stem[1:]) for p in (m.run.dir / "snap").glob("t*.png"))[::every]
    return [t for t in ts if t > 0 and t in m.run.ticks and t in m.run.trace and t in m.run.own]      # (tick 0: before the first spawns)


def wearer(v, typ):
    """Whose colours a pixel has (Arcade.colour's row). typ: an object's type, "solid" for one drawn in the fight."""
    return 3 if v < -2 else {0x0F: 1, 0x1C: 2, "solid": 2}.get(typ, 0)


def hud_check(d, st, p, w, labs):
    """The HUD's two groups against the arcade's text: ({kind: pixels}, {the arcade's palette number: [dE's sum, pixels, dE's most]})."""
    tx = J.text_rows(w)
    at = np.full((P.H, P.W), -1, np.int64)
    at[:32], at[196:212] = tx[16 - J.VIS0:48 - J.VIS0], tx[232 - J.VIS0:248 - J.VIS0]
    ours = np.zeros((P.H + 16, P.W + 16), np.int64)
    for x, y, q in p.hud[::-1]:
        t = ours[y:y + 16, x:x + 16]
        t[q > 0] = q[q > 0]
    ours = ours[:P.H, :P.W]
    at[8:16, 8:32], ours[8:16, 8:32] = -1, 0                                            # (the lives)
    for k in range(4 * 32 + 14, 4 * 32 + 50):                                           # (TIME in red: the engine turns its pen, V9_TCOL, and keeps the cells)
        if k % 32 in range(14, 18) and w[k] >> 12 == 2:
            at[8 * (k // 32 - 2):8 * (k // 32 - 2) + 8, 8 * (k % 32):8 * (k % 32) + 8] = -1
    both = (at >= 0) & (ours > 0)
    rgb = V.shown(p.banks[np.arange(P.H)[:, None], ours])
    dist = np.sqrt(((labs[np.maximum(at, 0)] - V.lab(rgb.astype(np.float64))) ** 2).sum(-1))
    by = {int(k): [float(dist[both & (at == k)].sum()), int((both & (at == k)).sum()), float(dist[both & (at == k)].max())] for k in np.unique(at[both])}
    return {"HUD pixels": int((at >= 0).sum()), "HUD missing": int(((at >= 0) & (ours == 0)).sum()), "HUD too many": int(((at < 0) & (ours > 0)).sum())}, by


def spoil(kind, d, st):
    """A state with a fault on purpose (or the drawing's part turned wrong): the check must see each."""
    st = dict(st)
    if kind == "object" and st["objs"]:
        st["objs"], st["behind"], st["owners"] = st["objs"][1:], st["behind"][1:], st["owners"][1:]
    elif kind == "record":
        ok = lambda n: n + 6 < len(d.ent) and d.ent[n + 6] != 0xFFFF                                                  # noqa: E731
        st["objs"] = [[n + 6 if not isinstance(n, str) and ow[0] == "o" and n < d.o["N8_ROBO3"] and ok(n) else n, x, y, f] for (n, x, y, f), ow in zip(st["objs"], st["owners"])]
    elif kind == "flash":
        st["robots"] = [r[:7] + [0] for r in st["robots"]]
    elif kind == "both":
        st["robots"] = [r[:7] + [int(any(q[7] for q in st["robots"]))] for r in st["robots"]]
    elif kind == "gun":
        st["robots"] = [r[:5] + [(r[5] + 1) % 3 if r[5] >= 0 else -1] + r[6:] for r in st["robots"]]
    elif kind == "depth":
        st["behind"] = [False] * len(st["behind"])
    elif kind == "beam":
        st["grid"] = [[k, x, y, f % 5 + 1] for k, x, y, f in st["grid"]]
    return st


def break_data(kind, d):
    if kind == "scroll":
        d.names = np.roll(d.names, 1, 0)
    elif kind == "cell":
        real = d.rec
        his = {d.number(f"{t}+{i}") for t in ("ROBO", "BODY") for i in range(2) if True}
        d.rec = lambda r: real(r)[1:] if r in his else real(r)
    elif kind == "bank":
        real = d.swram
        d.swram = lambda n, fight=False: real(n, False)
    elif kind == "scene":
        real2 = d.scene
        d.scene = lambda cam: int(not real2(cam))
    elif kind == "low":
        real3 = d.low_index
        d.low_index = lambda st: 0 if real3(st) == 1 else real3(st)


def one(job):
    """A run's part: (totals, rows, bands, loss, the HUD's pens)."""
    name, argv = job
    d = P.Data()
    ST.from_data(d)
    fault = argv[argv.index("--fault") + 1] if "--fault" in argv else None
    if fault:
        assert fault in FAULTS, fault
        break_data(fault, d)
    labs = V.lab(C.pal().astype(np.float64))
    m = ST.Moments(name)
    arc = Arcade(m, d)
    tot, rows, bands, loss, pens = collections.Counter(), [], {}, {}, {}

    def note(key, k, t):
        z = bands.setdefault(key, [0, 0, []])
        z[0] += 1
        z[1] += k
        z[2] = sorted(z[2] + [(k, name, t)], reverse=True)[:8]
    for t in moments(m, argv):
        st = m.state(t)
        p = d.draw(spoil(fault, d, st) if fault else st, hud=False)
        st = p.state
        pn, want, who, green, owners = arc.picture(t)
        tr, fight = m.run.trace[t], d.fight(st)
        foot = np.zeros(p.ent.shape, bool)
        r_at = [q for q, o in zip(st["objs"], st["owners"]) if o == "r"]
        if r_at:
            y0 = max(0, r_at[0][2] + S5.BOOTS_OY - st["cam"][1] - 36)
            foot[y0:] = (np.isin(who, [i + 1 for i, o in enumerate(owners) if o == "r"]) & (want >> 4 == 2) & (p.ent == 32 + arc.foot[want & 15]))[y0:]
        want = np.where(p.mapped, 16 + d.tmap[want & 15], want)                      # (his pieces on the HUD's top lines: N8_TMAP)
        diff = p.ent != want
        foot &= diff
        gd = diff & green & (who > 0) & np.isin(p.ent, GREENS)
        dot = diff & (pn == DOT[0]) & (p.ent == DOT[1])
        lit = {o for o, q in zip(st["owners"], st["objs"]) if q[3] & 1}
        half = diff & ~green & np.isin(p.ent, GREENS) & np.isin(who, [i + 1 for i, o in enumerate(owners) if o in lit])
        bad = diff & ~gd & ~dot & ~half & ~foot
        n = int(bad.sum())
        tot.update({"moments": 1, "pixels": bad.size, "equal": n == 0, "another green": int(gd.sum()), "the bullets' dot": int(dot.sum()), "half a flash": int(half.sum()),
                    "his boots' other grey": int(foot.sum()), "his through N8_TMAP": int(p.mapped.sum()),
                    "the marker's edge": int(arc.edge.sum()), "moments with the marker's edge": bool(arc.edge.any()), "moments whose list has remains of an older one": m.remains(t),
                    "moments of the robots' layer": fight, "robots' pixels": int((who < -2).sum()), "robots' green pixels": int(((who < -2) & green).sum())})
        hole = (p.ent == 0) & (labs[pn][..., 0] > HOLE)                              # (nothing of ours where the arcade has a colour)
        tot.update({"holes": int(hole.sum()), "moments with a hole": bool(hole.any())})
        same = {"l": "lift"}
        ka = np.array([same.get(str(o), str(o)) for o in owners] + ["A", "A", "back", "A"])[np.where(who > 0, who - 1, who)]              # (-1, -3, -4: layer A)
        kb = np.array([str(o) for o in st["owners"]] + ["none", "back", "A"])[np.where(p.who > 0, p.who - 1, len(st["owners"]) + np.where(p.who == -1, 2, np.where(p.who == -2, 1, 0)))]
        kb = np.where((kb == "none") & (ka == "back"), "back", kb)                   # (the backdrop's black is the scenery's)
        other = int((bad & (ka != kb)).sum())
        odd = int(((ka != kb) & ~bad & (pn != 0)).sum())                             # (the right entry from another object: seen as right, told all the same)
        tot.update({"wrong object": other, "moments with a wrong object": other > 0, "other entry": n - other, "right entry, another owner": odd})
        held = np.zeros(p.ent.shape, bool)
        for x, y, q in p.hud:
            held[y:y + 16, x:x + 16] |= q > 0
        who_is = lambda v: name_of(st["owners"][v - 1], tr) if v > 0 else {-1: "layer A", -2: "scenery"}.get(v, "?")              # noqa: E731
        changed = (p.banks != p.play).any(-1)                                        # line x entry
        band = changed[np.arange(P.H)[:, None], p.ent] & ~held & (p.ent > 0)
        if band.any():
            tot.update({"band": int(band.sum()), "moments with band": 1})
            for part, ys in (("top", slice(0, 60)), ("middle", slice(60, 184)), ("bottom", slice(184, 212))):
                for v, k in collections.Counter(p.who[ys][band[ys]].tolist()).items():
                    note((part, who_is(v)), k, t)
        if fight:
            his = (p.ent > 48) & (p.who != -1)
            if his.any():
                tot.update({"in the robots' colours": int(his.sum()), "moments in the robots' colours": 1})
                for v, k in collections.Counter(p.who[his].tolist()).items():
                    note(("the robots' colours", who_is(v)), k, t)
        four = np.isin(p.ent, [16 + e for e in S.FREE1])
        for v, k in collections.Counter(p.who[four].tolist()).items():
            note((f"the four by scene, scene {d.scene(st['cam'])}", who_is(v)), k, t)
        # the colours: each pixel's, as its wearer was drawn for
        typs = [None] * len(st["owners"])
        for i, o in enumerate(st["owners"]):
            q = tr["objs"].get(int(o[1:])) if o[0] == "o" else None
            typs[i] = q["type"] if q else "solid" if o[0] == "c" and fight else None
        cls = np.zeros(p.ent.shape, np.int64)
        for v in np.unique(p.who):
            cls[p.who == v] = wearer(-3 if v == -1 and fight else int(v), typs[v - 1] if v > 0 else None)
        shown, meant = p.play[np.arange(P.H)[:, None], p.ent], arc.colour[sum(tr["cy"] < c for c in arc.cuts)][cls, p.ent]
        off = (shown != meant).any(-1)
        tot.update({"other colour": int(off.sum()), "moments with another colour": bool(off.any())})
        if off.any():
            for v, k in collections.Counter(p.who[off].tolist()).items():
                note(("other colour", who_is(v)), k, t)
        w = m.run.text(t)
        if w is not None:
            u, by = hud_check(d, st, d.draw(spoil(fault, d, st) if fault else st), w, labs)
            tot.update(u)
            tot["HUD moments"] += 1
            for k, (a, b, c) in by.items():
                z = pens.setdefault(("the fight" if fight else "the walk", k), [0.0, 0, 0.0])
                z[0], z[1], z[2] = z[0] + a, z[1] + b, max(z[2], c)
        r = {"run": name, "tick": t, "bad": n, "other": other, "green": int(gd.sum()), "notes": [str(q)[:200] for q in st["notes"]]}
        if n:
            ys, xs = np.nonzero(bad)
            r["box"] = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
            r["who"] = dict(collections.Counter(name_of(owners[v - 1], tr) if v > 0 else LAYERS[v] for v in who[bad].tolist()))
            r["ours"] = dict(collections.Counter(st["owners"][v - 1] if v > 0 else {-1: "layer A", -2: "scenery", 0: "none"}[v] for v in p.who[bad].tolist()))
        if n or r["notes"]:
            rows.append(r)
        dist = np.sqrt(((labs[np.maximum(pn, 0)] - V.lab(p.rgb.astype(np.float64))) ** 2).sum(-1))
        s = C.stretch(tr)
        for v in np.unique(who):
            for hit in (False, True):
                if hit and v > -3:
                    continue                                                          # (the others' hit is the remap's: the greens told above)
                q = (who == v) & (green == hit) & (pn >= 0)
                if q.any():
                    k = LAYERS[int(v)] + (", hit" if hit else "") if v < 0 else name_of(owners[int(v) - 1], tr)
                    if v == -1:
                        k = "beams" if 1024 < st["cam"][1] + 300 and any(g[0] == "laser" for g in st["grid"]) and not any(g[0] == "spike" for g in st["grid"]) else "spikes and beams"
                    a = loss.setdefault((s, k), [0.0, 0, 0.0])
                    a[0] += float(dist[q].sum())
                    a[1] += int(q.sum())
                    a[2] = max(a[2], float(dist[q].max()))
    return name, dict(tot), rows, bands, loss, pens


def main(argv):
    out = argv[1]
    runs = argv[argv.index("--runs") + 1].split(",") if "--runs" in argv else C.runs(C.EVERY)
    jobs = int(argv[argv.index("--jobs") + 1]) if "--jobs" in argv else 3
    tot, rows, bands, loss, pens = collections.Counter(), [], {}, collections.defaultdict(lambda: [0.0, 0, 0.0]), collections.defaultdict(lambda: [0.0, 0, 0.0])
    from multiprocessing import Pool
    with Pool(min(jobs, len(runs))) as pool:
        for name, t1, r1, b1, l1, h1 in pool.imap_unordered(one, [(n, argv) for n in runs], chunksize=1):
            tot.update(t1)
            rows += r1
            for k, (a, b, ex) in b1.items():
                z = bands.setdefault(k, [0, 0, []])
                z[0], z[1], z[2] = z[0] + a, z[1] + b, sorted(z[2] + ex, reverse=True)[:8]
            for one_, all_ in ((l1, loss), (h1, pens)):
                for k, (a, b, w) in one_.items():
                    all_[k][0] += a
                    all_[k][1] += b
                    all_[k][2] = max(all_[k][2], w)
            print(name, t1["moments"], "moments, equal", t1["equal"], flush=True)
    print(dict(tot))
    for r in sorted(rows, key=lambda r: (-r["bad"], r["run"], r["tick"]))[:25]:
        if r["bad"] or r["notes"]:
            print(r)
    print("pixels of the play in a band's colour, in the robots' bank, in the four entries by scene: where, whose, moments, pixels, the most:")
    for k, (n, px, ex) in sorted(bands.items(), key=lambda q: (q[0][0][:3] == "the", -q[1][1])):
        print("  ", *k, n, px, ex[:3])
    res = {"totals": dict(tot), "rows": rows, "bands": {" / ".join(k): [n, px, ex] for k, (n, px, ex) in bands.items()},
           "loss": {f"{s} {k}": [round(a / n, 2), n, round(w, 1)] for (s, k), (a, n, w) in sorted(loss.items())},
           "HUD": {f"{s}, palette {k // 16} pen {k % 16}": [round(a / n, 2), n, round(w, 1)] for (s, k), (a, n, w) in sorted(pens.items())}}
    print("the HUD's pens over 4 dE:", {k: v for k, v in res["HUD"].items() if v[2] > 4})
    Path(out).write_text(json.dumps(res, indent=0, default=int))
    by = collections.defaultdict(dict)
    for (s, k), (a, n, w) in loss.items():
        by[k][s] = round(a / n, 1)
    print(" " * 22, " ".join(f"{s:>5s}" for s in STRETCH))
    for k, v in sorted(by.items()):
        print(f"{k:22s}", " ".join(f"{v[s]:5.1f}" if s in v else "    -" for s in STRETCH))
    return tot["moments"] - tot["equal"] + tot["in the robots' colours"] + tot["band"] + tot["other colour"] + tot["HUD missing"] + tot["HUD too many"]


if __name__ == "__main__":
    sys.exit(int(main(sys.argv) > 0))
