#!/usr/bin/env python3
"""nfcells.py: the sprite cells map 3 asks of the ROM, against what maps 1, 2 and 4 already hold (section f of step nf1's
survey, 2026-12-19).

    nfcells.py OBJS.npz OBJS.json OBJS4.json OUT.json RUN     (nfcom.py jyobjs's output here; map 4's, jy1's; RUN: any run)

As jycells.py counted map 4's: a cell is 16 x 16 at 4 bits (128 bytes), kept in one orientation; (arcade cell, palette) pairs
before the re-cut; tools/v9k/v9recut.py then cuts every picture again to its pixels. The pictures are those the runs showed
(jyobjs.py), the types of the frame tables completed with the frames the runs did not show.
1. The sprite palettes: how many of the pens map 3 uses show the same colour in the stage palettes of maps 1, 2 and 4.
2. The pairs by type: in map 1's set, in map 2's, in map 4's (what its runs showed and its frame tables), new.
3. The re-cut cells by type, byte for byte in the four files of cells (build/v9k/game v9c*.bin, game2 v9c*.bin, game4
   cells4.bin) when the pictures take map 2's banks and pens (map2_m2f) or map 4's (game4/fit4.npz), by palettes whose colours are
   the same; the new ones by type. The flights, the cab and the rail apart (the plan's layers).
4. RoboCop's cells in no set yet."""
import collections
import json
import os
import sys
from pathlib import Path

import numpy as np

os.environ["V9K_MAP"] = "1"                     # mkv9game is map 1's; the shared module needs nothing of the map's
sys.path.insert(0, str(Path(__file__).resolve().parent))
from nfcom import J  # noqa: E402
import jycells as JC  # noqa: E402

V, MK, RC, B = J.V, JC.MK, JC.RC, JC.B
LAYERS = {("o", 0x0A), ("o", 0x15), ("o", 0x16)}
SEEN_ONLY = {0x0A, 0x11, 0x12, 0x13, 0x14, 0x15, 0x16, 0x19, 0x1E}


def canon(a):
    return min(q.tobytes() for q in (a, a[:, ::-1], a[::-1], a[::-1, ::-1]))


def unpack(b):
    a = np.frombuffer(b, np.uint8).reshape(-1, 16, 8)
    return np.stack([a >> 4, a & 15], -1).reshape(-1, 16, 16)


