#!/usr/bin/env python3
"""ot3_sprites.py: every sprite picture of round 9 as records of 16 x 16 pieces: round 8's book whole, and this round's own behind it.

    build() -> Book: round 8's (tools/v9k/oc3/oc3_sprites.py), its records and numbers as they are, then the new records and numbers

The engine reads round 8's head as it stands (its records, its index, ENTAB, ROBO and BODY) and two banks of this round's right behind it (step ot0's lines of
2026-12-23, 13:20). So whatever rounds 8 and 9 share has round 8's number and record: the throwers, the dome robots, the turrets, the bombs, shells and lobs, the
bar, RoboCop. New entries begin at NEW_AT, new records at REC0: numbers whose place, by the reader's own sums, falls into the new banks. They are:

- the tables of round 8's that need another picture somewhere, whole: the thug $01 (olive as on round 8, and the blue suit, round 4's records) and the thrown
  man $02 (frames 1 to 4), through ETYPE; SOL, the solids by type (type 4);
- MISSILE ($26: 32 pictures of one cell, bank 1's fires; its launch flash is the lob's: LOBF); KID ($27) and PRES ($28), in ETYPE's form too, by colours of
  their own (men()); TANK1 and TANK8, the thug with the flamethrower's tank in olive (round 7's records) and in the suit of palette 8; FLAME, round 7's;
- CAGE, the lift's cage once more, in bank 1: over the shaft it is names of layer A in these same entries (ot3_layers.py cages()), a sprite on the top row.

bk.asked tells which numbers this round can ask for: the cells of round 8's other records give their places in the store to the new ones."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ot3com as C  # noqa: E402
import oc3_sprites as S8  # noqa: E402
import om3_sprites as S7  # noqa: E402
import jy3_sprites as S4  # noqa: E402
import jy3_bank0 as B4  # noqa: E402
import om3_bank0 as B7  # noqa: E402

J, V, RC = C.J, C.V, C.RC
BK2 = C.BANK // 2
IDX0, ENT_AT = 193, 1026                        # in the first new bank: the first index entry's number (3 bytes each: they begin behind the palette and the
#                                                 swaps' runs, at 579), the new entries' place
REC0, NEW_AT = C.BANK + IDX0, 4 * BK2 + ENT_AT // 2                              # the first new record's number, the first new entry's
TABLES = (("T01", 192), ("T02", 96), ("SOL", 16), ("MISSILE", 32), ("KID", 42), ("PRES", 36), ("TANK1", 24), ("TANK8", 24), ("FLAME", 54), ("CAGE", 1))
NF1, NF2 = 16, 4                                # the frames of $01's and $02's rows of ETYPE
TANK_F = (1, 2, 3, 4, 6, 7, 8)                  # the frames that a thug with a gun or a tank shows (5 never comes; 9, in the air over a crate, only to the one of
#                                                 the sixth floor, olive with a tank: nobody else has a crate on his way)
THROWN = (10, 11, 12)                           # the flight of a man whom RoboCop's fist has hit: without his gun, in the suit that he wears (in ot1's runs only
#                                                 olive ones are hit; the other rounds' recordings show the blue one and palette 8's keep theirs)
BLUE_F = TANK_F + THROWN + (13, 14, 15, 16)     # (13-16: the ones that stand and wait)
FLAME_D = (0, 2, 4, 6, 8)                       # the flame's directions by the man's aim (his frames 5 to 8): level, down and, which no recording shows, down across
#                                                 (he aims so at a RoboCop between the two: msx/obj01.asm o1_aim)
NO_SOLID = (5, 6, 10, 11, 12, 13, 14, 15)       # the types of solid that round 9 does not have (it has $0, $1, $4, the crates $7, $8, $9 and what is in them: $1, $2, $3;
#                                                 nobody opens $8 in ot1's runs)
KID_F, PRES_F = 7, 6                            # frames; the entry is ETYPE's: 6 x (frame - 1) + 2 x kind + facing (0: he looks right, 1: left), all kinds alike
ROW_FIRE, ROW_KID, ROW_PRES, ROW_KSKIN, ROW_PSKIN, ROW_KGUN = range(6)       # rows of the pen maps here
BANK_OF = (1, 3, 3, 1, 1, 1)
KID_PAL, PRES_PAL = 2, 5                        # the arcade's palettes
SEEN = {("PRES", f): (1,) if f <= 4 else (0,) for f in range(1, 7)}    # he walks to RoboCop looking left, stands held looking right (every run; the code
#                                                 has no other way: he takes no hit, so that frames 7 to 9 never come: no records)


# The cage's pens (palette 14's) in bank 1's entries: the nearest of those that no run of the bands' and no scene changes while a cage is on the window (4 and 8 are the
# weapon's icon's blues down to MID's line; 14 turns into the men's skin where the last lift is off the window already): six greys, no hue, mean dE 6.7 (in bank 0: 5.9)
CAGE_PENS = {225: 2, 227: 2, 228: 2, 229: 6, 230: 6, 231: 14, 232: 14, 233: 3, 234: 3, 235: 5, 236: 5, 237: 5, 238: 10, 239: 10}


def missile_cells(f):
    return C.frame_cells(C.MISSILE, f, False, 4)


def men_items():
    """The two men's colours: [(palette, pen, colour, weight)], each one's pictures counting alike."""
    out = []
    for typ, p, nf in ((C.KID, KID_PAL, KID_F), (C.PRES, PRES_PAL, 6)):
        h = np.zeros(16)
        for f in range(1, nf + 1):
            img = B7.picture(C.frame_cells(typ, f, False, p))
            h += np.bincount(img[img >= 0] - 256 - 16 * p, minlength=16)
        out += [(p, i, tuple(int(v) for v in C.pal()[256 + 16 * p + i]), h[i] / h.sum()) for i in range(16) if h[i]]
    return out


# The two men's colours: their suits, hair, shoes and shirts have bank 3 (fifteen entries, all of them theirs), their skin bank 1: the four entries that
# are the dome robots' greys and RoboCop's navy in the shaft (FREE1) are four of the skin's five tones on the row, where neither shows; the fifth, the
# lightest, is that bank's own. So 19 of their 21 colours are the arcade's to the V9990's five bits; the two reds of the ties share one.
SKIN = (1, 2, 3, 4, 5)                          # both palettes' pens of the skin, from dark to light
LIGHT = 11                                      # bank 1's entry of the lightest
RED = ((KID_PAL, 14), (PRES_PAL, 14))
GUN_GREY = (KID_PAL, 11)                        # his pistol's dark grey: beside his hand, so in the skin's piece, with bank 1's own dark grey
HIGH = ((24, 2, 3), (19, 19, 19), (25, 25, 25))  # their entries 13, 14, 15: what ends highest over their feet (the tie, a grey, the white): the bottom
#                                                 HUD group's run writes these three first (ot3_hud.py), the others from the line under their feet on
GUN_MOST = 4.0                                  # a cell of the kidnapper's whose pixels are nearer than this (mean dE) in bank 1 alone is one piece there: his pistol


def men(order=None):
    """{"pens": {palette: [pen -> entry]}, "bank": bank 3 (16 x 3, 5 bits), "skin": bank 1's four on the row, ...}; order[k]: the k-th colour's entry of bank 3."""
    it, pal = men_items(), C.pal()
    cols, of = [], {}
    red = [q for q in it if (q[0], q[1]) in RED]
    for p, i, c, w in it:
        if i in SKIN or (p, i) == GUN_GREY:
            continue
        k = "red" if (p, i) in RED else c
        if k not in cols:
            cols.append(k)
        of[p, i] = cols.index(k)
    assert len(cols) == 15, len(cols)
    lr, la = V.lab(np.array([q[2] for q in red], float)), V.lab(V.shown(B4.ALL5).astype(float))
    best = B4.ALL5[int(sum(((la - x) ** 2).sum(1) for x in lr).argmin())]                   # (halfway: both ties stay red)
    col = [np.asarray(best) if k == "red" else V.to5(np.array([k]))[0] for k in cols]
    if order is None:                                               # by lightness, the darkest first, but for HIGH
        key = lambda k: (HIGH.index(tuple(int(v) for v in col[k])) + 1 if tuple(int(v) for v in col[k]) in HIGH else 0, float(V.lab(V.shown(np.asarray(col[k])[None]))[0, 0]))    # noqa: E731
        rank = sorted(range(15), key=key)
        order = [rank.index(k) + 1 for k in range(15)]
    order = list(order)
    bank = np.zeros((16, 3), np.int64)
    for k, e in enumerate(order):
        bank[e] = col[k]
    b1 = np.load(C.G8 / "fit8.npz")["last1"].astype(np.int64)
    skin = np.array([V.to5(pal[256 + 16 * KID_PAL + i][None])[0] for i in SKIN[:4]])
    b1[list(S8.FREE1)] = skin
    to1 = {i: S8.FREE1[k] for k, i in enumerate(SKIN[:4])}
    to1[SKIN[4]] = LIGHT
    pens = {p: [0] * 16 for p in (KID_PAL, PRES_PAL)}
    for (p, i), k in of.items():
        pens[p][i] = order[k]
    gun = [0] * 16                                                  # the pistol's cells: every pen of his in bank 1
    for p, i, c, w in it:
        if p == KID_PAL:
            es = [e for e in range(1, 16) if e not in S8.FREE1]
            gun[i] = to1.get(i) or es[int(V.nearest(np.array([c]), b1[es])[0])]
    skins = {p: [0] + [to1.get(i, 0) for i in range(1, 16)] for p in (KID_PAL, PRES_PAL)}
    skins[KID_PAL][GUN_GREY[1]] = gun[GUN_GREY[1]]
    return {"pens": pens, "skin_pens": skins, "gun": gun, "bank": bank, "skin": skin, "bank1": b1, "order": order}


def men_loss(m):
    """The mean dE of each man's pixels, and the worst colours."""
    lab = lambda c: V.lab(V.shown(np.asarray(c)[None]).astype(float))[0]                                             # noqa: E731
    out, worst = {}, []
    for p, i, c, w in men_items():
        e = m["skin_pens"][p][i]
        d = float(np.sqrt(((V.lab(np.array([c], float))[0] - lab(m["bank1"][e] if e else m["bank"][m["pens"][p][i]])) ** 2).sum()))
        out[p] = out.get(p, 0) + w * d
        worst.append((round(d, 1), c))
    return {("kidnapper" if p == KID_PAL else "president"): round(float(v), 2) for p, v in out.items()}, sorted(worst, reverse=True)[:5]


def book8():
    """Round 8's book as its maker has it (under its own map's palette and runs)."""
    keep = C.J.RUNS, C.J.STAGE, C.J.OUT, C.C8.pal, C.C7.pal, C.C3.pal
    pal6 = C.V.load_palette(C.WORK / "oc1_runs/mame/n8n", 40).astype(np.int64)
    C.J.RUNS, C.J.STAGE, C.J.OUT = C.WORK / "oc1_runs/mame", 6, C.WORK / "oc1_runs/out"
    C.C8.pal = C.C7.pal = C.C3.pal = lambda: pal6
    try:
        z = np.load(C.G8 / "fit8.npz")
        return S8.place(S8.build({"pens": {"cage": {int(p): int(e) for p, e in z["cage"]}}}))
    finally:
        C.J.RUNS, C.J.STAGE, C.J.OUT, C.C8.pal, C.C7.pal, C.C3.pal = keep


def asked(bk):
    """The numbers that round 9 can ask for: round 8's that it shares, and all of its own (their records' cells stand in the store)."""
    out = {n for n in range(NEW_AT, len(bk.ent)) if bk.ent[n] is not None}
    for t in (0x0E, 0x1D):
        out |= {bk.sets[t]["at"] + i for i in range(6 * bk.sets[t]["nf"])}
    for k, tab in bk.named.items():
        if k in ("ROBO", "BODY"):
            out |= {f"{k}+{i}" for i in range(len(tab))}
        elif bk.at_of[k] < NEW_AT and k not in ("FB", "FBF", "FBF2", "SOLF"):
            out |= {bk.at_of[k] + i for i in range(len(tab))}
    return out


def men_rows(q, p, rows, shown1):
    """The rows of the pen maps that a cell of the men's is drawn with: bank 1 alone, bank 3 alone, or its skin in bank 1 and the rest in bank 3.
    rows: the pen maps, this round's six the last; shown1: the men's bank 1, in Lab."""
    R = lambda k: len(rows) - len(BANK_OF) + k                                                                       # noqa: E731
    u, c = np.unique(q[q > 0].astype(np.int64), return_counts=True)
    if p == KID_PAL:
        d = np.sqrt(((V.lab(C.pal()[256 + 16 * p + u].astype(float)) - shown1[rows[R(ROW_KGUN)][u]]) ** 2).sum(1))
        if len(u) and float((d * c).sum() / c.sum()) < GUN_MOST:
            return [R(ROW_KGUN)]
    has = rows[R(ROW_KSKIN if p == KID_PAL else ROW_PSKIN)][u] > 0
    out = [R(ROW_KID if p == KID_PAL else ROW_PRES)] if (~has).any() else []
    return out + ([R(ROW_KSKIN if p == KID_PAL else ROW_PSKIN)] if has.any() else [])


def tank_cells(f, face, pal):
    """The thug with the flamethrower's tank on his back, in the suit of a palette."""
    from enemy_frames import frame_set, gun
    prog = J.prog()
    return C.MK.mxc06_cells(C.MK.enemy_ents(prog, frame_set(prog, 1)[f - 1], bool(face), pal, gun(prog, 1, f, S7.TANK)), 0, 0)


def still_solid(bk, i):
    """A pickup that lies on a floor, by round 8's way (oc3_sprites.py solid()): each colour in the nearest of the entries that no run of the HUD's changes, a piece
    for each bank it needs. (In round 4's record type 4 wears two entries of POWER's bar, and here it stands on the bar's lines.)"""
    import nf3_sprites as S5
    fb, out = bk.m4.banks(), []
    for (ox, oy), (pens, p) in S5.solid_cells(i).items():
        to = np.zeros(16, np.int64)
        for pen in np.unique(pens[pens > 0]).tolist():
            b, e = S8.STILL[int(V.nearest(C.pal()[256 + 16 * p + pen][None], np.array([fb[b][e] for b, e in S8.STILL]))[0])]
            to[pen] = 16 * b + e
        bk.solids[(i, ox, oy)] = to
        v = to[pens]
        for b in range(4):
            px = np.where((v >> 4 == b) & (v > 0), v & 15, 0).astype(np.uint8)
            if px.any():
                out.append((px, b, False, ox, oy))
    return out


def build(m=None, bk=None):
    """m: men()'s answer (its entries' numbers final); bk: round 8's book."""
    m, bk = m or men(), bk or book8()
    cells, n, m4 = J.cells(), len(J.cells()), bk.m4
    z8 = np.load(C.G8 / "fit8.npz")
    at_rows = len(z8["penmap"])                                     # round 8's rows, then the men's
    rows = np.concatenate([z8["penmap"].astype(np.int64), np.zeros((len(BANK_OF), 16), np.int64)])
    bank_of = np.concatenate([z8["bank_of"].astype(np.int64), BANK_OF])
    R = lambda k: at_rows + k                                                                                        # noqa: E731
    rows[R(ROW_KID)], rows[R(ROW_PRES)] = m["pens"][KID_PAL], m["pens"][PRES_PAL]
    rows[R(ROW_KSKIN)], rows[R(ROW_PSKIN)] = m["skin_pens"][KID_PAL], m["skin_pens"][PRES_PAL]
    rows[R(ROW_KGUN)] = m["gun"]
    rows[S8.ROW_CAGE], bank_of[S8.ROW_CAGE] = [CAGE_PENS.get(224 + i, 0) for i in range(16)], 1            # (round 8's record of it is not asked for)
    shown1 = V.lab(V.shown(m["bank1"]).astype(float))

    def ways(code, p):
        return men_rows(cells[code % n], p, rows, shown1)
    raw, where = [], []

    def later(name, i, cs, how):
        """cs: cells in the arcade's order (back first); how: a cell's rows."""
        raw.append([(c[0] % n, r, c[2], c[3], c[4], c[5], c[6], 0) for c in cs if (cells[c[0] % n] != 0).any() for r in how(c)][::-1])
        where.append((name, i))

    def piece_img(code, r, fx, fy):
        q = cells[code % n]
        v = np.where(q > 0, rows[r][q], 0).astype(np.uint8)
        other = {ROW_KID: ROW_KSKIN, ROW_PRES: ROW_PSKIN, ROW_KSKIN: ROW_KID, ROW_PSKIN: ROW_PRES}.get(r - at_rows)
        assert ((v > 0) | (q == 0) | (other is not None and rows[R(other)][q] > 0)).all(), (hex(code), r, "a pen with no entry")
        v = v[:, ::-1] if fx else v
        return np.ascontiguousarray(v[::-1] if fy else v)
    for f in range(1, 33):
        later("MISSILE", f - 1, missile_cells(f), lambda c: [S8.ROW_FIRE])
    for f in range(1, KID_F + 1):
        for face in (0, 1):
            later("KID", 6 * (f - 1) + face, C.frame_cells(C.KID, f, face, KID_PAL), lambda c: ways(c[0], KID_PAL))
    for (name, f), faces in SEEN.items():
        for face in faces:
            later(name, 6 * (f - 1) + face, C.frame_cells(C.PRES, f, face, PRES_PAL), lambda c: ways(c[0], PRES_PAL))
    for f in TANK_F:
        for face in (0, 1):
            for name, p in (("TANK1", 10), ("TANK8", 8)):
                later(name, 2 * (f - 1) + face, tank_cells(f, face, p), lambda c: [S4.pal_row(c[0] % n, c[1])])
    for f in THROWN:
        for face in (0, 1):
            later("TANK8", 2 * (f - 1) + face, tank_cells(f, face, 8), lambda c: [S4.pal_row(c[0] % n, c[1])])
    for d in FLAME_D:
        for age in range(6):
            later("FLAME", 6 * d + age, S7.flame_cells(d, age), lambda c: [S8.ROW_FIRE if c[1] == 4 else S4.pal_row(c[0] % n, c[1])])
    later("CAGE", 0, S8.CAGE, lambda c: [S8.ROW_CAGE])
    new, NC, _ = RC.recut_all(raw, piece_img, bank_of)
    bk.n8, bk.e8, bk.e_sol = len(bk.recs), len(bk.ent), bk.at_of["SOL"]
    assert bk.e8 <= BK2, bk.e8
    bk.men, bk.rows, bk.bank_of = m, rows, bank_of
    have = {tuple((p[0].tobytes(),) + tuple(p[1:]) for p in r): i for i, r in enumerate(bk.recs)}

    def add(rec):
        k = tuple((p[0].tobytes(),) + tuple(p[1:]) for p in rec)
        if k not in have:
            have[k] = len(bk.recs)
            bk.recs.append(rec)
        return have[k]
    ent8, at = list(bk.ent), NEW_AT
    old1, old2, sol8 = bk.sets[0x01], bk.sets[0x02], bk.named["SOL"]
    for name, size in TABLES:
        bk.at_of[name], bk.named[name] = at, [None] * size
        at += size
    for pcs, (name, i) in zip(new, where):
        out = []
        for cid, fx, fy, fl, ox, oy in pcs:
            px = NC.imgs[cid]
            px = px[:, ::-1] if fx else px
            out.append((px[::-1] if fy else px, NC.banks[cid], fl, ox, oy))
        bk.named[name][i] = add(out)
    for name in ("TANK1", "TANK8"):                                 # (a frame that never comes shows the one before it)
        tab = bk.named[name]
        for i in range(2, len(tab)):
            tab[i] = tab[i] if tab[i] is not None else tab[i - 2]
    for name, nf in (("KID", KID_F), ("PRES", PRES_F)):             # ETYPE's form: every kind alike; a facing that never comes shows the other one
        tab = bk.named[name]
        for f in range(nf):
            two = [tab[6 * f], tab[6 * f + 1]]
            two = [q if q is not None else two[1 - k] for k, q in enumerate(two)]
            tab[6 * f:6 * f + 6] = two * 3
    # $01: set 0 olive, round 8's records; set 1 the blue suit, round 4's; $02 (a shot man who falls: frames 3 and 4 alone): round 8's, but for set 1, round
    # 4's. What never comes shows a frame like it, or the kind that comes: the olive ones have the gun 1 or a tank, the blue ones 1 or 2 (their records at $10708)
    rec4 = lambda i: None if m4.ent[i] == 0xFFFF else m4.rec(m4.ent[i])                                                 # noqa: E731
    t1, t2 = bk.named["T01"], bk.named["T02"]
    for f in range(1, NF1 + 1):
        for e in (0, 1):
            for k in range(3):
                g = 4 if f == 5 else f
                t1[6 * (f - 1) + 2 * k + e] = old1["tab"][6 * (g - 1) + 2 * (g not in (9, *THROWN)) + e]
                g = 2 if g == 9 else g
                if g in BLUE_F:
                    t1[6 * (NF1 + f - 1) + 2 * k + e] = add(rec4(old1["at"] + 6 * (old1["nf"] + g - 1) + 2 * max(k, 1) + e))
                else:
                    t1[6 * (NF1 + f - 1) + 2 * k + e] = t1[6 * (f - 1) + 2 * k + e]
    for f in (9, *THROWN):                                          # (without the tank)
        bk.named["TANK1"][2 * (f - 1):2 * f] = t1[6 * (f - 1):6 * (f - 1) + 2]
    for p in range(4):
        for f in range(1, NF2 + 1):
            for i in range(6):
                k = 6 * (old2["nf"] * p + max(f, 3) - 1) + i
                if p == 1:
                    t2[6 * (NF2 * p + f - 1) + i] = add(rec4(old2["at"] + 6 * (old2["nf"] * p + max(f, 3) - 1) + i % 2))
                else:
                    t2[6 * (NF2 * p + f - 1) + i] = old2["tab"][k] if p != 2 else old2["tab"][6 * (max(f, 3) - 1) + i]
    # the solids: round 8's by type; $4 is this round's; the types that never come show nothing
    bk.named["SOL"][:] = [None if i in NO_SOLID else sol8[i] for i in range(16)]
    bk.named["SOL"][4] = add(still_solid(bk, 4))
    bk.ent = ent8 + [None] * (NEW_AT - len(ent8)) + [r for name, _ in TABLES for r in bk.named[name]]
    bk.ety = dict(bk.ety)
    for t, name, nf, npv, fl in ((0x01, "T01", NF1, 2, bk.ety[0x01][2]), (0x02, "T02", NF2, 4, bk.ety[0x02][2]), (C.KID, "KID", KID_F, 1, 0xA0), (C.PRES, "PRES", PRES_F, 1, 0x80)):
        bk.ety[t] = (bk.at_of[name], nf, fl)
        bk.sets[t] = {"at": bk.at_of[name], "nf": nf, "npv": npv, "flags": fl, "tab": bk.named[name]}
    for t in (0x0F, 0x2B):                                          # round 8's that never come here
        bk.ety.pop(t)
    bk.asked = asked(bk)
    return bk


def widths(b, name):
    """The most pieces on a line of each picture of a table."""
    out = {}
    for i, r in enumerate(b.named[name]):
        if r is not None:
            n = np.zeros(160, int)
            for px, bank, fl, ox, oy in b.recs[r]:
                n[oy + 120:oy + 136] += 1
            out[i] = int(n.max())
    return out


if __name__ == "__main__":
    m = men()
    print("the men's bank 3:", " ".join("%d,%d,%d" % tuple(q) for q in m["bank"][1:].tolist()), "; skin in bank 1:", m["skin"].tolist(), men_loss(m))
    b = build(m)
    print("records", len(b.recs), "of round 8's", b.n8, "ENTAB", len(b.ent), "asked of round 8's", len(b.asked))
    print("pieces a line", {k: widths(b, k) for k in ("KID", "PRES")})
