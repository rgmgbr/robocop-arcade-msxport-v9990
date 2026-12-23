#!/usr/bin/env python3
"""mkv9r8.py (step oc3): the arcade's round 8, OMNI's own building (the code's map 6), as the V9990's data: build/v9k/r8
(make -f Makefile -f tools/v9k/r8pic.mk v9r8). Every file's bytes: build/archive/oc3/format.md, which says what differs from round 7's.

    mkv9r8.py              (~/.venvs/msxports python; $OC3_OUT: another folder; $OC3_SEEDS, $OC3_KICKS: the colour fit's starts and kicks)

The pieces: oc3_bank0.py (palette bank 0), oc3_layers.py (the scenery's patterns, tiles and rows; the beams' and spikes' names; the store's
place beside the robots' patterns), oc3_robots.py (both big robots from one set of patterns), oc3_sprites.py (the records, round 7's where the
arcade's are), oc3_hud.py (the HUD's lines). This file puts the cells, the keys, the tables and the head together in round 7's forms
(tools/v9k/om3/mkv9r7.py)."""
import collections
import json
import os
import shutil
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import oc3com as C  # noqa: E402
import oc3_bank0 as B0  # noqa: E402
import oc3_hud as HD  # noqa: E402
import oc3_layers as LY  # noqa: E402
import oc3_robots as RB  # noqa: E402
import oc3_sprites as S  # noqa: E402
import oc3_state as ST  # noqa: E402
sys.path.insert(0, str(C.ROOT / "tools/v9k/m2d"))
import mkv9map2 as M2  # noqa: E402
import mkv9r7 as M7  # noqa: E402

V, J, BANK = C.V, C.J, C.BANK
NEW = C.G8.with_name(C.G8.name + ".new")        # everything is written here; the folder takes its name once it is whole
MT_AT, ROOM, RAW, HEAD_MOST = M7.MT_AT, M7.ROOM, M7.RAW, M7.HEAD_MOST
# the store: places and rows as round 4's (STKEY's index / 16: A's rows 28 on and 112-126, then B's 18-119). A's first group ends with row 38: from
# row 39 on stand the robots' patterns, places 176-1087 are empty; so are B's first 128 (its rows 18-25 are the shutters')
KA, KA2, KB2, KB1, KEND = 0, 1088, 1328, 1456, 2960
KA_END = 16 * LY.ST_ROWS
PAGES = (1, 2, 3, 7)                             # the pages of rounds 4 and 7 whose cells round 8 takes; the few of the others are its own again
FLASH = (0x0F, 0x11, 0x1C, 0x1D, 0x1F, 0x2B)     # what flashes in this round (the big robots have their own way)
GIVES_WAY = {0x11: 0.25}                         # a thing's vote for an entry's green counts less than a character's (they share bank 1)
# ENTAB's numbers that round 8 never asks for: records stand there (round 7's holes; its cars, squadron, tanks, flames, spikes, boxes, covering cells)
HOLES = ((738, 900), (1066, 1070), (1550, 1934), (1934, 2276), (2708, 2780), (2924, 2938), (2970, 3077), (3278, 3358), (3373, 3473), (3496, 3509),
         (3521, 3563))
SC_B1 = M7.SC_B1                                 # a scene's record: its first byte of bank 1's four entries
CUT_CY, = B0.CUTS                                # the scenes: from this camera y on down the sniper's colours and the glass bricks' teal, over it the dome robots';
TOP_CY = B0.TOP                                  # over this one, the top floor, the yellow of its stripes in the place of the keypads' green


