#!/usr/bin/env python3
"""otcolours.py: the colours of map 7 (section d of step ot1's survey, 2026-12-23), after oc1's occolours.py (its fit, its figures).

    otcolours.py OBJS.json OUT.json RUN [RUN ...]

Colours are counted at 5 bits a channel (v9conv.to5, the V9990's), on layout A's window (raster lines 36-247), over every third
tick of the runs (jycom.picture: each pixel's layer is known). Printed and kept in OUT.json:
1. by stretch: the scenery's colours (front, the skyline behind it), the arcade's palettes, the front's transparent share;
2. what one bank of 15 loses (v9conv.fit_bank; CIE76 dE weighted by the pixels seen): the shaft, the top row with the skyline (its walk,
   the fight, the rescue), alone and with the beams, the spike, the turrets and the cages;
3. the sprites' palettes against those of rounds 1, 7 and 8 in the palette RAM; $25's own colours and what it loses in 6 to 15 entries and in
   round 8's bank of its two robots; every sprite palette of the round in the banks of build/v9k/r8/fit8.npz and game4/fit4.npz;
4. the kidnapper and the president: their colours, the best of those banks, one bank of 15 for both, 7 + 8;
5. the colours at once on the screen and on one line at the most, by layer, and the sprites' palettes there;
6. by type (jyobjs.py's rows): the palettes, the pens and colours of its cells;
7. the text's colours by row, in play and in the talk; the talk's box.
Beside OUT.json, OUT.npz keeps the pixels seen of every palette number by stretch and layer and by type, and the fitted banks."""
import collections
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import otcom as O  # noqa: E402

J, L, V = O.J, O.L, O.J.V
CO = O.oc1("occolours")
fit, line_of = CO.fit, CO.line_of
R0 = J.WIN0 - J.VIS0
STEP = 3
SHAFT, TOP = ("F1", "F2", "F3", "F4", "F5", "LL", "F6", "F7"), ("TR", "P", "E", "X", "K", "T")


