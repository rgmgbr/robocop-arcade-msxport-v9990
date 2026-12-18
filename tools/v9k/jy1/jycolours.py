#!/usr/bin/env python3
"""jycolours.py: the colours of map 4 (section d of step jy1's survey, 2026-12-18).

    jycolours.py OBJS.json OUT.json RUN [RUN ...]

Colours are counted at 5 bits a channel (v9conv.to5, the V9990's), on layout A's window (raster lines 36-247). Each run's
picture is rebuilt on every third tick (jycom.picture), so each pixel's layer is known. Printed and kept in OUT.json:
1. by stretch (jylines.STRETCH): the colours of the front and of the back, together and in one window at the most; the
   palettes of the arcade they come from; the colours in common; how many of them cover 99 % of the pixels; and what a
   bank of 15 (front), of 16 (back) and one of 15 for both lose (v9conv.fit_bank and its figures: CIE76 dE, weighted by
   the pixels the stretch showed, as v9layers.py counts a conversion);
2. by stretch: the colours at once on the screen and on one line at the most, by layer (back, front, sprites, text), the
   sprites' palettes there;
3. by type (jyobjs.py's rows): the palettes and the colours of its cells;
4. the HUD's colours by text row in play.
Beside OUT.json, OUT.npz keeps the pixels seen of every palette number by stretch and layer (jybanks.py reads it)."""
import collections
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jycom as J  # noqa: E402
import jylines as L  # noqa: E402

V = J.V
R0 = J.WIN0 - J.VIS0                # the window's first row in jycom's picture
STEP = 3


