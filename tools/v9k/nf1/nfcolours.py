#!/usr/bin/env python3
"""nfcolours.py: the colours of map 3 (section d of step nf1's survey, 2026-12-19).

    nfcolours.py OBJS.json OUT.json RUN [RUN ...]

Colours are counted at 5 bits a channel (v9conv.to5, the V9990's), on layout A's window (raster lines 36-247), over every third
tick of the runs (jycom.picture: each pixel's layer is known). The scenery is the front layer alone (the back has no block: its
one colour, palette number 768, shows where the front's pen is 0). Printed and kept in OUT.json:
1. by stretch: the walls' colours (in the stretch, in one window at the most, for 99 % of its pixels), the arcade palettes they
   come from, the transparent share, what one bank of 15 loses (v9conv.fit_bank; CIE76 dE weighted by the pixels seen);
2. every colour of the scenery from the top street up (the sky and the roof): the world lines that hold it, the camera's place
   (and the first tick in n5n and n5q) from which it is in view; the colours only the sky has;
3. by stretch: the colours at once on the screen and on one line at the most, by layer, and the sprites' palettes there;
4. by type (jyobjs.py's rows): the palettes, the pens and colours of its cells;
5. the HUD's colours by text row in play.
Beside OUT.json, OUT.npz keeps the pixels seen of every palette number by stretch and layer."""
import collections
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nfcom import J, L  # noqa: E402

V = J.V
R0 = J.WIN0 - J.VIS0
STEP = 3


def fit(pal8, key, w, k):
    i = np.nonzero(w)[0]
    if not len(i):
        return 0, None, np.array([]), np.array([])
    u, inv = np.unique(key[i], return_inverse=True)
    src = np.array([pal8[i][inv == j][0] for j in range(len(u))])
    ww = np.array([w[i][inv == j].sum() for j in range(len(u))], np.float64)
    bank = V.fit_bank(src, ww, k)[0] if len(u) > k else V.to5(src)
    f = V.figures(src, ww, bank[V.nearest(src, bank)])
    return len(u), [f["mean_dE"], f["p95_dE"], f["max_dE"], f["over15_pct"], f["hue_swapped_pct"]], u, ww


