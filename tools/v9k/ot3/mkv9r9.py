#!/usr/bin/env python3
"""mkv9r9.py (step ot3): the arcade's round 9, the OMNI tower (the code's map 7), as the V9990's data: build/v9k/r9
(make -f Makefile -f tools/v9k/r9pic.mk v9r9). Every file's bytes: build/archive/ot3/format.md, which says what differs from round 8's.

    mkv9r9.py              (~/.venvs/msxports python; $OT3_OUT: another folder)

The pieces: ot3_bank0.py (palette bank 0), ot3_layers.py (the scenery's patterns, tiles and names), ot3_robot.py ($25), ot3_sprites.py (round 8's records and
this round's behind them), ot3_hud.py (the bottom HUD group's lines). This file puts them into round 8's forms (tools/v9k/oc3/mkv9r8.py).

The head is round 8's five banks as they stand (V9H8) and two of this round's own (V9H9, the file v9h.bin here) right behind them, by step ot0's lines: the records,
the index and ENTAB of round 8 are read where they are; the new ones' numbers fall into the new banks by the reader's own sums. STKEY is this round's own, but
every place that a shared record names shows the same dots as on round 8 (the cage's alone are this round's)."""
import collections
import json
import shutil
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ot3com as C  # noqa: E402
import ot3_bank0 as B0  # noqa: E402
import ot3_hud as HD  # noqa: E402
import ot3_layers as LY  # noqa: E402
import ot3_robot as RB  # noqa: E402
import ot3_sprites as S  # noqa: E402
import ot3_state as ST  # noqa: E402
sys.path.insert(0, str(C.ROOT / "tools/v9k/m2d"))
import mkv9map2 as M2  # noqa: E402
import mkv9r7 as M7  # noqa: E402
import mkv9r8 as M8  # noqa: E402
import v9mt  # noqa: E402

V, J, BANK = C.V, C.J, C.BANK
S8 = S.S8
NEW = C.G9.with_name(C.G9.name + ".new")        # everything is written here; the folder takes its name once it is whole
ROOM, RAW = M7.ROOM, M7.RAW
KA, KA2, KB2, KB1, KEND, KA_END = M8.KA, M8.KA2, M8.KB2, M8.KB1, M8.KEND, M8.KA_END        # the store: round 8's places
PAGES = (7, 8, 9)                               # the pages whose cells are taken as they stand (round 7's two, round 8's first); what the others would
#                                                 give is this round's own again: so the loader has one segment free for the scenery's second stream
FLASH = (0x11, 0x1C, 0x1D, 0x1F, 0x27)          # what flashes in this round, but for RoboCop and the big robot (which has its own way)
GIVES_WAY = M8.GIVES_WAY
SCEN_CUT = 384                                  # the scenery's first stream: patterns
MEN_CX = C.MEN_CX                               # the camera's x on the top row from which bank 3 and bank 1's four are the two men's: a scene's cut
SCNCY, = B0.CUTS                                # the shaft's one cut
POWER = (596, 920)                              # the camera's y in which layer A shows POWER: between F7's beams (on the window up to 587) and F5's spike (from 937 on), lines
#                                                 left at either end, where names are wiped and written while layer A is empty; not from 601 on: there the walk's
#                                                 window would still have POWER's own names (rows 42 and 43) at its foot when it takes over
CITY_CX = B0.CUT[0]
FIXED = 578                                     # the first bank's fixed places: the palette at 2, the swaps' runs from 194 on: V9H8's offsets
SCN_AT = 2 * KEND                               # the scenes in the second bank, behind STKEY; the records behind them
SCN_MOST = 320                                  # page 0's room for the scenes (tools/v9k/m2d/v9mt.py SCN_MAX)


def flash_maps(bk):
    """The hit flash by remap (mkv9r8.flash_maps's way with this round's runs): per bank each entry's green, for the shaft and for the top row from MEN_CX on, where
    banks 1 and 3 have the men's colours; and what part of each type's pixels gets another green than the arcade's."""
    cells, n = J.cells(), len(J.cells())
    use = [collections.defaultdict(lambda: np.zeros((len(bk.bank_of), 16))) for _ in (0, 1)]
    kid, skin = len(bk.bank_of) - len(S.BANK_OF) + S.ROW_KID, len(bk.bank_of) - len(S.BANK_OF) + S.ROW_KSKIN
    for name in C.runs():
        run = J.Run(name)
        for t in sorted(run.ticks)[::3]:
            if t not in run.own or t not in run.trace:
                continue
            tr, late = run.trace[t], int(run.ticks[t][1] <= C.ROW_CY + 8 and run.ticks[t][0] >= MEN_CX)
            for code, pal, fx, fy, x, y, i, ow in J.spr_cells(run.ticks[t][2], run.own[t][1]):
                if not (-16 < x < 256 and -16 < y - J.WIN0 < J.WINH):                # (raster places)
                    continue
                q = tr["objs"].get(int(ow[1:])) if ow and ow[0] == "o" else None
                typ = q["type"] if q else "RoboCop" if ow == "r" else None
                if pal != 15 and (typ in FLASH or typ == "RoboCop"):
                    h = np.bincount(cells[code % n].ravel(), minlength=16)
                    if typ == C.KID:
                        own = bk.rows[kid] > 0
                        use[late][typ][kid] += h * own
                        use[late][typ][skin] += h * ~own
                    else:
                        use[late][typ][S8.pal_row(code % n, pal, typ if typ != "RoboCop" else None)] += h
    g15, light = bk.rows[15], {7: 18, 12: 24, 8: 28}
    votes = np.zeros((2, 4, 16, 16))
    for late in (0, 1):
        for t, u in use[late].items():
            u[:, 0] = 0
            for p in range(len(bk.bank_of)):
                for pen in range(1, 16):
                    if u[p, pen] and bk.bank_of[p] >= 0:
                        votes[late, bk.bank_of[p], bk.rows[p][pen], g15[pen]] += GIVES_WAY.get(t, 1) * u[p, pen] / u.sum()
    fb = S8.banks_of(bk, 0)
    cols = [[fb[0], bk.last1, fb[2], fb[3]], [fb[0], bk.men["bank1"], fb[2], bk.men["bank"]]]
    gm = np.zeros((2, 4, 16), np.int64)
    for late in (0, 1):
        for b in range(4):
            for e in range(1, 16):
                v = votes[late, b, e]
                if b in (0, 2) or not v.any() and (np.asarray(cols[0][b][e]) == cols[1][b][e]).all():
                    v = votes[:, b, e].sum(0)                                        # (these banks, and an entry that keeps its colour, have one map)
                gm[late, b, e] = int(v.argmax()) if v.any() else min(light, key=lambda g: abs(light[g] - int(np.asarray(cols[late][b][e]).max())))      # (nobody showed it)
    rep = {}
    for t in {t for u in use for t in u}:
        bad = sum(use[late][t][p, pen] for late in (0, 1) if t in use[late] for p in range(len(bk.bank_of)) for pen in range(1, 16)
                  if use[late][t][p, pen] and gm[late, bk.bank_of[p], bk.rows[p][pen]] != g15[pen])
        rep[t if isinstance(t, str) else f"{t:02X}"] = round(100 * float(bad / sum(use[k][t].sum() for k in (0, 1) if t in use[k])), 1)
    return gm, dict(sorted(rep.items()))


