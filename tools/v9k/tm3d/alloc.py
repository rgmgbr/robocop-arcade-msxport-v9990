#!/usr/bin/env python3
"""TM3D (2026-12-03): map 1's play palette with no write during the picture: allocations A, B and C.

    alloc.py BUILD_V9K OUT.json

One palette a picture (64 entries, 4 banks, entry 0 of each transparent), loaded in the vertical blank. The characters
keep banks 2 and 3 whole (30 colours, never changed). Each allocation gives a mapping arcade colour -> shown colour for
each element, fixed over map 1 (so no pixel the arcade keeps changes as the camera moves):
- A, the HUD gives way: banks 0 and 1 are the layers' (layer A 15, layer B 15 entries a picture; only the light's and
  the car's colours past 15 merge); each HUD element's cells go to the characters' bank 2 or 3 (whichever costs less),
  each colour to its nearest colour there.
- B, the scenery gives way: the HUD exact, its elements' colours in fixed entries of banks 0 and 1 (each element in one
  bank, black with it; the bars' cells split into a POWER piece and an ENEMY piece); the layers keep the rest: each
  layer's colours merged, nearest pairs first, until every camera fits.
- C, a mix (the brief's example): the HUD's most visible elements stay exact (the top line with the score, TIME, the
  POWER and ENEMY bars: in banks 0 and 1, as B); the others (the icon, its screen, Full, the POWER/ENEMY labels) give
  way as in A; the layers keep the rest, as B. (Every element has a colour that A moves past dE 12, so a rule by dE
  would keep the whole HUD exact: C would be B.)
The cost of a change is tools/v9k/v9conv.py's (CIELAB, a and b weighted 1.6, the lightness tolerance, K3b's hue and
lightness guard); the figures give dE76 and the guard's breaks. The layers' merges are global per layer (a colour maps
to one colour on the whole map); the entries a picture needs are counted camera by camera (a merged colour holds one
entry over the cameras where any of its colours shows; entries are reused across cameras, never inside one).
"""
import itertools
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tm3d_lib as L  # noqa: E402
import v9conv as V  # noqa: E402
from msxlevel import lab  # noqa: E402

BLACK = (0, 0, 0)
BLUES = {(0, 4, 21), (0, 9, 27), (0, 15, 28), (11, 28, 25), (11, 11, 11)}
REDS = {(11, 0, 0), (17, 0, 0), (24, 0, 2), (28, 2, 7), (28, 2, 13), (28, 9, 25)}
ELEMENTS = ["top line (lives, score, HI)", "TIME", "icon", "icon's blue screen", "Full (the gun)", "POWER/ENEMY labels",
            "POWER bar", "ENEMY bar"]
C_EXACT = (0, 1, 6, 7)          # C: the top line (score), TIME, the POWER bar, the ENEMY bar

_cache = {}
_merges = {}


def lab5(c):
    if c not in _cache:
        _cache[c] = lab(V.shown(np.array([c], np.float64)))
    return _cache[c]


def cost(a, b):
    k = (a, b)
    if k not in _cache:
        _cache[k] = float(V.cost(lab5(a), lab5(b))[0, 0])
    return _cache[k]


def de(a, b):
    return float(np.sqrt(((lab5(a) - lab5(b)) ** 2).sum()))


def guard(a, b):
    """K3b's guard broken (hue, grey, chroma to grey) or the lightness moved past 20."""
    la, lb = lab5(a), lab5(b)
    return bool(V.hue_break(la, lb)[0, 0] or abs(la[0, 0] - lb[0, 0]) > V.LIGHT_BREAK)


def flags(a, b):
    """The plain reasons a change may read as another colour: the hue turned past 30 degrees (both chromas 15 or
    more), a colour shown grey (chroma 15 or more to under 8), the lightness moved past 20, K3b's guard."""
    la, lb = lab5(a)[0], lab5(b)[0]
    ca, cb = np.hypot(la[1], la[2]), np.hypot(lb[1], lb[2])
    dh = abs((np.degrees(np.arctan2(la[2], la[1]) - np.arctan2(lb[2], lb[1])) + 180) % 360 - 180)
    out = []
    if ca >= 15 and cb >= 15 and dh > 30:
        out.append(f"hue turned {dh:.0f} deg")
    if ca >= 15 and cb < 8:
        out.append("shown grey")
    if abs(la[0] - lb[0]) > 20:
        out.append(f"lightness {lb[0] - la[0]:+.0f}")
    if guard(a, b) and not out:
        out.append("K3b guard")
    return out


