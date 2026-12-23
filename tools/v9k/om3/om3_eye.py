#!/usr/bin/env python3
"""om3_eye.py: what the mean of the colours' loss does not tell (step om3): the pens of each object that a player would see as another colour,
and the scenes' changes.

    om3_eye.py hue [--every N] [--runs a,b,...]       N: every Nth snapshot (4)
    om3_eye.py cuts [--runs a,b,...] [--wrong]        --wrong: a scene that is not the next one, to see that the check notices

hue: for every object of om1's walks the share of its pixels whose arcade colour and ours differ by a hue turned over 40 degrees, by a lightness
moved over 18 (CIELAB), by a colour gone grey or a grey gone coloured, or by a colour over 14 darker; then the pens that make it. The hit flash's
greens and the HUD are left out.
cuts: at each change of scene of the walks, the pictures just before and just after it, each drawn in both scenes' colours, and at the switch to
the boss's place the first picture of the last camera drawn from both layers' halves: the pixels that the change itself alters on the screen.
They must be 0."""
import collections
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import om3com as C  # noqa: E402
import om3_proof as PR  # noqa: E402
import om3_state as ST  # noqa: E402
import v9pic7 as P  # noqa: E402

V = C.V
GREENS = (39, 40, 44)                                  # bank 2's three: the flash's
NEAR = 16                                              # cuts(): a walk's states are made only this near a scene's border


def pairs_of(d, runs, every):
    """object -> {arcade pen << 24 | our colour: pixels}."""
    out = collections.defaultdict(collections.Counter)
    for name in runs:
        m = ST.Moments(name)
        arc = PR.Arcade(m, d)
        for t in PR.moments(m, ["--every", str(every)]):
            st = m.state(t)
            p = d.draw(st, hud=False)
            pn, _, who, green, owners = arc.picture(t, st["boss"])
            ours = np.where(np.isin(p.ent, GREENS), -1, p.rgb.astype(int) @ np.array([65536, 256, 1]))
            for v in np.unique(who):
                k = {-1: "layer A", -2: "layer B"}.get(int(v)) or PR.name_of(owners[int(v) - 1], m.run.trace[t])
                if d.at_place(st):
                    k = {"layer A": "the boss", "layer B": "the boss's place"}.get(k, k)
                    if k == "the boss" and st["boss"][4]:
                        continue                                                # (in his flash he is green all over)
                q = (who == v) & ~green & (pn >= 0) & (ours >= 0)
                u, n = np.unique(pn[q] * (1 << 24) + ours[q], return_counts=True)
                for a, b in zip(u.tolist(), n.tolist()):
                    out[k][a] += b
    return out


def hue(d, runs, every):
    pal = C.pal().astype(float)
    for k, c in sorted(pairs_of(d, runs, every).items()):
        u, n = np.array(list(c)), np.array(list(c.values()), float)
        a, b = pal[u >> 24], np.stack([u >> 16 & 255, u >> 8 & 255, u & 255], 1).astype(float)
        la, lb = V.lab(a), V.lab(b)
        ca, cb = np.hypot(la[:, 1], la[:, 2]), np.hypot(lb[:, 1], lb[:, 2])
        turn = np.abs((np.degrees(np.arctan2(la[:, 2], la[:, 1]) - np.arctan2(lb[:, 2], lb[:, 1])) + 180) % 360 - 180)
        kinds = {"hue turned": (ca > 12) & (cb > 12) & (turn > 40), "lightness moved": np.abs(la[:, 0] - lb[:, 0]) > 18, "colour gone grey": (ca > 20) & (cb < 8),
                 "grey coloured": (ca < 8) & (cb > 16), "colour darker": (la[:, 0] - lb[:, 0] > 14) & (ca > 25)}
        print(f"{k:20s} {int(n.sum()):9d} px  " + "  ".join(f"{w} {100 * n[q].sum() / n.sum():.2f} %" for w, q in kinds.items()))
        bad = np.nonzero(np.any(list(kinds.values()), 0))[0]
        for i in sorted(bad, key=lambda i: -n[i])[:4]:
            if n[i] > 0.002 * n.sum():
                print(f"        {100 * n[i] / n.sum():5.2f} %  (palette {(u[i] >> 24) // 16}, pen {(u[i] >> 24) % 16}) {a[i].astype(int).tolist()} -> {b[i].astype(int).tolist()}"
                      f"  dE {np.sqrt(((la[i] - lb[i]) ** 2).sum()):.0f}")


def cuts(d, runs, wrong):
    real, n, tot = d.scene, 0, 0
    for name in runs:
        m = ST.Moments(name)
        last, there = None, False
        for t in sorted(m.run.ticks):
            if t not in m.run.trace or t not in m.run.own:
                continue
            tr = m.run.trace[t]
            if last is not None and all(abs(tr["cx"] - k) >= NEAR for k in (500, 800)) and not (tr["cx"] >= C.CX1 and not there):
                continue
            st = m.state(t)
            s = real(st["cam"])
            if d.at_place(st) and not there and st["boss"] is None:
                there = True
                pics = [np.array(d.draw(dict(st, place=k, cam=[st["cam"][0] - 8 * (wrong and not k), st["cam"][1]])).rgb) for k in (False, True)]
                px = int((pics[0] != pics[1]).any(-1).sum())
                print(f"{name} {t}: the switch to the boss's place, camera {st['cam']}: {px} pixels")
                n, tot = n + 1, tot + px
            if last is not None and s != last[0]:
                px = []
                for moment in (last[1], st):
                    pics = []
                    for k in (last[0], (s + 1) % 3 if wrong else s):
                        d.scene = lambda cam, k=k: k
                        pics.append(np.array(d.draw(moment).rgb))
                    px.append(int((pics[0] != pics[1]).any(-1).sum()))
                d.scene = real
                print(f"{name} {t}: scene {last[0]} to {s}, camera {st['cam']}: {px[0]} pixels before, {px[1]} after")
                n, tot = n + 1, tot + sum(px)
            last = (s, st)
    print(f"{n} changes, {tot} pixels")
    return tot


def main(argv):
    runs = argv[argv.index("--runs") + 1].split(",") if "--runs" in argv else C.runs()
    d = P.Data()
    ST.from_data(d)
    if argv[1:2] == ["hue"]:
        hue(d, runs, int(argv[argv.index("--every") + 1]) if "--every" in argv else 4)
    elif argv[1:2] == ["cuts"]:
        return int(cuts(d, runs, "--wrong" in argv) > 0)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
