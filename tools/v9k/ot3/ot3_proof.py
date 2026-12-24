#!/usr/bin/env python3
"""ot3_proof.py: v9pic9.py's pictures against the arcade's at the same moments (step ot3's proof; round 8's oc3_proof.py for round 9).

    ot3_proof.py OUT.json [--every N] [--runs a,b,...] [--ticks N] [--jobs N] [--fault KIND]

The moments: every tick of a run with a snapshot (one in 20), none chosen; with --ticks every Nth tick of all. The arcade's picture is made of its
own layers and sprite list, every cell in its order (ot1's check finds that equal to MAME's snapshots), without the text; in the fight at this edition's
one camera, x 515, for the arcade's stands at 515 too, but for run n9n's (514: there it is the same world one pixel aside). Each of its pixels becomes the
entry that the generator's maps give it: that is what the V9990's picture must hold there. A pixel that differs is missing, out of place or of another
object ("bad"); told apart are what oc3_proof.py tells apart: the hit flash's greens by the remap ("another green"), RoboCop's pieces on the HUD's top lines
(N9_TMAP), his boots' other grey on POWER's lines, half a flash, the bullet's dot, the marker's edge. The big robot has no such allowance: its hit turns its
bank's twelve colours, and each pixel must have the plain or the hit's one as the arcade's has.

The colours: every entry's colour on its line must be the one that its wearer was drawn for ("other colour"): bank 0 by scene, bank 1's four by scene, bank 3
by its owner. Then what stands in an entry that the HUD's bands hold on its line ("band"); the HUD where the run has the text RAM, pixel by pixel; the talk's
box and its letters (N9_TROW rows lower than the arcade's); the loss in colour (CIELAB) by place and by object.

The changes of hands ("hands"): where the front goes from layer B to layer A, each half-written step against the whole; before and after the lock's change and
the one after the robot's end the same picture dot for dot; in the shaft the lifts' cages as sprites against layer A's ("cages' hands"), at every moment that has one; and at a scene's cut no entry on the screen that changes ("cut").

--fault: the check on purpose made to see one fault of each kind: FAULTS below."""
import collections
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ot3com as C  # noqa: E402
import ot3_bank0 as B0  # noqa: E402
import ot3_sprites as S  # noqa: E402
import ot3_state as ST  # noqa: E402
import v9pic9 as P  # noqa: E402
import oc3_proof as PR8  # noqa: E402
import nf3_sprites as S5  # noqa: E402

J, V, S8, ST8 = C.J, C.V, S.S8, ST.ST8
HOLE, DOT, GREENS, MARK = PR8.HOLE, PR8.DOT, PR8.GREENS, PR8.MARK
FAR = 16                                                        # CIELAB: the worst of the HUD's pens is 14.8 from the arcade's (round 8's HUD to the byte)
STRETCH = ("S0", "S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8", "S9", "W", "B", "E")
LAYERS = {-1: "beams and spike", -2: "front", -3: "$25", -4: "city", -5: "the talk's box"}        # what a pixel is, but for the sprites (their owner's number)
FAULTS = {"scroll": "the front a line lower", "city": "the city a dot aside", "cell": "a piece of RoboCop left out", "record": "a thug's next picture", "object": "the front object left out",
          "missile": "the missile's next picture", "bank": "the robot in the men's bank 3", "flash": "the robot's hit not shown", "gun": "ED-209's gun a picture on", "pod": "the pod's patterns left out",
          "depth": "everybody before layer A", "beam": "a beam's next frame", "scene": "the other scene's colours", "low": "the walk's bottom group in the fight",
          "order": "the president behind the kidnapper", "lock": "the fight's picture at camera 514", "box": "the talk without its box", "letter": "a letter of the talk is another",
          "hands": "a row of names in the wrong place while the front changes layers", "phase": "a moving cage's names of the next phase", "cage": "the cage's sprite a dot lower than the layer's",
          "grenade": "the grenades before the cages"}