def flash_maps(bk):
    """The hit flash by remap (mkv9r7.flash_maps with this round's objects and scenes, by the cells in the window alone: the sniper stays in the
    arcade's list, far down, while he climbs): the four banks' maps, bank 1's from the first lift on, and what part of each type's pixels gets another
    green than the arcade's."""
    cells, n = J.cells(), len(J.cells())
    use = [collections.defaultdict(lambda: np.zeros((len(bk.bank_of), 16))) for _ in (0, 1)]
    for name in C.runs():
        run = J.Run(name)
        for t in sorted(run.ticks)[::3]:
            if t not in run.own or t not in run.trace:
                continue
            tr, late = run.trace[t], int(run.ticks[t][1] < CUT_CY)
            for code, pal, fx, fy, x, y, i, ow in J.spr_cells(run.ticks[t][2], run.own[t][1]):
                if not (-16 < x < 256 and -16 < y - J.WIN0 < J.WINH):              # (raster places)
                    continue
                q = tr["objs"].get(int(ow[1:])) if ow and ow[0] == "o" else None
                typ = q["type"] if q else "RoboCop" if ow == "r" else None
                if pal != 15 and (typ in FLASH or typ == "RoboCop"):
                    use[late][typ][S.pal_row(code % n, pal, q["type"] if q else None)] += np.bincount(cells[code % n].ravel(), minlength=16)
    g15, light = bk.rows[15], {7: 18, 12: 24, 8: 28}
    votes = np.zeros((2, 4, 16, 16))
    for late in (0, 1):
        for t, u in use[late].items():
            u[:, 0] = 0
            for p in range(len(bk.bank_of)):
                for pen in range(1, 16):
                    if u[p, pen] and bk.bank_of[p] >= 0:
                        votes[late, bk.bank_of[p], bk.rows[p][pen], g15[pen]] += GIVES_WAY.get(t, 1) * u[p, pen] / u.sum()
    every, banks = votes.sum(0), S.banks_of(bk, 0)
    every = np.concatenate([every, votes[1, 1:2]])                       # (a fifth row: bank 1's from the first lift on)
    every[1] = votes[0, 1]
    gm = np.zeros((5, 16), np.int64)
    for b in range(5):
        for e in range(1, 16):
            v = every[b, e] if every[b, e].any() else votes[:, 1 if b == 4 else b, e].sum(0)
            col = bk.last1 if b == 4 else banks[b]
            gm[b, e] = int(v.argmax()) if v.any() else min(light, key=lambda g: abs(light[g] - int(col[e].max())))      # (nobody showed it)
    rep = {}
    for t in {t for u in use for t in u}:
        bad = sum(use[late][t][p, pen] for late in (0, 1) if t in use[late] for p in range(len(bk.bank_of)) for pen in range(1, 16)
                  if use[late][t][p, pen] and gm[4 if late and bk.bank_of[p] == 1 else bk.bank_of[p], bk.rows[p][pen]] != g15[pen])
        rep[t if isinstance(t, str) else f"{t:02X}"] = round(100 * float(bad / sum(use[k][t].sum() for k in (0, 1) if t in use[k])), 1)
    return gm[:4], gm[4], dict(sorted(rep.items()))


def swap_in():
    """The new folder in the old one's place: whoever reads it finds a whole set."""
    old = C.G8.with_name(C.G8.name + ".old")
    shutil.rmtree(old, ignore_errors=True)
    if C.G8.exists():
        C.G8.rename(old)
    NEW.rename(C.G8)
    shutil.rmtree(old, ignore_errors=True)


def scenes_inc(bank0s, b1s):
    """v9k_scenes.inc: round 5's form; bank 0 by scene, bank 1's four entries by scene as round 7's. The key is the camera's y alone, in v9k8.inc."""
    diff = [[e for e in range(1, 16) if tuple(a[e]) != tuple(b[e])] for a, b in zip(bank0s, bank0s[1:])]
    assert len(bank0s) == len(b1s) == len(B0.SCENES) + 1
    out = ["; build/v9k/r8/v9k_scenes.inc: generated by tools/v9k/oc3/mkv9r8.py: round 8's three scenes, 80 bytes each, by the camera's y alone: scene 0 from",
           f"; N8_SCNCY ({CUT_CY}) on down, the ground floor; scene 2 over N8_SCNCY2 ({TOP_CY}), the top floor; scene 1 between them. The key's place (dw x, db y) is not read: 256, 255.",
           f"; Bank 0's entry {', '.join(map(str, diff[0]))} changes with scene 1 (the ground floor's glass bricks; the red of the upper floors' signs), entry {', '.join(map(str, diff[1]))} with scene 2 (the",
           "; keypads' green lights; the yellow of the top floor's stripes): nothing on the screen wears it at the cut. Bytes 3-8: the scene's own entries 14 and 15 again (N8_SC_MIDAT is the blank's place of theirs: nothing changes).",
           "; Bytes 9-20 (N8_SC_B1): bank 1's entries " + ", ".join(map(str, S.FREE1)) + " in this scene, R, G, B each (the sniper's; the dome robots'), for the places in",
           "; n8_sc_b1at. No sniper shows in scenes 1 and 2, no dome robot in scene 0. Bytes 21-34 are never read: 0"]
    for ln in (C.G4 / "v9k_scenes.inc").read_text().splitlines():
        if ": equ " in ln:
            out.append(f"V9_NSCN: equ {len(bank0s)}" if ln.startswith("V9_NSCN:") else ln)
    out.append("scn_tab:")
    for bank0, b1 in zip(bank0s, b1s):
        two, four = [int(v) for c in bank0[14:16] for v in c], [int(v) for e in S.FREE1 for v in b1[e]]
        rgb = [int(v) for c in bank0[1:] for v in c]
        out += [f"        dw {C.CX0}", "        db 255", "        db " + ",".join(map(str, two + four[:10])), "        db " + ",".join(map(str, four[10:] + [0] * 14)),
                "        db " + ",".join(map(str, rgb[:24])), "        db " + ",".join(map(str, rgb[24:]))]
    return "\n".join(out) + "\n"


