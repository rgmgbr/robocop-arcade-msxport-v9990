#!/usr/bin/env python3
"""Step m2b, part "sprites" (2026-12-12): previews of map 2's sprite colours (the demand for step m2f).

    V9K_MAP=2 ~/.venvs/msxports/bin/python -I tools/v9k/m2b/sprites/m2bspr_prev.py OUT PREVDIR   (after m2bspr_fit.py)

- PREVDIR/NN_<who>.png, one a character: the arcade's colours, then two sprite banks (T1's case, no spare entry:
  config T1_2b_k00_generic_map, and with every palette's weight floored at 2 % of the fit's: ..._f02), then three
  (L3's: T1_3b_k00_generic_map, ..._f02), each over the arcade's scenery at the tick's camera (MAME's front, the back
  black), window A's lines only; under them each pen: the arcade's colour and each fit's with its dE (a red bar under a
  colour past K3b's guards).
- PREVDIR/palettes.png: every sprite palette's pens shown on window A the same way, with the bank each fit put it in.
- PREVDIR/index.png: the previews in one image, with the figures.
Arcade data: the pictures are MAME's and the set's; they go only into the git-ignored previews.
"""
import json
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

os.environ.setdefault("V9K_MAP", "2")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path[:0] = [str(ROOT / "tools" / "v9k" / "m2b" / "base"), str(ROOT / "tools" / "v9k"), str(ROOT / "tools"), str(HERE)]
import m2bapi as A  # noqa: E402
import v9conv as V  # noqa: E402
from m2bspr_census import RUNS, WIN0, WIN1, draw_tick, read_trace  # noqa: E402
from m2bspr_fit import PAL_NAMES  # noqa: E402
from robocop_frames import sprite_cells  # noqa: E402

FITS = [("arcade", None), ("2 banks", "T1_2b_k00_generic_map"), ("2 banks, floor 2 %", "T1_2b_k00_generic_map_f02"),
        ("3 banks", "T1_3b_k00_generic_map"), ("3 banks, floor 2 %", "T1_3b_k00_generic_map_f02")]
SCALE = 3
# the characters (RoboCop, the enemies, the hostages, the van's window gunman and riders): their own palettes, or the
# shared ones on a character's type (the census's attribution by place); not the solids, pickups, shots or explosions
CHAR_PALS = {0, 3, 9, 11}
CHAR_TYPES = {0x01, 0x02, 0x03, 0x04, 0x05, 0x09, 0x0C, 0x1D, 0x2B, 0x100}
NOT_CHAR_PALS = {4, 6, 7, 13, 14}
BG = (40, 40, 40)


def font(size=13):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


F, FS = font(13), font(11)


def shown8(c5):
    return tuple(int(v) for v in np.round(V.shown(np.asarray(c5))))


def de76(a8, b8):
    return float(V.de76(np.array([a8], np.float64), np.array([b8], np.float64))[0])


def picture(world, tick_data, cells, van, spal, e5, classes):
    cx, cy, ents, objs = tick_data
    bp, bpen, bcls, btyp = draw_tick(cells, ents, objs, cx, cy, -1, van)
    img = A.mame_picture(world, cx, cy).copy()
    vis = bp >= 0
    arc = spal[np.clip(bp, 0, 15) * 16 + bpen]
    if e5 is None:
        img[vis] = arc[vis]
    else:
        fit = np.round(V.shown(e5[np.clip(bp, 0, 15), bpen])).astype(np.uint8)
        dem = vis & np.isin(bcls, classes)
        img[vis & ~dem] = arc[vis & ~dem]
        img[dem] = fit[dem]
    return img, bp, btyp


