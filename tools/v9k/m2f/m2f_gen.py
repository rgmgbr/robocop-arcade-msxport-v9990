#!/usr/bin/env python3
"""Step m2f, items 4-9: map 2's sprite records and cells under L5, RoboCop's frames, the picture sets by +$13, the
re-cut, the lines over 16 after it, and the measured count of (i) and (ii).

    M2B_RUNS=... D2S_RUNS=... M2F_RUNS=... V9K_MAP=2 ~/.venvs/msxports/bin/python -I tools/v9k/m2f/m2f_gen.py SET MAINCPU

- The types and their picture sets come from both MAME runs' traces (build/v9k/mame2/m2n, m2q, trace.txt: each object's
  type, variant, frame +$12, palette +$13, gun +$1E and hit flash +$2B every tick); each (type, +$13) seen gets every
  frame of its set (enemy_frames.frame_set: the arcade's table $38194) in both facings, as map 1's generator builds its
  enemies (tools/v9k/mkv9game.py: obj_draw's entries by enemy_ents and mxc06_cells, the armed types with their guns by
  +$1E), and +$13 15 (a hit's flash) for a type seen flashing. The composites (the motorcycle $05, its wheels $06, the
  explosions $0E) as map 1's comp_cells; the solids of map 2's stacks and their pickups (levelprops.stacks, round 2) as
  map 1's solid_ents; the shots, bullets and grenades as map 1's, with weapon 2's shot by direction ($1583E[2]). The
  props ($0A, $0B: layer A) and the van $0C (Way B: m2j's canvas) are not sprites; the police car's 15 cells are item 3's.
- RoboCop: map 1's records (his compositions, bodies and their hit flash, the same code), palette 0 at map 1's entries;
  every cell he shows in the runs (palette 0) is checked against them, and a frame of his table holding a missing cell
  is added as a whole body (bank 2, map 1's entries).
- The re-cut (tools/v9k/v9recut.py recut_all) with the final banks (M2F_OUT/fit.npz; bank 1 is a piece's bit 14,
  mkv9game.piece_word); the keys and records in map 1's format.
- The lines over 16: every tick of both runs, each object's cells (m2b's census attribution) re-cut as one picture, every
  sprite on its 16 lines, with the props and the van in or out; the HUD's sprites a line (item 2) on its bands.
- The count: map 2's re-cut cells, those byte for byte in map 1's store (build/v9k/game/v9c*.bin, any orientation), and
  before the re-cut the (cell, palette) pairs map 1 also converts, shown the same or needing a pen map (rom.md (c)).
Writes M2F_RUNS/gen.json and M2F_OUT/sprites2.npz (cells, banks, keys, records, the record index).
"""
import json
import struct
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import m2fcommon as M  # noqa: E402

D = M.D
V, A = D.V, D.A
MK = M.mkv9game()
import v9recut as RC  # noqa: E402
import m2bspr_census as CN  # noqa: E402
import d2s_sprites as S  # noqa: E402
from mkv9test import pack4  # noqa: E402
from robocop_frames import frames as robo_frames, sprite_cells  # noqa: E402
from enemy_frames import frame_set, pieces as ef_pieces, gun as gun_rec, ARMED  # noqa: E402
from levelprops import stacks as crate_stacks  # noqa: E402

NOT_SPRITES = {0x0A: "prop (layer A)", 0x0B: "prop (layer A)", 0x0C: "the van (Way B, m2j's canvas)",
               0x19: "the police car (item 3)"}
COMPOSITE = (0x05, 0x06, 0x0E)
PROP_PALS, VAN_PALS, CAR_PAL = (13, 14), (1, 2), 5


def trace_objects(cap):
    """{type: {"pal": {+$13: set(frames)}, "variants": set, "guns": set, "flash": bool}} from trace.txt's O segments."""
    out = defaultdict(lambda: {"pal": defaultdict(set), "variants": set(), "guns": set(), "flash": False, "ticks": 0})
    for ln in open(Path(cap) / "trace.txt"):
        if not ln.startswith("T "):
            continue
        for seg in ln.rstrip("\n").split(" | ")[1:]:
            if not seg.startswith("O ") or len(seg) < 3:
                continue
            for o in seg[2:].split(";"):
                f = o.split()
                if len(f) < 19:
                    continue
                try:
                    typ, var, frame, pal = int(f[1], 16), int(f[2]), int(f[7]), int(f[8], 16)
                    gun, flash = int(f[16], 16), int(f[18], 16)
                except ValueError:
                    continue
                e = out[typ]
                e["pal"][pal].add(frame)
                e["variants"].add(var)
                e["guns"].add(gun)
                e["flash"] |= flash != 0
                e["ticks"] += 1
    return out


