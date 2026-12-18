#!/usr/bin/env python3
"""jyobjs.py: every object of map 4 as the runs show it (sections b, c and f of step jy1's survey, 2026-12-18).

    jyobjs.py OUT.npz OUT.json RUN [RUN ...]

By the owners of jy_own.txt, each shown tick's sprite cells are given to their object. A row a type: its variants, the
spawn records, the draw list(s) its entries came from, the palettes of its cells (15 = the hit flash), the frames (+$12)
seen, the cells: (arcade cell, palette) pairs with a pixel, and the distinct 16 x 16 pictures among them, a cell and its
flips counted once (in the arcade's own colours); the most at once (drawn on the 256 x 240 picture), the range of its
places, the palettes' use. The rows beside the types: RoboCop, his shots by weapon, the enemies' bullets by type, the
solids by type, the lift's platform.
OUT.npz keeps, for the next scripts, each row's pairs and one whole picture a (type, frame, +$13, facing, gun, part)
key: the widest seen away from the screen's edges."""
import collections
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jycom as J  # noqa: E402

GANTRY = set(range(0x4DD, 0x4E3))


def records(run):
    """{record: (type, variant)} from the timeline's spawn lines."""
    out = {}
    for ln in open(run.dir / "timeline.txt"):
        m = re.search(r"\trecord (\d+) \(\$\w+\) \$(\w+) v(\d+) at \((-?\d+), (-?\d+)\)", ln)
        if m:
            out[int(m[1])] = (int(m[2], 16), int(m[3]), int(m[4]), int(m[5]))
    return out


def trace_extra(run):
    """{tick: {'solids': {slot: (type, x, y)}, 'projs': {slot: type}, 'guns': {slot: gun}}}"""
    out = {}
    for ln in open(run.dir / "trace.txt"):
        if not ln.startswith("T "):
            continue
        t = int(ln.split()[1])
        c = {}
        for e in re.search(r"\| C (.*?) \| S", ln)[1].split(";"):
            f = e.split()
            if f:
                c[int(f[0])] = (int(f[2], 16), int(f[3]), int(f[4]))
        p = {}
        for e in re.search(r"\| P (.*?) \| H", ln)[1].split(";"):
            f = e.split()
            if f:
                p[int(f[0])] = int(f[1], 16)
        g = {}
        for e in re.search(r"\| O (.*?) \| P", ln)[1].split(";"):
            f = e.split()
            if f:
                g[int(f[0])] = int(f[16], 16)
        out[t] = (c, p, g)
    return out