def char_preview(world, cells, van, spal, e5s, ch, tick_data, out_png):
    """One character: three pictures (the arcade, two banks, three banks) and its pens."""
    pics = []
    for label, tag in FITS:
        img, bp, btyp = picture(world, tick_data, cells, van, spal, e5s.get(tag), (0,))
        pics.append(img)
    mask = (bp == ch["palette"]) & ((btyp == ch["type_id"]) | (ch["palette"] in PAL_NAMES))
    mask[:WIN0] = False
    mask[WIN1:] = False
    if not mask.any():
        return None
    # the densest 72 x 88 box of the character's pixels (one figure, not every bullet on the screen)
    cs = np.pad(mask.astype(np.int64).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    bh, bw = 88, 72
    sums = cs[bh:, bw:] - cs[:-bh, bw:] - cs[bh:, :-bw] + cs[:-bh, :-bw]
    by, bx = np.unravel_index(int(np.argmax(sums)), sums.shape)
    sub = np.zeros_like(mask)
    sub[by:by + bh, bx:bx + bw] = mask[by:by + bh, bx:bx + bw]
    ys, xs = np.nonzero(sub)
    y0, y1 = max(WIN0, ys.min() - 8), min(WIN1, ys.max() + 9)
    x0, x1 = max(0, xs.min() - 8), min(256, xs.max() + 9)
    if y1 - y0 < 48:
        y0, y1 = max(WIN0, (y0 + y1) // 2 - 24), min(WIN1, (y0 + y1) // 2 + 24)
    if x1 - x0 < 48:
        x0, x1 = max(0, (x0 + x1) // 2 - 24), min(256, (x0 + x1) // 2 + 24)
    crops = [Image.fromarray(p[y0:y1, x0:x1]).resize(((x1 - x0) * SCALE, (y1 - y0) * SCALE), Image.NEAREST) for p in pics]
    w, h = crops[0].size
    pens = ch["pens"]
    sw = 18
    strip_h = len(FITS) * sw + 30
    W = max(len(FITS) * (w + 10) + 10, len(pens) * (sw + 26) + 20, 760)
    H = 40 + h + 22 + strip_h
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.text((10, 4), f"{ch['who']} (palette {ch['palette']}) - MAME run {ch['run']} tick {ch['tick']}, stretch "
                    f"{ch['stretch']}, camera ({ch['camera'][0]}, {ch['camera'][1]})", fill=(255, 255, 255), font=F)
    d.text((10, 21), ch["figline"], fill=(220, 220, 160), font=FS)
    for i, (c, (label, _)) in enumerate(zip(crops, FITS)):
        x = 10 + i * (w + 10)
        im.paste(c, (x, 40))
        d.text((x, 40 + h + 4), label, fill=(255, 255, 255), font=FS)
    y = 40 + h + 22
    for j, pen in enumerate(pens):
        x = 10 + j * (sw + 26)
        a8 = tuple(int(v) for v in spal[ch["palette"] * 16 + pen])
        d.text((x, y), f"{pen}", fill=(200, 200, 200), font=FS)
        for r, (label, tag) in enumerate(FITS):
            yy = y + 14 + r * sw
            if tag is None:
                c8 = a8
            else:
                c8 = shown8(e5s[tag][ch["palette"], pen])
            d.rectangle([x, yy, x + sw - 2, yy + sw - 2], fill=c8)
            if tag is not None:
                dv = de76(a8, c8)
                past = ch["past"].get(tag, set())
                d.text((x + sw, yy + 3), f"{dv:.0f}", fill=(255, 90, 90) if pen in past else (190, 190, 190), font=FS)
                if pen in past:
                    d.rectangle([x, yy + sw - 4, x + sw - 2, yy + sw - 2], fill=(255, 0, 0))
    im.save(out_png)
    return im


def palettes_preview(spal, fits, e5s, pens_by_pal, out_png):
    """Every palette's pens: the arcade, two banks, three banks (with each fit's bank for the palette)."""
    sw = 16
    rows = sorted(pens_by_pal)
    W, H = 16 * (sw + 4) + 260, 30 + len(rows) * (len(FITS) * sw + 14)
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.text((10, 6), "map 2's sprite palettes on window A (T1's demand), rows: " + " / ".join(l for l, _ in FITS) +
           "; red = past K3b's guards", fill=(255, 255, 255), font=FS)
    y = 30
    for p in rows:
        lab_ = PAL_NAMES.get(p, {4: "explosions, shots, bullets, HELP, smoke", 8: "the taker $03, +$13 8 thugs",
                                 10: "the thugs $01 $2B $02, gunman, riders", 12: "$1D, the bars, $01 v2/v3",
                                 15: "the hit flash"}.get(p, ""))
        banks = " ".join(f"{fits[t]['assign'].get(str(p), '-')}" for _, t in FITS[1:])
        d.text((10, y + 2), f"palette {p}", fill=(255, 255, 255), font=FS)
        d.text((10, y + 16), lab_[:34], fill=(190, 190, 190), font=FS)
        d.text((10, y + 30), "banks " + banks, fill=(160, 160, 200), font=FS)
        for j, pen in enumerate(pens_by_pal[p]):
            x = 250 + j * (sw + 4)
            a8 = tuple(int(v) for v in spal[p * 16 + pen])
            for r, (label, tag) in enumerate(FITS):
                yy = y + r * sw
                c8 = a8 if tag is None else shown8(e5s[tag][p, pen])
                d.rectangle([x, yy, x + sw - 2, yy + sw - 2], fill=c8)
                if tag is not None and pen in fits[tag]["past"].get(p, set()):
                    d.rectangle([x, yy + sw - 5, x + sw - 2, yy + sw - 2], fill=(255, 0, 0))
        y += len(FITS) * sw + 14
    im.save(out_png)
    return im


def main(argv):
    out, prev = Path(argv[1]), Path(argv[2])
    prev.mkdir(parents=True, exist_ok=True)
    cen = np.load(out / "census.npz")
    R, T, spal = cen["rows"], cen["ticks"], cen["spal_m2"]
    van = set(int(v) for v in cen["van_codes"])
    e5z = np.load(out / "fits_e5.npz")
    fits, e5s = {}, {}
    for _, tag in FITS[1:]:
        fits[tag] = json.load(open(out / "fits" / f"{tag}.json"))
        e5s[tag] = e5z[tag]
        past = {}
        for c in fits[tag]["failing"]:
            past.setdefault(c["palette"], set()).update(c["pens_past"])
        fits[tag]["past"] = past
    world = A.load_world()
    cells = sprite_cells(ROOT / "arcade" / "robocop.zip")
    caps = {r: (V.read_ticks(RUNS[r]), read_trace(RUNS[r])) for r in ("m2n", "m2q")}
    # the characters: T1's two-bank fit's list, named by palette where one kind uses it
    two = fits[FITS[1][1]]
    three = fits[FITS[3][1]]
    byfit = {t: {(c["type_id"], c["palette"]): c for c in fits[t]["characters"]} for _, t in FITS[1:]}
    cand = {}
    for c in two["characters"]:
        if c["pixels"] < 15000:
            continue
        if not (c["palette"] in CHAR_PALS or (c["type_id"] in CHAR_TYPES and c["palette"] not in NOT_CHAR_PALS)):
            continue
        if c["palette"] == 15:              # the hit flash: one preview of its own below
            continue
        key = c["who"] if c["palette"] in PAL_NAMES else (c["type"], c["palette"])
        if key in cand and cand[key]["pixels"] >= c["pixels"]:
            continue
        cand[key] = c
    ranked = sorted(cand.values(), key=lambda c: (-(c["breaks_pct"] > 0), -c["mean_dE"]))
    chosen = ranked[:8]
    if not any(c["palette"] == 0 for c in chosen):
        chosen.append(next(c for c in ranked if c["palette"] == 0))
    flash = [c for c in two["characters"] if c["palette"] == 15 and c["type_id"] in CHAR_TYPES]
    if flash:                               # the hit flash, on the character that shows it most (RoboCop)
        f = dict(max(flash, key=lambda c: c["pixels"]))
        f["who"] = f"the hit flash on {f['type']}"
        chosen.append(f)
    Rr = R[R[:, 0] < 2]
    made = []
    for i, c in enumerate(chosen):
        sel = (Rr[:, 5] == c["palette"]) & (Rr[:, 3] == 0)
        if c["palette"] not in PAL_NAMES:
            sel &= Rr[:, 4] == c["type_id"]
        if c.get("worst"):
            run, tick = c["worst"]["run"], c["worst"]["tick"]
        else:                               # the tick with the most of its pixels, less any other's hit flash
            Rc = Rr[sel]
            key = Rc[:, 0] * 100000 + Rc[:, 1]
            uk, inv = np.unique(key, return_inverse=True)
            s = np.zeros(len(uk))
            np.add.at(s, inv.ravel(), Rc[:, 7])
            if c["palette"] != 15:
                Rf = Rr[Rr[:, 5] == 15]
                fk, finv = np.unique(Rf[:, 0] * 100000 + Rf[:, 1], return_inverse=True)
                fs = np.zeros(len(fk))
                np.add.at(fs, finv.ravel(), Rf[:, 7])
                pos = np.searchsorted(fk, uk)
                hit = (pos < len(fk)) & (fk[np.minimum(pos, len(fk) - 1)] == uk)
                s = s - 2 * np.where(hit, fs[np.minimum(pos, len(fk) - 1)], 0)
            j = int(np.argmax(s))
            run, tick = ("m2n", "m2q")[int(uk[j] // 100000)], int(uk[j] % 100000)
        rid = ("m2n", "m2q").index(run)
        trow = T[(T[:, 0] == rid) & (T[:, 1] == tick)][0]
        tk, tr = caps[run]
        cx, cy, ents = tk[tick]
        figs = []
        for label, t in FITS[1:]:
            e = byfit[t].get((c["type_id"], c["palette"]), {})
            f = fits[t]["by_palette"].get(str(c["palette"]), {}) if c["palette"] in PAL_NAMES else e
            figs.append(f"{label}: {f.get('mean_dE', '-')} / {f.get('p95_dE', '-')} / {f.get('over15_pct', '-')} % / "
                        f"{f.get('breaks_pct', '-')} %")
        past = {}
        for _, t in FITS[1:]:
            ps = set()
            for (ty, pp), e in byfit[t].items():
                if pp == c["palette"] and (ty == c["type_id"] or c["palette"] in PAL_NAMES):
                    ps.update(e.get("pens_past", []))
            past[t] = ps
        ch = dict(c)
        ch.update({"run": run, "tick": tick, "stretch": "ABCDEF"[int(trow[2])], "camera": (cx, cy),
                   "pens": sorted({int(q) for q in Rr[sel][:, 6]}),
                   "past": past,
                   "figline": "mean dE / p95 / over 15 / past the guards:  " + "   |   ".join(figs)})
        slug = "".join(ch_ if ch_.isalnum() else "_" for ch_ in ch["who"].lower()).strip("_")[:40]
        png = prev / f"{i + 1:02d}_{slug}.png"
        im = char_preview(world, cells, van, spal, e5s, ch, (cx, cy, ents, tr.get(tick, [])), png)
        if im is not None:
            made.append((png, im, ch))
            print(f"preview {png.name}: {ch['who']} p{ch['palette']} {run} t{tick} {ch['figline']}", flush=True)
    pens_by_pal = {}
    R0 = Rr[Rr[:, 3] == 0]
    for p in np.unique(R0[:, 5]):
        pens_by_pal[int(p)] = sorted({int(q) for q in R0[R0[:, 5] == p][:, 6]})
    pim = palettes_preview(spal, fits, e5s, pens_by_pal, prev / "palettes.png")
    # the index: the palettes' sheet, then the characters, two a row
    cols = 2
    cw = max(im.size[0] for _, im, _ in made)
    rows_h = []
    for r in range(0, len(made), cols):
        rows_h.append(max(im.size[1] for _, im, _ in made[r:r + cols]))
    W = max(cols * (cw + 10) + 10, pim.size[0] + 20)
    head = [f"Map 2's sprites (MAME runs m2n and m2q, window A): T1's demand (the props, the van and the car out of the "
            f"sprites), {two['colours_in']} colours in {len(two['palettes'])} palettes. Mean dE / p95 / over 15 / past K3b's "
            f"guards (map 1's sprites, K3b: 4.24 / 11.0 / 0.73 % / 0):",
            "   ".join(f"{label}: {fits[t]['all']['mean_dE']} / {fits[t]['all']['p95_dE']} / {fits[t]['all']['over15_pct']} % / "
                       f"{fits[t]['all']['breaks_pct']} %" for label, t in FITS[1:])]
    H = 50 + pim.size[1] + 10 + sum(h + 10 for h in rows_h)
    idx = Image.new("RGB", (W, H), (24, 24, 24))
    d = ImageDraw.Draw(idx)
    d.text((10, 6), head[0], fill=(255, 255, 255), font=F)
    d.text((10, 26), head[1], fill=(220, 220, 160), font=FS)
    idx.paste(pim, (10, 50))
    y = 50 + pim.size[1] + 10
    for r in range(0, len(made), cols):
        for j, (_, im, _) in enumerate(made[r:r + cols]):
            idx.paste(im, (10 + j * (cw + 10), y))
        y += rows_h[r // cols] + 10
    idx.save(prev / "index.png")
    with open(prev / "previews.json", "w") as fh:
        json.dump({"index": "index.png", "palettes": "palettes.png",
                   "characters": [{"file": p.name, "who": ch["who"], "palette": ch["palette"], "run": ch["run"],
                                   "tick": ch["tick"], "stretch": ch["stretch"], "camera": list(ch["camera"]),
                                   "figures": ch["figline"]} for p, _, ch in made],
                   "fits": [t for _, t in FITS[1:]]}, fh, indent=1)
    print(f"index.png {idx.size}, {len(made)} character previews", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
