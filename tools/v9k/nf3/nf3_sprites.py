#!/usr/bin/env python3
"""nf3_sprites.py: every sprite picture of round 5 as records of 16 x 16 pieces in the V9990's banks.

    build(fit, car) -> Book: the records and the places (ENTAB numbers, the named tables) that hold them

Round 4's records are round 5's wherever the arcade's pictures are the same, so that one code draws both: every ENTAB number that round 5
uses of round 4's keeps its value (KEEP, TYPES); what only round 4 has is out (FFFFh). Their pieces are read back from round 4's head, in
banks 1 to 3, whose colours round 5 keeps but for one (NAVY). What is round 5's alone stands in numbers that round 4 gives to objects of its own:

- the hostage with +$13 12 (round 4's has 8): her pictures at round 4's numbers;
- the clamps $13 (two frames, both sides), the bar $11 by length, the crane's ball $14 and a link of its chain;
- weapon 2's shot by direction (a crate of the second floor holds the weapon), all of its cells, and the second picture of the flash at the
  sniper's rifle;
- RoboCop's boots and what lies on the floors, without the entries that POWER's bar has on those lines (nf3_hud.py).

A record is a list of pieces (pixels 16 x 16 in the bank's pens, bank 0-3, MXC06's flash, ox, oy), the front piece first."""
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nf3com as C  # noqa: E402
import jy3_sprites as S4  # noqa: E402

J, V, MK, RC = C.J, C.V, C.MK, C.RC
Book = S4.Book
TYPES = (0x01, 0x02, 0x03, 0x04, 0x09, 0x0E, 0x0F, 0x1D, 0x2B)     # drawn through ETYPE; $02 comes by a $2B that changes
ARMED = 0x01                                                       # the one type that the arcade draws with its gun. (nf7) The others' numbers for the guns
#                                                                  1 and 2 are the gunless ones of the same colours: a man thrown ($02) keeps his gun's
#                                                                  number here, and round 4's table has set 0's records there (the blue men went khaki)
HOSTAGE, HOSTAGE_W = 0x04, 12                                      # her +$13 on this map
KEEP = (("EB", "V9_EB_BASE", 9), ("SH", "V9_SH_BASE", 5), ("GR", "V9_GR_BASE", 4), ("EBD", "V9_EBD_BASE", 32), ("EBF", "V9_EBF_BASE", 16),
        ("W1", "V9_W1_BASE", 16), ("ROBO", "V9_ROBOG", 396), ("BODY", "V9_BODYG", 84), ("ROBO3", "M4_ROBO3", 110), ("BLAST", "M4_BLAST", 5),
        ("SPARK", "M4_SPARK", 4), ("SOL", "M4_SOL", 16), ("HELP", "M4_HELP", 1), ("MARK", "M4_MARK", 5), ("HELD", "M4_HELD", 9), ("SLAB", "M4_SLAB", 1),
        ("W3", "M4_W3", 96), ("FB", "M4_FB", 96), ("FBF", "M4_FBF", 9))
CAR = ("CAR", "V9_CAR_BASE", 4)
NEW = (("CLAMP", 4), ("BAR", 5), ("BALL", 1), ("LINK", 1), ("W2", 16), ("FBF2", 9))     # (name, records): at the first numbers free from NEW_AT on
NEW_AT = 2934
HIS = ("ROBO", "BODY", "ROBO3", "HELD")
UP_PUNCH = {((8 * 9 + ti) * 2 + fl) * 2 + 1 for ti in (6, 7, 8) for fl in (0, 1)}      # (hw63p) of ROBO, ((legs - 0Ah) x 9 + torso) x 2 + flash) x 2 + left: the legs
#                                                                  together ($12) under a punch's torsos $15-$17, "left". The arcade has these legs while
#                                                                  the aim is up ($18FF4), which never faces left, so the mirrored ones are free: they are
#                                                                  the punch with the torso a line lower, for the walk's phases 2, 3, 6 and 7 ($19060)
BULLETS = ("EBD", "EBF", "SPARK")                                  # the gunmen's bullets, muzzle flashes and sparks: their cell starts 7 px, not 8,
#                                                                    left of and above their place (MAME n5n 3816: a bullet at (1753, 359) covers
#                                                                    1746-1761); nf3_state.py puts the arcade's cells back by it
BOOTS_OY = -27                                                     # his pieces from this place on reach the window's line 192 on every floor (his
#                                                                  boots, at -16): they do not wear BAR_ENT, POWER's bar's entries there
BAR_ENT = (6, 10, 13, 14, 15)                                      # bank 2's entries that POWER's bar takes from line 192 on (nf3_hud.py)
ON_FLOOR = (0, 1, 2, 5)                                            # the solids in bank 2: what lies on the floors' lines, or slides over them as
#                                                                  the camera climbs. Their colours in BAR_ENT go to a second piece, in bank 1
CLAMP_BANK, BAR_BANK = 1, 1                                        # not bank 2: the HUD's top group has its colours on the lines where they
#                                                                  show from the floor below; bank 1's greys are nearer than bank 3's
BALL_PAL, LINK_CELL = 2, 0x424                                    # the ball's and its chain's palette; the chain's cell
ROW_CLAMP, ROW_BAR, ROW_BALL, ROW_LINK, ROW_LENS = 20, 21, 22, 23, 24                      # their rows in the pen maps, after round 4's twenty
NAVY, NAVY_OF, SKIN = 8, 5, 15                                    # bank 1's entry 8 is his navy here, bank 2's 5: on the middle floors he stands for a
#                                                                  quarter of the round under the HUD's top group, where bank 1 shows him (N3_TMAP),
#                                                                  and round 4's bank 1 has no blue for his gun arm. Round 4's 8 is the light on the skin
#                                                                  of the sniper and the chainsaw man, 1 % of their pixels: the orange SKIN has it (as
#                                                                  light; 14, nearer in hue, is a dark brown and their arms lose their shape)
LENS, LENS_BANK = (5, 6, 7, 8), 3                                  # the clamps' blue lens (pens of palette 12): its cells are whole in bank 3, the only
#                                                                    one with blues, whose greys are nearly bank 1's; so it costs no piece more


