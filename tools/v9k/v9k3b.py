#!/usr/bin/env python3
"""K3b's previews and checks (2026-11-30): `make v9k3b`.

    v9k3b.py BUILD CAPTURE K3A_VIEWDIR K3A_DUMPS OUTDIR

For each window layout W (A, B, C: tools/v9k/v9conv.py WINDOWS), from the gate's run of the three viewer ROMs
(BUILD/v9k/gk3b: game_v9vW.rom, the dumps v_k3bW_fNNNN, the palettes after each HUD swap v_k3bW_fNNNN_sN.v9pal and the
probes' times v_k3bW_swaps.txt, tools/gate/v9k.tcl):
- the swaps' measures: each write's first and last OUT as lines (the line interrupt's entry at 0038h is its line's
  start; a line is 2736 UC ticks, 63.69 us), the blank's write against line 0, and the time a byte;
- the picture as the V9990 showed it: the dump rendered (tools/v9990screen.py) once with each palette the frame
  showed (after the blank's swap, after mid, after low), the rows taken from the palette in force on them;
- the zero-glitch check, on the real dumps: on the rows a swapped palette shows, the pixels it changes must all be the
  HUD's sprites' (sprites of banks 0 and 1: no play sprite uses them); on the rows a write spans, no pixel may change;
- the dE against MAME's snapshot: the play (the window's rows outside the HUD's groups) and the HUD (its text pixels,
  the arcade's place against the V9990's).
Then OUTDIR: W/map1_K_camX_tT.png (the arcade and the V9990 side by side), props_index.png (layer A's hue-swapped
spots and the worst prop cells: the arcade, K3a, K3b), hud_index.png (the HUD: the arcade, K3a's 6-colour fit, the
V9990's), window_index.png (A, B, C against the arcade at three camera positions) and previews_k3b.json.
"""
import json
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import v9conv as V  # noqa: E402
import v9990screen  # noqa: E402
from msxhud import char_ROM  # noqa: E402
from v9hud import arcade_pens as char_pens  # noqa: E402

T_LINE = 2736 / 42.95454e6          # s
SHOW = (220, 620, 1400)             # the window index's ticks (camera 518, 1026, 1536)


def rgb(rows):
    return np.round(np.array(rows, np.float64) * 255 / 31).astype(np.uint8)


def hud_boxes(d):
    """The HUD's sprites (banks 0 and 1, enabled) in a dump: a (212, 256) mask of their boxes."""
    m = np.zeros((212, 256), bool)
    for i in range(125):
        a = 0x3FE00 + 4 * i
        y, x, attr = d.v(a), d.v(a + 2), d.v(a + 3)
        if attr & 0x10 or (attr >> 6) >= 2:
            continue
        x += 256 * (attr & 3)
        for ln in range(16):
            r = (y + 1 + ln) & 0xFF
            if r < 212 and x < 256:
                m[r, x:min(256, x + 16)] = True
    return m


def swaps_of(path):
    """{frame: {'p': t, 'i': [t...], 'a': {n: t}, 'e': {n: t}}} from v_k3bW_swaps.txt."""
    out = {}
    for ln in open(path):
        f, k, t, n = ln.split()
        r = out.setdefault(int(f), {"i": [], "a": {}, "e": {}})
        if k == "i":
            r["i"].append(float(t))
        elif k == "p":
            r["p"] = float(t)
        else:
            r[k][int(n)] = float(t)
    return out


