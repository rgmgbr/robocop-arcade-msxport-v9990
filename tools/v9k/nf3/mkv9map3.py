#!/usr/bin/env python3
"""mkv9map3.py (step nf3): the arcade's round 5, the narcotics factory (the code's map 3), as the V9990's data: build/v9k/game3
(make -f Makefile -f tools/v9k/map3pic.mk v9game3). Every file's bytes: build/archive/nf3/format.md, which says what differs from round 4's.

    mkv9map3.py            (~/.venvs/msxports python; $NF3_OUT: another folder; $NF3_SEEDS, $NF3_KICKS: the colour fit's starts and kicks)

The pieces: nf3_bank0.py (palette bank 0 by scene), nf3_layers.py (patterns, names, tile maps, the crane's cab), nf3_sprites.py (the records,
round 4's where the arcade's are), nf3_hud.py (the HUD's lines), nf3_car.py (the police car). This file puts the cells, the keys, the tables
and the head together in round 4's forms (tools/v9k/jy3/mkv9map4.py)."""
import collections
import json
import os
import shutil
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nf3com as C  # noqa: E402
import nf3_bank0 as B0  # noqa: E402
import nf3_car as CAR  # noqa: E402
import nf3_hud as HD  # noqa: E402
import nf3_layers as LY  # noqa: E402
import nf3_sprites as S  # noqa: E402
import nf3_state as ST  # noqa: E402
sys.path.insert(0, str(C.ROOT / "tools/v9k/m2d"))
import mkv9map2 as M2  # noqa: E402
import mkv9map4 as M4  # noqa: E402

V, J, BANK = C.V, C.J, C.BANK
NEW = C.G3.with_name(C.G3.name + ".new")        # everything is written here; the folder takes its name once it is whole
MT_AT = M4.MT_AT
ROOM = 16384                                    # a stream's most, packed: the ROM's window
# the store: places and rows as round 4's (STKEY's index / 16: A's rows 28-95 and 112-126, then B's 18-119); B's first 128 places stay empty,
# for rows 18-25 are the windows' here (docs/V9990_ROUND5_PLAN.md, 3.4)
KA, KB2, KB1, KEND = 0, 1328, 1456, 2960
KA2 = 1104                                      # (round 4's second group of A: here one with the first)
OWN5 = C.OWN4 + 5 * C.PAGE_CELLS                # round 5's first own cell: round 4's are 4096-4722, in pages 0 to 4
FLASH = (0x03, 0x09, 0x0F, 0x11, 0x13, 0x1D, 0x2B)                      # what flashes on this map, the cab apart
VOTE = tuple(t for t in FLASH if t not in (0x11, 0x13))                  # whose greens decide an entry's: the men's. But the entries that are most of
#                                                                        the clamps or of the bar (GREY of them) get the green that is least far
#                                                                        in lightness from everybody's (bank 1's 6: the middle one)
GREY, LIGHT = 0.2, {7: 18, 12: 24, 8: 28}
# ENTAB's numbers that only round 4 asks for (its arena's; its types $05, $06, $08, $29): records stand there, for the head has five banks
HOLES = ((2970, 3077), (1610, 1934), (2708, 2780))
HEAD_MOST = 40700                               # v9mt.py puts the scenes' table behind it (240 B for three) in those same five banks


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


