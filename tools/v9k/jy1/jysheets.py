#!/usr/bin/env python3
"""jysheets.py: the sheets for the eye of step jy1's survey of map 4 (2026-12-18).

    jysheets.py OBJS.npz OUTDIR

1_map_front.png, 1_map_back.png   the two layers' worlds (the front's transparent pixels dark blue; the back where the
                                  camera can show it), a line every 256 px
1_stretches.png                   MAME's pictures along the clear and the high way, by the camera's place
2_objects_N.png                   every new type's pictures, each frame the runs showed (both facings when they differ),
                                  2 x, from the captured sprite lists (jyobjs.py's OBJS.npz)
2_robocop_held.png, 2_shots.png   RoboCop's frames held by a claw; weapon 3's shot and the sniper's fireball, frame by frame
3_boss.png                        the fight: the drive in, each attack, the claw's hold, both deaths, the end
4_deaths.png                      each death from the hit to GAME OVER, the CONTINUE? screen, the closing, the opening
5_texts.png                       the bonus round's rating to round 4's opening; the arrest to round 5's text"""
import json
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jycom as J  # noqa: E402

BG = (40, 44, 70)


def grid(pics, path, cols, pad=2, label_h=11):
    """pics: [(label, image)]: a sheet, cells as large as the largest picture of their row."""
    rows = [pics[i:i + cols] for i in range(0, len(pics), cols)]
    w = max(max(p.width for _, p in r) for r in rows) + pad
    hs = [max(p.height for _, p in r) + label_h + pad for r in rows]
    im = Image.new("RGB", (w * cols, sum(hs)), (24, 24, 24))
    d = ImageDraw.Draw(im)
    y = 0
    for r, h in zip(rows, hs):
        for i, (t, p) in enumerate(r):
            im.paste(p, (i * w, y + label_h))
            d.text((i * w + 1, y - 1), t, fill=(255, 255, 0))
        y += h
    im.save(path)
    print(f"{path.name}: {len(pics)} pictures, {im.width} x {im.height}")


def snap(run, tick):
    return Image.open(J.RUNS / run / f"snap/t{tick:05d}.png").convert("RGB")


_rec = {}


def rec(run, frame):
    d = J.RUNS / run / "snap/rec"
    if run not in _rec:
        _rec[run] = sorted(int(p.stem[1:]) for p in d.glob("f*.png"))
    f = max(x for x in _rec[run] if x <= frame)
    return Image.open(d / f"f{f:06d}.png").convert("RGB")


def draw(pc, pal, scale=2):
    """One object's pieces [(code, pal, fx, fy, x, y, blink)] on the sheet's blue."""
    xs, ys = [q[4] for q in pc], [q[5] for q in pc]
    x0, y0, x1, y1 = min(xs), min(ys), max(xs) + 16, max(ys) + 16
    a = np.full((y1 - y0, x1 - x0), -1, np.int64)
    J.put_cells(a, [(q[0], q[1], q[2], q[3], q[4] - x0, q[5] - y0) for q in pc], r0=0)
    im = np.where((a >= 0)[..., None], pal[np.maximum(a, 0)], np.array(BG)).astype(np.uint8)
    return Image.fromarray(im).resize((im.shape[1] * scale, im.shape[0] * scale), 0)


