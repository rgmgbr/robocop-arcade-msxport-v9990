#!/usr/bin/env python3
"""Step m2b, part "l2l3": the previews of L2 and L3 on map 2's streets (2026-12-12).

    V9K_MAP=2 python3 -I tools/v9k/m2b/l2l3/l2l3prev.py        (from the clone's root; after l2l3rom.py)

Into MAIN/build/v9k/previews_map2/l2l3 (git-ignored; MAME's pictures only there):
- stretch_<S>_<typical|worst>.png for S = A-E: MAME's snapshot (window A: its rows 28-239) beside L2t, L3 with the props
  as sprites and L3 with the props drawn into layer A. Each design's layers are rendered by tools/v9990screen.py's P1
  model from the design's VRAM image (l2l3rom.vram_image) and checked against a direct composite of the converted
  world; the sprites are MAME's list of the tick in the arcade's colours, all in front of both layers (L2 and L3 have
  no behind sprite), the props among them in their list order, except in the last panel (the props in layer A, behind
  every sprite); the HUD is the tick's text rows in the arcade's colours at layout A's places (5-bit, no merge).
  The worst position: the snapshot of the stretch whose window shows the largest mean dE under L3's bank; the typical
  one: the median.
- boots.png (the rubble over a character's boots), boom_help.png (an explosion and the HELP bubble over the rubble),
  car.png (the police car $19), worst_tiles.png, index.png, figures.txt.
"""
import json
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from l2l3com import A, V, OUT, PREV, ST, PROP_PALS, CAR_PAL, CAR_LIGHT_PAL, progress, ROOT  # noqa: E402
from l2l3rom import vram_image  # noqa: E402
import v9990screen as S  # noqa: E402
import v9hud  # noqa: E402

DESIGNS = ("L2t", "L3i", "L3ii")
LABEL = {"L2t": "L2 (scenery A+B, props sprites)", "L3i": "L3 (scenery A, props sprites)",
         "L3ii": "L3 (props drawn into A)"}


def shown_world(name):
    d = np.load(OUT / f"layers_{name}.npz")
    F = np.load(OUT / "fits.npz")
    if name.startswith("L2"):
        g = np.repeat(np.repeat(F[name + "_group"], 8, 0), 8, 1).astype(bool)
        c = np.where(g[..., None], d["bank1"][F[name + "_idxA"]], d["bank0"][F[name + "_idxB"]])
    else:
        c = d["bank1"][F[name + "_idx"]]
    return c                                            # 5-bit, (512, 1280, 3); index 0 = black


def p1_window(name, cx, cy):
    vram, regs, pal = vram_image(name, cx, cy)
    d = S.Dump(vram, regs, pal)
    pic = S.render_p1(d, S.line_palettes(d))
    return np.array(pic, np.int64)                      # (212, 256, 3) 5-bit


def to8(c5):
    return np.round(np.asarray(c5) * 255 / 31).astype(np.uint8)


def sprites(cap, tick, pal, cells, skip=()):
    """MAME's list of a tick on window A in the arcade's colours: rgb (212, 256, 3), mask, palette number."""
    rgb = np.zeros((V.WIN_H, 256, 3), np.uint8)
    pn = np.full((V.WIN_H, 256), -1, np.int64)
    for code, p, fx, fy, x, y in V.cells_of(V.read_ticks(cap)[tick][2]):
        if p in skip:
            continue
        m = V.cell_pens(cells, code, fx, fy)
        rr, cc = np.nonzero(m)
        yy, xx = y + rr - V.WIN_TOP, x + cc
        ok = (yy >= 0) & (yy < V.WIN_H) & (xx >= 0) & (xx < 256)
        rgb[yy[ok], xx[ok]] = pal[256 + 16 * p + m[rr[ok], cc[ok]].astype(np.int64)]
        pn[yy[ok], xx[ok]] = p
    return rgb, pn >= 0, pn