def main(argv):
    if len(argv) < 4:
        sys.exit(__doc__)
    objs = json.load(open(argv[1]))
    names = dict(L.STRETCH)
    pal8 = None
    weight = collections.defaultdict(lambda: np.zeros(1024, np.int64))
    types = collections.defaultdict(lambda: np.zeros(1024, np.int64))           # a type's cells' pens, as often as they are listed
    most, line, total = {}, {}, collections.Counter()
    sprpal, hud = collections.defaultdict(collections.Counter), {"play": collections.defaultdict(collections.Counter), "talk": collections.defaultdict(collections.Counter)}
    clear = collections.defaultdict(lambda: [0, 0])
    pens = {}
    for name in argv[3:]:
        run = J.Run(name)
        if pal8 is None:
            pal8 = run.pal
            c5 = V.to5(pal8)
            key = (c5[:, 0] << 10 | c5[:, 1] << 5 | c5[:, 2]).astype(np.int64)
        assert (run.pal == pal8).all(), f"{name}'s palette differs"
        ticks = [t for t in sorted(run.ticks) if t >= 45 and t in run.trace]
        for t in ticks[::STEP]:
            fi = run.first_frame(t)
            if fi is None or fi + 1 >= len(run.frames):
                continue
            tr = run.trace[t]
            s = L.stretch(tr)
            talk = tr["t02"] == 6
            pic, org = J.picture(run, fi, t, run.text(t // 20 * 20))
            kw = key[np.maximum(pic, 0)]
            for r in range(30):
                v = pic[8 * r:8 * r + 8][org[8 * r:8 * r + 8] == 3]
                for i in np.unique(v):
                    hud["talk" if talk else "play"][r + 1][int(i)] += 1
            n = {"whole": len(np.unique(kw)), "text": len(np.unique(kw[org == 3]))}
            pic, org, k = pic[R0:R0 + J.WINH], org[R0:R0 + J.WINH], kw[R0:R0 + J.WINH]
            if not talk:
                f = J.layer_rows("front", int(run.fx[fi]), int(run.fy[fi]), J.WIN0, J.WINH)
                b = J.layer_rows("back", int(run.bx[fi]), int(run.by[fi]), J.WIN0, J.WINH)
                clear[s][0] += int((f < 0).sum())
                clear[s][1] += f.size
                weight[s, "front"] += np.bincount(f[f >= 0], minlength=1024)
                weight[s, "back"] += np.bincount(b[f < 0], minlength=1024)
            weight[s, "sprites"] += np.bincount(pic[org == 2], minlength=1024)
            for c in J.spr_cells(run.ticks[t][2], run.own[t][1] if t in run.own else None):
                if c[7] is None or not (-16 < c[4] < 256 and J.WIN0 - 16 < c[5] < J.WIN0 + J.WINH):
                    continue
                nm = O.name_of(c[7], tr)[0]
                if c[0] not in pens:
                    pens[c[0]] = np.bincount(J.cells()[c[0]].reshape(-1), minlength=16)
                types[nm][256 + 16 * c[1] + 1:272 + 16 * c[1]] += pens[c[0]][1:16]
                if nm in ("lift", "laser $18", "spike $17", "turret $1F", "bar $11"):
                    weight[s, nm][256 + 16 * c[1] + 1:272 + 16 * c[1]] += pens[c[0]][1:16]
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
    rep = {"scenery": {}, "banks": {}, "sprite palettes": {}, "screen": {}, "types": {}, "hud": {}}
    order = [s for s, _ in L.STRETCH if (s, "front") in weight]
    print("== 1. The scenery by stretch (colours at 5 bits; the window = layout A)")
    print("stretch | the front's transparent share | colours of the front / the skyline / both | both in one window | arcade palettes of the front, of the skyline")
    for s in order:
        fr, ba = weight[s, "front"], weight[s, "back"]
        nn = [len(np.unique(key[np.nonzero(w)[0]])) for w in (fr, ba, fr + ba)]
        pals = [sorted({(int(i) & 255) >> 4 for i in np.nonzero(w)[0]}) for w in (fr, ba)]
        rep["scenery"][s] = {"transparent %": round(100 * clear[s][0] / clear[s][1], 2), "colours": nn, "one window": most[s, "scenery"][0], "palettes": pals}
        print(f"{s} {names[s]} | {100 * clear[s][0] / clear[s][1]:.1f} % | {nn[0]} / {nn[1]} / {nn[2]} | {most[s, 'scenery'][0]} | {pals[0]}, {pals[1]}")
    add = lambda ss, *lays: sum((weight[s, lay] for s in ss for lay in lays), np.zeros(1024, np.int64))            # noqa: E731
    banks = {}

    def show(n, w, k=15, restarts=12, more=""):
        nc, g, bank, lut = fit(pal8, key, np.asarray(w, np.float64), k, restarts)
        rep["banks"][n] = {"colours": nc, **g, "bank": bank.tolist()}
        banks[n] = (bank, lut)
        print("   " * bool(more) + line_of(f"{n} | {nc} colours", g))
        return bank, lut

    print("\n== 2. One bank of 15 for the scenery")
    shaft, top = [s for s in order if s in SHAFT], [s for s in order if s in TOP]
    fight, resc, walk = [s for s in order if s in ("P", "E", "X")], [s for s in order if s in ("K", "T")], [s for s in order if s == "TR"]
    things = ("laser $18", "spike $17", "turret $1F", "lift")
    for s in shaft:
        show(f"{s}, the front", add([s], "front"))
    for n, w in (("the whole shaft", add(shaft, "front")), ("the shaft with the beams and the spike", add(shaft, "front", *things[:2])),
                 ("the shaft with the beams, the spike, the turrets and the cages", add(shaft, "front", *things)),
                 ("the shaft with the cages", add(shaft, "front", "lift")),
                 ("the top row's walk with the skyline", add(walk, "front", "back")), ("the fight with the skyline", add(fight, "front", "back")),
                 ("the rescue with the skyline", add(resc, "front", "back")),
                 ("the top row, walk, fight and rescue alike", sum(add(q, "front", "back") / max(1, add(q, "front", "back").sum()) for q in (walk, fight, resc)) * 1e6),
                 ("the skyline alone", add(top, "back")), ("the top row's front alone", add(top, "front")),
                 ("the shaft and the top row in one", add(shaft, "front") / add(shaft, "front").sum() * 1e6 + sum(add(q, "front", "back") / max(1, add(q, "front", "back").sum()) for q in (walk, fight, resc)) / 3 * 1e6),
                 ("the skyline in 7", add(top, "back")), ("the top row's front in 8", add(top, "front"))):
        show(n, w, 7 if n.endswith("in 7") else 8 if n.endswith("in 8") else 15)
    print("   the skyline: colour at 5 bits, its share:", "; ".join(f"{c5[i].tolist()} {100 * add(top, 'back')[i] / add(top, 'back').sum():.1f} %"
                                                                      for i in np.argsort(-add(top, "back"))[:18] if add(top, "back")[i]))
    # 3. the sprites' palettes
    print("\n== 3. The sprites' palettes against other rounds' palette RAM (colours equal of 15), and what each loses in the banks the tree has")
    B = J.REPO / "build/v9k"
    other = {}
    for n, d in (("round 1", B / "v9k/mame/m1"), ("round 1", B / "mame/m1"), ("round 7", Path.home() / "msxports-work/v9k/om1_runs/mame/n7n"), ("round 8", Path.home() / "msxports-work/v9k/oc1_runs/mame/n8n")):
        if d.exists():
            other[n] = V.load_palette(d, 40).astype(int) if n != "round 1" else V.load_palette(d).astype(int)
    z8 = np.load(B / "r8/fit8.npz", allow_pickle=True)
    at = int(re.search(r"^V9_PAL:\s+equ\s+(\d+)$", (B / "game4/v9k.inc").read_text(), re.M)[1])
    b4 = np.frombuffer((B / "game4/v9h.bin").read_bytes()[at:at + 192], np.uint8).reshape(4, 16, 3).astype(np.int64)
    round8 = {0: z8["banks"][0], 1: z8["last1"], 2: b4[2], 3: b4[3]}
    have = {"bank 1 of the ground floor": b4[1], "bank 1 from the first lift on": z8["last1"], "bank 2": b4[2], "bank 3": b4[3], "bank 3 in round 8's fight": z8["duo_bank"]}
    have = {k: np.asarray(v)[1:16] for k, v in have.items()}
    whose = collections.defaultdict(set)
    for nm, w in types.items():
        for p in range(16):
            if w[256 + 16 * p:272 + 16 * p].any():
                whose[p].add(nm)
    allw = sum(types.values())
    rob8 = {"bank_of": z8["bank_of"], "penmap": z8["penmap"]}
    for p in sorted(whose):
        eq = {n: int((V.to5(q[256 + 16 * p + 1:272 + 16 * p]) == c5[256 + 16 * p + 1:272 + 16 * p]).all(1).sum()) for n, q in other.items()}
        like = {n: [q for q in range(16) if (V.to5(o[256 + 16 * q + 1:272 + 16 * q]) == c5[256 + 16 * p + 1:272 + 16 * p]).all()] for n, o in other.items()}
        i = np.array([256 + 16 * p + k for k in range(1, 16) if allw[256 + 16 * p + k]])
        w = allw[i].astype(np.float64)
        loss = {}
        for n, bk in have.items():
            at = V.nearest(pal8[i], bk)
            loss[n] = V.figures(pal8[i], w, bk[at])
        b8 = int(rob8["bank_of"][p])
        if b8 >= 0 and p not in (1, 2, 5, 13, 14):                                      # (those: round 8 has other colours in the palette, or rows of its own)
            loss["as round 8 draws it"] = V.figures(pal8[i], w, np.asarray(round8[b8])[rob8["penmap"][p][i % 16]])
        rep["sprite palettes"][p] = {"who": sorted(whose[p]), "equal": eq, "same as palette": like, "pens": len(i), "round 8's bank": b8, "loss": loss}
        print(f"palette {p} ({', '.join(sorted(whose[p]))}) | {len(i)} pens | equal colours: {eq}; the same palette there: { {k: v for k, v in like.items() if v} } | round 8's row of it is bank {b8} | "
              + "; ".join(f"{n}: {g['mean_dE']} (over 15 {g['over15_pct']} %, hue swapped {g['hue_swapped_pct']} %)" for n, g in loss.items()))
    e25 = types["ED-209 $25"].copy()
    e25[256 + 16 * 15:] = 0                                                     # (its hit's palette 15 apart)
    print("$25 (palette 1): pen: colour at 5 bits, share: " + "; ".join(f"{q}: {c5[272 + q].tolist()} {100 * e25[272 + q] / e25.sum():.1f} %" for q in range(1, 16)))
    for k in (6, 7, 8, 10, 15):
        bank, lut = show(f"$25 alone, {k} entries", e25, k, 24)
        if k in (7, 8):
            print("      pen -> entry", {q: int(lut[272 + q]) for q in range(1, 16) if lut[272 + q] >= 0})
    grp = z8["duo_pens"][1:16].astype(int)                                      # round 8's twelve groups of pens (its three other entries: the hit's greens)
    src, w = pal8[273:288], e25[273:288].astype(np.float64)
    bk = np.zeros((16, 3), np.int64)
    for g in set(grp):
        bk[g] = V.to5(np.rint((src[grp == g] * w[grp == g, None]).sum(0) / w[grp == g].sum())[None].astype(np.uint8))[0]
    g = V.figures(src, w, bk[grp])
    rep["banks"]["$25 in round 8's twelve groups of pens"] = {**g, "bank": bk.tolist()}
    print(line_of("$25 in round 8's twelve groups of pens (oc3_robots.py), each with $25's own mean colour", g), bk[1:13].tolist())
    # 4. the kidnapper and the president
    print("\n== 4. The kidnapper (palette 2) and the president (palette 5)")
    k27, k28 = types["kidnapper $27"].copy(), types["president $28"].copy()
    k27[256 + 240:] = 0
    for nm, w, p in (("kidnapper $27", k27, 2), ("president $28", k28, 5)):
        print(f"{nm}: " + "; ".join(f"{q}: {c5[256 + 16 * p + q].tolist()} {100 * w[256 + 16 * p + q] / w.sum():.1f} %" for q in range(1, 16) if w[256 + 16 * p + q]))
        for k in (6, 7, 8, 15):
            show(f"{nm} alone, {k} entries", w, k, 24)
    both = k27 / k27.sum() * 1e6 + k28 / k28.sum() * 1e6
    show("the kidnapper and the president in one bank of 15", both, 15, 24)
    robo = types["RoboCop"].copy()
    robo[256 + 240:] = 0
    show("RoboCop alone, 15 entries", robo, 15)
    show("RoboCop, the kidnapper and the president in one bank of 15", both + robo / robo.sum() * 1e6, 15, 24)
    shots = types["bullet"] + types["his shot"] + types["explosion $0E"] + types["missile $26"]
    show("the shots, the missiles and the explosions, 15 entries", shots, 15)
    print("\n== 5. At once, the most, with its run and tick: the arcade's picture | the window | the scenery | the sprites | the text (whole picture) | on one line | "
          "the sprites' palettes (share of the pictures)")
    for s in order:
        m = {lay: most[s, lay] for lay in ("whole", "all", "scenery", "sprites", "text")}
        rep["screen"][s] = {"most": m, "line": line[s], "palettes": {p: round(c / total[s], 3) for p, c in sorted(sprpal[s].items())}}
        print(f"{s} | {total[s]} pictures | " + " | ".join(f"{v[0]} ({v[1]} {v[2]})" for v in m.values()) + f" | {line[s][0]} ({line[s][1]} {line[s][2]}, line {line[s][3]}) | "
              + ", ".join(f"{p} {100 * c / total[s]:.0f} %" for p, c in sorted(sprpal[s].items())))
    print("\n== 6. The sprites' colours by type (pens with a pixel in its cells)")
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
    print("\n== 7. The text's colours by text row (8 px; row r = raster lines 8r to 8r + 7)")
    for what, h in hud.items():
        for r in sorted(h):
            ks = sorted({(int(v) >> 4, int(v) & 15) for v in h[r]})
            cs = sorted({tuple(int(x) for x in c5[v]) for v in h[r]})
            rep["hud"][f"{what} {r}"] = {"pens": ks, "colours": cs}
            print(f"{what}: row {r} (window lines {max(0, 8 * r - J.WIN0)}-{8 * r - J.WIN0 + 7}) | {len(cs)} colours {cs} | (palette, pen) {ks}")
    t = J.tiles("front")
    x, y, n_, m_, word = O.TALK
    tl = t[(word & 0xFFF) % len(t)]
    base = V.REGIONS[V.TABLES["front"][2]][2] + (word >> 12) * 16
    print(f"the talk's box: {n_} x {m_} cells ${word:04X}: pens {sorted(set(tl.reshape(-1).tolist()))}, colours {[c5[base + int(q)].tolist() for q in np.unique(tl)]}")
    json.dump(rep, open(argv[2], "w"), indent=1, default=int)
    out = {f"{a}_{b}": v for (a, b), v in weight.items()}
    out.update({f"type_{k}": v for k, v in types.items()})
    for i, (n, (bank, lut)) in enumerate(banks.items()):
        out[f"bank{i}"], out[f"lut{i}"] = bank, lut
    np.savez(Path(argv[2]).with_suffix(".npz"), names=np.array(list(banks)), pal=pal8, **out)


if __name__ == "__main__":
    main(sys.argv)
