#!/usr/bin/env python3
"""Step d2s, items 2-4 under L5's real constraints: the three sprite banks refitted with one bank kept for characters
that never reach the HUD's top band (so the top group's swaps take its entries there), and, for the police car as
sprites, a second bank kept for palettes that never show on the car's lines while it is on screen.

    M2B_RUNS=... D2S_RUNS=... V9K_MAP=2 ~/.venvs/msxports/bin/python -I tools/v9k/m2b/d2s/d2s_refit.py   (after d2s_sprites.py)

The model is m2b's (tools/v9k/m2b/sprites/m2bspr_fit.py: each arcade palette whole in one bank of 15, K3b's cost,
RoboCop's palette weighted 4 times, every palette's weight floored at 2 % of the demand's), with the palettes allowed in
each bank restricted; the local search (moves and swaps) is m2bspr_fit.search's, inside the allowed sets. The palettes
each band and the car's lines show come from d2s_sprites.py (every tick of MAME runs m2n and m2q). Then the HUD's table
(d2s_sprites.hud_table) and the car's free entries again under each refit, the characters' figures (m2bspr_fit's
pen_table and agg over the census), and RoboCop's colours against map 1's build. A refit with a palette past K3b's
guards moves it (or swaps it) to another allowed bank: the candidate with none past and the least objective wins.
The configurations: L5_free (m2b's three-bank fit as it is), L5_top (one bank kept for the palettes never on the HUD's
top band), L5_top_car (also one bank kept for the palettes never on the car's lines), L5_top_m1robo (L5_top's sets,
RoboCop's bank holding map 1's build colours for him and 3 entries fitted to its other palettes; the local search runs
again from L5_top's assignment under that bank, as its 12 fixed entries change what the palettes beside him cost; then,
characters first, of the start, the search's end and every move or swap from either that hold the guards and show
RoboCop as map 1 does, those within 1 % of the least objective are ranked by their worst character's mean dE).
Writes D2S_RUNS/refit.json and refit_e5.npz.
"""
import json
import pickle
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d2scommon as D  # noqa: E402

A, V = D.A, D.V
import m2bspr_fit as F  # noqa: E402
import d2s_sprites as S  # noqa: E402
import l1l4common as L  # noqa: E402


def search_allowed(src, allowed, init, restarts=3, bank_cost=None):
    """m2bspr_fit.search's local search (moves, then swaps) over 3 banks of 15, each palette only in its allowed banks.
    bank_cost(b, members), when given, replaces the plain fit of 15 free entries (RoboCop's bank under L5_top_m1robo)."""
    pals = sorted(src, key=lambda p: -src[p][1].sum())
    memo = {}

    def bc(b, mem):
        if not mem:
            return 0.0
        key = (b if bank_cost else 0, tuple(sorted(mem)))
        if key not in memo:
            if bank_cost:
                memo[key] = bank_cost(b, mem)
            else:
                u, w = F.merged(src, mem)
                memo[key] = V.fit_bank(u, w, 15, fixed5=(), restarts=restarts)[1]
        return memo[key]

    def total(a):
        return sum(bc(b, [q for q in a if a[q] == b]) for b in range(3))
    a = {p: (init[p] if init[p] in allowed[p] else min(allowed[p], key=lambda b: bc(b, [q for q in init if init[q] == b] + [p])))
         for p in pals}
    best = total(a)
    for _ in range(6):
        changed = False
        for p in pals:
            for b in allowed[p]:
                if b == a[p]:
                    continue
                t = dict(a)
                t[p] = b
                v = total(t)
                if v < best - 1e-6:
                    a, best, changed = t, v, True
        for i, p in enumerate(pals):
            for q in pals[i + 1:]:
                if a[p] == a[q] or a[q] not in allowed[p] or a[p] not in allowed[q]:
                    continue
                t = dict(a)
                t[p], t[q] = a[q], a[p]
                v = total(t)
                if v < best - 1e-6:
                    a, best, changed = t, v, True
        if not changed:
            break
    return a, best


def evaluate(C, src, a, banks, spal):
    """The figures of an assignment (m2bspr_fit's pen_table and agg over the census's T1 rows): all, by palette, the
    characters of d2s_sprites.CHAR_KEYS, and the pen table."""
    e5, de, hue, light = F.pen_table(spal, src, a, banks)
    R = C["rows"]
    R = R[np.isin(R[:, 0], (0, 1)) & np.isin(R[:, 3], F.DEMANDS["T1"])]
    out = {"all": F.agg(R, de, hue, light),
           "by_palette": {int(p): F.agg(R[R[:, 5] == p], de, hue, light) for p in sorted(src)},
           "by_stretch": {"ABCDEF"[s]: F.agg(R[R[:, 2] == s], de, hue, light) for s in range(6)}}
    ch = {}
    for name, ty, p in S.CHAR_KEYS:
        if p in (0, 9, 11) or (p == 15 and ty == 0x100):
            Rc = R[(R[:, 5] == p)] if p != 15 else R[(R[:, 5] == 15) & (R[:, 4] == ty)]
        else:
            Rc = R[(R[:, 5] == p) & (R[:, 4] == ty)]
        ch[name] = F.agg(Rc, de, hue, light)
    out["characters"] = ch
    return out, e5


