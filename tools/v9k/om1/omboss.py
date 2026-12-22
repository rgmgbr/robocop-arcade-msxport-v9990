#!/usr/bin/env python3
"""omboss.py: the boss $2D of map 5 (sections f and j of step om1's survey, 2026-12-22).

    omboss.py OUT.json RUN [RUN ...]

1. Its eight frames from the arcade's own table (tools/enemy_frames.py frame_set, tools/msxenemies.py picture), in both facings:
   the size, the place from its anchor, the opaque pixels; a proof that the runs' sprite lists draw the same pens at the same place
   in every tick (its flash in palette 15 apart).
2. The 8 x 8 patterns of each frame at its best place in the pattern grid (layer A's scroll moves the boss, so each frame's place in
   the grid is free), equal patterns once; a mirrored picture has its own patterns (P1's names have no flip).
3. What changes between two frames that follow each other: the names a step writes.
4. OUT_<run>.csv beside OUT.json: the fight by tick (place, frame, facing, step, energy, hit, flash; RoboCop; the shots 7 and 8 and
   his; the sounds), and the summary of each fight: the strides, the shots, the touches, the hits, the death."""
import collections
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from omcom import BOSS, J  # noqa: E402

sys.path.insert(0, str(J.REPO / "tools"))
import enemy_frames as EF  # noqa: E402
import msxenemies as ME  # noqa: E402

PAL = 1


