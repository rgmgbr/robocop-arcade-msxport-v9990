#!/usr/bin/env python3
"""omcolours.py: the colours of map 5 (section d of step om1's survey, 2026-12-22), after nf1's nfcolours.py.

    omcolours.py OBJS.json OUT.json RUN [RUN ...]

Colours are counted at 5 bits a channel (v9conv.to5, the V9990's), on layout A's window (raster lines 36-247), over every third
tick of the runs (jycom.picture: each pixel's layer is known). Printed and kept in OUT.json:
1. by stretch: the scenery's colours (front and back), the arcade palettes, the front's transparent share;
2. what one bank of 15 for both layers loses (v9conv.fit_bank; CIE76 dE weighted by the pixels seen), by scene: the walk (A to D),
   the boss's place (E to G), with the flights, the spikes and the scenery $1B, with crate 8, with the boss's palette;
3. the colours at once on the screen and on one line at the most, by layer, and the sprites' palettes there;
4. by type (jyobjs.py's rows): the palettes, the pens and colours of its cells;
5. the HUD's colours by text row in play.
Beside OUT.json, OUT.npz keeps the pixels seen of every palette number by stretch and layer, and the fitted banks."""
import collections
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from omcom import BOSS, J, L  # noqa: E402

V = J.V
R0 = J.WIN0 - J.VIS0
STEP = 3
DRAWN = {0x0A: "flights", 0x17: "spikes", 0x1B: "scenery $1B", BOSS: "boss"}


def fit(pal8, key, w, k=15, restarts=12):
    """The unique 5-bit colours of the weights w, in one bank of k: (colours, figures, the bank, the numbers' places in it)."""
    i = np.nonzero(w)[0]
    u, inv = np.unique(key[i], return_inverse=True)
    src = np.array([pal8[i][inv == j][0] for j in range(len(u))])
    ww = np.array([w[i][inv == j].sum() for j in range(len(u))], np.float64)
    bank = V.fit_bank(src, ww, k, restarts=restarts)[0] if len(u) > k else V.to5(src)
    at = V.nearest(src, bank)
    f = V.figures(src, ww, bank[at])
    lut = np.full(1024, -1, np.int64)
    lut[i] = at[inv]
    return len(u), f, bank, lut


