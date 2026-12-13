#!/usr/bin/env python3
"""Step d2s, item 8: the previews of L5 beside L4t and MAME, into D2S_PREV (MAIN/build/v9k/previews_map2/l5/,
git-ignored: MAME's pictures go nowhere else).

    M2B_RUNS=... D2S_RUNS=... D2S_PREV=... V9K_MAP=2 ~/.venvs/msxports/bin/python -I tools/v9k/m2b/d2s/d2s_prev.py
    (after d2s_bank0, d2s_sprites, d2s_refit, d2s_arena; D2S_CFG names the L5 sprite refit, default L5_top_m1robo)

Each street picture is window A (the arcade's raster lines 36-247), three panels:
- MAME: its snapshot (or the arcade's picture rebuilt from MAME's lists where the tick has none: m2b's l1l4_prev.Prev);
- L4t + two sprite banks: m2b's L4t layers (l1l4_render.Scene on synth/l4t/L4t), the play sprites in m2b's two-bank
  colours (sprites/fits_e5.npz, T1_2b_k00_generic_map_f02), the HUD at layout A's places in L4t's swapped colours
  (synth/l4t/L4t/bands.json's merges);
- L5 + three sprite banks: L5c's layers (bank0.npz: layer B and the props in layer A, both on bank 0), the play sprites
  in the refit's colours (refit_e5.npz[D2S_CFG]), the police car and its light as sprites behind the characters in the
  car's colours (its free entries of one sprite bank, d2s_carry.py's fit), the HUD in L5's swapped colours (refit.json).
The sprites' order and depth: m2b's (the arcade's list order; a play cell behind layer A, PR1, when its box meets a prop
cell's box; list 4's explosions and HELP in front unless a later-listed prop cell meets them). Every sprite is drawn (no
16-a-line cut). MXC06's flash bit (w2 & 0x800): a flashing entry is drawn only when MAME's snapshot of that tick shows
it (its pixels match the snapshot); at a tick without a snapshot, by the tick's parity, calibrated on the snapshots.
The arena's pictures: m2b's Way B composite (arena_prev.render) under each design's banks, the sprites in each design's
colours. Also: the 32 worst scenery tiles under L5c (arcade | L4t | L5c), RoboCop's sheet at 3x (arcade | map 1's
build | L4t | L5) and index.png with every picture and a caption.
"""
import json
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d2scommon as D  # noqa: E402

A, V = D.A, D.V
import l1l4common as L  # noqa: E402

L.OUT = D.M2B / "synth" / "l4t" / "L4t"          # m2b's L4t variant (its layers_L4.npz, bands.json, links to l1l4's)
import l1l4_prev as P  # noqa: E402
from l1l4_render import crop  # noqa: E402
import arena as R  # noqa: E402
import arena_prev as AP  # noqa: E402

CFG = os.environ.get("D2S_CFG", "L5_top_m1robo")
WT, WH = A.WIN_TOP, A.WIN_H
FIT2 = "T1_2b_k00_generic_map_f02"
STREET = [("A_typical", "m2q", 80, "stretch A, a typical picture"), ("A_worst", "m2q", 140, "stretch A, its worst colours"),
          ("B_typical", "m2q", 260, "stretch B, typical"), ("B_worst", "m2n", 260, "stretch B, worst"),
          ("C_typical", "m2n", 560, "stretch C, typical"), ("C_worst", "m2n", 680, "stretch C, worst"),
          ("D_typical", "m2q", 720, "stretch D, typical"), ("D_worst", "m2q", 780, "stretch D, worst"),
          ("E_typical", "m2n", 1080, "stretch E, typical"), ("E_worst", "m2q", 880, "stretch E, worst"),
          ("rubble_boots", "m2q", 180, "the rubble in front of the boots"),
          ("railings_char", "m2q", 420, "the railings in front of a character"),
          ("police_car", "m2n", 20, "the police car (as sprites under L5)"),
          ("police_car", "m2n", 40, "the police car, its light's next phase"),
          ("explosion_rubble", "m2n", 251, "an explosion over the rubble (list 4's order)")]
