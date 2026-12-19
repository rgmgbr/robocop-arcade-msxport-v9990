#!/usr/bin/env python3
"""nfsheets.py: the sheets for the eye of step nf1's survey of map 3 (2026-12-19).

    nfsheets.py OBJS.npz OUTDIR [1 2 3 4 5 6 7]     (the groups wanted; all without)

1_map.png          the one tile layer's world, with the six flights, the rail, the solids and the spawn places drawn in
1_stretches.png    MAME's pictures along the clear and the quiet way, by the camera's place
2_objects_N.png    the types this edition does not draw as the arcade does yet, each frame the runs showed, 2 x, from the
                   captured sprite lists (jyobjs.py's OBJS.npz); 2_solids.png; 2_held.png (RoboCop in the clamps)
3_crane.png        the crane's fight: the swings, both ways of ending it, the death tick by tick
4_deaths.png       each death from the hit to GAME OVER, the CONTINUE? screen, the closing, the opening; 4_game_over.png
5_texts.png        round 4's last text to round 5's opening; the cab's end to the shooting range
6_crowds.png       the moments with the most sprites on a line (nflines.py's)
7_roof_alive.png   the roof and the crane with everybody alive (n5y), the hostage freed under the crane (n5f), him crouched under the
                   ball (n5z); each weapon at the bar (n5b3)"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nfcom import J  # noqa: E402
import jysheets as S  # noqa: E402

grid, snap, rec, draw, BG = S.grid, S.snap, S.rec, S.draw, S.BG
NEW = [0x0A, 0x11, 0x12, 0x13, 0x14, 0x15, 0x16, 0x0F, 0x03, 0x04, 0x09, 0x19]


def the_map(out, pal):
    x0, y0, x1, y1 = 256, 256, 1792, 1024
    w = J.world("front")[0][y0:y1, x0:x1].copy()
    cells = J.cells()
    put = {}
    for name in ("n5n", "n5q", "n5p"):                    # what does not move, at its world place, from the runs' sprite lists
        run = J.Run(name)
        for t in range(1, max(run.ticks), 5):
            if t not in run.ticks or t not in run.own or t not in run.trace:
                continue
            cx, cy, ent = run.ticks[t]
            objs = run.trace[t]["objs"]
            for code, pl, fx, fy, x, y, i, ow in J.spr_cells(ent, run.own[t][1]):
                if not ow:
                    continue
                o = objs.get(int(ow[1:])) if ow[0] == "o" else None
                if o and o["type"] in (0x0A, 0x15) or ow[0] == "c" and t < 60:
                    put[(x + cx, y + cy, code, pl, fx, fy)] = 1
    for x, y, code, pl, fx, fy in put:
        p = J.V.cell_pens(cells, code, fx, fy)
        a = w[max(0, y - y0):y - y0 + 16, max(0, x - x0):x - x0 + 16]
        if a.shape == (16, 16):
            a[p > 0] = 256 + pl * 16 + p[p > 0].astype(np.int64)
    im = Image.fromarray(np.where((w >= 0)[..., None], pal[np.maximum(w, 0)], np.array(BG)).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for x in range(0, x1 - x0, 128):
        d.text((x + 3, 0), f"x {x0 + x}", fill=(255, 255, 0))
    for y in range(0, y1 - y0, 64):
        d.text((0, y + 10), f"y {y0 + y}", fill=(255, 255, 0))
    rows = {}
    import jyobjs
    for r, (t, v, x, y) in {**jyobjs.records(J.Run("n5q")), **jyobjs.records(J.Run("n5n"))}.items():
        rows.setdefault((x, y), []).append(f"{r}:{t:02X}")
    for (x, y), v in rows.items():
        if x0 <= x < x1 and y0 <= y < y1:
            d.line([(x - x0 - 2, y - y0), (x - x0 + 2, y - y0)], fill=(255, 0, 255))
            for k, s in enumerate(v[:4]):
                d.text((x - x0 - 10, y - y0 - 60 - 9 * k), s, fill=(255, 120, 255))
    im.save(out / "1_map.png")
    print(f"1_map.png: {im.width} x {im.height}")


def stretches(out):
    pics = []
    for name, stop in (("n5n", 3760), ("n5q", 2440)):
        tr = J.Run(name).trace
        last = (-99, -99)
        for t in range(20, stop, 20):
            q = tr.get(t)
            if q and (abs(q["cx"] - last[0]) >= 60 or abs(q["cy"] - last[1]) >= 40):
                pics.append((f"{name} t {t} camera {q['cx']}, {q['cy']}", snap(name, t)))
                last = (q["cx"], q["cy"])
    grid(pics, out / "1_stretches.png", 8)


def objects(out, pal, npz):
    z = np.load(npz)
    by = {}
    for k, v in zip(z["keys"], z["pics"]):
        k = json.loads(str(k))
        by.setdefault((k[0], k[1]), []).append((k[2:], [tuple(q) for q in json.loads(str(v))]))
    pics = []
    for t in NEW:
        seen = set()
        for k, pc in sorted(by.get(("o", t), []), key=lambda e: (e[0][0], e[0][2], e[0][1])):
            frame, w13, face, gun, p0 = k
            sig = tuple(sorted((q[0], q[1], q[2], q[3], q[4] - pc[0][4], q[5] - pc[0][5]) for q in pc))
            if sig in seen:
                continue
            seen.add(sig)
            fl = " flash" if all(q[1] == 15 for q in pc) else ""
            pics.append((f"${t:02X} f{frame}{' L' if face else ' R'}{' gun ' + str(gun) if gun else ''}{fl}", draw(pc, pal)))
    for i in range(0, len(pics), 60):
        part = sorted(pics[i:i + 60], key=lambda p: p[1].height)
        grid(part, out / f"2_objects_{i // 60 + 1}.png", 9)
    sol = [(f"solid ${t:X}", draw(pc, pal)) for (k0, t), lst in sorted(by.items(), key=lambda e: str(e[0])) if k0 == "c" for k, pc in lst]
    grid(sol, out / "2_solids.png", 8)
    pics = []
    for run, a, b in (("n5c", 840, 1040), ("n5c", 1740, 1960), ("n5d4", 780, 920)):
        tr = J.Run(run).trace
        for t in range(a, b + 1, 20):
            q = tr.get(t)
            if q:
                x, y = q["x"] - q["cx"], q["y"] - q["cy"] - 8
                pics.append((f"{run} t {t} st {q['st']}", snap(run, t).crop((x - 80, y - 88, x + 80, y + 16)).resize((320, 208), 0)))
    grid(pics, out / "2_held.png", 6)


def crane(out):
    pics = [(f"n5n t {t}", snap("n5n", t)) for t in list(range(3740, 4480, 20)) + [4480, 4500, 4520, 4540, 4560, 4580, 4600, 4700, 4800, 4860]]
    pics += [(f"n5q t {t}", snap("n5q", t)) for t in range(2500, 3600, 60)]
    pics += [(f"n5kl t {t}", snap("n5kl", t)) for t in range(4400, 4600, 20)]
    pics += [(f"n5kr t {t}", snap("n5kr", t)) for t in list(range(3840, 3940, 20)) + list(range(4740, 4920, 20))]
    pics += [(f"n5ku t {t}", snap("n5ku", t)) for t in range(3900, 4100, 40)]
    pics += [(f"n5x t {t}", snap("n5x", t)) for t in range(2420, 2560, 20)]
    grid(pics, out / "3_crane.png", 10)


def deaths(out):
    pics = []
    for run in ("n5d1", "n5d2", "n5d3", "n5d4", "n5d5", "n5d7"):
        d = int((J.RUNS / run / "run.log").read_text().split("dying at tick ")[1].split("frame ")[1].split()[0])
        for o in (0, 4, 8, 12, 16, 20, 24, 28, 34, 60, 230, 300, 360, 430, 460, 480, 496, 510, 530, 556):
            pics.append((f"{run} death +{o}", rec(run, d + o)))
    d = 8121
    for o in (0, 8, 16, 24, 34, 60, 223, 230, 400, 1000, 1500, 1592, 1600, 1660, 1780, 1810, 1830, 1850, 1870, 1920):
        pics.append((f"n5d6 death +{o}", rec("n5d6", d + o)))
    grid(pics, out / "4_deaths.png", 10)
    g = sorted(int(p.stem[1:]) for p in (J.RUNS / "n5go/snap/rec").glob("f*.png"))
    a = g[0]
    pics = [(f"n5go frame {f}", rec("n5go", f)) for f in [a, a + 40] + list(range(a + 60, g[-1] + 1, max(1, (g[-1] - a - 60) // 37)))]
    grid(pics, out / "4_game_over.png", 10)


def texts(out):
    def changes(run, a, b, n):
        g = [f for f in sorted(int(p.stem[1:]) for p in (J.RUNS / run / "snap/rec").glob("f*.png")) if a <= f <= b]
        step = max(1, len(g) // n)
        return [(f"{run} frame {f}", rec(run, f)) for f in g[::step]]
    pics = changes("n5r", 8400, 9757, 45) + changes("n5e", 9540, 10899, 54)
    grid(pics, out / "5_texts.png", 9)


def crowds(out):
    w = json.load(open(J.OUT / "lines.json"))["worst"]
    pics = []
    for title, rows in w.items():
        for r in rows[:10]:
            t = int(round(r["tick"] / 20)) * 20
            p = J.RUNS / r["run"] / f"snap/t{t:05d}.png"
            if p.exists():
                im = Image.open(p).convert("RGB")
                if r["line"] is not None:
                    ImageDraw.Draw(im).line([(0, r["line"] + 28), (6, r["line"] + 28)], fill=(255, 0, 255))
                pics.append((f"{r['run']} t {t}: {r['n']} {r['stretch']}" + (f" line {r['line']}" if r["line"] is not None else " picture"), im))
    grid(pics, out / "6_crowds.png", 8)


def alive(out):
    pics = [(f"n5y t {t}", snap("n5y", t)) for t in list(range(2260, 2680, 20)) + [2700, 2760, 2900, 3000]]
    pics += [(f"n5f t {t}", snap("n5f", t)) for t in range(2480, 2560, 20)]
    pics += [(f"n5z t {t}", snap("n5z", t)) for t in range(2720, 3020, 20)]
    pics += [(f"n5b3 t {t}", snap("n5b3", t)) for t in (2100, 2120, 2180, 2260, 2280, 2340, 2360, 2400)]
    grid(pics, out / "7_roof_alive.png", 10)


def main(argv):
    if len(argv) < 3:
        sys.exit(__doc__)
    out = Path(argv[2])
    out.mkdir(parents=True, exist_ok=True)
    pal = J.Run("n5n").pal
    want = argv[3:] or list("1234567")
    if "1" in want:
        the_map(out, pal)
        stretches(out)
    if "2" in want:
        objects(out, pal, argv[1])
    if "3" in want:
        crane(out)
    if "4" in want:
        deaths(out)
    if "5" in want:
        texts(out)
    if "6" in want:
        crowds(out)
    if "7" in want:
        alive(out)


if __name__ == "__main__":
    main(sys.argv)
