#!/usr/bin/env python3
"""Step m2b, part l1l4: the palette entries each layer shows on window A's bands, frame by frame along both runs'
camera course; the HUD's colours in the free ones (raster swaps) and the swaps' lines (TM2D: one entry a line, written
in the true blank of a line by bandw).

    V9K_MAP=2 ~/.venvs/msxports/bin/python -I tools/v9k/m2b/l1l4/l1l4_bands.py      (after l1l4_layers.py)

Bands (window A lines; tools/v9k/v9hud.py, K3b): top 0-35 (the HUD's top group on 0-31 and SWAP_MARGIN 4 after), play
36-191, bottom 192-211 (the bottom group on 196-211 and SWAP_MARGIN 4 before).
Designs: L1 (bank 0 = the scenery in layer B with the car; bank 1 = the props in layer A, k entries, the rest the
sprites' spares) for k = 15, 11, 8; L4 k = 8 (bank 1 = 8 props' entries and 7 for the scenery cells moved into A).
"""
import json
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import l1l4common as L  # noqa: E402

A, V = L.A, L.V
import v9hud as HUD  # noqa: E402
from msxhud import char_ROM  # noqa: E402

X0, Y0 = 256, 256
TOP, BOT = 36, 192
H, W = 512, 1280


def presence(idx, wx, wy):
    """(212, 16) bool: entry e shown on window line l at window (wx, wy) (world top left)."""
    sub = np.zeros((A.WIN_H, 256), np.int64)
    a0, a1, b0, b1 = max(wy, Y0), min(wy + A.WIN_H, Y0 + H), max(wx, X0), min(wx + 256, X0 + W)
    sub[a0 - wy:a1 - wy, b0 - wx:b1 - wx] = idx[a0 - Y0:a1 - Y0, b0 - X0:b1 - X0]
    lines = np.repeat(np.arange(A.WIN_H), 256)
    return (np.bincount(lines * 16 + sub.reshape(-1), minlength=A.WIN_H * 16).reshape(A.WIN_H, 16) > 0)


def hud_weights(cap, pal):
    rom = char_ROM(A.SET)
    weight = {"top": {}, "bot": {}}
    for f in sorted(Path(cap).glob("v9k_text_*.bin")):
        t = int(f.stem[-5:])
        if t < 40:
            continue
        words = struct.unpack(">4096H", f.read_bytes())
        for g, rows in (("top", V.HUD_TOP_ROWS), ("bot", V.HUD_BOT_ROWS)):
            pic = HUD.hud_picture(rom, words, pal, rows)
            for v, n in zip(*np.unique(pic[pic >= 0], return_counts=True)):
                weight[g][int(v)] = weight[g].get(int(v), 0) + int(n)
    return weight


def schedule_top(deadlines):
    """The put-back after the top group: one entry a line from line 32 (the HUD's last line is 31), earliest deadline
    first; deadline = the first line the layer shows the entry. Returns (order [(entry, line, slack)], min slack)."""
    out, line = [], 32
    for e, d in sorted(deadlines.items(), key=lambda kv: kv[1]):
        out.append((e, line, d - line))
        line += 1
    return out, (min(s for _, _, s in out) if out else None)


def schedule_bot(releases, n_lines_before=196):
    """The HUD's bottom colours written one entry a line, the last on line 195 (the group's first line is 196); an
    entry can be written once the layer has shown it for the last time (release = its last line + 1). Latest release
    last. Returns (order [(entry, line, slack)], min slack)."""
    items = sorted(releases.items(), key=lambda kv: kv[1])
    n = len(items)
    out = []
    for i, (e, r) in enumerate(items):
        line = n_lines_before - n + i
        out.append((e, line, line - r))
    return out, (min(s for _, _, s in out) if out else None)


