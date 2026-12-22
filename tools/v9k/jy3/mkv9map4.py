#!/usr/bin/env python3
"""mkv9map4.py (step jy3): map 4, the junk yard, as the V9990's data: build/v9k/game4 (make -f Makefile -f tools/v9k/map4.mk
v9game4). Every file's bytes: build/archive/jy3/format.md.

    mkv9map4.py            (~/.venvs/msxports python; $JY3_OUT: another folder; $JY3_SEEDS: the colour fit's starts)

The pieces: jy3_bank0.py (palette bank 0 by scene, the layers' entries), jy3_layers.py (patterns, names, columns, tile maps,
gantries), jy3_sprites.py (the records), jy3_arena.py (the boss's arena), jy3_hud.py (the bottom group by stretch). This file puts
the cells, the keys, the tables and the head together, in map 2's forms (tools/v9k/m2d/mkv9map2.py)."""
import collections
import json
import os
import shutil
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jy3com as C  # noqa: E402
import jy3_arena as AR  # noqa: E402
import jy3_bank0 as B0  # noqa: E402
import jy3_car as CAR  # noqa: E402
import jy3_hud as HD  # noqa: E402
import jy3_layers as LY  # noqa: E402
import jy3_press as PRS  # noqa: E402
import jy3_sprites as S  # noqa: E402
sys.path.insert(0, str(C.ROOT / "tools/v9k/m2d"))
import mkv9map2 as M2  # noqa: E402

V, BANK = C.V, C.BANK
G4 = C.G4.with_name(C.G4.name + ".new")          # everything is written here; the folder takes its name once it is whole
MT_AT = 0x1F80
CUTS = B0.CUTS
PAGE_CELLS = 127                                # own cells a page: 16 KB less its first 64 bytes
# the store: rows of 16 keys in layer A's half (28-95, then 112-126) and B's (18-119). The keys of the street only, whose rows the
# arena's patterns take, stand at A's end (rows 113-126) and B's start (18-25): 14 and 8, not plan 3.3's 8 and 14 (format.md)
A_ROWS, B_ROWS = 83, 102
A_STREET, B_STREET = 14, 8
STREET = {"SLAB", "PMID", "PCAP", "PROD", "PCOL", "ROLL", "MAG", "LIFT", "FB", "FBF", "GCOV", "CAR", 0x08, 0x0F}
STREET_SOL = (2, 4, 5, 6, 0xA)                   # the solids that stand on the street only (arcade.md, section 4)
ORDER = ["ROBO", "BODY", "ROBO3", "BLAST", "SH", "W1", "EB", "SPARK", "EBD", "EBF", 0x2B, 0x01, 0x1D, "GR", 0x09, 0x0E, 0x02, "SOL", "HELD", "POSE", "ARM", "CLAWF", "CLAW", "TIP", "VEH",
         "RIDER", "VCOV", 0x05, 0x06, 0x03, 0x04, 0x29, "HELP", "W3", "MARK", 0x0F, 0x08, "PMID", "PROD", "PCAP",
         "PCOL", "GCOV", "ROLL", "MAG", "LIFT", "SLAB", "FB", "FBF", "CAR"]


def gmaps(bk):
    """The hit flash by remap: for each bank, each pen's green (palette 15's, bank 2's 7, 8, 12), voted by the pixels the
    flashing types show; and per type how many of its pixels get another green than the arcade's."""
    cells, seen = C.J.cells(), S.observed()
    use = collections.defaultdict(lambda: np.zeros((len(bk.bank_of), 16)))
    for (t, f, w, face, g, fl), pcs in seen.items():
        if t in S.FLASH_REMAP + (0x22, 0x23, 0x24) and not fl:
            for c, p, *_ in pcs:
                use[t][S.pal_row(c, p)] += np.bincount(cells[c % len(cells)].ravel(), minlength=16)
    frs = S.robo_frames(C.J.prog())
    for fr in frs[:0x48]:
        for code, dx, dy, tall in fr["pieces"]:
            for c in ((code & ~1, code | 1) if tall else (code,)):
                use["RoboCop"][0] += np.bincount(cells[c % len(cells)].ravel(), minlength=16)
    g15 = bk.penmap[15]
    votes = np.zeros((4, 16, 16))
    for t, u in use.items():
        u[:, 0] = 0
        for p in range(len(bk.bank_of)):
            for pen in range(1, 16):
                if u[p, pen]:
                    votes[bk.bank_of[p], bk.penmap[p][pen], g15[pen]] += u[p, pen] / u.sum()
    gm = np.zeros((4, 16), np.int64)
    for b in range(4):
        for e in range(1, 16):
            gm[b, e] = int(votes[b, e].argmax()) if votes[b, e].any() else 7
    rep = {}
    for t, u in use.items():
        bad = sum(u[p, pen] for p in range(len(bk.bank_of)) for pen in range(1, 16) if u[p, pen] and gm[bk.bank_of[p], bk.penmap[p][pen]] != g15[pen])
        rep[t if isinstance(t, str) else f"{t:02X}"] = round(100 * float(bad / u.sum()), 1)
    return gm, rep