def main(argv):
    zip_path, prog = Path(argv[1]), Path(argv[2]).read_bytes()
    M.progress("m2f items 4-9 (gen): start")
    cells = sprite_cells(zip_path)
    n = len(cells)
    L32 = lambda a: struct.unpack_from(">I", prog, a)[0]      # noqa: E731
    fit = np.load(M.OUT / "fit.npz")
    bank_of, penmap = fit["bank_of"].copy(), fit["penmap"].copy()
    banks = fit["banks"]
    cen = np.load(D.M2B / "sprites" / "census.npz")
    spal = cen["spal_m2"].astype(np.int64)
    for p in range(16):                       # a palette the fit has not (never shown on map 2's play): its nearest bank
        if bank_of[p] >= 0 or p in PROP_PALS or p in VAN_PALS:
            continue
        best = None
        for b in (1, 2, 3):
            near = V.nearest(spal[p * 16 + 1:p * 16 + 16], banks[b, 1:]) + 1
            c = float(V.cost(V.lab(spal[p * 16 + 1:p * 16 + 16].astype(np.float64)), V.lab(V.shown(banks[b, near]))).trace())
            if best is None or c < best[0]:
                best = (c, b, near)
        bank_of[p], penmap[p, 1:] = best[1], best[2]
    seen = {}
    for run in ("m2n", "m2q"):
        for typ, e in trace_objects(A.CAPS[run]).items():
            s = seen.setdefault(typ, {"pal": defaultdict(set), "variants": set(), "guns": set(), "flash": False, "ticks": 0})
            for p, fr in e["pal"].items():
                s["pal"][p] |= fr
            s["variants"] |= e["variants"]
            s["guns"] |= e["guns"]
            s["flash"] |= e["flash"]
            s["ticks"] += e["ticks"]
    P = MK.Pics(cells)
    index = []                                # (group, type, palette, frame, kind, face, record)

    def rec(pcs, group, typ, pal, frame, kind=0, face=0):
        r = P.record(pcs)
        index.append((group, typ, pal, frame, kind, face, r))
        return r
    # --- RoboCop: map 1's records (mkv9game.main's loops, the same code)
    frs = robo_frames(prog)

    def robo_pieces(parts):
        drawn = []
        for part, (fr, lf, mirror) in enumerate(parts):
            m = mirror and not fr["flags"] & 0x8000
            pal = fr["w2"] >> 12
            one = []
            for code, dx, dy, tall in fr["pieces"]:
                h = 2 if tall else 1
                dxe = -16 - dx if m else dx
                x0, ylow = -16 - dxe, -16 - dy - lf
                base = code & ~(h - 1) if tall else code
                for r in range(h):
                    one.append((base + r, pal, m, False, x0, ylow - 16 * (h - 1) + 16 * r, False, part))
            drawn.append(one)
        return [p for one in drawn for p in one][::-1]

    def lift(legs):
        return -11 if legs == 0x13 else 0 if legs == 0x14 else (-1 if (legs - 0x0A) & 2 else 0)
    green = lambda pcs: [(p[0], 15) + tuple(p[2:]) for p in pcs]     # noqa: E731
    for legs in MK.LEGS:
        for t in MK.TORSOS:
            for fl in (0, 1):
                for left in (0, 1):
                    lg = 0x12 if t == 0x04 and legs != 0x14 else legs
                    if legs == 0x12:
                        continue
                    parts = [(frs[lg], 0, left), (frs[t], lift(legs), left)]
                    if fl and t in MK.GUN_TORSOS:
                        parts.append((frs[t + 5], lift(legs), False))
                    rec(robo_pieces(parts), "RoboCop", 0x100, 0, (legs, t, fl), 0, left)
                    rec(green(robo_pieces(parts)), "RoboCop", 0x100, 15, (legs, t, fl), 0, left)
    for b in MK.BODIES:
        for left in (0, 1):
            rec(robo_pieces([(frs[b], 0, left)]), "RoboCop", 0x100, 0, b, 0, left)
            rec(green(robo_pieces([(frs[b], 0, left)])), "RoboCop", 0x100, 15, b, 0, left)
    m1_robo_codes = {p[0] % n for r in range(len(P.raw)) for p in P.raw[r]}
    # every cell he shows on map 2 (palette 0) against them; a frame of his table holding a missing one, added whole
    shown_robo = defaultdict(int)
    ticks_all = {run: V.read_ticks(A.CAPS[run]) for run in ("m2n", "m2q")}
    for run, tk in ticks_all.items():
        for t, (_, _, ents) in tk.items():
            for code, p, fx, fy, x, y in V.cells_of(ents):
                if p == 0:
                    shown_robo[code % n] += 1
    missing = sorted(c for c in shown_robo if c not in m1_robo_codes)
    frame_codes = {i: {(c & ~1) + k if tall else c for c, dx, dy, tall in fr["pieces"] for k in ((0, 1) if tall else (0,))}
                   for i, fr in enumerate(frs)}
    used_frames = sorted({*MK.LEGS, *MK.TORSOS, *[t + 5 for t in MK.GUN_TORSOS], *MK.BODIES})
    added = []
    for i in sorted(frame_codes):
        if i not in used_frames and frame_codes[i] & set(missing):
            added.append(i)
            for left in (0, 1):
                rec(robo_pieces([(frs[i], 0, left)]), "RoboCop (map 2's frames)", 0x100, 0, i, 0, left)
                rec(green(robo_pieces([(frs[i], 0, left)])), "RoboCop (map 2's frames)", 0x100, 15, i, 0, left)
    still = sorted(c for c in missing if not any(c in frame_codes[i] for i in added))
    robo_check = {"cells_shown": len(shown_robo), "not_in_map1_records": [f"{c:03X}" for c in missing],
                  "frames_added": [f"{i:02X}" for i in added], "cells_in_no_frame": [f"{c:03X}" for c in still],
                  "frames_map1_uses": len(used_frames), "frames_in_his_table": len(frs)}
    M.progress(f"m2f item 5: RoboCop {robo_check}")
    # --- the enemies and the other objects, by (type, +$13) seen
    conv = D.ROOT / "build" / "conv"
    import re
    wheel_dx = int(re.search(r"WHEEL_DX:\s*equ\s*(-?\d+)", (conv / "enemies_spr.inc").read_text()).group(1))

    def comp_cells(typ, f, face, flash=False):
        if typ == 0x05:
            ents = []
            for table, i in zip((0x3900A, 0x39086, 0x390E6), ((1, 1, 1), (2, 1, 2), (3, 2, 3), (4, 2, 4), (5, 3, 5))[f - 1]):
                ents += MK.enemy_ents(prog, L32(table + 4 * (i - 1)), face, 0)
            if flash:
                ents = [(fl, dy, dx, code, 15, cb) for fl, dy, dx, code, pal, cb in ents]
            return MK.mxc06_cells(ents, 0, 0)
        if typ == 0x06:
            rot, t = 1 + (f - 1) // MK.WHEEL_T, (f - 1) % MK.WHEEL_T
            one = MK.mxc06_cells(MK.enemy_ents(prog, L32(0x39182 + 4 * (rot - 1)), False, 0), 0, 0)
            return [(c, p, fx, fy, x - wheel_dx + d, y, fl) for d in (-8 * t, 8 * t) for c, p, fx, fy, x, y, fl in one]
        return MK.mxc06_cells(MK.enemy_ents(prog, L32(L32(0x39716 + 4 * (typ - 0x0D)) + 4 * (f - 1)), face, 4), 0, 0)
    types = {}
    for typ in sorted(seen):
        if typ in NOT_SPRITES:
            types[f"{typ:02X}"] = {"not_sprites": NOT_SPRITES[typ]}
            continue
        s = seen[typ]
        pals = sorted(s["pal"]) + ([15] if s["flash"] and 15 not in s["pal"] else [])
        info = {"palettes_+13": sorted(s["pal"]), "flash": s["flash"], "variants": sorted(s["variants"]),
                "frames_seen": {int(p): sorted(v) for p, v in s["pal"].items()}, "guns": sorted(s["guns"])}
        r0 = len(P.recs)
        try:
            if typ in COMPOSITE:
                nf = MK.COMP_N[typ]
                for f in range(1, nf + 1):
                    for face in (0, 1):
                        rec(comp_cells(typ, f, bool(face))[::-1], "enemies", typ, 4 if typ == 0x0E else 0, f, 0, face)
                        if typ == 0x05 and s["flash"]:
                            rec(comp_cells(typ, f, bool(face), True)[::-1], "enemies", typ, 15, f, 0, face)
                info["frames"] = nf
            else:
                fs = frame_set(prog, typ)
                kinds = sorted({0} | ({k for k in s["guns"] if 0 < k <= 6} if typ in ARMED else set()))
                for opal in pals:
                    for f, at in enumerate(fs, 1):
                        for kind in kinds:
                            for face in (0, 1):
                                g = gun_rec(prog, typ, f, kind) if (typ in ARMED and kind) else None
                                cl = MK.mxc06_cells(MK.enemy_ents(prog, at, bool(face), opal, g), 0, 0)
                                rec(cl[::-1], "enemies", typ, opal, f, kind, face)
                info["frames"], info["gun_kinds"] = len(fs), kinds
        except Exception as ex:          # a type its table does not hold: listed as open
            info["error"] = repr(ex)[:200]
        info["records"] = len(P.recs) - r0
        types[f"{typ:02X}"] = info
    # the solids of round 2's stacks and their pickups (map 1's solid_ents)
    def solid_ents(typ):
        at = L32(0x1B16A + 4 * typ)
        mask, palw = struct.unpack_from(">HH", prog, at)
        ents, i = [], 0
        while struct.unpack_from(">H", prog, at + 4 + 4 * i)[0] != 0xFFFF:
            code = struct.unpack_from(">H", prog, at + 4 + 4 * i)[0]
            dy, dx = struct.unpack_from(">bb", prog, at + 6 + 4 * i)
            ents.append((0x8000 | (0x0800 if mask >> i & 1 else 0) | (0x2000 if typ == 0x0F else 0), dy, dx, code,
                         palw >> 12, 0))
            i += 1
        return ents
    solids = {}
    try:
        for x, crates in crate_stacks(prog, 2):
            for y, t, b in crates:
                for st in ([t] + ([b] if b < 6 else [])):
                    if st not in solids:
                        solids[st] = rec(MK.mxc06_cells(solid_ents(st), 0, 0)[::-1], "solids", 0x102, -1, st)
        for st in (0x0C, 0x0E, 0x0F):          # the standing drum $C, the flying drum's two pictures $E, $F (SO-05)
            if st not in solids:
                solids[st] = rec(MK.mxc06_cells(solid_ents(st), 0, 0)[::-1], "solids", 0x102, -1, st)
    except Exception as ex:
        types["solids_error"] = repr(ex)[:200]
    # shots, bullets, grenades (map 1's), weapon 2's shot by direction
    for code, fx, fy in MK.EBULLETS:
        rec([(code, MK.BULLET_PAL, fx, fy, -8, -8, False)], "shots", 0x101, 4, code)
    for code, fx in MK.SHOTS:
        rec([(code, MK.SHOT_PAL, fx, False, -8, -8, False)], "shots", 0x101, 4, code)
    for at in frame_set(prog, 0x1E)[:4]:
        rec(MK.mxc06_cells(MK.enemy_ents(prog, at, False, 10), 0, 0)[::-1], "shots", 0x1E, 10, at)
    w2 = []
    for wpn in (1, 2):
        for d in range(16):
            at = L32(L32(L32(0x1583E + 4 * wpn) + 4 * d))
            code = struct.unpack_from(">H", prog, at + 8)[0]
            if wpn == 2:
                w2.append(f"{code:03X}")
            rec([(code, MK.SHOT_PAL, 9 <= d <= 15, 5 <= d <= 11, -8, -8, False)], f"weapon {wpn}'s shot", 0x101, 4, d)
    # --- the re-cut with the final banks, the keys and words (map 1's format; bank 1 = bit 14)
    def piece_img(code, pal, fx, fy):
        pens = cells[code % n]
        v = np.where(pens > 0, penmap[pal][pens], 0).astype(np.uint8)
        v = v[:, ::-1] if fx else v
        return np.ascontiguousarray(v[::-1] if fy else v)
    new, NC, rstats = RC.recut_all(P.raw, piece_img, bank_of)
    keys, key_id, recs = [], {}, []
    for pcs in new:
        b = bytearray([len(pcs)])
        for cid, fx, fy, fl, ox, oy in pcs:
            kk = 4 * cid + (2 if fx else 0) + (1 if fy else 0)
            if kk not in key_id:
                key_id[kk] = len(keys)
                keys.append(kk)
            b += struct.pack("<Hbb", MK.piece_word(key_id[kk], NC.banks[cid], fl), ox, oy)
        recs.append(bytes(b))
    words_bank1 = sum(1 for r in recs for k in range(r[0]) if struct.unpack_from("<H", r, 1 + 4 * k)[0] & 0x4000)
    # --- the count: map 2's re-cut cells against map 1's store, and before the re-cut the pairs map 1 converts too
    m1 = set()
    for f in sorted((D.ROOT / "build" / "v9k" / "game").glob("v9c*.bin")):
        raw = f.read_bytes()
        m1 |= {raw[i:i + 128] for i in range(0, len(raw) - 127, 128)}
    robo_ids = {r for g, *_, r in index if g.startswith("RoboCop")}
    cell_users = defaultdict(set)
    for ri, pcs in enumerate(new):
        for cid, *_ in pcs:
            cell_users[cid].add("robo" if ri in robo_ids else "other")
    def orients(img):
        return [bytes(b for row in v for b in pack4([int(x) for x in row]))
                for v in (img, img[:, ::-1], img[::-1], img[::-1, ::-1])]
    in_m1 = [any(o in m1 for o in orients(NC.imgs[c])) for c in range(len(NC.imgs))]
    robo_only = [c for c in range(len(NC.imgs)) if cell_users[c] == {"robo"}]
    others = [c for c in range(len(NC.imgs)) if "other" in cell_users[c]]
    car = np.load(M.OUT / "car.npz")
    n_car = len(car["cells"])
    S1 = np.load(D.ROOT / "build" / "v9k" / "map1" / "sprites.npz")
    m1_pairs = {(int(c), int(p)) for c, p in S1["keys"]}
    m2_pairs = {(p[0] % n, p[1]) for ri in range(len(P.raw)) if ri not in robo_ids for p in P.raw[ri]}
    same, need_map = 0, 0
    for code, p in m2_pairs & m1_pairs:
        pens = cells[code]
        a1 = np.where(pens > 0, S1["penmap"][p][pens], 0)
        a2 = np.where(pens > 0, penmap[p][pens], 0)
        if int(S1["bank_of"][p]) == int(bank_of[p]) and (a1 == a2).all():
            same += 1
        else:
            need_map += 1
    bank_b = lambda k: -(-k * 128 // MK.BANK)                    # noqa: E731
    n_other = len(others)
    n_other_new = sum(1 for c in others if not in_m1[c])
    count = {"cells_after_recut": len(NC.imgs), "robocop_only_cells": len(robo_only),
             "robocop_cells_in_map1_store": sum(1 for c in robo_only if in_m1[c]),
             "other_cells": n_other, "other_cells_in_map1_store": n_other - n_other_new, "car_cells": n_car,
             "ii_own_set": {"cells": n_other + n_car, "bytes": 128 * (n_other + n_car), "banks": bank_b(n_other + n_car)},
             "i_shared": {"cells": n_other_new + n_car, "bytes": 128 * (n_other_new + n_car),
                          "banks": bank_b(n_other_new + n_car)},
             "pairs_before_recut": {"map2_non_robocop": len(m2_pairs), "also_map1": len(m2_pairs & m1_pairs),
                                    "shown_the_same": same, "need_a_pen_map": need_map,
                                    "map2_only": len(m2_pairs - m1_pairs)},
             "keys": len(keys), "records": len(recs), "words_with_bit14": words_bank1}
    M.progress(f"m2f item 9: count {count}")
    # --- the lines over 16 after the re-cut: every tick, each object's picture re-cut (cached), props and van in or out
    hud = json.load(open(M.RUNS / "hud.json"))
    Rn_st = {}
    for ri, run in enumerate(("m2n", "m2q")):
        for row in S.tick_use()["rows"]:
            if row[0] == ri:
                Rn_st[(run, int(row[1]))] = "ABCDEF"[int(row[2])]
    cache, lines = {}, {}
    for run, tk in ticks_all.items():
        trace = CN.read_trace(A.CAPS[run])
        C0 = CN.c0_of(tk, trace, cells)
        for t in sorted(tk):
            sn = Rn_st.get((run, t))
            if sn is None:
                continue
            cx, cy, ents = tk[t]
            objs = trace.get(t, [])
            groups = defaultdict(list)
            for code, p, fx, fy, x, y in V.cells_of(ents):
                if x < -15 or x > 255 or y - A.WIN_TOP < -15 or y - A.WIN_TOP >= A.WIN_H:
                    continue
                kind = "prop" if p in PROP_PALS else "van" if (p in VAN_PALS or (sn == "F" and S.van_cell(code % n, p))) else "play"
                g = CN.attribute(p, x, y, objs, cx, cy, C0)
                groups[(kind, g)].append((code % n, p, fx, fy, x, y))
            cnt = {k: np.zeros(A.WIN_H, int) for k in ("play", "prop", "van")}
            raw = {k: np.zeros(A.WIN_H, int) for k in ("play", "prop", "van")}
            for (kind, g), cl in groups.items():
                cl = cl[::-1]                                      # the front first
                x0, y0 = min(c[4] for c in cl), min(c[5] for c in cl)
                key = tuple((c[0], c[1], c[2], c[3], c[4] - x0, c[5] - y0) for c in cl)
                if key not in cache:
                    pcs = [(piece_img(c[0], c[1], c[2], c[3]) if kind == "play" else
                            np.where(cells[c[0]] > 0, 1, 0).astype(np.uint8)[:, ::-1 if c[2] else 1][::-1 if c[3] else 1],
                            int(bank_of[c[1]]) if kind == "play" and bank_of[c[1]] > 0 else 0, False, c[4] - x0, c[5] - y0)
                           for c in cl]
                    out = RC.recut_group(pcs, RC.Cells(), [])
                    cache[key] = [oy for *_, oy in out]
                for oy in cache[key]:
                    a, b = max(0, oy + y0 - A.WIN_TOP), min(A.WIN_H, oy + y0 - A.WIN_TOP + 16)
                    cnt[kind][a:b] += 1
                for c in cl:
                    a, b = max(0, c[5] - A.WIN_TOP), min(A.WIN_H, c[5] - A.WIN_TOP + 16)
                    raw[kind][a:b] += 1
            hrow = hud[sn]["observed"]
            hl = np.zeros(A.WIN_H, int)
            for r, k_ in hrow["top"]["sprites_a_line_by_block_row"].items():
                hl[16 * int(r):16 * int(r) + 16] += k_
            for r, k_ in hrow["bot"]["sprites_a_line_by_block_row"].items():
                hl[D.BOT:D.BOT + 16] += k_
            lines.setdefault((run, sn), []).append(
                {"before": int(raw["play"].max()), "after": int(cnt["play"].max()),
                 "after_hud": int((cnt["play"] + hl).max()),
                 "after_props_in": int((cnt["play"] + cnt["prop"]).max()),
                 "after_van_in": int((cnt["play"] + cnt["van"]).max()),
                 "after_both_in": int((cnt["play"] + cnt["prop"] + cnt["van"]).max())})
    over = {}
    for (run, sn), L_ in sorted(lines.items()):
        over[f"{run} {sn}"] = {k: {"pct_over16": round(100 * float(np.mean([d[k] > 16 for d in L_])), 1),
                                   "most": max(d[k] for d in L_)} for k in L_[0]} | {"ticks": len(L_)}
    M.progress("m2f item 8: lines over 16 " + "; ".join(f"{k}: before {v['before']['pct_over16']} % after "
                                                         f"{v['after']['pct_over16']} % (+HUD {v['after_hud']['pct_over16']} %, most {v['after_hud']['most']})"
                                                         for k, v in over.items()))
    rs = np.array([s[1] for s in rstats]).reshape(-1, 4) if rstats else np.zeros((0, 4))
    rb = np.array([s[0] for s in rstats]).reshape(-1, 4) if rstats else np.zeros((0, 4))
    res = {"types": types, "solids": {int(k): v for k, v in solids.items()}, "weapon2_codes_by_direction": w2,
           "robocop": robo_check, "count": count, "lines_over_16": over,
           "recut": {"layers": len(rstats), "sprites_before": int(rb[:, 2].sum()), "sprites_after": int(rs[:, 2].sum()),
                     "fullest_line_before": int(rb[:, 1].sum()), "fullest_line_after": int(rs[:, 1].sum())},
           "records_by_group": {g: sum(1 for x in index if x[0] == g) for g in sorted({x[0] for x in index})}}
    imgs = np.array(NC.imgs, np.uint8)
    np.savez_compressed(M.OUT / "sprites2.npz", cells=imgs, cell_bank=np.array(NC.banks, np.uint8),
                        keys=np.array(keys, np.int32), recs=np.array([np.frombuffer(r, np.uint8) for r in recs], dtype=object),
                        index=np.array(json.dumps([[g, int(t), int(p), str(f), int(k), int(fc), int(r)] for g, t, p, f, k, fc, r in index])),
                        bank_of=bank_of, penmap=penmap)
    M.dump(res, M.RUNS / "gen.json")
    M.progress("m2f items 4-9: done")


if __name__ == "__main__":
    main(sys.argv)
