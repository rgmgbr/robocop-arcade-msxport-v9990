#!/usr/bin/env python3
"""Step m2b, part "sprites" (2026-12-12): map 2's sprite colours in two or three sprite banks plus k spare entries,
measured by K3b's rule (the demand for step m2f; no conversion, no cell count).

    V9K_MAP=2 ~/.venvs/msxports/bin/python -I tools/v9k/m2b/sprites/m2bspr_fit.py OUT [JOBS]   (after m2bspr_census.py)

The model (K3b's, tools/v9k/v9sprites.py): each arcade sprite palette goes whole to one bank; a bank's free entries
are fitted to its palettes' colours by v9conv.fit_bank (CIELAB, a and b weighted 1.6, the lightness guard, K3b's hue
and lightness breaks costing 1,000 each), RoboCop's palette 0 weighted 4 times in the fit (ROBO_WEIGHT); a local
search (moves and swaps of palettes between banks) keeps the lowest total. Banks: n_full sprite banks of 15 free
entries (P1 sprite pen 0 is clear) and, for k > 0, one more bank with only k free entries: the spare entries of a
layer's bank. "generic": its other 15 - k entries are not counted (the layer's colours are the design's: a lower bound
for what the sprites get there); "L1props": they hold L1's props ($0A, $0B: palettes 13, 14, window A's pixels) fitted
into 15 - k entries, which the sprites in that bank may use too.
The weights: window A's sprite pixels (m2bspr_census.py) of MAME runs m2n and m2q, every tick, or one stretch's ticks
(scope = a stretch: that stretch's own banks, K3b's (b) "banks per scene"). A pen drawn but never seen on window A
weighs 1. The figures count the pixels plainly (no ROBO_WEIGHT): CIE76 dE against the colour the V9990 shows (v * 255
/ 31), the mean, p95, the share over 15, and K3b's guard ("past the guards": a hue turned past 45 degrees with both
chromas 4 or more, a grey shown with chroma 10 or more or chroma 15 or more shown grey, each over dE 5, or a lightness
moved past 20).
The demands (the census's classes: 0 the play, 1 the props, 2 the van's body, wheels, door and their flash, 3 the
police car and its light): T1 = class 0 (L1, L4: the props in layer A, the van in a layer by Way A or B, the car in
layer B); T1car = classes 0 and 3 (the car as bit-5 sprites); L2 = 0, 1 and 3 (the props as sprites, the van in A);
arcade = every class (everything the arcade draws as sprites).
Writes OUT/fits/<config>.json and OUT/fits.npz (each config's banks, assignment and pen table), OUT/fits_summary.json.
"""
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

os.environ.setdefault("V9K_MAP", "2")
ROOT = Path(__file__).resolve().parents[4]
sys.path[:0] = [str(ROOT / "tools" / "v9k"), str(ROOT / "tools"), str(Path(__file__).resolve().parent)]
import v9conv as V  # noqa: E402
from msxlevel import lab  # noqa: E402
from m2bspr_census import NAMES, name  # noqa: E402

STRETCHES = "ABCDEF"
ROBO_WEIGHT = 4
DEMANDS = {"T1": (0,), "T1car": (0, 3), "L2": (0, 1, 3), "arcade": (0, 1, 2, 3), "props": (1,), "m1all": (0, 1, 2, 3)}
RUNNAMES = ("m2n", "m2q", "m1")
# the palettes one kind of object uses (build/archive/m2p/arcade.md a.4); the others are named by the census's
# attribution by place (m2lines.py's rule: I where the palette does not decide)
PAL_NAMES = {0: "RoboCop", 1: "the van's body and door", 2: "the van's wheels", 3: "the motorcycle $05 and its wheels",
             5: "the police car $19", 6: "the crates", 7: "the pickups", 9: "the hostage $04 (record 4's teal dress)",
             11: "the chainsaw thug $09", 13: "the rubble $0B", 14: "the railings $0A"}
INF = 1e30


def load(out):
    d = np.load(Path(out) / "census.npz")
    return {k: d[k] for k in d.files}


