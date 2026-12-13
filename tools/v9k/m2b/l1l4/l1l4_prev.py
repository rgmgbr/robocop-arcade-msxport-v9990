#!/usr/bin/env python3
"""Step m2b, part l1l4: the previews of designs L1 and L4 on map 2's streets (stretches A-E), into
MAIN/build/v9k/previews_map2/l1l4/ (git-ignored: MAME's pictures go nowhere else).

    V9K_MAP=2 ~/.venvs/msxports/bin/python -I tools/v9k/m2b/l1l4/l1l4_prev.py     (after the other l1l4 scripts)

Each panel is window A (the arcade's raster lines 36-247). Left: MAME's snapshot (or, at a tick with no snapshot, the
arcade's picture rebuilt from MAME's lists over the front: "MAME's lists"). Middle: L1. Right: L4 (bank 1 = 8 props'
entries + 7 for the scenery cells moved into layer A). Both rendered by l1l4_render.Scene (checked against
tools/v9990screen.py's P1 model: 0 pixels differ), with P1's depth bit by the design; the sprites from MAME's lists in
the arcade's own colours (their conversion is step m2f's); the HUD at layout A's places in its swapped colours (the
merges of bands.json where the free entries are short).
"""
import json
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import l1l4common as L  # noqa: E402
from l1l4_render import Scene, crop  # noqa: E402

A, V = L.A, L.V
import v9hud as HUD  # noqa: E402
from msxhud import char_ROM  # noqa: E402

WT, WH = A.WIN_TOP, A.WIN_H
OUTD = L.PREV


def font(n=14):
    try:
        return ImageFont.load_default(size=n)
    except TypeError:
        return ImageFont.load_default()


def label(img, text, n=14):
    """An image with a caption strip above it."""
    f = font(n)
    w = img.width
    strip = Image.new("RGB", (w, n + 8), (24, 24, 24))
    ImageDraw.Draw(strip).text((4, 3), text, fill=(235, 235, 235), font=f)
    out = Image.new("RGB", (w, img.height + strip.height))
    out.paste(strip, (0, 0))
    out.paste(img, (0, strip.height))
    return out


def row(panels, gap=6):
    h = max(p.height for p in panels)
    out = Image.new("RGB", (sum(p.width for p in panels) + gap * (len(panels) - 1), h), (0, 0, 0))
    x = 0
    for p in panels:
        out.paste(p, (x, 0))
        x += p.width + gap
    return out


def big(a, s):
    return Image.fromarray(a).resize((a.shape[1] * s, a.shape[0] * s), Image.NEAREST)