def flash_maps(bk, runs):
    """The hit flash by remap: for each bank, each pen's green (the arcade's palette 15 in bank 2's 7, 8, 12), voted by the pixels that the
    flashing objects show on this map; and what part of each one's pixels gets another green than the arcade's."""
    cells, n = J.cells(), len(J.cells())
    use = collections.defaultdict(lambda: np.zeros((len(bk.bank_of), 16)))
    for name in C.runs(runs):
        run = J.Run(name)
        for t in sorted(run.ticks)[::3]:
            if t not in run.own or t not in run.trace:
                continue
            tr = run.trace[t]
            for code, pal, fx, fy, x, y, i, ow in J.spr_cells(run.ticks[t][2], run.own[t][1]):
                q = tr["objs"].get(int(ow[1:])) if ow and ow[0] == "o" else None
                typ = q["type"] if q else "RoboCop" if ow == "r" else None
                if pal != 15 and (typ in FLASH or typ == "RoboCop"):
                    use[typ][S.pal_row(code % n, pal, q["type"] if q else None)] += np.bincount(cells[code % n].ravel(), minlength=16)
    g15 = bk.rows[15]
    votes, every, things = np.zeros((4, 16, 16)), np.zeros((4, 16, 16)), np.zeros((4, 16))
    for t, u in use.items():
        u[:, 0] = 0
        for p in range(len(bk.bank_of)):
            for pen in range(1, 16):
                if u[p, pen] and bk.bank_of[p] >= 0:
                    part = u[p, pen] / u.sum()
                    every[bk.bank_of[p], bk.rows[p][pen], g15[pen]] += part
                    if t in VOTE or t == "RoboCop":
                        votes[bk.bank_of[p], bk.rows[p][pen], g15[pen]] += part
                    else:
                        things[bk.bank_of[p], bk.rows[p][pen]] += part
    gm = np.zeros((4, 16), np.int64)
    banks = S.banks_of(bk.m4)
    for b in range(4):
        for e in range(1, 16):
            gm[b, e] = int(votes[b, e].argmax()) if votes[b, e].any() else min(LIGHT, key=lambda g: abs(LIGHT[g] - int(banks[b][e].max())))      # (nobody showed it)
            if things[b, e] > GREY:
                gm[b, e] = min(LIGHT, key=lambda g: sum(every[b, e, h] * (LIGHT[g] - LIGHT[h]) ** 2 for h in LIGHT))
    rep = {}
    for t, u in use.items():
        bad = sum(u[p, pen] for p in range(len(bk.bank_of)) for pen in range(1, 16) if u[p, pen] and gm[bk.bank_of[p], bk.rows[p][pen]] != g15[pen])
        rep[t if isinstance(t, str) else f"{t:02X}"] = round(100 * float(bad / u.sum()), 1)
    return gm, rep


def top_map(bk, fb):
    """N3_TMAP: for each of bank 2's entries the one of bank 1 that shows RoboCop on the HUD's top lines: the nearest (CIELAB) to the arcade's
    colours that he wears there as that entry; round 4's rule for what he does not wear."""
    his, labs = C.pal()[256:272].astype(np.float64), C.V.lab(C.V.shown(np.asarray(fb[1])).astype(np.float64))
    tm = M4.top_map(fb)
    for e in range(1, 16):
        pens = [p for p in range(1, 16) if bk.rows[0][p] == e]
        if pens:
            d = sum(np.sqrt(((labs - C.V.lab(his[p:p + 1])[0]) ** 2).sum(-1)) for p in pens)
            tm[e] = int(d[1:].argmin()) + 1
    return tm


def swap_in():
    """The new folder in the old one's place: whoever reads it finds a whole set."""
    old = C.G3.with_name(C.G3.name + ".old")
    shutil.rmtree(old, ignore_errors=True)
    if C.G3.exists():
        C.G3.rename(old)
    NEW.rename(C.G3)
    shutil.rmtree(old, ignore_errors=True)


