#!/usr/bin/env python3
"""omsheets.py: the sheets for the eye of step om1's survey of map 5 (2026-12-22), after nf1's nfsheets.py.

    omsheets.py OBJS.npz OUTDIR [1 2 3 4 5 6 7]     (the groups wanted; all without)

1_map.png          the front over the back at the camera's first place, with the flights, the spikes, $1B, the car, the solids and the
                   spawn places drawn in
1_stretches.png    MAME's pictures along the clear and the quiet way, by the camera's place
2_objects_N.png    the round's own types, each frame the runs showed, 2 x, from the captured sprite lists (jyobjs.py's OBJS.npz);
                   2_solids.png
3_boss_frames.png  the boss's eight frames from the arcade's table, both facings, 2 x
3_boss.png         its fight in the clear walk, the quiet one, its ends at the left and at the right, with everybody alive
4_deaths.png       each death from the hit to GAME OVER, the CONTINUE? screen, the opening after it; 4_game_over.png
5_texts.png        round 6's last text to round 7's opening; the boss's end to round 8's text
6_crowds.png       the moments with the most sprites on a line (omlines.py's)
7_colours.png      places of the walk and of the boss's fight: MAME's colours above, one bank of 15 for both layers below, with the
                   flights, the spikes, $1B and the boss in it (omcolours.py's fits; the other sprites in the arcade's colours)"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from omcom import BOSS, J, L  # noqa: E402
import jysheets as S  # noqa: E402

grid, snap, rec, draw, BG = S.grid, S.snap, S.rec, S.draw, S.BG
NEW = [0x0A, 0x17, 0x1B, 0x1F, 0x1C, 0x19, 0x2B, 0x01, 0x0F, 0x1E, 0x0E]


def the_map(out, pal):
    x0, y0, x1, y1 = 256, 256, 1792, 512
    f, b = J.world("front")[0][y0:y1, x0:x1], J.world("back")[0]
    w = f.copy()
    cols = (np.arange(x1 - x0) >> 2) + (x0 >> 2) + 192                       # the back as it lies where the camera brings each column in
    w = np.where(f >= 0, f, b[y0:y1][:, np.clip(cols + (np.arange(x1 - x0) % 1), 0, b.shape[1] - 1)])
    cells = J.cells()
    put = {}
    for name in ("n7n", "n7q", "n7p"):                    # what does not move, at its world place, from the runs' sprite lists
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
                if o and (o["type"] in (0x0A, 0x1B, 0x19) or o["type"] == 0x17 and o["frame"] == 1) or ow[0] == "c" and t < 60:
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
    for r, (t, v, x, y) in {**jyobjs.records(J.Run("n7q")), **jyobjs.records(J.Run("n7n"))}.items():
        rows.setdefault((x, y), []).append(f"{r}:{t:02X}")
    for (x, y), v in rows.items():
        if x0 <= x < x1 and y0 <= y < y1:
            d.line([(x - x0 - 2, y - y0), (x - x0 + 2, y - y0)], fill=(255, 0, 255))
            for k, s in enumerate(v[:4]):
                d.text((x - x0 - 10, y - y0 - 60 - 9 * k), s, fill=(255, 120, 255))
    top, low = im.crop((0, 0, 768, 256)), im.crop((768, 0, 1536, 256))
    two = Image.new("RGB", (768, 520), BG)
    two.paste(top, (0, 0))
    two.paste(low, (0, 264))
    two.save(out / "1_map.png")
    print(f"1_map.png: {two.width} x {two.height}")


def stretches(out):
    pics = []
    for name in ("n7n", "n7q"):
        tr = J.Run(name).trace
        last = -99
        for t in range(20, max(tr), 20):
            q = tr.get(t)
            if q and abs(q["cx"] - last) >= 56:
                pics.append((f"{name} t {t} camera {q['cx']} {L.stretch(q)}", snap(name, t)))
                last = q["cx"]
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
    for i in range(0, len(pics), 72):
        part = sorted(pics[i:i + 72], key=lambda p: p[1].height)
        grid(part, out / f"2_objects_{i // 72 + 1}.png", 12)
    sol = [(f"{k0} ${t:X}", draw(pc, pal)) for (k0, t), lst in sorted(by.items(), key=lambda e: str(e[0])) if k0 in "cp" for k, pc in lst]
    grid(sol, out / "2_solids.png", 12)


def boss(out, pal):
    import omboss
    pics = []
    for (f, face), (pic, dx, dy) in sorted(omboss.frames().items(), key=lambda e: (e[0][1], e[0][0])):
        im = Image.fromarray(np.where((pic > 0)[..., None], pal[272 + pic.astype(int)], np.array(BG)).astype(np.uint8))
        pics.append((f"frame {f} {'left' if face else 'right'} {pic.shape[1]} x {pic.shape[0]}", im.resize((2 * im.width, 2 * im.height), 0)))
    grid(pics, out / "3_boss_frames.png", 8)
    pics = [(f"n7n t {t}", snap("n7n", t)) for t in range(1560, 2541, 20)]
    pics += [(f"n7q t {t}", snap("n7q", t)) for t in range(800, 1160, 20)]
    pics += [(f"n7kr t {t}", snap("n7kr", t)) for t in list(range(1660, 1740, 20)) + list(range(2180, 2340, 20))]
    pics += [(f"n7x t {t}", snap("n7x", t)) for t in range(1100, 1620, 40)]
    grid(pics, out / "3_boss.png", 10)


def deaths(out):
    pics = []
    for run in ("n7d1", "n7d2", "n7d3", "n7d6"):
        d = int((J.RUNS / run / "run.log").read_text().split("dying at tick ")[1].split("frame ")[1].split()[0])
        for o in (-8, 0, 4, 8, 12, 16, 20, 24, 28, 34, 60, 230, 300, 360, 430, 460, 480, 490, 500, 530):
            pics.append((f"{run} death +{o}", rec(run, d + o)))
    for run in ("n7d4", "n7d5"):                            # with a score for the ranking: its name entry first
        d = int((J.RUNS / run / "run.log").read_text().split("dying at tick ")[1].split("frame ")[1].split()[0])
        for o in (-4, 0, 8, 16, 24, 28, 34, 60, 223, 230, 400, 1000, 1580, 1592, 1600, 1660, 1780, 1840, 1850, 1870):
            pics.append((f"{run} death +{o}", rec(run, d + o)))
    grid(pics, out / "4_deaths.png", 10)
    g = sorted(int(p.stem[1:]) for p in (J.RUNS / "n7go/snap/rec").glob("f*.png"))
    grid([(f"n7go frame {f}", rec("n7go", f)) for f in g[::max(1, len(g) // 30)]], out / "4_game_over.png", 10)


def texts(out):
    def changes(run, a, b, n):
        g = [f for f in sorted(int(p.stem[1:]) for p in (J.RUNS / run / "snap/rec").glob("f*.png")) if a <= f <= b]
        step = max(1, len(g) // n)
        return [(f"{run} frame {f}", rec(run, f)) for f in g[::step]]
    pics = changes("n7i", 3200, 3720, 40) + changes("n7e", 5040, 6400, 50)
    grid(pics, out / "5_texts.png", 10)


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


def colours(out, pal):
    z = np.load(J.OUT / "colours.npz")
    names = [str(n) for n in z["names"]]
    fit = lambda n: (J.V.shown(z[f"bank{names.index(n)}"]), z[f"lut{names.index(n)}"])                        # noqa: E731
    walk, end = fit("the walk with the flights, the spikes and $1B"), fit("the same, the boss's pixels counted four times")
    pics, low = [], []
    for name, t in (("n7n", 40), ("n7q", 300), ("n7n", 640), ("n7q", 460), ("n7n", 1340), ("n7n", 1700), ("n7q", 940), ("n7n", 2160)):
        run = J.Run(name)
        tr = run.trace[t]
        shown, lut = end if tr["cx"] >= 1536 else walk
        fi = run.first_frame(t)
        pic, org = J.picture(run, fi, t, run.text(t // 20 * 20))
        own = [q for q in J.spr_cells(run.ticks[t][2], run.own[t][1])]
        in_bank = {0x0A, 0x17, 0x1B, BOSS}
        mask = np.zeros(pic.shape, bool)                                     # the pixels of the drawn things, in the list's order
        only = np.full(pic.shape, -1, np.int64)
        for q in own:
            o = tr["objs"].get(int(q[7][1:])) if q[7] and q[7][0] == "o" else None
            hit = np.full(pic.shape, -1, np.int64)
            J.put_cells(hit, [q[:6]])
            mask[hit >= 0] = bool(o and o["type"] in in_bank or q[7] and q[7][0] == "c")
            only[hit >= 0] = hit[hit >= 0]
        a = J.rgb(pic, pal)
        sel = (org <= 1) | (org == 2) & mask & (only == pic)
        at = np.where(sel, lut[np.maximum(pic, 0)], -1)
        b = np.where((at >= 0)[..., None], shown[np.maximum(at, 0)], a).astype(np.uint8)
        pics.append((f"{name} t {t}: the arcade's", Image.fromarray(a)))
        low.append((f"{name} t {t}: one bank of 15", Image.fromarray(b)))
    rows = []
    for i in range(0, len(pics), 4):
        rows += pics[i:i + 4] + low[i:i + 4]
    grid(rows, out / "7_colours.png", 4)


def main(argv):
    if len(argv) < 3:
        sys.exit(__doc__)
    out = Path(argv[2])
    out.mkdir(parents=True, exist_ok=True)
    pal = J.Run("n7n").pal
    want = argv[3:] or list("1234567")
    if "1" in want:
        the_map(out, pal)
        stretches(out)
    if "2" in want:
        objects(out, pal, argv[1])
    if "3" in want:
        boss(out, pal)
    if "4" in want:
        deaths(out)
    if "5" in want:
        texts(out)
    if "6" in want:
        crowds(out)
    if "7" in want:
        colours(out, pal)


if __name__ == "__main__":
    main(sys.argv)