def main(argv):
    if len(argv) < 4:
        sys.exit(__doc__)
    objs = json.load(open(argv[1]))
    names = dict(L.STRETCH)
    pal8 = None
    weight = collections.defaultdict(lambda: np.zeros(1024, np.int64))
    most, line, total = {}, {}, collections.Counter()
    sprpal, hud = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter)
    clear = collections.defaultdict(lambda: [0, 0])
    first = {}                                                      # run -> {scenery number: (tick, cx, cy)}
    place = {}                                                      # number -> [least cy.., the camera places with it]
    for name in argv[3:]:
        run = J.Run(name)
        if pal8 is None:
            pal8 = run.pal
            c5 = V.to5(pal8)
            key = (c5[:, 0] << 10 | c5[:, 1] << 5 | c5[:, 2]).astype(np.int64)
        assert (run.pal == pal8).all(), f"{name}'s palette differs"
        ticks = [t for t in sorted(run.ticks) if t >= 45 and t in run.trace and run.trace[t]["t02"] == 0]
        seen_cam = set()
        fst = first.setdefault(name, {})
        for t in sorted(run.trace):
            q = run.trace[t]
            fi = run.first_frame(t)
            if fi is None:
                continue
            cam = (int(run.fx[fi]), int(run.fy[fi]))
            if cam in seen_cam:
                continue
            seen_cam.add(cam)
            for i in np.unique(J.layer_rows("front", cam[0], cam[1], J.WIN0, J.WINH)):
                if i >= 0:
                    fst.setdefault(int(i), (t, cam[0], cam[1]))
                    p = place.setdefault(int(i), [9999, -1, -1])
                    p[0], p[1], p[2] = min(p[0], cam[0]), max(p[1], cam[0]), max(p[2], cam[1])
        for t in ticks[::STEP]:
            fi = run.first_frame(t)
            if fi is None or fi + 1 >= len(run.frames):
                continue
            s = L.stretch(run.trace[t])
            pic, org = J.picture(run, fi, t, run.text(t // 20 * 20))
            kw = key[np.maximum(pic, 0)]
            for r in range(30):
                v = pic[8 * r:8 * r + 8][org[8 * r:8 * r + 8] == 3]
                for i in np.unique(v):
                    hud[r + 1][int(i)] += 1
            n = {"whole": len(np.unique(kw)), "text": len(np.unique(kw[org == 3]))}
            pic, org, k = pic[R0:R0 + J.WINH], org[R0:R0 + J.WINH], kw[R0:R0 + J.WINH]
            f = J.layer_rows("front", int(run.fx[fi]), int(run.fy[fi]), J.WIN0, J.WINH)
            clear[s][0] += int((f < 0).sum())
            clear[s][1] += f.size
            weight[s, "front"] += np.bincount(f[f >= 0], minlength=1024)
            weight[s, "sprites"] += np.bincount(pic[org == 2], minlength=1024)
            n.update({"scenery": len(np.unique(k[org <= 1])), "sprites": len(np.unique(k[org == 2])), "all": len(np.unique(k))})
            for lay, v in n.items():
                if v > most.get((s, lay), (0,))[0]:
                    most[s, lay] = (v, name, t)
            for p in np.unique(pic[org == 2] - 256 >> 4):
                sprpal[s][int(p)] += 1
            total[s] += 1
            ks = np.sort(k, 1)
            ln = 1 + (np.diff(ks, axis=1) != 0).sum(1)
            i = int(ln.argmax())
            if ln[i] > line.get(s, (0,))[0]:
                line[s] = (int(ln[i]), name, t, i)
    rep = {"scenery": {}, "sky": [], "screen": {}, "types": {}, "hud": {}}
    print("== 1. The walls by stretch (colours at 5 bits; the window = layout A)")
    print("stretch | transparent (the back's one colour, number 768 = %s at 5 bits) | colours in the stretch / in one window | for 99 %% of its pixels | "
          "arcade palettes of the front | one bank of 15: mean dE / 95th centile / worst / %% over dE 15 / %% hue swapped" % (c5[768].tolist(),))
    order = [s for s, _ in L.STRETCH if (s, "front") in weight]
    for s in order + ["*"]:
        w = weight[s, "front"] if s != "*" else sum(weight[q, "front"] for q in order)
        tr = clear[s] if s != "*" else [sum(v[0] for v in clear.values()), sum(v[1] for v in clear.values())]
        nf, gf, uf, wuf = fit(pal8, key, w, 15)
        o = np.sort(wuf)[::-1]
        cov = int(np.searchsorted(np.cumsum(o) / o.sum(), 0.99)) + 1
        one = most[s, "scenery"][0] if s != "*" else max(v[0] for (a, b), v in most.items() if b == "scenery")
        pals = {int(i) - 512 >> 4 for i in np.nonzero(w)[0]}
        rep["scenery"][s] = {"transparent %": round(100 * tr[0] / tr[1], 2), "colours": nf, "one window": one, "99 %": cov, "palettes": sorted(pals), "bank of 15": gf}
        print(f"{s} {names.get(s, 'the whole map')} | {round(100 * tr[0] / tr[1], 2)} % | {nf} / {one} | {cov} | {sorted(pals)} | {' / '.join(map(str, gf))}")
    print("\n== 2. The scenery's colours from the top street up: number (palette, pen), colour at 5 bits | world lines that hold it at x >= 1024 | the camera's lowest "
          "register y that shows it, at x | first tick in n5n, n5q | its share of the sky's pixels (world y < 432 at the crane)")
    wld = J.world("front")[0]
    sky = wld[292:432, 1536:1792]
    below = set(np.unique(wld[548:1000, 256:1280]).tolist()) - {-1}
    cnt = collections.Counter(sky.reshape(-1).tolist())
    rows = []
    for i in sorted(set(np.unique(wld[256:432, 1024:1792]).tolist()) - {-1}):
        ys = np.nonzero((wld[256:768, 1024:1792] == i).any(1))[0] + 256
        runs_, a = [], int(ys[0])
        for p, q in zip(ys, list(ys[1:]) + [9999]):
            if q != p + 1:
                runs_.append((a, int(p)))
                a = int(q)
        pl = place.get(i)
        rows.append({"number": i, "palette": i - 512 >> 4, "pen": i & 15, "colour": c5[i].tolist(), "lines": runs_[:8], "camera": pl, "also below": i in below,
                     "first": {n: first[n].get(i) for n in ("n5n", "n5q") if n in first}, "share": round(100 * cnt.get(i, 0) / sky.size, 2)})
    rows.sort(key=lambda r: r["lines"][0][0])
    rep["sky"] = rows
    for r in rows:
        print(f"{r['number']} ({r['palette']}, {r['pen']}) {r['colour']} | " + ", ".join(f"{a}-{b}" for a, b in r["lines"]) + f" | {r['camera']} | "
              + ", ".join(f"{n} {v}" for n, v in r["first"].items()) + f" | {r['share']} %" + (" | also in the walls below" if r["also below"] else ""))
    sk = {tuple(r["colour"]) for r in rows if r["share"] > 0}
    print(f"the sky at the crane: {len(sk)} colours at 5 bits")
    print("\n== 3. At once, the most, with its run and tick: the arcade's picture | the window | the scenery | the sprites | the text (whole picture) | on one line | "
          "the sprites' palettes (share of the pictures)")
    for s in order:
        m = {lay: most[s, lay] for lay in ("whole", "all", "scenery", "sprites", "text")}
        rep["screen"][s] = {"most": m, "line": line[s], "palettes": {p: round(c / total[s], 3) for p, c in sorted(sprpal[s].items())}}
        print(f"{s} | {total[s]} pictures | " + " | ".join(f"{v[0]} ({v[1]} {v[2]})" for v in m.values()) + f" | {line[s][0]} ({line[s][1]} {line[s][2]}, line {line[s][3]}) | "
              + ", ".join(f"{p} {100 * c / total[s]:.0f} %" for p, c in sorted(sprpal[s].items())))
    print("\n== 4. The sprites' colours by type (pens with a pixel in its cells)")
    cells, allk = J.cells(), set()
    for r, o in objs.items():
        pens = collections.defaultdict(set)
        for c, p in o["pairs_list"]:
            pens[p] |= set(int(v) for v in np.unique(cells[c]) if v)
        ks = {p: {int(key[256 + 16 * p + i]) for i in v} for p, v in pens.items()}
        u = set().union(*ks.values()) if ks else set()
        allk |= u
        rep["types"][r] = {"name": o["name"], "palettes": {p: [len(pens[p]), len(ks[p])] for p in sorted(pens)}, "colours": len(u)}
        print(f"{o['name']} | " + ", ".join(f"{p}: {len(pens[p])} pens, {len(ks[p])} colours" for p in sorted(pens)) + f" | {len(u)} colours")
    print(f"all the sprites together: {len(allk)} colours")
    print("the map's own sprite palettes (5 bits): " + "; ".join(f"{p}: {c5[256 + 16 * p + 1:272 + 16 * p].tolist()}" for p in (1, 2, 14)))
    print("\n== 5. The text's colours in play, by text row (8 px; row r = raster lines 8r to 8r + 7)")
    for r in sorted(hud):
        ks = sorted({(int(v) >> 4, int(v) & 15) for v in hud[r]})
        cs = sorted({tuple(int(x) for x in c5[v]) for v in hud[r]})
        rep["hud"][r] = {"pens": ks, "colours": cs}
        print(f"row {r} (window lines {max(0, 8 * r - J.WIN0)}-{8 * r - J.WIN0 + 7}) | {len(cs)} colours {cs} | (palette, pen) {ks}")
    print(f"the HUD together: {len({tuple(c) for v in rep['hud'].values() for c in v['colours']})} colours")
    json.dump(rep, open(argv[2], "w"), indent=1, default=int)
    np.savez(Path(argv[2]).with_suffix(".npz"), **{f"{a}_{b}": v for (a, b), v in weight.items()}, pal=pal8)


if __name__ == "__main__":
    main(sys.argv)
