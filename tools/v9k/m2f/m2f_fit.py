#!/usr/bin/env python3
"""Step m2f, item 1: the three sprite banks, the final fit (characters first, weights by character).

    M2B_RUNS=... D2S_RUNS=... M2F_RUNS=... V9K_MAP=2 ~/.venvs/msxports/bin/python -I tools/v9k/m2f/m2f_fit.py

The model is d2s's (tools/v9k/m2b/d2s/d2s_refit.py: m2b's census, each arcade palette whole in one bank of 15, K3b's
cost, RoboCop's palette weighted 4 times, every palette floored at 2 % of the demand; RoboCop's bank holding map 1's 12
colours for him at map 1's entries 1-6, 9-11, 13-15 and 3 entries, 7, 8 and 12, fitted to its other palettes; only
palettes that never reach the HUD's top band beside him). The start is d2s's L5_top_m1robo. The candidates: its
assignment and every move or swap from it inside the allowed sets; for each, the palettes' fit weights raised by
character (a ladder of multipliers on the palettes of the characters still above their L4t figure, one rung a round),
each bank fitted with seeds 1-3 (the best kept: deterministic). The rule: no pixel past K3b's guards, RoboCop shown as
map 1 shows him, every character's mean dE at or below its L4t figure; of those, the least objective (d2s's objective:
the plain weights, so that candidates fitted with different weights compare); if none, the least worst excess.
Writes M2F_RUNS/fit.json and M2F_OUT/fit.npz (banks (4, 16, 3) 5-bit, bank_of (16,) the V9990 bank of each arcade
palette, penmap (16, 16) its pens' entries).
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import m2fcommon as M  # noqa: E402

D = M.D
V = D.V
import m2bspr_fit as F  # noqa: E402
import d2s_refit as RF  # noqa: E402

LADDER = (1, 1.5, 2, 2.5, 3, 3.5, 4, 5, 6, 8, 12, 16, 24, 32)
CHAR_PAL = {"RoboCop": 0, "the hostage $04 (its dress, palette 9)": 9, "the chainsaw thug $09 (palette 11)": 11,
            "$01 thug, palette 8": 8, "$01 thug, palette 12": 12, "$02 gunman, palette 8": 8,
            "$02 gunman, palette 12": 12, "$1D thrower (palette 12)": 12, "$03 taker (palette 8)": 8,
            "the hit flash (palette 15) on RoboCop": 15}


def main():
    M.progress("m2f item 1 (fit): start")
    C = F.load(D.M2B / "sprites")
    spal = C["spal_m2"].astype(np.int64)
    src = F.sources(C, F.DEMANDS["T1"], None, (0, 1), False, 0.02)
    rj = json.load(open(D.RUNS / "refit.json"))
    d2 = rj["refits"]["L5_top_m1robo"]
    a0 = {int(p): int(b) - 1 for p, b in d2["assign_v9990_banks"].items()}
    rb = a0[0]
    never_top = set(rj["never_top"])
    allowed = {p: ({rb} if p == 0 else {0, 1, 2} if p in never_top else {0, 1, 2} - {rb}) for p in src}
    S1 = np.load(D.ROOT / "build" / "v9k" / "map1" / "sprites.npz")
    b1 = int(S1["bank_of"][0])
    m1bank = S1["banks"][b1].astype(np.int64)
    m1pen = S1["penmap"][0].astype(np.int64)
    m1_entries = sorted({int(m1pen[q]) for q in range(1, 16) if m1pen[q]})
    free_entries = [e for e in range(1, 16) if e not in m1_entries]
    Rr = C["rows"]
    w0 = np.array([Rr[(Rr[:, 0] < 2) & (Rr[:, 5] == 0) & (Rr[:, 6] == q) & (Rr[:, 3] == 0), 7].sum() for q in range(16)])
    memo = {}

    def fit(b, mem, k):
        """Bank b's 15 colours (V9990 entry order for RoboCop's bank) for members mem under multipliers k."""
        key = (b == rb, tuple(sorted(mem)), tuple(k.get(p, 1) for p in sorted(mem)))
        if key in memo:
            return memo[key]
        sw = {p: (src[p][0], src[p][1] * k.get(p, 1), src[p][2]) for p in mem}
        if b == rb:
            bank = np.zeros((16, 3), np.int64)
            bank[m1_entries] = m1bank[m1_entries]
            others = [p for p in mem if p != 0]
            if others:
                u, w = F.merged(sw, others)
                best = min((V.fit_bank(u, w, len(free_entries), fixed5=m1bank[m1_entries], restarts=8, seed=s)
                            for s in M.SEEDS), key=lambda r: r[1])
                bank[free_entries] = best[0]
            else:
                bank[free_entries] = m1bank[free_entries]
            out = bank[1:]
        else:
            u, w = F.merged(sw, mem)
            out = min((V.fit_bank(u, w, 15, fixed5=(), restarts=8, seed=s) for s in M.SEEDS), key=lambda r: r[1])[0]
        memo[key] = out
        return out

    def score(a, k):
        banks = [fit(b, [p for p in a if a[p] == b], k) for b in range(3)]
        ev, e5 = RF.evaluate(C, src, a, banks, spal)
        same = all(tuple(e5[0, q]) == tuple(int(v) for v in m1bank[m1pen[q]]) for q in range(1, 16) if w0[q] > 0)
        ch = {n: v["mean_dE"] for n, v in ev["characters"].items() if v}
        excess = {n: round(ch[n] - M.L4T[n], 2) for n in ch if ch[n] > M.L4T[n]}
        return {"objective": F.objective(src, a, banks), "past": ev["all"]["breaks_pct"], "same_robo": same,
                "excess": excess, "chars": ch, "all": ev["all"], "banks": banks, "ev": ev, "e5": e5}

    def neighbours(a):
        out = []
        for p in sorted(a):
            for b in sorted(allowed[p] - {a[p]}):
                t = dict(a)
                t[p] = b
                out.append(t)
        ps = sorted(a)
        for i, p in enumerate(ps):
            for q in ps[i + 1:]:
                if a[p] != a[q] and a[q] in allowed[p] and a[p] in allowed[q]:
                    t = dict(a)
                    t[p], t[q] = a[q], a[p]
                    out.append(t)
        return out
    seen, cands = set(), []
    for t in [a0] + neighbours(a0):
        key = tuple(sorted(t.items()))
        if key not in seen and any(t[p] == rb for p in t if p == 0):
            seen.add(key)
            cands.append(t)
    M.progress(f"m2f item 1: {len(cands)} assignments (d2s's L5_top_m1robo and its moves and swaps)")
    tried = []
    for ci, a in enumerate(cands):
        k = {}
        for rnd in range(len(LADDER)):
            r = score(a, k)
            ok = r["past"] == 0 and r["same_robo"]
            tried.append({"assign_fit": dict(a), "k": dict(k), **{x: r[x] for x in ("objective", "past", "same_robo",
                                                                                    "excess", "chars")}})
            if not ok or not r["excess"]:
                break
            up = False
            for n in r["excess"]:
                p = CHAR_PAL[n]
                i = LADDER.index(k.get(p, 1))
                if p != 0 and i + 1 < len(LADDER):
                    k[p] = LADDER[i + 1]
                    up = True
            if not up:
                break
        if ci == 0 or ci % 5 == 0:
            M.progress(f"m2f item 1: assignment {ci}: {len(tried)} fits so far")
    passing = [t for t in tried if t["past"] == 0 and t["same_robo"] and not t["excess"]]
    if passing:
        best = min(passing, key=lambda t: t["objective"])
        how = "every character at or below its L4t figure; the least objective of those"
    else:
        held = [t for t in tried if t["past"] == 0 and t["same_robo"]]
        best = min(held, key=lambda t: (max(t["excess"].values()), t["objective"]))
        how = "no fit meets every L4t figure: the least worst excess"
    a, k = best["assign_fit"], best["k"]
    r = score(a, k)
    # the V9990's numbers: RoboCop's bank 2, the bank holding palette 10 (the common thugs; the car shares it) 3, the other 1
    tb = a[10]
    v9 = {rb: 2, tb: 3}
    v9[({0, 1, 2} - {rb, tb}).pop()] = 1
    banks = np.zeros((4, 16, 3), np.int64)
    for b in range(3):
        banks[v9[b], 1:] = r["banks"][b]
    bank_of = np.full(16, -1, np.int64)
    penmap = np.zeros((16, 16), np.int64)
    for p in src:
        bank_of[p] = v9[a[p]]
        penmap[p, 1:] = V.nearest(spal[p * 16 + 1:p * 16 + 16], banks[bank_of[p], 1:]) + 1
    penmap[0] = m1pen                      # RoboCop's pens at map 1's entries (the same colours: checked above)
    assert all((banks[2, penmap[0, q]] == m1bank[m1pen[q]]).all() for q in range(1, 16) if m1pen[q])
    d2s_ch = {n: v["mean_dE"] for n, v in d2["figures"]["characters"].items() if v}
    res = {"rule": how, "candidates_assignments": len(cands), "fits": len(tried), "passing": len(passing),
           "chosen": {"assign_v9990_banks": {int(p): int(v9[b]) for p, b in sorted(a.items())},
                      "weights_by_palette": {int(p): v for p, v in sorted(k.items())},
                      "objective_millions": round(r["objective"] / 1e6, 2), "all": r["all"],
                      "by_palette": {int(p): v for p, v in r["ev"]["by_palette"].items()},
                      "characters": {n: {"m2f": r["chars"].get(n), "L4t": M.L4T[n], "d2s_L5": d2s_ch.get(n)}
                                     for n in M.L4T}},
           "d2s_objective_millions": round(F.objective(src, a0, [fit(b, [p for p in a0 if a0[p] == b], {}) for b in range(3)]) / 1e6, 2),
           "banks5": {b: banks[b, 1:].tolist() for b in (1, 2, 3)},
           "robocop_bank": {"map1_entries": m1_entries, "fitted_entries": free_entries},
           "best_passing": sorted([{"assign": {int(p): int(b) for p, b in t["assign_fit"].items()}, "k": t["k"],
                                    "objective": round(t["objective"] / 1e6, 2)} for t in passing],
                                  key=lambda t: t["objective"])[:8]}
    np.savez_compressed(M.OUT / "fit.npz", banks=banks, bank_of=bank_of, penmap=penmap, e5=r["e5"])
    M.dump(res, M.RUNS / "fit.json")
    M.progress(f"m2f item 1: done: {how}; banks {res['chosen']['assign_v9990_banks']} k {k}; "
               f"all {r['all']['mean_dE']}/{r['all']['p95_dE']} past {r['all']['breaks_pct']}; objective "
               f"{res['chosen']['objective_millions']} (d2s's {res['d2s_objective_millions']})")
    for n in M.L4T:
        print(f"   {n}: m2f {r['chars'].get(n)}  L4t {M.L4T[n]}  d2s {d2s_ch.get(n)}")


if __name__ == "__main__":
    main()