def main(argv):
    if len(argv) < 4:
        sys.exit(__doc__)
    cells = J.cells()
    solid_pix = (cells != 0).any((1, 2))
    rows = {}
    pics = {}

    def row(key, name):
        if key not in rows:
            rows[key] = {"name": name, "variants": set(), "records": set(), "lists": collections.Counter(), "pals": collections.Counter(),
                         "frames": set(), "pairs": set(), "most": 0, "most_at": None, "x": [9999, -1], "y": [9999, -1], "flash": False,
                         "ticks": 0, "w13": collections.Counter()}
        return rows[key]
    for name in argv[3:]:
        run = J.Run(name)
        ex = trace_extra(run)
        for rec, (typ, v, x, y) in records(run).items():
            row(("o", typ), J.TYPES.get(typ, hex(typ)))["records"].add(rec)
        for t, (cx, cy, ent) in run.ticks.items():
            if t < 1 or t not in run.own:
                continue
            tr = run.trace.get(t)
            if tr is None:
                continue
            counts, ow = run.own[t]
            # the list of each 8-byte entry
            lst = []
            for k, n in enumerate(counts):
                lst += [k] * n
            byown = collections.defaultdict(list)
            k = 0
            for e in ent:
                o, li = (ow[k], lst[k]) if k < len(ow) and k < len(lst) else ("?", 0)
                k += len(e[2])
                for c in J.V.cells_of([e]):
                    byown[(o, li)].append(c + (bool(e[1] & 0x0800),))
            now = collections.Counter()
            for (o, li), cs in byown.items():
                c, p, g = ex[t]
                frame, pos, gun, key, nm = 0, None, 0, None, None
                if o[0] == "o":
                    b = tr["objs"].get(int(o[1:]))
                    if b is None:
                        continue
                    key, nm, frame, pos, gun = ("o", b["type"]), J.TYPES.get(b["type"], hex(b["type"])), b["frame"], (b["x"], b["y"]), g.get(int(o[1:]), 0)
                elif o[0] == "c":
                    q = c.get(int(o[1:]))
                    if q is None:
                        continue
                    key, nm, pos = ("c", q[0]), f"solid type ${q[0]:X}", q[1:]
                elif o[0] == "p":
                    ty = p.get(int(o[1:]), 0)
                    key, nm = ("p", ty), f"enemy bullet type {ty}"
                elif o[0] == "h":
                    key, nm = ("h", tr["wp"]), f"his shot, weapon {tr['wp']}"
                elif o == "r":
                    key, nm, pos = ("r", 0), "RoboCop", (tr["x"], tr["y"])
                elif o == "l":
                    key, nm = ("l", 0), "lift platform"
                else:
                    key, nm = ("?", 0), "?"
                r = row(key, nm)
                r["ticks"] += 1
                r["lists"][J.LISTS[li]] += 1
                if o[0] == "o":
                    r["variants"].add(b["v"])
                    r["frames"].add(frame)
                    r["w13"][b["pal"]] += 1
                if pos:
                    r["x"] = [min(r["x"][0], pos[0]), max(r["x"][1], pos[0])]
                    r["y"] = [min(r["y"][0], pos[1]), max(r["y"][1], pos[1])]
                vis = False
                pc = []
                for code, pal, fx, fy, x, y, fl in cs:
                    code &= 0x1FFF
                    if code < len(solid_pix) and not solid_pix[code]:
                        continue
                    if -16 < x < 256 and J.VIS0 - 16 < y < 248:
                        vis = True
                        r["pairs"].add((code, pal))
                        r["pals"][pal] += 1
                        if pal == 15:
                            r["flash"] = True
                    if pos:
                        pc.append((code, pal, fx, fy, x - (pos[0] - cx), y - (pos[1] - cy), fl))
                if vis:
                    now[key] += 1
                if pos and pc:
                    xs = [q[4] + pos[0] - cx for q in pc]
                    if min(xs) >= 0 and max(xs) <= 240:
                        fc = b["face"] if o[0] == "o" else 0
                        w = b["pal"] if o[0] == "o" else 0
                        # RoboCop's pictures are keyed by their pieces, an object's by its frame, a solid's by its cells
                        pk = key + ((frame, w, fc, gun, pc[0][1]) if o[0] == "o" else (tuple(sorted(pc)),) if o == "r"
                                    else (tuple(sorted(q[:2] for q in pc)),))
                        if pk not in pics or len(pics[pk]) < len(pc):
                            pics[pk] = pc
            for key, n in now.items():
                if n > rows[key]["most"]:
                    rows[key]["most"], rows[key]["most_at"] = n, [name, t]
    # the distinct pictures of the pairs
    pal = J.Run(argv[3]).pal

    def canon(code, p):
        a = cells[code]
        c = np.where(a[..., None] > 0, pal[256 + p * 16 + a.astype(int)].astype(np.int16), -1)
        return min(q.tobytes() for q in (c, c[:, ::-1], c[::-1], c[::-1, ::-1]))
    out = {}
    everything = set()
    print("row | variants | records | list | palettes | frames seen | pairs | pictures | most at once | x | y | +$13 | hit flash")
    for key in sorted(rows, key=lambda k: ("orlchp?".index(k[0]), k[1])):
        r = rows[key]
        own_pairs = {q for q in r["pairs"] if q[1] != 15}
        cn = {canon(*q) for q in own_pairs}
        everything |= cn
        out["/".join(map(str, key))] = {
            "name": r["name"], "variants": sorted(r["variants"]), "records": sorted(r["records"]), "lists": dict(r["lists"]),
            "pals": sorted(r["pals"]), "frames": sorted(r["frames"]), "pairs": len(own_pairs), "flash_pairs": len(r["pairs"]) - len(own_pairs),
            "pictures": len(cn), "most": r["most"], "most_at": r["most_at"], "x": r["x"], "y": r["y"], "w13": dict(r["w13"]),
            "flash": r["flash"], "ticks": r["ticks"], "pairs_list": sorted([list(q) for q in r["pairs"]])}
        print(f"{r['name']} | {sorted(r['variants'])} | {sorted(r['records'])} | {dict(r['lists'])} | {sorted(r['pals'])} | "
              f"{sorted(r['frames'])} | {len(own_pairs)} | {len(cn)} | {r['most']} {r['most_at']} | {r['x'][0]}-{r['x'][1]} | "
              f"{r['y'][0]}-{r['y'][1]} | {dict(r['w13'])} | {r['flash']}")
    allp = set().union(*[r["pairs"] for r in rows.values()])
    print(f"all rows: {len([q for q in allp if q[1] != 15])} pairs, {len(everything)} distinct pictures (the flash's palette 15 apart: "
          f"{len([q for q in allp if q[1] == 15])} pairs)")
    json.dump(out, open(argv[2], "w"), indent=0)
    ks = list(pics)
    np.savez_compressed(argv[1], keys=np.array([json.dumps([x if not isinstance(x, tuple) else "robo" for x in k]) for k in ks]),
                        pics=np.array([json.dumps(pics[k]) for k in ks]))


if __name__ == "__main__":
    main(sys.argv)
