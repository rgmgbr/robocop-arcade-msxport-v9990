#!/usr/bin/env python3
"""oc3_eye.py: what the mean of the colours' loss does not tell (step oc3; om3_eye.py's way): the pens of each object that a player would see as
another colour, and what the changes of colours alter on the screen.

    oc3_eye.py hue [--every N] [--runs a,b,...] [--floor F]      N: every Nth snapshot (4); F: one floor alone (1F ... 7F, P, R, G)
    oc3_eye.py cuts [--runs a,b,...] [--wrong]                   --wrong: a colour more changes than should, to see that the check notices

hue: for every object of oc1's walks the share of its pixels whose arcade colour and ours differ by a hue turned over 40 degrees, by a lightness
moved over 18 (CIELAB), by a colour gone grey or a grey gone coloured, or by a colour over 14 darker; then the pens that make it. The hit flash's
greens and the HUD are left out; the scenery is told by its floors' 128 lines of the world too.
cuts: at each change of scene (bank 1's four entries, camera y 912) and of bank 3 (the walk's to the robots', the tick they are made and camera y
512) the pictures just before and just after it, each drawn in both sets of colours: the pixels that the change alone alters. They must be 0."""
import collections
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import oc3com as C  # noqa: E402
import oc3_proof as PR  # noqa: E402
import oc3_state as ST  # noqa: E402
import v9pic8 as P  # noqa: E402

V = C.V


def pairs_of(d, runs, every, floor=None):
    """object -> {arcade pen << 24 | our colour: pixels}."""
    out = collections.defaultdict(collections.Counter)
    for name in runs:
        m = ST.Moments(name)
        arc = PR.Arcade(m, d)
        for t in PR.moments(m, ["--every", str(every)]):
            if floor and C.stretch(m.run.trace[t]) != floor:
                continue
            st = m.state(t)
            p = d.draw(st, hud=False)
            pn, _, who, green, owners = arc.picture(t)
            ours = np.where(np.isin(p.ent, PR.GREENS), -1, p.rgb.astype(int) @ np.array([65536, 256, 1]))
            for v in np.unique(who):
                q = (who == v) & ~green & (pn >= 0) & (ours >= 0)
                k = PR.LAYERS.get(int(v)) or PR.name_of(owners[int(v) - 1], m.run.trace[t])
                u, n = np.unique(pn[q] * (1 << 24) + ours[q], return_counts=True)
                for a, b in zip(u.tolist(), n.tolist()):
                    out[k][a] += b
    return out


def hue(d, runs, every, floor=None):
    pal = C.pal().astype(float)
    for k, c in sorted(pairs_of(d, runs, every, floor).items()):
        if not c:
            continue
        u, n = np.array(list(c)), np.array(list(c.values()), float)
        a, b = pal[u >> 24], np.stack([u >> 16 & 255, u >> 8 & 255, u & 255], 1).astype(float)
        la, lb = V.lab(a), V.lab(b)
        ca, cb = np.hypot(la[:, 1], la[:, 2]), np.hypot(lb[:, 1], lb[:, 2])
        turn = np.abs((np.degrees(np.arctan2(la[:, 2], la[:, 1]) - np.arctan2(lb[:, 2], lb[:, 1])) + 180) % 360 - 180)
        kinds = {"hue turned": (ca > 12) & (cb > 12) & (turn > 40), "lightness moved": np.abs(la[:, 0] - lb[:, 0]) > 18, "colour gone grey": (ca > 20) & (cb < 8),
                 "grey coloured": (ca < 8) & (cb > 16), "colour darker": (la[:, 0] - lb[:, 0] > 14) & (ca > 25)}
        dist = np.sqrt(((la - lb) ** 2).sum(1))
        print(f"{k:20s} {int(n.sum()):9d} px  dE {(dist * n).sum() / n.sum():5.2f}  " + "  ".join(f"{w} {100 * n[q].sum() / n.sum():.2f} %" for w, q in kinds.items()))
        bad = np.nonzero(np.any(list(kinds.values()), 0) | (dist > 9))[0]
        for i in sorted(bad, key=lambda i: -n[i])[:6]:
            if n[i] > 0.002 * n.sum():
                print(f"        {100 * n[i] / n.sum():5.2f} %  (palette {(u[i] >> 24) // 16}, pen {(u[i] >> 24) % 16}) {a[i].astype(int).tolist()} -> {b[i].astype(int).tolist()}"
                      f"  dE {dist[i]:.0f}")


def cuts(d, runs, wrong):
    """(changes, pixels altered by them)."""
    n, tot = 0, 0
    real_scene, real_sw = d.scene, d.swram
    for name in runs:
        m = ST.Moments(name)
        last = None
        for t in sorted(m.run.ticks):
            if t < 1 or t not in m.run.trace or t not in m.run.own:
                continue
            tr = m.run.trace[t]
            key = (real_scene([tr["cx"], tr["cy"]]), bool(m.fight(t) and tr["cy"] < d.o["N8_FIGHT_CY"]))
            if last is not None and key != last[0]:
                px = []
                for moment in (m.state(last[1]), m.state(t)):
                    pics = []
                    for scene, fight in (last[0], key):
                        d.scene = lambda cam, s=scene: s
                        d.swram = lambda k, f=False, w=fight and key[1] != last[0][1]: real_sw(k, w)
                        pics.append(d.draw(dict(moment, fight=False, robots=[]), hud=False))
                    a, b = pics
                    k = (a.rgb != b.rgb).any(-1)
                    if wrong:
                        k |= a.ent == 5
                    px.append(int(k.sum()))
                d.scene, d.swram = real_scene, real_sw
                print(f"{name} {t}: scene {last[0][0]} to {key[0]}, bank 3 {'the robots' if last[0][1] else 'the walk'}' to {'the robots' if key[1] else 'the walk'}', camera "
                      f"{tr['cx']}, {tr['cy']}: {px[0]} pixels before, {px[1]} after")
                n, tot = n + 1, tot + sum(px)
            last = (key, t)
    print(f"{n} changes, {tot} pixels")
    return tot


def main(argv):
    runs = argv[argv.index("--runs") + 1].split(",") if "--runs" in argv else C.runs()
    d = P.Data()
    ST.from_data(d)
    if argv[1:2] == ["hue"]:
        hue(d, runs, int(argv[argv.index("--every") + 1]) if "--every" in argv else 4, argv[argv.index("--floor") + 1] if "--floor" in argv else None)
    elif argv[1:2] == ["cuts"]:
        return int(cuts(d, runs, "--wrong" in argv) > 0)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