def banks_of(m4):
    """The palette's four banks: round 4's, with his navy in bank 1."""
    b = m4.banks()
    b[1][NAVY] = b[2][NAVY_OF]
    return b


def pens_of(cols, bank, use=None):
    """The bank's entry (1-15) nearest to each colour."""
    return V.nearest(np.asarray(cols), np.asarray(bank)[1:]) + 1


def boots(banks):
    """Bank 2's entries for his boots: each of BAR_ENT to the nearest of the rest, but the hit flash's greens and what he does not wear."""
    m = np.arange(16)
    rest = [e for e in range(1, 16) if e not in BAR_ENT + (7, 8, 12)]
    m[list(BAR_ENT)] = [rest[i] for i in V.nearest(V.shown(banks[2][list(BAR_ENT)]), banks[2][rest])]
    return m


def floor_row(banks, p):
    """Bank 1's entries for the arcade's palette p on what lies on the floors: by the arcade's own colours (in round 4's records two browns of the
    pickups are one entry); never his navy."""
    keep = [e for e in range(1, 16) if e != NAVY]
    return np.array([0] + [keep[i] for i in V.nearest(C.pal()[256 + 16 * p + 1:256 + 16 * p + 16], np.asarray(banks[1])[keep])])


def lower(rec):
    """A record of his legs and torso with the torso (all that stands over the legs' 32 lines) a line lower."""
    assert {p[4] for p in rec if p[4] >= -32} == {-32, -16}, rec
    return [p[:4] + (p[4] + (p[4] < -32),) + p[5:] for p in rec]


def solid_cells(typ):
    """The arcade's cells of a solid by their places: {(ox, oy): (pens 16 x 16, palette)}."""
    sys.path.insert(0, str(C.ROOT / "tools/v9k/m2i2"))
    import m2i2_extra as X2
    return {(x, y): (V.cell_pens(J.cells(), c % len(J.cells()), fx, fy), p) for c, p, fx, fy, x, y, b in MK.mxc06_cells(X2._solid_ents(J.prog(), typ), 0, 0)}


def w2_cells(d):
    """Weapon 2's shot in direction d (twice his aim; shot_frames[2]: every age the same), as cells from the shot's place, the back one first."""
    prog = J.prog()
    r = S4.L32(prog, S4.L32(prog, S4.L32(prog, 0x1583E + 4 * 2) + 4 * d))
    ents = []
    while int.from_bytes(prog[r:r + 2], "big") != 0xFFFF:
        w, dy, dx, pw, code = struct.unpack_from(">HhhHH", prog, r)
        ents.append((w | (0x2000 if d >= 9 else 0) | (0x4000 if 5 <= d <= 11 else 0), dy, dx, code, pw >> 12, 0))
        r += 12
    return [(c[0], c[1], c[2], c[3], c[4] - 1, c[5] - 1, c[6]) for c in MK.mxc06_cells(ents, 0, 0)]


