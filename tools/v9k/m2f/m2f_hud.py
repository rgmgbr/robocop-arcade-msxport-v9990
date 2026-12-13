#!/usr/bin/env python3
"""Step m2f, item 2: the HUD's swap lists under the final sprite banks (M2F_OUT/fit.npz), for m2e.

    M2B_RUNS=... D2S_RUNS=... M2F_RUNS=... V9K_MAP=2 ~/.venvs/msxports/bin/python -I tools/v9k/m2f/m2f_hud.py

By stretch A-F, the entries free on the top band (window lines 0-35) and the bottom band (192-211), counted both ways
(d2s_sprites.hud_table's rule: "observed", the (palette, pen) pairs drawn on the band in any tick of m2n and m2q; "by
palette", every pen of a palette with a sprite on the band). Stretch F's bank 0 is d2s's joint refit at T (arena.json;
its lines unknown here, so bank 0's entries take the band's worst lines: first use 36, last use 191).
The rule group_fit ignored: a HUD sprite cell (a 2 x 2-character block, v9hud.cover) takes all its pens from one bank (P1:
one palette bank a sprite). Each group's colours go to banks so that the fewest blocks split (a split block is one sprite
a bank at its place, map 1's rule, v9hud.assign, here over banks 0-3), the fullest block row first; inside a bank, the
entries with the most swap slack. The HUD's sprites a line on each block row (top rows 2-3, 4-5; bottom 29-30), the most
in any dump of both runs. Writes M2F_RUNS/hud.json and M2F_OUT/hud_swaps.json (by stretch and group: the entries with
their bank, entry and 5-bit colour, the swap lines, each block's bank).
"""
import itertools
import json
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import m2fcommon as M  # noqa: E402

D = M.D
V, A = D.V, D.A
import d2s_sprites as S  # noqa: E402
import l1l4_bands as LB  # noqa: E402
import v9hud as HUD  # noqa: E402
from msxhud import char_ROM  # noqa: E402

GROUPS = {"top": V.HUD_TOP_ROWS, "bot": V.HUD_BOT_ROWS}


