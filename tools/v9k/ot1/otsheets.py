#!/usr/bin/env python3
"""otsheets.py: the sheets for the eye of step ot1's survey of map 7 (2026-12-23), after oc1's ocsheets.py.

    otsheets.py OBJS.npz OUTDIR [1 2 3 4 5 6 7 8]     (the groups wanted; all without)

1_map.png          the tower: the shaft in three pieces, the top row with the skyline behind its panes as at camera x 515, with the cages at
                   their feet, the beams, the spike, the bar, the turrets, the solids and the spawn places drawn in
1_stretches.png    MAME's pictures along the clear and the quiet way, by the camera's place
2_objects_N.png    the round's own types, each frame the runs showed, 2 x, from the captured sprite lists (jyobjs.py's OBJS.npz);
                   2_solids.png
3_ed209_frames.png $25's eight frames from the arcade's tables, both facings, with its three guns
3_fight.png        its coming, the fight, the missiles, its end; 3_rescue.png  the run to camera 768, the kidnapper, his end, the talk
4_deaths_N.png     each death from the hit to the new life; 4_game_over.png
5_texts.png        round 8's last text to round 9's opening; 5_end.png  the kidnapper's death to the ending's first picture
6_crowds.png       the moments with the most sprites on a line (otlines.py's)
7_colours.png      floors, the walk, the fight, the rescue: MAME's colours above, below one bank of 15 for the scenery with its beams, spike,
                   turrets and cages, $25 in 15 entries of its own, the kidnapper and the president in one bank
8_depth.png        who stands before whom, at the moments with the most hidden (ocdepth.py's)"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import otcom as O  # noqa: E402
import jysheets as S  # noqa: E402

J, L = O.J, O.L
grid, snap, rec, draw, BG = S.grid, S.snap, S.rec, S.draw, S.BG
OWN = [0x26, 0x27, 0x28, 0x18, 0x17, 0x11, 0x1F, 0x1C, 0x1D, 0x1E, 0x02, 0x01, 0x0E]
FLOORS = ((1760, "F1"), (1648, "F2"), (1520, "F3"), (1392, "F4"), (1264, "F5"), (1136, "LL"), (1008, "LL"), (880, "LL"), (752, "F6"), (624, "F7"), (480, "TR"))


def the_map(out, pal):
    x0, y0, x1, y1 = 256, 256, 1024, 1792
    front, back = O._world("front")[0], O._world("back")[0]
    w = front[y0:y1, x0:x1].copy()
    top = w[:256]                                              # the top row: the skyline behind it, as it stands at camera x 515
    sky = np.full_like(top, -1)
    sky[:, 194:] = back[256:512, 256 + 0:256 + 768 - 194]
    top[:] = np.where(top < 0, sky, top)
    cells, put = J.cells(), {}
    for name in ("n9n", "n9q", "n9t"):                         # what does not move, at its world place, from the runs' sprite lists
        run = J.Run(name)
        for t in range(1, max(run.ticks), 5):
            if t not in run.ticks or t not in run.own or t not in run.trace:
                continue
            cx, cy, ent = run.ticks[t]
            objs = run.trace[t]["objs"]
            for code, pl, fx, fy, x, y, i, ow in J.spr_cells(ent, run.own[t][1]):
                o = objs.get(int(ow[1:])) if ow and ow[0] == "o" else None
                still = o and not o["dying"] and (o["type"], o["frame"]) in ((0x17, 3), (0x18, 3), (0x11, 1), (0x1F, 1))
                if (still or ow and ow[0] == "c") and -16 < y < 256 and -16 < x < 256:
                    put[(x + cx, y + cy, code, pl, fx, fy)] = 1
    for x, y, code, pl, fx, fy in put:
        p = J.V.cell_pens(cells, code, fx, fy)
        a = w[max(0, y - y0):max(0, y - y0 + 16), max(0, x - x0):x - x0 + 16]
        if a.shape == (16, 16):
            a[p > 0] = 256 + pl * 16 + p[p > 0].astype(np.int64)
    im = Image.fromarray(np.where((w >= 0)[..., None], pal[np.maximum(w, 0)], np.array(BG)).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for y in range(0, y1 - y0, 128):
        d.line([(0, y), (x1 - x0 if y < 256 else 256, y)], fill=(90, 90, 0))
        d.text((2, y + 1), f"{x0},{y0 + y}", fill=(255, 255, 0))
    for x in range(0, x1 - x0, 128):
        d.line([(x, 0), (x, 256 if x > 256 else y1 - y0)], fill=(90, 90, 0))
    for y, n in FLOORS:
        d.text((200, y - y0 - 12), f"{n} y {y}", fill=(0, 255, 255))
    import jyobjs
    rows = {}
    for r, (t, v, x, y) in {**jyobjs.records(J.Run("n9q")), **jyobjs.records(J.Run("n9n"))}.items():
        rows.setdefault((x, y), []).append(f"{r}:{t:02X}")
    for (x, y), v in rows.items():
        q = min(max(x - x0, 4), x1 - x0 - 30)
        d.line([(q - 2, y - y0), (q + 2, y - y0)], fill=(255, 0, 255))
        for k, z in enumerate(v[:4]):
            d.text((q - 12, y - y0 - 22 - 9 * k), z, fill=(255, 120, 255))
    sheet = Image.new("RGB", (3 * 264, 256 + 8 + 432), BG)
    sheet.paste(im.crop((0, 0, 768, 256)), (0, 0))
    for k in range(3):
        sheet.paste(im.crop((0, 256 + 427 * k, 256, 256 + 427 * (k + 1))), (264 * k, 264))
    sheet.save(out / "1_map.png")
    print(f"1_map.png: {sheet.width} x {sheet.height}")


def stretches(out):
    pics = []
    for name in ("n9n", "n9q"):
        tr = J.Run(name).trace
        last = (-99, -99)
        for t in range(20, max(tr), 20):
            q = tr.get(t)
            if q and abs(q["cx"] - last[0]) + abs(q["cy"] - last[1]) >= 60:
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
    for t in OWN:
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
        grid(sorted(pics[i:i + 72], key=lambda p: p[1].height), out / f"2_objects_{i // 72 + 1}.png", 12)
    sol = [(f"{k0} ${t:X}", draw(pc, pal)) for (k0, t), lst in sorted(by.items(), key=lambda e: str(e[0])) if k0 in "cp" for k, pc in lst]
    grid(sol, out / "2_solids.png", 12)


def snaps(run, ticks):
    return [(f"{run} t {t}", snap(run, t)) for t in ticks]


def fight(out, pal):
    B = O.oc1("ocboss")
    import otboss
    body = otboss.bodies(otboss.POD)
    _, gun, at = B.frames()
    arms = B.armed({(0x2C,) + k: v for k, v in body.items()}, gun, at, (1, 1), True)
    pics = []
    for what, p in [(f"$25 f{f} {'L' if k else 'R'} no gun", body[f, k]) for k in (0, 1) for f in range(1, 9)] + \
            [(f"$25 f{f} g{g} {'L' if k else 'R'}", arms[f, g, k]) for k in (0, 1) for g in (1, 2, 3) for f in range(1, 9)]:
        p = p[B.AY - 122:B.AY + 4, B.AX - 72:B.AX + 72]
        pics.append((what, Image.fromarray(np.where((p > 0)[..., None], pal[272 + p.astype(int)], np.array(BG)).astype(np.uint8))))
    grid(pics, out / "3_ed209_frames.png", 8)
    grid(snaps("n9n", list(range(2000, 2100, 20)) + list(range(2100, 2460, 40)) + list(range(2460, 2600, 20)))
         + snaps("n9q", range(1980, 2480, 20)) + snaps("n9f", list(range(1700, 4600, 100)) + list(range(6000, 6440, 40))), out / "3_fight.png", 10)
    grid(snaps("n9n", list(range(2580, 2980, 20)) + list(range(2980, 3200, 40))) + snaps("n9k", range(1680, 2700, 40)) + snaps("n9kb", list(range(2180, 2420, 20))), out / "3_rescue.png", 10)


DEATHS = (("n9d1", 1008), ("n9d2", 2464), ("n9d3", 826), ("n9d4", 2044), ("n9d5", 4204), ("n9d6", 4162), ("n9d7", 4616), ("n9d8", 1180), ("n9d9", 4138), ("n9d10", 4602))


def deaths(out):
    for n, part in enumerate((DEATHS[:5], DEATHS[5:]), 1):
        pics = []
        for run, d in part:
            have = [int(p.stem[1:]) for p in (J.RUNS / run / "snap/rec").glob("f*.png")]
            for o in (-8, 0, 4, 8, 12, 16, 20, 24, 28, 34, 60, 200, 230, 300, 360, 430, 460, 480, 484, 500):
                if min(have) <= d + o <= max(have) + 8:
                    pics.append((f"{run} death +{o}", rec(run, d + o)))
        grid(pics, out / f"4_deaths_{n}.png", 10)
    g = sorted(int(p.stem[1:]) for p in (J.RUNS / "n9go/snap/rec").glob("f*.png"))
    grid([(f"n9go frame {f}", rec("n9go", f)) for f in g[::max(1, len(g) // 30)]], out / "4_game_over.png", 10)


def texts(out):
    def changes(run, a, b, n):
        g = [f for f in sorted(int(p.stem[1:]) for p in (J.RUNS / run / "snap/rec").glob("f*.png")) if a <= f <= b]
        return [(f"{run} frame {f}", rec(run, f)) for f in g[::max(1, len(g) // n)]]
    grid(changes("n9i", 9300, 10900, 60), out / "5_texts.png", 10)
    grid([(f"n9e frame {f}", rec("n9e", f)) for f in list(range(6856, 6960, 8)) + list(range(7040, 7240, 16)) + list(range(7240, 7700, 24)) + list(range(7698, 7800, 3))], out / "5_end.png", 10)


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
    shaft, walk, duel, last = (fit(n) for n in ("the shaft with the beams, the spike, the turrets and the cages", "the top row's walk with the skyline",
                                                "the fight with the skyline", "the rescue with the skyline"))
    ed, two = fit("$25 alone, 15 entries"), fit("the kidnapper and the president in one bank of 15")
    pics, low = [], []
    for name, t in (("n9q", 100), ("n9q", 240), ("n9q", 340), ("n9q", 480), ("n9q", 700), ("n9n", 1300), ("n9n", 1500), ("n9n", 1900), ("n9q", 2040), ("n9n", 2200), ("n9n", 2660), ("n9n", 2780)):
        run = J.Run(name)
        tr = run.trace[t]
        s = L.stretch(tr)
        shown, lut = {"TR": walk, "P": duel, "E": duel, "X": last if tr["cx"] > 640 else duel, "K": last, "T": last}.get(s, shaft)
        pic, org = J.picture(run, run.first_frame(t), t, run.text(t // 20 * 20))
        a = J.rgb(pic, pal)
        who, only = np.zeros(pic.shape, np.int64), np.full(pic.shape, -1, np.int64)
        for q in J.spr_cells(run.ticks[t][2], run.own[t][1]):
            o = tr["objs"].get(int(q[7][1:])) if q[7] and q[7][0] == "o" else None
            hit = np.full(pic.shape, -1, np.int64)
            J.put_cells(hit, [q[:6]])
            ty = o["type"] if o else q[7]
            own = {0x25: 2, 0x27: 3, 0x28: 3}.get(ty, 0)
            who[hit >= 0] = own or int(shown is shaft[0] and ty in ("l", 0x17, 0x18, 0x1F))
            only[hit >= 0] = hit[hit >= 0]
        b = a.copy()
        for sel, (s1, l1) in ((org <= 1, (shown, lut)), ((org == 2) & (only == pic) & (who == 1), (shown, lut)), ((org == 2) & (only == pic) & (who == 2), ed), ((org == 2) & (only == pic) & (who == 3), two)):
            at = np.where(sel, l1[np.maximum(pic, 0)], -1)
            b = np.where((at >= 0)[..., None], s1[np.maximum(at, 0)], b).astype(np.uint8)
        pics.append((f"{name} t {t}: the arcade's", Image.fromarray(a)))
        low.append((f"{name} t {t}: banks of 15", Image.fromarray(b)))
    rows = []
    for i in range(0, len(pics), 6):
        rows += pics[i:i + 6] + low[i:i + 6]
    grid(rows, out / "7_colours.png", 6)


def depth(out):
    pics = []
    pairs = json.load(open(J.OUT / "depth.json"))["pairs"]
    who = ("laser $18", "spike $17", "lift", "bar $11", "ED-209 $25", "missile $26", "kidnapper $27", "president $28", "turret $1F")
    want = [(k, v) for k, v in pairs.items() if any(q in k for q in who) and "dying" not in k and v[1] >= 40]
    for k, (n, most, (name, t), total) in sorted(want, key=lambda e: -e[1][0])[:50]:
        run = J.Run(name)
        pic, _ = J.picture(run, run.first_frame(t), t, run.text(t // 20 * 20))
        pics.append((f"{k}: {name} {t}", Image.fromarray(J.rgb(pic, run.pal))))
    grid(pics, out / "8_depth.png", 10)


def main(argv):
    if len(argv) < 3:
        sys.exit(__doc__)
    out = Path(argv[2])
    out.mkdir(parents=True, exist_ok=True)
    pal = J.Run("n9n").pal
    want = argv[3:] or list("12345678")
    for k, f in (("1", lambda: (the_map(out, pal), stretches(out))), ("2", lambda: objects(out, pal, argv[1])), ("3", lambda: fight(out, pal)), ("4", lambda: deaths(out)),
                 ("5", lambda: texts(out)), ("6", lambda: crowds(out)), ("7", lambda: colours(out, pal)), ("8", lambda: depth(out))):
        if k in want:
            f()


if __name__ == "__main__":
    main(sys.argv)
