#!/usr/bin/env python3
"""Step d2s, item 1: L5's shared bank 0 on the streets (stretches A-E): the scenery (layer B) and the props (layer A,
the rubble $0B and the railings $0A) in one bank of 15 entries and the black backdrop.

    M2B_RUNS=... D2S_RUNS=... V9K_MAP=2 ~/.venvs/msxports/bin/python -I tools/v9k/m2b/d2s/d2s_bank0.py

- L5a: L1's scenery bank as it is (build/v9k/map2's base conversion: L1's layer B); the props take its nearest entries
  1-15 (layer A has no index 0). Also the props with black allowed (L3's mapping: m2b's L3i "props in the scenery
  bank" and L3ii, which refits to the same 16 colours), to confirm m2b's L3 prop figures.
- L5b: one joint fit of the 15 entries over the scenery of A-E and the props (d2scommon.fit_joint, K3b's cost), the
  props' pixels weighted wp times (the rule for wp below).
- L5c: L5b with map 1's scene rule (tools/v9k/v9scenes.py, map 2's cuts at s 512, 768, 1144): the entries a cut's window
  (4 px wider) shows, the scenery's and the props', keep L5b's colour in both scenes' banks; the scene's other entries
  are refitted jointly to the pixels only that scene shows.
  The weight: of WP_LADDER's, the one whose props hold K3b's guards on every stretch with the lowest scenery mean dE
  over A-E (pixels weighted); ties to the smaller weight. Then the guard pass: the colours still past K3b's guards
  (scenery or props) are weighted G times more and the bank refitted from L5b's; of GUARD_LADDER's, the G with no
  pixel past on any stretch and the least joint cost under the original weights (the fit's own measure: the scenery's
  cost plus the props' times the weight; L5b's unguarded figures are kept beside it).
  L5c's scene refits weight the colours past the guards under the scene's starting bank the same G times. Checked: every pair of frames in a row of MAME runs m2n and
  m2q, the world pixels both show keep their colour (0 changes, at the cuts too); the bytes a cut writes.
Figures by stretch as m2b's l1l4 (l1l4_layers.figs; each world pixel window A shows in the stretch's frames once; the
car's pixels left out of the scenery). L1 and L4t's rows come from m2b's own outputs (l1l4 layers.json, synth l4t.json).
Writes D2S_RUNS/bank0.json and bank0.npz (each way's shown colours and indices over the world).
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d2scommon as D  # noqa: E402

A, V = D.A, D.V
import v9scenes as VS  # noqa: E402

WP_LADDER = (1, 2, 4, 8, 16, 32, 64)
GUARD_LADDER = (10, 30, 100, 300)


def past_flags(src8, bank5, props=False):
    """Per colour: shown by its nearest entry (props: entries 1-15) past K3b's guards (m2bapi.breaks' test)."""
    src8 = np.asarray(src8).reshape(-1, 3)
    if not len(src8):
        return np.zeros(0, bool)
    b = np.asarray(bank5, np.int64)[1:] if props else np.asarray(bank5, np.int64)
    a = V.nearest(src8, b)
    la, lb = D.lab(src8.astype(np.float64)), D.lab(V.shown(b[a].astype(np.float64)))
    de = np.sqrt(((la - lb) ** 2).sum(1))
    hue = np.array([V.hue_break(la[i:i + 1], lb[i:i + 1])[0, 0] for i in range(len(la))]) & (de > 5)
    return hue | (np.abs(la[:, 0] - lb[:, 0]) > 20)


def stretch_union(Ld, names=D.SN):
    m = np.zeros((D.H, D.W), bool)
    for s in names:
        m |= Ld[f"stretch_{s}"]
    return m


def by_stretch(Ld, scen_m, prop_m, rgb, prop_rgb, scen5, prop5):
    out = {}
    for s in D.SN:
        sm = Ld[f"stretch_{s}"]
        a, b = sm & scen_m, sm & prop_m
        out[s] = {"scenery": D.figs(rgb[a], scen5[a]), "props": D.figs(prop_rgb[b], prop5[b]) if b.any() else None}
    return out


def scenes_l5c(world, scen_m, prop_m, prop_rgb, idxB, idxA, bank, wp, cuts=D.CUTS, guard=1):
    """map 1's scene rule (v9scenes.main2) on L5b's two index images: returns (banks (n, 16, 3), owner (H, W) int8,
    idxB2, idxA2, info)."""
    box = world["box"]
    rgb = world["rgb"]
    cuts = list(cuts)
    bounds = [0] + cuts + [1281]
    at_cut = np.zeros((D.H, D.W), bool)
    for c in cuts:
        r0, r1, c0, c1 = VS.win_rect(*VS.path(c), box, VS.MARGIN)
        at_cut[r0:r1, c0:c1] = True
    owner = np.full((D.H, D.W), -1, np.int8)
    for i in range(len(bounds) - 1):
        m = np.zeros((D.H, D.W), bool)
        for s_ in range(bounds[i], min(bounds[i + 1], 1281)):
            r0, r1, c0, c1 = VS.win_rect(*VS.path(s_), box, VS.MARGIN if s_ in (bounds[i], bounds[i + 1] - 1) else 0)
            m[r0:r1, c0:c1] = True
        owner[m & ~at_cut & (owner < 0)] = i
    banks, info = [], []
    idxB2, idxA2 = idxB.copy(), idxA.copy()
    for i in range(len(bounds) - 1):
        keep = set()
        for c in (bounds[i], bounds[i + 1]):
            if c in cuts:
                r0, r1, c0, c1 = VS.win_rect(*VS.path(c), box, VS.MARGIN)
                sub_b = idxB[r0:r1, c0:c1][scen_m[r0:r1, c0:c1] | world["opaque"][r0:r1, c0:c1]]
                sub_a = idxA[r0:r1, c0:c1][prop_m[r0:r1, c0:c1]]
                keep |= set(int(e) for e in np.unique(sub_b)) | set(int(e) for e in np.unique(sub_a))
        keep.discard(0)
        own_s = (owner == i) & scen_m
        own_p = (owner == i) & prop_m
        var = [e for e in range(1, 16) if e not in keep]
        bk = bank.copy()
        if var and (own_s.any() or own_p.any()):
            us, ws = A.colours_of(rgb[own_s]) if own_s.any() else (np.zeros((0, 3), np.uint8), np.zeros(0))
            up, wpp = A.colours_of(prop_rgb[own_p]) if own_p.any() else (np.zeros((0, 3), np.uint8), np.zeros(0))
            fs, fp = np.zeros(len(us), bool), np.zeros(len(up), bool)
            if guard > 1:
                fs, fp = past_flags(us, bank), past_flags(up, bank, True)
            for _ in range(4):                  # the guard pass: the colours past under the refit weighted too
                ws2, wp2 = ws.astype(np.float64).copy(), (wpp * wp).astype(np.float64)
                ws2[fs] *= guard
                wp2[fp] *= guard
                bk, _ = D.fit_joint(us, ws2, up, wp2, kept={e: bank[e] for e in keep}, restarts=4, starts=(bank,))
                if guard <= 1:
                    break
                ns, npp = past_flags(us, bk), past_flags(up, bk, True)
                if not (ns & ~fs).any() and not (npp & ~fp).any():
                    break
                fs, fp = fs | ns, fp | npp
            si, pi = D.assign_layers(rgb[own_s], prop_rgb[own_p], bk)
            idxB2[own_s] = si
            idxA2[own_p] = pi
        banks.append(bk)
        info.append({"course": [bounds[i], min(bounds[i + 1], 1281) - 1], "camera_from": VS.path(bounds[i]),
                     "camera_to": VS.path(min(bounds[i + 1], 1281) - 1), "entries_kept": sorted(keep),
                     "entries_refitted": var, "own_pixels_scenery": int(own_s.sum()), "own_pixels_props": int(own_p.sum())})
    return np.array(banks), owner, idxB2, idxA2, info


def shown_scenes(banks, owner, idxB2, idxA2, bank):
    """The colour each world pixel shows: its owner scene's bank (a kept pixel's colour is the same in every bank)."""
    sB, sA = bank[idxB2], bank[idxA2]
    for i, bk in enumerate(banks):
        m = owner == i
        sB[m], sA[m] = bk[idxB2[m]], bk[idxA2[m]]
    return sB, sA


def check_frames(world, scen_m, prop_m, banks, owner, idxB2, idxA2, bank):
    """Every frame (m2n, m2q) shows the layers' indices (idxB2, idxA2: a pixel re-indexed for the scene that owns it)
    in its own scene's bank (by the camera's course position). Counted: (1) the pixels a frame shows that another scene
    owns (they would show a wrong colour); (2) at each pair of frames in a row with a scene change, the world pixels both
    windows show whose colour changes."""
    rep = {"frames": 0, "pairs": 0, "scene_changes": [], "pixels_changed": 0, "foreign_pixels": 0}
    show = scen_m | prop_m
    for run in ("m2n", "m2q"):
        tab, _ = A.frames(run)
        prev = None
        for row in tab:
            wx, wy = int(row[4]), int(row[5])
            s = D.course_s(wx, wy)
            sc = D.scene_of(s)
            rep["frames"] += 1
            a0, a1, b0, b1 = max(0, wy - D.Y0), min(D.H, wy + A.WIN_H - D.Y0), max(0, wx - D.X0), min(D.W, wx + 256 - D.X0)
            ow = owner[a0:a1, b0:b1]
            rep["foreign_pixels"] += int(((ow >= 0) & (ow != sc) & show[a0:a1, b0:b1]).sum())
            if prev is not None:
                rep["pairs"] += 1
                pwx, pwy, psc = prev
                if psc != sc:
                    x0, x1 = max(wx, pwx), min(wx, pwx) + 256        # the world rect both windows show
                    y0, y1 = max(wy, pwy), min(wy, pwy) + A.WIN_H
                    a0, a1, b0, b1 = max(0, y0 - D.Y0), min(D.H, y1 - D.Y0), max(0, x0 - D.X0), min(D.W, x1 - D.X0)
                    n = 0
                    if a0 < a1 and b0 < b1:
                        sl = (slice(a0, a1), slice(b0, b1))
                        for idx, msk in ((idxB2, scen_m), (idxA2, prop_m)):
                            ix, m = idx[sl], msk[sl]
                            n += int(((banks[psc][ix] != banks[sc][ix]).any(-1) & m).sum())
                    rep["scene_changes"].append({"run": run, "frame": int(row[0]), "tick": int(row[1]), "from": psc,
                                                 "to": sc, "s": int(s), "pixels_changed": n})
                    rep["pixels_changed"] += n
            prev = (wx, wy, sc)
    return rep


def main():
    D.progress("item 1 (bank 0): start")
    world = A.load_world()
    Ld, lj = D.l1l4_layers()
    rgb, op = world["rgb"], world["opaque"]
    car_m = Ld["car_mask"]
    prop_m, prop_rgb = Ld["prop_mask"], Ld["prop_rgb"]
    streets = stretch_union(Ld)
    scen_m = op & ~car_m                       # l1l4's scenery (the car's pixels out; the pixels under the props in)
    bank_l1 = world["bank"].copy()
    res = {"definition": "each world pixel window A shows in the stretch's frames of m2n and m2q once; the scenery "
                         "without the car's pixels; the props $0A and $0B", "ways": {}}
    # --- L1 and L4t (m2b's own figures)
    l4t = json.load(open(D.M2B / "synth" / "l4t" / "l4t.json"))
    res["ways"]["L1"] = {s: {"scenery": lj["by_stretch"][s]["scenery_L1"], "props": lj["by_stretch"][s]["props_k15"]}
                         for s in D.SN}
    res["ways"]["L4t"] = {s: {"scenery": l4t["variants"]["L4t"]["by_stretch"][s]["scenery"],
                              "props": lj["by_stretch"][s]["props_k8"]} for s in D.SN}
    # --- L5a
    idxB_a = world["idx"].astype(np.int64)
    idxA_a = np.zeros((D.H, D.W), np.int64)
    idxA_a[prop_m] = D.nearest_px(prop_rgb[prop_m], bank_l1[1:]) + 1
    sB, sA = bank_l1[idxB_a], bank_l1[idxA_a]
    res["ways"]["L5a"] = by_stretch(Ld, scen_m, prop_m, rgb, prop_rgb, sB, sA)
    blk = np.zeros((D.H, D.W), np.int64)
    blk[prop_m] = D.nearest_px(prop_rgb[prop_m], bank_l1)
    res["L5a_props_black_allowed"] = {s: D.figs(prop_rgb[Ld[f"stretch_{s}"] & prop_m],
                                                bank_l1[blk][Ld[f"stretch_{s}"] & prop_m]) for s in D.SN}
    res["L5a_props_to_black"] = int((blk[prop_m] == 0).sum())
    l3 = json.load(open(D.M2B / "l2l3" / "fits.json"))
    res["m2b_L3ii_props"] = l3["L3ii"]["props"]
    res["m2b_L3i_props_in_scenery_bank"] = l3["L3i"]["props_in_scenery_bank"]
    D.progress("item 1: L5a measured")
    # --- L5b: the joint fit, the props weighted wp times
    sm = streets & scen_m
    us, ws = A.colours_of(rgb[sm])
    pm_all = streets & prop_m
    up, wpix = A.colours_of(prop_rgb[pm_all])
    ladder = {}
    chosen = None
    for wp in WP_LADDER:
        bk, tot = D.fit_joint(us, ws, up, wpix * wp, restarts=6, starts=(bank_l1,))
        iB = idxB_a.copy()
        iB[op] = D.nearest_px(rgb[op], bk)
        iA = np.zeros((D.H, D.W), np.int64)
        iA[prop_m] = D.nearest_px(prop_rgb[prop_m], bk[1:]) + 1
        f = by_stretch(Ld, scen_m, prop_m, rgb, prop_rgb, bk[iB], bk[iA])
        props_past = max(f[s]["props"]["breaks_pct"] for s in D.SN if f[s]["props"])
        scen_past = max(f[s]["scenery"]["breaks_pct"] for s in D.SN)
        ladder[wp] = {"bank": bk.tolist(), "cost": round(tot, 1), "props_past_max": props_past,
                      "scenery_past_max": scen_past, "by_stretch": f}
        D.progress(f"item 1: L5b wp {wp}: props past max {props_past} %, scenery past max {scen_past} %")
        print("L5b wp", wp, "props past", props_past, "scenery past", scen_past,
              {s: (f[s]["scenery"]["mean_dE"], f[s]["props"]["mean_dE"] if f[s]["props"] else None) for s in D.SN}, flush=True)
        npx = sum(f[s]["scenery"]["pixels"] for s in D.SN)
        ladder[wp]["scenery_mean_AE"] = round(sum(f[s]["scenery"]["mean_dE"] * f[s]["scenery"]["pixels"]
                                                  for s in D.SN) / npx, 3)
    ok = [w for w in WP_LADDER if ladder[w]["props_past_max"] == 0]
    chosen = min(ok, key=lambda w: (ladder[w]["scenery_mean_AE"], w)) if ok else \
        min(ladder, key=lambda w: (ladder[w]["props_past_max"], ladder[w]["scenery_past_max"]))
    res["L5b_weight_ladder"] = {w: {q: v for q, v in d.items() if q != "by_stretch"} | {
        "scenery_mean": {s: d["by_stretch"][s]["scenery"]["mean_dE"] for s in D.SN},
        "props_mean": {s: d["by_stretch"][s]["props"]["mean_dE"] for s in D.SN if d["by_stretch"][s]["props"]}}
        for w, d in ladder.items()}
    res["L5b_weight"] = chosen
    bank_b = np.array(ladder[chosen]["bank"], np.int64)
    res["L5b_unguarded"] = {"bank": bank_b.tolist(), "by_stretch": ladder[chosen]["by_stretch"]}
    guard = 1
    if ladder[chosen]["scenery_past_max"] > 0 or ladder[chosen]["props_past_max"] > 0:
        fs, fp = past_flags(us, bank_b), past_flags(up, bank_b, True)
        gl = {}
        for G in GUARD_LADDER:
            w2, p2 = ws.astype(np.float64).copy(), (wpix * chosen).astype(np.float64)
            w2[fs] *= G
            p2[fp] *= G
            bk, _ = D.fit_joint(us, w2, up, p2, restarts=6, starts=(bank_b,))
            iB = idxB_a.copy()
            iB[op] = D.nearest_px(rgb[op], bk)
            iA = np.zeros((D.H, D.W), np.int64)
            iA[prop_m] = D.nearest_px(prop_rgb[prop_m], bk[1:]) + 1
            f = by_stretch(Ld, scen_m, prop_m, rgb, prop_rgb, bk[iB], bk[iA])
            past = max(max(f[s_]["scenery"]["breaks_pct"] for s_ in D.SN),
                       max(f[s_]["props"]["breaks_pct"] for s_ in D.SN if f[s_]["props"]))
            npx = sum(f[s_]["scenery"]["pixels"] for s_ in D.SN)
            mean = round(sum(f[s_]["scenery"]["mean_dE"] * f[s_]["scenery"]["pixels"] for s_ in D.SN) / npx, 3)
            ppx = sum(f[s_]["props"]["pixels"] for s_ in D.SN if f[s_]["props"])
            pmean = round(sum(f[s_]["props"]["mean_dE"] * f[s_]["props"]["pixels"] for s_ in D.SN if f[s_]["props"]) / ppx, 3)
            jt = D.joint_total(D.lab(us.astype(np.float64)), ws, D.lab(up.astype(np.float64)), wpix * chosen, bk)
            gl[G] = {"bank": bk.tolist(), "past_max": past, "scenery_mean_AE": mean, "props_mean_AE": pmean,
                     "joint_cost": round(jt, 1), "by_stretch": f}
            D.progress(f"item 1: guard pass G {G}: past max {past} %, scenery mean A-E {mean}, props {pmean}, "
                       f"joint cost {round(jt)}")
        okg = [G for G in GUARD_LADDER if gl[G]["past_max"] == 0]
        if okg:
            guard = min(okg, key=lambda G: (gl[G]["joint_cost"], G))
            bank_b = np.array(gl[guard]["bank"], np.int64)
            ladder[chosen]["by_stretch"] = gl[guard]["by_stretch"]
        res["L5b_guard_ladder"] = {G: {k: v for k, v in e.items() if k != "by_stretch"} for G, e in gl.items()}
    res["L5b_guard"] = guard
    res["ways"]["L5b"] = ladder[chosen]["by_stretch"]
    idxB_b = idxB_a.copy()
    idxB_b[op] = D.nearest_px(rgb[op], bank_b)
    idxA_b = np.zeros((D.H, D.W), np.int64)
    idxA_b[prop_m] = D.nearest_px(prop_rgb[prop_m], bank_b[1:]) + 1
    # --- L5c: the scenes
    banks_c, owner, idxB_c, idxA_c, sc_info = scenes_l5c(world, scen_m | (op & car_m), prop_m, prop_rgb, idxB_b,
                                                         idxA_b, bank_b, chosen, guard=guard)
    sBc, sAc = shown_scenes(banks_c, owner, idxB_c, idxA_c, bank_b)
    res["ways"]["L5c"] = by_stretch(Ld, scen_m, prop_m, rgb, prop_rgb, sBc, sAc)
    for i in range(len(banks_c) - 1):
        ch = [e for e in range(16) if (banks_c[i][e] != banks_c[i + 1][e]).any()]
        sc_info[i]["entries_rewritten_at_next_cut"] = ch
        sc_info[i]["bytes_at_next_cut"] = 3 * len(ch)
    res["L5c_scenes"] = sc_info
    res["L5c_banks"] = banks_c.tolist()
    res["L5c_check"] = check_frames(world, scen_m | (op & car_m), prop_m, banks_c, owner, idxB_c, idxA_c, bank_b)
    # one more cut on the upper street (s 0-511, where base's rule found none): every 16 px, where the cut's window
    # shows at most 14 of bank 0's entries; the figures of A and B
    search = []
    box = world["box"]
    for c in range(32, 497, 16):
        r0, r1, c0, c1 = VS.win_rect(*VS.path(c), box, VS.MARGIN)
        shown = set(int(e) for e in np.unique(idxB_b[r0:r1, c0:c1][op[r0:r1, c0:c1]])) | \
            set(int(e) for e in np.unique(idxA_b[r0:r1, c0:c1][prop_m[r0:r1, c0:c1]]))
        shown.discard(0)
        row = {"cut": c, "entries_at_cut": len(shown)}
        if len(shown) <= 14:
            bk2, ow2, iB2, iA2, _ = scenes_l5c(world, scen_m | (op & car_m), prop_m, prop_rgb, idxB_b, idxA_b, bank_b,
                                                chosen, cuts=(c,) + tuple(D.CUTS), guard=guard)
            s2B, s2A = shown_scenes(bk2, ow2, iB2, iA2, bank_b)
            f2 = by_stretch(Ld, scen_m, prop_m, rgb, prop_rgb, s2B, s2A)
            row.update({s: {"scenery": [f2[s]["scenery"]["mean_dE"], f2[s]["scenery"]["p95_dE"],
                                        f2[s]["scenery"]["breaks_pct"]],
                            "props": [f2[s]["props"]["mean_dE"], f2[s]["props"]["breaks_pct"]] if f2[s]["props"] else None}
                        for s in "AB"})
        search.append(row)
    res["L5c_upper_cut_search"] = search
    D.progress("item 1: the upper street's cut searched: " + "; ".join(
        f"{r['cut']}: {r['entries_at_cut']}" + (f" A {r['A']['scenery'][2]} B {r['B']['scenery'][2]}" if "A" in r else "")
        for r in search))
    D.progress(f"item 1: L5c measured; frames check {res['L5c_check']['pixels_changed']} pixels changed at "
               f"{len(res['L5c_check']['scene_changes'])} scene changes")
    # --- the best way: the fewest pixels past the guards (scenery and props), then the mean dE
    def score(w):
        f = res["ways"][w]
        past = sum(f[s]["scenery"]["breaks_pct"] * f[s]["scenery"]["pixels"] for s in D.SN) + \
            sum(f[s]["props"]["breaks_pct"] * f[s]["props"]["pixels"] for s in D.SN if f[s]["props"])
        mean = sum(f[s]["scenery"]["mean_dE"] * f[s]["scenery"]["pixels"] for s in D.SN)
        return (round(past, 3), mean)
    res["scores"] = {w: score(w) for w in ("L5a", "L5b", "L5c")}
    best = min(("L5a", "L5b", "L5c"), key=score)
    res["best"] = best
    np.savez_compressed(D.RUNS / "bank0.npz", bank_l1=bank_l1, bank_b=bank_b, banks_c=banks_c, owner=owner,
                        idxB_a=idxB_a.astype(np.uint8), idxA_a=idxA_a.astype(np.uint8),
                        idxB_b=idxB_b.astype(np.uint8), idxA_b=idxA_b.astype(np.uint8),
                        idxB_c=idxB_c.astype(np.uint8), idxA_c=idxA_c.astype(np.uint8),
                        sB_c=sBc.astype(np.uint8), sA_c=sAc.astype(np.uint8))
    json.dump(res, open(D.RUNS / "bank0.json", "w"), indent=1, default=int)
    D.progress(f"item 1: done (best {best}, wp {chosen})")
    for w in ("L1", "L4t", "L5a", "L5b", "L5c"):
        f = res["ways"][w]
        print(w, " | ".join(f"{s} scen {f[s]['scenery']['colours_shown']}, {f[s]['scenery']['mean_dE']}/"
                            f"{f[s]['scenery']['p95_dE']}, {f[s]['scenery']['breaks_pct']} %; props "
                            + (f"{f[s]['props']['colours_shown']}, {f[s]['props']['mean_dE']}/{f[s]['props']['p95_dE']}, "
                               f"{f[s]['props']['breaks_pct']} %" if f[s]["props"] else "-") for s in D.SN))
    print("best", best, res["scores"], "wp", chosen, "props to black under L5a", res["L5a_props_to_black"])
    print("scenes", json.dumps(sc_info, default=int))
    print("check", {k: v for k, v in res["L5c_check"].items() if k != "scene_changes"}, res["L5c_check"]["scene_changes"][:12])


if __name__ == "__main__":
    main()