def measure(sw, il):
    """Each frame's writes as lines: mid and low from their interrupts' entries, the blank's end against line 0."""
    res = []
    for f, r in sorted(sw.items()):
        if len(r["i"]) < 2 or len(r["a"]) < 3 or len(r["e"]) < 3:
            continue
        i1, i2 = sorted(r["i"])[:2]
        line0 = i1 - il[0] * T_LINE
        res.append({"frame": f, "blank_end_line": (r["e"][0] - line0) / T_LINE,
                    "mid": [il[0] + (r["a"][1] - i1) / T_LINE, il[0] + (r["e"][1] - i1) / T_LINE],
                    "low": [il[1] + (r["a"][2] - i2) / T_LINE, il[1] + (r["e"][2] - i2) / T_LINE],
                    "us": {"blank": (r["e"][0] - r["a"][0]) * 1e6, "mid": (r["e"][1] - r["a"][1]) * 1e6,
                           "low": (r["e"][2] - r["a"][2]) * 1e6, "mid_entry": (r["a"][1] - i1) * 1e6,
                           "low_entry": (r["a"][2] - i2) * 1e6}})
    return res


def compose(prefix, il, spans):
    """The picture with the palettes the frame showed, and the glitch counts."""
    d = v9990screen.load(str(prefix))
    pics = []
    for n in range(3):
        pal = [int(x) for x in open(f"{prefix}_s{n}.v9pal").read().split()]
        pics.append(rgb(v9990screen.render(v9990screen.Dump(d.vram, d.regs, pal, d.info))[0]))
    hud = hud_boxes(d)
    # a write spans the lines from the one it starts in to the one it ends in (a line's pixels: 0.19-0.94 of it)
    m0, m1 = int(np.floor(spans["mid"][0])), int(np.floor(spans["mid"][1])) + 1
    l0, l1 = int(np.floor(spans["low"][0])), int(np.floor(spans["low"][1])) + 1
    out = pics[1].copy()
    out[:m0] = pics[0][:m0]
    out[l1:] = pics[2][l1:]
    ch01 = (pics[0] != pics[1]).any(-1)
    ch12 = (pics[1] != pics[2]).any(-1)
    gl = {"top_band_non_hud": int((ch01[:m0] & ~hud[:m0]).sum()), "mid_span": int(ch01[m0:m1].sum()),
          "low_span": int(ch12[l0:l1].sum()), "bottom_band_non_hud": int((ch12[l1:] & ~hud[l1:]).sum()),
          "hud_pixels_top": int(ch01[:m0].sum()), "hud_pixels_bottom": int(ch12[l1:].sum())}
    return out, gl, hud


def hud_text_mask(cap, tick, rom):
    """The arcade's HUD text pixels at a tick (its visible lines, 240 x 256), from the nearest text dump."""
    ts = sorted(int(f.stem[-5:]) for f in Path(cap).glob("v9k_text_*.bin"))
    t = max([x for x in ts if x <= tick] or ts[:1])
    words = struct.unpack(">4096H", (Path(cap) / f"v9k_text_{t:05d}.bin").read_bytes())
    m = np.zeros((240, 256), bool)
    for r in V.HUD_TOP_ROWS + V.HUD_BOT_ROWS:
        for c in range(32):
            p = char_pens(rom, words[r * 32 + c] & 0xFFF) > 0
            m[8 * (r - 1):8 * r, 8 * c:8 * c + 8] |= p
    return m


def place(arc, v9, win, s=2):
    """The arcade's 240 lines and the V9990's 212 at the arcade's lines they show (W's window)."""
    top = V.WINDOWS[win]["win_top"] - V.VIS0
    im = Image.new("RGB", (256 * s, 240 * s), (24, 24, 24))
    im.paste(Image.fromarray(v9).resize((256 * s, 212 * s), Image.NEAREST), (0, top * s))
    return im


def label(im, text, xy=(4, 4)):
    ImageDraw.Draw(im).text(xy, text, fill=(255, 255, 255))
    return im


def strip(rows, s=3, gap=6):
    """Rows of images (lists), one row each, on dark grey."""
    w = max(sum(i.width for i in r) + gap * (len(r) - 1) for r in rows)
    h = sum(max(i.height for i in r) for r in rows) + gap * (len(rows) - 1)
    out = Image.new("RGB", (w, h), (40, 40, 40))
    y = 0
    for r in rows:
        x = 0
        for i in r:
            out.paste(i, (x, y))
            x += i.width + gap
        y += max(i.height for i in r) + gap
    return out


