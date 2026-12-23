#!/usr/bin/env python3
"""ocsheets.py: the sheets for the eye of step oc1's survey of map 6 (2026-12-23), after om1's omsheets.py.

    ocsheets.py OBJS.npz OUTDIR [1 2 3 4 5 6 7 8]     (the groups wanted; all without)

1_map.png          the building (the front layer) in two halves, with the cages at their feet, the lasers, the spikes, the bars, the
                   turrets, the solids and the spawn places drawn in
1_stretches.png    MAME's pictures along the clear and the quiet way, by the camera's place
2_objects_N.png    the round's own types, each frame the runs showed, 2 x, from the captured sprite lists (jyobjs.py's OBJS.npz);
                   2_solids.png
3_robots_frames.png  both robots' eight frames from the arcade's tables, both facings, $2C's with its three guns
3_robots.png       their coming, the fight, their ends, off the top floor and back
4_deaths.png       each death from the hit to the new life; 4_game_over.png
5_texts.png        round 7's last text to round 8's opening; the clear to round 9's opening
6_crowds.png       the moments with the most sprites on a line (oclines.py's)
7_colours.png      each floor and the fight: MAME's colours above, one bank of 15 for the scenery with the lasers, the spikes, the
                   turrets and the cages below (in the fight: the top floor in a bank, the robots in 8 entries of their own)
8_depth.png        who stands before whom, at the moments with the most hidden (ocdepth.py's)"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from occom import BOSSES, J, L  # noqa: E402
import jysheets as S  # noqa: E402

grid, snap, rec, draw, BG = S.grid, S.snap, S.rec, S.draw, S.BG
NEW = [0x17, 0x18, 0x11, 0x1F, 0x1C, 0x02, 0x01, 0x2B, 0x0F, 0x1D, 0x1E, 0x0E]


def the_map(out, pal):
    x0, y0, x1, y1 = 256, 256, 768, 1280
    w = J.world("front")[0][y0:y1, x0:x1].copy()
    cells, put = J.cells(), {}
    for name in ("n8n", "n8q", "n8p"):                    # what does not move, at its world place, from the runs' sprite lists
        run = J.Run(name)
        for t in range(1, max(run.ticks), 5):
            if t not in run.ticks or t not in run.own or t not in run.trace:
                continue
            cx, cy, ent = run.ticks[t]
            objs = run.trace[t]["objs"]
            for code, pl, fx, fy, x, y, i, ow in J.spr_cells(ent, run.own[t][1]):
                o = objs.get(int(ow[1:])) if ow and ow[0] == "o" else None
                if o and not o["dying"] and (o["type"] == 0x17 and o["frame"] == 3 or o["type"] == 0x18 and o["frame"] == 3 or o["type"] == 0x11 and o["frame"] == 1 or o["type"] == 0x1F and o["frame"] == 1) \
                        or ow and ow[0] == "c" and not o:
                    if -16 < y < 256 and -16 < x < 256:
                        put[(x + cx, y + cy, code, pl, fx, fy)] = 1
    for x, y, code, pl, fx, fy in put:
        p = J.V.cell_pens(cells, code, fx, fy)
        a = w[max(0, y - y0):max(0, y - y0 + 16), max(0, x - x0):x - x0 + 16]
        if a.shape == (16, 16):
            a[p > 0] = 256 + pl * 16 + p[p > 0].astype(np.int64)
    im = Image.fromarray(np.where((w >= 0)[..., None], pal[np.maximum(w, 0)], np.array(BG)).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for x in range(0, x1 - x0, 128):
        d.line([(x, 0), (x, y1 - y0)], fill=(90, 90, 0))
    for y in range(0, y1 - y0, 128):
        d.line([(0, y), (x1 - x0, y)], fill=(90, 90, 0))
        for x in (0, 256):
            d.text((x + 2, y + 1), f"{x0 + x},{y0 + y}", fill=(255, 255, 0))
    for y, n in ((1248, "1F"), (1136, "2F"), (1008, "3F"), (880, "4F"), (752, "5F"), (624, "6F"), (480, "7F")):
        d.text((240, y - y0 - 12), f"{n} y {y}", fill=(0, 255, 255))
    import jyobjs
    rows = {}
    for r, (t, v, x, y) in {**jyobjs.records(J.Run("n8q")), **jyobjs.records(J.Run("n8n"))}.items():
        rows.setdefault((x, y), []).append(f"{r}:{t:02X}")
    for (x, y), v in rows.items():
        if x0 - 40 <= x < x1 + 40 and y0 <= y < y1:
            q = min(max(x - x0, 4), x1 - x0 - 30)
            d.line([(q - 2, y - y0), (q + 2, y - y0)], fill=(255, 0, 255))
            for k, z in enumerate(v[:4]):
                d.text((q - 12, y - y0 - 22 - 9 * k), z, fill=(255, 120, 255))
    two = Image.new("RGB", (1032, 512), BG)
    two.paste(im.crop((0, 512, 512, 1024)), (0, 0))
    two.paste(im.crop((0, 0, 512, 512)), (520, 0))
    two.save(out / "1_map.png")
    print(f"1_map.png: {two.width} x {two.height}")


def stretches(out):
    pics = []
    for name in ("n8n", "n8q"):
        tr = J.Run(name).trace
        last = (-99, -99)
        for t in range(20, max(tr), 20):
            q = tr.get(t)
            if q and abs(q["cx"] - last[0]) + abs(q["cy"] - last[1]) >= 90:
                pics.append((f"{name} t {t} ({q['cx']},{q['cy']}) {L.stretch(q)}", snap(name, t)))
                last = q["cx"], q["cy"]
    grid(pics, out / "1_stretches.png", 10)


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


def robots(out, pal):
    import ocboss
    body, gun, at = ocboss.frames()
    arms = ocboss.armed(body, gun, at, (1, 1), True)
    pics = []
    for what, p in [(f"$2A f{f} {'L' if k else 'R'}", body[0x2A, f, k]) for k in (0, 1) for f in range(1, 9)] + [(f"$2C f{f} g{g} {'L' if k else 'R'}", arms[f, g, k])
                                                                                                                for k in (0, 1) for g in (1, 2, 3) for f in range(1, 9)]:
        p = p[ocboss.AY - 118:ocboss.AY + 2, ocboss.AX - 72:ocboss.AX + 72]
        pics.append((what, Image.fromarray(np.where((p > 0)[..., None], pal[272 + p.astype(int)], np.array(BG)).astype(np.uint8))))
    grid(pics, out / "3_robots_frames.png", 8)
    pics = [(f"n8n t {t}", snap("n8n", t)) for t in list(range(3440, 3940, 20)) + list(range(4260, 4660, 40))]
    pics += [(f"n8q t {t}", snap("n8q", t)) for t in range(2380, 2680, 20)]
    pics += [(f"n8f t {t}", snap("n8f", t)) for t in list(range(2700, 4300, 100)) + list(range(4400, 5400, 100))]
    pics += [(f"n8x t {t}", snap("n8x", t)) for t in range(2680, 2900, 20)]
    grid(pics, out / "3_robots.png", 10)


def deaths(out):
    pics = []
    for run, d in (("n8d1", 1673), ("n8d2", 1077), ("n8d3", 705), ("n8d4", 2207), ("n8d5", 6169), ("n8d6", 1047)):
        for o in (-8, 0, 4, 8, 12, 16, 20, 24, 28, 34, 60, 200, 230, 300, 360, 430, 460, 480, 484, 500):
            have = [int(p.stem[1:]) for p in (J.RUNS / run / "snap/rec").glob("f*.png")]
            if min(have) <= d + o <= max(have) + 8:
                pics.append((f"{run} death +{o}", rec(run, d + o)))
    grid(pics, out / "4_deaths.png", 10)
    g = sorted(int(p.stem[1:]) for p in (J.RUNS / "n8go/snap/rec").glob("f*.png"))
    grid([(f"n8go frame {f}", rec("n8go", f)) for f in g[::max(1, len(g) // 30)]], out / "4_game_over.png", 10)


def texts(out):
    def changes(run, a, b, n):
        g = [f for f in sorted(int(p.stem[1:]) for p in (J.RUNS / run / "snap/rec").glob("f*.png")) if a <= f <= b]
        step = max(1, len(g) // n)
        return [(f"{run} frame {f}", rec(run, f)) for f in g[::step]]
    grid(changes("n8i", 5040, 6100, 60) + changes("n8e", 9300, 10500, 60), out / "5_texts.png", 12)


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
    walk, top = fit("the whole building with the lasers, the spikes, the turrets and the cages"), fit("the top floor with the cages")
    ra, rc = fit("$2A alone, 8 entries"), fit("$2C alone, 7 entries")
    pics, low = [], []
    for name, t in (("n8q", 200), ("n8q", 460), ("n8q", 720), ("n8q", 1180), ("n8q", 1500), ("n8q", 1960), ("n8n", 3380), ("n8n", 3740), ("n8q", 2560), ("n8f", 3900)):
        run = J.Run(name)
        tr = run.trace[t]
        top_floor = tr["y"] <= 488
        shown, lut = top if top_floor else walk
        fi = run.first_frame(t)
        pic, org = J.picture(run, fi, t, run.text(t // 20 * 20))
        a = J.rgb(pic, pal)
        who, only = np.zeros(pic.shape, np.int64), np.full(pic.shape, -1, np.int64)
        for q in J.spr_cells(run.ticks[t][2], run.own[t][1]):
            o = tr["objs"].get(int(q[7][1:])) if q[7] and q[7][0] == "o" else None
            hit = np.full(pic.shape, -1, np.int64)
            J.put_cells(hit, [q[:6]])
            ty = o["type"] if o else 1 if q[7] == "l" else 0
            who[hit >= 0] = {1: 1, 0x17: 1, 0x18: 1, 0x1F: 0 if top_floor else 1, 0x2A: 2, 0x2C: 3}.get(ty if o or q[7] == "l" else 0, 0)
            only[hit >= 0] = hit[hit >= 0]
        b = a.copy()
        for sel, (s1, l1) in ((org <= 1, (shown, lut)), ((org == 2) & (only == pic) & (who == 1), (shown, lut)), ((org == 2) & (only == pic) & (who == 2), ra), ((org == 2) & (only == pic) & (who == 3), rc)):
            at = np.where(sel, l1[np.maximum(pic, 0)], -1)
            b = np.where((at >= 0)[..., None], s1[np.maximum(at, 0)], b).astype(np.uint8)
        pics.append((f"{name} t {t}: the arcade's", Image.fromarray(a)))
        low.append((f"{name} t {t}: one bank of 15", Image.fromarray(b)))
    rows = []
    for i in range(0, len(pics), 5):
        rows += pics[i:i + 5] + low[i:i + 5]
    grid(rows, out / "7_colours.png", 5)


def depth(out):
    pics = []
    pairs = json.load(open(J.OUT / "depth.json"))["pairs"]
    who = ("laser $18", "spike $17", "lift", "bar $11", "boss $2A", "ED-209 $2C", "turret $1F", "robot $1C")
    want = [(k, v) for k, v in pairs.items() if any(q in k for q in who) and "dying" not in k and v[1] >= 40]
    for k, (n, most, (name, t), total) in sorted(want, key=lambda e: -e[1][0])[:48]:
        run = J.Run(name)
        fi = run.first_frame(t)
        pic, _ = J.picture(run, fi, t, run.text(t // 20 * 20))
        pics.append((f"{k}: {name} {t}", Image.fromarray(J.rgb(pic, run.pal))))
    if pics:
        grid(pics, out / "8_depth.png", 10)


def main(argv):
    if len(argv) < 3:
        sys.exit(__doc__)
    out = Path(argv[2])
    out.mkdir(parents=True, exist_ok=True)
    pal = J.Run("n8n").pal
    want = argv[3:] or list("12345678")
    if "1" in want:
        the_map(out, pal)
        stretches(out)
    if "2" in want:
        objects(out, pal, argv[1])
    if "3" in want:
        robots(out, pal)
    if "4" in want:
        deaths(out)
    if "5" in want:
        texts(out)
    if "6" in want:
        crowds(out)
    if "7" in want:
        colours(out, pal)
    if "8" in want:
        depth(out)


if __name__ == "__main__":
    main(sys.argv)