def swap_in():
    """The new folder in the old one's place: whoever reads it finds a whole set."""
    old = C.G9.with_name(C.G9.name + ".old")
    shutil.rmtree(old, ignore_errors=True)
    if C.G9.exists():
        C.G9.rename(old)
    NEW.rename(C.G9)
    shutil.rmtree(old, ignore_errors=True)


def scenes_inc(bank0s, b1s):
    """v9k_scenes.inc: round 8's form. The rule of the camera is in v9k9.inc."""
    diff = [[e for e in range(1, 16) if tuple(a[e]) != tuple(b[e])] for a, b in zip(bank0s, bank0s[1:])]
    say = lambda d: ", ".join(map(str, d)) or "none"                                                                 # noqa: E731
    out = ["; build/v9k/r9/v9k_scenes.inc: generated by tools/v9k/ot3/mkv9r9.py: round 9's scenes, 80 bytes each, by the camera: in the shaft scene 0 from",
           f"; N9_SCNCY ({SCNCY}) on down, scene 1 over it; on the top row scene 1 while the camera's x is under N9_SCNCX ({B0.CUT[0]}), scene 2 from there on,"
           + (f" scene 3 from N9_SCNCX2 ({B0.CUT[1]}) on." if len(B0.CUT) > 1 else ""),
           "; The key's place (dw x, db y) is not read: 256, 255.",
           "; Bank 0's entries that change: " + "; ".join(f"with scene {k + 1}: {say(d)}" for k, d in enumerate(diff)) + ": nothing on the screen wears them at the cut.",
           "; Bytes 3-8: the scene's own entries 14 and 15 again (N9_SC_MIDAT is the blank's place of theirs: nothing changes).",
           "; Bytes 9-20 (N9_SC_B1): bank 1's entries " + ", ".join(map(str, S8.FREE1)) + " in this scene, R, G, B each (the dome robots' in the shaft, the two men's skin from scene 2 on), for the",
           "; places in n9_sc_b1at. Bytes 21-34 are never read: 0"]
    for ln in (C.G4 / "v9k_scenes.inc").read_text().splitlines():
        if ": equ " in ln:
            out.append(f"V9_NSCN: equ {len(bank0s)}" if ln.startswith("V9_NSCN:") else ln)
    out.append("scn_tab:")
    for bank0, b1 in zip(bank0s, b1s):
        two, four = [int(v) for c in bank0[14:16] for v in c], [int(v) for e in S8.FREE1 for v in b1[e]]
        rgb = [int(v) for c in bank0[1:] for v in c]
        out += [f"        dw {C.CX0}", "        db 255", "        db " + ",".join(map(str, two + four[:10])), "        db " + ",".join(map(str, four[10:] + [0] * 14)),
                "        db " + ",".join(map(str, rgb[:24])), "        db " + ",".join(map(str, rgb[24:]))]
    return "\n".join(out) + "\n"