def main():
    L.progress("bands: start")
    world = A.load_world()
    Ld = np.load(L.OUT / "layers.npz")
    L4 = np.load(L.OUT / "layers_L4.npz")
    lj = json.load(open(L.OUT / "layers.json"))
    pal = A.palette(A.CAPS["m2n"])
    bank0 = Ld["bank0"].astype(np.int64)
    car_m = Ld["car_mask"]
    car_rgb = Ld["car_rgb"]
    # bank 0's indices: the base's, the car's pixels by its swap bank (entries 11-14 hold its colours on its lines)
    carbank = bank0.copy()
    sw = lj["car"]["L1_in_B_swap"]
    for e, c in zip(sw["entries"], sw["colours5"]):
        carbank[e] = c
    idx0 = world["idx"].astype(np.int64).copy()
    u, inv = np.unique(car_rgb[car_m], axis=0, return_inverse=True)
    idx0[car_m] = V.nearest(u, carbank)[inv.reshape(-1)]
    prop_m, prop_rgb = Ld["prop_mask"], Ld["prop_rgb"]
    curve_banks = {}
    designs = {}
    for k in (15, 11, 8):
        b1 = np.array(L4[f"bank1_k{k}"], np.int64)
        pb = b1[1:1 + k]
        i1 = np.zeros((H, W), np.int64)
        u, inv = np.unique(prop_rgb[prop_m], axis=0, return_inverse=True)
        i1[prop_m] = V.nearest(u, pb)[inv.reshape(-1)] + 1
        designs[f"L1_k{k}"] = {"idx0": idx0, "idx1": i1.copy(), "spare": list(range(1 + k, 16)), "k": k}
        curve_banks[k] = b1
    # L4 k8: the moved cells' layer-A pixels (where the shown colour differs from L1's) by bank 1's entries
    b1 = curve_banks[8]
    show1, show4 = Ld["show1"].astype(np.int64), L4["show4_k8"].astype(np.int64)
    mv = np.repeat(np.repeat(L4["moved_k8"], 8, 0), 8, 1)
    apix = mv & (show4 != show1).any(-1)
    i4 = designs["L1_k8"]["idx1"].copy()
    match = (show4[apix][:, None, :] == b1[None, 1:, :]).all(-1)
    assert match.any(1).all()
    i4[apix] = match.argmax(1) + 1
    designs["L4_k8"] = {"idx0": idx0, "idx1": i4, "spare": [], "k": 8}
    # every frame's window
    cams = {}
    for run in ("m2n", "m2q"):
        tab, _ = A.frames(run)
        for row in tab:
            cams.setdefault((int(row[4]), int(row[5])), set()).add(int(row[8]))
    weight = hud_weights(A.CAPS["m2n"], pal)
    res = {"bands": {"top": [0, TOP - 1], "play": [TOP, BOT - 1], "bottom": [BOT, A.WIN_H - 1]},
           "cameras": len(cams), "designs": {}}
    for dn, d in designs.items():
        per = {}
        for (wx, wy), sts in cams.items():
            p0 = presence(d["idx0"], wx, wy)
            p1 = presence(d["idx1"], wx, wy)
            per[(wx, wy)] = (p0, p1, sts)
        out = {}
        for si, sn in enumerate("ABCDE"):
            ps = [(p0, p1) for (p0, p1, sts) in per.values() if si in sts]
            if not ps:
                continue
            e = {"cameras": len(ps)}
            for bn, j in (("bank0", 0), ("bank1", 1)):
                pr = np.array([p[j] for p in ps])                  # (n, 212, 16)
                top_on = pr[:, :TOP].any((0, 1))
                bot_on = pr[:, BOT:].any((0, 1))
                play_on = pr[:, TOP:BOT].any((0, 1))
                e[bn] = {"shown_top": [int(x) for x in np.where(top_on[1:])[0] + 1],
                         "free_top": [int(x) for x in np.where(~top_on[1:])[0] + 1],
                         "free_play": [int(x) for x in np.where(~play_on[1:])[0] + 1],
                         "free_bot": [int(x) for x in np.where(~bot_on[1:])[0] + 1]}
                # deadlines: first line >= TOP where the entry shows (min over frames); releases: last line < BOT
                first = {}
                last = {}
                for ent in e[bn]["free_top"]:
                    on = pr[:, TOP:, ent].any(0)
                    first[ent] = int(TOP + np.argmax(on)) if on.any() else A.WIN_H
                for ent in e[bn]["free_bot"]:
                    on = pr[:, :BOT, ent].any(0)
                    last[ent] = int(np.where(on)[0].max()) if on.any() else -1
                e[bn]["first_use_after_top"] = first
                e[bn]["last_use_before_bot"] = last
            spare = set(d["spare"])
            # per frame: the entries free on each band at that frame (the driver could pick per frame: K3b's I)
            nf_t, nf_b = [], []
            for p0, p1 in ps:
                nf_t.append(int((~p0[:TOP, 1:].any(0)).sum() + sum(1 for x in range(1, 16)
                                                                      if x not in spare and not p1[:TOP, x].any())))
                nf_b.append(int((~p0[BOT:, 1:].any(0)).sum() + sum(1 for x in range(1, 16)
                                                                      if x not in spare and not p1[BOT:, x].any())))
            nf_t, nf_b = np.array(nf_t), np.array(nf_b)
            e["per_camera_free"] = {"top_min": int(nf_t.min()), "top_share_17": round(100 * float((nf_t >= 17).mean()), 1),
                                    "bot_min": int(nf_b.min()), "bot_share_13": round(100 * float((nf_b >= 13).mean()), 1)}
            ft = {0: e["bank0"]["free_top"], 1: [x for x in e["bank1"]["free_top"] if x not in spare]}
            fb = {0: e["bank0"]["free_bot"], 1: [x for x in e["bank1"]["free_bot"] if x not in spare]}
            e["hud_top"] = HUD.group_fit(weight["top"], pal, {b: v for b, v in ft.items() if v})
            e["hud_bot"] = HUD.group_fit(weight["bot"], pal, {b: v for b, v in fb.items() if v})
            # the swaps: the entries the HUD takes, bank 1's props entries first (the props show only on the street's
            # lines), then bank 0's; a group's colours count (5 bits, after merges) entries
            def take(free, n, firsts):
                c = [(1, x) for x in free[1]] + [(0, x) for x in free[0]]
                c.sort(key=lambda bx: -firsts[bx])          # the latest first use (most slack) first
                return c[:n]
            fu = {(b, x): e[f"bank{b}"]["first_use_after_top"][x] for b in (0, 1) for x in ft[b]}
            lu = {(b, x): -e[f"bank{b}"]["last_use_before_bot"][x] for b in (0, 1) for x in fb[b]}
            nt = e["hud_top"]["colours5"] - len(e["hud_top"]["merged"])
            nb = e["hud_bot"]["colours5"] - len(e["hud_bot"]["merged"])
            tk = take(ft, nt, fu)
            bk = take(fb, nb, lu)
            st, smin = schedule_top({f"{b}:{x}": fu[(b, x)] for b, x in tk})
            sb, bmin = schedule_bot({f"{b}:{x}": -lu[(b, x)] + 1 for b, x in bk})
            e["swap_top"] = {"entries": [f"{b}:{x}" for b, x in tk], "putback": st, "min_slack_lines": smin}
            e["swap_bot"] = {"entries": [f"{b}:{x}" for b, x in bk], "writes": sb, "min_slack_lines": bmin}
            out[sn] = e
        res["designs"][dn] = out
    json.dump(res, open(L.OUT / "bands.json", "w"), indent=1, default=int)
    L.progress("bands: done")
    for dn, out in res["designs"].items():
        for sn, e in out.items():
            print(dn, sn, "b0 free top", e["bank0"]["free_top"], "bot", e["bank0"]["free_bot"], "| b1 shown top",
                  e["bank1"]["shown_top"], "free bot", e["bank1"]["free_bot"], "free play", e["bank1"]["free_play"])
            print("    hud top", {q: e["hud_top"][q] for q in ("colours5", "free", "mean_dE", "max_dE")}, len(e["hud_top"]["merged"]),
                  "bot", {q: e["hud_bot"][q] for q in ("colours5", "free", "mean_dE", "max_dE")}, len(e["hud_bot"]["merged"]),
                  "| slack top", e["swap_top"]["min_slack_lines"], "bot", e["swap_bot"]["min_slack_lines"], e["per_camera_free"])


if __name__ == "__main__":
    main()