class Prev:
    def __init__(self):
        self.sc = Scene()
        self.bands = json.load(open(L.OUT / "bands.json"))
        self.rom = char_ROM(A.SET)
        sc = self.sc
        # the scenery's pixels (the front, not the car's or the props'), and their dE (CIE76 against the 5-bit colour
        # as shown) under each design: L1 = layer B (show1); L4 = its moved cells' layer-A colours over B
        self.scen = sc.world["opaque"] & ~sc.Ld["car_mask"] & ~sc.prop_m
        self.de = {}
        sh4 = np.where((sc.Aop["L4"] & ~sc.prop_m)[..., None], sc.A5["L4"], sc.B5)
        for dn, sh in (("L1", sc.B5), ("L4", sh4)):
            d = np.zeros(self.scen.shape)
            m = self.scen
            la, lb = V.lab(sc.world["rgb"][m].astype(np.float64)), V.lab(V.shown(sh[m].astype(np.float64)))
            d[m] = np.sqrt(((la - lb) ** 2).sum(-1))
            self.de[dn] = d
        self.sh = {"L1": sc.B5, "L4": sh4}
        chk = json.load(open(A.MAP2 / "check.json"))
        self.snapcam = {r: {e["tick"]: (e["fxw"], e["fyw"]) for e in chk["snapshots"][r]} for r in ("m2n", "m2q")}

    def snap_ok(self, run, t):
        """A snapshot whose camera (check.json) is the tick's (m2n 1180 is 2 px off: left out)."""
        return t > 0 and self.snapcam[run].get(t) == tuple(self.sc.R[run][t][:2])

    def hud(self, run, tick, design, stretch):
        f = A.CAPS[run] / f"v9k_text_{tick:05d}.bin"
        if not f.exists():
            return None
        words = struct.unpack(">4096H", f.read_bytes())
        dn = {"L1": "L1_k15", "L4": "L4_k8"}[design]
        b = self.bands["designs"][dn].get(stretch)
        out = []
        for rows, g in ((V.HUD_TOP_ROWS, "hud_top"), (V.HUD_BOT_ROWS, "hud_bot")):
            pic = HUD.hud_picture(self.rom, words, self.sc.pal, rows)
            m = pic >= 0
            img = np.zeros(pic.shape + (3,), np.uint8)
            merges = [(tuple(a), tuple(k)) for a, k, _ in (b[g]["merged"] if b else [])]
            for v in np.unique(pic[m]):
                c5 = tuple(int(x) for x in V.to5(self.sc.pal[int(v)]))
                for _ in range(len(merges) + 1):
                    for a, k in merges:
                        if c5 == a:
                            c5 = k
                img[pic == v] = np.round(V.shown(np.array(c5, np.float64))).astype(np.uint8)
            out.append((img, m))
        return out

    def arcade(self, run, tick):
        """MAME's snapshot's window, or the picture rebuilt from the lists (and the caption)."""
        cx, cy, s, cl, kk = self.sc.R[run][tick]
        if self.snap_ok(run, tick):
            img, _ = A.snapshot(run, tick)
            return img[WT - A.VIS0:WT - A.VIS0 + WH].copy(), "MAME snapshot"
        pic = crop(self.sc.world["rgb"], cx, cy + WT)
        for code, p, fx, fy, x, y in cl:
            c = L.pens(code, fx, fy)
            for r in range(16):
                for q in range(16):
                    rr, cc = y + r - WT, x + q
                    if c[r, q] and 0 <= rr < WH and 0 <= cc < 256:
                        pic[rr, cc] = self.sc.pal[256 + 16 * p + int(c[r, q])]
        return pic, "MAME's lists (no snapshot at this tick)" if tick >= 0 else "MAME's lists, constructed"

    def triple(self, run, tick, scale=2, box=None, with_hud=True, note=""):
        cx, cy, s, cl, kk = self.sc.R[run][tick]
        arc, cap = self.arcade(run, tick)
        pics = [arc]
        for dn in ("L1", "L4"):
            h = self.hud(run, tick, dn, s) if with_hud else None
            pics.append(self.sc.render(dn, run, tick, hud=h))
        if box is None:
            caps = [f"{cap}: {run} tick {abs(tick)}, camera ({cx}, {cy}), stretch {s}",
                    f"L1 (props in A, all behind A but list 4) {note}", "L4 (k = 8: scenery cells in A away from props)"]
        else:
            x0, y0, x1, y1 = box
            pm = crop(self.sc.prop_m, cx, cy + WT)
            key = (arc * 0.4).astype(np.uint8)
            key[pm] = (255, 0, 255)
            pics = [p[y0:y1, x0:x1] for p in pics + [key]]
            caps = [cap.split(" (")[0], "L1", "L4", "the props' pixels (magenta)"]
        return row([label(big(p, scale), c, 12 if scale < 3 else 14) for p, c in zip(pics, caps)])

    def win_de(self, run, tick, dn="L1"):
        cx, cy, s, cl, kk = self.sc.R[run][tick]
        op = crop(self.scen, cx, cy + WT)
        d = crop(self.de[dn], cx, cy + WT)
        return float(d[op].mean()) if op.any() else 0.0