class Head8:
    """Round 8's head taken apart: its banks, records, keys and cells."""

    def __init__(self, bk):
        self.E = C.equates(C.G8 / "v9k.inc")
        h = (C.G8 / "v9h.bin").read_bytes()
        self.banks = [bytearray(h[BANK * k:BANK * (k + 1)]) for k in range(5)]
        self.n = self.E["V9_NREC"]
        self.index = [struct.unpack_from("<BH", self.banks[2], 3 * r) for r in range(self.n)]
        self.stk = list(struct.unpack_from(f"<{self.E['V9_NKEY']}H", self.banks[3]))
        self.store = dict(bk.store)
        raw = (C.G8 / "cells8.bin").read_bytes()
        self.store.update({C.OWN8 + i: raw[128 * i:128 * i + 128] for i in range(len(raw) // 128)})

    def rec(self, r):
        b, a = self.index[r]
        n = self.banks[b][a - 0x8000]
        return bytes(self.banks[b][a - 0x8000:a - 0x8000 + 1 + 4 * n])

    def pixels(self, key):
        return C.flip(C.unpack(self.store[key >> 2]), key & 3)


def cage(bk, fit, h8):
    """{place of the store: the cage's piece in this round's own entries}: the record is round 8's."""
    import om3_bank0 as B7
    img, pens = B7.picture(S8.CAGE), fit["pens"]["cage"]
    x0, y0 = -88, -144                                                               # (picture()'s own corner, from the lift's place)
    out, seen = {}, np.zeros(img.shape, bool)
    r = h8.rec(bk.ent[bk.at_of["CAGE"]])
    for i in range(r[0]):
        w, ox, oy = struct.unpack_from("<Hbb", r, 1 + 4 * i)
        px = h8.pixels(h8.stk[w & 0xFFF])
        assert w >> 12 & 7 == 5 and px.shape == (16, 16)                             # (bank 0)
        new = np.zeros((16, 16), np.uint8)
        for y, x in zip(*np.nonzero(px)):
            p = int(img[oy - y0 + y, ox - x0 + x])
            assert p >= 0, "the record shows a dot that the arcade's cage has not"
            new[y, x] = pens[p - 256]
            seen[oy - y0 + y, ox - x0 + x] = True
        at = w & 0xFFF
        assert at not in out or (out[at] == new).all(), ("one place, two pieces that differ here", at)
        out[at] = new
    assert (seen == (img >= 0)).all(), "the record does not show the whole cage"
    return out


def store_keys(bk, h8, play, cage_px):
    """The store: round 8's places kept for the records that both rounds show, this round's keys in the others. Returns (STKEY, own cells, the new records' bytes, a report)."""
    page = lambda i: (i - C.OWN4) // C.PAGE_CELLS                                                                    # noqa: E731
    byp, own, own_at = C.C4.by_pixels({k: v for k, v in h8.store.items() if k < C.OWN4 or page(k) in PAGES}), [], {}

    def key_of(px):
        h = byp.get(px.tobytes()) or own_at.get(px.tobytes())
        if h is None:
            own.append(C.pack(px))
            for q in range(4):
                own_at.setdefault(C.flip(px, q).tobytes(), (C.OWN9 + len(own) - 1, q))
            h = (C.OWN9 + len(own) - 1, 0)
        return 4 * h[0] + h[1]
    asked = {bk.named[n.split("+")[0]][int(n.split("+")[1])] if isinstance(n, str) else bk.ent[n] for n in bk.asked}
    asked = sorted(r for r in asked if r is not None and r < h8.n)
    kept = {}
    for r in asked:
        b = h8.rec(r)
        for i in range(b[0]):
            at = struct.unpack_from("<H", b, 1 + 4 * i)[0] & 0xFFF
            kept[at] = cage_px.get(at) if at in cage_px else h8.pixels(h8.stk[at])
    only_cage = {struct.unpack_from("<H", h8.rec(r), 1 + 4 * i)[0] & 0xFFF for r in asked if r != bk.ent[bk.at_of["CAGE"]] for i in range(h8.rec(r)[0])}
    assert not only_cage & set(cage_px), "another record shows the cage's pieces"
    stk, by_px = [0xFFFF] * KEND, {}
    for at, px in sorted(kept.items()):
        k = h8.stk[at]
        stk[at] = k if at not in cage_px and (k >> 2 < C.OWN4 or page(k >> 2) in PAGES) else key_of(np.ascontiguousarray(px))
        by_px.setdefault(np.ascontiguousarray(px).tobytes(), at)
    need, first = collections.Counter(), {}
    for r in range(h8.n, len(bk.recs)):
        for px in dict.fromkeys(p[0].tobytes() for p in bk.recs[r]):                  # (each once, in the record's order: the same bytes at every run)
            if px not in by_px:
                need[px] += play.new[r]
                first.setdefault(px, len(first))
    order = sorted(need, key=lambda k: (-need[k], first[k]))
    free = [p for p in [*range(KA, KA_END), *range(KA2, KB2), *range(KB1, KEND)] if stk[p] == 0xFFFF]
    assert len(order) <= len(free), ("the store", len(order), len(free))
    for at, px in zip(free, order):
        stk[at] = key_of(np.frombuffer(px, np.uint8).reshape(16, 16))
        by_px[px] = at
    bits, out = {0: 0x5000, 1: 0x4000, 2: 0, 3: 0x1000}, []
    for rec in bk.recs[h8.n:]:
        b = bytearray([len(rec)])
        for px, bank, fl, ox, oy in rec:
            assert -128 <= ox < 128 and -128 <= oy < 128, (ox, oy)
            b += struct.pack("<Hbb", by_px[px.tobytes()] | bits[bank] | (0x2000 if fl else 0), ox, oy)
        out.append(bytes(b))
    a_free = sum(1 for p in free if p < KB2)
    cp = collections.Counter()
    for r, c in play.new.items():
        b = h8.rec(r) if r < h8.n else out[r - h8.n]
        for i in range(b[0]):
            cp["A" if struct.unpack_from("<H", b, 1 + 4 * i)[0] & 0xFFF < KB2 else "B"] += c
    return stk, own, out, {"kept places": len(kept), "of them with another key": sum(1 for p in kept if stk[p] != h8.stk[p]), "new keys": len(order), "free places": len(free), "of them in A": a_free,
                           "left empty": len(free) - len(order), "copies_in_A_pct": round(100 * cp["A"] / max(1, sum(cp.values())), 1),
                           "pages": {str(p): c for p, c in sorted(collections.Counter(page(i) if i >= C.OWN4 else -1 for i in {k >> 2 for k in stk if k != 0xFFFF}).items())}}


def write_streams(js, name, pats, cut):
    """name_0.zx0, name_1.zx0 ...: patterns in whole half rows of 1 KB; name.bin: them all."""
    ss, whole = [], b""
    for i, k in enumerate(range(0, len(pats), cut)):
        raw = C.vram_rows(pats[k:k + cut])
        z = C.zx(raw)
        assert len(raw) <= RAW and len(z) <= ROOM, (name, i, len(raw), len(z))
        (NEW / f"{name}_{i}.zx0").write_bytes(z)
        ss.append({"file": f"{name}_{i}.zx0", "raw": len(raw), "packed": len(z), "pattern": k, "patterns": min(cut, len(pats) - k)})
        whole += raw
    (NEW / f"{name}.bin").write_bytes(whole)
    js["patterns"][name] = {"patterns": len(pats), "raw": len(whole), "streams": ss}


def head9(bk, h8, stk, new_recs, bank0, last1, scenes, maps):
    """V9H9, the round's own two banks. The first: the palette and the swaps' runs at round 8's places, the index of the new records, the new entries, ETYPE, the maps, records,
    the map table's room (left 0). The second: STKEY, the scenes, records."""
    E, X = h8.E, len(bk.ent) - S.NEW_AT
    b0, b1 = bytearray(BANK), bytearray(BANK)
    # --- the fixed places: round 8's bytes with this round's bank 0, bank 1's four and what the blank's runs and MID's have of them
    head = bytearray(h8.banks[0][:FIXED])
    assert E["V9_ROBO"] == FIXED
    pal = np.stack([bank0, last1, *S8.banks_of(bk, 0)[2:]])
    old = np.frombuffer(bytes(head[E["V9_PAL"]:E["V9_PAL"] + 192]), np.uint8).reshape(4, 16, 3)
    assert (old[2:] == pal[2:]).all() and all((old[1, e] == pal[1, e]).all() for e in range(1, 16) if e not in S8.FREE1), "banks 1 to 3 are not round 8's"
    head[E["V9_PAL"]:E["V9_PAL"] + 192] = pal.astype(np.uint8).tobytes()
    blank, mid = M2.runs_of(bytes(head), E["V9_SW_BLANK"], E["V9_SW_MID"]), M2.runs_of(bytes(head), E["V9_SW_MID"], E["V9_SW_LOW"])
    b1at, b3at, mid_at = {}, [], None                                                # (offsets from the blank's first byte, SWRAM's)
    for runs, n0 in ((blank, 0), (mid, E["V9_SW_MID"] - E["V9_SW_BLANK"])):
        at = n0 + 1
        for b, e, c in runs:
            for i in range(len(c)):
                if b == 0 or (b == 1 and e + i in S8.FREE1 and (n0 or e + i not in S8.ICON)):        # (bank 1's 4 and 8 have the icon's blues in the blank)
                    c[i] = [int(v) for v in pal[b][e + i]]
                if b == 1 and e + i in S8.FREE1:
                    b1at[e + i] = at + 2 + 3 * i
            if (b, e) == (0, 14):
                mid_at = at + 2
            if b == 3:
                b3at.append((e, len(c), at + 2))
            at += 2 + 3 * len(c)
        a = E["V9_SW_BLANK"] + n0
        d = M2.run_bytes(runs)
        head[a:a + len(d)] = d
    b0[:FIXED] = head
    # --- the new entries, ETYPE, the maps
    val = lambda r: 0xFFFF if r is None else r if r < h8.n else S.REC0 + r - h8.n                                    # noqa: E731
    b0[S.ENT_AT:S.ENT_AT + 2 * X] = b"".join(struct.pack("<H", val(r)) for r in bk.ent[S.NEW_AT:])
    at_ety = S.ENT_AT + 2 * X
    ety = bytearray(256)
    for t, (at, nf, fl) in bk.ety.items():
        struct.pack_into("<HBB", ety, 4 * t, at, nf, fl)
    b0[at_ety:at_ety + 256] = ety
    at_maps = -(-(at_ety + 256) // 16) * 16                                          # (a row of 16 tiles never crosses a page of 256 bytes)
    b0[at_maps:at_maps + len(maps)] = maps
    # --- STKEY, the scenes, the records: the second bank's end first
    b1[:2 * KEND] = b"".join(struct.pack("<H", k) for k in stk)
    assert len(scenes) <= SCN_MOST
    b1[SCN_AT:SCN_AT + len(scenes)] = scenes
    room, index = [[1, SCN_AT + SCN_MOST, BANK], [0, at_maps + len(maps), M7.MT_AT]], []
    for rb in sorted(range(len(new_recs)), key=lambda i: (-len(new_recs[i]), i)):     # the long ones first: less is left over at a bank's end
        r = next((r for r in room if r[1] + len(new_recs[rb]) <= r[2]), None)
        assert r, ("the new records do not fit", [q[2] - q[1] for q in room], sum(map(len, new_recs)))
        (b1 if r[0] else b0)[r[1]:r[1] + len(new_recs[rb])] = new_recs[rb]
        index.append((rb, 5 + r[0], 0x8000 + r[1]))
        r[1] += len(new_recs[rb])
    index = [(b, a) for _, b, a in sorted(index)]
    i0 = 3 * S.IDX0
    assert i0 >= FIXED and i0 + 3 * len(index) <= S.ENT_AT, ("the index", len(index))
    b0[i0:i0 + 3 * len(index)] = b"".join(struct.pack("<BH", b, a) for b, a in index)
    assert not any(b0[M7.MT_AT:])
    return bytes(b0 + b1), {"etype": at_ety, "maps": at_maps, "free": {"first bank": M7.MT_AT - room[1][1], "second bank": BANK - room[0][1]}, "entries": X}, b1at, b3at, mid_at, mid


def verify(bk, v9h9, places, cells, cage_px, L):
    """Every number that this round can ask for, by the reader's sums over the seven banks, against the book's pictures."""
    h = (C.G8 / "v9h.bin").read_bytes().ljust(5 * BANK, b"\0") + v9h9
    own = 5                                                                          # V9H9's first bank among the seven

    def at(base, off):                                                               # base: the site's value for map 7, relative to V9H9; off: 16 bits
        assert off < 1 << 16
        return ((own + base + (off >> 13)) & 255) * BANK + (off & BANK - 1)
    word = lambda a: struct.unpack_from("<H", h, a)[0]                                                               # noqa: E731
    stk = struct.unpack_from(f"<{KEND}H", h, (own + 1) * BANK)
    E = C.equates(C.G8 / "v9k.inc")
    bank_of, seen = {5: 0, 4: 1, 0: 2, 1: 3}, 0
    file_no = lambda r: r if r < bk.n8 else S.REC0 + r - bk.n8                                                       # noqa: E731
    named = [(word(E[f"V9_{k}"] + 2 * i), r, (k, i)) for k in ("ROBO", "BODY") for i, r in enumerate(bk.named[k]) if r is not None]
    pairs = [(word(at(ENTAB_B, 2 * i)), bk.ent[i], i) for i in sorted(n for n in bk.asked if not isinstance(n, str)) if bk.ent[i] is not None] + named
    for r, want, i in pairs:
        assert r == file_no(want), ("a number shows another record", i, r, want)
        a = at(INDEX_B, 3 * r)
        b, a = h[a], word(a + 1)
        a = b * BANK + a - 0x8000
        assert h[a] == len(bk.recs[want]) and (a + 4 * h[a]) // BANK == a // BANK, i
        for k, (px, bank, fl, x, y) in enumerate(bk.recs[want]):
            w, ox, oy = struct.unpack_from("<Hbb", h, a + 1 + 4 * k)
            key = stk[w & 0xFFF]
            assert key != 0xFFFF and (ox, oy) == (x, y) and bank_of[(w >> 12) & 5] == bank and bool(w & 0x2000) == bool(fl), i
            got = C.flip(C.unpack(cells[key >> 2]), key & 3)
            assert (got == (cage_px[w & 0xFFF] if i == bk.at_of["CAGE"] else px)).all(), ("a piece's dots", i)
            seen += 1
    return len(pairs), seen


ENTAB_B, INDEX_B, STK_B, REC_B = 252, 253, 1, 251                                    # map 7's values of the sites mp_ent, mp_idx, mp_stk, and mp_rcb with mp_hd1: relative to V9H9


def main():
    shutil.rmtree(NEW, ignore_errors=True)
    NEW.mkdir(parents=True)
    fit = B0.fit(view=B0.View())
    banks0 = fit["banks"]
    assert MEN_CX == B0.CUT[0]
    bk = S.build()
    R = RB.build()
    L = LY.build(fit, bk)
    ST.prepare(bk)
    fb = S8.banks_of(bk, 0)                                                          # 1 to 3: round 4's
    men = bk.men
    n_shaft = len(B0.CUTS) + 1                                                       # (the scenes of the shaft and of the row's left part)
    b1s = [bk.last1 if s < n_shaft else men["bank1"] for s in range(len(banks0))]
    play = HD.Play(bk, L, R)
    assert set(play.count) <= bk.asked, ("a run shows a number that is not among the asked ones", sorted(set(play.count) - bk.asked, key=str))
    h8 = Head8(bk)
    cage_px = cage(bk, fit, h8)
    stk, own, new_recs, rep_k = store_keys(bk, h8, play, cage_px)
    (NEW / "v9k_scenes.inc").write_text(scenes_inc(banks0, b1s))
    maps, at_m = b"", {}
    for nm in ("SMAP", "RMAP", "CMAP", "PMAP"):
        at_m[nm] = len(maps)
        maps += L["maps"][nm].astype(np.uint8).tobytes()
    at_m["TILE"] = len(maps)
    maps += b"".join(struct.pack("<4H", *q) for q in sorted(L["tab"], key=L["tab"].get))
    assert not len(maps) % 8 and all(v % 16 == 0 for v in at_m.values())
    v9h, at_h, b1at, b3at, mid_at, mid = head9(bk, h8, stk, new_recs, banks0[0], bk.last1, v9mt.scn_bytes(NEW / "v9k_scenes.inc"), maps)
    at_m = {k: at_h["maps"] + v for k, v in at_m.items()}
    cells = {**h8.store, **{C.OWN9 + i: b for i, b in enumerate(own)}}
    n_num, n_pcs = verify(bk, v9h, at_h, cells, cage_px, L)
    (NEW / "v9h.bin").write_bytes(v9h)
    # --- the cells
    js = {"cells": {}, "patterns": {}, "zx0": {}}
    (NEW / "cells9.bin").write_bytes(b"".join(own))
    pages = []
    for p in range(-(-len(own) // C.PAGE_CELLS)):
        raw = b"".join(own[C.PAGE_CELLS * p:C.PAGE_CELLS * (p + 1)])
        z = C.zx(raw)
        (NEW / f"cells9_{p}.zx0").write_bytes(z)
        pages.append({"file": f"cells9_{p}.zx0", "first": C.OWN9 + C.PAGE_CELLS * p, "cells": len(raw) // 128, "raw": len(raw), "packed": len(z)})
    others = {p: n for p, n in rep_k["pages"].items() if 0 <= int(p) < 11}
    js["cells"] = {"own": len(own), "first_id": C.OWN9, "page_cells": C.PAGE_CELLS, "pages": pages, "other_pages": others, "of_rounds_1_and_2": rep_k["pages"].get("-1", 0)}
    # --- the layers' patterns
    pod = R["pats"] + [np.zeros((8, 8), np.uint8)] * (RB.POD_MOST - len(R["pats"]))
    write_streams(js, "scen9", L["pats"], SCEN_CUT)
    write_streams(js, "walk9", L["patW"], 512)
    write_streams(js, "pod9", pod, 512)
    write_streams(js, "talk9", L["talk"]["pats"], 512)
    js["patterns"]["pod9"]["patterns"] = len(R["pats"])
    assert (NEW / "walk9_0.zx0").read_bytes() == (C.G8 / "walk8_0.zx0").read_bytes(), "the walk's patterns are not round 8's"
    raw = R["names"].astype("<u2").tobytes()
    (NEW / "rob9n.bin").write_bytes(raw)
    (NEW / "rob9n.zx0").write_bytes(C.zx(raw))
    js["zx0"]["rob9n"] = {"raw": len(raw), "packed": len(C.zx(raw))}
    # --- the HUD, the scenes, the equates
    E1, h1 = C.equates(C.G1 / "v9k.inc"), (C.G1 / "v9h.bin").read_bytes()
    lows = HD.low(play, NEW, M2.runs_of(h1, E1["V9_SW_LOW"], E1["V9_SW_CAR"]), fb)
    a, b = ((f / n).read_text().split("low_lF:")[1].split("low_lG:")[0] for f, n in ((NEW, "r9low.inc"), (C.G8, "r8low.inc")))
    assert a.split("\n")[1:-1] == b.split("\n")[1:-1], "the walk's bottom group is not round 8's"
    s = (C.G8 / "r8hud.inc").read_text()
    (NEW / "r9hud.inc").write_text(s.replace("build/v9k/r8/r8hud.inc", "build/v9k/r9/r9hud.inc").replace("under round 8's names", "under round 9's names").replace("N8_WP", "N9_WP").replace("n8_wp", "n9_wp"))
    gm, gm_rep = flash_maps(bk)
    rm1 = [0] + [i + 1 for i in M2.near(np.asarray(bk.last1)[1:], banks0[0][1:])]
    filled = lambda a, b: sum(1 for p in range(a, b) if stk[p] != 0xFFFF)                                             # noqa: E731
    lab = dict(ENTAB_B=ENTAB_B, INDEX_B=INDEX_B, STK_B=STK_B, ETYPE=at_h["etype"], NREC=len(bk.recs), NCELL=C.OWN9 + len(own), MAP=C.J.STAGE, FA_N=js["patterns"]["walk9"]["raw"], BA_N=js["patterns"]["scen9"]["streams"][0]["raw"], FC_N=C.SHAFT_COLS, BC_N=C.SHAFT_COLS,
               BC_I0=C.SHAFT_COLS, SCROLL_Y=(C.CY1 + J.WIN0) & 511, SCROLL_YB=(C.CY1 + J.WIN0) & 511, KA1_N=filled(KA, KA_END), KA2_N=filled(KA2, KB2), KB1_N=filled(KB1, KEND),
               HPB2=lows["F"]["banks"][0], HPB3=lows["F"]["banks"][1])
    lab.update({f"RM1_{i}": v for i, v in enumerate(rm1)})
    inc = ["; build/v9k/r9/v9k.inc: generated by tools/v9k/ot3/mkv9r9.py: round 9's equates, round 8's with round 9's values"]
    for ln in (C.G8 / "v9k.inc").read_text().splitlines()[1:]:
        k = ln.split(":")[0]
        inc.append(f"{k}: equ {lab.pop(k[3:])}" if k[3:] in lab and k.startswith("V9_") else ln)
    assert not lab, ("equates that round 8 has not", lab)
    (NEW / "v9k.inc").write_text("\n".join(inc) + "\n")
    write_objects(bk, L, R, gm, gm_rep, at_m, b1at, b3at, mid_at, fb[3])
    js.update(keys={**rep_k, "places": KA_END - KA + KB2 - KA2 + KEND - KB1}, records=len(bk.recs), of_round_8=h8.n, first_record=S.REC0, first_entry=S.NEW_AT, head=len(v9h),
              head_at={"index": 3 * S.IDX0, "entries": S.ENT_AT, "etype": at_h["etype"], "maps": at_h["maps"], "scenes": BANK + SCN_AT}, new_entries=at_h["entries"], head_free=at_h["free"],
              new_record_bytes=sum(map(len, new_recs)), checked={"numbers": n_num, "pieces": n_pcs}, tiles=L["counts"]["tiles"], scenery=L["counts"], flash_wrong_pct=gm_rep,
              low={s: {"banks": r["banks"], "writes": [[b, e] for b, e, _ in r["writes"]], "pixels_x_ticks": r["cost"], "least_slack": r["least_slack"]} for s, r in lows.items()},
              robot={"new patterns": len(R["pats"]), "pictures": len(R["names"]), "loss": R["col"]["loss"]}, men={"loss": S.men_loss(men)[0]}, maps={"bytes": len(maps), "at": at_m},
              scenes={"cuts_y": list(B0.CUTS), "cuts_x": list(B0.CUT), "changes": fit["changes"], "cost": fit["cost"], "loss": B0.loss(fit)},
              named={k: [at, len(bk.named[k])] for k, at in sorted(bk.at_of.items(), key=lambda q: q[1])})
    packed = {"cells": sum(p["packed"] for p in pages), **{n: sum(s["packed"] for s in p["streams"]) for n, p in js["patterns"].items()}, "rob9n": js["zx0"]["rob9n"]["packed"]}
    js["packed"] = dict(head=len(v9h), **packed, streams=sum(v for k, v in packed.items() if k != "walk9"))
    (NEW / "v9r9.json").write_text(json.dumps(js, indent=1, default=float) + "\n")
    rows = bk.rows.copy()
    rows[S8.ROW_CAGE] = [fit["pens"]["cage"].get(224 + i, 0) for i in range(16)]     # (this round's own: round 8's record in other entries)
    np.savez_compressed(NEW / "fit9.npz", banks=banks0, city=fit["city"], front=fit["front"], hole=fit["hole"], penmap=rows, bank_of=bk.bank_of, last1=bk.last1, men1=men["bank1"], men3=men["bank"],
                        gmap=gm, rob_pens=R["col"]["pens"], rob_bank=R["col"]["bank"], rob_hit=R["col"]["hit"], cage=np.array(sorted(fit["pens"]["cage"].items())),
                        solids=np.array([[i, ox, oy, *to] for (i, ox, oy), to in sorted(bk.solids.items())]))
    swap_in()
    print(f"mkv9r9: {len(bk.recs)} records ({h8.n} of them round 8's), {at_h['entries']} new entries, {len(own)} own cells in {len(pages)} pages, of the other rounds' {others}; keys {rep_k}; the head's own "
          f"banks {len(v9h)} B, free in them {at_h['free']}; patterns {L['counts']}, the pod {len(R['pats'])}; maps {len(maps)} B; packed {js['packed']}; {n_num} numbers and {n_pcs} pieces drawn again; "
          f"LOW's slack {({s: (r['least_slack'], r['cost']) for s, r in lows.items()})}; the flash's pixels in another green {gm_rep}")


WHAT = {**{k: v.replace("N8_", "N9_") for k, v in M8.WHAT.items() if k not in ("FB", "FBF", "FBF2", "SOLF", "LOB", "LOBF")},
        "LOB": "$25's lob (shot 7): two pictures that change at every tick; + 2 when it flies left (direction 11)",
        "LOBF": f"{M8.WHAT['LOBF']}; and the launch flash of the missile $26: 4 + (its age / 2) in its first eight ticks, from its first place, y + 6, in front of it",
        "SHELL": "the shell of the turrets and of $25 (shot 5): + direction (0-15), from the shot's x, y",
        "EDFL": "the flash at $25's gun, from its shell's first place: round 8's rule: + 2 x (gun + 3 x facing) + picture (0 in the shell's first tick, none in its second, 1 in its third); 8 and 9 came",
        "MISSILE": "the missile $26: + frame - 1 (0-31), from the object's x, y",
        "T01": "ETYPE's row of $01, 16 frames, two sets (olive; the blue suit: palette 12): round 8's records but for the blue suit",
        "T02": "ETYPE's row of $02, 4 frames, four sets",
        "KID": "ETYPE's row of the kidnapper $27: + 6 x (frame - 1) + facing (0: he looks right; the kinds 0 to 2 are alike), frames 1-7, from the object's x, y",
        "PRES": "ETYPE's row of the president $28: the same, frames 1-6 (7 to 9 never come: he takes no hit)",
        "TANK1": "the thug $01 with a tank on his back (gun kind 5), in olive (palette 10): + 2 x (frame - 1) + facing",
        "TANK8": "the same in palette 8's suit",
        "FLAME": "that thug's flame: + 6 x direction (0, 4, 8) + age (0-5)"}


def write_objects(bk, L, R, gm, gm_rep, at_m, b1at, b3at, mid_at, walk3):
    """v9k9.inc: round 8's v9k8.inc for this round."""
    N8 = {k: v for k, v in C.equates(C.G8 / "v9k8.inc").items()}
    eq = lambda k, v, w="": f"{k}:".ljust(16) + f"equ {v}".ljust(12) + (f"; {w}" if w else "")                       # noqa: E731
    db = lambda k, vs: f"{k}:".ljust(16) + "db " + ",".join(str(int(v)) for v in vs)                                  # noqa: E731
    o = ["; build/v9k/r9/v9k9.inc: generated by tools/v9k/ot3/mkv9r9.py: round 9's objects drawn by code and its layers, in round 8's v9k8.inc's way.",
         f"; Every number under {S.NEW_AT} is round 8's own (N9_x = N8_x) and stands in V9H8's ENTAB; the ones from {S.NEW_AT} on are this round's, in V9H9's first bank (two bytes each",
         f"; from offset {S.ENT_AT} on). A new record's number is {S.REC0} + i: its index entry stands there at {3 * S.IDX0} + 3 i. One table of round 8's has moved: SOL"]
    for k, at in sorted(bk.at_of.items(), key=lambda q: q[1]):
        if k in WHAT:
            assert at >= S.NEW_AT or N8[f"N8_{k}"] == at, k
            o.append(eq(f"N9_{k}", at, f"{len(bk.named[k])}: {WHAT[k]}"))
    o += [f"; --- V9H9: the first bank's offsets {FIXED} on: the index of the new records, the new entries, ETYPE (V9_ETYPE), the maps below, records; the second bank's: STKEY at 0, the scenes",
          eq("N9_REC0", S.REC0, "the first new record's number"), eq("N9_ENT0", S.NEW_AT, "the first new entry's"), eq("N9_SCN", SCN_AT, f"the scenes' offset in the second bank ({SCN_MOST} B)"),
          eq("N9_RECB", REC_B, "the sites mp_rcb and mp_hd1 for map 7 (V9_ENTAB_B, V9_INDEX_B and V9_STK_B in v9k.inc are those of mp_ent, mp_idx and mp_stk)")]
    same = lambda k, w="": eq(f"N9_{k}", N8[f"N8_{k}"], w)                                                             # noqa: E731
    o += [same("EXPL", "the explosion $0E's records, as on round 8"), same("TUR_Y0", "a turret's piece on the HUD's lines is N9_TURTOP's: round 8's rule"), same("TUR_Y1"),
          same("ROB_Y0", "a dome robot whose place stands above this line of the window is N9_ROBTOP's: round 8's rule")]
    n = L["counts"]
    o += ["; --- the scenery's maps in V9H9's first bank (offsets): names by tiles of 2 x 2 (one byte a tile, 16 tiles a row), then the tiles, 8 B each: the names top left, top right,",
          "; bottom left, bottom right (2 B each), numbers of LAYER B'S HALF; layer A's half has the first N9_AROWN of the same patterns from number N9_AROW on: there a name is",
          "; the tile's + N9_AROW",
          eq("N9M_SMAP", at_m["SMAP"], f"the front, world x 256-511, y 256-1791: {C.ROWS // 2} tile rows of 16 B"),
          eq("N9M_RMAP", at_m["RMAP"], "the front of the top row: 14 tile rows of 16 B for x 512-767, then 14 for x 768-1023: y 288-511 (the last name row, y 504 on, empty)"),
          eq("N9M_CMAP", at_m["CMAP"], f"the city behind the panes: {LY.CITY[3] // 2} tile rows of 16 B, x {LY.CITY[0]}-{LY.CITY[0] + 255}, y {LY.CITY[1]}-{LY.CITY[1] + 8 * LY.CITY[3] - 1}"),
          eq("N9M_PMAP", at_m["PMAP"], "the fight's picture, front and city in one: 14 tile rows of 16 B (the last name row empty)"),
          eq("N9M_TILE", at_m["TILE"]), eq("N9_TILES", n["tiles"]), eq("N9_SPATS", n["all"], "the scenery's patterns, from 0 of layer B's half on"),
          eq("N9_AROW", LY.A_ROW, "the top row's front in layer A's half"), eq("N9_AROWN", LY.A_ROW_N, f"patterns ({n['row']} are used)"),
          eq("N9_SROWS", C.ROWS), eq("N9_SROW0", C.WY0 // 8 & 63, "world row r (y = 256 + 8 r) stands in name row (r + this) and 63, in both layers"),
          eq("N9_SCOLS", C.SHAFT_COLS, "the shaft's names a row"),
          eq("N9_CITYROW", (LY.CITY[1] // 8) & 63, "the city's first name row in layer B"), eq("N9_CITYCOL", LY.CITY[0] // 8 - LY.CITY_COL, "its first name column (x / 8 - " + str(LY.CITY_COL) + ")"),
          eq("N9_PICROW", 0, "the fight's picture's first name row in layer B, columns 32-63"),
          "; the city's 33rd column, x 592-599, falls on name column 0 of layer B (rows 40-59) and is needed from the camera's x 593 on: written in the fight. Its names,", "; one below the other:"]
    c33 = L["nC"][:, 32]
    o += [f"n9_city33:      dw {','.join(str(int(v)) for v in c33)}"]
    o += ["; --- the scrolls (the camera cx, cy; window line 0 is the arcade's line 36 of the picture)",
          eq("N9_LOCKCX", C.LOCK_CX, "the camera's x in the fight, whatever his step's parity"), eq("N9_BOSSCX", C.BOSS_CX, "the first tick with the camera's x here or over it locks it"),
          eq("N9_BXSUB", 8 * LY.CITY_COL, "layer B's x scroll on the top row: 256 + ((cx - 256) >> 2) - this"),
          eq("N9_BXFIGHT", 256, "in the fight"), eq("N9_BYFIGHT", 4),
          eq("N9_CITYCX", CITY_CX, "layer B turns from the shaft's ring to the city at this x of the camera (any one from 257 to 323 serves: no pane is on the window)"),
          eq("N9_PW0", POWER[0], "layer A shows POWER from this y of the camera (round 8's M8_PW0): F7's beams are on the window up to 587, POWER's own rows 42 and 43 on the walk's from 601 on"),
          eq("N9_PW1", POWER[1], "to this one (M8_PW1): F5's spike is on it from 937 on")]
    o += ["; --- layer A in the shaft (palette bank 1): the beams $18 and the spike $17, round 8's names, boxes and rules (n8_beam, n8_spike)",
          same("BEAMH"), same("BEAMDX"), same("BEAMDY"), same("SPIKEH"), same("SPIKEDX"), same("SPIKEDY")]
    for nm in ("beam", "spike"):
        a = [ln for ln in (C.G8 / "v9k8.inc").read_text().split(f"\nn8_{nm}:\n")[1].splitlines()]
        rows = []
        for ln in a:
            if not ln.strip().startswith("db"):
                break
            rows.append(ln)
        o += [f"n9_{nm}:"] + rows
        typ = next(k for k, v in LY.LY8.GRID.items() if v[0] == {"beam": "laser", "spike": "spike"}[nm])
        assert [int(v) for ln in rows for v in ln.split(";")[0].split("db")[1].split(",")] == [int(v) for f in range(LY.LY8.FRAMES) for v in L["grid"][typ][f].ravel()], nm
    o += [f"; --- layer A in the fight (palette bank 3): the big robot $25. rob9n holds its {len(R['names'])} pictures facing right, {RB.COLS} columns by {RB.ROWS} rows, 2 B a name, small numbers:",
          "; 3 x (frame - 1) + gun, then the six of the dying one: 24 + 3 x (bob / 3 - 1) + gun. Facing left is the same rows read backwards. The pattern of small number n > 0:",
          f"; N9_RB0 + N9_RBLK x facing + n, and N9_RSKIP more from {RB.RSPLIT} on. The numbers 1 to {RB.RBLK} are round 8's patterns (rob8_0 to rob8_2 as they stand), {RB.POD_N + 1} on the",
          f"; pod's (pod9_0): they fall on round 8's first green block, and facing left on its second. No green block here: a hit is n9_b3hit",
          eq("N9_RCOLS", RB.COLS), eq("N9_R1ROWS", RB.ROWS), eq("N9_R1B", 2 * RB.COLS * RB.ROWS), eq("N9_R1AT", 0, "its first picture in rob9n"), eq("N9_RDX", RB.DX, "the box's top left from its place, facing right"),
          eq("N9_RDXL", RB.DXL, "and facing left"), eq("N9_R1DY", RB.DY), eq("N9_RB0", RB.RB0), eq("N9_RBLK", RB.RBLK), eq("N9_RSKIP", RB.RSKIP), eq("N9_RSPLIT", RB.RSPLIT),
          eq("N9_PODN", RB.POD_N, "the pod's small numbers begin behind this one"), eq("N9_PODS", RB.POD_MOST, f"patterns in pod9_0, {len(R['pats'])} of them used"),
          eq("N9_AXFIGHT", (C.LOCK_CX - C.WX0 - 1) & 511, "layer A's x scroll in the fight: its places, x mod 16 = 0, y = 479, stand on the grid of names"), eq("N9_AYFIGHT", 36)]
    o += [db("n9_rbob", [0] + [S8.BOB[f] for f in range(1, 9)]) + "    ; the gun's height by the body's frame (1-8), for the picture of the dying one"]
    o += ["; its box's first name with the scrolls above: column (x + N9_RDX - 257) / 8 (facing left N9_RDXL), row (y + N9_R1DY - 256) / 8 (13: his y is always 479)"]
    b45 = lambda b: np.asarray(b)[1:].ravel()                                                                         # noqa: E731
    assert [q[0] for q in b3at] == [1, 1 + b3at[0][1]] and (b3at[0][1], b3at[0][2], b3at[1][2]) == (N8["N8_B3N0"], N8["N8_B3AT0"], N8["N8_B3AT1"])
    col = R["col"]
    o += ["; --- palette bank 3 by its owners: entries 1-15, R, G, B each, for the blank's two runs of bank 3, as on round 8: the first N9_B3N0 at SWRAM + N9_B3AT0, the rest at",
          "; SWRAM + N9_B3AT1. The walk's (round 8's); the two men's; the robot's; the robot's while it shows its hit: the bank alone turns, no name",
          same("B3N0"), same("B3AT0"), same("B3AT1"), db("n9_b3walk", b45(walk3)), db("n9_b3men", b45(bk.men["bank"])), db("n9_b3robot", b45(col["bank"])), db("n9_b3hit", b45(col["hit"]))]
    o += ["; --- the hit flash by remap: each bank's pen to palette 15's green (bank 2's 7, 8, 12)",
          "; (pixels that get another of the three greens than the arcade's, %: " + ", ".join(f"{k} {v}" for k, v in gm_rep.items()) + ")"]
    for b in range(4):
        o.append(f"N9_GMAP{b}:  db " + ", ".join(str(int(v)) for v in gm[0][b]))
    o += [f"; on the top row from scene {len(B0.CUTS) + 1} on (the camera's x {MEN_CX} or more): bank 1 with the men's skin in the entries " + ", ".join(map(str, S8.FREE1)) + ", bank 3 with their clothes",
          "N9_GMAP1L: db " + ", ".join(str(int(v)) for v in gm[1][1]), "N9_GMAP3L: db " + ", ".join(str(int(v)) for v in gm[1][3])]
    assert (gm[0][2] == gm[1][2]).all()
    o += ["; --- the scenes (v9k_scenes.inc), by the camera: in the shaft (cy over 264) by its y, on the top row by its x",
          eq("N9_SCNCY", SCNCY, "in the shaft: scene 0 from this y on down, scene 1 over it"), eq("N9_SCNCX", B0.CUT[0], "on the top row: scene 1 under this x, scene 2 from it on")]
    o += [eq("N9_SCNCX2", B0.CUT[1], "scene 3 from this one on")] if len(B0.CUT) > 1 else []
    t8 = (C.G8 / "v9k8.inc").read_text()
    tm = next(ln for ln in t8.splitlines() if ln.startswith("N8_TMAP:"))
    o += [same("TMAP_Y", "RoboCop on the HUD's top lines: round 8's rule and map, in the shaft; he never stands so high"), tm.replace("N8_TMAP", "N9_TMAP"), same("BL_MID", "MID's line"),
          same("ICP14", "the weapon's icon's two blues, bank 1's entries, as on round 8"), same("ICP15"),
          "; --- at a scene's change, from its record: round 8's places", same("SC_MID"), same("SC_MIDAT"), same("SC_B1"), same("SC_B1N"), db("n9_sc_b1at", [b1at[e] for e in S8.FREE1])]
    assert mid_at == N8["N8_SC_MIDAT"] and [b1at[e] for e in S8.FREE1] == [200, 246, 120, 123], (mid_at, b1at)
    tk = L["talk"]
    x, y, w, h = LY.BOX
    o += ["; --- the talk after the rescue: letters as names of layer A in palette bank 0, talk9_0: pattern N9_TALK is the box's black, N9_TALK + 1 + k the arcade's character",
          "; n9_tcode[k] (its own numbers: ASCII, the small letters from 90h on, 8Bh the cursor)",
          eq("N9_TALK", LY.TALK_AT), eq("N9_TALKN", len(tk["codes"])), db("n9_tcode", tk["codes"]),
          eq("N9_TROW", 2, "rows that the talk's letters stand lower than the arcade's: TIME and the weapon stand 20 lines lower here, where its rows 7 and 8 are"),
          eq("N9_BOXCOL", (x - C.WX0) // 8 & 63, f"the box in layer A: world x {x}-{x + 8 * w - 1}, y {y}-{y + 8 * h - 1}"), eq("N9_BOXROW", (y // 8) & 63), eq("N9_BOXW", w), eq("N9_BOXH", h),
          "; a letter of the arcade's text layer at column c, row r of its 32 x 32 names: name column c of layer A, name row r + 32 + N9_TROW, the camera at x 768"]
    (NEW / "v9k9.inc").write_text("\n".join(o) + "\n")


if __name__ == "__main__":
    main()