def element_of(grp, x, y, bank, colour):
    if grp == "top":
        if y < 16:
            return 0
        if x in (112, 128):
            return 1
        if x == 208:
            return 3 if bank == 1 else 2
        return 4
    if x < 96:
        return 5
    return 7 if colour in REDS else 6


def hud_elements(M):
    """[{colour: pixels}] per element (hud.npz's snapshots; the bars' dynamic cells with BAR_W a picture)."""
    el = [dict() for _ in ELEMENTS]
    for _cid, x, y, b, grp, cnt in M.hud_cells:
        for c, n in cnt.items():
            e = element_of(grp, x, y, b, c)
            el[e][c] = el[e].get(c, 0) + n
    for c, n in M.bars.items():
        e = 7 if c in REDS else 6
        el[e][c] = el[e].get(c, 0) + n
    return el


def mean5(cols, w):
    s = np.array([V.shown(np.array(c, np.float64)) for c in cols])
    m = (s * np.asarray(w, np.float64)[:, None]).sum(0) / sum(w)
    return tuple(int(v) for v in V.to5(m))


def layer_data(M, which):
    """(colours, presence (cams x n bool), pixels (n), cams list)."""
    k = 2 if which == "A" else 3
    cols = sorted(set(c for cam in M.cams for c in cam[k]))
    ix = {c: i for i, c in enumerate(cols)}
    pres = np.zeros((len(M.cams), len(cols)), bool)
    w = np.zeros(len(cols))
    for j, cam in enumerate(M.cams):
        for c, n in cam[k].items():
            if n > 0:
                pres[j, ix[c]] = True
                w[ix[c]] += n
    return cols, pres, w


def merge_layer(cols, pres, w, K, fixed):
    """Nearest pairs first until every camera needs K free entries or fewer: {colour: target}."""
    fixed = list(dict.fromkeys(fixed))
    cl = [{"m": [i], "t": c, "free": c not in fixed} for i, c in enumerate(cols)]

    def tc(m, t):
        return sum(w[i] * cost(cols[i], t) for i in m)
    while True:
        frees = [j for j, k in enumerate(cl) if k["free"]]
        pa = {j: pres[:, cl[j]["m"]].any(1) for j in frees}
        act = sum(pa.values()) if frees else np.zeros(len(pres), int)
        over = act > K
        if not over.any():
            break
        best = None
        for a, b in itertools.combinations(frees, 2):
            if not (pa[a] & pa[b] & over).any():
                continue
            m = cl[a]["m"] + cl[b]["m"]
            base = tc(cl[a]["m"], cl[a]["t"]) + tc(cl[b]["m"], cl[b]["t"])
            for t in {cl[a]["t"], cl[b]["t"], mean5([cols[i] for i in m], [w[i] for i in m])}:
                d = tc(m, t) - base
                if best is None or d < best[0]:
                    best = (d, a, b, t)
        for a in frees:
            if not (pa[a] & over).any():
                continue
            for t in fixed:
                d = tc(cl[a]["m"], t) - tc(cl[a]["m"], cl[a]["t"])
                if best is None or d < best[0]:
                    best = (d, a, None, t)
        _d, a, b, t = best
        if b is None:
            cl[a]["t"], cl[a]["free"] = t, False
        else:
            cl[a]["m"] += cl[b]["m"]
            cl[a]["t"] = t
            del cl[b]
    out = {}
    for k in cl:
        for i in k["m"]:
            out[cols[i]] = k["t"]
    total = sum(w[i] * cost(cols[i], out[cols[i]]) for i in range(len(cols)))
    return out, total