def main():
    L.progress("prev: start")
    OUTD.mkdir(parents=True, exist_ok=True)
    for f in OUTD.glob("*.png"):                     # this part's own folder: the previous previews go
        f.unlink()
    P = Prev()
    sc = P.sc
    made = []
    # --- each stretch: the typical and the worst-colour snapshot (L1's mean dE of the window's scenery)
    picks = {}
    for sn in "ABCDE":
        cand = []
        for run in ("m2n", "m2q"):
            for t in range(20, max(sc.R[run]) + 1, 20):
                if t in sc.R[run] and sc.R[run][t][2] == sn and P.snap_ok(run, t):
                    cand.append((P.win_de(run, t), run, t))
        cand.sort()
        typ, worst = cand[len(cand) // 2], cand[-1]
        picks[sn] = {"typical": typ, "worst": worst, "snapshots": len(cand)}
        for kind, (d, run, t) in (("typical", typ), ("worst", worst)):
            im = P.triple(run, t, note=f"window mean dE {d:.2f}")
            fn = f"{sn}_{kind}_{run}_t{t:05d}.png"
            label(im, f"Stretch {sn}, {kind} position: L1's scenery mean dE {d:.2f} (L4 {P.win_de(run, t, 'L4'):.2f})",
                  16).save(OUTD / fn)
            made.append(fn)
    L.progress("prev: stretches done")
    # --- the props over a character: the snapshot where the characters' pixels meet each kind of prop's most
    #     (the rubble $0B, palette 13: the boots; the railings $0A, palette 14)
    ppal = sc.Ld["prop_pal"]
    for pal_, name in ((13, "rubble_boots"), (14, "railings_char")):
        best = None
        for run in ("m2n", "m2q"):
            for t in range(20, max(sc.R[run]) + 1, 20):
                if t not in sc.R[run] or sc.R[run][t][2] == "F" or not P.snap_ok(run, t):
                    continue
                cx, cy, s, cl, kk = sc.R[run][t]
                pm = crop(sc.prop_m & (ppal == pal_), cx, cy + WT)
                ch = np.zeros((WH, 256), bool)
                for (code, p, fx, fy, x, y), k in zip(cl, kk):
                    if k == "other":
                        c = L.pens(code, fx, fy) > 0
                        r0, r1 = max(0, y - WT), min(WH, y - WT + 16)
                        c0, c1 = max(0, x), min(256, x + 16)
                        if r0 < r1 and c0 < c1:
                            ch[r0:r1, c0:c1] |= c[r0 - (y - WT):r1 - (y - WT), c0 - x:c1 - x]
                ov = pm & ch
                n = int(ov.sum())
                if n and (best is None or n > best[0]):
                    ys, xs = np.where(ov)
                    best = (n, run, t, int(xs.mean()), int(ys.mean()))
        n, run, t, mx, my = best
        x0, y0 = max(0, min(256 - 96, mx - 48)), max(0, min(WH - 56, my - 32))
        fn = f"{name}_{run}_t{t:05d}.png"
        what = "the rubble ($0B) over the boots" if pal_ == 13 else "the railings ($0A) over a character"
        label(P.triple(run, t, scale=5, box=(x0, y0, x0 + 96, y0 + 56), with_hud=False),
              f"{what}: {n} character pixels under the props in the arcade, the same in L1 and L4 ({run} tick {t}, "
              f"stretch {sc.R[run][t][2]}); 5x", 16).save(OUTD / fn)
        made.append(fn)
    # --- an explosion behind the rubble (m2n B, the only list-4 order case on A-E)
    dt = json.load(open(L.OUT / "depth_ticks.json"))
    bt = sorted(int(k) for k, v in dt["m2n"].items() if v["L1"]["boom_help_vs_prop"] > 0)
    if bt:
        t = bt[len(bt) // 2]
        cx, cy, s, cl, kk = sc.R["m2n"][t]
        bx = [cx + x for (code, p, fx, fy, x, y), k in zip(cl, kk) if k == "boom"]
        by = [cy + y for (code, p, fx, fy, x, y), k in zip(cl, kk) if k == "boom"]
        mx, my = int(np.mean(bx)) - cx + 8, int(np.mean(by)) - cy - WT + 8
        x0, y0 = max(0, min(256 - 112, mx - 56)), max(0, min(WH - 72, my - 36))
        fn = f"explosion_rubble_m2n_t{t:05d}.png"
        label(P.triple("m2n", t, scale=4, box=(x0, y0, x0 + 112, y0 + 72), with_hud=False),
              f"An explosion ($0E, list 4, a lower slot) under the rubble in the arcade; L1 and L4 draw it over the rubble "
              f"(m2n ticks {bt[0]}-{bt[-1]}, stretch {s}); 4x", 16).save(OUTD / fn)
        made.append(fn)
    # --- the HELP bubble: the runs never put it on a prop; the nearest case, and the same tick with the bubble moved
    #     down onto the rubble (constructed)
    hb = None
    for run in ("m2n", "m2q"):
        for t in sorted(sc.R[run]):
            cx, cy, s, cl, kk = sc.R[run][t]
            if s == "F" or "help" not in kk:
                continue
            hc = [(cx + x, cy + y) for (code, p, fx, fy, x, y), k in zip(cl, kk) if k == "help"]
            # the gap between the bubble's cells and the props' cells (16 x 16 boxes; 0 = they meet)
            d = min(max(max(bx - (hx + 16), hx - (bx + 16), 0), max(by - (hy + 16), hy - (by + 16), 0))
                    for hx, hy in hc for bx, by in sc.boxes)
            key = (d, not P.snap_ok(run, t))
            if hb is None or key < hb[0]:
                hb = (key, run, t)
    (d, _), run, t = hb
    cx, cy, s, cl, kk = sc.R[run][t]
    hy = [y for (code, p, fx, fy, x, y), k in zip(cl, kk) if k == "help"]
    hx = [x for (code, p, fx, fy, x, y), k in zip(cl, kk) if k == "help"]
    mx, my = int(np.mean(hx)) + 8, int(np.mean(hy)) - WT + 8
    x0, y0 = max(0, min(256 - 128, mx - 64)), max(0, min(WH - 112, my - 40))
    fn = f"help_nearest_{run}_t{t:05d}.png"
    label(P.triple(run, t, scale=4, box=(x0, y0, x0 + 128, y0 + 112), with_hud=False),
          f"The HELP bubble nearest a prop in m2n and m2q ({run} tick {t}, stretch {s}): its cells' boxes "
          f"{d} px from the props' boxes; a front sprite in L1 and L4; 4x", 16).save(OUTD / fn)
    made.append(fn)
    # constructed: the bubble's cells moved down until its lowest pixels lie on the rubble's (window lines 180-187)
    low = max(y - WT + int(np.where(L.pens(code, fx, fy).any(1))[0].max())
              for (code, p, fx, fy, x, y), k in zip(cl, kk) if k == "help")
    pmw = crop(sc.prop_m, cx, cy + WT)
    rub = np.where(pmw[:, max(0, min(hx)):min(256, max(hx) + 16)].any(1))[0]
    dy = int(rub.min() + 4 - low) if len(rub) else 24
    cl2 = [(code, p, fx, fy, x, y + dy) if k == "help" else (code, p, fx, fy, x, y)
           for (code, p, fx, fy, x, y), k in zip(cl, kk)]
    sc.R[run][-t] = (cx, cy, s, cl2, kk)
    y0c = max(0, min(WH - 112, my + dy - 40))
    fn = f"help_on_rubble_constructed_{run}_t{t:05d}.png"
    label(P.triple(run, -t, scale=4, box=(x0, y0c, x0 + 128, y0c + 112), with_hud=False),
          f"Constructed (never seen in the runs): {run} tick {t} with the HELP bubble moved {dy} px down onto the rubble. "
          f"The arcade draws it by list order; L1 and L4 put it in front (PR0); 4x", 16).save(OUTD / fn)
    del sc.R[run][-t]
    made.append(fn)
    help_note = {"nearest_run": run, "nearest_tick": t, "gap_px": d, "constructed_dy": dy}
    # --- the police car (m2n tick 20: the light lit; tick 40 the other phase)
    for t in (20, 40):
        cx, cy, s, cl, kk = sc.R["m2n"][t]
        bx0, by0, bx1, by1 = sc.lj["car"]["box"]
        x0, y0 = max(0, bx0 - cx - 8), max(0, by0 - cy - WT - 8)
        fn = f"police_car_m2n_t{t:05d}.png"
        cf = sc.lj["car"]
        cc = sc.Ld["car_mask"].reshape(64, 8, 160, 8).any((1, 3))
        nmv = int((cc & sc.L4["moved_k8"]).sum())
        label(P.triple("m2n", t, scale=4, box=(x0, y0, min(256, x0 + 96), min(WH, y0 + 64)), with_hud=False),
              f"The police car $19 (m2n tick {t}). L1: in layer B, bank 0 with entries {cf['L1_in_B_swap']['entries']} "
              f"swapped on its window lines 144-187 (mean dE {cf['L1_in_B_swap']['mean_dE']}); L4: {nmv} of its "
              f"{int(cc.sum())} 8 x 8 cells in layer A (bank 1), the rest as L1; 4x", 16).save(OUTD / fn)
        made.append(fn)
    L.progress("prev: crops done")
    # --- the worst tiles (8 x 8 cells of the scenery, L1, stretches A-E), with L4's beside them
    world = sc.world
    Ld = sc.Ld
    seen5 = np.zeros(world["opaque"].shape, bool)
    for sn in "ABCDE":
        seen5 |= Ld[f"stretch_{sn}"]
    H, W = seen5.shape
    m = P.scen & seen5
    cs = (P.de["L1"] * m).reshape(H // 8, 8, W // 8, 8).sum((1, 3))
    cn = m.reshape(H // 8, 8, W // 8, 8).sum((1, 3))
    score = np.where(cn > 0, cs / np.maximum(cn, 1), 0) * np.minimum(cn, 16) / 16
    order = np.argsort(score.reshape(-1))[::-1][:32]
    tiles = []
    for o in order:
        r, c = divmod(int(o), W // 8)
        sl = (slice(8 * r, 8 * r + 8), slice(8 * c, 8 * c + 8))
        arc = world["rgb"][sl]
        l1 = np.round(V.shown(sc.B5[sl].astype(np.float64))).astype(np.uint8)
        l4 = np.round(V.shown(P.sh["L4"][sl].astype(np.float64))).astype(np.uint8)
        trip = row([big(arc, 10), big(l1, 10), big(l4, 10)], gap=2)
        d4 = float((P.de["L4"][sl] * m[sl]).sum() / max(1, m[sl].sum()))
        tiles.append(label(trip, f"({256 + 8 * c}, {256 + 8 * r}) L1 {cs[r, c] / max(1, cn[r, c]):.1f} L4 {d4:.1f}", 11))
    grid = []
    for i in range(0, len(tiles), 4):
        grid.append(row(tiles[i:i + 4], gap=10))
    gh = sum(g.height + 8 for g in grid)
    gw = max(g.width for g in grid)
    gimg = Image.new("RGB", (gw, gh), (0, 0, 0))
    yy = 0
    for g in grid:
        gimg.paste(g, (0, yy))
        yy += g.height + 8
    fn = "worst_tiles.png"
    label(gimg, "The 32 worst 8 x 8 scenery tiles under L1 (stretches A-E): each arcade | L1 | L4, 10x; world (x, y), mean dE", 16).save(OUTD / fn)
    made.append(fn)
    # --- the index: a thumbnail of each preview with its file name
    thumbs = []
    for fn in made:
        im = Image.open(OUTD / fn).convert("RGB")
        s = 420 / im.width
        im = im.resize((420, max(1, int(im.height * s))), Image.LANCZOS)
        thumbs.append(label(im, fn, 12))
    cols = 3
    rows_ = [thumbs[i:i + cols] for i in range(0, len(thumbs), cols)]
    rh = [max(t.height for t in r) for r in rows_]
    idx = Image.new("RGB", (cols * 430, sum(rh) + 10 * len(rh)), (0, 0, 0))
    yy = 0
    for r, h in zip(rows_, rh):
        for j, t in enumerate(r):
            idx.paste(t, (j * 430, yy))
        yy += h + 10
    label(idx, "Map 2 (round 2) streets, designs L1 and L4 (step m2b, part l1l4): the previews. Each: arcade | L1 | L4", 16) \
        .save(OUTD / "index.png")
    made.append("index.png")
    json.dump({"picks": picks, "help": help_note, "files": made}, open(L.OUT / "previews.json", "w"), indent=1, default=str)
    L.progress("prev: done")
    print(json.dumps(picks, default=str))
    print(made)


if __name__ == "__main__":
    main()