def sources(C, classes, scope=None, runs=(0, 1), m1=False, floor=0.0):
    """{palette: (colours8 (n, 3), weights (n,), [pens of each colour])} of the demand's window-A pixels."""
    R = C["rows"]
    m = np.isin(R[:, 0], runs) & np.isin(R[:, 3], classes)
    if scope is not None:
        m &= R[:, 2] == scope
    R = R[m]
    w = np.zeros((16, 16))
    np.add.at(w, (R[:, 5], R[:, 6]), R[:, 7])
    drawn = C["drawn_m1" if m1 else "drawn_m2"][list(classes)].any(0)
    spal = C["spal_m1" if m1 else "spal_m2"]
    out = {}
    for p in range(16):
        if w[p].sum() <= 0:
            continue
        pens = [q for q in range(1, 16) if w[p, q] > 0 or drawn[p, q]]
        cols, ws, pl = {}, {}, {}
        for q in pens:
            c = tuple(int(v) for v in spal[p * 16 + q])
            cols[c] = c
            ws[c] = ws.get(c, 0.0) + max(w[p, q], 1.0)
            pl.setdefault(c, []).append(q)
        keys = list(cols)
        out[p] = (np.array(keys, np.int64), np.array([ws[c] for c in keys]), [pl[c] for c in keys])
    if floor > 0:                       # every palette's weight in the fit raised to floor x the demand's (characters first)
        tot = sum(v[1].sum() for v in out.values())
        for p, (cols, ws, pl) in out.items():
            if ws.sum() < floor * tot:
                out[p] = (cols, ws * floor * tot / ws.sum(), pl)
    return out


def merged(src, members, robo=True):
    cs = np.concatenate([src[p][0] for p in members])
    ws = np.concatenate([src[p][1] * (ROBO_WEIGHT if (p == 0 and robo) else 1) for p in members])
    u, inv = np.unique(cs, axis=0, return_inverse=True)
    w = np.zeros(len(u))
    np.add.at(w, inv.ravel(), ws)
    return u, w


def search(src, sizes, fixed, restarts=3, init=None):
    """Palettes to banks (sizes: free entries a bank; fixed: the 5-bit colours a bank holds beside them)."""
    pals = sorted(src, key=lambda p: -src[p][1].sum())
    memo = {}
    fid = [tuple(map(tuple, f)) for f in fixed]

    def bc(b, mem):
        if not mem:
            return 0.0
        if sizes[b] == 0 and not len(fixed[b]):
            return INF
        key = (sizes[b], fid[b], tuple(sorted(mem)))
        if key not in memo:
            u, w = merged(src, mem)
            if sizes[b] == 0:           # a bank of fixed colours only (the props' bank with no spare entry)
                memo[key] = float((V.cost(lab(u.astype(np.float64)), lab(V.shown(fixed[b]))).min(1) * w).sum())
            else:
                memo[key] = V.fit_bank(u, w, sizes[b], fixed5=fixed[b], restarts=restarts)[1]
        return memo[key]

    def total(a):
        return sum(bc(b, [q for q in a if a[q] == b]) for b in range(len(sizes)))
    a = {}
    for p in (pals if init is None else []):
        best = None
        for b in range(len(sizes)):
            if sizes[b] == 0 and not len(fixed[b]):
                continue
            cur = [q for q in a if a[q] == b]
            inc = bc(b, cur + [p]) - bc(b, cur)
            if best is None or inc < best[1]:
                best = (b, inc)
        a[p] = best[0]
    if init is not None:
        a = {p: (init[p] if init.get(p) is not None and init[p] < len(sizes) and (sizes[init[p]] or len(fixed[init[p]]))
                 else 0) for p in pals}
    best = total(a)
    for _ in range(5):
        changed = False
        for p in pals:
            for b in range(len(sizes)):
                if b == a[p] or (sizes[b] == 0 and not len(fixed[b])):
                    continue
                t = dict(a)
                t[p] = b
                v = total(t)
                if v < best - 1e-6:
                    a, best, changed = t, v, True
        for i, p in enumerate(pals):
            for q in pals[i + 1:]:
                if a[p] == a[q]:
                    continue
                t = dict(a)
                t[p], t[q] = a[q], a[p]
                v = total(t)
                if v < best - 1e-6:
                    a, best, changed = t, v, True
        if not changed:
            break
    return a, best, len(memo)