def line_of(n, f):
    return (f"{n} | dE mean {f['mean_dE']}, 95th centile {f['p95_dE']}, worst {f['max_dE']} | over 15: {f['over15_pct']} % | "
            f"hue swapped {f['hue_swapped_pct']} %")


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
    pens = {}
    for name in argv[3:]:
        run = J.Run(name)
        if pal8 is None:
            pal8 = run.pal
            c5 = V.to5(pal8)
            key = (c5[:, 0] << 10 | c5[:, 1] << 5 | c5[:, 2]).astype(np.int64)
        assert (run.pal == pal8).all(), f"{name}'s palette differs"
        ticks = [t for t in sorted(run.ticks) if t >= 45 and t in run.trace and run.trace[t]["t02"] == 0]
        for t in ticks[::STEP]:
            fi = run.first_frame(t)
            if fi is None or fi + 1 >= len(run.frames):
                continue
            tr = run.trace[t]
            s = L.stretch(tr)
            pic, org = J.picture(run, fi, t, run.text(t // 20 * 20))
            kw = key[np.maximum(pic, 0)]
            for r in range(30):
                v = pic[8 * r:8 * r + 8][org[8 * r:8 * r + 8] == 3]
                for i in np.unique(v):
                    hud[r + 1][int(i)] += 1
            n = {"whole": len(np.unique(kw)), "text": len(np.unique(kw[org == 3]))}
            pic, org, k = pic[R0:R0 + J.WINH], org[R0:R0 + J.WINH], kw[R0:R0 + J.WINH]
            f = J.layer_rows("front", int(run.fx[fi]), int(run.fy[fi]), J.WIN0, J.WINH)
            b = J.layer_rows("back", int(run.bx[fi]), int(run.by[fi]), J.WIN0, J.WINH)
            clear[s][0] += int((f < 0).sum())
            clear[s][1] += f.size
            weight[s, "front"] += np.bincount(f[f >= 0], minlength=1024)
            weight[s, "back"] += np.bincount(b[f < 0], minlength=1024)
            weight[s, "sprites"] += np.bincount(pic[org == 2], minlength=1024)
            ent = run.ticks[t][2]
            for c in J.spr_cells(ent, run.own[t][1] if t in run.own else None):
                ow = c[7]
                if ow is None:
                    continue
                o = tr["objs"].get(int(ow[1:])) if ow[0] == "o" else None
                lay = DRAWN.get(o["type"]) if o else "crates" if ow[0] == "c" else None
                if lay is None:
                    continue
                if c[0] not in pens:
                    pens[c[0]] = np.bincount(J.cells()[c[0]].reshape(-1), minlength=16)
                weight[s, lay][256 + 16 * c[1] + 1:272 + 16 * c[1]] += pens[c[0]][1:16]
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
    rep = {"scenery": {}, "banks": {}, "screen": {}, "types": {}, "hud": {}}
    order = [s for s, _ in L.STRETCH if (s, "front") in weight]
    print("== 1. The scenery by stretch (colours at 5 bits; the window = layout A)")
    print("stretch | the front's transparent share | colours of the front / the back / both | both in one window | arcade palettes of the front, of the back")
    for s in order:
        fr, ba = weight[s, "front"], weight[s, "back"]
        nn = [len(np.unique(key[np.nonzero(w)[0]])) for w in (fr, ba, fr + ba)]
        pals = [sorted({(int(i) & 255) >> 4 for i in np.nonzero(w)[0]}) for w in (fr, ba)]
        rep["scenery"][s] = {"transparent %": round(100 * clear[s][0] / clear[s][1], 2), "colours": nn, "one window": most[s, "scenery"][0], "palettes": pals}
        print(f"{s} {names[s]} | {100 * clear[s][0] / clear[s][1]:.1f} % | {nn[0]} / {nn[1]} / {nn[2]} | {most[s, 'scenery'][0]} | {pals[0]}, {pals[1]}")
    print("\n== 2. One bank of 15 for both layers")
    both = {s: weight[s, "front"] + weight[s, "back"] for s in order}
    walk = [s for s in order if s in "ABCD"]
    end = [s for s in order if s in "EFG"]
    # the boss's place: the still window at camera (1536, 256), front over back, each pixel as often as the boss's own are seen
    f, b = J.layer_rows("front", 1536, 256, J.WIN0, J.WINH), J.layer_rows("back", (1536 >> 2) + 192, 256, J.WIN0, J.WINH)
    still = np.bincount(np.where(f >= 0, f, b).reshape(-1), minlength=1024)
    nb = max(1, total["F"])
    boss = weight["F", "boss"] / nb
    add = lambda ss, *lays: sum(weight[s, lay] for s in ss for lay in lays)                                       # noqa: E731
    cases = [("the whole walk, scenery alone (A to G)", sum(both.values()))]
    cases += [(f"stretch {s} alone", both[s]) for s in walk]
    cases += [("the walk (A to D), scenery", sum(both[s] for s in walk)),
              ("the walk with the flights", sum(both[s] for s in walk) + add(walk, "flights")),
              ("the walk with the flights, the spikes and $1B", sum(both[s] for s in walk) + add(walk, "flights", "spikes", "scenery $1B")),
              ("the boss's place, the scenery of the still window", still),
              ("the boss's place with crate 8", still + add(end, "crates") / max(1, sum(total[s] for s in end))),
              ("the boss alone (palette 1)", boss),
              ("the boss's place with the boss", still + boss),
              ("the boss's place with crate 8 and the boss", still + boss + add(end, "crates") / max(1, sum(total[s] for s in end))),
              ("the same, the boss's pixels counted four times", still + 4 * boss + add(end, "crates") / max(1, sum(total[s] for s in end))),
              ("the whole walk with the boss, the flights, the spikes, $1B and the crates",
               sum(both.values()) + add(order, "flights", "spikes", "scenery $1B", "crates", "boss"))]
    banks = {}
    for n, w in cases:
        nc, g, bank, lut = fit(pal8, key, np.asarray(w, np.float64), 15)
        rep["banks"][n] = {"colours": nc, **g, "bank": bank.tolist()}
        banks[n] = (bank, lut)
        print(line_of(f"{n} | {nc} colours", g))
        for lay, ww in (("flights", add(walk, "flights")), ("spikes", add(walk, "spikes")), ("scenery $1B", add(walk, "scenery $1B")), ("crates", add(end, "crates")),
                        ("the boss", boss), ("the scenery", still if "place" in n or "same" in n else sum(both[s] for s in walk))):
            if (" with " in n or "same" in n) and (ww[lut < 0] == 0).all() and ww.any():
                i = np.nonzero(ww)[0]
                g = V.figures(pal8[i], np.asarray(ww, np.float64)[i], bank[lut[i]])
                rep["banks"][n][lay] = g
                print("    " + line_of(lay, g))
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
        pn = collections.defaultdict(set)
        for c, p in o["pairs_list"]:
            pn[p] |= set(int(v) for v in np.unique(cells[c]) if v)
        ks = {p: {int(key[256 + 16 * p + i]) for i in v} for p, v in pn.items()}
        u = set().union(*ks.values()) if ks else set()
        allk |= u
        rep["types"][r] = {"name": o["name"], "palettes": {p: [len(pn[p]), len(ks[p])] for p in sorted(pn)}, "colours": len(u)}
        print(f"{o['name']} | " + ", ".join(f"{p}: {len(pn[p])} pens" for p in sorted(pn)) + f" | {len(u)} colours")
    print(f"all the sprites together: {len(allk)} colours")
    print("the map's own sprite palettes (5 bits): " + "; ".join(f"{p}: {c5[256 + 16 * p + 1:272 + 16 * p].tolist()}" for p in (1, 13)))
    print("\n== 5. The text's colours in play, by text row (8 px; row r = raster lines 8r to 8r + 7)")
    for r in sorted(hud):
        ks = sorted({(int(v) >> 4, int(v) & 15) for v in hud[r]})
        cs = sorted({tuple(int(x) for x in c5[v]) for v in hud[r]})
        rep["hud"][r] = {"pens": ks, "colours": cs}
        print(f"row {r} (window lines {max(0, 8 * r - J.WIN0)}-{8 * r - J.WIN0 + 7}) | {len(cs)} colours {cs} | (palette, pen) {ks}")
    print(f"the HUD together: {len({tuple(c) for v in rep['hud'].values() for c in v['colours']})} colours")
    json.dump(rep, open(argv[2], "w"), indent=1, default=int)
    out = {f"{a}_{b}": v for (a, b), v in weight.items()}
    for i, (n, (bank, lut)) in enumerate(banks.items()):
        out[f"bank{i}"], out[f"lut{i}"] = bank, lut
    np.savez(Path(argv[2]).with_suffix(".npz"), names=np.array(list(banks)), pal=pal8, **out)


if __name__ == "__main__":
    main(sys.argv)