def blocks_of(pal):
    """{group: (five [5-bit colours], num {colour number: index}, [per dump: {(block row, col): set of indices}])}."""
    rom = char_ROM(A.SET)
    out = {}
    for g, rows in GROUPS.items():
        dumps, weight = [], {}
        for run in ("m2n", "m2q"):
            for f in sorted(Path(A.CAPS[run]).glob("v9k_text_*.bin")):
                if int(f.stem[-5:]) < 40:
                    continue
                pic = HUD.hud_picture(rom, struct.unpack(">4096H", f.read_bytes()), pal, rows)
                dumps.append(pic)
                for v, n in zip(*np.unique(pic[pic >= 0], return_counts=True)):
                    weight[int(v)] = weight.get(int(v), 0) + int(n)
        five = sorted({tuple(int(x) for x in V.to5(pal[v])) for v in weight})
        num = {v: five.index(tuple(int(x) for x in V.to5(pal[v]))) for v in weight}
        per = []
        for pic in dumps:
            d = {}
            for x, y, c in HUD.cover(pic):
                s = {num[int(v)] for v in np.unique(c[c >= 0])}
                if s:
                    d[(y // 16, x // 16)] = s
            per.append(d)
        out[g] = (five, num, per, weight)
    return out


def assign(per, k, cap, slack=None):
    """Colours 0..k-1 to banks (cap {bank: free entries}): first the swaps' slack (slack(counts by bank) -> the schedule's
    least slack: its shortfall from TM2E's 2 lines comes first, as a negative slack shows a play pixel in a HUD colour),
    then the fewest sprites on the fullest block row (any dump), then the fewest split blocks; a greedy start (the
    colours by blocks met, each to the bank that costs least), then moves and swaps while one helps. Deterministic."""
    banks = sorted(cap)

    def cost(a):
        short = 0
        if slack is not None:
            n = {b: sum(1 for i in a if a[i] == b) for b in banks}
            s_ = slack(n)
            short = max(0, 2 - s_) if s_ is not None else 0
        worst, split = 0, 0
        for d in per:
            rowsum = {}
            for (r, c), s in d.items():
                bs = {a[i] for i in s if i in a}
                rowsum[r] = rowsum.get(r, 0) + max(len(bs), 1)
                split += max(len(bs) - 1, 0)
            worst = max([worst] + list(rowsum.values()))
        return short, worst, split
    use = {i: sum(1 for d in per for s in d.values() if i in s) for i in range(k)}
    result = None
    for order in (lambda i: (-use[i], i), lambda i: i, lambda i: (use[i], i)):      # three greedy starts, the best kept
        a = {}
        for i in sorted(range(k), key=order):
            opts = [b for b in banks if sum(1 for j in a if a[j] == b) < cap[b]]
            a[i] = min(opts, key=lambda b: (cost({**a, i: b}), -cap[b], b))
        best = cost(a)
        for _ in range(30):
            changed = False
            for i in range(k):
                for b in banks:
                    if b == a[i] or sum(1 for j in a if a[j] == b) >= cap[b]:
                        continue
                    t = dict(a)
                    t[i] = b
                    c = cost(t)
                    if c < best:
                        a, best, changed = t, c, True
            for i, j in itertools.combinations(range(k), 2):
                if a[i] != a[j]:
                    t = dict(a)
                    t[i], t[j] = a[j], a[i]
                    c = cost(t)
                    if c < best:
                        a, best, changed = t, c, True
            if not changed:
                break
        if result is None or best < result[1]:
            result = (a, best)
    a, best = result
    return a, best


def main():
    M.progress("m2f item 2 (HUD): start")
    fit = np.load(M.OUT / "fit.npz")
    bank_of, entry, banks5 = fit["bank_of"], fit["penmap"], fit["banks"]
    U = S.tick_use()
    b0 = np.load(D.RUNS / "bank0.npz")
    bj = json.load(open(D.RUNS / "bank0.json"))
    key = {"L5a": "a", "L5b": "b", "L5c": "c"}[bj["best"]]
    idxB, idxA = b0[f"idxB_{key}"].astype(np.int64), b0[f"idxA_{key}"].astype(np.int64)
    cams = D.window_positions()
    pres = S.bank0_presence(idxB, idxA, cams)
    weight, pal = S.hud_weights()
    hud = S.hud_table(U, pres, cams, bank_of, entry, weight, pal, idxA, log=False)
    aj = json.load(open(D.RUNS / "arena.json"))["hud_F"]["L5 L5_top_m1robo"]
    BL = blocks_of(pal)
    rows = U["rows"]
    # (item 3) the police car (stretch A, sprites in bank 3, shown down to window line 187) shows its bank-3 entries
    # while the bottom group's swaps write (lines 183-195): on A those entries leave the bottom group's lists
    carf = M.OUT / "car.npz"
    car3 = sorted({int(v) for v in np.unique(np.load(carf)["cells"]) if v}) if carf.exists() else []
    res, data = {}, {"rule": "a HUD block's pens from one bank; one entry a line in the true blank (TM2D/TM2E)",
                     "banks_5bit": {b: banks5[b].tolist() for b in (1, 2, 3)}, "stretches": {}}
    for si, sn in enumerate("ABCDEF"):
        sel = rows[:, 2] == si
        fl, ll = U["first"][sel].min(0), U["last"][sel].max(0)
        topm, botm = U["top"][sel].any(0), U["bot"][sel].any(0)
        first_s, last_s = {}, {}
        for p in range(16):
            if bank_of[p] < 0:
                continue
            for q in range(1, 16):
                k_ = (int(bank_of[p]), int(entry[p, q]))
                if fl[p, q] < 999:
                    first_s[k_] = min(first_s.get(k_, A.WIN_H), int(fl[p, q]))
                if ll[p, q] >= 0:
                    last_s[k_] = max(last_s.get(k_, -1), int(ll[p, q]))
        if sn != "F":
            cs = [c for c, sts in cams.items() if si in sts]
            pr = np.array([pres[c] for c in cs])
            b0t, b0b = hud[sn]["bank0_free_top"], hud[sn]["bank0_free_bot"]
            f0 = {x: int(D.TOP + np.argmax(pr[:, D.TOP:, x].any(0))) if pr[:, D.TOP:, x].any() else A.WIN_H for x in b0t}
            l0 = {x: int(np.where(pr[:, :D.BOT, x].any(0))[0].max()) if pr[:, :D.BOT, x].any() else -1 for x in b0b}
        else:
            b0t, b0b = [int(x) for x in aj["layers_free_top"]["0"]], [int(x) for x in aj["layers_free_bot"]["0"]]
            f0, l0 = {x: D.TOP for x in b0t}, {x: D.BOT - 1 for x in b0b}
        res[sn], data["stretches"][sn] = {}, {}
        for mode in ("observed", "by_palette"):
            ut = S.used_entries(topm, bank_of, entry, mode == "by_palette")
            ub = S.used_entries(botm, bank_of, entry, mode == "by_palette")
            free = {"top": {0: b0t, **{b: [x for x in range(1, 16) if (b, x) not in ut] for b in (1, 2, 3)}},
                    "bot": {0: b0b, **{b: [x for x in range(1, 16) if (b, x) not in ub and
                                           not (sn == "A" and b == 3 and x in car3)] for b in (1, 2, 3)}}}
            line = {"top": {**{(0, x): f0[x] for x in b0t}, **{(b, x): first_s.get((b, x), A.WIN_H) for b in (1, 2, 3)
                                                                for x in free["top"][b]}},
                    "bot": {**{(0, x): l0[x] for x in b0b}, **{(b, x): last_s.get((b, x), -1) for b in (1, 2, 3)
                                                                for x in free["bot"][b]}}}
            e = {}
            for g in ("top", "bot"):
                five, num, per, _ = BL[g]
                k = len(five)
                cap = {b: len(v) for b, v in free[g].items() if v}
                srt = {b: sorted(v, key=(lambda x, b=b: -line[g][(b, x)]) if g == "top" else (lambda x, b=b: line[g][(b, x)]))
                       for b, v in free[g].items()}

                def slack(n, g=g, srt=srt):
                    ch = [(b, x) for b in n for x in srt[b][:n[b]]]
                    if g == "top":
                        return LB.schedule_top({f"{b}:{x}": line[g][(b, x)] for b, x in ch})[1]
                    return LB.schedule_bot({f"{b}:{x}": line[g][(b, x)] + 1 for b, x in ch})[1]
                a, (_, worst, split) = assign(per, k, cap, slack) if k <= sum(cap.values()) else ({}, (None, None, None))
                chosen, ent = [], {}
                for b in sorted(cap):
                    mine = [i for i in range(k) if a.get(i) == b]
                    order = sorted(free[g][b], key=(lambda x: -line[g][(b, x)]) if g == "top" else (lambda x: line[g][(b, x)]))
                    for i, x in zip(mine, order):
                        ent[i] = (b, x)
                        chosen.append((b, x))
                if g == "top":
                    sch, smin = LB.schedule_top({f"{b}:{x}": line[g][(b, x)] for b, x in chosen})
                else:
                    sch, smin = LB.schedule_bot({f"{b}:{x}": line[g][(b, x)] + 1 for b, x in chosen})
                rows_n = {}
                for d in per:
                    for (r, c), s in d.items():
                        rows_n.setdefault(r, set())
                cells = {}
                for d in per:
                    for (r, c), s in d.items():
                        cells.setdefault(f"{r},{c}", set()).update(a[i] for i in s if i in a)
                spl = {}
                for d in per:
                    rs = {}
                    for (r, c), s in d.items():
                        rs[r] = rs.get(r, 0) + max(len({a[i] for i in s if i in a}), 1)
                    for r, n in rs.items():
                        spl[r] = max(spl.get(r, 0), n)
                e[g] = {"colours": k, "free": sum(cap.values()), "free_by_bank": {b: len(v) for b, v in free[g].items()},
                        "exact": k <= sum(cap.values()), "sprites_a_line_by_block_row": spl,
                        "split_block_dumps": split, "min_slack_lines": smin,
                        "blocks_in_two_banks": sorted(c for c, bs in cells.items() if len(bs) > 1)}
                if mode == "observed":
                    data["stretches"][sn][g] = {
                        "entries": [{"bank": int(ent[i][0]), "entry": int(ent[i][1]), "colour5": list(five[i])}
                                    for i in range(k) if i in ent],
                        "swap_lines": [[s_[0], int(s_[1]), int(s_[2])] for s_ in sch],
                        "block_bank": {c: sorted(int(b) for b in bs) for c, bs in sorted(cells.items())}}
            res[sn][mode] = e
        o = res[sn]["observed"]
        M.progress(f"m2f item 2: {sn}: top {o['top']['colours']} colours in {o['top']['free']} free, a line "
                   f"{o['top']['sprites_a_line_by_block_row']}, slack {o['top']['min_slack_lines']}; bottom "
                   f"{o['bot']['colours']} in {o['bot']['free']}, a line {o['bot']['sprites_a_line_by_block_row']}, "
                   f"slack {o['bot']['min_slack_lines']}; by palette top free {res[sn]['by_palette']['top']['free']} "
                   f"bottom {res[sn]['by_palette']['bot']['free']}")
    res["car_entries_kept_off_A_bottom"] = car3
    M.dump(res, M.RUNS / "hud.json")
    M.dump(data, M.OUT / "hud_swaps.json")
    M.progress("m2f item 2: done")


if __name__ == "__main__":
    main()