def main(argv):
    if len(argv) != 6:
        sys.exit(__doc__)
    prog, cells = J.prog(), J.cells()
    n = len(cells)
    solid = (cells != 0).any((1, 2))
    z = np.load(argv[1])
    raw = [(json.loads(str(k)), [tuple(q) for q in json.loads(str(v))]) for k, v in zip(z["keys"], z["pics"])]
    objs, objs4 = json.load(open(argv[2])), json.load(open(argv[3]))
    ok = lambda s: {(c % n, p) for c, p in s if solid[c % n]}                       # noqa: E731
    m1 = ok(JC.map1_pairs()[0])
    # map 2's enemies, from its index (as jycells.main builds them)
    s2 = np.load(B / "v9k/map2_m2f/sprites2.npz", allow_pickle=True)
    t2 = collections.defaultdict(lambda: collections.defaultdict(set))
    for g, typ, pal, frame, kind, face, rid in json.loads(str(s2["index"])):
        if g == "enemies":
            t2[typ][pal].add((frame, kind))
    m2 = set()
    for typ, pp in t2.items():
        for w, fr in pp.items():
            for f, k in fr:
                f = int(f)
                if typ in (5, 6, 0x0E):
                    cs = JC.comp(prog, typ, f if typ != 6 else 1 + (f - 1) // MK.WHEEL_T, False)
                    cs = [(c[0], 15) + c[2:] for c in cs] if w == 15 else cs
                else:
                    at = JC.frame_set(prog, typ)[f - 1]
                    cs = MK.mxc06_cells(MK.enemy_ents(prog, at, False, w, JC.gun_rec(prog, typ, f, k) if typ in JC.ARMED and k else None), 0, 0)
                m2 |= ok({(c[0], c[1]) for c in cs})

    def completed(o, keys):
        """{row: pairs}, {row: pictures of the frames not seen}: the types of the frame tables with every frame."""
        rows, extra, whole = {}, collections.defaultdict(list), collections.defaultdict(set)
        for k, _ in keys:
            whole[(k[0], k[1])].add(k[2])
        for name, r in o.items():
            k0, k1 = name.split("/")
            key = (k0, int(k1))
            pairs = ok({tuple(q) for q in r["pairs_list"] if q[1] != 15})
            add = set()
            if k0 == "o" and int(k1) not in SEEN_ONLY | {0x1A, 0x1B, 0x21, 0x22, 0x23, 0x24}:
                t = int(k1)
                guns = sorted({k[5] for k, _ in keys if k[:2] == [k0, t]}) if t in JC.ARMED else [0]
                for (f, w, g), cs in JC.table_pics(prog, t, [int(w) for w in r["w13"]], guns or [0]).items():
                    add |= ok({(c[0], c[1]) for c in cs}) - pairs
                    if f not in whole[key]:
                        extra[key].append([(c[0] % n, c[1], c[2], c[3], c[4], c[5], c[6], 0) for c in cs if solid[c[0] % n]])
            rows[key] = (r["name"], pairs, add)
        return rows, extra
    z4 = np.load(str(Path(argv[3]).with_suffix(".npz")))
    raw4 = [(json.loads(str(k)), None) for k in z4["keys"]]
    r4, _ = completed(objs4, raw4)
    m4 = set().union(*[p | a for _, p, a in r4.values()])
    # 1. the palettes
    pal3 = J.Run(argv[5]).pal[256:512].astype(int)
    pals = {1: V.load_palette(B / "v9k/mame/m1").astype(int)[256:512], 2: V.load_palette(B / "v9k/mame2/m2n").astype(int)[256:512]}
    runs4 = Path.home() / "msxports-work/v9k/jy1_runs/mame/j4n"
    pals[4] = V.load_palette(runs4, 40).astype(int)[256:512]
    used = collections.defaultdict(set)
    for r in objs.values():
        for c, p in r["pairs_list"]:
            used[p] |= set(np.unique(cells[c % n][cells[c % n] > 0]).tolist())
    who = collections.defaultdict(set)
    for r in objs.values():
        for p in r["pals"]:
            who[p].add(r["name"])
    same = {}
    print("sprite palette | pens used on map 3 | the same colour on map 1 | on map 2 | on map 4 | who uses it")
    for p in sorted(used):
        ix = [p * 16 + i for i in sorted(used[p])]
        same[p] = {m: int((pal3[ix] == q[ix]).all(1).sum()) for m, q in pals.items()}
        same[p]["pens"] = len(ix)
        print(f"{p} | {len(ix)} | {same[p][1]} | {same[p][2]} | {same[p][4]} | {', '.join(sorted(who[p]))}")
    eq = {m: {p for p in same if same[p][m] == same[p]["pens"]} for m in pals}
    # 2. the pairs
    rows, extra = completed(objs, raw)
    sets = {1: m1, 2: m2, 4: m4}
    rep = {}
    print("\nrow | pairs seen | + the table's frames not seen | in map 1's set | map 2's | map 4's | in any | in any with the same colours | new")
    tot = collections.Counter()
    everything = set()
    for key, (name, pairs, add) in rows.items():
        full = pairs | add
        good = set().union(*[{q for q in full & s if q[1] in eq[m]} for m, s in sets.items()])
        v = [len(pairs), len(add), len(full & m1), len(full & m2), len(full & m4), len(full & (m1 | m2 | m4)), len(good), len(full - good)]
        rep[f"{key[0]}/{key[1]}"] = {"name": name, "pairs": v}
        print(f"{name} | " + " | ".join(map(str, v)))
        everything |= full
    good = set().union(*[{q for q in everything & s if q[1] in eq[m]} for m, s in sets.items()])
    print(f"all: {len(everything)} pairs; in maps 1, 2 or 4 with the same colours {len(good)}; new {len(everything - good)}")
    # 3. the re-cut
    store = []
    for d, pat in (("game", "v9c*.bin"), ("game2", "v9c*.bin"), ("game4", "cells4.bin")):
        for f in sorted((B / "v9k" / d).glob(pat)):
            store.append(unpack(f.read_bytes()))
    S = {}
    for nm, a in zip(("1", "1", "1", "1", "2", "2", "2", "4"), store):
        for q in a:
            S.setdefault(canon(q), nm)
    f4 = np.load(B / "v9k/game4/fit4.npz", allow_pickle=True)
    fits = {"map 2's banks": (np.array(s2["bank_of"])[:16], np.array(s2["penmap"])[:16]), "map 4's banks": (np.array(f4["bank_of"])[:16], np.array(f4["penmap"])[:16])}
    allpics = [((k[0], k[1]), [(c % n, p, bool(fx), bool(fy), x, y, bool(fl), 0) for c, p, fx, fy, x, y, fl in pc if solid[c % n]]) for k, pc in raw]
    bykey = collections.defaultdict(list)
    for name, r in objs.items():                      # the rows with no anchor (bullets, shots): a picture a cell
        k0, k1 = name.split("/")
        if k0 in "hpl" or not any(k == (k0, int(k1)) for k, _ in allpics):
            for c, p in r["pairs_list"]:
                if p != 15 and solid[c % n]:
                    bykey[(k0, int(k1))].append([(c % n, p, False, False, 0, 0, False, 0)])
    for key, pc in allpics + [(k, pc) for k, l in extra.items() for pc in l]:
        pc = [q for q in pc if q[1] != 15][::-1]
        if pc:
            bykey[key].append(pc)
    for fit, (bank_of, penmap) in fits.items():
        b = np.array([q if q > 0 else 9 for q in bank_of])            # 9: no bank of that map's holds it (bank 0: its scenery's)
        nob = {p for p in range(16) if b[p] == 9}

        def img(code, pal, fx, fy):
            pens = cells[code % n]
            v = np.where(pens > 0, penmap[pal][pens] if pal not in nob else pens, 0).astype(np.uint8)
            v = v[:, ::-1] if fx else v
            return np.ascontiguousarray(v[::-1] if fy else v)
        print(f"\nre-cut with {fit} (palettes with no sprite bank there: {sorted(p for p in nob if p in used)}): row | pieces before / after | cells | "
              "byte for byte in map 1's, 2's, 4's files | new (of them in a palette with no bank there)")
        fresh, total, lay = {}, set(), set()
        for key, pcs in bykey.items():
            if key == ("r", 0):
                continue
            new, NC, st = RC.recut_all(pcs, img, b)
            hit = collections.Counter()
            own = nb = 0
            for a, bk in zip(NC.imgs, NC.banks):
                c = canon(np.asarray(a))
                at = S.get(c) if bk != 9 else None
                if at:
                    hit[at] += 1
                else:
                    own += 1
                    nb += bk == 9
                    fresh.setdefault(c + bytes([int(bk == 9)]), key)
                (lay if key in LAYERS else total).add(c)
            nm = objs[f"{key[0]}/{key[1]}"]["name"]
            rep[f"{key[0]}/{key[1]}"][fit] = [sum(map(len, pcs)), sum(map(len, new)), len(NC.imgs), dict(hit), own, nb]
            print(f"{nm} | {sum(map(len, pcs))} / {sum(map(len, new))} | {len(NC.imgs)} | {hit['1']}, {hit['2']}, {hit['4']} | {own} ({nb})")
        ns = {c: k for c, k in fresh.items() if k not in LAYERS}
        by = collections.Counter(objs[f"{k[0]}/{k[1]}"]["name"] for k in ns.values())
        print(f"together, without RoboCop, the flights, the cab and the rail: {len(total)} cells, {len(ns)} new, {len(ns) * 128} bytes before any packing: {dict(by.most_common())}")
        print(f"the flights, the cab and the rail as 16 x 16 cells: {len(lay)}")
        rep["all " + fit] = [len(total), len(ns), dict(by)]
    # 4. RoboCop
    frs = MK.robo_frames(prog)
    fcodes = {i: {(c & ~1) + k if tall else c for c, dx, dy, tall in fr["pieces"] for k in ((0, 1) if tall else (0,))} for i, fr in enumerate(frs)}
    rp = {q[0] for q in objs["r/0"]["pairs_list"] if q[1] == 0 and solid[q[0] % n]}
    r4p = {q[0] for q in objs4["r/0"]["pairs_list"] if q[1] == 0}
    nw = {c for c in rp if (c, 0) not in m1}
    robo = {"cells he shows (palette 0)": len(rp), "in map 1's records": len(rp) - len(nw), "not there but on map 4": sorted(f"{c:03X}" for c in nw & r4p),
            "new": sorted(f"{c:03X}" for c in nw - r4p), "frames holding the new ones": [f"{i:02X}" for i, cs in fcodes.items() if cs & (nw - r4p)]}
    print("\nRoboCop:", robo)
    rep["RoboCop"] = robo
    rep["palettes"] = same
    json.dump(rep, open(argv[4], "w"), indent=0)


if __name__ == "__main__":
    main(sys.argv)