def pen_table(spal, src, a, banks):
    """Per (palette, pen): the 5-bit colour shown, CIE76 dE, the hue break (over dE 5) and the lightness break."""
    e5 = np.zeros((16, 16, 3), np.int64)
    for p, (cols, w, pens) in src.items():
        bank = banks[a[p]]
        near = V.nearest(cols, bank)
        for c, ps in zip(near, pens):
            for q in ps:
                e5[p, q] = bank[c]
    src8 = spal.reshape(16, 16, 3).astype(np.float64)
    la, lb = lab(src8.reshape(-1, 3)), lab(V.shown(e5.reshape(-1, 3)))
    de = np.sqrt(((la - lb) ** 2).sum(1)).reshape(16, 16)
    hue = np.array([V.hue_break(la[i:i + 1], lb[i:i + 1])[0, 0] for i in range(256)]).reshape(16, 16) & (de > 5)
    light = (np.abs(la[:, 0] - lb[:, 0]) > 20).reshape(16, 16)
    return e5, de, hue, light


def agg(R, de, hue, light):
    """K3b's figures of a set of census rows under a pen table."""
    if not len(R):
        return None
    p, q, c = R[:, 5], R[:, 6], R[:, 7].astype(np.float64)
    d = de[p, q]
    W = c.sum()
    o = np.argsort(d)
    p95 = float(d[o][min(len(o) - 1, int(np.searchsorted(np.cumsum(c[o]) / W, 0.95)))])
    b = hue[p, q] | light[p, q]
    return {"pixels": int(W), "mean_dE": round(float((d * c).sum() / W), 2), "p95_dE": round(p95, 1),
            "over15_pct": round(100 * float(c[d > 15].sum() / W), 2), "breaks_pct": round(100 * float(c[b].sum() / W), 3),
            "hue_pct": round(100 * float(c[hue[p, q]].sum() / W), 3),
            "light_pct": round(100 * float(c[light[p, q]].sum() / W), 3)}


def fit_props(C, n):
    """L1's layer A bank: the props' colours (window A's pixels) fitted into n entries (index 0 transparent)."""
    src = sources(C, (1,))
    u, w = merged(src, sorted(src), robo=False)
    free, _ = V.fit_bank(u, w, n, fixed5=(), restarts=8)
    return free


def final_banks(src, a, sizes, fixed):
    banks = []
    for b in range(len(sizes)):
        mem = [p for p in src if a.get(p) == b]
        if sizes[b] == 0 and len(fixed[b]):
            banks.append(fixed[b])
            continue
        if not mem:
            banks.append(np.concatenate([fixed[b], np.zeros((sizes[b], 3), np.int64)]))
            continue
        u, w = merged(src, mem)
        free, _ = V.fit_bank(u, w, sizes[b], fixed5=fixed[b], restarts=8)
        banks.append(np.concatenate([fixed[b], free]))
    return banks


def objective(src, a, banks):
    """The fit's own measure of an assignment and its banks: the rule's cost to the nearest entry (ROBO_WEIGHT on)."""
    tot = 0.0
    for b, bank in enumerate(banks):
        mem = [p for p in src if a.get(p) == b]
        if not mem:
            continue
        if not len(bank):
            return INF
        u, w = merged(src, mem)
        tot += float((V.cost(lab(u.astype(np.float64)), lab(V.shown(bank))).min(1) * w).sum())
    return tot