def hud(cap, tick, pal, rom):
    f = Path(cap) / f"v9k_text_{tick:05d}.bin"
    out = np.zeros((V.WIN_H, 256, 3), np.uint8)
    m = np.zeros((V.WIN_H, 256), bool)
    if not f.exists():
        return out, m
    words = struct.unpack(">4096H", f.read_bytes())
    for rows, y0 in ((V.HUD_TOP_ROWS, V.HUD_TOP), (V.HUD_BOT_ROWS, V.HUD_BOT)):
        pic = v9hud.hud_picture(rom, words, pal, rows)
        hm = pic >= 0
        c = np.round(V.shown(V.to5(pal[np.where(hm, pic, 0)]))).astype(np.uint8)
        out[y0:y0 + pic.shape[0]][hm] = c[hm]
        m[y0:y0 + pic.shape[0]] |= hm
    return out, m


def label(img, text):
    im = Image.fromarray(img)
    ImageDraw.Draw(im).rectangle([0, 0, 6 * len(text) + 4, 11], fill=(0, 0, 0))
    ImageDraw.Draw(im).text((2, 0), text, fill=(255, 255, 0))
    return np.asarray(im)


def side(panels, scale=2):
    h = max(p.shape[0] for p in panels)
    w = sum(p.shape[1] for p in panels) + 4 * (len(panels) - 1)
    out = np.full((h, w, 3), 48, np.uint8)
    x = 0
    for p in panels:
        out[:p.shape[0], x:x + p.shape[1]] = p
        x += p.shape[1] + 4
    return Image.fromarray(out).resize((w * scale, h * scale), Image.NEAREST)