ARENA = [("arena", "m2n", 1340, "the van's arena: the van flashing"), ("arena", "m2n", 1840, "the arena: a passenger out"),
         ("arena", "m2n", 1980, "the arena: later in the fight")]
ROBO = [("m2n", 688), ("m2q", 260)]
DEMAND = (0, 3, 4, 6, 7, 8, 9, 10, 11, 12, 15)   # the sprites' palettes (m2b's T1 demand)


def sh8(c5):
    return np.round(V.shown(np.asarray(c5, np.float64))).astype(np.uint8)


class Prev5:
    def __init__(self):
        self.p = P.Prev()                                  # L4t's Scene, MAME's pictures, the HUD's pictures
        sc = self.sc = self.p.sc
        self.pal = sc.pal
        self.e5 = {"L4t": np.load(D.M2B / "sprites" / "fits_e5.npz")[FIT2],
                   "L5": np.load(D.RUNS / "refit_e5.npz")[CFG]}
        b0 = np.load(D.RUNS / "bank0.npz")
        self.best = json.load(open(D.RUNS / "bank0.json"))["best"]
        if self.best == "L5c":
            sB, sA = b0["sB_c"].astype(np.int64), b0["sA_c"].astype(np.int64)
        else:                                               # L5b: one bank for the whole map
            bb = b0["bank_b"].astype(np.int64)
            sB, sA = bb[b0["idxB_b"].astype(np.int64)], bb[b0["idxA_b"].astype(np.int64)]
        self.B5 = {"L4t": sc.B5, "L5": sB}
        self.A5 = {"L4t": sc.A5["L4"], "L5": sA}
        self.Aop = {"L4t": sc.Aop["L4"], "L5": sc.prop_m}
        rj = json.load(open(D.RUNS / "refit.json"))
        self.rf = rj["refits"][CFG]
        aj = json.load(open(D.RUNS / "arena.json"))
        self.aj = aj
        # the HUD's merges: L4t's from its bands.json (A-E) and arena.json (F); L5's from refit.json and arena.json
        l4 = self.p.bands["designs"]["L4_k8"]
        hf4 = aj["hud_F"]["L4t two banks"]["observed"]
        l4["F"] = {"hud_top": {"merged": hf4["hud_top"][3]}, "hud_bot": {"merged": hf4["hud_bot"][3]}}
        l5 = {s: {"hud_top": {"merged": e["observed"]["hud_top"][3]}, "hud_bot": {"merged": e["observed"]["hud_bot"][3]}}
              for s, e in self.rf["hud"].items()}
        hf5 = aj["hud_F"]["L5 " + CFG]["observed"]
        l5["F"] = {"hud_top": {"merged": hf5["hud_top"][3]}, "hud_bot": {"merged": hf5["hud_bot"][3]}}
        self.p.bands["designs"]["L1_k15"] = l5           # Prev.hud(..., "L1", ...) reads L5's merges from here
        # the car's colours under L5: its free entries of one sprite bank refitted, the bank's others kept
        Ld = sc.Ld
        lpix = np.concatenate([im[m] for im, m in zip(Ld["light_img"], Ld["light_mask"])])
        u, w = A.colours_of(np.concatenate([Ld["car_rgb"][Ld["car_mask"]], lpix]))
        free = self.rf["car_free_on_its_lines"]["observed"]
        cb = max(free, key=lambda b: len(free[b]))
        bank = np.array(self.rf["banks5"][int(cb) - 1], np.int64)
        keep = [e for e in range(1, 16) if e not in free[cb]]
        fit = A.fit_bank(u, w, k=len(free[cb]), fixed5=bank[np.array(keep) - 1] if keep else ())
        self.car_bank, self.car_bank_no = np.asarray(fit["bank5"], np.int64), int(cb)
        self.car_fig = {k: fit[k] for k in ("mean_dE", "p95_dE", "breaks_pct")}
        self.tk = {r: V.read_ticks(A.CAPS[r]) for r in ("m2n", "m2q")}
        self.parity = None

    # --- MXC06's flash bit
    def flash_groups(self, run, tick):
        """[(entry index, [cl indices])] for the tick's flashing entries (w2 & 0x800), matched to runs.pkl's cells."""
        cl = self.sc.R[run][tick][3]
        idx = {}
        for i, c in enumerate(cl):
            idx.setdefault(tuple(int(v) for v in c), []).append(i)
        out = []
        for ei, e in enumerate(self.tk[run][tick][2]):
            if not e[1] & 0x800:
                continue
            g = []
            for c in V.cells_of([e]):
                k = tuple(int(v) for v in c)
                if idx.get(k):
                    g.append(idx[k].pop(0))
            out.append((ei, g))
        return out

    def shown_in_snapshot(self, run, tick, cells):
        img, _ = A.snapshot(run, tick)
        win = img[WT - A.VIS0:WT - A.VIS0 + WH]
        hit = tot = 0
        for code, p, fx, fy, x, y in cells:
            c = L.pens(code, fx, fy)
            for r in range(16):
                for q in range(16):
                    rr, cc = y + r - WT, x + q
                    if c[r, q] and 0 <= rr < WH and 0 <= cc < 256:
                        tot += 1
                        hit += int((win[rr, cc] == self.pal[256 + 16 * p + int(c[r, q])]).all())
        return tot > 0 and hit >= tot / 2, hit, tot

    def calibrate(self, ticks):
        votes = []
        for run, t in ticks:
            if not self.p.snap_ok(run, t):
                continue
            for ei, g in self.flash_groups(run, t):
                cl = self.sc.R[run][t][3]
                ok, hit, tot = self.shown_in_snapshot(run, t, [cl[i] for i in g])
                if tot:
                    votes.append((t % 2) if ok else 1 - (t % 2))
        self.parity = (int(round(sum(votes) / len(votes))) if votes else None, len(votes),
                       (sum(1 for v in votes if v == round(sum(votes) / len(votes))) if votes else 0))
        return self.parity

    def hidden(self, run, tick):
        """The cl indices of flashing entries MAME does not show at this tick; and a note."""
        out, notes = set(), []
        cl = self.sc.R[run][tick][3]
        for ei, g in self.flash_groups(run, tick):
            if self.p.snap_ok(run, tick):
                ok, hit, tot = self.shown_in_snapshot(run, tick, [cl[i] for i in g])
                notes.append(f"flashing entry {ei}: {'shown' if ok else 'not shown'} in MAME's snapshot ({hit}/{tot} px)")
            else:
                ok = self.parity[0] is None or tick % 2 == self.parity[0]
                notes.append(f"flashing entry {ei}: {'shown' if ok else 'not shown'} by the tick's parity")
            if not ok:
                out.update(g)
        return out, notes

    # --- the street compositor (Scene.render's table and PR1, the designs' colours)
    def cell_rgb(self, design, kind, p, c):
        m = c > 0
        rgb = np.zeros((16, 16, 3), np.uint8)
        if not m.any():
            return rgb, m
        if kind in ("car", "light"):
            cols = np.array([self.pal[256 + 16 * p + int(v)] for v in c[m]])
            rgb[m] = sh8(self.car_bank[V.nearest(cols, self.car_bank)])
        elif p in DEMAND:
            rgb[m] = sh8(self.e5[design][p, c[m]])
        else:
            rgb[m] = np.array([self.pal[256 + 16 * p + int(v)] for v in c[m]])
        return rgb, m

    def street(self, design, run, tick, hidden, hud):
        sc = self.sc
        cx, cy, s, cl, kk = sc.R[run][tick]
        wx, wy = cx, cy + WT
        lay = crop(self.B5[design], wx, wy)
        if design == "L4t":                                   # the light's phase in layer B's names (L1, L4t)
            for (code, p, fx, fy, x, y), k in zip(cl, kk):
                if k == "light":
                    l5, lm = sc.light5(code, fx, fy)
                    for r in range(16):
                        for q in range(16):
                            rr, cc = y + r - WT, x + q
                            if lm[r, q] and 0 <= rr < WH and 0 <= cc < 256:
                                lay[rr, cc] = l5[r, q]
        aop = crop(self.Aop[design], wx, wy)
        lay = np.where(aop[..., None], crop(self.A5[design], wx, wy), lay)
        out = sh8(lay)
        skip = {"prop", "car", "light"} if design == "L4t" else {"prop"}
        ids = [i for i in range(len(cl)) if kk[i] in ("boom", "help") and i not in hidden][::-1] + \
              [i for i in range(len(cl)) if kk[i] not in ("boom", "help") and kk[i] not in skip and i not in hidden][::-1]
        props = [(j, cl[j]) for j in range(len(cl)) if kk[j] == "prop"]
        first = np.full((WH, 256), -1, np.int64)
        frgb = np.zeros((WH, 256, 3), np.uint8)
        fback = np.zeros((WH, 256), bool)
        table = []
        if hud is not None:
            for part, y0 in ((hud[0], 0), (hud[1], 196)):
                if part is not None:
                    table.append((-1, y0, 0, part[1], part[0], False))
        for i in ids:
            code, p, fx, fy, x, y = cl[i]
            if kk[i] in ("boom", "help"):                     # list 4's order: behind A under a later-listed prop
                back = any(j > i and abs(px - x) < 16 and abs(py - y) < 16 for j, (_, _, _, _, px, py) in props)
            else:
                bw, bh = cx + x, cy + y
                back = any(bx < bw + 16 and bw < bx + 16 and by < bh + 16 and bh < by + 16 for bx, by in sc.boxes)
            rgb, m = self.cell_rgb(design, kk[i], p, L.pens(code, fx, fy))
            table.append((i, y - WT, x, m, rgb, back))
        for i, y0, x0, m, rgb, back in table:
            h, w = m.shape
            r0, r1, c0, c1 = max(0, y0), min(WH, y0 + h), max(0, x0), min(256, x0 + w)
            if r0 >= r1 or c0 >= c1:
                continue
            sub = m[r0 - y0:r1 - y0, c0 - x0:c1 - x0] & (first[r0:r1, c0:c1] < 0)
            first[r0:r1, c0:c1][sub] = i if i >= 0 else 10 ** 6
            frgb[r0:r1, c0:c1][sub] = rgb[r0 - y0:r1 - y0, c0 - x0:c1 - x0][sub]
            fback[r0:r1, c0:c1][sub] = back
        show = (first >= 0) & ~(fback & aop)
        out[show] = frgb[show]
        return out

    def hud(self, run, tick, design, stretch):
        return self.p.hud(run, tick, "L4" if design == "L4t" else "L1", stretch)

    # --- the arena (m2b's Way B composite, the sprites in the design's colours)
    def arena(self, design, run, tick, hidden_entries, hud):
        world = self.sc.world
        pal2 = self.pal.copy()
        for p in DEMAND:
            pal2[256 + 16 * p + 1:256 + 16 * p + 16] = sh8(self.e5[design][p, 1:16])
        bk, _ = self._arena_banks()
        if design == "L5":
            z = np.load(D.RUNS / "arena.npz")
            bk = dict(bk)
            bk["B0"], bk["B0_flash"] = z["B0_L5"], z["B0_flash_L5"]
            bk["BA"] = z["B0_L5"][:9]
        ents = self.tk[run][tick][2]
        cells, _ = R.tick_cells(ents)
        cells = [c for c in cells if c[0] not in hidden_entries]
        out, src, info = AP.render(world, ents, cells, "B", bk, pal2)
        win = out[R.ROW0:R.ROW1].copy()
        if hud is not None:
            for part, y0 in ((hud[0], 0), (hud[1], 196)):
                if part is not None:
                    img, m = part
                    h = min(m.shape[0], WH - y0)
                    win[y0:y0 + h][m[:h]] = img[:h][m[:h]]
        return win, info

    def _arena_banks(self):
        if not hasattr(self, "_abk"):
            self._abk = AP.banks(self.sc.world, self.pal)
        return self._abk


