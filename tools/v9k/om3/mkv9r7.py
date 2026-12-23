#!/usr/bin/env python3
"""mkv9r7.py (step om3): the arcade's round 7, the OMNI headquarters (the code's map 5), as the V9990's data: build/v9k/r7
(make -f Makefile -f tools/v9k/r7pic.mk v9r7). Every file's bytes: build/archive/om3/format.md, which says what differs from round 4's.

    mkv9r7.py              (~/.venvs/msxports python; $OM3_OUT: another folder; $OM3_SEEDS, $OM3_KICKS: the colour fit's starts and kicks)

The pieces: om3_bank0.py (palette bank 0 by scene, the boss's entries), om3_layers.py (patterns, names, tile maps, the flights' covering cells,
the boss), om3_sprites.py (the records, round 4's where the arcade's are), om3_hud.py (the HUD's lines). This file puts the cells, the keys, the
tables and the head together in round 4's forms (tools/v9k/jy3/mkv9map4.py)."""
import collections
import json
import os
import shutil
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import om3com as C  # noqa: E402
import om3_bank0 as B0  # noqa: E402
import om3_hud as HD  # noqa: E402
import om3_layers as LY  # noqa: E402
import om3_sprites as S  # noqa: E402
import om3_state as ST  # noqa: E402
sys.path.insert(0, str(C.ROOT / "tools/v9k/m2d"))
import mkv9map2 as M2  # noqa: E402
import mkv9map4 as M4  # noqa: E402

V, J, BANK = C.V, C.J, C.BANK
NEW = C.G7.with_name(C.G7.name + ".new")        # everything is written here; the folder takes its name once it is whole
MT_AT = M4.MT_AT
ROOM = 16384                                    # a stream's most, packed: the ROM's window
RAW = 16256                                     # and unpacked: a RAM segment from 0080h on
# the store: places and rows as round 4's (STKEY's index / 16: A's rows 28-95 and 112-126, then B's 18-119). A's second group and B's first 128
# places stay empty: the boss's patterns stand in A's rows 112-126, the scenery of his place in B's rows 18-25
KA, KA2, KB2, KB1, KEND = 0, 1088, 1328, 1456, 2960
FLASH = (0x02, 0x08, 0x0F, 0x1C, 0x1D, 0x1F, 0x2B)                        # what flashes on this map (the boss has his own way)
# ENTAB's numbers that round 7 never asks for: records stand there (types $03 to $06, $09, $29; $12 and $13's; round 5's gap; behind the fireball's)
HOLES = ((738, 900), (1550, 1880), (1934, 2276), (2708, 2780), (2924, 2945), (2970, 3077), (3278, 3358))
HEAD_MOST = 40700                               # v9mt.py puts the scenes' table behind it (240 B for three) in those same five banks
SC_B1 = 9                                       # a scene's record: its first byte of bank 1's four entries


def own_words(rec_keys, place, bk):
    """The records' bytes: a count, then the piece's word (its place in the store, its bank, MXC06's flash) and its offsets."""
    bits = {0: 0x5000, 1: 0x4000, 2: 0, 3: 0x1000}
    out = []
    for r, ks in zip(bk.recs, rec_keys):
        b = bytearray([len(r)])
        for (px, bank, fl, ox, oy), k in zip(r, ks):
            assert -128 <= ox < 128 and -128 <= oy < 128, (ox, oy)
            b += struct.pack("<Hbb", place[k] | bits[bank] | (0x2000 if fl else 0), ox, oy)
        out.append(bytes(b))
    return out