def main():
    shutil.rmtree(NEW, ignore_errors=True)
    NEW.mkdir(parents=True)
    view = B0.View()
    if "NF3_SEEDS" in os.environ:                                      # bank 0's colours searched again (slow), in START's place
        fit = B0.fit(range(int(os.environ["NF3_SEEDS"])), view, int(os.environ.get("NF3_KICKS", "80")))
    else:
        fit = B0.fit(view=view, start=B0.START)
    banks0 = fit["banks"]
    green = np.load(C.G4 / "fit4.npz")["penmap"][15]
    L = LY.build(fit, green)
    bk = S.build(fit)
    fb = S.banks_of(bk.m4)                                              # 1 to 3: round 4's, with his navy in bank 1
    play = HD.Play(bk, fit)
    car = CAR.build(bk.m4, play.start)
    S.add_car(bk, car)
    # --- the cells: maps 1's and 2's and round 4's own where equal in any flip, else round 5's own
    byp, own, own_at = C.C4.by_pixels(bk.store), [], {}

    def key_of(px):
        h = byp.get(px.tobytes()) or own_at.get(px.tobytes())
        if h is None:
            own.append(C.pack(px))
            for q in range(4):
                own_at.setdefault(C.flip(px, q).tobytes(), (OWN5 + len(own) - 1, q))
            h = (OWN5 + len(own) - 1, 0)
        return 4 * h[0] + h[1]
    rec_keys = [[key_of(p[0]) for p in r] for r in bk.recs]
    # --- the keys' order: how often a copy of one is needed (its record begins to show), the busiest in A, whose copies stay in one half
    need, first = collections.Counter(), {}
    for r, ks in enumerate(rec_keys):
        for k in set(ks):
            need[k] += play.new[r]
            first.setdefault(k, len(first))
    order = sorted(need, key=lambda k: (-need[k], first[k]))
    nA, nB = KB2 - KA, KEND - KB1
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
    for b, e, c in blank:
        if b in (0, 1):                                                  # (bank 0's scene; bank 1 as round 5 has it)
            c[:] = [list(map(int, (banksh[0] if b == 0 else fb[1])[e + i])) for i in range(len(c))]
    d = M2.run_bytes(blank)
    assert len(d) == E4["V9_SW_MID"] - E4["V9_SW_BLANK"]
    head[E4["V9_SW_BLANK"]:E4["V9_SW_MID"]] = d
    n = E4["V9_SW_LOW"] - E4["V9_SW_MID"]
    mid, mid_cost, mid_worn = HD.mid(play, fb[2], banks0[0, 14:16], n)        # (its first run: scene 0's 14 and 15; each scene's are in its record)
    d = M2.run_bytes(mid)
    assert mid[0][:2] == (0, 14)
    assert len(d) <= n, ("MID", len(d), n)
    head[E4["V9_SW_MID"]:E4["V9_SW_LOW"]] = d + bytes(n - len(d))
    M3 = HD.M3
    d = M3.run_bytes(lows["F"]["runs"])
    head[E4["V9_SW_LOW"]:E4["V9_SW_LOW"] + M3.LOW_MAX] = d + bytes(M3.LOW_MAX - len(d))
    d, n = M2.run_bytes(car["runs"]), E4["V9_SW_LT"] - E4["V9_SW_CAR"]
    assert len(d) <= n, ("the car's run", len(d), n)
    head[E4["V9_SW_CAR"]:E4["V9_SW_CAR"] + n] = d + bytes(n - len(d))
    keys = [(C.CX0, 255), (C.CX0, (B0.Y1 - C.CY0) // 4), (B0.X2, 255)]
    assert len(keys) == len(banks0)
    scl = ["; build/v9k/game3/v9k_scenes.inc: generated by tools/v9k/nf3/mkv9map3.py: round 5's scenes of palette bank 0, in round 4's form but for",
           "; the key, which has the camera's height too: dw x, db y: the scene is the LAST one with camxw >= x and (camyw - 292) / 4 < y (255: at any",
           "; height). Scene 0 the floors, 1 the top floor with its sky, 2 the roof. No entry that changes at a cut is on the screen there. A record's",
           "; bytes 3-8: the scene's own colours of entries 14 and 15 under the HUD's top group, for MID's first run (N3_SC_MID, N3_SC_MIDAT); its",
           "; entries 14 and 15 are the top group's two, for the blank's. Bytes 9-34 (rounds 1's and 2's maps) are never read: 0"]
    for ln in (C.G4 / "v9k_scenes.inc").read_text().splitlines():
        if ": equ " in ln:
            scl.append(f"V9_NSCN: equ {len(banks0)}" if ln.startswith("V9_NSCN:") else ln)
    scl.append("scn_tab:")
    for (kx, ky), b0, bh in zip(keys, banks0, banksh):
        under = [int(v) for c in b0[14:16] for v in c]
        rgb = [int(v) for c in bh[1:] for v in c]
        scl += [f"        dw {kx}", f"        db {ky}", "        db " + ",".join(map(str, under + [0] * 10)), "        db " + ",".join(["0"] * 16),
                "        db " + ",".join(map(str, rgb[:24])), "        db " + ",".join(map(str, rgb[24:]))]
    (NEW / "v9k_scenes.inc").write_text("\n".join(scl) + "\n")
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
    assert all(v == 0xFFFF for a, b in HOLES for v in ent[a:b]), "a number of round 5's in a hole"
    for rb in recs:
        hole = next((h for h in holes if h[0] + len(rb) <= h[1]), None)  # first the numbers of ENTAB that only round 4 asks for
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
    # --- the cells' pages: round 4's streams 0 to 3 (or 4) as they are, then round 5's own
    js = {"cells": {}, "patterns": {}, "zx0": {}}
    (NEW / "cells3.bin").write_bytes(b"".join(own))
    pages = []
    for p in range(-(-len(own) // C.PAGE_CELLS)):
        raw = b"".join(own[C.PAGE_CELLS * p:C.PAGE_CELLS * (p + 1)])
        z = C.zx(raw)
        (NEW / f"cells3_{p}.zx0").write_bytes(z)
        pages.append({"file": f"cells3_{p}.zx0", "first": OWN5 + C.PAGE_CELLS * p, "cells": len(raw) // 128, "raw": len(raw), "packed": len(z)})
    of4 = collections.Counter((k >> 2) - C.OWN4 for k in place if C.OWN4 <= k >> 2 < OWN5)
    js["cells"] = {"own": len(own), "first_id": OWN5, "page_cells": C.PAGE_CELLS, "pages": pages, "round4_cells": len(of4),
                   "round4_pages": {str(p): sum(1 for c in of4 if c // C.PAGE_CELLS == p) for p in range(5)}}
    # --- the layers
    for name, pats in (("front3", L["patA"]), ("back3", L["patB"])):
        raw = C.vram_rows(pats)
        (NEW / f"{name}.bin").write_bytes(raw)
        ss = []
        for i, (z, n) in enumerate(C.streams(raw, ROOM)):
            (NEW / f"{name}_{i}.zx0").write_bytes(z)
            ss.append({"file": f"{name}_{i}.zx0", "raw": n, "packed": len(z)})
        js["patterns"][name] = {"patterns": len(pats), "raw": len(raw), "streams": ss}
    files = {}
    for nm, tiles, m in (("front3", L["tA"], L["mA"]), ("back3", L["tB"], L["mB"])):
        files[f"{nm}map"] = m.astype(np.uint8).tobytes()
        files[f"{nm}tile"] = b"".join(struct.pack("<4H", *q) for q in sorted(tiles, key=tiles.get))
    files["cab3"] = np.stack([L["cab"], L["cabg"]]).astype("<u2").tobytes()
    for nm, raw in files.items():
        z = C.zx(raw)
        (NEW / f"{nm}.bin").write_bytes(raw)
        (NEW / f"{nm}.zx0").write_bytes(z)
        js["zx0"][nm] = {"raw": len(raw), "packed": len(z)}
    # --- the includes
    HD.icon_inc(NEW)
    gm, gm_rep = flash_maps(bk, None)
    tm = top_map(bk, fb)
    # (EQ1: the Y scrolls of the set-up within the 9 bits that P1 uses, as map 1's and as the play's own: docs/HW_V9990.md rule 8)
    lab.update(NREC=len(recs), NKEY=len(stk), NSTORE=KEND, NCELL=OWN5 + len(own), MAP=3, HPB2=lows["F"]["banks"][0], HPB3=lows["F"]["banks"][1],
               FA_N=js["patterns"]["front3"]["raw"], BA_N=js["patterns"]["back3"]["raw"], FC_C0=C.WX0 // 8, FC_N=C.COLS, BC_C0=C.WX0 // 8, BC_N=C.COLS, BC_I0=C.COLS,
               SCROLL_Y=(C.CY1 - 16 + 36) & 511, SCROLL_YB=(C.CY1 - 16 + 36) & 511, KA1=KA, KA2=KA2, KB2=KB2, KB1=KB1, KA1_N=min(len(order), KA2), KA2_N=min(len(order), nA) - KA2,
               KB2_N=0, KB1_N=max(0, len(order) - nA))
    lab.update({f"RM1_{i}": v for i, v in enumerate(rm1)})
    ov = {f"V9_{k}": v for k, v in lab.items()}
    inc = ["; build/v9k/game3/v9k.inc: generated by tools/v9k/nf3/mkv9map3.py: round 5's equates, round 4's with round 5's values"]
    for ln in (C.G4 / "v9k.inc").read_text().splitlines():
        m = M2.re.match(r"^(\w+):\s*equ\b", ln)
        if m and m.group(1) not in ov:
            inc.append(ln)
    inc += [f"{k}: equ {v}" for k, v in ov.items()]
    (NEW / "v9k.inc").write_text("\n".join(inc) + "\n")
    write_objects(bk, L, gm, gm_rep, tm, HD.TMAP_Y, E4["V9_SW_MID"] - E4["V9_SW_BLANK"] + 3)
    js.update(keys={"all": len(order), "A": min(len(order), nA), "B": max(0, len(order) - nA), "copies_in_A_pct": round(100 * in_a, 1), "unseen": sum(1 for k in order if not need[k])},
              records=len(recs), entab=len(ent), head=len(v9h), head_banks=-(-len(v9h) // BANK), bank_fill=[len(b) for b in banks],
              types={f"{t:02X}": {"entab": a, "frames": nf, "sets": bk.sets[t]["npv"], "flags": fl} for t, (a, nf, fl) in bk.ety.items()},
              tiles={"front": len(L["tA"]), "back": len(L["tB"])}, flights_patterns=L["n_flights"], flash_wrong_pct=gm_rep, mid=[[b, e, len(c)] for b, e, c in mid], mid_cost=mid_cost, mid_last_worn=mid_worn,
              low={s: {"banks": r["banks"], "writes": [[b, e] for b, e, _ in r["writes"]], "pixels_x_ticks": r["cost"], "least_slack": r["least_slack"]} for s, r in lows.items()},
              car={"swapped": car["swapped"], "loss": car["loss"]}, holes=[list(h) for h in HOLES], scenes_n=len(keys), scenes={"keys": keys, "entries_changed": fit["changes"], "loss": fit["report"], "joined": str(fit["joined"])},
              named={k: [at, len(bk.named[k])] for k, at in sorted(bk.at_of.items(), key=lambda q: q[1])})
    packed = {"head": len(v9h), "cells": sum(p["packed"] for p in pages), "patterns": sum(s["packed"] for p in js["patterns"].values() for s in p["streams"]),
              "maps": sum(z["packed"] for z in js["zx0"].values())}
    js["packed"] = dict(packed, all=sum(packed.values()))
    (NEW / "v9game3.json").write_text(json.dumps(js, indent=1, default=float) + "\n")
    np.savez_compressed(NEW / "fit3.npz", banks=banks0, front=fit["A"], back=fit["B"], penmap=bk.rows, bank_of=bk.bank_of, cab=L["cab_img"], cab_green=L["cab_green"], cab_pal=L["cab_pal"],
                        car_keys=np.array(sorted(car["cells"])), car_cells=np.array([np.where(car["cells"][k] > 0, 16 * car["bank"] + car["cells"][k], 0) for k in sorted(car["cells"])]))
    swap_in()
    print(f"mkv9map3: {len(recs)} records, ENTAB {len(ent)}, {len(own)} own cells in {len(pages)} pages, {len(of4)} of round 4's, {len(order)} keys ({100 * in_a:.0f} % of the copies from A), "
          f"head {len(v9h)} B; layer A {len(L['patA'])} patterns (the flights' {L['n_flights']}), {len(L['tA'])} tiles, layer B {len(L['patB'])}, {len(L['tB'])}; "
          f"packed {js['packed']}; LOW's slack {({s: r['least_slack'] for s, r in lows.items()})}; loss {fit['report']['scenes']}; the flash's pixels in another green {gm_rep}")


WHAT = {"SOL": "the solids by type (0-15)", "HELP": "the HELP bubble: the hostage's x, y", "MARK": "the ITEM marker by step (0-4)",
        "HELD": "RoboCop held by the clamps: round 4's: + 2 x torso (0-2) + step, crouching + 6 + torso", "ROBO3": "RoboCop with weapon 3 under the gun torsos: round 4's rule",
        "BLAST": "the rifle's blast: + torso 0-4, round 4's rule", "SPARK": "a hit's spark: + 1 mirrored in x, + 2 in y", "SLAB": "the slab $12: 48 x 14, the object's x, y",
        "W3": "weapon 3's shot: + 6 x direction + age", "FB": "the sniper's fireball: + 6 x the projectile's direction + age", "FBF": "its flash at the rifle's mouth: + direction",
        "W2": "weapon 2's shot: + its direction (2 x his aim): from the shot's x, y (the weapon is in a crate of the second floor)",
        "FBF2": "the sniper's flash in its third and fourth tick (N3_FBF in the first two): + direction",
        "CLAMP": "the clamps $13: + 2 x facing + frame - 1 (frame 1 open, 2 shut): from the object's x, y; list 4, in front of everybody and of the flights",
        "BAR": "the bar $11: + frame - 1 (its frame is its length, 1-5): from the object's x, y", "BALL": "the crane's ball $14, 32 x 32: from the object's x, y",
        "LINK": "one link of its chain, from the link's own place (the arcade's 16 x 16 cell's top left): in front of the ball, the last one drawn in front"}


def write_objects(bk, L, gm, gm_rep, tm, tmap_y, mid_at):
    """v9k3.inc: the objects drawn by code, with their ENTAB numbers and places."""
    o = ["; build/v9k/game3/v9k3.inc: generated by tools/v9k/nf3/mkv9map3.py: round 5's objects drawn by code, in round 4's v9k4.inc's way.",
         "; The numbers that round 4 has too are round 4's own (N3_SOL = M4_SOL ...): one code can draw both rounds' solids, shots, hostages"]
    for k, at in sorted(bk.at_of.items(), key=lambda q: q[1]):
        if k in WHAT:
            o.append(f"N3_{k}:".ljust(16) + f"equ {at}".ljust(12) + f"; {len(bk.named[k])}: {WHAT[k]}")
    o += [f"N3_EXPL:        equ {bk.ety[0x0E][0]}".ljust(28) + "; the explosion $0E's records (frame f, kind 0, facing 0: + (f - 1) x 6)",
          f"N3_CAR:         equ {bk.at_of['CAR']}".ljust(28) + "; the police car by frame (0-3), its own cells in bank 1, V9_SW_CAR's entries"]
    o += ["; --- the layers: both maps are 96 columns of 32 tiles, 1 B a tile, from world x 256, in the name table's own order: tile row r = name",
          "; rows 2r and 2r + 1. A column holds the world's y 512-1023 for x < 1024 and y 256-767 from there on (name row = y / 8 modulo 64)",
          "N3_FROW0:       equ 0", "N3_BROW0:       equ 0", f"N3_FTILES:      equ {len(L['tA'])}".ljust(28) + "; front3tile.bin's tiles (8 B each)", f"N3_BTILES:      equ {len(L['tB'])}",
          f"N3_XHIGH:       equ {C.X_HIGH}".ljust(28) + "; the first x of the upper half"]
    c, nc, r, nr = L["late_at"]
    o += ["; --- the broken flight: the arcade spawns it two floors up (its trigger: the window's right edge on x 639), and on the floor y 880, whose",
          "; window reaches its lower end (lines 0-27, for some 4 seconds), it is not there. front3map.bin has it like the others: shown from the start if",
          "; nothing is done. To follow the arcade: these tiles of the map at 0 from the round's start, and back (n3_late) the first time that the camera's",
          "; x is N3_LATE_X or more with its y N3_LATE_Y or less (their columns in the ring are then written again)",
          f"N3_LATE_X:      equ {C.LATE_CAM[0]}", f"N3_LATE_Y:      equ {C.LATE_CAM[1]}".ljust(28) + "; (the arcade's camera y: 512 on the floors y 752 and 624)",
          f"N3_LATE_C:      equ {c}".ljust(28) + "; the first column of tiles of the map", f"N3_LATE_CN:     equ {nc}".ljust(28) + "; columns",
          f"N3_LATE_R:      equ {r}".ljust(28) + "; the first tile row, in the map's own order", f"N3_LATE_RN:     equ {nr}".ljust(28) + "; rows",
          "n3_late:                        ; its tiles, a column a line"] + ["        db " + ", ".join(str(int(v)) for v in q) for q in L["late"]]
    o += ["; --- the crane's cab $16 in layer A (cab3.bin: 14 rows of 12 names in its colours, bank 0's; then the same in the hit flash's greens, shown",
          "; through BANK 2: R#13). Its top left is the object's place + (N3_CAB_DX, N3_CAB_DY)",
          f"N3_CAB_W:       equ {LY.CAB_W // 8}".ljust(28) + "; names a row", f"N3_CAB_H:       equ {LY.CAB_H // 8}".ljust(28) + "; rows",
          f"N3_CAB_DX:      equ {LY.CAB_X}", f"N3_CAB_DY:      equ {LY.CAB_Y}", f"N3_CAB_GRN:     equ {2 * L['cab'].size}".ljust(28) + "; the green names' offset in cab3.bin",
          f"N3_CAB_PAT:     equ {L['n_flights']}".ljust(28) + "; the cab's first pattern in layer A's"]
    o += ["; --- the hit flash by remap: each bank's pen to palette 15's green (bank 2's 7, 8, 12)",
          "; (pixels that get another of the three greens than the arcade's, %: " + ", ".join(f"{k} {v}" for k, v in gm_rep.items()) + ")"]
    for b in range(4):
        o.append(f"N3_GMAP{b}:  db " + ", ".join(str(int(v)) for v in gm[b]))
    o += ["; RoboCop on the HUD's top lines (each flight takes him up there before the camera follows): round 4's M4_TMAP rule: a piece of his in bank 2",
          "; whose first line on the window is under N3_TMAP_Y, not in the green: its cell through this map, shown with bank 1",
          f"N3_TMAP_Y:      equ {tmap_y}", "N3_TMAP:   db " + ", ".join(map(str, tm)),
          f"N3_BL_MID:      equ {HD.H4.MID_LINE}".ljust(28) + "; MID's line (round 4's): its entry k in force from line 33 + k",
          "; --- bank 0's entries 14 and 15 under the HUD's top group are the scene's own: at a scene's change its record's six bytes from N3_SC_MID on",
          "; go to SWRAM + N3_SC_MIDAT (the colours of MID's first run). At any time in that tick: nothing on the screen wears them at a cut",
          "N3_SC_MID:      equ 3", f"N3_SC_MIDAT:    equ {mid_at}"]
    o += ["; --- POWER's bar under 8 points is red: the LOW run N3LOW_RED in place of the stretch F's (n3low.inc)"]
    (NEW / "v9k3.inc").write_text("\n".join(o) + "\n")


if __name__ == "__main__":
    main()