def tiles(img, ox, oy):
    """The picture's 8 x 8 patterns with its corner at (ox, oy) of the grid: {(column, row): bytes}."""
    h, w = img.shape
    g = np.zeros(((oy + h + 7) // 8 * 8, (ox + w + 7) // 8 * 8), np.uint8)
    g[oy:oy + h, ox:ox + w] = img
    q = g.reshape(g.shape[0] // 8, 8, g.shape[1] // 8, 8).transpose(0, 2, 1, 3)
    return {(c, r): q[r, c].tobytes() for r in range(q.shape[0]) for c in range(q.shape[1]) if q[r, c].any()}


def frames():
    prog, cells = J.prog(), J.cells()
    out = {}
    for f, at in enumerate(EF.frame_set(prog, BOSS), 1):
        for face in (0, 1):
            img, ax, ay = ME.picture(prog, at, bool(face), cells, PAL)
            pens = np.where(img > 0, img & 15, 0).astype(np.uint8)
            ys, xs = np.nonzero(pens)
            out[f, face] = (pens[ys.min():ys.max() + 1, xs.min():xs.max() + 1], int(xs.min() - ax), int(ys.min() - ay))
    return out


def proof(fr, runs):
    """The boss's own sprite entries in every tick against the table's frame: (ticks equal, flashing, differing)."""
    c, bad = collections.Counter(), []
    cells = J.cells()
    for r in runs:
        for t, tr in r.trace.items():
            b = [(s, o) for s, o in tr["objs"].items() if o["type"] == BOSS and o["frame"]]
            if not b or t not in r.ticks or t not in r.own:
                continue
            s, o = b[0]
            got = [q for q in J.spr_cells(r.ticks[t][2], r.own[t][1]) if q[7] == f"o{s}"]
            if not got:
                c["not drawn"] += 1
                continue
            pic, dx, dy = fr[o["frame"], int(o["face"] != 0)]
            sx, sy = o["x"] - tr["cx"] + dx, o["y"] - tr["cy"] + dy
            want, can = np.zeros((2, 512, 512), np.uint8)                       # 128 px round the picture's corner
            want[128 + sy:128 + sy + pic.shape[0], 128 + sx:128 + sx + pic.shape[1]] = pic
            for code, pal, fx, fy, x, y, *_ in got:
                p = J.V.cell_pens(cells, code, fx, fy)
                v = can[128 + y:144 + y, 128 + x:144 + x]
                v[p[:v.shape[0], :v.shape[1]] > 0] = p[:v.shape[0], :v.shape[1]][p[:v.shape[0], :v.shape[1]] > 0]
            if (want[128:384, 128:384] == can[128:384, 128:384]).all():
                c["equal"] += 1
                if sx + pic.shape[1] > 256:
                    c["of these cut by the right edge"] += 1
            else:
                c["differs"] += 1
                bad.append((r.name, t, o["frame"], o["x"], int((want != can)[128:384, 128:384].sum())))
            if {q[1] for q in got} != {PAL}:
                c["flashing"] += 1
    return c, bad


def best(fr):
    """The places in the grid that give the fewest patterns in all: each frame's fewest first, then turns that share more."""
    opt = {k: {(ox, oy): tiles(v[0], ox, oy) for ox in range(8) for oy in range(8)} for k, v in fr.items()}
    at = {k: min(o, key=lambda p: len(set(o[p].values()))) for k, o in opt.items()}
    for _ in range(4):
        moved = False
        for k, o in opt.items():
            rest = set().union(*[set(opt[q][at[q]].values()) for q in opt if q != k])
            p = min(o, key=lambda p: (len(set(o[p].values()) - rest), p != at[k]))
            if len(set(o[p].values()) - rest) < len(set(o[at[k]].values()) - rest):
                at[k], moved = p, True
        if not moved:
            break
    return opt, at


def spans(ts):
    out = []
    for t in ts:
        if out and t == out[-1][1] + 1:
            out[-1][1] = t
        else:
            out.append([t, t])
    return out


def fight(r, path):
    rows, extra = [], {}
    for ln in open(r.dir / "trace.txt"):
        if ln.startswith("T "):
            t = int(ln.split()[1])
            m = re.search(r"\| H (.*?) \| C .*?\| S (.*?) \| E", ln)
            q = re.search(r"\| O (.*?) \| P", ln)[1].split(";")
            extra[t] = (len([1 for e in m[1].split(";") if e.strip()]), m[2].split(), {int(e.split()[0]): e.split() for e in q if e.strip()})
    prev = None
    strides, sums = [], {"shots": [], "touch": [], "hit": [], "his": [], "sound": []}
    first = None
    for t in sorted(r.trace):
        tr = r.trace[t]
        b = [(s, o) for s, o in tr["objs"].items() if o["type"] == BOSS]
        if not b:
            prev = None if first is None else prev
            continue
        s, o = b[0]
        first = t if first is None else first
        n, snd, raw = extra[t]
        f = raw[s]
        pj = [(int(p[0]), int(p[1], 16), int(p[3]), int(p[4])) for p in tr["projs"] if int(p[1], 16) in (7, 8)]
        rows.append([t, t - first, tr["frame"], o["x"], o["y"], o["frame"], o["face"], f[5], f[6], o["energy"], o["hit"], o["flash"], o["dying"], tr["x"], tr["y"], tr["st"],
                     tr["aim"], tr["en"], n, " ".join(f"{a}:{b_}@{x},{y}" for a, b_, x, y in pj), " ".join(snd)])
        if prev:
            pt, po, pn, ppj = prev
            if o["x"] != po["x"]:
                strides.append((t, o["x"] - po["x"]))
            for a, b_, x, y in pj:
                if (a, b_) not in {(q[0], q[1]) for q in ppj}:
                    sums["shots"].append((t - first, b_, x, y, o["x"], o["frame"], o["face"]))
            if o["energy"] < po["energy"]:
                sums["hit"].append((t - first, po["energy"] - o["energy"], o["energy"]))
        prev = (t, o, n, pj)
    with open(path, "w") as h:
        h.write("tick,since it came,video frame,boss x,y,frame,facing,action,timer,energy,hit,flash,dying,he x,y,state,aim,energy,his shots,shots 7 and 8 slot:type@x,sounds\n")
        for q in rows:
            h.write(",".join(str(v).replace(",", "/") for v in q) + "\n")
    return first, rows, strides, sums


def main(argv):
    if len(argv) < 3:
        sys.exit(__doc__)
    runs = [J.Run(n) for n in argv[2:]]
    fr = frames()
    opt, at = best(fr)
    print("frame, facing | size | from its anchor (x, y) | opaque pixels | 8 x 8 patterns at the best place in the grid (its corner there) | equal ones once")
    allp, naive = collections.Counter(), set()
    rep = {"frames": {}, "fights": {}}
    for (f, face), (pic, dx, dy) in sorted(fr.items()):
        p = opt[f, face][at[f, face]]
        allp.update(set(p.values()))
        naive |= set(opt[f, face][0, 0].values())
        rep["frames"][f"{f}/{face}"] = {"size": [pic.shape[1], pic.shape[0]], "at": [dx, dy], "pixels": int((pic > 0).sum()), "patterns": len(p), "once": len(set(p.values())),
                                        "grid": list(at[f, face])}
        print(f"{f}, {face} | {pic.shape[1]} x {pic.shape[0]} | ({dx}, {dy}) | {(pic > 0).sum()} | {len(p)} {at[f, face]} | {len(set(p.values()))}")
    for face in (0, 1):
        one = set().union(*[set(opt[f, face][at[f, face]].values()) for f in range(1, 9)])
        print(f"facing {face}: {len(one)} patterns = {32 * len(one)} bytes at 4 bits")
    print(f"both facings: {len(allp)} patterns = {32 * len(allp)} bytes; every frame with its corner at a cell's: {len(naive)}")
    rep["patterns"] = {"both": len(allp), "corner": len(naive)}
    box = [min(v[1] for v in fr.values()), min(v[2] for v in fr.values()), max(v[1] + v[0].shape[1] for v in fr.values()), max(v[2] + v[0].shape[0] for v in fr.values())]
    print(f"all the frames together from the anchor: x {box[0]}..{box[2] - 1}, y {box[1]}..{box[3] - 1} ({box[2] - box[0]} x {box[3] - box[1]})")
    print("is a left picture the right one mirrored:", ", ".join(f"{f}: {fr[f, 0][0].shape == fr[f, 1][0].shape and bool((fr[f, 0][0] == fr[f, 1][0][:, ::-1]).all())}" for f in range(1, 9)))
    c, bad = proof(fr, runs)
    print("the runs' sprite lists against the table, in every tick with the boss:", dict(c), bad[:6])
    rep["proof"] = dict(c)
    for r in runs:
        first, rows, strides, sums = fight(r, Path(argv[1]).with_name(Path(argv[1]).stem + f"_{r.name}.csv"))
        if first is None:
            continue
        gaps = collections.Counter(b[0] - a[0] for a, b in zip(strides, strides[1:]))
        size = collections.Counter(v for _, v in strides)
        shots = collections.Counter(q[1] for q in sums["shots"])
        d = [q[0] for q in rows if q[12]]
        by = collections.Counter(q[1] for q in sums["hit"])
        rep["fights"][r.name] = {"first": first, "ticks": len(rows), "strides": dict(size), "gaps": dict(gaps), "shots": sums["shots"], "hits": sums["hit"]}
        print(f"\n{r.name}: comes at tick {first}, {len(rows)} ticks; x {min(q[3] for q in rows)}..{max(q[3] for q in rows)}, y {sorted({q[4] for q in rows})}; steps in x {dict(size)}, "
              f"ticks between them {dict(gaps.most_common(4))}; dying from {d[0] if d else None}; energy {rows[0][9]} to {rows[-1][9]}; falls of its energy by size {dict(by)}")
        print("   shots of type 8 / 7: " + f"{shots[8]} / {shots[7]}; the first (tick since it came: type at x,y; boss x, frame, facing): " + "; ".join(
            f"{a}: {b} at {x},{y}; {bx}, {bf}, {bg}" for a, b, x, y, bx, bf, bg in sums["shots"][:8]))
        hold = spans([q[0] for q in rows if q[15] not in (0, 1, 2, 3)])
        print("   RoboCop in another state than 0-3:", ", ".join(f"{a}-{b}" for a, b in hold[:16]))
    json.dump(rep, open(argv[1], "w"), indent=1, default=int)


if __name__ == "__main__":
    main(sys.argv)
