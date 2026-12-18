#!/usr/bin/env python3
"""jycells.py: the sprite cells map 4 asks of the ROM, against what maps 1 and 2 already hold (section f of step jy1's
survey, 2026-12-18).

    jycells.py OBJS.npz OBJS.json OUT.json RUN        (jyobjs.py's output; RUN: any run, for the palette)

As tools/v9k/mkv9game.py counts them: a cell is 16 x 16 at 4 bits (128 bytes), stored in one orientation, (arcade cell,
palette) pairs before the re-cut; then tools/v9k/v9recut.py cuts every picture again to its pixels. The pictures are
those the runs showed (jyobjs.py: one a type, frame, +$13, facing and gun), the types of the frame tables completed
with the frames the runs did not show (enemy_frames.frame_set, the guns seen).
1. The pairs: in map 1's set (mkv9game's own: run here into a scratch folder with its cell table kept), in map 2's (the
   pairs of map2_m2f/sprites2.npz's index built again), new.
2. The palettes: which of the sixteen sprite palettes have the same colours on maps 1, 2 and 4 (stage palettes).
3. The re-cut cells by type, and how many of them are in the two stores (build/v9k/game, game2: v9c*.bin) byte for byte
   when map 4's pictures take map 2's banks and pens (the fit of map2_m2f), or map 1's.
4. One total for a map 4 that keeps map 2's three sprite banks: its own palettes 1, 2 and 14, which have no place there,
   in a bank of their own (the scenery's: jybanks.py), the other cells not in the stores, the hit flash's cells (every
   picture of a type that flashes, in palette 15) and RoboCop's four held frames."""
import collections
import json
import os
import struct
import sys
import tempfile
from pathlib import Path

import numpy as np

os.environ["V9K_MAP"] = "1"                     # mkv9game is map 1's; jycom needs nothing of the map's
sys.path.insert(0, str(Path(__file__).resolve().parent))
import jycom as J  # noqa: E402

V = J.V
import mkv9game as MK  # noqa: E402
import v9recut as RC  # noqa: E402
from enemy_frames import ARMED, frame_set, gun as gun_rec  # noqa: E402

B = J.REPO / "build"
CLASS = {0: 2, 15: 2}
MACHINES = {("o", 0x22), ("o", 0x23), ("o", 0x24), ("o", 0x1A), ("o", 0x21)}


def map1_pairs():
    """mkv9game's (cell, palette) table for map 1, its own code run into a scratch folder."""
    keep = []
    orig = MK.Pics

    class Spy(orig):
        def __init__(self, c):
            super().__init__(c)
            keep.append(self)
    MK.Pics = Spy
    import contextlib
    import io
    try:
        with tempfile.TemporaryDirectory(dir=J.OUT) as top, contextlib.redirect_stdout(io.StringIO()):
            (Path(top) / "conv").symlink_to(B / "conv")
            d = str(Path(top) / "v9k" / "game")
            Path(d).mkdir(parents=True)
            MK.main(["mkv9game.py", str(J.SET), str(B / "arcade/maincpu.bin"), str(B / "v9k/mame/m1"), str(B / "v9k/map1_A"), d])
    except Exception as ex:                       # its last steps need map 2's data: the cells are all taken before them
        import traceback
        tb = [f for f in traceback.extract_tb(ex.__traceback__) if f.filename.endswith("mkv9game.py")]
        print(f"(mkv9game stopped at its line {tb[-1].lineno}: {ex!r} {getattr(ex, 'filename', '')})", file=sys.stderr)
    finally:
        MK.Pics = orig
    return set(keep[0].cell_id), keep[0]


def comp(prog, typ, f, face):
    L32 = lambda a: struct.unpack_from(">I", prog, a)[0]          # noqa: E731
    if typ == 0x05:
        e = []
        for table, i in zip((0x3900A, 0x39086, 0x390E6), ((1, 1, 1), (2, 1, 2), (3, 2, 3), (4, 2, 4), (5, 3, 5))[f - 1]):
            e += MK.enemy_ents(prog, L32(table + 4 * (i - 1)), face, 0)
        return MK.mxc06_cells(e, 0, 0)
    if typ == 0x06:
        return MK.mxc06_cells(MK.enemy_ents(prog, L32(0x39182 + 4 * (f - 1)), False, 0), 0, 0)
    return MK.mxc06_cells(MK.enemy_ents(prog, L32(L32(0x39716 + 4 * (typ - 0x0D)) + 4 * (f - 1)), face, 4), 0, 0)


