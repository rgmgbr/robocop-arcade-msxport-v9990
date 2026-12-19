#!/usr/bin/env python3
"""The fight beside the arcade's for the same states (step jy7).

    j7side.py OUT.png ARCADERUN[,ARCADERUN...] RUNDIR[,RUNDIR...] N [--cols C] [--apart T] [--at T,T,...] [--scale S]

The arcade's snapshots (one in 20 ticks: jy1_runs/mame/ARCADERUN/snap/tNNNNN.png) with the camera at the boss's place, each with the
pictures of the runs (tools/v9k/jy7/j7.tcl, ::j7_every 1): the one whose vehicles, arms and claws stand nearest to its own. Of all the
pairs the N nearest, at least T of the arcade's ticks apart (300), in the arcade's order; or, with --at, the snapshots nearest those
ticks. Left the arcade's window (its lines 28-239), right the V9990's picture (its memory, the colours the model gives each line, the
rule of 16). Under each pair: the two ticks, and how far the vehicles, arms and claws are apart in all.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "jy3"))
import j7cmp as J  # noqa: E402
import jy3_state as ST  # noqa: E402

V = J.P.V


def parts(objs, o):
    """{part: (x, y)} of the vehicles, arms and claws of a state's whole objects."""
    out = {}
    for n, x, y, fl in objs:
        if isinstance(n, str):
            continue
        for k, c in (("VEH", 4), ("ARM", 2), ("CLAW", 4)):
            b = o[f"M4_{k}"]
            if b <= n < b + c:
                i = n - b
                out[{"VEH": f"v{i >> 1}", "ARM": f"a{i}", "CLAW": f"c{i}"}[k]] = (x, y)
    return out


def apart(a, b):
    return sum(abs(a[k][0] - b[k][0]) + abs(a[k][1] - b[k][1]) for k in a) if a.keys() == b.keys() else None


def main(argv):
    def opt(k, d, f=int):
        return f(argv[argv.index(k) + 1]) if k in argv else d
    out, names, runs, n = argv[1], argv[2].split(","), [Path(r) for r in argv[3].split(",")], int(argv[4])
    d = J.P.Data()
    arc, snaps = {}, {}
    for name in names:
        m = ST.Moments(name)
        for f in sorted((m.run.dir / "snap").glob("t?????.png")):
            t = int(f.stem[1:])
            if t in m.run.ticks and m.run.ticks[t][0] == 1792:
                try:
                    p = parts(m.state(t)["objs"], d.o)
                except Exception:                               # noqa: BLE001
                    continue
                if p:
                    arc[name, t], snaps[name, t] = p, f
    mine = {}
    for r in runs:
        for f in sorted(r.glob("p*.j7")):
            s = J.Shot.__new__(J.Shot)
            s.st, s.obj = {}, []
            for ln in f.read_text().splitlines():
                q = ln.split()
                if q and q[0] == "o":
                    s.obj.append(q[1:])
                elif q:
                    s.st[q[0]] = [float(x) if "." in x else int(x) for x in q[1:]] if q[0] != "flow" else q[1:]
            if s.st["ar"][0]:
                st, *_ = J.state(s, d)
                mine[str(r), int(f.stem[1:])] = parts(st["objs"], d.o)
    best = []
    for k, p in arc.items():
        q = min(((apart(p, b), i) for i, b in mine.items() if apart(p, b) is not None), default=None)
        if q:
            best.append((q[0], k, q[1]))
    gap, pairs = opt("--apart", 300), []
    if "--at" in argv:
        for t in (int(x) for x in opt("--at", "", str).split(",")):
            pairs.append(min(best, key=lambda b: (abs(b[1][1] - t), b[0])))
    else:
        for b in sorted(best):
            if len(pairs) < n and all(b[1][0] != c[1][0] or abs(b[1][1] - c[1][1]) >= gap for c in pairs):
                pairs.append(b)
    pairs.sort(key=lambda b: (names.index(b[1][0]), b[1][1]))
    tiles, sc = [], opt("--scale", 1)
    for far, (name, t), (r, k) in pairs:
        s = J.Shot(f"{r}/p{k:05d}")
        st, *_ = J.state(s, d)
        ent, cnt, own = s.picture(0, 16)
        rgb = V.shown(d.colours(st)[np.arange(J.H)[:, None], ent]).astype(np.uint8)
        a = np.array(Image.open(snaps[name, t]).convert("RGB"))[28:240]
        im = np.concatenate([a, np.zeros((212, 4, 3), np.uint8), rgb], 1).repeat(sc, 0).repeat(sc, 1)
        q = Image.new("RGB", (im.shape[1], im.shape[0] + 14))
        q.paste(Image.fromarray(im), (0, 0))
        ImageDraw.Draw(q).text((2, im.shape[0] + 1), f"the arcade, {name} t{t}; the V9990, {Path(r).name} t{s.st['t'][0]}; parts apart {far} px", fill=(255, 255, 0))
        tiles.append(q)
    cols = opt("--cols", 2)
    w, h = tiles[0].size
    sh = Image.new("RGB", (cols * (w + 6), -(-len(tiles) // cols) * (h + 4)), (60, 60, 60))
    for i, q in enumerate(tiles):
        sh.paste(q, (i % cols * (w + 6), i // cols * (h + 4)))
    sh.save(out)
    print(out, sh.size, [(p[0], *p[1], p[2][1]) for p in pairs])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