def solve(src, sizes, fixed, prev=None, prev_init=None):
    """The search from the greedy start and from the previous k's assignment; with prev (the same model, one entry
    fewer), also the previous solution with its spare bank padded by a copy of an entry: so the objective never grows
    with k. Returns (assignment, banks, fits tried, which start won)."""
    cands = []
    a1, _, n1 = search(src, sizes, fixed)
    cands.append(("greedy", a1))
    n2 = 0
    if prev_init:
        a2, _, n2 = search(src, sizes, fixed, init={int(p): b for p, b in prev_init.items()})
        cands.append(("previous k", a2))
    best = None
    for start, a in cands:
        banks = final_banks(src, a, sizes, fixed)
        obj = objective(src, a, banks)
        if best is None or obj < best[0]:
            best = (obj, a, banks, start)
    if prev is not None:
        pb = [np.asarray(b, np.int64) for b in prev["banks"]]
        padded = []
        for b in range(len(sizes)):
            if b < len(pb):
                bank = pb[b]
                grow = len(fixed[b]) + sizes[b] - len(bank)
                if grow > 0:
                    bank = np.concatenate([bank, np.repeat(bank[-1:] if len(bank) else np.zeros((1, 3), np.int64), grow, 0)])
            else:
                bank = np.zeros((len(fixed[b]) + sizes[b], 3), np.int64)
            padded.append(bank)
        pa = {int(p): int(b) for p, b in prev["assign"].items() if int(p) in src}
        if set(pa) == set(src):
            obj = objective(src, pa, padded)
            if obj < best[0]:
                best = (obj, pa, padded, "previous k padded")
    return best[1], best[2], n1 + n2, best[3]


