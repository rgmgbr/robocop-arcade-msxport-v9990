#!/usr/bin/env python3
"""otcells.py: the sprite cells map 7 asks of the ROM, against what maps 1 to 6 already hold (section f of step ot1's survey,
2026-12-23); after oc1's occells.py.

    otcells.py OBJS.npz ROUND5.json ROUND4.json ROUND7.json ROUND8.json OUT.json RUN
        (OBJS.npz: otcom.py jyobjs's here, its .json beside it; the others: the objs.json of nf1, jy1, om1 and oc1)

A cell is 16 x 16 at 4 bits (128 bytes), kept in one orientation; (arcade cell, palette) pairs before the re-cut; tools/v9k/v9recut.py
then cuts every picture again to its pixels. The pictures are those the runs showed (jyobjs.py), the types of the frame tables
completed with the frames the runs did not show. The maps are the code's: 1, 2 = rounds 1, 2; 4 = round 4; 3 = round 5; 5 = round 7;
6 = round 8.
1. The pairs by type: in the sets of maps 1 to 6 with the same colours, new.
2. The re-cut cells by type, byte for byte in the files of cells (build/v9k: game v9c*.bin, game2 v9c*.bin, game3 cells3.bin, game4
   cells4.bin, r7 cells7.bin, r8 cells8.bin) when the pictures take round 8's banks and pens (r8/fit8.npz, with its own rows for the dome
   robot, the turret, the cage, the bar and the spike); the new ones by type. $25 is counted apart (the plan's layer; otboss.py counts
   its patterns); the spike and the beams are counted, though the plan has them in the layer.
3. RoboCop's cells in no set yet.
4. The spike and the beams in 8 x 8 patterns on the world's grid, equal ones once, and how many are round 8's.
5. The kidnapper and the president: their cells before and after the re-cut, for sprites."""
import collections
import json
import os
import sys
from pathlib import Path

import numpy as np

os.environ["V9K_MAP"] = "1"                     # mkv9game is map 1's; the shared module needs nothing of the map's
sys.path.insert(0, str(Path(__file__).resolve().parent))
import otcom as O  # noqa: E402

J = O.J
import jycells as JC  # noqa: E402

V, MK, RC, B = J.V, JC.MK, JC.RC, JC.B
LAYERS = {("o", 0x25)}
SEEN_ONLY = {0x02, 0x17, 0x18, 0x1C, 0x1E, 0x25, 0x26, 0x27, 0x28, 0x1A, 0x1B, 0x21, 0x22, 0x23, 0x24, 0x2A, 0x2C, 0x2D}
GRID = (0x17, 0x18)
ROWS = {("o", 0x1C): {13: 20}, ("o", 0x1F): {0: 21}, ("l", 0): {14: 22}, ("o", 0x11): {12: 23}, ("o", 0x17): {12: 26}}      # oc3_sprites.py's ROW_*
NONE = {1, 2, 5, 13, 14}                        # palettes with no place in rounds 4 and 8's sprite banks (their colours here are others)
FILES = (("1", "game", "v9c*.bin"), ("2", "game2", "v9c*.bin"), ("3", "game3", "cells3.bin"), ("4", "game4", "cells4.bin"), ("5", "r7", "cells7.bin"), ("6", "r8", "cells8.bin"))


def canon(a):
    return min(q.tobytes() for q in (a, a[:, ::-1], a[::-1], a[::-1, ::-1]))


def unpack(b):
    a = np.frombuffer(b, np.uint8).reshape(-1, 16, 8)
    return np.stack([a >> 4, a & 15], -1).reshape(-1, 16, 16)