def maps_of(a, banks, spal, offset=1):
    bank_of = np.full(16, -1)
    entry = np.zeros((16, 16), np.int64)
    for p, b in a.items():
        bank_of[p] = b + offset
        entry[p, 1:] = V.nearest(spal[p * 16 + 1:p * 16 + 16], banks[b]) + 1
    return bank_of, entry


def main():
    D.progress("refit: start")
    C = F.load(D.M2B / "sprites")
    spal = C["spal_m2"].astype(np.int64)
    src = F.sources(C, F.DEMANDS["T1"], None, (0, 1), False, 0.02)
    sj = json.load(open(D.RUNS / "sprites.json"))
    f3 = json.load(open(D.M2B / "sprites" / "fits" / f"{S.FIT3}.json"))
    init = {int(p): int(b) for p, b in f3["assign"].items()}
    on_top = set()
    on_bot = set()
    for sn, e in sj["hud"].items():
        on_top |= set(e["palettes_on_top"])
        on_bot |= set(e["palettes_on_bot"])
    on_car = set(sj["car"]["palettes_on_its_lines"])
    pals = sorted(src)
    never_top = [p for p in pals if p not in on_top]
    never_car = [p for p in pals if p not in on_car]
    res = {"palettes": pals, "on_top_band": sorted(on_top), "on_bottom_band": sorted(on_bot), "on_car_lines": sorted(on_car),
           "never_top": never_top, "never_car_lines": never_car, "refits": {}}
    # the fit's banks 0, 1, 2 are the V9990's banks 1, 2, 3
    configs = {"L5_free": {p: {0, 1, 2} for p in pals},
               "L5_top": {p: ({0, 1, 2} if p in never_top else {1, 2}) for p in pals},
               "L5_top_car": {p: ({0, 1, 2} if (p in never_top and p in never_car) else
                                  {0, 2} if p in never_top else {1, 2} if p in never_car else {2}) for p in pals},
               # L5_top with RoboCop's bank (V9990 bank 1) holding map 1's colours for him (its 12 entries, fixed) and
               # 3 entries fitted to the bank's other palettes: RoboCop then looks the same on both maps
               "L5_top_m1robo": None}
    U = S.tick_use()
    b0 = np.load(D.RUNS / "bank0.npz")
    bj = json.load(open(D.RUNS / "bank0.json"))
    key = {"L5a": "a", "L5b": "b", "L5c": "c"}[bj["best"]]
    idxB, idxA = b0[f"idxB_{key}"].astype(np.int64), b0[f"idxA_{key}"].astype(np.int64)
    cams = D.window_positions()
    pres = S.bank0_presence(idxB, idxA, cams)
    weight, pal = S.hud_weights()
    S1 = np.load(D.ROOT / "build" / "v9k" / "map1" / "sprites.npz")
    m1 = {q: S1["banks"][int(S1["bank_of"][0])][S1["penmap"][0, q]] for q in range(1, 16)}
    Rr = C["rows"]
    w0 = np.array([Rr[(Rr[:, 0] < 2) & (Rr[:, 5] == 0) & (Rr[:, 6] == q) & (Rr[:, 3] == 0), 7].sum() for q in range(16)],
                  np.float64)
    Rn = pickle.load(open(D.M2B / "l1l4" / "runs.pkl", "rb"))
    car_cm = np.zeros((16, 16), bool)
    rows = U["rows"]
    idx_of = {(int(r[0]), int(r[1])): i for i, r in enumerate(rows)}
    for ri, run in enumerate(("m2n", "m2q")):
        for t in sorted(Rn[run]):
            if any(k in ("car", "light") for k in Rn[run][t][4]):
                car_cm |= U["car"][idx_of[(ri, t)]]
    e5s = {}
    S1b = S1["banks"][int(S1["bank_of"][0])]
    m1_entries = sorted({int(S1["penmap"][0, q]) for q in range(1, 16)})
    m1_robo5 = np.array([S1b[e] for e in m1_entries], np.int64)
    kept = {}
    k_robo = 15 - len(m1_robo5)

    def robo_bank(mem, restarts):
        """RoboCop's bank under L5_top_m1robo: map 1's entries for him, fixed, and the rest fitted to its other palettes."""
        others = [p for p in mem if p != 0]
        if others and k_robo > 0:
            u, w = F.merged(src, others)
            free, _ = V.fit_bank(u, w, k_robo, fixed5=m1_robo5, restarts=restarts)
            return np.concatenate([m1_robo5, free])
        return np.concatenate([m1_robo5, np.repeat(m1_robo5[:1], max(k_robo, 0), 0)])

    def m1_banks(a):
        rb = a[0]
        banks = F.final_banks(src, {p: b for p, b in a.items() if b != rb}, [15, 15, 15], [np.zeros((0, 3), np.int64)] * 3)
        banks[rb] = robo_bank([p for p in a if a[p] == rb], 8)
        return banks
    search_note = None
    for name, allowed in configs.items():
        if name == "L5_top_m1robo":
            # L5_top's sets, RoboCop's bank as above; the local search again from L5_top's (repaired) assignment, as
            # that bank's 12 fixed entries change what the other palettes beside him cost
            allowed = {p: ({kept["L5_top"][0][0]} if p == 0 else s) for p, s in configs["L5_top"].items()}
            rb = kept["L5_top"][0][0]

            def bank_cost(b, mem, rb=rb):
                u, w = F.merged(src, mem)
                if b != rb:
                    return V.fit_bank(u, w, 15, fixed5=(), restarts=3)[1]
                bank = robo_bank(mem, 3)
                return float((V.cost(D.lab(u.astype(np.float64)), D.lab(V.shown(bank))).min(1) * w).sum())
            a_from = dict(kept["L5_top"][0])
            a_s, _ = search_allowed(src, allowed, a_from, bank_cost=bank_cost)

            def neighbours(a):
                out = []
                for p in a:
                    for b in allowed[p] - {a[p]}:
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
            # the characters first: the start, the search's end and every move or swap from either, each with its final
            # banks; of those with no pixel past and RoboCop shown as map 1 shows him, the ones within 1 % of the least
            # objective (the fit's own noise) are ranked by their worst character's mean dE, then by the objective
            seen, cands = set(), []
            for t in [a_from, a_s] + neighbours(a_from) + neighbours(a_s):
                key = tuple(sorted(t.items()))
                if key not in seen:
                    seen.add(key)
                    cands.append(t)
            scored = []
            for t in cands:
                bk_ = m1_banks(t)
                ev_, e5_ = evaluate(C, src, t, bk_, spal)
                same = all(tuple(e5_[0, q]) == tuple(int(v) for v in m1[q]) for q in range(1, 16) if w0[q] > 0)
                if ev_["all"]["breaks_pct"] == 0 and same:
                    worst = max(v["mean_dE"] for v in ev_["characters"].values() if v)
                    scored.append((F.objective(src, t, bk_), worst, t, bk_))
            omin = min(s[0] for s in scored)
            near = sorted([s for s in scored if s[0] <= 1.01 * omin], key=lambda s: (s[1], s[0]))
            _, _, a, banks = near[0]
            search_note = {"from": {int(p): int(b) + 1 for p, b in a_from.items()},
                           "objective_from": round(F.objective(src, a_from, m1_banks(a_from)) / 1e6, 2),
                           "search_end": {int(p): int(b) + 1 for p, b in a_s.items()},
                           "candidates": len(cands), "held": len(scored),
                           "within_1pct": [{"assign": {int(p): int(b) + 1 for p, b in s[2].items()},
                                            "objective": round(s[0] / 1e6, 2), "worst_character_mean": s[1]} for s in near],
                           "chosen_objective": round(near[0][0] / 1e6, 2)}
            print(name, "search", search_note, flush=True)
        elif name == "L5_free":
            a = init
        else:
            a, _ = search_allowed(src, allowed, init)
        if name == "L5_free":                       # m2b's own banks (its figures: 4.03 mean, RoboCop 1.78)
            banks = [np.array(b, np.int64) for b in f3["banks5"]]
        elif name != "L5_top_m1robo":
            banks = F.final_banks(src, a, [15, 15, 15], [np.zeros((0, 3), np.int64)] * 3)
        ev, e5 = evaluate(C, src, a, banks, spal)
        repair = None
        bad = [p for p, f in ev["by_palette"].items() if f["breaks_pct"] > 0]
        if bad and name != "L5_free":
            # K3b's guards first: a palette with pixels past them moves to another allowed bank, or swaps with a
            # palette of that bank; the candidate with no pixel past and the least objective wins
            cands = []
            for p in bad:
                for b in allowed[p] - {a[p]}:
                    t = dict(a)
                    t[p] = b
                    cands.append(t)
                    for q in [q for q in a if a[q] == b and a[p] in allowed[q]]:
                        t2 = dict(a)
                        t2[p], t2[q] = b, a[p]
                        cands.append(t2)
            best = None
            for t in cands:
                bk_ = (m1_banks(t) if name == "L5_top_m1robo" else
                       F.final_banks(src, t, [15, 15, 15], [np.zeros((0, 3), np.int64)] * 3))
                ev_, e5_ = evaluate(C, src, t, bk_, spal)
                if ev_["all"]["breaks_pct"] == 0:
                    obj = F.objective(src, t, bk_)
                    if best is None or obj < best[0]:
                        best = (obj, t, bk_, ev_, e5_)
            repair = {"palettes_past_before": bad, "candidates": len(cands), "found": best is not None}
            if best is not None:
                _, a, banks, ev, e5 = best
            print(name, "repair", repair, flush=True)
        e5s[name] = e5
        kept[name] = (dict(a), [b.copy() for b in banks])
        bank_of, entry = maps_of(a, banks, spal)
        hud = S.hud_table(U, pres, cams, bank_of, entry, weight, pal, idxA, log=False)
        car_free = {mode: {b: [x for x in range(1, 16) if (b, x) not in S.used_entries(car_cm, bank_of, entry,
                                                                                      mode == "by_palette")]
                           for b in (1, 2, 3)} for mode in ("observed", "by_palette")}
        sh = lambda c: np.round(V.shown(np.asarray(c, np.float64))).astype(int)  # noqa: E731
        robo = [{"pen": q, "dE_map1": round(float(V.de76(sh(m1[q])[None], sh(e5[0, q])[None])[0]), 2),
                 "dE_arcade": round(float(D.de(spal[q][None], e5[0, q][None])[0]), 2), "pixels": int(w0[q]),
                 "shown5": [int(v) for v in e5[0, q]]} for q in range(1, 16)]
        wt = np.array([r["pixels"] for r in robo], np.float64)
        res["refits"][name] = {
            "assign_v9990_banks": {int(p): int(b) + 1 for p, b in a.items()},
            "banks5": [b.tolist() for b in banks], "figures": ev,
            "hud": {sn: {"bank0_free_top": e["bank0_free_top"], "bank0_free_bot": e["bank0_free_bot"],
                         **{m: {"free_top": e[m]["free_top"], "free_bot": e[m]["free_bot"],
                                "hud_top": [e[m]["hud_top"]["free"], len(e[m]["hud_top"]["merged"]), e[m]["hud_top"]["max_dE"],
                                            e[m]["hud_top"]["merged"]],
                                "hud_bot": [e[m]["hud_bot"]["free"], len(e[m]["hud_bot"]["merged"]), e[m]["hud_bot"]["max_dE"],
                                            e[m]["hud_bot"]["merged"]],
                                "slack": [e[m]["swap_top"]["min_slack_lines"], e[m]["swap_bot"]["min_slack_lines"]],
                                "swap_top": e[m]["swap_top"]["entries"], "swap_bot": e[m]["swap_bot"]["entries"]}
                            for m in ("observed", "by_palette")}, "per_tick": e["per_tick"]} for sn, e in hud.items()},
            "car_free_on_its_lines": car_free, "guard_repair": repair,
            "search": search_note if name == "L5_top_m1robo" else None,
            "robocop": {"pens": robo, "weighted_dE_map1": round(float((wt * [r["dE_map1"] for r in robo]).sum() / wt.sum()), 2),
                        "max_dE_map1": max(r["dE_map1"] for r in robo if r["pixels"])}}
        D.progress(f"refit {name}: all {ev['all']['mean_dE']}/{ev['all']['p95_dE']} past {ev['all']['breaks_pct']} %, "
                   f"RoboCop {ev['by_palette'][0]['mean_dE']}; HUD top free (observed) "
                   + ", ".join(f"{sn} {res['refits'][name]['hud'][sn]['observed']['free_top']}" for sn in hud))
        print(name, json.dumps({k: v for k, v in res["refits"][name].items() if k not in ("banks5", "figures", "hud")}),
              flush=True)
        print("   all", ev["all"], "\n   chars", {k: (v["mean_dE"], v["p95_dE"], v["breaks_pct"]) for k, v in ev["characters"].items()})
        for sn, e in res["refits"][name]["hud"].items():
            print("   ", sn, {m: (e[m]["free_top"], e[m]["hud_top"][:3], e[m]["free_bot"], e[m]["hud_bot"][:3], e[m]["slack"])
                              for m in ("observed", "by_palette")}, e["per_tick"])
    np.savez_compressed(D.RUNS / "refit_e5.npz", **e5s)
    json.dump(res, open(D.RUNS / "refit.json", "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))
    D.progress("refit: done")


if __name__ == "__main__":
    main()