def run_config(cfg, out, prev=None):
    t0 = time.time()
    C = load(out)
    demand, nfull, k, scope, model = cfg["demand"], cfg["banks"], cfg["k"], cfg["scope"], cfg["model"]
    m1 = demand.startswith("m1")
    runs = (2,) if m1 else (0, 1)
    spal = C["spal_m1" if m1 else "spal_m2"]
    src = sources(C, DEMANDS[demand], scope, runs, m1, cfg.get("floor", 0.0))
    sizes = [15] * nfull + ([k] if k > 0 else [])
    fixed = [np.zeros((0, 3), np.int64)] * len(sizes)
    props5 = None
    if model == "L1props":
        props5 = fit_props(C, 15 - k) if k < 15 else np.zeros((0, 3), np.int64)
        if k == 0:                      # the props' bank with no spare entry: the sprites may use its colours as they are
            sizes.append(0)
            fixed.append(props5)
        else:
            fixed[-1] = props5
    a, banks, nfit, start = solve(src, sizes, fixed, prev if model == "generic" else None,
                                  prev_init=(prev or {}).get("assign"))
    e5, de, hue, light = pen_table(spal, src, a, banks)
    R = C["rows"]
    R = R[np.isin(R[:, 0], runs) & np.isin(R[:, 3], DEMANDS[demand])]
    if scope is not None:
        R = R[R[:, 2] == scope]
    res = {"config": cfg, "assign": {int(p): int(b) for p, b in sorted(a.items())}, "sizes": sizes,
           "fits_tried": nfit, "seconds": round(time.time() - t0, 1), "start": start,
           "objective": round(objective(src, a, banks), 1),
           "colours_in": int(len(merged(src, sorted(src), robo=False)[0])),
           "palettes": sorted(int(p) for p in src),
           "all": agg(R, de, hue, light),
           "by_run": {r: agg(R[R[:, 0] == i], de, hue, light) for i, r in enumerate(RUNNAMES) if i in runs},
           "by_stretch": {STRETCHES[s]: agg(R[R[:, 2] == s], de, hue, light) for s in range(6) if (R[:, 2] == s).any()},
           "by_palette": {int(p): agg(R[R[:, 5] == p], de, hue, light) for p in sorted(src)},
           "banks5": [b.tolist() for b in banks]}
    if props5 is not None:
        Rp = C["rows"][np.isin(C["rows"][:, 0], (0, 1)) & (C["rows"][:, 3] == 1)]
        if len(props5):
            ps = sources(C, (1,))
            pa = {p: 0 for p in ps}
            pe5, pde, phue, plight = pen_table(C["spal_m2"], ps, pa, [props5])
            res["props_in_A"] = {"entries": int(len(props5)), **agg(Rp, pde, phue, plight)}
        else:
            res["props_in_A"] = {"entries": 0}
    # the characters (object type, palette) past the guards, and where
    T = C["ticks"]
    chars = []
    brk = hue | light
    for (ty, p) in sorted({(int(r[4]), int(r[5])) for r in R}):
        Rc = R[(R[:, 4] == ty) & (R[:, 5] == p)]
        f = agg(Rc, de, hue, light)
        bm = brk[Rc[:, 5], Rc[:, 6]]
        entry = {"type": name(ty), "type_id": ty, "palette": p, "who": PAL_NAMES.get(p, name(ty)), **f}
        if bm.any():
            Rb = Rc[bm]
            entry["pens_past"] = sorted({int(q) for q in Rb[:, 6]})
            # the tick showing the most of its pixels past the guards
            key = Rb[:, 0] * 100000 + Rb[:, 1]
            uk, inv = np.unique(key, return_inverse=True)
            s = np.zeros(len(uk))
            np.add.at(s, inv.ravel(), Rb[:, 7])
            j = int(np.argmax(s))
            run, tick = int(uk[j] // 100000), int(uk[j] % 100000)
            trow = T[(T[:, 0] == run) & (T[:, 1] == tick)][0]
            entry["worst"] = {"run": RUNNAMES[run], "tick": tick, "stretch": "ABCDEFM"[int(trow[2])],
                              "camera": [int(trow[3]), int(trow[4])], "pixels_past": int(s[j])}
            entry["stretches_past"] = {"ABCDEFM"[s_]: int(Rb[Rb[:, 2] == s_, 7].sum()) for s_ in range(7)
                                       if (Rb[:, 2] == s_).any()}
            entry["pen_detail"] = []
            for q in entry["pens_past"]:
                c8 = spal[p * 16 + q].tolist()
                entry["pen_detail"].append({"pen": q, "arcade": c8, "shown": np.round(V.shown(e5[p, q])).astype(int).tolist(),
                                            "dE": round(float(de[p, q]), 1), "hue": bool(hue[p, q]),
                                            "light": bool(light[p, q])})
        chars.append(entry)
    res["characters"] = chars
    res["failing"] = [c for c in chars if c.get("pens_past")]
    tag = cfg["tag"]
    (Path(out) / "fits").mkdir(exist_ok=True)
    with open(Path(out) / "fits" / f"{tag}.json", "w") as fh:
        json.dump(res, fh, indent=1)
    return tag, res, e5


def chain(chain_cfgs, out):
    """A run of configs that differ only in k (0 to 15), each started from the one before."""
    prev, done = None, []
    for cfg in chain_cfgs:
        tag, res, e5 = run_config(cfg, out, prev)
        prev = {"assign": res["assign"], "banks": res["banks5"]}
        done.append((tag, res, e5))
        with open(Path(out) / "progress.txt", "a") as fh:
            a = res["all"]
            fh.write(time.strftime("%F %T") + f" sprites chain {tag}: mean {a['mean_dE']} p95 {a['p95_dE']} over15 "
                     f"{a['over15_pct']} past {a['breaks_pct']} % start {res['start']}\n")
    return done


def configs():
    out = []
    for k in range(16):
        out.append({"demand": "T1", "banks": 2, "k": k, "scope": None, "model": "generic"})
    for k in range(16):
        out.append({"demand": "T1", "banks": 2, "k": k, "scope": None, "model": "L1props"})
    out.append({"demand": "T1", "banks": 3, "k": 0, "scope": None, "model": "generic"})
    for k in (0, 3, 6, 9, 12, 15):
        out.append({"demand": "T1car", "banks": 2, "k": k, "scope": None, "model": "generic"})
    out.append({"demand": "T1car", "banks": 3, "k": 0, "scope": None, "model": "generic"})
    for nb in (2, 3):
        out.append({"demand": "L2", "banks": nb, "k": 0, "scope": None, "model": "generic"})
        out.append({"demand": "arcade", "banks": nb, "k": 0, "scope": None, "model": "generic"})
    for nb in (2, 3):
        out.append({"demand": "m1all", "banks": nb, "k": 0, "scope": None, "model": "generic"})
    for s in range(6):
        for nb in (2, 3):
            out.append({"demand": "T1", "banks": nb, "k": 0, "scope": s, "model": "generic"})
        out.append({"demand": "L2", "banks": 2, "k": 0, "scope": s, "model": "generic"})
    for nb in (2, 3):
        for fl in (0.02, 0.05):
            out.append({"demand": "T1", "banks": nb, "k": 0, "scope": None, "model": "generic", "floor": fl})
    for model in ("generic", "L1props"):           # the k tables again with the characters-first floor
        for k in range(16):
            if not (k == 0 and model == "generic"):
                out.append({"demand": "T1", "banks": 2, "k": k, "scope": None, "model": model, "floor": 0.02})
    for c in out:
        sc = "map" if c["scope"] is None else STRETCHES[c["scope"]]
        fl = f"_f{int(round(100 * c['floor'])):02d}" if c.get("floor") else ""
        c["tag"] = f"{c['demand']}_{c['banks']}b_k{c['k']:02d}_{c['model']}_{sc}{fl}"
    return out


def main(argv):
    out = Path(argv[1])
    jobs = int(argv[2]) if len(argv) > 2 else 8
    cfgs = configs()
    only = os.environ.get("M2BSPR_ONLY")
    if only:
        cfgs = [c for c in cfgs if any(o in c["tag"] for o in only.split(","))]
    summary = {}
    e5s = {}
    prog = out / "progress.txt"
    mode = os.environ.get("M2BSPR_MODE", "all")
    if mode == "chain":                 # the k tables again, each k started from k - 1 (monotone objective)
        groups = {}
        for c in cfgs:
            if c["scope"] is None and c["banks"] == 2 and c["demand"] in ("T1", "T1car"):
                groups.setdefault((c["demand"], c["model"], c.get("floor", 0.0)), []).append(c)
        for g in groups.values():
            g.sort(key=lambda c: c["k"])
    with ProcessPoolExecutor(max_workers=jobs) as ex:
        if mode == "chain":
            futs = [ex.submit(chain, g, str(out)) for g in groups.values()]
            results = [r for f in futs for r in f.result(timeout=7200)]
        else:
            futs = [ex.submit(run_config, c, str(out)) for c in cfgs]
            results = (f.result(timeout=3600) for f in futs)
        for tag, res, e5 in results:
            summary[tag] = {"all": res["all"], "assign": res["assign"], "sizes": res["sizes"],
                            "by_stretch": res["by_stretch"], "colours_in": res["colours_in"],
                            "failing": [(c["who"], c["palette"], c["breaks_pct"], c["pixels"]) for c in res["failing"]],
                            "props_in_A": res.get("props_in_A")}
            e5s[tag] = e5
            a = res["all"]
            line = (f"{tag}: mean {a['mean_dE']} p95 {a['p95_dE']} over15 {a['over15_pct']} % past the guards "
                    f"{a['breaks_pct']} % ({len(res['failing'])} characters) [{res['seconds']} s, {res['fits_tried']} fits]")
            print(line, flush=True)
            with open(prog, "a") as fh:
                fh.write(time.strftime("%F %T") + " sprites fit " + line + "\n")
    old = dict(np.load(out / "fits_e5.npz")) if (out / "fits_e5.npz").exists() else {}
    old.update(e5s)
    np.savez_compressed(out / "fits_e5.npz", **old)
    if (out / "fits_summary.json").exists() and (mode == "chain" or only):
        prevsum = json.load(open(out / "fits_summary.json"))
        prevsum.update(summary)
        summary = prevsum
    with open(out / "fits_summary.json", "w") as fh:
        json.dump(summary, fh, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