def main():
    shutil.rmtree(NEW, ignore_errors=True)
    NEW.mkdir(parents=True)
    view = B0.View()
    if "OC3_SEEDS" in os.environ:                                      # bank 0's colours searched again (slow), in START's place
        fit = B0.fit(range(int(os.environ["OC3_SEEDS"])), view, int(os.environ.get("OC3_KICKS", "60")), None)
    else:
        fit = B0.fit(view=view)
    bank0 = fit["banks"][0]                                             # (the ground floor's: the head's own; the scenes have both)
    bk = S.place(S.build(fit))
    L = LY.build(fit, bk)
    ST.prepare(bk)
    fb = S.banks_of(bk, 0)                                              # 1 to 3: round 4's
    b1s = [fb[1], bk.last1, bk.last1]
    duo = L["robots"]["col"]                                            # the robots' colours: bank 3 while they are there
    play = HD.Play(bk, fit, L)
    # --- the cells: rounds 1's and 2's and PAGES' own where equal in any flip, else round 8's own
    page = lambda i: (i - C.OWN4) // C.PAGE_CELLS                                                                    # noqa: E731
    byp, own, own_at = C.C4.by_pixels({k: v for k, v in bk.store.items() if k < C.OWN4 or page(k) in PAGES}), [], {}

    def key_of(px):
        h = byp.get(px.tobytes()) or own_at.get(px.tobytes())
        if h is None:
            own.append(C.pack(px))
            for q in range(4):
                own_at.setdefault(C.flip(px, q).tobytes(), (C.OWN8 + len(own) - 1, q))
            h = (C.OWN8 + len(own) - 1, 0)
        return 4 * h[0] + h[1]
    rec_keys = [[key_of(p[0]) for p in r] for r in bk.recs]
    # --- the keys' order: how often a copy of one is needed (its record begins to show), the busiest in A, whose copies stay in one half
    need, first = collections.Counter(), {}
    for r, ks in enumerate(rec_keys):
        for k in set(ks):
            need[k] += play.new[r]
            first.setdefault(k, len(first))
    order = sorted(need, key=lambda k: (-need[k], first[k]))
    places = [*range(KA, KA_END), *range(KA2, KB2), *range(KB1, KEND)]
    nA = KA_END - KA + KB2 - KA2
    assert len(order) <= len(places), ("the store", len(order), len(places))
    stk = [0xFFFF] * KEND
    for at, k in zip(places, order):
        stk[at] = k
    while stk[-1] == 0xFFFF:
        stk.pop()
    place = {k: i for i, k in enumerate(stk) if k != 0xFFFF}
    in_a = sum(need[k] for k in order[:nA]) / max(1, sum(need.values()))
    recs = M7.own_words(rec_keys, place, bk)
    ent = [0xFFFF if v is None else v for v in bk.ent]
    assert len(ent) <= BANK // 2 and len(recs) <= 2730
    ety = bytearray(4 * 64)
    for t, (at, nf, fl) in bk.ety.items():
        struct.pack_into("<HBB", ety, 4 * t, at, nf, fl)
    # --- the palette, the swaps' runs, the scenes: round 4's head is the base
    m4 = bk.m4
    E4, h4 = m4.E, m4.h
    head = bytearray(h4[:E4["V9_ROBO"]])
    head[E4["V9_PAL"]:E4["V9_PAL"] + 192] = bytes(int(v) for b in (bank0, fb[1], fb[2], fb[3]) for c in b for v in c)
    E1, h1 = C.equates(C.G1 / "v9k.inc"), (C.G1 / "v9h.bin").read_bytes()
    low1 = M2.runs_of(h1, E1["V9_SW_LOW"], E1["V9_SW_CAR"])
    lows = HD.low(play, NEW, low1, fb, duo["bank"])
    blank = M2.runs_of(h4, E4["V9_SW_BLANK"], E4["V9_SW_MID"])
    blues = [c for b, e, c in blank if (b, e) == (0, 14)][0]             # the top group's part 1 in rounds 4 to 7: the weapon's icon's two blues
    assert len(blues) == 2
    top1 = fb[1].copy()                                                 # bank 1 as the blank writes it: the two blues in it
    for (pen, e), c in zip(HD.BLUES.items(), blues):
        top1[e] = c
    at, b1at, b3at, mid_at = 1, {}, [], None                            # (offsets from the blank's first byte, SWRAM's)
    for b, e, c in blank:
        if b in (0, 1):
            c[:] = [list(map(int, (bank0 if b == 0 else top1)[e + i])) for i in range(len(c))]
        if b == 1:
            b1at.update({q: at + 2 + 3 * (q - e) for q in S.FREE1 if e <= q < e + len(c)})
        if (b, e) == (0, 14):
            mid_at = at + 2
        if b == 3:
            b3at.append((e, len(c), at + 2))
        at += 2 + 3 * len(c)
    d = M2.run_bytes(blank)
    n_blank = E4["V9_SW_MID"] - E4["V9_SW_BLANK"]
    assert len(d) == n_blank and set(b1at) == set(S.FREE1) and sorted(q for e, n, _ in b3at for q in range(e, e + n)) == list(range(1, 16))
    head[E4["V9_SW_BLANK"]:E4["V9_SW_MID"]] = d
    n = E4["V9_SW_LOW"] - E4["V9_SW_MID"]
    mid, mid_cost, tur_line, rob_line = HD.mid(play, fb, fb[1], n)               # (as the ground floor has them; the scenes write bank 1's two)
    d = M2.run_bytes(mid)
    assert len(d) <= n and mid_cost == 0, ("MID", len(d), n, mid_cost)
    head[E4["V9_SW_MID"]:E4["V9_SW_LOW"]] = d + bytes(n - len(d))
    at = n_blank + 1
    for b, e, c in mid:
        if b == 1:
            assert len(c) == 1 and e in S.FREE1
            b1at[e] = at + 2                                            # (the top group has this entry in the blank: its own colour comes with MID)
        at += 2 + 3 * len(c)
    assert max(b1at.values()) < 256
    M3 = HD.M3
    d = M3.run_bytes(lows["F"]["runs"])
    head[E4["V9_SW_LOW"]:E4["V9_SW_LOW"] + M3.LOW_MAX] = d + bytes(M3.LOW_MAX - len(d))
    still = M2.run_bytes([(1, 1, [[int(v) for v in fb[1][1]]])])             # (no car, no light: runs that change nothing)
    n = E4["V9_ROBO"] - E4["V9_SW_CAR"]
    q = bytearray(n)
    q[:len(still)] = still
    q[E4["V9_SW_LT"] - E4["V9_SW_CAR"]:E4["V9_SW_LT"] - E4["V9_SW_CAR"] + len(still)] = still
    assert len(q) == n and E4["V9_SW_LT"] - E4["V9_SW_CAR"] >= len(still)
    head[E4["V9_SW_CAR"]:E4["V9_ROBO"]] = q
    (NEW / "v9k_scenes.inc").write_text(scenes_inc(fit["banks"], b1s))
    rm1 = [0] + [i + 1 for i in M2.near(fb[1][1:], bank0[1:])]
    # --- the head
    lab = {}
    num = lambda v: 0xFFFF if v is None else v                                                          # noqa: E731
    for name, raw in (("ROBO", b"".join(struct.pack("<H", num(v)) for v in bk.named["ROBO"])), ("BODY", b"".join(struct.pack("<H", num(v)) for v in bk.named["BODY"])),
                      ("ETYPE", bytes(ety))):
        lab[name] = len(head)
        assert len(head) == E4[f"V9_{name}"], name
        head += raw
    banks = [bytearray(head), bytearray(b"".join(struct.pack("<H", v) for v in ent)), bytearray(3 * len(recs)), bytearray(b"".join(struct.pack("<H", v) for v in stk))]
    limits = [MT_AT, BANK, BANK, BANK]
    index, holes = [], [[2 * a, 2 * b] for a, b in HOLES]
    assert all(v == 0xFFFF for a, b in HOLES for v in ent[a:b]), ("a number of round 8's in a hole", [(a, b) for a, b in HOLES if any(v != 0xFFFF for v in ent[a:b])])
    for rb in recs:
        hole = next((h for h in holes if h[0] + len(rb) <= h[1]), None)  # first the numbers of ENTAB that nobody asks for
        if hole:
            index.append((1, 0x8000 + hole[0]))
            banks[1][hole[0]:hole[0] + len(rb)] = rb
            hole[0] += len(rb)
            continue
        for b in range(len(banks) + 1):
            if b == len(banks):
                banks.append(bytearray())
                limits.append(BANK)
            if len(banks[b]) + len(rb) <= limits[b]:
                index.append((b, 0x8000 + len(banks[b])))
                banks[b] += rb
                break
    banks[2][:3 * len(recs)] = b"".join(struct.pack("<BH", b, a) for b, a in index)
    v9h = b"".join(bytes(b) + bytes(BANK - len(b)) for b in banks[:-1]) + bytes(banks[-1])
    assert len(v9h) <= HEAD_MOST, ("the head", len(v9h))
    (NEW / "v9h.bin").write_bytes(v9h)
    # --- the cells' pages: rounds 4's and 7's streams as they are, then round 8's own
    js = {"cells": {}, "patterns": {}, "zx0": {}}
    (NEW / "cells8.bin").write_bytes(b"".join(own))
    pages = []
    for p in range(-(-len(own) // C.PAGE_CELLS)):
        raw = b"".join(own[C.PAGE_CELLS * p:C.PAGE_CELLS * (p + 1)])
        z = C.zx(raw)
        (NEW / f"cells8_{p}.zx0").write_bytes(z)
        pages.append({"file": f"cells8_{p}.zx0", "first": C.OWN8 + C.PAGE_CELLS * p, "cells": len(raw) // 128, "raw": len(raw), "packed": len(z)})
    others = collections.Counter(page(k >> 2) for k in {4 * (k >> 2) for k in place} if C.OWN4 <= k >> 2 < C.OWN8)
    js["cells"] = {"own": len(own), "first_id": C.OWN8, "page_cells": C.PAGE_CELLS, "pages": pages, "other_pages": {str(p): n for p, n in sorted(others.items())},
                   "of_rounds_1_and_2": len({k >> 2 for k in place if k >> 2 < C.OWN4}), "ids": len({k >> 2 for k in place})}
    # --- the layers' patterns, in streams of whole half rows (32 patterns, 1 KB)
    rp = L["robots"]["pats"] + [np.zeros((8, 8), np.uint8)] * (LY.BLOCK - len(L["robots"]["pats"]))
    for name, pats, cut in (("scen8", L["patB"], 512), ("walk8", L["patW"], 512), ("rob8", rp, LY.ROB_CUT)):
        ss, whole = [], b""
        for i, k in enumerate(range(0, len(pats), cut)):
            raw = C.vram_rows(pats[k:k + cut])
            z = C.zx(raw)
            assert len(raw) <= RAW and len(z) <= ROOM, (name, i, len(raw), len(z))
            (NEW / f"{name}_{i}.zx0").write_bytes(z)
            ss.append({"file": f"{name}_{i}.zx0", "raw": len(raw), "packed": len(z), "pattern": k, "patterns": min(cut, len(pats) - k)})
            whole += raw
        (NEW / f"{name}.bin").write_bytes(whole)
        js["patterns"][name] = {"patterns": len(L["robots"]["pats"]) if name == "rob8" else len(pats), "raw": len(whole), "streams": ss}
    files = {"scen8map": L["mB"].astype(np.uint8).tobytes(), "scen8tile": b"".join(struct.pack("<4H", *q) for q in sorted(L["tB"], key=L["tB"].get)),
             "rob8n": b"".join(n.astype("<u2").tobytes() for _, n in sorted(L["robots"]["names"].items()))}
    assert len(files["rob8n"]) <= RAW
    for nm, raw in files.items():
        z = C.zx(raw)
        (NEW / f"{nm}.bin").write_bytes(raw)
        (NEW / f"{nm}.zx0").write_bytes(z)
        js["zx0"][nm] = {"raw": len(raw), "packed": len(z)}
    maps, at_m = bytearray(64), {}                                        # one bank with the scenery's rows and tiles: 64 bytes 0 first
    for nm in ("scen8map", "scen8tile"):
        at_m[nm] = len(maps)
        maps += files[nm]
    assert len(maps) <= BANK, len(maps)
    (NEW / "maps8.bin").write_bytes(bytes(maps))
    # --- the includes
    HD.icon_inc(NEW)
    gm, gm_late, gm_rep = flash_maps(bk)
    tm = M7.top_map(bk, bk.last1, fb[2])
    lab.update(NREC=len(recs), NKEY=len(stk), NSTORE=KEND, NCELL=C.OWN8 + len(own), MAP=6, HPB1=1, HPB2=lows["F"]["banks"][0], HPB3=lows["F"]["banks"][1],
               FA_N=js["patterns"]["walk8"]["raw"], BA_N=js["patterns"]["scen8"]["raw"], FC_C0=C.WX0 // 8, FC_N=C.COLS, BC_C0=C.WX0 // 8, BC_N=C.COLS, BC_I0=C.COLS,
               SCROLL_Y=(C.CY1 + J.WIN0) & 511, SCROLL_YB=(C.CY1 + J.WIN0) & 511, KA1=KA, KA2=KA2, KB2=KB2, KB1=KB1, KA1_N=min(len(order), KA_END), KA2_N=min(max(0, len(order) - KA_END), KB2 - KA2),
               KB2_N=0, KB1_N=max(0, len(order) - nA))
    lab.update({f"RM1_{i}": v for i, v in enumerate(rm1)})
    ov = {f"V9_{k}": v for k, v in lab.items()}
    inc = ["; build/v9k/r8/v9k.inc: generated by tools/v9k/oc3/mkv9r8.py: round 8's equates, round 4's with round 8's values"]
    for ln in (C.G4 / "v9k.inc").read_text().splitlines():
        m = M2.re.match(r"^(\w+):\s*equ\b", ln)
        if m and m.group(1) not in ov:
            inc.append(ln)
    inc += [f"{k}: equ {v}" for k, v in ov.items()]
    (NEW / "v9k.inc").write_text("\n".join(inc) + "\n")
    write_objects(bk, L, gm, gm_late, gm_rep, tm, at_m, b1at, b3at, mid_at, (tur_line, rob_line), duo, fb[3])
    js.update(keys={"all": len(order), "places": len(places), "A": min(len(order), nA), "B": max(0, len(order) - nA), "copies_in_A_pct": round(100 * in_a, 1), "unseen": sum(1 for k in order if not need[k])},
              records=len(recs), entab=len(ent), head=len(v9h), head_banks=-(-len(v9h) // BANK), bank_fill=[len(b) for b in banks],
              types={f"{t:02X}": {"entab": a, "frames": nf, "sets": bk.sets[t]["npv"], "flags": fl} for t, (a, nf, fl) in bk.ety.items()},
              tiles={"scenery": len(L["tB"])}, flash_wrong_pct=gm_rep, mid=[[b, e, len(c)] for b, e, c in mid], mid_cost=mid_cost, turret_from_line=tur_line,
              low={s: {"banks": r["banks"], "writes": [[b, e] for b, e, _ in r["writes"]], "pixels_x_ticks": r["cost"], "least_slack": r["least_slack"]} for s, r in lows.items()},
              robots={"patterns": len(L["robots"]["pats"]), "pictures": len(L["robots"]["names"]), "loss": duo["loss"], "worst": duo["worst"]},
              maps={"bytes": len(maps), "at": at_m}, holes=[list(h) for h in HOLES], scenes={"cut_camera_y": CUT_CY, "cuts": list(B0.SCENES), "loss": fit["report"]},
              named={k: [at, len(bk.named[k])] for k, at in sorted(bk.at_of.items(), key=lambda q: q[1])})
    packed = {"head": len(v9h), "maps": len(maps), "cells": sum(p["packed"] for p in pages), "patterns": sum(s["packed"] for p in js["patterns"].values() for s in p["streams"]),
              "the robots' names": js["zx0"]["rob8n"]["packed"]}
    js["packed"] = dict(packed, streams=sum(v for k, v in packed.items() if k not in ("head", "maps")))
    (NEW / "v9r8.json").write_text(json.dumps(js, indent=1, default=float) + "\n")
    np.savez_compressed(NEW / "fit8.npz", banks=fit["banks"], scen=fit["B"], penmap=bk.rows, bank_of=bk.bank_of, last1=bk.last1, gmap=np.concatenate([gm, gm_late[None]]),
                        duo_pens=duo["pens"], duo_bank=duo["bank"], duo_green=duo["green"], cage=np.array(sorted(fit["pens"]["cage"].items())),
                        solids=np.array([[i, ox, oy, *to] for (i, ox, oy), to in bk.solids.items()]))
    swap_in()
    print(f"mkv9r8: {len(recs)} records, ENTAB {len(ent)}, {len(own)} own cells in {len(pages)} pages, of rounds 4 and 7 {js['cells']['other_pages']}, {len(order)} keys of {len(places)} places "
          f"({100 * in_a:.0f} % of the copies from A), head {len(v9h)} B; the scenery {len(L['patB'])} patterns, {len(L['tB'])} tiles, the walk's layer A {len(L['patW'])}, "
          f"the robots {len(L['robots']['pats'])}; maps {len(maps)} B; packed {js['packed']}; LOW's slack {({s: (r['least_slack'], r['cost']) for s, r in lows.items()})}; "
          f"the flash's pixels in another green {gm_rep}")


WHAT = {k: v for k, v in M7.WHAT.items() if k not in ("TANK1", "TANK2", "FLAME", "SPIKE", "BOX", "COVER", "CAR")}
WHAT.update(FB="the fireball: the sniper's (shot 3) and $2A's cannon (shot 8, directions 0 and 8): + 6 x direction + age",
            SHELL="the turrets' and ED-209's shell (shot 5): + direction (0-15), from the shot's x, y",
            LOB="$2A's lob (shot 7): two pictures that change at every tick; + 2 when it flies left (direction 11)",
            TURRET="the turret $1F: + frame - 1 (1-7), from the object's x, y, while its piece stands on the lines N8_TUR_Y0 to N8_TUR_Y1",
            TURTOP="the same on the HUD's lines, above and under those: + frame - 1, in bank 1",
            ROBTOP="the dome robot whose place stands above line N8_ROB_Y0 of the window: + its frame, without the entries of the weapon's icon",
            BAR="the bar $11: + frame - 1 (1-6, a seventh in the table: its length), from the object's x, y",
            SOLF="the solids by type while layer A holds the robots (N8_FIGHT_CY's rule), in SOL's place: 6F's small can (2) and crate (11) without bank 3, the rest SOL's own",
            CAGE="a lift's cage, whole, from the lift's x, y (its corner stands at x - 15, y - 79)",
            EDFL="the flash at ED-209's gun, from its shell's first place: + 2 x (gun + 3 x facing) + picture (0 in the shell's first tick, none in its second, 1 in its third)")


def write_objects(bk, L, gm, gm_late, gm_rep, tm, at_m, b1at, b3at, mid_at, lines, duo, walk3):
    """v9k8.inc: the objects drawn by code, with their ENTAB numbers and places; the layers', the robots' and the HUD's equates."""
    tur_line, rob_line = lines                                              # (where a turret and a dome robot may be themselves)
    eq = lambda k, v, w="": f"{k}:".ljust(16) + f"equ {v}".ljust(12) + (f"; {w}" if w else "")                       # noqa: E731
    db = lambda k, vs: f"{k}:".ljust(16) + "db " + ",".join(str(int(v)) for v in vs)                                  # noqa: E731
    o = ["; build/v9k/r8/v9k8.inc: generated by tools/v9k/oc3/mkv9r8.py: round 8's objects drawn by code, in round 7's v9k7.inc's way.",
         "; Every number that round 7 has too is round 7's own (N8_SOL = N7_SOL ...), the bar's round 5's: one code draws them all"]
    for k, at in sorted(bk.at_of.items(), key=lambda q: q[1]):
        if k in WHAT:
            o.append(eq(f"N8_{k}", at, f"{len(bk.named[k])}: {WHAT[k]}"))
    o += [eq("N8_EXPL", bk.ety[0x0E][0], "the explosion $0E's records (frame f, kind 0, facing 0: + (f - 1) x 6); the bomb's burst is the mirrored one: + 1"),
          eq("N8_TUR_Y0", HD.TUR[0], f"a turret's piece whose first line on the window is under this one, or whose last is over the next, is N8_TURTOP's"),
          eq("N8_TUR_Y1", HD.TUR[1], f"(MID has all of its entries back from line {tur_line - HD.LATE} on; POWER's bar takes some from {HD.H5.BAR_LINE} on)"),
          eq("N8_ROB_Y0", rob_line + HD.ROB_H, f"a dome robot's place (its y on the window) under this one: its picture begins above line {rob_line}, and MID"
             f" has the icon's entry back from line {rob_line - HD.LATE} on: N8_ROBTOP's")]
    o += ["; --- maps8.bin, one bank: 64 bytes 0, then the scenery (layer B) by rows of 16 x 16 tiles: 64 rows of 32 tiles, 1 B each, then the tiles, 8 B each:",
          "; the names top left, top right, bottom left, bottom right (2 B each). World row r (y = 256 + 8 r, 0-127) stands in name row (r + N8_SROW0) and 63,",
          "; its 64 names (world x 256-767) in columns 0-63",
          eq("N8M_SMAP", at_m["scen8map"]), eq("N8M_STILE", at_m["scen8tile"]), eq("N8_STILES", len(L["tB"])), eq("N8_SPATS", len(L["patB"]), "the scenery's patterns, from 0 of layer B's half on"),
          eq("N8_SROWS", C.ROWS), eq("N8_SROW0", C.WY0 // 8 & 63),
          f"; the x scroll of both layers: the camera's x - {C.WX0}; the y scroll of layer B, and of layer A in the walk: the camera's y + {J.WIN0}; of layer A with the",
          "; robots: one less (N8_RSCRY)"]
    o += ["; --- layer A in the walk (palette bank 1): the beams $18 and the spikes $17 as names, columns of 2 names, one byte each (the patterns 0-63 of layer A's",
          "; half: 0 the empty one). The box's top left: the object's place + dx, dy; all of them stand on the grid of names. n8_beam, n8_spike: frame f's names,",
          "; row by row, at + 2 x rows x f; frame 0 is empty: it wipes"]
    for typ, (name, w, h, dx, dy) in LY.GRID.items():
        nm = {"laser": "BEAM", "spike": "SPIKE"}[name]
        o += [eq(f"N8_{nm}H", h, "rows"), eq(f"N8_{nm}DX", dx), eq(f"N8_{nm}DY", dy), f"n8_{nm.lower()}:"]
        o += [db("", L["grid"][typ][f].ravel()).replace(":", " ", 1) + f"    ; frame {f}" for f in range(LY.FRAMES)]
    o += ["; --- layer A in the fight (palette bank 3): the two big robots. rob8n holds the names of the pictures that face right, 15 columns a row, 2 B each, small",
          "; numbers (0 empty, 1 on): the olive robot's frames 1-8 (N8_R0B B each), then ED-209's (N8_R1B B each): 3 x (frame - 1) + gun, then the six of the dying one:",
          "; 24 + 3 x (bob / 3 - 1) + gun (its body is frame 1, its gun stays where it was: bob 3 or 6 px up).",
          "; Facing left is the same rows read backwards. Block b = facing (0 right, 1 left) + 2 while the hit flash shows; the pattern of small number n > 0:",
          f"; N8_RB0 + N8_RBLK x b + n, and N8_RSKIP more from {LY.A1_N} on (the store of cells and the slots stand between)",
          eq("N8_RCOLS", RB.COLS), eq("N8_R0ROWS", RB.ROWS2A), eq("N8_R1ROWS", RB.ROWS2C), eq("N8_R0B", 2 * RB.COLS * RB.ROWS2A), eq("N8_R1B", 2 * RB.COLS * RB.ROWS2C),
          eq("N8_R1AT", 8 * 2 * RB.COLS * RB.ROWS2A, "ED-209's first picture in rob8n"), eq("N8_RDX", RB.DX, "the box's top left from the robot's place, facing right"),
          eq("N8_RDXL", RB.DXL, "and facing left"), eq("N8_R0DY", RB.DY2A), eq("N8_R1DY", RB.DY2C), eq("N8_RB0", LY.robot_first(0)), eq("N8_RBLK", LY.BLOCK), eq("N8_RSKIP", LY.A2_ADD),
          eq("N8_RSPLIT", LY.A1_N), eq("N8_RSCRY", J.WIN0 - 1, "layer A's y scroll in the fight: the camera's y + this"),
          db("n8_rbob", [0] + [S.BOB[f] for f in range(1, 9)]) + "    ; the gun's height by the body's frame (1-8), for the picture of a dying ED-209",
          eq("N8_FIGHT_CY", HD.WALK_CY, "the robots' layer and the fight's bottom group hold while the camera's y is under this; from it on down the walk's")]
    o += ["; --- the robots' patterns: rob8_0 to rob8_2 hold block 0, " + f"{LY.BLOCK} patterns in 35 half rows of 1 KB (32 patterns, 8 lines). The set-up makes the other blocks:",
          "; facing left: each pattern's line of 4 bytes backwards, each byte's two dots exchanged; the hit: each dot through n8_rgreen (entry -> green)",
          db("n8_rgreen", duo["green"].tolist() + [0] * 3)]
    o += ["; --- the fight's palette bank 3: entries 1-15, R, G, B each, for the blank's two runs of bank 3: the first N8_B3N0 entries at SWRAM + N8_B3AT0, the rest",
          "; at SWRAM + N8_B3AT1. n8_b3walk: the walk's, to put back",
          eq("N8_B3N0", b3at[0][1]), eq("N8_B3AT0", b3at[0][2]), eq("N8_B3AT1", b3at[1][2]), db("n8_b3robots", duo["bank"][1:].ravel()), db("n8_b3walk", np.asarray(walk3)[1:].ravel())]
    assert [q[0] for q in b3at] == [1, 1 + b3at[0][1]]
    o += ["; --- the hit flash by remap: each bank's pen to palette 15's green (bank 2's 7, 8, 12)",
          "; (pixels that get another of the three greens than the arcade's, %: " + ", ".join(f"{k} {v}" for k, v in gm_rep.items()) + ")"]
    for b in range(4):
        o.append(f"N8_GMAP{b}:  db " + ", ".join(str(int(v)) for v in gm[b]))
    o += [f"; bank 1's from scene 1 on (the camera's y under {CUT_CY}), whose entries " + ", ".join(map(str, S.FREE1)) + " are the robots' and not the sniper's any more:",
          "N8_GMAP1L: db " + ", ".join(str(int(v)) for v in gm_late)]
    o += ["; --- the scenes (v9k_scenes.inc), by the camera's y",
          eq("N8_SCNCY", CUT_CY, "scene 0, the ground floor's, from this one on down"),
          eq("N8_SCNCY2", TOP_CY, "scene 2, the top floor's, over this one (under it by number); scene 1 between them")]
    o += ["; RoboCop on the HUD's top lines: round 7's N7_TMAP rule. He never stands so high in any run of this round (his feet follow the camera on line 204,",
          "; in the fight on 188); the map holds from scene 1 on only",
          eq("N8_TMAP_Y", HD.H5.TMAP_Y), "N8_TMAP:   db " + ", ".join(map(str, tm)),
          eq("N8_BL_MID", HD.H4.MID_LINE, "MID's line (round 4's): its entry k in force from line 33 + k"),
          "; --- the top group's part 1, the weapon's icon's two blues, stands in bank 1 (V9_HPB1) as on round 2: its glyphs' pens 14 and 15 go through",
          "; round 2's map (M5_T0 + 2) to", eq("N8_ICP14", HD.BLUES[14]), eq("N8_ICP15", HD.BLUES[15]),
          "; --- at a scene's change, from its record (v9k_scenes.inc): bank 1's entries " + ", ".join(map(str, S.FREE1)) + ", three bytes each from N8_SC_B1 on, go to SWRAM + the four of",
          "; n8_sc_b1at (4 and 8 are MID's, 13 and 14 the blank's). The six bytes from N8_SC_MID on may go to SWRAM + N8_SC_MIDAT as on rounds 5 and 7: they are",
          "; what stands there",
          eq("N8_SC_MID", 3), eq("N8_SC_MIDAT", mid_at), eq("N8_SC_B1", SC_B1), eq("N8_SC_B1N", len(S.FREE1)), db("n8_sc_b1at", [b1at[e] for e in S.FREE1])]
    (NEW / "v9k8.inc").write_text("\n".join(o) + "\n")


if __name__ == "__main__":
    main()
