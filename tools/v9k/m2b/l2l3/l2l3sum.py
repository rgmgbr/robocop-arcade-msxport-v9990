#!/usr/bin/env python3
"""Step m2b, part "l2l3": the entries left for the sprites by band, the props' entries against the HUD's swaps, and
the figures' table (2026-12-12). Run after l2l3hud.py and l2l3rom.py:

    V9K_MAP=2 python3 -I tools/v9k/m2b/l2l3/l2l3sum.py

The HUD takes the entries the swap schedule holds (l2l3hud: one a line, true blanks), the layers' shown-but-free ones
first, so that the entries no layer pixel shows in the stretch stay for the sprites; under L3 the top group's and the
bottom group's shortfall comes from bank 0 (the third sprite bank) on that band. Writes $M2B_RUNS/l2l3/sum.json
and MAIN/build/v9k/previews_map2/l2l3/figures.txt.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from l2l3com import A, V, OUT, PREV, ST, positions  # noqa: E402
from l2l3hud import entry_maps, cumul, lines_of  # noqa: E402
from l2l3fit import world_props  # noqa: E402

HUD = {"top": 17, "bot": 13}


def main():
    H = json.load(open(OUT / "hud.json"))
    Fj = json.load(open(OUT / "fits.json"))
    R = json.load(open(OUT / "rom.json"))
    F = np.load(OUT / "fits.npz")
    world = A.load_world()
    pr = world_props(world)
    pm, prgb = pr["props"]
    out = {"sprites_by_band": {}, "props_vs_bottom_swaps": {}}
    for d in ("L2t", "L3i", "L3ii"):
        rows = {}
        for s in "ABCDEF":
            h = H["designs"][d][s]
            ns = set(h["never_shown"])
            top, bot = h["swap_top"], h["swap_bottom"]
            ht = sorted(top, key=lambda e: e in ns)[:HUD["top"]]
            hb = sorted(bot, key=lambda e: e in ns)[:HUD["bot"]]
            if d.startswith("L2"):
                sp = 30
                rows[s] = {"hud_top_entries": len(ht), "hud_top_merged": max(0, HUD["top"] - len(ht)),
                           "hud_bot_entries": len(hb), "hud_bot_merged": max(0, HUD["bot"] - len(hb)),
                           "never_shown": len(ns),
                           "top_band": sp + len(ns - set(ht)), "play_band": sp + len(ns),
                           "bottom_band": sp + len(ns - set(hb))}
            else:
                b0_top = max(0, HUD["top"] - len(ht))      # the shortfall from bank 0, the third sprite bank
                b0_bot = max(0, HUD["bot"] - len(hb))
                rows[s] = {"hud_top_bank1": len(ht), "hud_top_bank0": b0_top, "hud_bot_bank1": len(hb),
                           "hud_bot_bank0": b0_bot, "never_shown": len(ns),
                           "top_band": 30 + (15 - b0_top) + len(ns - set(ht)), "play_band": 45 + len(ns),
                           "bottom_band": 30 + (15 - b0_bot) + len(ns - set(hb))}
        out["sprites_by_band"][d] = rows
    # the props as sprites coloured from a scenery bank (L2t bank 0, L3i bank 1): their entries and the bottom swaps
    for d, bank_key, off in (("L2t", "L2t_bank0", 0), ("L3i", "L3i_bank", 16)):
        bk = F[bank_key]
        u, inv = np.unique(prgb[pm], axis=0, return_inverse=True)
        ents = set((V.nearest(u, bk) + off).tolist()) - {off}
        em = entry_maps()[d]
        oh = cumul(em)
        rr = {}
        for s, P in positions().items():
            if not len(P):
                continue
            first, last = lines_of(oh, P, world["box"])
            cands = [e for e in ((range(1, 16)) if d == "L3i" else list(range(1, 16)) + list(range(17, 32)))]
            if d == "L3i":
                cands = [16 + e for e in range(1, 16)]
            keep = [e for e in cands if e not in ents]
            from l2l3hud import schedule
            top, bot = schedule(first, last, keep)
            rr[s] = {"props_entries": sorted(ents), "top_swaps_without_them": len(top), "bottom_swaps_without_them": len(bot)}
        out["props_vs_bottom_swaps"][d] = rr
    with open(OUT / "sum.json", "w") as f:
        json.dump(out, f, indent=1)
    # ---- figures.txt
    L = []
    w = L.append
    w("Map 2, designs L2 and L3 on the streets (step m2b, part l2l3, 2026-12-12). V = measured here; see the result.")
    w("Scenery: each world pixel window A shows in the stretch's frames of MAME runs m2n and m2q once, opaque only.")
    w("dE = CIE76 against the 5-bit colour shown; 'past' = K3b's guards (hue turned, grey/chroma, lightness moved 20).")
    w("")
    w("Scenery           | A                 | B                 | C                 | D                 | E")
    for d, name in (("L2t", "L2 (A+B, HUD band in B)"), ("L2", "L2 free fit (HUD short)"), ("L2p", "L2 pixel-wise"),
                    ("L3i", "L3 (A, props sprites)"), ("L3ii", "L3 (props drawn in A)")):
        r = Fj[d]["scenery"]
        cells = [f"{r[s]['colours_shown']:2d}c {r[s]['mean_dE']:.2f}/{r[s]['p95_dE']:4.1f} {r[s]['past_guards_pct']:.3f}%" for s in "ABCDE"]
        w(f"{name:24s}| " + " | ".join(cells))
    w("  (colours shown, mean/p95 dE, share past the guards; the arcade shows A 53, B 51, C 18, D 29, E 28 colours)")
    w("")
    w("Props ($0A, $0B), each world pixel once | A | B | C | D | E")
    for k, lab in (("L3ii", "drawn into L3's A (refit)"),):
        r = Fj[k]["props"]
        w(f"{lab:40s}| " + " | ".join(f"{r[s]['mean_dE']:.2f}/{r[s]['p95_dE']:.1f} {r[s]['past_guards_pct']}%" for s in "ABCDE"))
    P2 = json.load(open(OUT / "props_l2.json"))
    r = P2["L2t"]["props"]
    w(f"{'sprites in L2t bank 0':40s}| " + " | ".join(f"{r[s]['bank0']['mean_dE']:.2f}/{r[s]['bank0']['p95_dE']:.1f} {r[s]['bank0']['past_guards_pct']}%" for s in "ABCDE"))
    w("sprites with their own entries (all 18 colours): 8 entries 3.15/7.5 0%; 10 2.23/7.5; 12 1.53/4.9; 15 1.11/3.5")
    w("")
    w("Entries for the sprites by band (top 0-~48 / play / bottom ~183-211), the HUD's colours placed first:")
    for d, rows in out["sprites_by_band"].items():
        w(f"  {d}: " + "; ".join(f"{s} {v['top_band']}/{v['play_band']}/{v['bottom_band']}" for s, v in rows.items()))
    w("")
    w("ROM (8 KiB banks): raw / ZX0 bytes")
    for d, r in R.items():
        w(f"  {d}: patterns A {r['patterns_A']} B {r['patterns_B']}; raw {r['raw_bytes']} ({r['raw_banks']} banks, "
          f"{sum(r['raw_banks_by_part'].values())} by blob) ; zx0 {r['zx0_bytes']} ({r['zx0_banks']} banks)")
    (PREV / "figures.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    print(json.dumps(out["props_vs_bottom_swaps"], indent=0)[:1500])
    return 0


if __name__ == "__main__":
    sys.exit(main())
