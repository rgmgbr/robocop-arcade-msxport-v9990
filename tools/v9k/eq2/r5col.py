#!/usr/bin/env python3
"""r5col.py (eq2r, 2026-12-22): how far every thing's colours of round 5 stand from the arcade's: for each kind of thing the pairs arcade colour -> this
edition's colour, the far ones first.

    r5col.py WALK [WALK ...] [--ticks N] [--far D] [--least DOTS] [--top N]

WALK: a run of MAME's under $JY_RUNS (default ~/msxports-work/v9k/nf1_runs/mame). Every Nth tick (40) the arcade's picture of its own lists (tools/v9k/nf3/nf3_proof.py's
Arcade: which palette number each dot has and whose it is) lies beside the picture that v9pic5.py draws of the same lists; dots that are out of place are left out (they
are nf3_proof.py's), and the hit flash. Told: the dots a picture in which the thing is seen, its share, the two colours, the distance (CIELAB), hue and lightness.
nf3's own check told only hues turned by more than 40 degrees and lightness moved by more than 18: a pair of 18 degrees passed it (the hostage's red shoes, 33 off)."""
import collections
import os
import sys
from pathlib import Path

os.environ.setdefault("JY_RUNS", str(Path.home() / "msxports-work/v9k/nf1_runs/mame"))
os.environ["NF_RUNS"] = os.environ["JY_RUNS"]
K = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(K / "tools/v9k/nf3"))
import numpy as np  # noqa: E402
import nf3_proof as PR  # noqa: E402
import nf3_state as ST  # noqa: E402
import nf3com as C  # noqa: E402
import v9pic5 as P  # noqa: E402


def main(a):
    if len(a) < 2:
        print(__doc__)
        return 2
    opt = lambda k, d: type(d)(a[a.index(k) + 1]) if k in a else d                                       # noqa: E731
    every, far, least, top = opt("--ticks", 40), opt("--far", 13.0), opt("--least", 2.0), opt("--top", 7)
    walks = [w for i, w in enumerate(a[1:], 1) if not w.startswith("--") and not a[i - 1].startswith("--")]
    V, d = C.V, P.Data()
    pal = C.pal().astype(int)
    labs = V.lab(C.pal().astype(np.float64))
    pairs, seen, first = collections.defaultdict(collections.Counter), collections.Counter(), {}
    for name in walks:
        m = ST.Moments(name)
        arc = PR.Arcade(m, d)
        for t in sorted(m.run.ticks)[::every]:
            if t <= 0 or t not in m.run.trace or t not in m.run.own:
                continue
            p = d.draw(m.state(t), hud=False)
            pn, want, who, green, owners = arc.picture(t)
            ok = ~green & (p.ent == np.where(p.mapped, 16 + d.tmap[want & 15], want))
            ours = p.rgb.astype(np.int64)
            for w in np.unique(who):
                nm = PR.name_of(owners[w - 1], m.run.trace[t]) if w > 0 else {-1: "layer A", -2: "walls"}[int(w)]
                q = (who == w) & ok
                if not q.any():
                    continue
                seen[nm] += 1
                u, n = np.unique(pn[q].astype(np.int64) * (1 << 24) + (ours[q] * [65536, 256, 1]).sum(-1), return_counts=True)
                for k, c in zip(u.tolist(), n.tolist()):
                    pairs[nm][k] += c
                    first.setdefault((nm, k), (name, t))
    for nm in sorted(pairs):
        tot, out = sum(pairs[nm].values()), []
        for k, n in pairs[nm].items():
            i, cb = k >> 24, (k >> 16 & 255, k >> 8 & 255, k & 255)
            la, lb = labs[i], V.lab(np.array([cb], np.float64))[0]
            de = float(np.linalg.norm(la - lb))
            if de >= far and n / seen[nm] >= least:
                ha, hb = (float(np.degrees(np.arctan2(v[2], v[1])) % 360) for v in (la, lb))
                out.append((n * de, f"   {n / seen[nm]:6.1f} dots a picture ({100 * n / tot:4.1f} %)  {tuple(int(v) for v in pal[i])} -> {cb}  {de:3.0f} off, "
                                    f"hue {ha:3.0f} -> {hb:3.0f}, lightness {la[0]:3.0f} -> {lb[0]:3.0f}, first {first[(nm, k)]}"))
        print(f"{nm}: in {seen[nm]} pictures, {tot / seen[nm]:.0f} dots each" + ("" if out else ": nothing far"))
        for _, ln in sorted(out, reverse=True)[:top]:
            print(ln)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