def flash_maps(bk):
    """The hit flash by remap: for each bank, each pen's green (the arcade's palette 15 in bank 2's 7, 8, 12), voted by the pixels that the
    flashing objects show on this map, each type by its share. Bank 1 has two: four of its entries change with the last scene (the sniper's
    before, the robots' then). Returns the four maps, bank 1's for the last scene, and what part of each type's pixels gets another green than
    the arcade's."""
    cells, n = J.cells(), len(J.cells())
    use = [collections.defaultdict(lambda: np.zeros((len(bk.bank_of), 16))) for _ in (0, 1)]
    for name in C.runs():
        run = J.Run(name)
        for t in sorted(run.ticks)[::3]:
            if t not in run.own or t not in run.trace:
                continue
            tr, last = run.trace[t], int(run.ticks[t][0] >= B0.CUTS[-1])
            for code, pal, fx, fy, x, y, i, ow in J.spr_cells(run.ticks[t][2], run.own[t][1]):
                q = tr["objs"].get(int(ow[1:])) if ow and ow[0] == "o" else None
                typ = q["type"] if q else "RoboCop" if ow == "r" else None
                if pal != 15 and (typ in FLASH or typ == "RoboCop"):
                    use[last][typ][S.pal_row(code % n, pal, q["type"] if q else None)] += np.bincount(cells[code % n].ravel(), minlength=16)
    g15, light = bk.rows[15], {7: 18, 12: 24, 8: 28}
    votes = np.zeros((2, 4, 16, 16))
    for last in (0, 1):
        for t, u in use[last].items():
            u[:, 0] = 0
            for p in range(len(bk.bank_of)):
                for pen in range(1, 16):
                    if u[p, pen] and bk.bank_of[p] >= 0:
                        votes[last, bk.bank_of[p], bk.rows[p][pen], g15[pen]] += u[p, pen] / u.sum()
    every, banks = votes.sum(0), S.banks_of(bk, 0)
    every = np.concatenate([every, votes[1, 1:2]])                       # (a fifth row: bank 1's for the last scene)
    every[1] = votes[0, 1]
    gm = np.zeros((5, 16), np.int64)
    for b in range(5):
        for e in range(1, 16):
            v = every[b, e] if every[b, e].any() else votes[:, 1 if b == 4 else b, e].sum(0)
            col = bk.last1 if b == 4 else banks[b]
            gm[b, e] = int(v.argmax()) if v.any() else min(light, key=lambda g: abs(light[g] - int(col[e].max())))      # (nobody showed it)
    rep = {}
    for t in {t for u in use for t in u}:
        bad = sum(use[last][t][p, pen] for last in (0, 1) if t in use[last] for p in range(len(bk.bank_of)) for pen in range(1, 16)
                  if use[last][t][p, pen] and gm[4 if last and bk.bank_of[p] == 1 else bk.bank_of[p], bk.rows[p][pen]] != g15[pen])
        rep[t if isinstance(t, str) else f"{t:02X}"] = round(100 * float(bad / sum(use[k][t].sum() for k in (0, 1) if t in use[k])), 1)
    return gm[:4], gm[4], dict(sorted(rep.items()))


def top_map(bk, b1, b2):
    """N7_TMAP: for each of bank 2's entries the one of bank 1, in its colours of the last scene, that shows RoboCop on the HUD's top lines: the
    nearest (CIELAB) to the arcade's colours that he wears there as that entry; round 4's rule for what he does not wear."""
    his, labs = C.pal()[256:272].astype(np.float64), V.lab(V.shown(np.asarray(b1)).astype(np.float64))
    tm = M4.top_map([None, b1, b2])
    for e in range(1, 16):
        pens = [p for p in range(1, 16) if bk.rows[0][p] == e]
        if pens:
            d = sum(np.sqrt(((labs - V.lab(his[p:p + 1])[0]) ** 2).sum(-1)) for p in pens)
            tm[e] = int(d[1:].argmin()) + 1
    return tm


def swap_in():
    """The new folder in the old one's place: whoever reads it finds a whole set."""
    old = C.G7.with_name(C.G7.name + ".old")
    shutil.rmtree(old, ignore_errors=True)
    if C.G7.exists():
        C.G7.rename(old)
    NEW.rename(C.G7)
    shutil.rmtree(old, ignore_errors=True)


def scenes_inc(banksh, banks0, b1s):
    """v9k_scenes.inc: round 5's form with round 4's key; bank 1's four entries by scene in bytes that no code reads."""
    out = ["; build/v9k/r7/v9k_scenes.inc: generated by tools/v9k/om3/mkv9r7.py: round 7's scenes of palette bank 0, in round 4's form; the key is the",
           "; camera's x alone, camxw: " + ", ".join(str(k) for k in (C.CX0,) + B0.CUTS) + ". No entry of bank 0 that changes at a cut is on the screen there. A record's bytes 3-8: the scene's own colours",
           "; of entries 14 and 15 under the HUD's top group, for MID's first run (N7_SC_MID, N7_SC_MIDAT); its entries 14 and 15 are the top group's two,",
           "; for the blank's. Bytes 9-20 (N7_SC_B1): bank 1's entries " + ", ".join(map(str, S.FREE1)) + " in this scene, R, G, B each, for the blank's run of bank 1 (N7_SC_B1AT).",
           "; Bytes 21-34 are never read: 0"]
    for ln in (C.G4 / "v9k_scenes.inc").read_text().splitlines():
        if ": equ " in ln:
            out.append(f"V9_NSCN: equ {len(banks0)}" if ln.startswith("V9_NSCN:") else ln)
    out.append("scn_tab:")
    for kx, b0, bh, b1 in zip((C.CX0,) + B0.CUTS, banks0, banksh, b1s):
        under, four = [int(v) for c in b0[14:16] for v in c], [int(v) for e in S.FREE1 for v in b1[e]]
        rgb = [int(v) for c in bh[1:] for v in c]
        out += [f"        dw {kx}", "        db 0", "        db " + ",".join(map(str, under + four[:10])), "        db " + ",".join(map(str, four[10:] + [0] * 14)),
                "        db " + ",".join(map(str, rgb[:24])), "        db " + ",".join(map(str, rgb[24:]))]
    return "\n".join(out) + "\n"