def main(argv):
    if len(argv) != 6:
        sys.exit(__doc__)
    build, cap, k3a_view, k3a_dumps, out = (Path(a) for a in argv[1:6])
    out.mkdir(parents=True, exist_ok=True)
    rom = char_ROM("arcade/robocop.zip")
    run = build / "v9k/gk3b" / __import__("os").environ.get("V9K_RUN", "run")
    res = {"windows": {}}
    pics = {}
    for W in ("A", "B", "C"):
        view = json.loads((build / f"v9k/view_{W}/v9view.json").read_text())
        il = view["il"]
        sw = swaps_of(run / f"v_k3b{W}_swaps.txt")
        ms = measure(sw, il)
        top = V.WINDOWS[W]["win_top"] - V.VIS0
        hud_top, hud_bot = V.WINDOWS[W]["hud_top"], V.WINDOWS[W]["hud_bot"]
        wres = {"il": il, "frames_measured": len(ms),
                "mid_lines": [round(min(m["mid"][0] for m in ms), 2), round(max(m["mid"][1] for m in ms), 2)],
                "low_lines": [round(min(m["low"][0] for m in ms), 2), round(max(m["low"][1] for m in ms), 2)],
                "blank_end_line_max": round(max(m["blank_end_line"] for m in ms), 2),
                "us_max": {k: round(max(m["us"][k] for m in ms), 1) for k in ms[0]["us"]},
                "previews": []}
        (out / W).mkdir(exist_ok=True)
        byf = {m["frame"]: m for m in ms}
        for k, p in enumerate(view["previews"]):
            arc = np.asarray(Image.open(cap / "snap" / f"t{p['tick']:05d}.png").convert("RGB"))
            best = None
            for dmp in p["dumps"]:
                pre = run / "dumps" / f"v_k3b{W}_f{dmp:04d}"
                if not Path(str(pre) + ".v9vram").exists() or dmp not in byf:
                    continue
                v9, gl, hud = compose(pre, il, byf[dmp])
                play = np.ones((212, 256), bool)
                play[max(0, hud_top):hud_top + 32] = False
                play[hud_bot:hud_bot + 16] = False
                de = V.de76(arc[top:top + 212], v9)
                sc = float(de[play].mean())
                if best is None or sc < best[0]:
                    best = (sc, dmp, v9, gl, de, play)
            sc, dmp, v9, gl, de, play = best
            tm = hud_text_mask(cap, p["tick"], rom)
            # the HUD's dE: each text pixel at the arcade's place against the V9990's place of it
            hd = []
            for rows, y0 in ((V.HUD_TOP_ROWS, hud_top), (V.HUD_BOT_ROWS, hud_bot)):
                a0 = 8 * (rows[0] - 1)
                n = 8 * len(rows)
                msk = tm[a0:a0 + n]
                if y0 + n <= 212:
                    hd.append(V.de76(arc[a0:a0 + n][msk], v9[y0:y0 + n][msk]))
            hde = np.concatenate(hd)
            name = f"map1_{k + 1}_cam{p['cam_x']:04d}_t{p['tick']:05d}.png"
            im = Image.new("RGB", (2 * 256 * 3 + 36, 240 * 3 + 42), (24, 24, 24))
            im.paste(Image.fromarray(arc).resize((768, 720), Image.NEAREST), (0, 42))
            im.paste(Image.fromarray(v9).resize((768, 636), Image.NEAREST), (768 + 36, 42 + top * 3))
            ImageDraw.Draw(im).rectangle((768 + 12, 42 + top * 3, 768 + 23, 42 + (top + 212) * 3 - 1), fill=(230, 200, 0))
            label(im, f"ROBOCOP map 1, camera x {p['cam_x']}, tick {p['tick']}: the arcade (MAME 0.289) left; window {W} "
                      f"on the V9990 (openMSX 22, FS-A1GT + GFX9000, dump {dmp}) right, at the arcade lines it shows (yellow)")
            im.save(out / W / name)
            pics[(W, p["tick"])] = (arc, v9)
            wres["previews"].append({"tick": p["tick"], "cam_x": p["cam_x"], "dump": dmp, "file": f"{W}/{name}",
                                     "play_mean_dE": round(sc, 2), "play_over15_pct": round(100 * float((de[play] > 15).mean()), 2),
                                     "hud_mean_dE": round(float(hde.mean()), 2), "hud_over15_pct": round(100 * float((hde > 15).mean()), 2),
                                     "glitch": gl})
        res["windows"][W] = wres
        print(f"v9k3b {W}: il {il}, mid lines {wres['mid_lines']}, low lines {wres['low_lines']}, blank ends at line "
              f"{wres['blank_end_line_max']}, us {wres['us_max']}")
        for q in wres["previews"]:
            print(f"   t{q['tick']} dump {q['dump']}: play dE {q['play_mean_dE']}, HUD dE {q['hud_mean_dE']} "
                  f"(>15 {q['hud_over15_pct']} %), glitch {q['glitch']}")
    # --- the window index: three camera positions, the arcade and A, B, C at the lines they show
    rows = []
    for t in SHOW:
        arc = pics[("A", t)][0]
        r = [label(Image.fromarray(arc).resize((512, 480), Image.NEAREST), f"arcade, tick {t}")]
        for W in ("A", "B", "C"):
            r.append(label(place(arc, pics[(W, t)][1], W), f"{W}: " + {
                "A": "lines 28-239, top group at the top", "B": "lines 28-239, top group 8 down",
                "C": "lines 14-225, both groups 14 in"}[W]))
        rows.append(r)
    strip(rows).save(out / "window_index.png")
    # --- the HUD index (window A): the arcade's HUD rows, K3a's 6-colour fit of them, the V9990's
    import v9sprites                # K3a's means, with the arcade's true HUD colours: 6 shared entries of bank 3
    hue = V.HUE_PEN
    V.HUE_PEN = 0.0
    hud5, _, hu, hc = v9sprites.hud_colours("arcade/robocop.zip", cap, V.load_palette(cap))
    res["hud_k3a_means"] = V.figures(hu, hc, hud5[V.nearest(hu, hud5)])
    V.HUE_PEN = hue
    rows = []
    for t in (220, 1400):
        arc, v9 = pics[("A", t)]
        tm = hud_text_mask(cap, t, rom)
        r = []
        for (a0, n, y0) in ((8, 32, V.WINDOWS["A"]["hud_top"]), (224, 16, V.WINDOWS["A"]["hud_bot"])):
            a = arc[a0:a0 + n].copy()
            k3a = a.copy()
            if hud5 is not None:
                m = tm[a0:a0 + n]
                hue = V.HUE_PEN
                V.HUE_PEN = 0.0
                k3a[m] = np.round(V.shown(hud5[V.nearest(a[m], hud5)])).astype(np.uint8)
                V.HUE_PEN = hue
            r.append(label(Image.fromarray(np.concatenate([a, np.full((2, 256, 3), 40, np.uint8), k3a,
                                                           np.full((2, 256, 3), 40, np.uint8), v9[y0:y0 + n]])).resize((768, 3 * (3 * n + 4)), Image.NEAREST),
                           ""))
        rows.append(r)
    im = strip(rows)
    label(im, "HUD, window A: per group the arcade (top), K3a's 6 shared entries (middle), K3b's V9990 with its own colours (bottom)")
    im.save(out / "hud_index.png")
    # --- the props index: layer A's spots where K3a turned a hue, and the worst prop cells; the arcade, K3a, K3b
    k3a_prev = json.loads((k3a_view.parent / "previews/previews.json").read_text())["previews"] if (k3a_view.parent / "previews/previews.json").exists() else []
    spots = []
    for p in k3a_prev:
        t = p["tick"]
        if ("A", t) not in pics:
            continue
        arc, v9b = pics[("A", t)]
        arc = arc[28:240]
        v9a = rgb(v9990screen.render(v9990screen.load(str(k3a_dumps / f"v_k3a_f{p['dump']:04d}")))[0])
        la, lb = V.lab(arc.reshape(-1, 3).astype(float)), V.lab(v9a.reshape(-1, 3).astype(float))
        ca, cb = np.hypot(la[:, 1], la[:, 2]), np.hypot(lb[:, 1], lb[:, 2])
        dh = np.degrees(np.abs(np.angle(np.exp(1j * (np.arctan2(la[:, 2], la[:, 1]) - np.arctan2(lb[:, 2], lb[:, 1]))))))
        de = np.sqrt(((la - lb) ** 2).sum(1))
        bad = ((((ca >= 4) & (cb >= 4) & (dh > 45)) | ((ca < 4) & (cb >= 10)) | ((ca >= 15) & (cb < 5))) & (de > 5)).reshape(212, 256)
        bad[:32] = False
        bad[196:] = False
        for _ in range(2):
            if bad.sum() < 12:
                break
            ys, xs = np.nonzero(bad)
            k = np.argmax(np.bincount((ys // 24) * 16 + xs // 24, minlength=256))
            y0, x0 = min(212 - 32, max(0, (k // 16) * 24 - 4)), min(256 - 40, max(0, (k % 16) * 24 - 8))
            spots.append((t, x0, y0, int(bad[y0:y0 + 32, x0:x0 + 40].sum()), arc[y0:y0 + 32, x0:x0 + 40], v9a[y0:y0 + 32, x0:x0 + 40], v9b[y0:y0 + 32, x0:x0 + 40]))
            bad[y0:y0 + 32, x0:x0 + 40] = False
    spots.sort(key=lambda s: -s[3])
    tiles = []
    for t, x0, y0, n, a, b, c in spots[:6]:
        g = np.full((2, 40, 3), 40, np.uint8)
        tiles.append(Image.fromarray(np.concatenate([a, g, b, g, c])).resize((40 * 5, (3 * 32 + 4) * 5), Image.NEAREST))
    S3, S2 = np.load(k3a_view.parent / "map1/sprites.npz"), np.load(build / "v9k/map1/sprites.npz")
    from robocop_frames import sprite_cells
    cellpix = sprite_cells(Path("arcade/robocop.zip"))
    pal = V.load_palette(cap)
    k3a_info = json.loads((k3a_view.parent / "map1/sprites.json").read_text())
    worst = [(w["cell"], w["palette"]) for w in k3a_info["worst_cells"]][:12]
    keys = {tuple(int(v) for v in k): i for i, k in enumerate(S2["keys"])}
    cells = []
    for code, p in worst:
        i = keys[(code, p)]
        m = cellpix[code] > 0
        a = np.where(m[..., None], pal[256 + p * 16 + cellpix[code].astype(np.int64)], 24).astype(np.uint8)
        outs = [a]
        for S in (S3, S2):
            v = S["v9"][i]
            b = np.round(V.shown(S["banks"][S["bank_of"][p]][v])).astype(np.uint8)
            outs.append(np.where(m[..., None], b, 24).astype(np.uint8))
        g = np.full((2, 16, 3), 40, np.uint8)
        cells.append(Image.fromarray(np.concatenate([outs[0], g, outs[1], g, outs[2]])).resize((16 * 8, 52 * 8), Image.NEAREST))
    im = strip([tiles, cells])
    label(im, "props: per column the arcade (top), K3a (middle), K3b (bottom). Row 1: layer A where K3a turned a hue. "
              "Row 2: K3a's worst prop cells (palettes 3, 4, 7)")
    im.save(out / "props_index.png")
    res["props_spots"] = [{"tick": int(t), "x": int(x0), "y": int(y0), "hue_broken_px_k3a": int(n)} for t, x0, y0, n, *_ in spots[:6]]
    (out / "previews_k3b.json").write_text(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