def main():
    from robocop_frames import sprite_cells
    from msxhud import char_ROM
    PREV.mkdir(parents=True, exist_ok=True)
    progress("prev: started")
    world = A.load_world()
    x0, y0 = world["box"][:2]
    cells = sprite_cells(A.SET)
    rom = char_ROM(A.SET)
    cap = A.CAPS["m2n"]
    pal = A.palette(cap)
    shown = {d: shown_world(d) for d in DESIGNS}
    chk = json.load(open(ROOT / "build" / "v9k" / "map2" / "check.json"))["snapshots"]["m2n"]
    tk = A.ticks(cap)
    lab_w = V.lab(world["rgb"].reshape(-1, 3).astype(np.float64)).reshape(world["rgb"].shape)
    report = {"p1_check": {}, "positions": {}}

    def win(a, cx, cy):
        return A.crop({"a": a, "box": world["box"]}, "a", cx, cy + V.WIN_TOP, V.WIN_H, 256)

    def mean_de(name, cx, cy):
        op = win(world["opaque"], cx, cy)
        a = win(lab_w, cx, cy)[op]
        b = V.lab(V.shown(win(shown[name], cx, cy)[op]))
        return float(np.sqrt(((a - b) ** 2).sum(1)).mean()) if len(a) else 0.0

    def picture(name, tick, cx, cy, props_in_layer=False):
        lay = p1_window(name, cx, cy)
        direct = win(shown[name], cx, cy)
        bad = int((lay != direct).any(-1).sum())
        report["p1_check"][f"{name} t{tick}"] = bad
        img = to8(lay)
        spr, sm, _ = sprites(cap, tick, pal, cells, skip=PROP_PALS if props_in_layer else ())
        img[sm] = spr[sm]
        h, hm = hud(cap, tick, pal, rom)
        img[hm] = h[hm]
        return img

    files = []
    for s in "ABCDE":
        snaps = [r for r in chk if r["tick"] > 0 and r["tick"] in tk and tk[r["tick"]][2] == s]
        if not snaps:
            continue
        de = [(mean_de("L3i", r["fxw"], r["fyw"]), r) for r in snaps]
        de.sort(key=lambda t: t[0])
        for kind, (dv, r) in (("typical", de[len(de) // 2]), ("worst", de[-1])):
            t, cx, cy = r["tick"], r["fxw"], r["fyw"]
            snap = np.asarray(Image.open(cap / "snap" / f"t{t:05d}.png").convert("RGB"))[V.WIN_TOP - V.VIS0:]
            panels = [label(snap.copy(), f"MAME t{t} cam ({cx},{cy})")]
            for d in DESIGNS:
                pic = picture(d, t, cx, cy, props_in_layer=(d == "L3ii"))
                panels.append(label(pic, f"{LABEL[d]} dE {mean_de(d, cx, cy):.2f}"))
            fn = PREV / f"stretch_{s}_{kind}.png"
            side(panels).save(fn)
            files.append(fn.name)
            report["positions"][f"{s} {kind}"] = {"tick": t, "camera": [cx, cy],
                                                  "mean_dE": {d: round(mean_de(d, cx, cy), 2) for d in DESIGNS}}
        progress(f"prev: stretch {s}")
    # --- the rubble over a character's boots: the tick with the most prop-over-sprite pixels (m2n), a crop
    C = np.load(OUT / "cells_m2n.npz")
    snapt = {r["tick"]: r for r in chk if r["tick"] > 0}

    tabf = A.frames("m2n")[0]

    def cam_of(t):
        if t in snapt:
            return snapt[t]["fxw"], snapt[t]["fyw"]
        row = tabf[tabf[:, 1] == t][0]
        return int(row[4]), int(row[5]) - V.WIN_TOP

    def arcade(t, cx, cy):
        """MAME's snapshot (a snapshot tick) or the arcade's picture rebuilt from the front and the tick's list."""
        if t in snapt:
            return np.asarray(Image.open(cap / "snap" / f"t{t:05d}.png").convert("RGB"))[V.WIN_TOP - V.VIS0:], "MAME"
        img = win(world["rgb"], cx, cy).copy()
        spr, sm, _ = sprites(cap, t, pal, cells)
        img[sm] = spr[sm]
        return img, "arcade (rebuilt)"

    def crop_set(t, box):
        cx, cy = cam_of(t)
        snap, what = arcade(t, cx, cy)
        a, b, c, d_ = box
        out = [label(np.ascontiguousarray(snap[b:d_, a:c]), f"{what} t{t}")]
        for d in DESIGNS:
            pic = picture(d, t, cx, cy, props_in_layer=(d == "L3ii"))
            out.append(label(np.ascontiguousarray(pic[b:d_, a:c]), d))
        return out

    def box_of(t, pals):
        _, _, pn = sprites(cap, t, pal, cells)
        yy, xx = np.nonzero(np.isin(pn, pals))
        if not len(yy):
            return (0, 0, 256, V.WIN_H)
        cyy, cxx = int(np.median(yy)), int(np.median(xx))
        return (max(0, cxx - 64), max(0, cyy - 40), min(256, cxx + 64), min(V.WIN_H, cyy + 24))

    st_b = "ABCDEF".index("B")
    cand = [t for t in snapt if t < len(C["stretch"]) and C["stretch"][t] == st_b]
    tb = max(cand, key=lambda t: C["depth"][t, 0])
    side(crop_set(tb, box_of(tb, PROP_PALS)), 4).save(PREV / "boots.png")
    files.append("boots.png")
    # an explosion or the HELP bubble over the rubble: the tick with the most palette-4 pixels over a prop (m2n)
    tb2 = int(np.argmax(C["depth"][:, 1]))
    side(crop_set(tb2, box_of(tb2, (CAR_LIGHT_PAL,))), 4).save(PREV / "boom_help.png")
    files.append("boom_help.png")
    report["crops"] = {"boots_tick": int(tb), "boots_prop_over_sprite_px": int(C["depth"][tb, 0]),
                       "boom_help_tick": int(tb2), "boom_help_palette4_over_prop_px": int(C["depth"][tb2, 1])}
    # --- the police car (tick 40): MAME, as sprites in the arcade's colours (any design: sprites in front... behind
    # the characters by their order in the table), drawn into L2t's banks, and drawn into L3's layer A (L3iic's bank)
    t = 40
    r = snapt[t]
    cx, cy = r["fxw"], r["fyw"]
    snap = np.asarray(Image.open(cap / "snap" / f"t{t:05d}.png").convert("RGB"))[V.WIN_TOP - V.VIS0:]
    box = (0, 132, 104, 196)
    a, b, c, d_ = box
    panels = [label(np.ascontiguousarray(snap[b:d_, a:c]), "MAME")]
    F = np.load(OUT / "fits.npz")
    from l2l3fit import world_props
    pr = world_props(world)
    car_m, car_rgb = win(pr["car"][0], cx, cy), win(pr["car"][1], cx, cy)
    uc, ccnt = np.unique(car_rgb[car_m], axis=0, return_counts=True)
    own, _ = V.fit_bank(uc, ccnt, 10, fixed5=np.zeros((0, 3), np.int64), restarts=6)
    for name in ("own10", "L2t", "L3iic"):
        if name == "L3iic":
            base = win(shown_world("L3iic"), cx, cy).copy()
        else:
            base = win(shown["L2t"], cx, cy).copy()
            banks = own if name == "own10" else np.concatenate([F["L2t_bank0"], F["L2t_bank1"][1:]])
            base[car_m] = banks[V.nearest(car_rgb[car_m], banks)]
        img = to8(base)
        spr, sm, pn = sprites(cap, t, pal, cells, skip=(CAR_PAL,))
        img[sm] = spr[sm]
        txt = {"own10": "sprites 10", "L2t": "L2 banks", "L3iic": "L3 A"}[name]
        panels.append(label(np.ascontiguousarray(img[b:d_, a:c]), txt))
    side(panels, 4).save(PREV / "car.png")
    files.append("car.png")
    # --- the worst tiles (16 x 16 world tiles, the seen pixels' mean dE) under L2t and L3i
    tiles = []
    for d in ("L2t", "L3i"):
        de = np.sqrt(((lab_w - V.lab(V.shown(shown[d].reshape(-1, 3))).reshape(lab_w.shape)) ** 2).sum(-1))
        m = world["opaque"] & world["seen"]
        sc = []
        for ty in range(32):
            for tx in range(80):
                sl = np.s_[ty * 16:ty * 16 + 16, tx * 16:tx * 16 + 16]
                if m[sl].sum() > 32:
                    sc.append((float(de[sl][m[sl]].mean()), ty, tx))
        sc.sort(reverse=True)
        for v, ty, tx in sc[:6]:
            sl = np.s_[ty * 16:ty * 16 + 16, tx * 16:tx * 16 + 16]
            tiles.append((d, v, x0 + tx * 16, y0 + ty * 16, world["rgb"][sl], to8(shown[d][sl])))
    im = Image.new("RGB", (len(tiles) * 136, 300), (40, 40, 40))
    dr = ImageDraw.Draw(im)
    for i, (d, v, wx, wy, a8, b8) in enumerate(tiles):
        im.paste(Image.fromarray(a8).resize((128, 128), Image.NEAREST), (i * 136, 14))
        im.paste(Image.fromarray(b8).resize((128, 128), Image.NEAREST), (i * 136, 150))
        dr.text((i * 136, 0), f"{d} ({wx},{wy})", fill=(255, 255, 0))
        dr.text((i * 136, 282), f"dE {v:.1f}", fill=(255, 255, 0))
    im.save(PREV / "worst_tiles.png")
    files.append("worst_tiles.png")
    report["worst_tiles"] = [(d, round(v, 1), wx, wy) for d, v, wx, wy, _, _ in tiles]
    # --- the index: the stretches' worst positions, small
    thumbs = [Image.open(PREV / f"stretch_{s}_worst.png") for s in "ABCDE" if (PREV / f"stretch_{s}_worst.png").exists()]
    if thumbs:
        w = thumbs[0].width // 2
        h = thumbs[0].height // 2
        idx = Image.new("RGB", (w, h * len(thumbs)), (0, 0, 0))
        for i, th in enumerate(thumbs):
            idx.paste(th.resize((w, h), Image.NEAREST), (0, i * h))
        idx.save(PREV / "index.png")
        files.append("index.png")
    report["files"] = files
    with open(OUT / "prev.json", "w") as f:
        json.dump(report, f, indent=1)
    print(json.dumps(report, indent=1)[:3000])
    progress("prev: done")
    return 0


if __name__ == "__main__":
    sys.exit(main())