def main(argv):
    if len(argv) < 3:
        sys.exit(__doc__)
    out = Path(argv[2])
    out.mkdir(parents=True, exist_ok=True)
    pal = J.Run("j4n").pal
    for lay, (x0, y0, x1, y1) in (("front", (256, 256, 2048, 768)), ("back", (256, 256, 1024, 768))):
        w = J.world(lay)[0][y0:y1, x0:x1]
        im = Image.fromarray(np.where((w >= 0)[..., None], pal[np.maximum(w, 0)], np.array(BG)).astype(np.uint8))
        d = ImageDraw.Draw(im)
        for x in range(0, x1 - x0, 256):
            d.line([(x, 0), (x, 6)], fill=(255, 255, 0))
            d.text((x + 3, 0), f"x {x0 + x}", fill=(255, 255, 0))
        for y in range(0, y1 - y0, 128):
            d.text((0, y + 10), f"y {y0 + y}", fill=(255, 255, 0))
        im.save(out / f"1_map_{lay}.png")
        print(f"1_map_{lay}.png: {im.width} x {im.height}")
    pics = []
    n = J.Run("j4n").trace
    last = -99
    for t in range(20, 1480, 20):
        if abs(n[t]["cx"] - last) >= 56 or n[t]["cy"] not in (512, 384):
            pics.append((f"j4n t {t} camera {n[t]['cx']}, {n[t]['cy']}", snap("j4n", t)))
            last = n[t]["cx"]
    h = J.Run("j4h").trace
    for t in (300, 460, 560, 700, 860, 960, 1260, 1300, 1360, 1440, 1520, 1600, 1780, 1840):
        pics.append((f"j4h t {t} camera {h[t]['cx']}, {h[t]['cy']}", snap("j4h", t)))
    grid(pics, out / "1_stretches.png", 8)
    # the objects
    z = np.load(argv[1])
    by = {}
    for k, v in zip(z["keys"], z["pics"]):
        k = json.loads(str(k))
        by.setdefault((k[0], k[1]), []).append((k[2:], [tuple(q) for q in json.loads(str(v))]))
    new = [0x08, 0x0F, 0x29, 0x04, 0x12, 0x19, 0x1A, 0x1B, 0x21, 0x22, 0x23, 0x24]
    pics = []
    for t in new:
        seen = set()
        for k, pc in sorted(by.get(("o", t), []), key=lambda e: (e[0][-1] if len(e[0]) > 4 else 0, e[0][1], e[0][0], e[0][2])):
            frame, w13, face, gun, p0 = k
            sig = tuple(sorted((q[0], q[1], q[2], q[3], q[4] - pc[0][4], q[5] - pc[0][5]) for q in pc))
            if sig in seen:
                continue
            seen.add(sig)
            fl = " flash" if all(q[1] == 15 for q in pc) else ""
            pics.append((f"${t:02X} f{frame}{' L' if face else ' R'}{' gun ' + str(gun) if gun else ''}{fl}", draw(pc, pal)))
    for i in range(0, len(pics), 70):
        part = pics[i:i + 70]
        part.sort(key=lambda p: p[1].height)
        grid(part, out / f"2_objects_{i // 70 + 1}.png", 10)
    sol = []
    for (k0, t), lst in sorted(by.items(), key=lambda e: str(e[0])):
        if k0 == "c":
            for k, pc in lst:
                sol.append((f"solid ${t:X}", draw(pc, pal)))
    grid(sol, out / "2_solids.png", 8)
    # RoboCop held: his pictures in the claw (runs j4c and j4q), cut from MAME's
    pics = []
    for run, a, b, s in (("j4c", 1840, 2080, 20), ("j4c", 2480, 2600, 20), ("j4q", 1380, 1420, 20), ("j4q", 1500, 1500, 20)):
        tr = J.Run(run).trace
        for t in range(a, b + 1, s):
            q = tr[t]
            x, y = q["x"] - q["cx"], q["y"] - q["cy"] - 8
            pics.append((f"{run} t {t}", snap(run, t).crop((x - 48, y - 88, x + 48, y + 8)).resize((192, 192), 0)))
    grid(pics, out / "2_robocop_held.png", 8)
    # the shots: weapon 3's in its five aims (j4w: up twice, up-right, up-left, left; j4s: right and the others), and the
    # sniper's fireball (j4s, j4n), tick by tick
    pics = []
    for name, who, t0, t1 in (("j4w", "h", 709, 860), ("j4s", "h", 1405, 1570), ("j4s", "p2", 1284, 1296), ("j4s", "p12", 1316, 1329),
                              ("j4n", "p1", 614, 623)):
        r = J.Run(name)
        start = {}
        for t in range(t0, t1 + 1):
            ent, ow = r.ticks[t][2], r.own[t][1]
            byo = {}
            for c in J.spr_cells(ent, ow):
                if c[7] and (c[7] == who or who == "h" and c[7][0] == "h") and -16 < c[4] < 256:
                    byo.setdefault(c[7], []).append(c)
            for o in list(start):
                if o not in byo:
                    del start[o]
            for o, cs in sorted(byo.items()):
                start.setdefault(o, t)
                if len(pics) < 400:
                    pics.append((f"{'weapon 3' if who == 'h' else 'fireball'} {name} t {t} +{t - start[o]}", draw([c[:6] + (0,) for c in cs], pal)))
    grid([p for p in pics if p[1].height <= 160], out / "2_shots.png", 14)
    # the boss
    pics = [(f"j4n t {t}", snap("j4n", t)) for t in (1480, 1540, 1600, 1680, 1720, 1800, 1900, 2000, 2140, 2200, 2280, 2300, 2340, 2380, 2400, 2420,
                                                    2440, 2500, 2560, 2640, 2700, 2860, 3000, 3120, 3140, 3160, 3200, 3240, 3300, 3520, 3700, 3840,
                                                    3900, 3920, 3960, 4000, 4020, 4080)]
    pics += [(f"j4q t {t}", snap("j4q", t)) for t in (1100, 1200, 1300, 1360, 1400, 1440, 1600, 2000)]
    pics += [(f"j4c t {t}", snap("j4c", t)) for t in (1840, 1900, 1960, 2080, 2100, 2480, 2560, 2600)]
    pics += [(f"j4b t {t}", snap("j4b", t)) for t in (3980, 4000, 4060, 5040, 5060, 5120, 5160)]
    grid(pics, out / "3_boss.png", 8)
    # the deaths
    pics = []
    for run, d in (("j4d1", 1471), ("j4d2", 2041), ("j4d3", 1141), ("j4d4", 3765), ("j4d5", 1917)):
        for o in (0, 4, 8, 12, 16, 20, 24, 28, 34, 60, 230, 300, 360, 430, 460, 480, 496, 510, 530, 556):
            pics.append((f"{run} death +{o}", rec(run, d + o)))
    grid(pics, out / "4_deaths.png", 10)
    g = sorted(int(p.stem[1:]) for p in (J.RUNS / "j4go/snap/rec").glob("f*.png"))
    a = g[0]
    pics = [(f"j4go frame {f}", rec("j4go", f)) for f in [a, a + 40] + list(range(a + 60, g[-1] + 1, max(1, (g[-1] - a - 60) // 37)))]
    grid(pics, out / "4_game_over.png", 10)
    pics = [(f"j4r frame {f}", rec("j4r", f)) for f in (3300, 3306, 3307, 3330, 3351, 3384, 3385, 3399, 3407, 3420, 3441, 3470, 3474, 3547, 3559, 3566,
                                                       3575, 3584, 3600, 3618, 3630, 3660)]
    pics += [(f"j4e frame {f}", rec("j4e", f)) for f in (8416, 8421, 8516, 8834, 8880, 8940, 9000, 9060, 9100, 9111, 9113, 9115, 9128, 9139, 9206, 9214, 9254,
                                                        9260, 9275, 9291, 9305, 9318, 9325, 9338, 9348, 9370, 9403, 9420, 9462, 9496, 9568, 9590)]
    grid(pics, out / "5_texts.png", 9)


if __name__ == "__main__":
    main(sys.argv)