def flash2_cells(d):
    """The flash at the sniper's rifle in its third and fourth tick (task_14's list, three classes on), from the projectile's first place."""
    prog = J.prog()
    q = prog[S4.PROJ_DIRS + 12 * d:S4.PROJ_DIRS + 12 * d + 12]
    cls, fx, fy = q[8], bool(q[10]), bool(q[11])
    r = S4.L32(prog, S4.L32(prog, 0x389CE + 4 * 3) + 4 * (cls + 3 if cls <= 3 else cls))
    cs = MK.mxc06_cells(MK.enemy_ents(prog, r, False, 4), 0, 0)
    return [(c[0], c[1], c[2] ^ fx, c[3] ^ fy, -14 - c[4] if fx else c[4], -14 - c[5] if fy else c[5], c[6]) for c in cs]


def build(fit, car=None, log=print):
    m4 = C.Map4()
    banks = banks_of(m4)
    foot = boots(banks)

    def own(name, i, rec):
        """Round 4's record as round 5 has it."""
        rec = [(np.where(p[0] == NAVY, SKIN, p[0]).astype(np.uint8),) + p[1:] if p[1] == 1 and (p[0] == NAVY).any() else p for p in rec]
        if name in BULLETS:                                         # (nf8) round 4's records have them a pixel off
            return [p[:3] + (p[3] + 1, p[4] + 1) + p[5:] for p in rec]
        if name in HIS:
            return [(foot[p[0]].astype(np.uint8),) + p[1:] if p[1] == 2 and p[4] >= BOOTS_OY else p for p in rec]
        if name == "SOL" and i in ON_FLOOR:
            out, arc = [], solid_cells(i)
            for px, b, *q in rec:
                hit = np.isin(px, BAR_ENT) & (b == 2)
                if hit.any():
                    pens, p = arc[tuple(q[1:])]
                    out.append((np.where(hit, floor_row(banks, p)[pens], 0).astype(np.uint8), 1, *q))
                    px = np.where(hit, 0, px).astype(np.uint8)
                out.append((px, b, *q))
            return out
        return rec
    cells, pal = J.cells(), C.pal()
    bk = Book()
    ent = [None] * C.BANK
    at_of = {}

    def copy(at, n, name=""):
        out = []
        for i in range(n):
            low = name == "ROBO" and i in UP_PUNCH
            r = m4.ent[at + i - low]
            ent[at + i] = None if r == 0xFFFF else bk.add(own(name, i, lower(m4.rec(r)) if low else m4.rec(r)))
            out.append(ent[at + i])
        return out
    for name, eq, n in KEEP:
        at_of[name] = (m4.E if eq.startswith("V9_") else m4.O)[eq]
        bk.named[name] = copy(at_of[name], n, name)
    ety = {}
    for t in TYPES:
        at, nf, fl = m4.ety[t]
        npv = 4 if fl & 0x40 else 3 if fl & 1 else 1
        tab = copy(at, npv * nf * 6)
        if t != ARMED:
            ent[at:at + len(tab)] = tab = [tab[i // 6 * 6 + i % 2] for i in range(len(tab))]
        bk.sets[t] = {"at": at, "nf": nf, "npv": npv, "flags": fl, "tab": tab}
        ety[t] = (at, nf, fl)
    # --- round 5's own pictures, cut anew (v9recut.py) into the fewest pieces
    z4 = np.load(C.G4 / "fit4.npz")                                # round 4's pen maps: 0-15 the arcade's palettes, 16-19 its own rows; then
    rows = [r.astype(np.int64) for r in z4["penmap"]] + [np.zeros(16, np.int64)] * 5                                        # this file's
    bank_of = np.concatenate([z4["bank_of"].astype(np.int64), [0] * 5])
    for n in range(len(z4["penmap"])):
        if bank_of[n] == 1:
            rows[n][rows[n] == NAVY] = SKIN

    def row(n, p, bank, colours):
        rows[n] = np.zeros(16, np.int64)
        rows[n][1:] = pens_of(pal[256 + 16 * p + 1:256 + 16 * p + 16], colours)
        bank_of[n] = bank
        return n
    clamp, bar, ball = row(ROW_CLAMP, 12, CLAMP_BANK, banks[CLAMP_BANK]), row(ROW_BAR, 12, BAR_BANK, banks[BAR_BANK]), ROW_BALL
    rows[ball], rows[ROW_LINK] = (np.array(fit["pens"][(k, BALL_PAL)]) for k in ("ball", "link"))
    row(ROW_LENS, 12, LENS_BANK, banks[LENS_BANK])
    raw, where = [], []

    def later(cs, put, as_row=None):
        """cs: cells in the arcade's order (back first)."""
        row_of = lambda c: S4.pal_row(c[0] % len(cells), c[1]) if as_row is None else clamp_row(c[0]) if as_row == clamp else as_row          # noqa: E731
        raw.append([(c[0] % len(cells), row_of(c), c[2], c[3], c[4], c[5], c[6], 0) for c in cs if (cells[c[0] % len(cells)] != 0).any()][::-1])
        where.append(put)

    def piece_img(code, r, fx, fy):
        q = cells[code % len(cells)]
        v = np.where(q > 0, rows[r][q], 0).astype(np.uint8)
        assert (v[q > 0] > 0).all(), (hex(code), r, "a pen with no entry")
        v = v[:, ::-1] if fx else v
        return np.ascontiguousarray(v[::-1] if fy else v)
    for name, n in NEW:
        bk.named[name] = [None] * n

    def slot(name, i):
        def put(r):
            bk.named[name][i] = r
        return put
    for face in (0, 1):
        for f in (1, 2):
            later(C.frame_cells(0x13, f, face), slot("CLAMP", 2 * face + f - 1), clamp)
    for f in range(1, 6):
        later(C.frame_cells(0x11, f), slot("BAR", f - 1), bar)
    later(C.frame_cells(0x14, 1), slot("BALL", 0), ball)
    later([(LINK_CELL, BALL_PAL, False, False, 0, 0, False)], slot("LINK", 0), ROW_LINK)
    for d in range(16):
        later(w2_cells(d), slot("W2", d))
    for d in range(9):
        later(flash2_cells(d), slot("FBF2", d))
    t = bk.sets[HOSTAGE]
    for f in range(1, t["nf"] + 1):
        for face in (0, 1):
            def put(r, f=f, face=face):
                for kind in range(3):
                    t["tab"][((f - 1) * 3 + kind) * 2 + face] = r
            later(C.frame_cells(HOSTAGE, f, face, HOSTAGE_W), put)
    new, NC, st = RC.recut_all(raw, piece_img, bank_of)
    for pcs, put in zip(new, where):
        out = []
        for cid, fx, fy, fl, ox, oy in pcs:
            px = NC.imgs[cid]
            px = px[:, ::-1] if fx else px
            out.append((px[::-1] if fy else px, NC.banks[cid], fl, ox, oy))
        put(bk.add(out))
    ent[t["at"]:t["at"] + len(t["tab"])] = t["tab"]
    at = NEW_AT
    for name, n in NEW:
        while any(v is not None for v in ent[at:at + n]):
            at += 1
        at_of[name] = at
        ent[at:at + n] = bk.named[name]
        at += n
    last = max(i for i, v in enumerate(ent) if v is not None)
    bk.ent, bk.ety, bk.at_of, bk.m4 = ent[:last + 1], ety, at_of, m4
    bk.rows, bk.bank_of, bk.store = np.array(rows), bank_of, m4.store          # (rows: a palette row's 16 entries)
    if car is not None:
        add_car(bk, car)
    return bk


def add_car(bk, car):
    """The police car's four records (nf3_car.py), at round 4's numbers."""
    at = bk.at_of["CAR"] = bk.m4.E[CAR[1]]
    bk.named["CAR"] = [bk.add(r) for r in car["recs"]]
    bk.ent[at:at + CAR[2]] = bk.named["CAR"]


def clamp_row(code):
    """The row of one of the clamps' cells: the lens's are bank 3's."""
    q = J.cells()
    return ROW_LENS if np.isin(q[code % len(q)], LENS).any() else ROW_CLAMP


def pal_row(code, pal, typ=None):
    """The pen maps' row of an arcade cell in an arcade palette, round 4's but for this round's own objects."""
    if pal == 15:
        return 15
    if typ == 0x13:
        return clamp_row(code)
    if typ == 0x14 and code == LINK_CELL:
        return ROW_LINK
    return {0x11: ROW_BAR, 0x14: ROW_BALL}.get(typ) or S4.pal_row(code, pal)


if __name__ == "__main__":
    import nf3_bank0 as B0
    f = B0.fit(range(1), kicks=20)
    b = build(f)
    byp, own, keys = C.C4.by_pixels(b.store), {}, set()
    for r in b.recs:
        for px, bank, fl, ox, oy in r:
            h = byp.get(px.tobytes())
            if h is None:
                for q in range(4):
                    if C.flip(px, q).tobytes() in own:
                        h = (9999 + own[C.flip(px, q).tobytes()], q)
                        break
                else:
                    own[px.tobytes()] = len(own)
                    h = (9999 + own[px.tobytes()], 0)
            keys.add(h)
    print("records", len(b.recs), "ENTAB", len(b.ent), "own cells", len(own), "keys", len(keys))
    print({k: (b.at_of[k], len(v), sum(q is None for q in v)) for k, v in b.named.items()})
    print({f"{t:02X}": (s["at"], s["nf"], s["npv"]) for t, s in b.sets.items()})
    for n in ("CLAMP", "BAR", "BALL", "LINK"):
        print(n, [len(b.recs[r]) for r in b.named[n]])