class Arcade:
    """The arcade's pictures of a run, as palette numbers and as the entries they must become."""

    def __init__(self, m, d):
        self.m, self.run, self.d = m, m.run, d
        z = np.load(d.dir / "fit9.npz")
        self.F, self.hole, self.city = z["front"].astype(np.int64), z["hole"], z["city"].astype(np.int64)
        self.rows, self.bank_of = z["penmap"], z["bank_of"]
        self.robot = 48 + z["rob_pens"].astype(np.int64)
        self.cells = J.cells()
        sys.path.insert(0, str(C.ROOT / "tools/v9k/m2i2"))
        import m2i2_extra as X2
        fb5 = np.load(C.C4.M2F / "fit.npz")["banks"].astype(np.int64)
        s2 = np.load(C.C4.M2F / "sprites2.npz", allow_pickle=True)
        X2.records(C.ROOT, s2["penmap"].astype(np.int64), s2["bank_of"], fb5)
        self.over = {t: {k: 16 * v[0] + v[1] for k, v in o.items()} for t, o in X2.OVERLAYS.items()}     # a solid's overlaid pens
        to = {tuple(int(v) for v in q[:3]): q[3:].astype(np.int64) for q in z["solids"]}
        self.solid = {(i, c % len(self.cells)): to[i, x, y] for i in {k[0] for k in to}
                      for c, p, fx, fy, x, y, b in C.MK.mxc06_cells(X2._solid_ents(J.prog(), i % 16), 0, 0)}
        self.foot = S5.boots(d.pal)
        four = C.C3.Map4().banks()                              # the colours each wearer was drawn for: round 4's banks 1 to 3, bank 0 by the fit
        base = np.stack([z["banks"][0].astype(np.int64)] + [np.asarray(four[b]).astype(np.int64) for b in (1, 2, 3)]).reshape(64, 3)
        base[::16] = 0
        dome, men, plain, hit = (base.copy() for _ in range(4))
        dome[17:32], men[17:32] = z["last1"][1:], z["men1"][1:]
        men[49:], plain[49:], hit[49:] = z["men3"][1:], z["rob_bank"][1:], z["rob_hit"][1:]
        for t in (base, plain, hit):
            t[[16 + e for e in S8.FREE1]] = -1                  # nobody but the dome robots, the cages and the men wears them
        c = np.stack([base, dome, men, plain, hit])
        self.colour = np.stack([c] * len(z["banks"]))           # bank 0 by scene, the picture's camera says which
        self.colour[:, :, 1:16] = z["banks"][:, None, 1:]
        self.shown1 = V.lab(V.shown(z["men1"]).astype(float))
        w = C.J.tiles("front")
        x, y, bw, bh = 784, 288, 14, 7                          # the talk's box: talk_box $1AE02's cells $256C (step ot1)
        self.box_pn = V.REGIONS[V.TABLES["front"][2]][2] + 16 * 2 + int(w[0x56C % len(w)].max())
        assert (w[0x56C % len(w)] == w[0x56C % len(w)].max()).all()
        self.box_at = (x, y, 16 * bw, 16 * bh)
        self.text = {80 + p: 1 + int(V.nearest(C.pal()[80 + p][None], z["banks"][-1][1:])[0]) for p in (1, 2, 5)}       # the letters' entries: the nearest of the last scene's

    def entries(self, ow, typ, code, pal, t, tur=None):
        """A cell's entries by pen. tur: a turret or a dome robot on the HUD's lines."""
        q = None
        if ow and ow[0] == "c":
            q = self.m.solids[t].get(int(ow[1:])) or self.m.solids.get(t - 1, {}).get(int(ow[1:]))   # (taken in this tick: drawn, then gone)
            if q and pal != 15 and (q[1], code) in self.solid:
                return self.solid[q[1], code]
        if typ in (C.KID, C.PRES) and pal != 15:
            e = np.zeros(16, np.int64)
            for r in S.men_rows(self.cells[code], S.KID_PAL if typ == C.KID else S.PRES_PAL, self.rows, self.shown1)[::-1]:
                e = np.where(self.rows[r] > 0, 16 * self.bank_of[r] + self.rows[r], e)
            return e
        if typ in (ST8.LASER, ST8.SPIKE):
            r = S8.ROW_FIRE if typ == ST8.LASER else S8.ROW_SPIKE
        elif typ == C.MISSILE and pal != 15:
            r = S8.ROW_FIRE
        else:
            r = {0x1F: S8.ROW_TURTOP, 0x1C: S8.ROW_ROBTOP}[typ] if tur and pal not in (4, 15) else S8.pal_row(code, 7 if code in MARK and pal == 6 else pal, typ)
        e = 16 * self.bank_of[r] + self.rows[r]
        if q:
            for (p, pen), v in self.over.get(q[1], {}).items():
                if p == pal:
                    e = e.copy()
                    e[pen] = v
        return e

    def picture(self, t):
        """(palette numbers, the entries wanted, what each pixel is: the owner's index + 1 or LAYERS' number, green, owners)"""
        cx, cy, ent = self.run.ticks[t]
        if self.m.place(t) == "fight":
            cx = C.LOCK_CX
        tr, o = self.run.trace[t], self.d.o
        win, bw = np.s_[cy + 36:cy + 248, cx:cx + 256], B0.city_at(cx, cy)
        hole = self.hole[win]
        pn, want = np.where(hole, J.world("back")[0][bw], J.world("front")[0][win]), np.where(hole, self.city[bw], self.F[win])
        who, green = np.where(hole, -4, -2), np.zeros(pn.shape, bool)
        if t >= self.m.talk():
            x, y, w, h = self.box_at
            at = np.s_[max(0, y - cy - 36):y + h - cy - 36, x - cx:x + w - cx]
            pn[at], want[at], who[at] = self.box_pn, self.text[82], -5
            words = self.run.text(t)
            if words is not None:                                                   # rows 6 to 15, N9_TROW rows lower
                tx, a = J.text_rows(words)[48 - J.VIS0:128 - J.VIS0], 48 - 36 + 8 * o["N9_TROW"]
                m = tx >= 0
                pn[a:a + 80][m] = tx[m]
                want[a:a + 80][m] = [self.text[int(v)] for v in tx[m]]
        self.edge = np.zeros(pn.shape, bool)                                        # (the marker in palette 6)
        owners = []
        for ow, cs in self.m.groups(t):
            owners.append(ow)
            q0 = tr["objs"].get(int(ow[1:])) if ow and ow[0] == "o" else None
            typ = q0["type"] if q0 else None
            tur = False
            if typ == 0x1F and 1 <= q0["frame"] <= 7:                               # (the turret by the lines its piece stands on)
                (_, _, _, _, oy), = self.d.rec(self.d.number(o["N9_TURRET"] + q0["frame"] - 1))
                sy = q0["y"] + oy - cy - 36
                tur = sy < o["N9_TUR_Y0"] or sy + 15 > o["N9_TUR_Y1"]
            elif typ == 0x1C:                                                       # (the dome robot by its place)
                tur = q0["y"] - cy - 36 < o["N9_ROB_Y0"]
            for code, pal, fx, fy, x, y, blink in cs:
                sx, sy = x - cx, y - cy - 36
                if sx <= -16 or sx >= 256 or sy <= -16 or sy >= 212:
                    continue
                q = self.cells[code]
                if typ == C.BIG and pal in (1, 15):
                    w, wh = self.robot[q], -3
                else:
                    w, wh = self.entries(ow, typ, code, pal, t, tur)[q], -1 if typ in ST8.GRID else len(owners)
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