def save(img, name, made, caption):
    img.save(D.PREV / name)
    made.append((name, caption))


def main():
    D.progress("item 8 (previews): start")
    D.PREV.mkdir(parents=True, exist_ok=True)
    for f in D.PREV.glob("*.png"):
        f.unlink()
    pv = Prev5()
    par = pv.calibrate([(r, t) for _, r, t, _ in STREET + ARENA])
    made, notes = [], {}
    cap5 = f"{pv.best} + three sprite banks ({CFG})"
    for name, run, t, what in STREET:
        cx, cy, s, cl, kk = pv.sc.R[run][t]
        hid, nt = pv.hidden(run, t)
        arc, cap = pv.p.arcade(run, t)
        pics = [arc, pv.street("L4t", run, t, hid, pv.hud(run, t, "L4t", s)),
                pv.street("L5", run, t, hid, pv.hud(run, t, "L5", s))]
        caps = [f"{cap}: {run} tick {t}, stretch {s}", "L4t + two sprite banks", cap5]
        fn = f"{name}_{run}_t{t:05d}.png"
        save(P.row([P.label(P.big(p, 2), c, 13) for p, c in zip(pics, caps)]), fn, made, what)
        notes[fn] = nt
    D.progress("item 8: the street pictures done")
    for name, run, t, what in ARENA:
        ents = pv.tk[run][t][2]
        hid_e = set()
        nt = []
        for ei, g in pv.flash_groups(run, t):
            if pv.p.snap_ok(run, t):
                ok, hit, tot = pv.shown_in_snapshot(run, t, [pv.sc.R[run][t][3][i] for i in g])
            else:
                ok, hit, tot = (pv.parity[0] is None or t % 2 == pv.parity[0]), 0, 0
            nt.append(f"flashing entry {ei}: {'shown' if ok else 'not shown'} ({hit}/{tot} px)")
            if not ok:
                hid_e.add(ei)
        img, _ = A.snapshot(run, t)
        arc = img[R.ROW0:R.ROW1]
        l4, i4 = pv.arena("L4t", run, t, hid_e, pv.hud(run, t, "L4t", "F"))
        l5, i5 = pv.arena("L5", run, t, hid_e, pv.hud(run, t, "L5", "F"))
        caps = [f"MAME snapshot: {run} tick {t}, the arena (F)", "L4t + Way B + two sprite banks",
                f"L5 + Way B (rubble from bank 0) + {CFG}"]
        fn = f"{name}_{run}_t{t:05d}.png"
        save(P.row([P.label(P.big(p, 2), c, 13) for p, c in zip([arc, l4, l5], caps)]), fn, made, what)
        notes[fn] = nt + [f"depth: wrong px L4t {i4['wrong_depth_px_window']}, L5 {i5['wrong_depth_px_window']}"]
    D.progress("item 8: the arena pictures done")
    # --- the 32 worst scenery tiles under L5c, with L4t's and the arcade's
    sc = pv.sc
    world = sc.world
    seen5 = np.zeros(world["opaque"].shape, bool)
    for sn in D.SN:
        seen5 |= sc.Ld[f"stretch_{sn}"]
    H, W = seen5.shape
    m = pv.p.scen & seen5
    l5 = pv.B5["L5"]
    de5 = np.zeros(m.shape)
    de5[m] = D.de(world["rgb"][m], l5[m])
    cs = (de5 * m).reshape(H // 8, 8, W // 8, 8).sum((1, 3))
    cn = m.reshape(H // 8, 8, W // 8, 8).sum((1, 3))
    score = np.where(cn > 0, cs / np.maximum(cn, 1), 0) * np.minimum(cn, 16) / 16
    order = np.argsort(score.reshape(-1))[::-1][:32]
    tiles = []
    for o in order:
        r, c = divmod(int(o), W // 8)
        sl = (slice(8 * r, 8 * r + 8), slice(8 * c, 8 * c + 8))
        d4 = float((pv.p.de["L4"][sl] * m[sl]).sum() / max(1, m[sl].sum()))
        trip = P.row([P.big(world["rgb"][sl], 10), P.big(sh8(pv.p.sh["L4"][sl]), 10), P.big(sh8(l5[sl]), 10)], gap=2)
        tiles.append(P.label(trip, f"({256 + 8 * c}, {256 + 8 * r}) L4t {d4:.1f} {pv.best} {cs[r, c] / max(1, cn[r, c]):.1f}",
                             11))
    grid = [P.row(tiles[i:i + 4], gap=10) for i in range(0, len(tiles), 4)]
    gimg = Image.new("RGB", (max(g.width for g in grid), sum(g.height + 8 for g in grid)))
    yy = 0
    for g in grid:
        gimg.paste(g, (0, yy))
        yy += g.height + 8
    save(P.label(gimg, f"The 32 worst 8 x 8 scenery tiles under {pv.best} (stretches A-E): each arcade | L4t | "
                 f"{pv.best}, 10x; world (x, y), mean dE", 16), "worst_tiles.png", made, "the 32 worst scenery tiles under L5")
    # --- RoboCop's sheet at 3x: arcade | map 1's build | L4t (two banks) | L5 (three banks)
    S1 = np.load(D.ROOT / "build" / "v9k" / "map1" / "sprites.npz")
    m1 = np.zeros((16, 3), np.int64)
    for q in range(1, 16):
        m1[q] = S1["banks"][int(S1["bank_of"][0])][S1["penmap"][0, q]]
    rows_img = []
    for run, t in ROBO:
        cx, cy, s, cl, kk = sc.R[run][t]
        hid, _ = pv.hidden(run, t)
        rc = [i for i in range(len(cl)) if cl[i][1] == 0 and kk[i] not in ("prop", "car", "light") and i not in hid]
        xs = [cl[i][4] for i in rc]
        ys = [cl[i][5] for i in rc]
        x0, x1, y0, y1 = min(xs) - 4, max(xs) + 20, min(ys) - 4, max(ys) + 20
        panels = []
        for lab_, col in (("arcade", lambda q: pv.pal[256 + q]), ("map 1's build", lambda q: sh8(m1[q])),
                          ("L4t, two banks", lambda q: sh8(pv.e5["L4t"][0, q])), (f"L5, {CFG}", lambda q: sh8(pv.e5["L5"][0, q]))):
            img = np.full((y1 - y0, x1 - x0, 3), 96, np.uint8)
            for i in rc:                                         # list order: later cells over earlier ones
                code, p, fx, fy, x, y = cl[i]
                c = L.pens(code, fx, fy)
                for r in range(16):
                    for q in range(16):
                        if c[r, q]:
                            img[y + r - y0, x + q - x0] = col(int(c[r, q]))
            panels.append(P.label(P.big(img, 3), lab_, 13))
        rows_img.append(P.label(P.row(panels, gap=8), f"RoboCop, {run} tick {t}", 13))
    sheet = Image.new("RGB", (max(r.width for r in rows_img), sum(r.height + 10 for r in rows_img)))
    yy = 0
    for r in rows_img:
        sheet.paste(r, (0, yy))
        yy += r.height + 10
    save(sheet, "robocop_sheet.png", made, "RoboCop at 3x: arcade, map 1, L4t, L5")
    # --- index.png
    thumbs = []
    for fn, what in made:
        im = Image.open(D.PREV / fn)
        sc_ = 520 / im.width
        th = im.resize((520, max(1, int(im.height * sc_))), Image.LANCZOS)
        thumbs.append(P.label(th, f"{fn}: {what}", 12))
    cols = 3
    rows_ = [P.row(thumbs[i:i + cols], gap=10) for i in range(0, len(thumbs), cols)]
    idx = Image.new("RGB", (max(r.width for r in rows_), sum(r.height + 10 for r in rows_)))
    yy = 0
    for r in rows_:
        idx.paste(r, (0, yy))
        yy += r.height + 10
    P.label(idx, "Map 2 under L5 (both layers on palette bank 0, three sprite banks) beside L4t and MAME: step d2s", 16) \
        .save(D.PREV / "index.png")
    rep = {"cfg": CFG, "bank0_way": pv.best, "parity": par, "car_bank": pv.car_bank_no, "car_fig": pv.car_fig,
           "files": [{"file": f, "caption": c, "notes": notes.get(f, [])} for f, c in made] + [{"file": "index.png"}]}
    json.dump(rep, open(D.RUNS / "previews.json", "w"), indent=1, default=str)
    D.progress(f"item 8: {len(made) + 1} pictures in {D.PREV}")
    print(json.dumps(rep, indent=1, default=str))


if __name__ == "__main__":
    main()