def main():
    shutil.rmtree(NEW, ignore_errors=True)
    NEW.mkdir(parents=True)
    view = B0.View()
    if "OM3_SEEDS" in os.environ:                                      # bank 0's colours searched again (slow), in START's place
        fit = B0.fit(range(int(os.environ["OM3_SEEDS"])), view, int(os.environ.get("OM3_KICKS", "60")), tune=160)
    else:
        fit = B0.fit(view=view, start=B0.START)
    nw = view.nw                                                        # the walk's scenes; the last set of colours is the boss's place's
    banks0 = fit["banks"][:nw]
    L = LY.build(fit)
    bk = S.build(fit)
    L["covers_at"] = S.add_covers(bk, L["covers"])
    S.place(bk)
    ST.prepare(bk, L)
    b1s = [S.banks_of(bk, s)[1] for s in range(nw)]
    fb = S.banks_of(bk, 0)                                              # 1 to 3: round 4's
    play = HD.Play(bk, fit, L)
    # --- the cells: maps 1's and 2's and rounds 4's and 5's own where equal in any flip, else round 7's own. Of round 5's few come: they are
    # round 7's own here (their stream is not worth a segment of RAM)
    byp, own, own_at = C.C4.by_pixels({k: v for k, v in bk.store.items() if k < C.OWN5}), [], {}

    def key_of(px):
        h = byp.get(px.tobytes()) or own_at.get(px.tobytes())
        if h is None:
            own.append(C.pack(px))
            for q in range(4):
                own_at.setdefault(C.flip(px, q).tobytes(), (C.OWN7 + len(own) - 1, q))
            h = (C.OWN7 + len(own) - 1, 0)
        return 4 * h[0] + h[1]
    rec_keys = [[key_of(p[0]) for p in r] for r in bk.recs]
    # --- the keys' order: how often a copy of one is needed (its record begins to show), the busiest in A, whose copies stay in one half
    need, first = collections.Counter(), {}
    for r, ks in enumerate(rec_keys):
        for k in set(ks):
            need[k] += play.new[r]
            first.setdefault(k, len(first))
    order = sorted(need, key=lambda k: (-need[k], first[k]))
    nA, nB = KA2 - KA, KEND - KB1
    assert len(order) <= nA + nB, (len(order), nA + nB)
    stk = [0xFFFF] * KEND
    for i, k in enumerate(order):
        stk[KA + i if i < nA else KB1 + i - nA] = k
    while stk[-1] == 0xFFFF:
        stk.pop()
    place = {k: i for i, k in enumerate(stk) if k != 0xFFFF}
    in_a = sum(need[k] for k in order[:nA]) / max(1, sum(need.values()))
    recs = own_words(rec_keys, place, bk)
    ent = [0xFFFF if v is None else v for v in bk.ent]
    assert len(ent) <= BANK // 2 and len(recs) <= 2730
    ety = bytearray(4 * 64)
    for t, (at, nf, fl) in bk.ety.items():
        struct.pack_into("<HBB", ety, 4 * t, at, nf, fl)
    # --- the palette, the swaps' runs, the scenes: round 4's head is the base
    m4 = bk.m4
    E4, h4 = m4.E, m4.h
    head = bytearray(h4[:E4["V9_ROBO"]])
    head[E4["V9_PAL"]:E4["V9_PAL"] + 192] = bytes(int(v) for b in [banks0[0]] + [fb[b] for b in (1, 2, 3)] for c in b for v in c)
    E1, h1 = C.equates(C.G1 / "v9k.inc"), (C.G1 / "v9h.bin").read_bytes()
    low1 = M2.runs_of(h1, E1["V9_SW_LOW"], E1["V9_SW_CAR"])
    lows = HD.low(play, NEW, low1, fb, banks0)
    blank = M2.runs_of(h4, E4["V9_SW_BLANK"], E4["V9_SW_MID"])
    top1 = [c for b, e, c in blank if (b, e) == (0, 14)][0]              # the top group's two colours in bank 0's 14 and 15
    assert fit["tops"] == [14, 15] and len(top1) == 2, (fit["tops"], top1)
    banksh = banks0.copy()                                              # the scenes as the blank writes them
    banksh[:, 14:16] = top1
    at, b1at = 1, {}
    for b, e, c in blank:
        if b in (0, 1):
            c[:] = [list(map(int, (banksh[0] if b == 0 else fb[1])[e + i])) for i in range(len(c))]
        if b == 1:
            b1at.update({q: at + 2 + 3 * (q - e) for q in S.FREE1 if e <= q < e + len(c)})
        at += 2 + 3 * len(c)
    d = M2.run_bytes(blank)
    assert len(d) == E4["V9_SW_MID"] - E4["V9_SW_BLANK"] and set(b1at) == set(S.FREE1)
    assert all(list(d[b1at[e]:b1at[e] + 3]) == [int(v) for v in fb[1][e]] for e in S.FREE1)
    head[E4["V9_SW_BLANK"]:E4["V9_SW_MID"]] = d
    n = E4["V9_SW_LOW"] - E4["V9_SW_MID"]
    mid, mid_cost, mid_worn = HD.mid(play, fb[2], banks0[0, 14:16], n)        # (its first run: scene 0's 14 and 15; each scene's are in its record)
    d = M2.run_bytes(mid)
    assert mid[0][:2] == (0, 14)
    assert len(d) <= n, ("MID", len(d), n)
    head[E4["V9_SW_MID"]:E4["V9_SW_LOW"]] = d + bytes(n - len(d))
    M3 = HD.H4 and __import__("m2k3_low")
    d = M3.run_bytes(lows["A"]["runs"])
    head[E4["V9_SW_LOW"]:E4["V9_SW_LOW"] + M3.LOW_MAX] = d + bytes(M3.LOW_MAX - len(d))
    still = M2.run_bytes([(1, 1, [[int(v) for v in fb[1][1]]])])             # (the car needs no band: a write that changes nothing)
    e0, ne = fit["own"]                                                       # the boss's entries: the traffic light's band, line V9_BL_LT
    e1 = e0 - B0.LEAD                                                         # (the run's first entries stay as they are)
    assert e1 > 0 and (fit["banks"][nw - 1:, e1:e0] == fit["flash"][e1:e0]).all()
    runs_b = [M2.run_bytes([(0, e1, [[int(v) for v in c] for c in q[e1:e0 + ne]])]) for q in (fit["banks"][nw], fit["flash"])]
    # His run stands right after the car's, not at round 4's V9_SW_LT: a scene's change (msx/v9k/v9ovf.asm scn_apply, which every round runs) copies
    # nine bytes of the scene's colours to the light's old runs, SWRAM + V9_LT_D1 on, and would write over his there.
    sw_lt, n = E4["V9_SW_CAR"] + len(still), E4["V9_ROBO"] - E4["V9_SW_CAR"]
    d = still + runs_b[0]
    assert E4["V9_BL_LT"] == B0.BAND and len(set(map(len, runs_b))) == 1 and sw_lt + len(runs_b[0]) <= E4["V9_SW_BLANK"] + E4["V9_LT_D1"], (sw_lt, len(d))
    head[E4["V9_SW_CAR"]:E4["V9_ROBO"]] = d + bytes(n - len(d))
    (NEW / "v9k_scenes.inc").write_text(scenes_inc(banksh, banks0, b1s))
    shared = [e for e in range(1, 16) if (banks0[:, e] == banks0[0, e]).all()] or list(range(1, 16))
    rm1 = [0] + [shared[i] for i in M2.near(fb[1][1:], banks0[0][shared])]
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
    assert all(v == 0xFFFF for a, b in HOLES for v in ent[a:b]), "a number of round 7's in a hole"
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
    # --- the cells' pages: round 4's streams 0 to 3 as they are, then round 7's own
    js = {"cells": {}, "patterns": {}, "zx0": {}}
    (NEW / "cells7.bin").write_bytes(b"".join(own))
    pages = []
    for p in range(-(-len(own) // C.PAGE_CELLS)):
        raw = b"".join(own[C.PAGE_CELLS * p:C.PAGE_CELLS * (p + 1)])
        z = C.zx(raw)
        (NEW / f"cells7_{p}.zx0").write_bytes(z)
        pages.append({"file": f"cells7_{p}.zx0", "first": C.OWN7 + C.PAGE_CELLS * p, "cells": len(raw) // 128, "raw": len(raw), "packed": len(z)})
    of4 = {(k >> 2) - C.OWN4 for k in place if C.OWN4 <= k >> 2 < C.OWN5}
    js["cells"] = {"own": len(own), "first_id": C.OWN7, "page_cells": C.PAGE_CELLS, "pages": pages, "round4_cells": len(of4),
                   "round4_pages": {str(p): sum(1 for c in of4 if c // C.PAGE_CELLS == p) for p in range(5)}}
    # --- the layers' patterns: one stream for each piece of VRAM
    B = L["boss"]
    a1, n1 = LY.A_BLOCKS[0]
    a2, n2 = LY.A_BLOCKS[1]
    empty = np.zeros((8, 8), np.uint8)
    bp = B["pats"][1:] + [empty] * (n1 + n2 - len(B["pats"]) + 1)
    pieces = (("front7", L["patF"], [(0, len(L["patF"]))]), ("back7", L["patB"], [(0, len(L["patB"]))]), ("place7", L["patS"], [(LY.B_FIRST, len(L["patS"]))]),
              ("boss7", bp, [(a1, n1), (a2, n2 // 2), (a2 + n2 // 2, n2 - n2 // 2)]))
    for name, pats, blocks in pieces:
        ss, whole, k = [], b"", 0
        for i, (at, n) in enumerate(blocks):
            raw = C.vram_rows(pats[k:k + n])
            z = C.zx(raw)
            assert len(raw) <= RAW and len(z) <= ROOM, (name, i, len(raw), len(z))
            (NEW / f"{name}_{i}.zx0").write_bytes(z)
            ss.append({"file": f"{name}_{i}.zx0", "raw": len(raw), "packed": len(z), "pattern": at, "patterns": n})
            whole, k = whole + raw, k + n
        (NEW / f"{name}.bin").write_bytes(whole)
        js["patterns"][name] = {"patterns": sum(1 for p in pats if name != "boss7" or p.any()), "raw": len(whole), "streams": ss}
    files = {}
    assert len(L["tB"]) <= 256
    assert not L["mF"][:, C.ROWS // 2:].any() and not L["mB"][:, C.ROWS // 2:].any()       # (nothing in the name rows 0-31)
    files["front7map"] = L["mF"][:, :C.ROWS // 2].astype("<u2").tobytes()                  # (2 B a place, round 4's form)
    files["back7map"] = L["mB"][:, :C.ROWS // 2].astype(np.uint8).tobytes()
    for nm, tiles in (("front7", L["tF"]), ("back7", L["tB"])):
        files[f"{nm}tile"] = b"".join(struct.pack("<4H", *q) for q in sorted(tiles, key=tiles.get))
    files["place7n"] = L["nS"].astype("<u2").tobytes()
    files["boss7n"] = b"".join(B["names"][(face, f)].astype("<u2").tobytes() for face in (0, 1) for f in range(1, 9))
    for nm, raw in files.items():
        z = C.zx(raw)
        (NEW / f"{nm}.bin").write_bytes(raw)
        (NEW / f"{nm}.zx0").write_bytes(z)
        js["zx0"][nm] = {"raw": len(raw), "packed": len(z)}
    maps, at_m = bytearray(64), {}                                        # one bank with the tile maps, as round 5's: 64 bytes 0 first
    for nm in ("front7map", "front7tile", "back7map", "back7tile", "place7n"):
        at_m[nm] = len(maps)
        maps += files[nm]
    assert len(maps) <= BANK, len(maps)
    (NEW / "maps7.bin").write_bytes(bytes(maps))
    # --- the includes
    HD.icon_inc(NEW)
    gm, gm_last, gm_rep = flash_maps(bk)
    tm = top_map(bk, b1s[-1], fb[2])
    lab.update(SW_LT=sw_lt, NREC=len(recs), NKEY=len(stk), NSTORE=KEND, NCELL=C.OWN7 + len(own), MAP=5, HPB2=lows["A"]["banks"][0], HPB3=lows["A"]["banks"][1],
               FA_N=js["patterns"]["front7"]["raw"], BA_N=js["patterns"]["back7"]["raw"], FC_C0=C.WX0 // 8, FC_N=C.COLS, BC_C0=C.WX0 // 8, BC_N=LY.BCOLS, BC_I0=C.COLS,
               SCROLL_Y=(C.CY + J.WIN0) & 511, SCROLL_YB=(C.BWY + J.WIN0) & 511, KA1=KA, KA2=KA2, KB2=KB2, KB1=KB1, KA1_N=min(len(order), nA), KA2_N=0, KB2_N=0, KB1_N=max(0, len(order) - nA))
    lab.update({f"RM1_{i}": v for i, v in enumerate(rm1)})
    ov = {f"V9_{k}": v for k, v in lab.items()}
    inc = ["; build/v9k/r7/v9k.inc: generated by tools/v9k/om3/mkv9r7.py: round 7's equates, round 4's with round 7's values"]
    for ln in (C.G4 / "v9k.inc").read_text().splitlines():
        m = M2.re.match(r"^(\w+):\s*equ\b", ln)
        if m and m.group(1) not in ov:
            inc.append(ln)
    inc += [f"{k}: equ {v}" for k, v in ov.items()]
    (NEW / "v9k.inc").write_text("\n".join(inc) + "\n")
    write_objects(bk, L, fit, runs_b, gm, gm_last, gm_rep, tm, at_m, {e: b1at[e] for e in S.FREE1}, E4["V9_SW_MID"] - E4["V9_SW_BLANK"] + 3)
    js.update(keys={"all": len(order), "A": min(len(order), nA), "B": max(0, len(order) - nA), "copies_in_A_pct": round(100 * in_a, 1), "unseen": sum(1 for k in order if not need[k])},
              records=len(recs), entab=len(ent), head=len(v9h), head_banks=-(-len(v9h) // BANK), bank_fill=[len(b) for b in banks],
              types={f"{t:02X}": {"entab": a, "frames": nf, "sets": bk.sets[t]["npv"], "flags": fl} for t, (a, nf, fl) in bk.ety.items()},
              tiles={"front": len(L["tF"]), "back": len(L["tB"])}, flash_wrong_pct=gm_rep, mid=[[b, e, len(c)] for b, e, c in mid], mid_cost=mid_cost, mid_last_worn=mid_worn,
              low={s: {"banks": r["banks"], "writes": [[b, e] for b, e, _ in r["writes"]], "pixels_x_ticks": r["cost"], "least_slack": r["least_slack"]} for s, r in lows.items()},
              boss={"entries": [e0, ne], "band": B0.BAND, "box": [B["w"], B["h"]], "patterns": len(B["pats"]) - 1, "loss_plain_hit": fit["report"]["boss"]},
              covers=[len(c) for c in L["covers"]], maps={"bytes": len(maps), "at": at_m}, holes=[list(h) for h in HOLES], tmap_pieces={str(k): v for k, v in sorted(play.tmap.items())},
              scenes={"keys": [C.CX0, *B0.CUTS], "entries_changed": fit["changes"], "loss": fit["report"]}, named={k: [at, len(bk.named[k])] for k, at in sorted(bk.at_of.items(), key=lambda q: q[1])})
    packed = {"head": len(v9h), "maps": len(maps), "cells": sum(p["packed"] for p in pages), "patterns": sum(s["packed"] for p in js["patterns"].values() for s in p["streams"]),
              "the boss's names": js["zx0"]["boss7n"]["packed"]}
    js["packed"] = dict(packed, streams=sum(v for k, v in packed.items() if k not in ("head", "maps")))
    (NEW / "v9r7.json").write_text(json.dumps(js, indent=1, default=float) + "\n")
    np.savez_compressed(NEW / "fit7.npz", banks=fit["banks"], flash=fit["flash"], own=np.array(fit["own"]), front=fit["A"], back=fit["B"], scen=L["scen"], penmap=bk.rows, bank_of=bk.bank_of,
                        last1=bk.last1, gmap=np.concatenate([gm, gm_last[None]]), boss=np.array([B["pics"][(face, f)] for face in (0, 1) for f in range(1, 9)]))
    swap_in()
    print(f"mkv9r7: {len(recs)} records, ENTAB {len(ent)}, {len(own)} own cells in {len(pages)} pages, {len(of4)} of round 4's {js['cells']['round4_pages']}, {len(order)} keys "
          f"({100 * in_a:.0f} % of the copies from A), head {len(v9h)} B; layer A {len(L['patF'])} patterns, {len(L['tF'])} tiles, layer B {len(L['patB'])}, {len(L['tB'])}, "
          f"the boss's place {len(L['patS'])}, the boss {len(B['pats']) - 1}; maps {len(maps)} B; packed {js['packed']}; LOW's slack {({s: (r['least_slack'], r['cost']) for s, r in lows.items()})}; "
          f"the flash's pixels in another green {gm_rep}")


WHAT = {"SOL": "the solids by type (0-15): crates, pickups, the sniper's rifle (5)", "MARK": "the ITEM marker by step (0-4)", "ROBO3": "RoboCop with weapon 3 under the gun torsos: round 4's rule",
        "BLAST": "the rifle's blast: + torso 0-4, round 4's rule", "SPARK": "a hit's spark: + 1 mirrored in x, + 2 in y",
        "W3": "weapon 3's shot: + 6 x direction + age", "FB": "the fireball: the sniper's (shot 3) and the boss's cannon (shot 8, directions 0 and 8): + 6 x direction + age",
        "FBF": "its flash at the mouth, from the shot's first place, in its first two ticks: + direction", "FBF2": "the same flash in its third and fourth tick: + direction",
        "W2": "weapon 2's shot: + its direction (2 x his aim), from the shot's x, y",
        "ROBOT": "the dome robot $1C: + its frame, 0-8, from the object's x, y", "RFIRE": "the flame over the robot's frame 8, in front of it: + 0-3, from the object's x, y",
        "BOMB": "the robot's bomb (shot 4) in flight: two pictures that change at every tick, from the shot's x, y",
        "TANK1": "the thug $01 with the flamethrower's tank (gun 6): + 2 x (frame - 1) + facing", "TANK2": "the gunman $02 with it: + 2 x (frame - 1) + facing",
        "FLAME": "the flame (shot 6): + 6 x direction (0, 2, 4, 6, 8) + age (0-5), from the shot's x, y", "TURRET": "the turret $1F: + frame - 1 (1-7), from the object's x, y",
        "SHELL": "the turret's shell (shot 5): + direction (0-15), from the shot's x, y", "SPIKE": "the spike $17: + frame - 1 (1-5: its height; frame 0 shows nothing), from the object's x, y",
        "BOX": "the bridge's boxes $1B: + frame - 9 (9-12 the dial, 13-16 the light), from the object's x, y",
        "LOB": "the boss's lob (shot 7): two pictures that change at every tick; + 2 when it flies left (direction 11)",
        "LOBF": "the flash at the lob's mouth, from the shot's first place, y + 2: four pictures of three ticks each; + 4 when it flies left",
        "COVER": "the flights' covering cells, one piece each from its place's top left (n7_cov0, n7_cov1)", "CAR": "the police car by frame (0-3), bank 0: no band of the HUD's kind"}


def write_objects(bk, L, fit, runs_b, gm, gm_last, gm_rep, tm, at_m, b1at, mid_at):
    """v9k7.inc: the objects drawn by code, with their ENTAB numbers and places; the layers', the boss's and the bands' equates."""
    o = ["; build/v9k/r7/v9k7.inc: generated by tools/v9k/om3/mkv9r7.py: round 7's objects drawn by code, in round 4's v9k4.inc's way.",
         "; The numbers that round 4 has too are round 4's own (N7_SOL = M4_SOL ...), weapon 2's and the second flash's round 5's: one code draws them all"]
    for k, at in sorted(bk.at_of.items(), key=lambda q: q[1]):
        if k in WHAT:
            o.append(f"N7_{k}:".ljust(16) + f"equ {at}".ljust(12) + f"; {len(bk.named[k])}: {WHAT[k]}")
    o += [f"N7_EXPL:        equ {bk.ety[0x0E][0]}".ljust(28) + "; the explosion $0E's records (frame f, kind 0, facing 0: + (f - 1) x 6); the bomb's burst is the mirrored one: + 1"]
    B, fr, (e0, ne) = L["boss"], C.front(), fit["own"]
    del fr
    o += ["; --- maps7.bin, one bank: 64 bytes 0, then the two layers as 16 x 16 tiles in round 4's form (the front's map 2 B a place, the back's 1 B; a column",
          "; of 16 places after the other) and the names of the boss's place. Where each begins:"]
    o += [f"N7M_{k}:".ljust(16) + f"equ {at_m[nm]}".ljust(12) + f"; {nm}: {w}" for k, nm, w in (
        ("FMAP", "front7map", "96 columns of 16 places, 2 B each: world x 256, y 256 on"), ("FTILE", "front7tile", f"{len(L['tF'])} tiles, 8 B each"),
        ("BMAP", "back7map", "36 columns of 16 places, 1 B each: the back's x 256, y 256 on"), ("BTILE", "back7tile", f"{len(L['tB'])} tiles, 8 B each"),
        ("PLACE", "place7n", "the boss's place: 27 rows of 32 names, whole (N7B_FIRST counted in)"))]
    o += ["N7_FROW0:       equ 32".ljust(28) + "; the name row of the front map's first row, world y 256", "N7_BROW0:       equ 32".ljust(28) + "; the back map's (round 4's stands at 0). Rows 0-31 are empty in both layers",
          f"N7_FTILES:      equ {len(L['tF'])}", f"N7_BTILES:      equ {len(L['tB'])}"]
    o += ["; --- the boss's place (camera x 1536): layer B shows its scenery, front over back, from name rows of its own; layer A nothing but the boss",
          f"N7B_FIRST:      equ {LY.B_FIRST}".ljust(28) + "; the scenery's first pattern in layer B's half (rows 18-20)",
          "N7B_ROW:        equ 0".ljust(28) + "; its first name row, its column 0 at the window's left edge: layer B's x scroll 0",
          f"N7B_SCRY:       equ {C.CY + J.WIN0 - LY.AY}".ljust(28) + "; and its y scroll: the window's line 0 is the fifth line of row 0"]
    o += ["; --- the boss in layer A: boss7n.bin holds his pictures' names, 15 rows of 14 (2 B each, 0 empty): + N7_BNB x (8 x facing + frame - 1).",
          "; The box's top left stands at his place + n7_bdx, + n7_bdy (the same order). His patterns: boss7_0 to N7_BPAT0 on, boss7_1 and boss7_2 one after the",
          "; other from N7_BPAT1 on",
          f"N7_BW:          equ {B['w']}", f"N7_BH:          equ {B['h']}", f"N7_BNB:         equ {2 * B['w'] * B['h']}", f"N7_BPAT0:       equ {LY.A_BLOCKS[0][0]}", f"N7_BPAT1:       equ {LY.A_BLOCKS[1][0]}",
          "n7_bdx:         db " + ",".join(str(B["at"][(face, f)][0]) for face in (0, 1) for f in range(1, 9)), "n7_bdy:         db " + ",".join(str(B["at"][(face, f)][1]) for face in (0, 1) for f in range(1, 9))]
    o += [f"; --- his colours: bank 0's entries {e0} to {e0 + ne - 1} below the window's line {B0.BAND}, his alone there: the run of the traffic light's band (V9_BL_LT, V9_SW_LT: the",
          "; head holds the plain one, round 7's V9_SW_LT), on from the blank that switches the layers to the end of the round. A hit: n7_bgreen's bytes in the run's place,",
          "; all of him turns green and nothing else does. (a count, a run's register and length, then R, G, B of each)",
          f"; Entry {e0} is his from line {B0.his_from(e0, e0)} on, entry {e0 + ne - 1} from line {B0.his_from(e0 + ne - 1, e0)}; his first line is {B0.BOSS_TOP}. The run's first {B0.LEAD} entries, {e0 - B0.LEAD} to {e0 - 1}, are written as they are,",
          "; to put his later: the far building beside him keeps its blue as low as it can",
          f"N7_BENT:        equ {e0}", f"N7_BENTN:       equ {ne}", f"N7_BRUNN:       equ {len(runs_b[0])}",
          "n7_bplain:      db " + ",".join(str(v) for v in runs_b[0]), "n7_bgreen:      db " + ",".join(str(v) for v in runs_b[1])]
    o += ["; --- the flights' covering cells by flight: their count, then (dw world x, y, number): to be drawn over whoever stands behind the flight",
          "; (everybody but the explosions, which go by their slot against the flight's), those that a piece of somebody touches"]
    for k, cs in enumerate(L["covers_at"]):
        o.append(f"n7_cov{k}:         db {len(cs)}")
        o += [f"        dw {x},{y},N7_COVER+{i}" for x, y, i in cs]
    o += ["; --- the hit flash by remap: each bank's pen to palette 15's green (bank 2's 7, 8, 12); bank 0's for the turrets",
          "; (pixels that get another of the three greens than the arcade's, %: " + ", ".join(f"{k} {v}" for k, v in gm_rep.items()) + ")"]
    for b in range(4):
        o.append(f"N7_GMAP{b}:  db " + ", ".join(str(int(v)) for v in gm[b]))
    o += [f"; bank 1's in the last scene (camera x {B0.CUTS[-1]} on), whose entries " + ", ".join(map(str, S.FREE1)) + " are the robots' and not the sniper's any more:",
          "N7_GMAP1L: db " + ", ".join(str(int(v)) for v in gm_last)]
    o += ["; RoboCop on the HUD's top lines (his jumps on the bridge): round 4's M4_TMAP rule: a piece of his in bank 2 whose first line on the window is",
          "; under N7_TMAP_Y, not in the green: its cell through this map, shown with bank 1. It holds in the last scene (camera x 800 on), the only one with",
          "; a place for him so high",
          f"N7_TMAP_Y:      equ {HD.TMAP_Y}", "N7_TMAP:   db " + ", ".join(map(str, tm)),
          f"N7_BL_MID:      equ {HD.H4.MID_LINE}".ljust(28) + "; MID's line (round 4's): its entry k in force from line 33 + k",
          "; --- at a scene's change, from its record (v9k_scenes.inc): the six bytes from N7_SC_MID on go to SWRAM + N7_SC_MIDAT (entries 14 and 15 under the",
          "; HUD's top group: the colours of MID's first run); bank 1's entries " + ", ".join(map(str, S.FREE1)) + ", three bytes each from N7_SC_B1 on, go to SWRAM + the four of n7_sc_b1at",
          "N7_SC_MID:      equ 3", f"N7_SC_MIDAT:    equ {mid_at}", f"N7_SC_B1:       equ {SC_B1}", f"N7_SC_B1N:      equ {len(S.FREE1)}",
          "n7_sc_b1at:     db " + ",".join(str(b1at[e]) for e in S.FREE1)]
    (NEW / "v9k7.inc").write_text("\n".join(o) + "\n")


if __name__ == "__main__":
    main()