def main(argv):
    if len(argv) != 8:
        sys.exit(__doc__)
    prog, cells = J.prog(), J.cells()
    n = len(cells)
    solid = (cells != 0).any((1, 2))
    out = Path(argv[6])
    assert not out.exists() or "pairs_list" not in out.read_text(), "OUT.json is one of the inputs"
    z = np.load(argv[1])
    raw = [(json.loads(str(k)), [tuple(q) for q in json.loads(str(v))]) for k, v in zip(z["keys"], z["pics"])]
    objs, objs3, objs4, objs5, objs6 = (json.load(open(p)) for p in (Path(argv[1]).with_suffix(".json"), *argv[2:6]))
    ok = lambda s: {(c % n, p) for c, p in s if solid[c % n]}                       # noqa: E731
    m1 = ok(JC.map1_pairs()[0])
    s2 = np.load(B / "v9k/map2_m2f/sprites2.npz", allow_pickle=True)                # map 2's enemies, from its index (as jycells.main)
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
        """{row: (name, pairs, pairs of the table's frames not seen)}, {row: pictures of those}"""
        rows, extra, whole = {}, collections.defaultdict(list), collections.defaultdict(set)
        for k in keys:
            whole[(k[0], k[1])].add(k[2])
        for name, r in o.items():
            k0, k1 = name.split("/")
            key = (k0, int(k1))
            pairs, add = ok({tuple(q) for q in r["pairs_list"] if q[1] != 15}), set()
            if k0 == "o" and int(k1) not in SEEN_ONLY:
                t = int(k1)
                guns = sorted({k[5] for k in keys if k[:2] == [k0, t]}) if t in JC.ARMED else [0]
                for (f, w, g), cs in JC.table_pics(prog, t, [int(w) for w in r["w13"]], guns or [0]).items():
                    add |= ok({(c[0], c[1]) for c in cs}) - pairs
                    if f not in whole[key]:
                        extra[key].append([(c[0] % n, c[1], c[2], c[3], c[4], c[5], c[6], 0) for c in cs if solid[c[0] % n]])
            rows[key] = (r["name"], pairs, add)
        return rows, extra

    def keys_of(p):
        q = Path(p).with_suffix(".npz")
        return [json.loads(str(k)) for k in np.load(q)["keys"]] if q.exists() else []
    sets = {"1": m1, "2": m2}
    for m, o, p in (("3", objs3, argv[2]), ("4", objs4, argv[3]), ("5", objs5, argv[4]), ("6", objs6, argv[5])):
        r, _ = completed(o, keys_of(p))
        sets[m] = set().union(*[a | b for _, a, b in r.values()])
    # the palettes that show the same colours there
    home = Path.home() / "msxports-work/v9k"
    here = J.Run(argv[7]).pal[256:512].astype(int)
    pals = {"1": V.load_palette(B / "v9k/mame/m1").astype(int)[256:512], "2": V.load_palette(B / "v9k/mame2/m2n").astype(int)[256:512],
            "3": V.load_palette(home / "nf1_runs/mame/n5n", 40).astype(int)[256:512], "4": V.load_palette(home / "jy1_runs/mame/j4n", 40).astype(int)[256:512],
            "5": V.load_palette(home / "om1_runs/mame/n7n", 40).astype(int)[256:512], "6": V.load_palette(home / "oc1_runs/mame/n8n", 40).astype(int)[256:512]}
    used = collections.defaultdict(set)
    for r in objs.values():
        for c, p in r["pairs_list"]:
            used[p] |= set(np.unique(cells[c % n][cells[c % n] > 0]).tolist())
    eq = {m: {p for p in used if (here[[p * 16 + i for i in sorted(used[p])]] == q[[p * 16 + i for i in sorted(used[p])]]).all()} for m, q in pals.items()}
    print("the sprite palettes whose used pens show the same colours on map 1 .. 6:", {m: sorted(v) for m, v in eq.items()}, "; used here:", sorted(used))
    # 1. the pairs
    rows, extra = completed(objs, [k for k, _ in raw])
    rep = {}
    print("\nrow | pairs seen | + the table's frames not seen | in map 1's set | 2's | 3's | 4's | 5's | 6's | in any | in any with the same colours | new")
    everything = set()
    for key, (name, pairs, add) in rows.items():
        full = pairs | add
        good = set().union(*[{q for q in full & s if q[1] in eq[m]} for m, s in sets.items()])
        v = [len(pairs), len(add)] + [len(full & s) for s in sets.values()] + [len(full & set().union(*sets.values())), len(good), len(full - good)]
        rep[f"{key[0]}/{key[1]}"] = {"name": name, "pairs": v, "new": sorted(f"{c:03X}/{p}" for c, p in full - good)[:60]}
        print(f"{name} | " + " | ".join(map(str, v)))
        everything |= full
    good = set().union(*[{q for q in everything & s if q[1] in eq[m]} for m, s in sets.items()])
    print(f"all: {len(everything)} pairs; in maps 1 to 6 with the same colours {len(good)}; new {len(everything - good)}")
    # 2. the re-cut
    S = {}
    for m, d, pat in FILES:
        for f in sorted((B / "v9k" / d).glob(pat)):
            for q in unpack(f.read_bytes()):
                S.setdefault(canon(q), m)
    f8 = np.load(B / "v9k/r8/fit8.npz", allow_pickle=True)
    bank_of, penmap = np.array(f8["bank_of"]), np.array(f8["penmap"])
    b = np.array([q if q > 0 and i not in NONE else 9 for i, q in enumerate(bank_of)])            # 9: no bank of round 8's holds it
    b[22] = 0                                                                                      # (the cage: the scenery's bank)

    def img(code, row, fx, fy):
        pens = cells[code % n]
        v = np.where(pens > 0, penmap[row][pens] if b[row] != 9 else pens, 0).astype(np.uint8)
        v = v[:, ::-1] if fx else v
        return np.ascontiguousarray(v[::-1] if fy else v)

    def rowed(key, pc):
        r = ROWS.get(key, {})
        return [(c, r.get(p, p), fx, fy, x, y, fl, z_) for c, p, fx, fy, x, y, fl, z_ in pc]
    allpics = [((k[0], k[1]), [(c % n, p, bool(fx), bool(fy), x, y, bool(fl), 0) for c, p, fx, fy, x, y, fl in pc if solid[c % n]]) for k, pc in raw]
    bykey = collections.defaultdict(list)
    for name, r in objs.items():                      # the rows with no anchor (bullets, shots): a picture a cell
        k0, k1 = name.split("/")
        if k0 in "hpl" or not any(k == (k0, int(k1)) for k, _ in allpics):
            for c, p in r["pairs_list"]:
                if p != 15 and solid[c % n]:
                    bykey[(k0, int(k1))].append(rowed((k0, int(k1)), [(c % n, p, False, False, 0, 0, False, 0)]))
    for key, pc in allpics + [(k, pc) for k, l in extra.items() for pc in l]:
        pc = [q for q in pc if q[1] != 15][::-1]
        if pc:
            bykey[key].append(rowed(key, pc))
    print("\nre-cut with round 8's banks: row | pieces before / after | cells | byte for byte in map 1's, 2's, 3's, 4's, 5's, 6's files | new (of them in a palette with no bank there)")
    fresh, total, lay = {}, set(), set()
    for key, pcs in bykey.items():
        if key == ("r", 0):
            continue
        new, NC, st = RC.recut_all(pcs, img, b)
        hit, own, nb = collections.Counter(), 0, 0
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
        rep[f"{key[0]}/{key[1]}"]["recut"] = [sum(map(len, pcs)), sum(map(len, new)), len(NC.imgs), dict(hit), own, nb]
        print(f"{nm} | {sum(map(len, pcs))} / {sum(map(len, new))} | {len(NC.imgs)} | {', '.join(str(hit[m]) for m in '123456')} | {own} ({nb})")
    ns = {c: k for c, k in fresh.items() if k not in LAYERS}
    by = collections.Counter(objs[f"{k[0]}/{k[1]}"]["name"] for k in ns.values())
    ng = {c: k for c, k in ns.items() if k[1] not in GRID or k[0] != "o"}
    print(f"together, without RoboCop and $25: {len(total)} cells, {len(ns)} new, {len(ns) * 128} bytes before any packing: {dict(by.most_common())}")
    print(f"without the spike and the beams too: {len(ng)} new, {len(ng) * 128} bytes; $25 as 16 x 16 cells: {len(lay)}")
    rep["all"] = [len(total), len(ns), dict(by)]
    # 3. RoboCop
    frs = MK.robo_frames(prog)
    fcodes = {i: {(c & ~1) + k if tall else c for c, dx, dy, tall in fr["pieces"] for k in ((0, 1) if tall else (0,))} for i, fr in enumerate(frs)}
    rp = {q[0] for q in objs["r/0"]["pairs_list"] if q[1] == 0 and solid[q[0] % n]}
    late = {q[0] for o in (objs3, objs4, objs5, objs6) for q in o["r/0"]["pairs_list"] if q[1] == 0}
    nw = {c for c in rp if (c, 0) not in m1}
    robo = {"cells he shows (palette 0)": len(rp), "in map 1's records": len(rp) - len(nw), "not there but on maps 3 to 6": sorted(f"{c:03X}" for c in nw & late),
            "new": sorted(f"{c:03X}" for c in nw - late), "frames holding the new ones": [f"{i:02X}" for i, cs in fcodes.items() if cs & (nw - late)]}
    print("\nRoboCop:", robo)
    rep["RoboCop"] = robo
    # 4. the spike and the beams in patterns of 8 x 8
    z6 = np.load(Path(argv[5]).with_suffix(".npz")) if Path(argv[5]).with_suffix(".npz").exists() else None
    raw6 = [(json.loads(str(k)), [tuple(q) for q in json.loads(str(v))]) for k, v in zip(z6["keys"], z6["pics"])] if z6 is not None else []

    def patterns(rw, typ):
        frames = {}
        for k, pc in rw:
            if k[0] == "o" and k[1] == typ and all(q[1] != 15 for q in pc):
                xs, ys = [q[4] for q in pc], [q[5] for q in pc]
                if (k[2], k[4]) not in frames or len(pc) > frames[k[2], k[4]][0]:
                    frames[k[2], k[4]] = (len(pc), pc, min(xs), min(ys), max(xs) + 16, max(ys) + 16)
        pats = {}
        for (fr, face), (_, pc, x0, y0, x1, y1) in sorted(frames.items()):
            im = np.zeros((-(-(y1 - y0) // 8) * 8, -(-(x1 - x0) // 8) * 8), np.uint8)
            for c, p, fx, fy, x, y, *_ in pc:
                q = V.cell_pens(cells, c % n, fx, fy)
                v = im[y - y0:y - y0 + 16, x - x0:x - x0 + 16]
                v[:] = np.where(q > 0, q, v)
            g = im.reshape(im.shape[0] // 8, 8, im.shape[1] // 8, 8).transpose(0, 2, 1, 3).reshape(-1, 64)
            pats[fr, face] = {q.tobytes() for q in g if (q > 0).any()}
        return pats
    for typ, what in ((0x17, "the spike"), (0x18, "the beams")):
        a, c6 = patterns(raw, typ), patterns(raw6, typ)
        u, u6 = set().union(*a.values()) if a else set(), set().union(*c6.values()) if c6 else set()
        print(f"{what}: {', '.join(f'{f}/{k}: {len(v)}' for (f, k), v in a.items())} (frame/facing: patterns of 8 x 8); together {len(u)}, {len(u & u6)} of them round 8's (of its {len(u6)})")
        rep[what] = [len(u), len(u & u6), len(u6)]
    # 5. the two of the last scene as sprites
    for key in (("o", 0x27), ("o", 0x28), ("o", 0x26)):
        pcs = [pc for k, pc in allpics if k == key and all(q[1] != 15 for q in pc)]
        nm = objs[f"{key[0]}/{key[1]}"]["name"]
        print(f"{nm}: {len(pcs)} pictures seen; the most cells in one {max(map(len, pcs))}; the size {max(max(q[4] for q in pc) - min(q[4] for q in pc) + 16 for pc in pcs)} x "
              f"{max(max(q[5] for q in pc) - min(q[5] for q in pc) + 16 for pc in pcs)}")
    json.dump(rep, open(out, "w"), indent=0, default=int)


if __name__ == "__main__":
    main(sys.argv)
