#!/usr/bin/env python3
"""TM3D (2026-12-03): the previews of allocations A, B and C (tools/v9k/tm3d/alloc.py) beside test ROM 26.

    preview.py BUILD_V9K ALLOC.json DUMPDIR OUTDIR

Each picture is a V9990 dump of TM3B's tick-locked walk (DUMPDIR: SP/tm3b_work/WN, test ROM 27's lab, its pictures
identical to test ROM 26's) rendered as tools/v9990screen.py renders P1. The test ROM 26 panel takes each line's
palette from the build's runs as its bands write them (TM3A's model: the blank's, MID, MIDL, LT, CAR, LOW), not from
the dump's band record: a dump records the bands from the moment it starts, so its first lines show MID's colours in
the top HUD, and the light's, the car's and LOW's bands are missing from the dumps at those cameras (36 of 288).
The characters (banks 2-3) take the dump's own palette; the lamp of the traffic light the dump's own phase.
Each allocation's panel shows every pixel in the colour its mapping gives to that pixel's test ROM 26 colour (its
element: layer A, layer B, the HUD element of the sprite; the characters and the backdrop never change). Under each
panel a map of the changed pixels: grey dE under 3, yellow 3 to 10, red 10 or more. PNG at 2x.
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import alloc as AL  # noqa: E402
import tm3d_lib as L  # noqa: E402

PANELS = [("test ROM 26: the arcade's colours (the bands)", None), ("A: the HUD gives way", "A"),
          ("B: the scenery gives way", "B"), ("C: score, TIME and bars exact", "C")]
LMP_E = 7


def font(n):
    try:
        return ImageFont.load_default(size=n)
    except TypeError:
        return ImageFont.load_default()


def line_pal(M, cls, y):
    D = L.PC.DESIGN
    c = "normal" if cls == "fight" else cls
    if y >= D["LOW"]:
        return M.low[c]
    if c == "car" and y >= D["CAR"]:
        return M.car
    if c == "light" and y >= D["LT"]:
        return M.lt
    return M.play[c] if y >= D["MID"] else M.top[c]


def maps(js):
    out = {}
    for k, a in js["allocations"].items():
        out[k] = {"A": {tuple(c): tuple(t) for c, t in a["layers"]["A"]["map"]},
                  "B": {tuple(c): tuple(t) for c, t in a["layers"]["B"]["map"]},
                  "hud": [{tuple(c): tuple(t) for c, t in h["map"]} for h in a["hud"]]}
    return out


def pictures(M, mp, prefix, f, lamp=None):
    """{panel key: H x W x 3 5-bit array}, {key: H x W dE}, warnings."""
    pic, tag, d = L.render_tagged(prefix)
    cls = L.cam_class(M, f)
    dpal = L.VS.palette64(d)
    b227 = dict(d.bands).get(227)
    lamp_c = lamp or (tuple(b227[4 * 23:4 * 23 + 3]) if b227 else None)
    sat = {}
    H, W = len(pic), len(pic[0])
    out = {k: np.zeros((H, W, 3), np.int64) for k in ("26", "A", "B", "C")}
    warn = {}
    for y in range(H):
        lp = line_pal(M, cls, y)
        for x in range(W):
            t = tag[y][x]
            if t[0] == "d":
                c, kind = lp[d.regs[15] & 63], None
            elif t[0] in "AB":
                bank = (d.regs[13] & 3) if t[0] == "A" else (d.regs[13] >> 2) & 3
                c, kind = lp[16 * bank + t[1]], t[0]
                if t[0] == "A" and cls == "light" and t[1] == LMP_E and y < L.PC.DESIGN["MID"] and lamp_c:
                    c, kind = lamp_c, None          # the lamp: its own entry, its phase written in the blank
            else:
                _s, bank, e, s = t
                if bank >= 2:
                    c, kind = dpal[16 * bank + e], None
                else:
                    if s not in sat:
                        a = 0x3FE00 + 4 * s
                        sat[s] = ((d.v(a) + 1) & 0xFF, d.v(a + 2) + 256 * (d.v(a + 3) & 3))
                    sy, sx = sat[s]
                    c = lp[16 * bank + e]
                    kind = ("H", AL.element_of("top" if sy < 100 else "bottom", sx, sy, bank, c))
            out["26"][y, x] = c
            for k in ("A", "B", "C"):
                if kind is None:
                    n = c
                elif kind in ("A", "B"):
                    n = mp[k][kind].get(c)
                else:                               # the element by place; a colour it lacks: the group's element that has it
                    n = mp[k]["hud"][kind[1]].get(c)
                    if n is None:
                        grp = (0, 1, 2, 3, 4) if kind[1] <= 4 else (5, 6, 7)
                        n = next((mp[k]["hud"][e][c] for e in (2, 3, 4, 1, 0, 5, 6, 7) if e in grp
                                  and c in mp[k]["hud"][e]), None)
                if n is None:
                    warn[(k, str(kind), c)] = warn.get((k, str(kind), c), 0) + 1
                    n = c
                out[k][y, x] = n
    dE = {}
    for k in ("A", "B", "C"):
        dE[k] = np.zeros((H, W))
        diff = (out[k] != out["26"]).any(2)
        for y, x in zip(*np.nonzero(diff)):
            dE[k][y, x] = AL.de(tuple(out["26"][y, x]), tuple(out[k][y, x]))
    return out, dE, warn


def to8(a):
    return (a.astype(np.float64) * 255 / 31).round().astype(np.uint8)


def dmask(de):
    m = np.zeros(de.shape + (3,), np.uint8)
    m[(de > 0) & (de < 3)] = (90, 90, 90)
    m[(de >= 3) & (de < 10)] = (230, 200, 0)
    m[de >= 10] = (235, 40, 40)
    return m


def sheet(title, out, dE, box=None, scale=2):
    y0, y1, x0, x1 = box or (0, 212, 0, 256)
    w, h = (x1 - x0) * scale, (y1 - y0) * scale
    gap, head, lab = 8, 34, 26
    img = Image.new("RGB", (4 * w + 5 * gap, head + 2 * (lab + h) + 3 * gap), (40, 40, 40))
    dr = ImageDraw.Draw(img)
    dr.text((gap, 8), title, fill=(255, 255, 255), font=font(18))
    for i, (name, k) in enumerate(PANELS):
        X = gap + i * (w + gap)
        a = to8(out["26" if k is None else k][y0:y1, x0:x1])
        img.paste(Image.fromarray(a).resize((w, h), Image.NEAREST), (X, head + lab))
        dr.text((X, head + 4), name, fill=(255, 255, 255), font=font(15))
        Y = head + lab + h + gap
        if k is None:
            dr.text((X, Y + 4), "changed pixels (grey dE<3, yellow 3-10, red 10+)", fill=(200, 200, 200), font=font(14))
            continue
        de = dE[k][y0:y1, x0:x1]
        n = int((de > 0).sum())
        dr.text((X, Y + 4), f"{k}: {n} pixels changed ({100 * n / de.size:.1f} %), {int((de >= 10).sum())} by dE 10+",
                fill=(255, 255, 255), font=font(14))
        img.paste(Image.fromarray(dmask(de)).resize((w, h), Image.NEAREST), (X, Y + lab))
    return img


def swatches(js, k, path):
    a = js["allocations"][k]
    rows = sorted(a["changes"], key=lambda r: (r["element"], -r["dE"]))
    fnt, sw, rh = font(14), 44, 30
    img = Image.new("RGB", (1180, 60 + rh * (len(rows) + 2) + 30 * (len(a["lost"]) + 2)), (40, 40, 40))
    dr = ImageDraw.Draw(img)
    names = {"A": "A: the HUD gives way", "B": "B: the scenery gives way", "C": "C: score, TIME and bars exact"}
    dr.text((10, 8), f"{names[k]}: every changed colour (left: test ROM 26 = the arcade's; right: the new one)",
            fill=(255, 255, 255), font=font(17))
    y = 40
    for r in rows:
        for j, c in enumerate((r["arcade"], r["new"])):
            dr.rectangle([10 + j * (sw + 4), y, 10 + j * (sw + 4) + sw, y + rh - 6], fill=tuple(int(v * 255 / 31) for v in c))
        cams = ", ".join(f"{p}-{q}" if p != q else f"{p}" for p, q in r["cameras"][:4]) + (" ..." if len(r["cameras"]) > 4 else "")
        fl = ("  ! " + "; ".join(r["flags"])) if r["flags"] else ""
        dr.text((110, y + 4), f"{r['element']}: {tuple(r['arcade'])} -> {tuple(r['new'])}  dE {r['dE']}{fl}  "
                f"(cameras {cams})", fill=(255, 120, 120) if r["flags"] else (235, 235, 235), font=fnt)
        y += rh
    y += 14
    dr.text((10, y), f"Lost colours (arcade colours shown as one in the same picture): at most {a['lost_max']} in one "
            f"picture, {len(a['lost'])} groups", fill=(255, 255, 255), font=font(15))
    y += 26
    for g in a["lost"]:
        x = 10
        for c in g["arcade"]:
            dr.rectangle([x, y, x + 22, y + 20], fill=tuple(int(v * 255 / 31) for v in c))
            x += 26
        dr.text((x + 8, y + 2), "-> " + str(tuple(g["new"])) + "  cameras " +
                ", ".join(f"{p}-{q}" for p, q in g["cameras"][:3]) + (" ..." if len(g["cameras"]) > 3 else ""),
                fill=(235, 235, 235), font=fnt)
        y += 30
    img.crop((0, 0, 1180, y + 10)).save(path)


def main(argv):
    M = L.model(argv[1])
    js = json.load(open(argv[2]))
    mp = maps(js)
    W, O = argv[3], argv[4]
    os.makedirs(O, exist_ok=True)
    jobs = [("1_round_start_top_hud", "p1t00030", 308, None, None, "the round's start: the top HUD and the play "
             "(camera 308; the police car's rear at the left edge)"),
            ("2_police_car_4x", "p1t00030", 308, (120, 200, 0, 112), None, "the police car's rear (camera 308, 4x)"),
            ("3_light_cam627", "p1t00180", 627, None, None, "the traffic light (camera 627)"),
            ("3_light_cam683", "p1t00240", 683, None, None, "the traffic light (camera 683)"),
            ("3_light_cam743", "p1t00270", 743, None, None, "the traffic light (camera 743)"),
            ("3_light_cam808", "p1t00300", 808, None, None, "the traffic light leaving (camera 808)"),
            ("4_street_bottom_hud", "p1t00420", 996, None, None, "the street: the bottom HUD, POWER (camera 996)"),
            ("5_fight_bottom_hud", "p1t00900", 1536, None, None, "ED-209's fight: the bottom HUD, POWER and ENEMY "
             "(camera 1536)")]
    for R in (0, 4, 9, 15, 21, 25):
        jobs.append((f"3_light_phase_R{R:02d}_4x", "p1t00240", 683, (0, 64, 100, 196), (R, 0, 0),
                     f"the traffic light's lamp phase red {R} (camera 683, top 64 lines, 4x)"))
    allw = {}
    cache = {}
    for name, dump, f, box, lamp, title in jobs:
        key = (dump, lamp)
        if key not in cache:
            cache[key] = pictures(M, mp, os.path.join(W, dump), f, lamp)
        out, dE, warn = cache[key]
        for k, v in warn.items():
            allw[(name,) + k] = v
        sheet(f"{title}. Left: test ROM 26 (the arcade's colours). Then A, B, C: one palette a picture.", out, dE, box,
              4 if box else 2).save(os.path.join(O, name + ".png"))
        print(name, {k: int((dE[k] > 0).sum()) for k in dE})
    for k in ("A", "B", "C"):
        swatches(js, k, os.path.join(O, f"0_swatches_{k}.png"))
    print("unmapped pixels (kept as test ROM 26 shows them):", allw if allw else "none")


if __name__ == "__main__":
    main(sys.argv)