def top_map(fb):
    """RoboCop's head in the top HUD band (his jump from a press at its top): bank 2 holds the HUD's colours there, bank 1 the play's. For each
    of bank 2's entries the nearest of bank 1 to what it shows: he must not seem to change when a piece of his crosses the line."""
    return [0] + [int(v) + 1 for v in C.V.nearest(C.V.shown(np.asarray(fb[2])[1:]), np.asarray(fb[1])[1:])]


def swap_in():
    """The new folder in the old one's place: whoever reads it finds a whole set."""
    old = C.G4.with_name(C.G4.name + ".old")
    shutil.rmtree(old, ignore_errors=True)
    if C.G4.exists():
        C.G4.rename(old)
    G4.rename(C.G4)
    shutil.rmtree(old, ignore_errors=True)


def main():
    shutil.rmtree(G4, ignore_errors=True)
    G4.mkdir(parents=True)
    seeds = range(int(os.environ.get("JY3_SEEDS", "4")))
    fit = B0.fit(CUTS, seeds, kicks=int(os.environ.get("JY3_KICKS", "80")))
    specks = B0.despeck(fit)
    L = LY.build(fit)
    fb = S.sprite_banks()
    bank_of, penmap = S.maps(fit["pens"])
    car = CAR.build(fb, CAR.usage(penmap, bank_of, S.pal_row))
    bk = S.build(fit["pens"], car)
    ar = AR.build(fit, bk)
    pa, one = AR.plane_a(ar, bk), AR.one_column(bk)
    bk.named["CLAWF"] = [bk.add(one[(face, f)][0]) for face in (0, 1) for f in (1, 2)]
    bk.named["TIP"] = [bk.add(AR.cut16(ar["bodies"][(face, 1)][:32, :32] if face == 0 else ar["bodies"][(face, 1)][:32, 80:], 0,
                                       AR.BODY_X[face] + 80 * face, AR.BODY_Y - S.VEH_DY)) for face in (0, 1)]
    named = bk.named
    parts = PRS.build(bk, L)                                               # the press cut to what its gantry leaves visible
    del named["PRESS"]
    named.update(parts)
    # the covering cells: the gantries' by place, the still vehicles' by side and frame (one piece each, its place its own)
    gcov = [[], []]
    named["GCOV"] = []
    for k, x, y, px in L["covers"]:
        gcov[k].append((x, y, len(named["GCOV"])))
        named["GCOV"].append(bk.add([(px, 0, False, 0, 0)]))
    vcov, named["VCOV"] = {}, []
    for (face, f), img in ar["cover"].items():
        vcov[(face, f)] = []
        for px, bank, fl, ox, oy in AR.cut16(img, 0, AR.REST[face] + AR.BODY_X[face], AR.VY + AR.BODY_Y):
            r = bk.add([(px, bank, False, 0, 0)])
            if r not in named["VCOV"]:
                named["VCOV"].append(r)
            vcov[(face, f)].append((ox, oy, named["VCOV"].index(r)))
    # --- the cells: maps 1 and 2's where equal in any flip, else map 4's own
    byp, own, own_at = C.by_pixels(bk.store), [], {}

    def key_of(px):
        h = byp.get(px.tobytes()) or own_at.get(px.tobytes())
        if h is None:
            own.append(C.pack(px))
            for q in range(4):
                own_at.setdefault(C.flip(px, q).tobytes(), (C.OWN4 + len(own) - 1, q))
            h = (C.OWN4 + len(own) - 1, 0)
        return 4 * h[0] + h[1]
    rec_keys = [[key_of(p[0]) for p in r] for r in bk.recs]
    # --- the keys' order: who uses each, the street's own in two groups of their own
    users = collections.defaultdict(set)
    for n, rs in named.items():
        for i, r in enumerate(rs):
            if r is not None:
                for k in rec_keys[r]:
                    users[k].add(n if not (n == "SOL" and i in STREET_SOL) else "SOLS")
    for t, s in bk.sets.items():
        for r in s["tab"]:
            for k in rec_keys[r]:
                users[k].add(t)
    rank = {n: i for i, n in enumerate(ORDER)}
    rank["SOLS"] = rank["SOL"]
    first = {}
    for r in rec_keys:
        for k in r:
            first.setdefault(k, len(first))
    cap = [16 * (A_ROWS - A_STREET), 16 * A_STREET, 16 * B_STREET, 16 * (B_ROWS - B_STREET)]
    by_rank = lambda k: (min(rank[u] for u in users[k]), first[k])                     # noqa: E731
    # the machines' first: no enemy's if they filled the rows, for one held back by the gate could still come in once the arena's patterns
    # stand there. The sniper's fill the rest (the farthest from the arena), the troopers' if he were not enough
    late = lambda k: 2 if 0x08 in users[k] else 1 if 0x0F in users[k] else 0                             # noqa: E731
    street = sorted((k for k in users if users[k] <= STREET | {"SOLS"}), key=lambda k: (late(k), by_rank(k)))[:cap[1] + cap[2]]
    in_street = {"machines": sum(late(k) == 0 for k in street), "sniper": sum(late(k) == 1 for k in street), "troopers": sum(late(k) == 2 for k in street)}
    street.sort(key=by_rank)
    rest = sorted(set(users) - set(street), key=by_rank)
    assert len(street) <= cap[1] + cap[2] and len(rest) <= cap[0] + cap[3], (len(street), len(rest), cap)
    groups = [rest[:cap[0]], street[:cap[1]], street[cap[1]:], rest[cap[0]:]]
    stk, base = [], []
    for g, n in zip(groups, cap):
        base.append(len(stk))
        stk += g + [0xFFFF] * (n - len(g))
    while stk[-1] == 0xFFFF:
        stk.pop()
    place = {k: i for i, k in enumerate(stk) if k != 0xFFFF}
    nkey = len(stk)
    assert nkey <= 0xBE0, nkey
    # --- the records
    recs = []
    for r, ks in zip(bk.recs, rec_keys):
        b = bytearray([len(r)])
        for (px, bank, fl, ox, oy), k in zip(r, ks):
            assert -128 <= ox < 128 and -128 <= oy < 128, (ox, oy)
            b += struct.pack("<Hbb", place[k] | S.BANK_BITS[bank] | (0x2000 if fl else 0), ox, oy)
        recs.append(bytes(b))
    # --- ENTAB: map 1's shared numbers where page 0 has them as immediates, the types' sets and the named tables around them
    E1, E2 = C.equates(C.G1 / "v9k.inc"), bk.m2.E
    num = lambda v: 0xFFFF if v is None else v                                         # noqa: E731
    lo, hi, expl = E1["V9_ED_BASE"], E1["V9_EDFL"], E1["V9_EXPL_BASE"]
    ent = [0xFFFF] * hi
    for name, at in (("EB", "V9_EB_BASE"), ("SH", "V9_SH_BASE"), ("GR", "V9_GR_BASE"), ("EBD", "V9_EBD_BASE"), ("EBF", "V9_EBF_BASE"),
                     ("W1", "V9_W1_BASE"), ("CAR", "V9_CAR_BASE"), ("ROBO", "V9_ROBOG"), ("BODY", "V9_BODYG")):
        ent[E1[at]:E1[at] + len(named[name])] = [num(v) for v in named[name]]
    free = [0]

    def alloc(n):
        at = free[0]
        while any(lo <= at + i < hi or expl <= at + i < expl + 36 or (at + i < len(ent) and ent[at + i] != 0xFFFF) for i in range(n)):
            at += 1
        ent.extend([0xFFFF] * max(0, at + n - len(ent)))
        free[0] = at + n
        return at
    ety = bytearray(4 * 64)
    sets = {}
    for typ in sorted(bk.sets, key=lambda t: (t != 0x0E, t)):
        s = bk.sets[typ]
        at = alloc(len(s["tab"]))
        ent[at:at + len(s["tab"])] = s["tab"]
        fl = 0x80 | (1 if s["own"] else 0) | (0x40 | s["pv3"] << 1 if s["pv3"] is not None else 0) | (0x20 if s["remap"] else 0)
        struct.pack_into("<HBB", ety, 4 * typ, at, s["nf"], fl)
        sets[f"{typ:02X}"] = {"entab": at, "frames": s["nf"], "sets": s["npv"], "flags": fl}
    free[0] = 0
    at_of = {}
    for name in ("ROBO3", "BLAST", "POSE", "SPARK", "SOL", "HELP", "MARK", "HELD", "SLAB", "PMID", "PCAP", "PROD", "PCOL", "ROLL", "MAG", "LIFT", "VEH", "RIDER", "ARM", "CLAW", "CLAWF", "TIP", "W3", "FB", "FBF", "GCOV", "VCOV"):
        at_of[name] = alloc(len(named[name]))
        ent[at_of[name]:at_of[name] + len(named[name])] = [num(v) for v in named[name]]
    assert len(ent) <= 4096 and len(recs) <= 2730, (len(ent), len(recs))
    # --- the palette, the swaps' runs, the scenes
    h2, banks0 = bk.m2.h, fit["banks"]
    head = bytearray(h2[:E2["V9_GLYPH"]])
    pal = [banks0[0]] + [fb[b] for b in (1, 2, 3)]
    head[E2["V9_PAL"]:E2["V9_PAL"] + 192] = bytes(int(v) for b in pal for c in b for v in c)
    h1 = (C.G1 / "v9h.bin").read_bytes()
    low1 = M2.runs_of(h1, E1["V9_SW_LOW"], E1["V9_SW_CAR"])
    use = HD.usage(fit, bk.penmap, bk.bank_of, {16 * car["bank"] + int(e) for v in car["cells"].values() for e in np.unique(v) if e}, C.RUNS + C.MORE)
    lows = HD.low(use, G4, low1, fb, banks0)
    # the blank: map 2's order of runs; bank 0 the scene's, with the top HUD group's part 1 at 14 and 15 (map 1's own pens: map 2 has
    # them in bank 1 at 4 and 8), bank 1 the play's whole; MID puts bank 0's two back instead of bank 1's
    blank = M2.runs_of(h2, E2["V9_SW_BLANK"], E2["V9_SW_MID"])
    top1 = M2.runs_of(h1, E1["V9_SW_BLANK"], E1["V9_SW_MID"])
    top1 = [c for b, e, c in top1 if (b, e) == (1, 14)][0]
    assert fit["tops"] == [14, 15] and (banks0[:, 14:16] == banks0[0, 14:16]).all() and len(top1) == 2, (fit["tops"], top1)
    banksh = banks0.copy()                                                 # the scenes as the blank writes them
    banksh[:, 14:16] = top1
    for b, e, c in blank:
        if b == 0:
            c[:] = [list(map(int, banksh[0][e + i])) for i in range(len(c))]
        if b == 1:
            c[:] = [list(map(int, fb[1][e + i])) for i in range(len(c))]
    d = M2.run_bytes(blank)
    assert len(d) == E2["V9_SW_MID"] - E2["V9_SW_BLANK"]
    head[E2["V9_SW_BLANK"]:E2["V9_SW_MID"]] = d
    M2.time_pen(d, E1)                                                     # (jytime: TIME's pen where map 1's runs hold it)
    at, swp = 1, None                                                      # where the blank holds the entry weapon 3's icon borrows
    for b, e, c in blank:
        if b == HD.ICON_ENT[0] and e <= HD.ICON_ENT[1] < e + len(c):
            swp = at + 2 + 3 * (HD.ICON_ENT[1] - e)
        at += 2 + 3 * len(c)
    tops = [c for b, e, c in M2.runs_of(h1, E1["V9_SW_BLANK"], E1["V9_SW_MID"]) if (b, e) == (0, 4)][0]
    assert list(head[E2["V9_SW_BLANK"] + swp:][:3]) == tops[HD.ICON_PEN - 4], (swp, tops)
    icon = HD.write_hud(G4, tops, swp)
    n = E2["V9_SW_LOW"] - E2["V9_SW_MID"]
    mid, mid_cost = HD.mid_runs(HD.top_counts(bk.penmap, bk.bank_of, C.RUNS + C.MORE), fb[2], banks0[0, 14:16], n)
    assert sorted((b, e + i) for b, e, c in mid for i in range(len(c))) == sorted([(2, e) for b, e0, c in M2.runs_of(
        h2, E2["V9_SW_MID"], E2["V9_SW_LOW"]) if b == 2 for e in range(e0, e0 + len(c))] + [(0, 14), (0, 15)])
    d = M2.run_bytes(mid)
    assert len(d) <= n, ("MID", len(d), n)
    head[E2["V9_SW_MID"]:E2["V9_SW_LOW"]] = d + bytes(n - len(d))
    import m2k3_low as M3
    d = M3.run_bytes(lows["A"]["runs"])
    head[E2["V9_SW_LOW"]:E2["V9_SW_LOW"] + M3.LOW_MAX] = d + bytes(M3.LOW_MAX - len(d))
    d, n = M2.run_bytes(car["runs"]), E2["V9_SW_LT"] - E2["V9_SW_CAR"]
    assert len(d) <= n, ("the car's run", len(d), n)
    head[E2["V9_SW_CAR"]:E2["V9_SW_CAR"] + n] = d + bytes(n - len(d))
    scl = ["; build/v9k/game4/v9k_scenes.inc: generated by tools/v9k/jy3/mkv9map4.py: map 4's scenes of palette bank 0, in map 2's form;",
           "; the key is the camera's x alone, camxw: " + ", ".join(map(str, (C.CX0,) + tuple(CUTS))) + "; the arena's scene goes in with its layers"]
    for ln in (C.G2 / "v9k_scenes.inc").read_text().splitlines():
        if ": equ " in ln:
            scl.append(f"V9_NSCN: equ {len(banks0)}" if ln.startswith("V9_NSCN:") else ln)
    scl.append("scn_tab:")
    remaps = []
    for n, b0 in enumerate(banks0):
        maps = {b: [0] + [int(v) + 1 for v in M2.near(fb[b][1:], b0[1:])] for b in (2, 3)}
        rgb = [int(v) for c in banksh[n][1:] for v in c]
        remaps.append(maps)
        scl += [f"        dw {(C.CX0,) + tuple(CUTS) + (C.CX1,) and ((C.CX0,) + tuple(CUTS) + (C.CX1,))[n]}", "        db 0",
                "        db " + ",".join(map(str, maps[2])), "        db " + ",".join(map(str, maps[3])),
                "        db " + ",".join(map(str, rgb[:24])), "        db " + ",".join(map(str, rgb[24:]))]
    (G4 / "v9k_scenes.inc").write_text("\n".join(scl) + "\n")
    shared = [e for e in range(1, 16) if (banks0[:, e] == banks0[0, e]).all()] or list(range(1, 16))
    rm1 = [0] + [shared[i] for i in M2.near(fb[1][1:], banks0[0][shared])]
    # --- the head
    lab = {"ROBO": len(head)}
    head += b"".join(struct.pack("<H", num(v)) for v in named["ROBO"])
    lab["BODY"] = len(head)
    head += b"".join(struct.pack("<H", num(v)) for v in named["BODY"])
    lab["ETYPE"] = len(head)
    head += ety
    assert (lab["ROBO"], lab["BODY"], lab["ETYPE"]) == (E2["V9_ROBO"], E2["V9_BODY"], E2["V9_ETYPE"]), lab
    entb, stkb = b"".join(struct.pack("<H", v) for v in ent), b"".join(struct.pack("<H", v) for v in stk)
    banks = [bytearray(head), bytearray(entb), bytearray(3 * len(recs)), bytearray(stkb)]
    limits = [MT_AT, BANK, BANK, BANK]
    index = []
    for rb in recs:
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
    (G4 / "v9h.bin").write_bytes(v9h)
    # --- the cells' pages
    (G4 / "cells4.bin").write_bytes(b"".join(own))
    pages = []
    for p in range(-(-len(own) // PAGE_CELLS)):
        raw = b"".join(own[PAGE_CELLS * p:PAGE_CELLS * (p + 1)])
        z = C.zx(raw)
        (G4 / f"cells4_{p}.zx0").write_bytes(z)
        pages.append({"file": f"cells4_{p}.zx0", "first": C.OWN4 + PAGE_CELLS * p, "cells": len(raw) // 128, "raw": len(raw), "packed": len(z)})
    # --- the layers
    js = {"cells": {"own": len(own), "first_id": C.OWN4, "page_cells": PAGE_CELLS, "pages": pages}, "patterns": {}, "arena": {}}

    def put_patterns(name, pats, where=js["patterns"]):
        raw = C.vram_rows(pats)
        (G4 / f"{name}.bin").write_bytes(raw)
        ss = []
        for i, (z, n) in enumerate(C.streams(raw)):
            (G4 / f"{name}_{i}.zx0").write_bytes(z)
            ss.append({"file": f"{name}_{i}.zx0", "raw": n, "packed": len(z)})
        where[name] = {"patterns": len(pats), "raw": len(raw), "streams": ss}
    put_patterns("front4", L["patF"])
    put_patterns("back4", L["patB"])
    colF, colF0, colB = LY.column_bytes(L["nF"], 32, LY.FCOLS), LY.column_bytes(L["nF0"], 32, LY.FCOLS), LY.column_bytes(L["nB"], 64, LY.BCOLS)
    (G4 / "front4col.bin").write_bytes(colF)
    (G4 / "back4col.bin").write_bytes(colB)
    for nm, tiles, m, two in (("front4", L["tF"], L["mF"], True), ("back4", L["tB"], L["mB"], False)):
        assert two or len(tiles) <= 256, (nm, len(tiles))
        (G4 / f"{nm}map.bin").write_bytes(m.astype("<u2" if two else np.uint8).tobytes())
        (G4 / f"{nm}tile.bin").write_bytes(b"".join(struct.pack("<4H", *q) for q in sorted(tiles, key=tiles.get)))
    # the columns a press changes, without it: each press's columns whole
    pcol = []
    for x0, y0, x1, y1 in L["rects"]:
        c0, c1 = (x0 - LY.FX0) // 8, (x1 - LY.FX0) // 8
        pcol.append((c0, c1 - c0 + 1))
    (G4 / "front4nop.bin").write_bytes(b"".join(colF0[128 * c0:128 * (c0 + n)] for c0, n in pcol))
    # --- the arena
    def arena_names(a, first):
        return (np.asarray(a) + first).astype("<u2").tobytes()
    put_patterns("arena4b", [np.frombuffer(b, np.uint8).reshape(8, 8) for b in ar["patB"]], js["arena"])
    put_patterns("arena4a", list(pa["pats"]), js["arena"])
    nm = bytearray(arena_names(ar["names"], AR.B_FIRST))
    off = {"scenery": 0}
    for (face, f), (c0, r0, a) in ar["still"].items():
        off[f"still {face} {f}"] = len(nm)
        nm += arena_names(a, AR.B_FIRST)
    (G4 / "arena4bn.bin").write_bytes(bytes(nm))
    na, at_a = bytearray(), {}
    for green in (0, 1):
        for face in (0, 1):
            for f in (1, 2):
                na += arena_names(pa["rest"][(green, face, f)], AR.A_FIRST)
    for face in (0, 1):
        at_a[f"ROWS{face}"] = len(na)
        na += arena_names(pa["rows"][face], AR.A_FIRST)
    at_a["STRIP"] = len(na)
    for face in (0, 1):
        for f in (1, 2):
            na += pa["strips"][(face, f)].astype(np.uint8).tobytes()
    (G4 / "arena4an.bin").write_bytes(bytes(na))
    js["arena"].update(names_b=off, names_a=at_a, scenery_patterns=ar["n_scen"], still_patterns=ar["n_still"], free_patterns_a=pa["free"],
                       pictures_a={k: list(v) for k, v in pa["at"].items()},
                       still={f"{k[0]} {k[1]}": [int(v[0]), int(v[1]), list(v[2].shape)] for k, v in ar["still"].items()})
    js["zx0"] = {}
    for nm in ("front4map", "front4tile", "back4map", "back4tile", "arena4an", "arena4bn"):      # the same files packed, if the ROM wants them
        raw = (G4 / f"{nm}.bin").read_bytes()
        z = C.zx(raw)
        (G4 / f"{nm}.zx0").write_bytes(z)
        js["zx0"][nm] = {"raw": len(raw), "packed": len(z)}
    # --- the includes
    gm, gm_rep = gmaps(bk)
    tm = top_map(fb)
    # (EQ1: the Y scrolls of the set-up within the 9 bits that P1 uses, as map 1's and as the play's own: docs/HW_V9990.md rule 8)
    lab.update(PAL=E2["V9_PAL"], ENTAB_B=1, INDEX_B=2, STK_B=3, NREC=len(recs), NKEY=nkey, NSTORE=16 * (A_ROWS + B_ROWS), ST_Y1=448, ST_R1=68, NCELL=C.OWN4 + len(own), MAP=4, R13=0,
               HPB2=lows["A"]["banks"][0], HPB3=lows["A"]["banks"][1], FA_N=js["patterns"]["front4"]["raw"], BA_N=js["patterns"]["back4"]["raw"], FC_C0=32, FC_N=LY.FCOLS,
               BC_C0=32, BC_N=LY.BCOLS, BC_I0=LY.FCOLS, COLS_PB=64, CSTRIDE=128, COFF=0, NROWS=64, NT_A="0C000h", NT_B="0E000h",
               SCROLL_Y=548 & 511, SCROLL_YB=548 & 511, KA1=base[0], KA2=base[1], KB2=base[2], KB1=base[3], KA1_N=len(groups[0]), KA2_N=len(groups[1]),
               KB2_N=len(groups[2]), KB1_N=len(groups[3]), ST_AROW=28, ST_BROW=18)
    lab.update({f"RM1_{i}": v for i, v in enumerate(rm1)})
    ov = {f"V9_{k}": v for k, v in lab.items()}
    inc = ["; build/v9k/game4/v9k.inc: generated by tools/v9k/jy3/mkv9map4.py: map 4's equates, map 2's with map 4's values"]
    for ln in (C.G2 / "v9k.inc").read_text().splitlines():
        m = M2.re.match(r"^(\w+):\s*equ\b", ln)
        if m and m.group(1) not in ov:
            inc.append(ln)
    inc += [f"{k}: equ {v}" for k, v in ov.items()]
    (G4 / "v9k.inc").write_text("\n".join(inc) + "\n")
    write_objects(bk, at_of, sets, gcov, vcov, L, ar, gm, gm_rep, pcol, pa, one, at_a, tm, HD.MID_LINE + sum(len(c) for b, e, c in mid))
    js.update(keys={"all": nkey, "street": in_street, "groups": dict(zip(("A", "A street", "B street", "B"), [[b, len(g), n] for b, g, n in zip(base, groups, cap)]))},
              records=len(recs), entab=len(ent), head=len(v9h), head_banks=-(-len(v9h) // BANK), bank_fill=[len(b) for b in banks], types=sets,
              tiles={"front": len(L["tF"]), "back": len(L["tB"])}, flash_wrong_pct=gm_rep, mid=[[b, e, len(c)] for b, e, c in mid], mid_cost=mid_cost, icon=icon, low_slack={s: r["least_slack"] for s, r in lows.items()},
              low={s: {"banks": r["banks"], "writes": len(r["writes"]), "pixels_x_ticks": r["cost"]} for s, r in lows.items()},
              specks=[[int(q[0]), int(q[1]), n, d] for q, n, d in specks], scenes={"cuts": CUTS, "entries_changed": fit["changes"], "loss": fit["report"],
                      "joined": str(fit["joined"])}, named={k: [at_of[k], len(named[k])] for k in at_of})
    (G4 / "v9game4.json").write_text(json.dumps(js, indent=1) + "\n")
    np.savez_compressed(G4 / "fit4.npz", banks=banks0, front=fit["front"], back=fit["back"], penmap=bk.penmap, bank_of=bk.bank_of,
                        car_keys=np.array(sorted(car["cells"])), car_cells=np.array([np.where(car["cells"][k] > 0, 16 * car["bank"] + car["cells"][k], 0)
                                                                                    for k in sorted(car["cells"])]))
    swap_in()
    print(f"mkv9map4: {len(recs)} records, ENTAB {len(ent)}, {len(own)} own cells in {len(pages)} pages ({sum(p['packed'] for p in pages)} B), "
          f"{nkey} places of the store ({', '.join(str(len(g)) for g in groups)} keys), head {len(v9h)} B; front {len(L['patF'])} patterns, "
          f"{len(L['tF'])} tiles, back {len(L['patB'])}, {len(L['tB'])}; arena B {ar['n_scen']} + {ar['n_still']}, A {AR.A_PATS - pa['free']} of {AR.A_PATS}; "
          f"LOW's slack {js['low_slack']}; the flash's pixels in another green {gm_rep}")


def write_objects(bk, at_of, sets, gcov, vcov, L, ar, gm, gm_rep, pcol, pa, one, at_a, tm, tmap_y):
    """v9k4.inc: the objects drawn by code, with their ENTAB numbers, sizes and anchors."""
    n = bk.named
    o = ["; build/v9k/game4/v9k4.inc: generated by tools/v9k/jy3/mkv9map4.py: map 4's objects drawn by code.",
         "; A number is an ENTAB number (page 0's ent_rec: HL); a record's pieces hang from the object's place (x, y) of the logic",
         "; (the arcade's), or from the place the equate beside it says."]
    what = {"SOL": "the solids by type (0-15)", "HELP": "the HELP bubble: the hostage's x, y", "MARK": "the ITEM marker by step (0-4)",
            "HELD": "RoboCop held by a claw: + 2 x stage (0-2) + 1 when the torso is a line lower; + 6 + stage: caught crouching",
            "ROBO3": "RoboCop with weapon 3 under the gun torsos: + ((legs - 0Ah) x 5 + torso 0-4) x 2 + left; his other torsos are V9_ROBO's",
            "BLAST": "the rifle's blast in front of him: + torso 0-4; from (x, y + m4_lift by his legs)",
            "SPARK": "a hit's spark with the bullet's flips: + 1 mirrored in x (the enemies' directions 5-8) + 2 in y (his shots down)",
            "POSE": "the end's pose: his torso $21 over the legs: + 2 x (legs - 0Ah) + 1 when mirrored",
            "FBF": "the fireball's flash at the rifle's mouth: + the projectile's direction (0-8); from its first place", "SLAB": "the slab $12: 48 x 14",
            "PMID": "a press $1A, what its gantry (in the front layer) leaves visible, in four: its platform, from (x, y): + 1 at rest (y 670)",
            "PCAP": "its rods' top ends, from (x, y): + (y - 735) past y 735, else + 0", "PROD": "its rods, from (x, 670): + (751 - y) / 16, 0 past y 751",
            "PCOL": "what shows through its columns and at their feet, from (x, 670): + (y - 670), y 670-755; no covering cell over any of the four",
            "ROLL": "the rollers $1B by frame (0-7): both ends of the belt", "MAG": "the magnet $21 with its whole chain: from (x, y + M4_MAG_DY)",
            "LIFT": "the lift's platform: 32 x 16", "VEH": "a vehicle $22 whole, riders too, as sprites: + 2 x facing (0 right one, 1 left one) + "
            "track frame (0-1): from (x, y + M4_VEH_DY)", "RIDER": "a vehicle's riders alone, over its body in layer A or B: + facing: from (x, y + M4_VEH_DY)",
            "ARM": "the arm $23: + facing", "CLAW": "the claws $24: + 2 x facing + frame (0-1)",
            "TIP": "the boom's tip of layer A's vehicle, for the grenades that pass between it and the rod: + facing: from (x, y + M4_VEH_DY)",
            "CLAWF": "a claw in one column of sprites, right only behind its arm and at the places of m4_clawf: + 2 x facing + frame",
            "W3": "weapon 3's shot: + 6 x direction (0 up, 2, 4 right, 12 left, 14) + age (0-5); the shot's x, y (its centre)",
            "FB": "the sniper's fireball (bullet type 3): + 6 x the projectile's direction (0-8) + age (0-5)",
            "GCOV": "the gantries' covering cells, bank 0, one piece each from its place's top left (m4_gcov)",
            "VCOV": "the still vehicles' covering cells, the same (m4_vcov)"}
    for k, at in at_of.items():
        o.append(f"M4_{k}:".ljust(16) + f"equ {at}".ljust(12) + f"; {len(n[k])}: {what[k]}")
    o += ["M4_FROW0:       equ 32".ljust(28) + "; the ring row (name row) of the front map's first row, world y 256; the back's, world y 512",
          "M4_BROW0:       equ 0", f"M4_BL_MID:      equ {HD.MID_LINE}".ljust(28) + "; MID's line (map 2's V9_BL_MIDM): its entry k in force from line 33 + k",
          f"M4_FTILES:      equ {len(L['tF'])}".ljust(28) + "; front4tile.bin's tiles (8 B each), front4map.bin: 2 B a place",
          f"M4_BTILES:      equ {len(L['tB'])}".ljust(28) + "; back4tile.bin's, back4map.bin: 1 B a place"]
    o += [f"M4_MAG_DY:      equ {S.MAG_DY}", f"M4_VEH_DY:      equ {S.VEH_DY}", f"M4_EXPL:        equ {sets['0E']['entab']}".ljust(28)
          + "; the explosion $0E's records (frame f, kind 0, facing 0: + (f - 1) x 6)"]
    o += ["; the hit flash by remap: each bank's pen to palette 15's green (bank 2's 7, 8, 12); bank 0's for the vehicles, arms, claws",
          "; (pixels that get another of the three greens than the arcade's, %: " + ", ".join(f"{k} {v}" for k, v in gm_rep.items()) + ")"]
    for b in range(4):
        o.append(f"M4_GMAP{b}:  db " + ", ".join(str(int(v)) for v in gm[b]))
    o += ["; RoboCop's head in the top HUD band (his jump from a press at its top): bank 2 is the HUD's there until MID has put all of it back. A piece of",
          "; his (V9_ROBO, V9_BODY, M4_ROBO3) in bank 2 whose first line on the window is under M4_TMAP_Y, and that is not in the flash's green: its",
          "; cell through this map, as the flash's copy is made, shown with bank 1",
          f"M4_TMAP_Y:      equ {tmap_y}", "M4_TMAP:   db " + ", ".join(map(str, tm))]
    o += ["; how many lines lower than his place the torso stands, by legs (0Ah-14h): the blast's y", "m4_lift:        db " + ",".join(str(-v) for v in bk.rlift)]
    o += ["; the gantries: each press's world x, then its covering cells' count and their places (dw x, y, number)"]
    for k in (0, 1):
        o.append(f"m4_gcov{k}:  db {len(gcov[k])}")
        o += [f"        dw {x},{y},M4_GCOV+{i}" for x, y, i in gcov[k]]
    o += ["; a press destroyed: the places of front4map.bin it changes: their count, then (dw offset in tiles, the tile there without it)"]
    for k in (0, 1):
        o.append(f"m4_nop{k}:   db {len(L['presses'][k])}")
        o += [f"        dw {32 * c + r},{t}" for c, r, t in L["presses"][k]]
    o += [f"; the same as whole columns: front4nop.bin holds {' then '.join(f'{m} columns from column {c} of front4col.bin' for c, m in pcol)}",
          f"M4_NOPC0:       equ {pcol[0][0]}", f"M4_NOPC1:       equ {pcol[1][0]}", f"M4_NOPCN:       equ {pcol[0][1]}",
          "; the still vehicles' covering cells by side (0 right, 1 left) and track frame: their count, then (dw world x, y, number)"]
    for (face, f), cs in vcov.items():
        o.append(f"m4_vcov{face}{f - 1}: db {len(cs)}")
        o += [f"        dw {x},{y},M4_VCOV+{i}" for x, y, i in cs]
    o += ["; the claws in one column: the least and the most place (the claw's x - the arm's) by facing and frame",
          "m4_clawf:       db " + ",".join(f"{one[(face, f)][2]},{one[(face, f)][3]}" for face in (0, 1) for f in (1, 2))]
    edge = []
    for r in range(18):                                             # the body's first pixel from its front side, the nearest of both vehicles
        w = [np.flatnonzero((ar["bodies"][(face, f)][8 * r:8 * r + 8] > 0).any(0)) for face in (0, 1) for f in (1, 2)]
        edge.append(min([int(v.min()) if i < 2 else 111 - int(v.max()) for i, v in enumerate(w) if len(v)], default=112))
    o += ["; a grenade $1E and layer A's vehicle: the arcade draws it behind the body and before the arm. Let s = its x - (x - 47) for the right",
          "; vehicle, (x + 48) - its x for the left one. At y 466-508, the boom's tip: s < 19, before the layer, with M4_TIP before it; else behind.",
          "; At any other y: before the layer when s + 6 is less than the least of m4_vfront (the body's front edge by 8 lines from y 464) over",
          "; the lines y - 13 to y - 2; above y 464 always",
          "m4_vfront:      db " + ",".join(map(str, edge))]
    o += ["; the arena's names for layer B (arena4bn.bin, whole: the arena's first pattern, M4B_FIRST, counted in): 27 rows of 32 for the",
          "; scenery, then the still vehicles' tiles by side and frame, rows of their width from (column, row) of the scenery",
          f"M4B_FIRST:      equ {AR.B_FIRST}"]
    at = 2 * 27 * 32
    for (face, f), (c0, r0, a) in ar["still"].items():
        o += [f"M4_AST{face}{f - 1}:       equ {at}".ljust(28) + f"; {a.shape[0]} rows of {a.shape[1]} from column {c0}, row {r0}"]
        at += 2 * a.size
    o += ["; layer A in the arena (arena4an.bin, names whole: M4A_FIRST counted in; M4A_FIRST itself is the empty pattern)",
          f"M4A_FIRST:      equ {AR.A_FIRST}",
          "M4A_REST:       equ 0".ljust(28) + "; the body's columns beside the arm's: 18 rows of 10, + 360 x (4 x green + 2 x facing + frame)"]
    for k, v in at_a.items():
        o.append(f"M4A_{k}:".ljust(16) + f"equ {v}".ljust(12) + ("; " + (f"{len(pa['rows'][int(k[-1])])} rows of 8 names for facing {k[-1]}" if k != "STRIP" else
                 "the arm's columns: 29 strips of 23 row numbers (255: the box's next row), + 667 x (2 x facing + frame): 27 heights, no arm, no arm in green")))
    o += ["; pictures in the arena's patterns, x and y in dots from its first one (256 a line): the two boxes 64 x 40; by facing: the claws 2 x 32 x 32",
          "; (frames 0 and 1), the arm's lower end 32 x 24, the body's part over the box 32 x 88 (from the strip's row 10), the same for frame 1, 32 x 16 (from row 19)"]
    for k, (x, y) in pa["at"].items():
        o += [f"M4A_{k}X:".ljust(16) + f"equ {x}", f"M4A_{k}Y:".ljust(16) + f"equ {y}"]
    (G4 / "v9k4.inc").write_text("\n".join(o) + "\n")


if __name__ == "__main__":
    main()