def hud_give_way(M, el):
    """A's HUD: each element in bank 2 or 3, each colour to its nearest there."""
    maps = []
    for cnt in el:
        best = None
        for b in (2, 3):
            mp = {c: min(M.chars[b], key=lambda t: cost(c, t)) for c in cnt}
            tot = sum(n * cost(c, mp[c]) for c, n in cnt.items())
            if best is None or tot < best[0]:
                best = (tot, b, mp)
        maps.append({"bank": best[1], "map": best[2]})
    return maps


def scenery(M, LA, LB, H, orient):
    """The layers' merges with the HUD's exact colours H = {bank: set} in banks 0-1. orient 0: layer A in bank 1,
    layer B in bank 0 (as now); 1: swapped (R#13)."""
    ba, bb = (1, 0) if orient == 0 else (0, 1)
    out = {}
    tot = 0.0
    for name, (cols, pres, w), b in (("A", LA, ba), ("B", LB, bb)):
        K = 15 - len(H.get(b, set()))
        if K < 0:
            return None, None
        key = (name, b, frozenset(H.get(b, set())))
        if key not in _merges:
            _merges[key] = merge_layer(cols, pres, w, K, sorted(H.get(b, set())))
        mp, t = _merges[key]
        out[name] = {"bank": b, "free": K, "map": mp}
        tot += t
    return out, tot


def exact_layout(M, LA, LB, el, exact):
    """B and C: each exact element in bank 0 or 1 (black with it if it shows black), the best of every choice."""
    ex = [e for e in range(len(el)) if exact[e]]
    best = None
    seen = {}
    for banks in itertools.product((0, 1), repeat=len(ex)):
        H = {0: set(), 1: set()}
        for e, b in zip(ex, banks):
            H[b] |= set(el[e])
        if max(len(H[0]), len(H[1])) > 15:
            continue
        for orient in (0,):            # the banks' roles are symmetric: swapping every bank choice is the other R#13
            key = (frozenset(H[0]), frozenset(H[1]), orient)
            if key in seen:
                continue
            sc, tot = scenery(M, LA, LB, H, orient)
            seen[key] = tot
            if sc is not None and (best is None or tot < best[0]):
                best = (tot, dict(zip(ex, banks)), {b: sorted(v) for b, v in H.items()}, orient, sc)
    return best


def ranges(fs):
    out = []
    for f in fs:
        if out and f == out[-1][1] + 1:
            out[-1][1] = f
        else:
            out.append([f, f])
    return out


def report(M, LA, LB, alloc):
    """Every changed colour by element (arcade, new, dE, guard, cameras, pixels) and the lost colours."""
    cams = [c[0] for c in M.cams]
    rows = []
    for name, (cols, pres, w) in (("A", LA), ("B", LB)):
        mp = alloc["layers"][name]["map"]
        for i, c in enumerate(cols):
            t = mp[c]
            if t != c:
                fs = [cams[j] for j in np.nonzero(pres[:, i])[0]]
                rows.append({"element": f"layer {name} (" + ("front" if name == "A" else "back") + ")", "arcade": c,
                             "new": t, "dE": round(de(c, t), 1), "guard": guard(c, t), "flags": flags(c, t), "pixels": int(w[i]),
                             "cameras": ranges(fs)})
    for e, h in enumerate(alloc["hud"]):
        for c, t in h["map"].items():
            if t != c:
                rows.append({"element": "HUD: " + ELEMENTS[e], "arcade": c, "new": t, "dE": round(de(c, t), 1),
                             "guard": guard(c, t), "flags": flags(c, t), "pixels": int(alloc["hud_px"][e][c]),
                             "cameras": [[256, 1536]]})
    # lost colours: distinct arcade colours shown as one in the same picture
    lost_max, groups = 0, {}
    hudmap = {}
    for h in alloc["hud"]:
        for c, t in h["map"].items():
            hudmap.setdefault(c, set()).add(t)
    chars = set(M.chars[2]) | set(M.chars[3])
    for j, (f, _cls, A, B) in enumerate(M.cams):
        to = {}
        for c in chars:
            to.setdefault(c, set()).add(c)
        for c, ts in hudmap.items():
            to.setdefault(c, set()).update(ts)
        for name, D in (("A", A), ("B", B)):
            for c in D:
                to.setdefault(c, set()).add(alloc["layers"][name]["map"][c])
        inv = {}
        for c, ts in to.items():
            for t in ts:
                inv.setdefault(t, set()).add(c)
        n = 0
        for t, cs in inv.items():
            if len(cs) > 1:
                n += len(cs) - 1
                g = groups.setdefault((t, tuple(sorted(cs))), [])
                g.append(f)
        lost_max = max(lost_max, n)
    lost = [{"new": list(t), "arcade": [list(c) for c in cs], "cameras": ranges(fs)}
            for (t, cs), fs in sorted(groups.items(), key=lambda kv: -len(kv[1]))]
    return rows, lost_max, lost