def main(argv):
    if len(argv) < 4:
        sys.exit(__doc__)
    objs = json.load(open(argv[1]))
    pal8 = None
    weight = {}                     # (stretch, layer) -> pixels by palette number
    most = {}                       # (stretch, layer) -> (colours in one window, run, tick)
    line = {}                       # stretch -> (colours on one line, run, tick, line)
    total = {}
    sprpal = collections.defaultdict(collections.Counter)
    hud = collections.defaultdict(collections.Counter)
    clear = collections.defaultdict(lambda: [0, 0])     # the front's transparent pixels, all pixels
    for name in argv[3:]:
        run = J.Run(name)
        if pal8 is None:
            pal8 = run.pal
            c5 = V.to5(pal8)
            key = (c5[:, 0] << 10 | c5[:, 1] << 5 | c5[:, 2]).astype(np.int64)
        assert (run.pal == pal8).all(), f"{name}'s palette differs"
        ticks = [t for t in sorted(run.ticks) if t >= 45 and t in run.trace]
        last = [t for t in ticks if run.trace[t]["t02"] == 0]
        for t in last[::STEP]:
            fi = run.first_frame(t)
            if fi is None or fi + 1 >= len(run.frames):
                continue
            s = L.stretch(run.trace[t])
            near = t // 20 * 20
            pic, org = J.picture(run, fi, t, run.text(near))
            kw = key[np.maximum(pic, 0)]
            for r in range(30):                                     # the text's rows (row r + 1 of the text RAM)
                v = pic[8 * r:8 * r + 8][org[8 * r:8 * r + 8] == 3]
                for i in np.unique(v):
                    hud[r + 1][int(i)] += 1
            whole = {"whole": len(np.unique(kw)), "text": len(np.unique(kw[org == 3]))}
            pic, org = pic[R0:R0 + J.WINH], org[R0:R0 + J.WINH]
            k = kw[R0:R0 + J.WINH]
            f = J.layer_rows("front", int(run.fx[fi]), int(run.fy[fi]), J.WIN0, J.WINH)
            clear[s][0] += int((f < 0).sum())
            clear[s][1] += f.size
            b = J.layer_rows("back", int(run.bx[fi]), int(run.by[fi]), J.WIN0, J.WINH)
            for lay, num in (("front", f[f >= 0]), ("back", b[f < 0])):
                w = weight.setdefault((s, lay), np.zeros(1024, np.int64))
                w += np.bincount(num, minlength=1024)
            n = {lay: len(np.unique(k[org == i])) for i, lay in enumerate(("back", "front", "sprites"))}
            n.update(whole)
            n["front and back"] = len(np.unique(k[org <= 1]))
            n["all"] = len(np.unique(k))
            for lay, v in n.items():
                if v > most.get((s, lay), (0,))[0]:
                    most[s, lay] = (v, name, t)
            for p in np.unique(pic[org == 2] - 256 >> 4):
                sprpal[s][int(p)] += 1
            w = weight.setdefault((s, "sprites"), np.zeros(1024, np.int64))
            w += np.bincount(pic[org == 2], minlength=1024)
            total[s] = total.get(s, 0) + 1
            ks = np.sort(k, 1)
            ln = 1 + (np.diff(ks, axis=1) != 0).sum(1)
            i = int(ln.argmax())
            if ln[i] > line.get(s, (0,))[0]:
                line[s] = (int(ln[i]), name, t, i)
    rep = {"scenery": {}, "screen": {}, "types": {}, "hud": {}}
    names = dict(L.STRETCH)
    print("== 1. The scenery by stretch (colours at 5 bits; window = layout A)")
    print("stretch | layer | transparent | colours in the stretch / in one window | for 99 % of its pixels | arcade palettes | a bank of 15 "
          "(back 16): mean dE / 95th centile / worst / % over dE 15 / % hue swapped | both layers in one bank of 15")
    order = [s for s, _ in L.STRETCH if (s, "front") in weight] + ["*"]
    for s in order:
        wf = weight[s, "front"] if s != "*" else sum(v for (a, b), v in weight.items() if b == "front")
        wb = weight[s, "back"] if s != "*" else sum(v for (a, b), v in weight.items() if b == "back")
        out = {}

        def fit(w, k):
            byc = collections.Counter()
            for i in np.nonzero(w)[0]:
                byc[int(i)] += int(w[i])
            idx = np.array(sorted(byc))
            ww = np.array([byc[i] for i in idx], np.float64)
            src = pal8[idx]
            u, inv = np.unique(key[idx], return_inverse=True)
            su = np.array([src[inv == j][0] for j in range(len(u))])
            wu = np.array([ww[inv == j].sum() for j in range(len(u))])
            bank = V.fit_bank(su, wu, k)[0] if len(u) > k else V.to5(su)
            f = V.figures(su, wu, bank[V.nearest(su, bank)])
            return len(u), f["mean_dE"], f["p95_dE"], f["max_dE"], f["over15_pct"], f["hue_swapped_pct"], u, wu
        nf, *gf, uf, wuf = fit(wf, 15)
        nb, *gb, ub, wub = fit(wb, 16)
        nj, *gj, uj, wuj = fit(wf + wb, 15)

        def cover(w):
            o = np.sort(w)[::-1]
            return int(np.searchsorted(np.cumsum(o) / o.sum(), 0.99)) + 1
        tr = clear[s] if s != "*" else [sum(v[0] for v in clear.values()), sum(v[1] for v in clear.values())]
        one = lambda lay: most[s, lay][0] if s != "*" else max(v[0] for (a, b), v in most.items() if b == lay)      # noqa: E731
        out = {"transparent": round(100 * tr[0] / tr[1], 1),
               "front": [nf, one("front"), cover(wuf), sorted({int(i) - 512 >> 4 for i in np.nonzero(wf)[0]}), gf],
               "back": [nb, one("back"), cover(wub), sorted({int(i) - 768 >> 4 for i in np.nonzero(wb)[0]}), gb],
               "both": [nj, one("front and back"), cover(wuj), len(set(uf) & set(ub)), gj]}
        rep["scenery"][s] = out
        for lay in ("front", "back"):
            v = out[lay]
            print(f"{s} {names.get(s, 'the whole map')} | {lay} | {str(out['transparent']) + ' %' if lay == 'front' else ''} | {v[0]} / {v[1]} | {v[2]} | "
                  f"{v[3]} | {' / '.join(map(str, v[4]))} | " + (f"{out['both'][0]} colours ({out['both'][3]} in common), "
                                                                 f"{' / '.join(map(str, out['both'][4]))}" if lay == "front" else ""))
    print("\n== 2. At once, the most, with its run and tick (MAME's whole picture; the window without the text's top rows; its layers)")
    print("stretch | pictures | the arcade's picture | the window | back | front | sprites | text (whole picture) | on one line | "
          "the sprites' palettes (share of the pictures)")
    for s in order[:-1]:
        m = {lay: most[s, lay] for lay in ("whole", "all", "back", "front", "sprites", "text")}
        rep["screen"][s] = {"most": m, "line": line[s], "palettes": {p: round(c / total[s], 3) for p, c in sorted(sprpal[s].items())}}
        print(f"{s} | {total[s]} | " + " | ".join(f"{v[0]} ({v[1]} {v[2]})" for v in m.values()) + f" | {line[s][0]} ({line[s][1]} {line[s][2]}, line {line[s][3]}) | "
              + ", ".join(f"{p} {100 * c / total[s]:.0f} %" for p, c in sorted(sprpal[s].items())))
    print("\n== 3. The sprites' colours by type (pens with a pixel in its cells)")
    cells = J.cells()
    allk = set()
    for r, o in objs.items():
        pens = collections.defaultdict(set)
        for c, p in o["pairs_list"]:
            pens[p] |= set(int(v) for v in np.unique(cells[c]) if v)
        ks = {p: {int(key[256 + 16 * p + i]) for i in v} for p, v in pens.items()}
        u = set().union(*ks.values()) if ks else set()
        allk |= u
        rep["types"][r] = {"name": o["name"], "palettes": {p: [len(pens[p]), len(ks[p])] for p in sorted(pens)}, "colours": len(u)}
        print(f"{o['name']} | " + ", ".join(f"{p}: {len(pens[p])} pens, {len(ks[p])} colours" for p in sorted(pens)) + f" | {len(u)} colours")
    print(f"all the sprites together: {len(allk)} colours (without the flash's palette 15)")
    print("\n== 4. The text's colours in play, by text row (8 px; row r = raster lines 8r to 8r + 7)")
    for r in sorted(hud):
        ks = sorted({(int(v) >> 4, int(v) & 15) for v in hud[r]})
        cs = sorted({tuple(int(x) for x in c5[v]) for v in hud[r]})
        rep["hud"][r] = {"pens": ks, "colours": cs}
        print(f"row {r} (window lines {max(0, 8 * r - J.WIN0)}-{8 * r - J.WIN0 + 7}) | {len(cs)} colours {cs} | (palette, pen) {ks}")
    hk = {tuple(c) for v in rep["hud"].values() for c in v["colours"]}
    print(f"the HUD together: {len(hk)} colours")
    json.dump(rep, open(argv[2], "w"), indent=1, default=int)
    np.savez(Path(argv[2]).with_suffix(".npz"), **{f"{a}_{b}": v for (a, b), v in weight.items()}, pal=pal8)


if __name__ == "__main__":
    main(sys.argv)