name_of, moments = PR8.name_of, PR8.moments


def hud_check(d, st, p, w, labs):
    """The HUD's two groups against the arcade's text: ({kind: pixels}, {the arcade's palette number: [dE's sum, pixels, dE's most]})."""
    tx = J.text_rows(w)
    at = np.full((P.H, P.W), -1, np.int64)
    at[:32], at[196:212] = tx[16 - J.VIS0:48 - J.VIS0], tx[232 - J.VIS0:248 - J.VIS0]
    ours = np.zeros((P.H + 16, P.W + 16), np.int64)
    for x, y, q in d.whole_hud(st)[::-1]:                                               # (with what layer A shows of it)
        t = ours[y:y + 16, x:x + 16]
        t[q > 0] = q[q > 0]
    ours = ours[:P.H, :P.W]
    under = int(((ours > 0) & (p.ent != ours)).sum())                                   # (nothing stands before the HUD)
    at[8:16, 8:32], ours[8:16, 8:32] = -1, 0                                            # (the lives)
    for k in range(4 * 32 + 14, 4 * 32 + 50):                                           # (TIME in red: the engine turns its pen, V9_TCOL, and keeps the cells)
        if k % 32 in range(14, 18) and w[k] >> 12 == 2:
            at[8 * (k // 32 - 2):8 * (k // 32 - 2) + 8, 8 * (k % 32):8 * (k % 32) + 8] = -1
    both = (at >= 0) & (ours > 0)
    rgb = V.shown(p.banks[np.arange(P.H)[:, None], ours])
    dist = np.sqrt(((labs[np.maximum(at, 0)] - V.lab(rgb.astype(np.float64))) ** 2).sum(-1))
    by = {int(k): [float(dist[both & (at == k)].sum()), int((both & (at == k)).sum()), float(dist[both & (at == k)].max())] for k in np.unique(at[both])}
    return {"HUD pixels": int((at >= 0).sum()), "HUD missing": int(((at >= 0) & (ours == 0)).sum()), "HUD too many": int(((at < 0) & (ours > 0)).sum()), "HUD covered": under,
            "HUD pixels of a far colour": int((dist[both] > FAR).sum())}, by


def spoil(kind, d, st, tr=None):
    """A state with a fault on purpose: the check must see each."""
    st = dict(st)
    if kind == "object" and st["objs"]:
        st["objs"], st["behind"], st["owners"] = st["objs"][1:], st["behind"][1:], st["owners"][1:]
    elif kind == "record":
        o = d.o
        st["objs"] = [[n + 6 if not isinstance(n, str) and o["N9_T01"] <= n < o["N9_T01"] + 180 else n, x, y, f] for n, x, y, f in st["objs"]]
    elif kind == "missile":
        a = d.o["N9_MISSILE"]
        st["objs"] = [[a + (n - a + 1) % 32 if not isinstance(n, str) and a <= n < a + 32 else n, x, y, f] for n, x, y, f in st["objs"]]
    elif kind == "flash":
        st["robots"] = [r[:7] + [0] for r in st["robots"]]
    elif kind == "gun":
        st["robots"] = [r[:5] + [(r[5] + 1) % 3] + r[6:] for r in st["robots"]]
    elif kind == "bank" and st["place"] == "fight":
        st["men"] = True
    elif kind == "depth":
        st["behind"] = [False] * len(st["behind"])
    elif kind == "beam":
        st["grid"] = [[k, x, y, f % 5 + 1] for k, x, y, f in st["grid"]]                # (a cage has one picture)
    elif kind == "grenade" and tr:
        st["behind"] = [b and not (o[0] == "o" and (tr["objs"].get(int(o[1:])) or {}).get("type") == 0x1E) for b, o in zip(st["behind"], st["owners"])]
    elif kind == "order":
        a, n = d.o["N9_KID"], len(st["objs"])
        k = sorted(range(n), key=lambda i: not isinstance(st["objs"][i][0], str) and a + 42 <= st["objs"][i][0] < a + 78)            # (the president last: behind)
        for f in ("objs", "behind", "owners"):
            st[f] = [st[f][i] for i in k]
    elif kind == "box":
        st["box"] = False
    elif kind == "letter" and st.get("talk"):
        st["talk"] = [[r, c, w if i else w & 0xF000 | (83 if w & 0xFFF == 65 else 65)] for i, (r, c, w) in enumerate(st["talk"])]
    return st


def break_data(kind, d):
    if kind == "scroll":
        d.shaft, d.row, d.pic = np.roll(d.shaft, 1, 0), [np.roll(q, 1, 0) for q in d.row], np.roll(d.pic, 1, 0)
    elif kind == "city":
        d.vram["B"] = np.roll(d.vram["B"], 1, 2)
        n = np.unique(d.shaft)
        d.vram["B"][n] = np.roll(d.vram["B"][n], -1, 2)
    elif kind == "cell":
        real = d.rec
        his = {d.number(f"{t}+{i}") for t in ("ROBO", "BODY") for i in range(2)}
        d.rec = lambda r: real(r)[1:] if r in his else real(r)
    elif kind == "pod":
        a, b = d.robot_name(0, d.o["N9_PODN"] + 1), d.robot_name(0, d.o["N9_PODN"] + 100)
        d.vram["A"][a:b] = 0
    elif kind == "scene":
        real2, n = d.scene, len(d.scenes)
        d.scene = lambda cam: (real2(cam) + 1) % n
    elif kind == "low":
        real3 = d.low_index
        d.low_index = lambda st: 0 if real3(st) == 1 else real3(st)
    elif kind == "lock":
        d.o["N9_BXFIGHT"] -= 1
    elif kind == "phase":
        d.cage = np.concatenate([d.cage[:1], np.roll(d.cage[1:], 1, 0)])            # (0, at rest, stays)
    elif kind == "cage":
        real5, no = d.rec, d.number(d.o["N9_CAGE"])
        d.rec = lambda r: [(*p[:4], p[4] + 1) for p in real5(r)] if r == no else real5(r)
    elif kind == "hands":
        real4 = d.table_front

        def wrong(state):
            n = real4(state)
            if state.get("hands"):
                n[36 + state["hands"]] = n[36]
            return n
        d.table_front = wrong


def hands(d, st, p, tot):
    """The changes of hands that could come at this moment: each must show the picture p shows."""
    cx, cy = st["cam"]
    tries = []
    if st["place"] == "row" and cx < 324:                       # the front from B to A, row by row: he may walk meanwhile
        tries += [dict(st, hands=k, city=False) for k in (0, 1, 9, 20, 27)]
    if st["place"] == "row" and 256 < cx < 324:                 # layer B: the shaft's ring or the city already
        tries += [dict(st, city=True), dict(st, city=False)]
    if st["place"] == "fight" and not st["robots"]:             # before he comes in and after his end: as on the row, and as after it
        tries += [dict(st, place="row", men=True), dict(st, place="end", men=True)]
    for q in tries:                                             # (the camera of the row's walk never comes to x 513: its last three dots here would be x 768's)
        n = int((d.draw(q, hud=False).ent != p.ent)[:, :253 if st["place"] == "fight" and q["place"] == "row" else 256].sum())
        tot.update({"hands": 1, "hands that show another picture": n > 0, "hands' pixels": n})
    if st.get("sprites"):                                       # the lifts' cages: names or sprites
        n = int((d.draw(dict(st, **st["sprites"]), hud=False).ent != p.ent).sum())
        tot.update({"cages' hands": 1, "cages' hands that show another picture": n > 0, "cages' hands' pixels": n})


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
    cuts = [(None, B0.CUTS[0])] + [(x, None) for x in B0.CUT]

    def note(key, k, t):
        z = bands.setdefault(key, [0, 0, []])
        z[0] += 1
        z[1] += k
        z[2] = sorted(z[2] + [(k, name, t)], reverse=True)[:8]
    for t in moments(m, argv):
        st = m.state(t)
        st0 = spoil(fault, d, st, m.run.trace[t]) if fault else st
        p = d.draw(st0, hud=False)
        st = p.state
        pn, want, who, green, owners = arc.picture(t)
        tr, place = m.run.trace[t], st["place"]
        foot = np.zeros(p.ent.shape, bool)
        r_at = [q for q, o in zip(st["objs"], st["owners"]) if o == "r"]
        if r_at:
            y0 = max(0, r_at[0][2] + S5.BOOTS_OY - st["cam"][1] - 36)
            foot[y0:] = (np.isin(who, [i + 1 for i, o in enumerate(owners) if o == "r"]) & (want >> 4 == 2) & (p.ent == 32 + arc.foot[want & 15]))[y0:]
        want = np.where(p.mapped, 16 + d.tmap[want & 15], want)                      # (his pieces on the HUD's top lines: N9_TMAP)
        diff = p.ent != want
        foot &= diff
        gd = diff & green & (who > 0) & np.isin(p.ent, GREENS)
        dot = diff & (pn == DOT[0]) & (p.ent == DOT[1])
        lit = {o for o, q in zip(st["owners"], st["objs"]) if q[3] & 1}
        half = diff & ~green & np.isin(p.ent, GREENS) & np.isin(who, [i + 1 for i, o in enumerate(owners) if o in lit])
        bad = diff & ~gd & ~dot & ~half & ~foot
        n = int(bad.sum())
        rob = who == -3
        tot.update({"moments": 1, "pixels": bad.size, "equal": n == 0, "another green": int(gd.sum()), "the bullets' dot": int(dot.sum()), "half a flash": int(half.sum()),
                    "his boots' other grey": int(foot.sum()), "his through N9_TMAP": int(p.mapped.sum()),
                    "the marker's edge": int(arc.edge.sum()), "moments with the marker's edge": bool(arc.edge.any()), "moments whose list has remains of an older one": m.remains(t),
                    f"moments: {place}": 1, "robot's pixels": int(rob.sum()), "robot's green pixels": int((rob & green).sum()), "moments with the talk's box": bool(st.get("box")),
                    "moments with its letters": bool(st.get("talk")), "letters' pixels": int(np.isin(pn, (81, 85)).sum()) if st.get("talk") else 0})
        hole = (p.ent == 0) & (labs[pn][..., 0] > HOLE)                              # (nothing of ours where the arcade has a colour)
        tot.update({"holes": int(hole.sum()), "moments with a hole": bool(hole.any())})
        same = {"l": "lift"}
        a_is = {"shaft": "A", "fight": "robot"}.get(place, "back")                   # what a pixel of layer A is there
        ka = np.array([same.get(str(o), str(o)) for o in owners] + ["back", "back", "robot", "back", "A"])[np.where(who > 0, who - 1, who)]              # (-5, -4, -3, -2, -1)
        kb = np.array([str(o) for o in st["owners"]] + ["none", "back", a_is])[np.where(p.who > 0, p.who - 1, len(st["owners"]) + np.where(p.who == -1, 2, np.where(p.who == -2, 1, 0)))]
        kb = np.where((kb == "none") & (ka == "back"), "back", kb)                   # (the backdrop's black is the scenery's)
        for _, x, y, _ in (q for q in st["grid"] if q[0] == "cage"):                 # (no other thing of layer A's stands in a cage's box)
            sx, sy = x - 15 - st["cam"][0], y - 79 - st["cam"][1] - 36
            at = np.s_[max(0, sy):max(0, sy + 80), max(0, sx):max(0, sx + 32)]
            kb[at] = np.where(p.who[at] == -1, "lift", kb[at])
        other = int((bad & (ka != kb)).sum())
        odd = int(((ka != kb) & ~bad & (pn != 0)).sum())                             # (the right entry from another object: seen as right, told all the same)
        tot.update({"wrong object": other, "moments with a wrong object": other > 0, "other entry": n - other, "right entry, another owner": odd})
        held = np.zeros(p.ent.shape, bool)
        for x, y, q in p.hud:
            held[y:y + 16, x:x + 16] |= q > 0
        who_is = lambda v: name_of(st["owners"][v - 1], tr) if v > 0 else {-1: "layer A", -2: "layer B"}.get(v, "?")              # noqa: E731
        changed = (p.banks != p.play).any(-1)                                        # line x entry
        band = changed[np.arange(P.H)[:, None], p.ent] & ~held & (p.ent > 0)
        if band.any():
            tot.update({"band": int(band.sum()), "moments with band": 1})
            for part, ys in (("top", slice(0, 60)), ("middle", slice(60, 184)), ("bottom", slice(184, 212))):
                for v, k in collections.Counter(p.who[ys][band[ys]].tolist()).items():
                    note((part, who_is(v)), k, t)
        four = np.isin(p.ent, [16 + e for e in S8.FREE1])
        for v, k in collections.Counter(p.who[four].tolist()).items():
            note((f"the four by scene, scene {d.scene(st['cam'])}", who_is(v)), k, t)
        # the colours: each pixel's, as its wearer was drawn for
        cls = np.zeros(p.ent.shape, np.int64)
        for v in np.unique(p.who):
            q = tr["objs"].get(int(st["owners"][v - 1][1:])) if v > 0 and st["owners"][v - 1][0] == "o" else None
            cls[p.who == v] = {0x1C: 1, C.KID: 2, C.PRES: 2}.get(q["type"], 0) if q else 0
        cls[kb == "lift"] = 1                                                         # (their 14: drawn for the robots' grey)
        if place == "fight":
            cls[p.who == -1] = 3
            cls[rob & green & (p.who == -1)] = 4
        s = B0.scene_of(*st["cam"])
        shown, meant = p.play[np.arange(P.H)[:, None], p.ent], arc.colour[s][cls, p.ent]
        off = (shown != meant).any(-1)
        tot.update({"other colour": int(off.sum()), "moments with another colour": bool(off.any())})
        if off.any():
            for v, k in collections.Counter(p.who[off].tolist()).items():
                note(("other colour", who_is(v)), k, t)
        # at a scene's cut: no entry of bank 0 on the screen may change
        cx, cy = st["cam"]
        for i, (x, y) in enumerate(cuts):
            step = 6 if x == B0.CUT[-1] else 4                                       # (the camera's longest step there: a fall's 4 lines, 2 px of his walk, 6 after the fight)
            if (-step <= cy - y < step if x is None else -step <= cx - x < step and cy == C.ROW_CY):             # the last pictures before the cut and the first after it
                e = np.unique(p.ent[p.ent < 16])
                ch = [int(v) for v in e if (d.scenes[i][2][v] != d.scenes[i + 1][2][v]).any()]
                tot.update({"cut": 1, "cuts with an entry on the screen that changes": bool(ch)})
                if ch:
                    note((f"at cut {i + 1}", str(ch)), int(np.isin(p.ent, ch).sum()), t)
        if not fault or fault in ("hands", "cage"):
            hands(d, st, p, tot)
        w = m.run.text(t)
        if w is not None:
            u, by = hud_check(d, st, d.draw(st0), w, labs)
            tot.update(u)
            tot["HUD moments"] += 1
            for k, (a, b, c) in by.items():
                z = pens.setdefault(("the fight" if d.fight(st) else "the walk", k), [0.0, 0, 0.0])
                z[0], z[1], z[2] = z[0] + a, z[1] + b, max(z[2], c)
        r = {"run": name, "tick": t, "bad": n, "other": other, "green": int(gd.sum()), "notes": [str(q)[:200] for q in st["notes"]]}
        if n:
            ys, xs = np.nonzero(bad)
            r["box"] = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
            r["who"] = dict(collections.Counter(name_of(owners[v - 1], tr) if v > 0 else LAYERS[v] for v in who[bad].tolist()))
            r["ours"] = dict(collections.Counter(st["owners"][v - 1] if v > 0 else {-1: "layer A", -2: "layer B", 0: "none"}[v] for v in p.who[bad].tolist()))
        if n or r["notes"]:
            rows.append(r)
        dist = np.sqrt(((labs[np.maximum(pn, 0)] - V.lab(p.rgb.astype(np.float64))) ** 2).sum(-1))
        s = C.stretch(tr)
        for v in np.unique(who):
            for hit in (False, True):
                if hit and v != -3:
                    continue                                                          # (the others' hit is the remap's: the greens told above)
                q = (who == v) & (green == hit) & (pn >= 0)
                if q.any():
                    k = LAYERS[int(v)] + (", hit" if hit else "") if v < 0 else name_of(owners[int(v) - 1], tr)
                    a = loss.setdefault((s, k), [0.0, 0, 0.0])
                    a[0] += float(dist[q].sum())
                    a[1] += int(q.sum())
                    a[2] = max(a[2], float(dist[q].max()))
    return name, dict(tot), rows, bands, loss, pens


WRONG = ("other colour", "band", "HUD missing", "HUD too many", "HUD covered", "HUD pixels of a far colour", "hands that show another picture", "cages' hands that show another picture", "cuts with an entry on the screen that changes", "holes")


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
            if "--quiet" not in argv:
                print(name, t1["moments"], "moments, equal", t1["equal"], flush=True)
    wrong = tot["moments"] - tot["equal"] + sum(tot[k] for k in WRONG) + sum(bool(r["notes"]) for r in rows)
    if "--quiet" in argv:
        print("moments", tot["moments"], "equal", tot["equal"], "bad pixels", tot["wrong object"] + tot["other entry"], {k: tot[k] for k in WRONG if tot[k]})
        return wrong
    print(dict(tot))
    for r in sorted(rows, key=lambda r: (-r["bad"], r["run"], r["tick"]))[:25]:
        if r["bad"] or r["notes"]:
            print(r)
    print("pixels of the play in a band's colour, in the four entries by scene, in another colour: where, whose, moments, pixels, the most:")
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
    return wrong


if __name__ == "__main__":
    sys.exit(int(main(sys.argv) > 0))