def main(argv):
    M = L.model(argv[1])
    el = hud_elements(M)
    LA, LB = layer_data(M, "A"), layer_data(M, "B")
    out = {"elements": ELEMENTS, "hud_px": [{str(list(c)): n for c, n in e.items()} for e in el]}
    allocs = {}
    # A
    sc, tot = scenery(M, LA, LB, {}, 0)
    hud = hud_give_way(M, el)
    allocs["A"] = {"layers": sc, "scenery_cost": tot, "hud": hud, "hud_exact": [False] * len(el)}
    # B
    best = exact_layout(M, LA, LB, el, [True] * len(el))
    allocs["B"] = {"layers": best[4], "scenery_cost": best[0], "orient": best[3], "hud_banks": best[1], "H": best[2],
                   "hud": [{"bank": best[1][e], "map": {c: c for c in el[e]}} for e in range(len(el))],
                   "hud_exact": [True] * len(el)}
    # C
    exact = [e in C_EXACT for e in range(len(el))]
    best = exact_layout(M, LA, LB, el, exact)
    allocs["C"] = {"layers": best[4], "scenery_cost": best[0], "orient": best[3], "hud_banks": best[1], "H": best[2],
                   "hud": [{"bank": best[1][e], "map": {c: c for c in el[e]}} if exact[e] else hud[e]
                           for e in range(len(el))], "hud_exact": exact}
    for k, a in allocs.items():
        a["hud_px"] = el
        rows, lost_max, lost = report(M, LA, LB, a)
        a["changes"], a["lost_max"], a["lost"] = rows, lost_max, lost
        print(f"== {k}: scenery cost {a['scenery_cost']:.0f}; layers: " +
              ", ".join(f"{n} bank {v['bank']} free {v['free']}" for n, v in a["layers"].items()) +
              f"; HUD exact {[ELEMENTS[e] for e, x in enumerate(a['hud_exact']) if x]}; H {a.get('H')}")
        by = {}
        for r in rows:
            by.setdefault(r["element"], []).append(r)
        for elname, rs in by.items():
            print(f"  {elname}: {len(rs)} changed, worst dE {max(r['dE'] for r in rs)}, flagged "
                  f"{sum(bool(r['flags']) for r in rs)}")
            for r in sorted(rs, key=lambda r: -r["pixels"]):
                print(f"     {r['arcade']} -> {r['new']} dE {r['dE']} {r['flags'] or ''} px {r['pixels']} "
                      f"cams {r['cameras'][:3]}{'...' if len(r['cameras']) > 3 else ''}")
        print(f"  lost colours: at most {lost_max} in one picture; groups {len(lost)}")
        for g in lost:
            print(f"     {g['arcade']} -> {g['new']} cams {g['cameras'][:2]}{'...' if len(g['cameras']) > 2 else ''}")
    js = {}
    for k, a in allocs.items():
        js[k] = {"layers": {n: {"bank": v["bank"], "free": v["free"],
                                "map": [[list(c), list(t)] for c, t in v["map"].items()]} for n, v in a["layers"].items()},
                 "hud": [{"bank": h["bank"], "map": [[list(c), list(t)] for c, t in h["map"].items()]} for h in a["hud"]],
                 "hud_exact": a["hud_exact"], "H": a.get("H"), "orient": a.get("orient", 0),
                 "scenery_cost": a["scenery_cost"], "lost_max": a["lost_max"], "lost": a["lost"],
                 "changes": [{**r, "arcade": list(r["arcade"]), "new": list(r["new"])} for r in a["changes"]]}
    out["allocations"] = js
    json.dump(out, open(argv[2], "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv)