def table_pics(prog, typ, w13, guns):
    """{(frame, +$13, gun): cells} of a type's frame table."""
    out = {}
    if typ == 0x05:
        return {(f, 0, 0): comp(prog, 5, f, False) for f in range(1, 6)}
    if typ == 0x06:
        return {(f, 4, 0): comp(prog, 6, f, False) for f in range(1, 3)}
    if typ == 0x0E:
        return {(f, 4, 0): comp(prog, 14, f, False) for f in range(1, 7)}
    for f, at in enumerate(frame_set(prog, typ), 1):
        for w in w13:
            for g in guns:
                gr = gun_rec(prog, typ, f, g) if typ in ARMED and g else None
                out[(f, w, g)] = MK.mxc06_cells(MK.enemy_ents(prog, at, False, w, gr), 0, 0)
    return out


def main(argv):
    if len(argv) < 5:
        sys.exit(__doc__)
    prog = J.prog()
    cells = J.cells()
    n = len(cells)
    solid = (cells != 0).any((1, 2))
    z = np.load(argv[1])
    pics = {tuple(json.loads(str(k))): [tuple(q) for q in json.loads(str(v))] for k, v in zip(z["keys"], z["pics"])} if False else \
        [(json.loads(str(k)), [tuple(q) for q in json.loads(str(v))]) for k, v in zip(z["keys"], z["pics"])]
    objs = json.load(open(argv[2]))
    m1, P1 = map1_pairs()
    m1 = {(c % n, p) for c, p in m1 if solid[c % n]}
    s2 = np.load(B / "v9k/map2_m2f/sprites2.npz", allow_pickle=True)
    ix2 = json.loads(str(s2["index"]))
    m2 = set()
    t2 = collections.defaultdict(lambda: collections.defaultdict(set))
    for g, typ, pal, frame, kind, face, rid in ix2:
        if g == "enemies":
            t2[typ][pal].add((frame, kind))
    for typ, pp in t2.items():
        for w, fr in pp.items():
            for f, k in fr:
                f = int(f)
                if typ in (5, 6, 0x0E):
                    cs = comp(prog, typ, f if typ != 6 else 1 + (f - 1) // MK.WHEEL_T, False)
                    if w == 15:
                        cs = [(c[0], 15) + c[2:] for c in cs]
                else:
                    at = frame_set(prog, typ)[f - 1]
                    cs = MK.mxc06_cells(MK.enemy_ents(prog, at, False, w, gun_rec(prog, typ, f, k) if typ in ARMED and k else None), 0, 0)
                m2 |= {(c[0] % n, c[1]) for c in cs if solid[c[0] % n]}
    types1 = sorted({0x01, 0x02, 0x05, 0x06, 0x08, 0x0E, 0x1D, 0x2B})
    # the palettes
    pal4 = J.Run(argv[4]).pal[256:512].astype(int)
    pal1 = V.load_palette(B / "v9k/mame/m1").astype(int)[256:512]
    pal2 = V.load_palette(B / "v9k/mame2/m2n").astype(int)[256:512]
    used = collections.defaultdict(set)
    for r in objs.values():
        for c, p in r["pairs_list"]:
            used[p] |= set(np.unique(cells[c][cells[c] > 0]).tolist())
    same = {}
    for p in sorted(used):
        pens = sorted(used[p])
        eq = lambda q: int((pal4[[p * 16 + i for i in pens]] == q[[p * 16 + i for i in pens]]).all(1).sum())   # noqa: E731
        same[p] = {"pens used": len(pens), "equal on map 1": eq(pal1), "equal on map 2": eq(pal2)}
    print("sprite palette | pens used on map 4 | the same colour on map 1 | on map 2")
    for p, r in same.items():
        print(f"{p} | {r['pens used']} | {r['equal on map 1']} | {r['equal on map 2']}")
    P_eq1 = {p for p in same if same[p]["equal on map 1"] == same[p]["pens used"]}
    P_eq2 = {p for p in same if same[p]["equal on map 2"] == same[p]["pens used"]}
    # the rows: pairs seen, the table's frames not seen
    rows = {}
    allpics = []
    for k, pc in pics:
        key = (k[0], k[1])
        allpics.append((key, [(c % n, p, bool(fx), bool(fy), x, y, bool(fl), 0) for c, p, fx, fy, x, y, fl in pc if solid[c % n]]))
    extra = collections.defaultdict(list)
    whole = collections.defaultdict(set)              # the frames jyobjs.py kept a whole picture of
    for k, _ in pics:
        whole[(k[0], k[1])].add(k[2])
    # RoboCop by his parts (the legs, the torso, the flash: his own frame table), as the generator groups them
    frs = MK.robo_frames(prog)
    fcodes = {i: {(c & ~1) + k if tall else c for c, dx, dy, tall in fr["pieces"] for k in ((0, 1) if tall else (0,))} for i, fr in enumerate(frs)}
    rp = {q[0] for q in objs["r/0"]["pairs_list"] if q[1] == 0 and solid[q[0] % n]}
    new_codes = {c for c in rp if (c, 0) not in m1}
    robo = {"cells he shows (palette 0)": len(rp), "in map 1's records": len(rp) - len(new_codes), "new": sorted(f"{c:03X}" for c in new_codes),
            "frames holding the new ones": [f"{i:02X}" for i, cs in fcodes.items() if cs & new_codes],
            "cells in no frame": sorted(f"{c:03X}" for c in new_codes if not any(c in cs for cs in fcodes.values()))}
    print("RoboCop:", robo)
    for name, r in objs.items():
        k0, k1 = name.split("/")
        key = (k0, int(k1))
        pairs = {tuple(q) for q in r["pairs_list"] if q[1] != 15}
        add = set()
        if k0 == "o" and int(k1) not in (0x1A, 0x21, 0x22, 0x23, 0x24, 0x19, 0x1B, 0x12, 0x1E):
            t = int(k1)
            guns = sorted({json.loads(str(q))[5] for q in z["keys"] if json.loads(str(q))[:2] == [k0, t]}) if t in ARMED else [0]
            w13 = [int(w) for w in r["w13"]]
            try:
                for (f, w, g), cs in table_pics(prog, t, w13, guns).items():
                    new = {(c[0] % n, c[1]) for c in cs if solid[c[0] % n]} - pairs
                    if new:
                        add |= new
                    if f not in whole[key]:
                        extra[key].append([(c[0] % n, c[1], c[2], c[3], c[4], c[5], c[6], 0) for c in cs if solid[c[0] % n]])
            except Exception as ex:
                print("no table for", name, repr(ex)[:100])
        full = pairs | add
        in1 = full & m1
        in2 = full & m2
        rows[key] = {"name": r["name"], "pairs": len(pairs), "table adds": len(add), "in map 1": len(in1), "in map 2": len(in2),
                     "in either": len(in1 | in2),
                     "in either, same colours": len({q for q in in1 if q[1] in P_eq1} | {q for q in in2 if q[1] in P_eq2}),
                     "new": len(full - m1 - m2)}
    # the re-cut
    store = []
    for d in ("game", "game2"):
        for f in sorted((B / "v9k" / d).glob("v9c*.bin")):
            a = np.frombuffer(f.read_bytes(), np.uint8).reshape(-1, 16, 8)
            store.append(np.stack([a >> 4, a & 15], -1).reshape(-1, 16, 16))
    store = np.concatenate(store)
    canon = lambda a: min(q.tobytes() for q in (a, a[:, ::-1], a[::-1], a[::-1, ::-1]))      # noqa: E731
    S = {canon(a) for a in store}
    sp1 = np.load(B / "v9k/map1_A/sprites.npz")
    fits = {"own": (np.array([{0: 2, 4: 3}.get(p, 1 + p % 3) for p in range(16)]), np.tile(np.arange(16), (16, 1))),
            "map 2's": (s2["bank_of"], s2["penmap"]), "map 1's": (sp1["bank_of"], sp1["penmap"])}
    b4, p4 = np.array(s2["bank_of"]).copy(), np.array(s2["penmap"]).copy()
    for p in (1, 2, 14):
        b4[p], p4[p] = 4, np.arange(16)
    fits["map 4's"] = (b4, p4)
    fits["the flash"] = (b4, p4)
    bykey = collections.defaultdict(list)
    for name, r in objs.items():                      # the rows with no anchor (bullets, shots, the lift): a picture a cell
        k0, k1 = name.split("/")
        if k0 in "hpl" or not any(k == (k0, int(k1)) for k, _ in allpics):
            for c, p in r["pairs_list"]:
                if p != 15:
                    bykey[(k0, int(k1))].append([(c % n, p, False, False, 0, 0, False, 0)])
    flashed = collections.defaultdict(list)
    for key, pc in allpics + [(k, pc) for k, l in extra.items() for pc in l]:
        green = [(q[0], 15) + tuple(q[2:]) for q in pc][::-1]
        if green and objs[f"{key[0]}/{key[1]}"]["flash"] and key[0] == "o":
            flashed[key].append(green)
        pc = [q for q in pc if q[1] != 15][::-1]
        if pc:
            bykey[key].append(pc)
    res = {}
    for fit, (bank_of, penmap) in fits.items():
        bank_of = np.array([b if b > 0 else 3 for b in bank_of])

        def piece_img(code, pal, fx, fy):
            pens = cells[code % n]
            v = np.where(pens > 0, penmap[pal][pens], 0).astype(np.uint8)
            if fit == "own":                                  # pens of two palettes of one bank stay apart
                v = np.where(pens > 0, pens, 0).astype(np.uint8)
            v = v[:, ::-1] if fx else v
            return np.ascontiguousarray(v[::-1] if fy else v)
        total, fresh = set(), {}
        for key, pcs in (flashed if fit == "the flash" else bykey).items():
            if fit != "own" and key == ("r", 0):
                continue                                  # (his records are grouped by part: the line RoboCop above)
            if fit == "own":
                # a class a palette: the cells by type, whatever the banks
                new, NC, st = RC.recut_all(pcs, piece_img, np.arange(16))
            else:
                new, NC, st = RC.recut_all(pcs, piece_img, bank_of)
            ids = {canon(np.asarray(a)) + bytes([int(b) if fit == "own" else 0]) for a, b in zip(NC.imgs, NC.banks)}
            total |= {(i if fit == "own" else i[:-1]) for i in ids}
            r = res.setdefault(key, {})
            r[fit] = len(NC.imgs)
            if fit != "own":
                r[fit + " in the stores"] = sum(1 for a in NC.imgs if canon(np.asarray(a)) in S)
                for a in NC.imgs:
                    c = canon(np.asarray(a))
                    if c not in S:
                        fresh.setdefault(c, key)
            r["pieces " + fit] = [sum(len(p) for p in pcs), sum(len(p) for p in new)]
        res.setdefault(("all", 0), {})[fit] = len(total)
        if fit != "own":
            by = collections.Counter(objs[f"{k[0]}/{k[1]}"]["name"] for k in fresh.values())
            res[("all", 0)][fit + ": not in the stores"] = [len(fresh), dict(by.most_common())]
    print("\nrow | pairs seen | + frames not seen | in map 1's set | in map 2's | in either | the same colours | new | re-cut cells | with map 2's "
          "banks: in the stores | with map 1's: in the stores")
    for key, r in rows.items():
        q = res.get(key, {})
        r.update({k: v for k, v in q.items()})
        print(f"{r['name']} | {r['pairs']} | {r['table adds']} | {r['in map 1']} | {r['in map 2']} | {r['in either']} | "
              f"{r['in either, same colours']} | {r['new']} | {q.get('own', '-')} | {q.get(chr(109) + 'ap 2' + chr(39) + 's in the stores', '-')} of "
              f"{q.get(chr(109) + 'ap 2' + chr(39) + 's', '-')} | {q.get(chr(109) + 'ap 1' + chr(39) + 's in the stores', '-')} of {q.get(chr(109) + 'ap 1' + chr(39) + 's', '-')}")
    allp = {tuple(q) for r in objs.values() for q in r["pairs_list"] if q[1] != 15}
    print(f"all: {len(allp)} pairs seen; {len(allp & (m1 | m2))} of them in maps 1 or 2's sets, {len(allp - m1 - m2)} new; map 1's set "
          f"{len(m1)} pairs, map 2's enemies {len(m2)}; the stores {len(store)} cells ({len(S)} distinct with their flips)")
    print("all re-cut:", res[("all", 0)])
    a4, fl = res[("all", 0)]["map 4's: not in the stores"], res[("all", 0)]["the flash: not in the stores"]
    held = len(robo["new"])
    tot = a4[0] + fl[0] + 2 * held
    print(f"map 4 with map 2's banks, its own palettes 1, 2 and 14 in a bank of their own: {a4[0]} new cells {a4[1]}; the hit flash of the types that "
          f"flash {fl[0]} {fl[1]}; RoboCop's held frames {held}, and as many in the flash: {tot} cells, {tot * 128} bytes before any packing")
    json.dump({"palettes": same, "rows": {f"{k[0]}/{k[1]}": v for k, v in rows.items()}, "all": res[("all", 0)], "map1": len(m1), "map2": len(m2)},
              open(argv[3], "w"), indent=0)


if __name__ == "__main__":
    main(sys.argv)
