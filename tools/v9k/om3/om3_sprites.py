#!/usr/bin/env python3
"""om3_sprites.py: every sprite picture of round 7 as records of 16 x 16 pieces in the V9990's banks.

    build(fit) -> Book: the records and the places (ENTAB numbers, the named tables) that hold them

Round 4's records are round 7's wherever the arcade's pictures are the same, so that one code draws both: every ENTAB number that round 7
uses of round 4's keeps its value (KEEP, TYPES), as do round 5's for weapon 2's shot and the sniper's second flash (OF5); what round 7 never
shows is out (FFFFh). Banks 1 to 3 are round 4's, but for four entries of bank 1 (FREE1): on this map only the sniper wears
them, long gone at camera x 800, where the last scene of the walk begins; from there on they hold the dome robots' greys (the arcade's
palette 13, which had no place in the banks) and RoboCop's navy, for his jumps on the bridge under the HUD's top group (N7_TMAP). So the car,
who meets the sniper on the screen here, has left bank 1: it is drawn in bank 0, whose greys are its own, and needs no band of the HUD's kind.

Round 7's own pictures stand at numbers from NEW_AT on:
- the dome robot $1C (palette 13: bank 1) and the flame over its ninth picture; its bomb; the bomb's burst is the explosion's record;
- the thug and the gunman with the flamethrower's tank on the back; the flame by direction and age;
- the turret $1F by its seven ways and its shell; the spike $17 by its height; the bridge's boxes $1B: bank 0, for the scenery's greys;
- the boss's lob and the flash at its mouth; his cannon's shots are round 4's fireball (N7_FB, N7_FBF, N7_FBF2);
- the flights' covering cells.

A record is a list of pieces (pixels 16 x 16 in the bank's pens, bank 0-3, MXC06's flash, ox, oy), the front piece first."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import om3com as C  # noqa: E402
import jy3_sprites as S4  # noqa: E402
import nf3_sprites as S5  # noqa: E402

J, V, MK, RC, L32 = C.J, C.V, C.MK, C.RC, S4.L32
TYPES = (0x01, 0x02, 0x08, 0x0E, 0x0F, 0x1D, 0x2B)                 # drawn through ETYPE
KEEP = tuple(q for q in S5.KEEP if q[0] not in ("HELP", "HELD", "SLAB"))
OF5 = (("W2", 2945, 16), ("FBF2", 2961, 9))                        # round 5's numbers
CAR = S5.CAR
NEW_AT = 3358                                                      # the first number after round 4's last
FREE1 = (4, 8, 13, 14)                                             # bank 1's entries that the last scene has for itself
NAVY = 8                                                           # of them his navy: round 5's entry for it
FIRE = [e for e in range(1, 16) if e not in FREE1]                 # what a picture shown over the whole map may wear in bank 1
ROW_ROBOT, ROW_TURRET, ROW_SPIKE, ROW_BOX, ROW_FIRE, ROW_CAR = 20, 21, 22, 23, 24, 25      # rows of the pen maps after round 4's twenty
ROWS = 27                                                          # (the car's two palettes: ROW_CAR, + 1)
TANK = 6                                                           # the gun number of the flamethrower's tank
ARMED = ((2, 1, 1), (2, 2, 1), (2, 1, 2), (2, 2, 2), (8, 1, 2), (8, 2, 2), (8, 3, 2))  # (type, frame, gun): the window's men, whose frames
#                                                                    past these have no gun in the arcade's table
OWN_ROWS = {0x1C: ROW_ROBOT, 0x1F: ROW_TURRET, 0x17: ROW_SPIKE, 0x1B: ROW_BOX}
CAR_TYPE = 0x19
SPIKE_BLUE = (5, 6, 7, 8)                                          # palette 12's blues


def frames4(typ):
    """The frame table of the types whose pictures have the two-word entries of $39716 (0Dh and up): {frame: record}."""
    return L32(J.prog(), 0x39716 + 4 * (typ - 0x0D))


def observed():
    """om1's pictures: {(type, frame, +$13, facing, gun, palette): [(code, palette, flip x, flip y, dx, dy, blink)]} in the arcade's order."""
    z = np.load(J.OUT / "objs.npz")
    out = {}
    for k, p in zip(z["keys"], z["pics"]):
        k = json.loads(str(k))
        if k[0] == "o":
            out.setdefault((k[1], k[2], k[3], k[4], k[5], k[6]), [tuple(q) for q in json.loads(str(p))])
    return out


def robot_cells(f):
    """The robot's picture f (0-8): 2 x 2 cells, codes in columns from $60A on, without $612 and $613, its bomb's."""
    return [(0x60A + 4 * f + 2 * (f > 1) + 2 * c + r, 13, False, False, 16 * c - 16, 16 * r - 32, False) for c in (0, 1) for r in (0, 1)]


def rfire_cells(k):
    """The flame over its picture 8 (0-3): 2 x 3 cells from $630 on."""
    c0 = 0x630 + 6 * k
    at = ((0, 0), (1, 0), (0, 1), (0, 2), (1, 1), (1, 2))          # (column, row) of the six codes
    return [(c0 + i, 4, False, False, 16 * c - 16, 16 * r - 48, False) for i, (c, r) in enumerate(at)]


def armed_cells(typ, f, face, kind=TANK):
    """A frame of $01, $02 or $08 with the gun of its number (1 a pistol, 2 the submachine gun, 6 the flamethrower's tank), +$13 10."""
    from enemy_frames import frame_set, gun
    prog = J.prog()
    return MK.mxc06_cells(MK.enemy_ents(prog, frame_set(prog, typ)[f - 1], bool(face), 10, gun(prog, typ, f, kind)), 0, 0)


def shot_dir(d):
    """An enemy shot's class and flips by its direction (0 right, 4 down, 8 left, 12 up)."""
    q = J.prog()[S4.PROJ_DIRS + 12 * d:S4.PROJ_DIRS + 12 * d + 12]
    return q[8], bool(q[10]), bool(q[11])


def flipped(cs, fx, fy, w=-14):
    return [(c[0], c[1], c[2] ^ fx, c[3] ^ fy, w - c[4] if fx else c[4], w - c[5] if fy else c[5], c[6]) for c in cs]


def flame_cells(d, age):
    """The flame (shot 6) in direction d by age (0-5)."""
    prog = J.prog()
    cls, fx, fy = shot_dir(d)
    r = L32(prog, L32(prog, L32(prog, 0x3893E + 4 * 6) + 4 * cls) + 4 * age)
    return flipped(MK.mxc06_cells(MK.enemy_ents(prog, r, False, 4), 0, 0), fx, fy)


def shell_cells(d):
    """The turret's shell (shot 5): one cell by direction."""
    prog = J.prog()
    cls, fx, fy = shot_dir(d)
    at = L32(prog, L32(prog, 0x3893E + 4 * 5) + 4 * cls)
    return [(int.from_bytes(prog[at + 4:at + 6], "big"), 4, fx, fy, -7, -7, False)]


def ball_cells(k, fx, off):
    """The robot's bomb and the boss's lob: one ball, two pictures that change at every tick."""
    return [(0x612 + k, 4, fx, False, off, off, False)]


def lobfire_cells(step, left):
    """The flash at the lob's mouth, from the shot's first place: four pictures of three ticks each."""
    prog = J.prog()
    r = L32(prog, L32(prog, 0x389CE + 4 * 7) + 4 * (1 + 3 * step))
    return flipped(MK.mxc06_cells(MK.enemy_ents(prog, r, False, 4), 0, 0), left, False)


def last_colours(m4, log=print):
    """Bank 1's four entries from the last scene on: his navy, and the best three for the robots' pixels beside the rest of the bank."""
    cells, pal = J.cells(), C.pal()
    n = np.zeros(16)
    for f in range(9):
        for c in robot_cells(f):
            n += np.bincount(cells[c[0]].ravel(), minlength=16)
    n[0] = 0
    p = np.nonzero(n)[0]
    b1 = m4.banks()[1].copy()
    navy = m4.banks()[2][5]
    three = [e for e in FREE1 if e != NAVY]
    fixed = np.concatenate([b1[FIRE], navy[None]])
    b1[three] = V.fit_bank(pal[256 + 16 * 13 + p].astype(np.float64), n[p], 3, fixed5=fixed, restarts=40)[0]
    b1[three] = b1[three][np.argsort(b1[three].sum(1))]
    b1[NAVY] = navy
    return b1


def car_cells(f):
    """The police car's picture f (0-3)."""
    prog = J.prog()
    return MK.mxc06_cells(MK.enemy_ents(prog, MK.frame_set(prog, CAR_TYPE)[f], False, 5), 0, 0)


def two_a_line(rec, rows=(-61, -45, -29, -13)):
    """(om4b) A record cut again at these lines, two pieces wide at the most. The trooper's frame 3 with his gun in hand is 33 dots wide on one line of his 48,
    29 over his feet, and takes three pieces on 16 lines; under the HUD's top group, where he hovers, that is one trooper less at a time. Cut so it has two
    on every line, one piece more in all, and lacks one dot, the dark edge of the pack on his back on that line. -> (the record, the dots left out)"""
    big, (bank, fl) = np.zeros((128, 128), np.uint8), rec[0][1:3]
    assert all(p[1:3] == (bank, fl) for p in rec), "pieces of two banks"
    for px, _, _, ox, oy in rec[::-1]:
        q = big[80 + oy:96 + oy, 64 + ox:80 + ox]
        q[px > 0] = px[px > 0]
    out, lost, seen = [], 0, 0
    for y in rows:
        a = big[80 + y:96 + y]
        seen += int((a > 0).sum())
        xs = np.flatnonzero(a.any(axis=0))
        x0, x1 = int(xs[0]), int(xs[-1]) + 1
        while x1 - x0 > 32:                                         # the side that has the fewer dots there
            left = (a[:, x0] > 0).sum() <= (a[:, x1 - 1] > 0).sum()
            lost += int((a[:, x0 if left else x1 - 1] > 0).sum())
            x0, x1 = x0 + left, x1 - (not left)
        for x in range(x0, x1, 16):
            if a[:, x:min(x + 16, x1)].any():
                px = np.zeros((16, 16), np.uint8)
                px[:, :min(16, x1 - x)] = a[:, x:min(x + 16, x1)]
                out.append((px, bank, fl, x - 64, y))
    assert seen == (big > 0).sum(), "dots over or under these lines"
    return out, lost


def build(fit, log=print):
    m4 = C.C3.Map4()
    cells, pal, n = J.cells(), C.pal(), len(J.cells())
    bk = S5.Book()
    ent, at_of = [None] * C.BANK, {}

    def own(name, i, rec):
        if name in S5.BULLETS:                                      # (nf8: round 4's records have them a pixel off)
            return [p[:3] + (p[3] + 1, p[4] + 1) + p[5:] for p in rec]
        return rec

    def copy(at, k, name=""):
        out = []
        for i in range(k):
            low = name == "ROBO" and i in S5.UP_PUNCH               # (hw63p: the punch with the torso a line lower)
            r = m4.ent[at + i - low]
            ent[at + i] = None if r == 0xFFFF else bk.add(own(name, i, S5.lower(m4.rec(r)) if low else m4.rec(r)))
            out.append(ent[at + i])
        return out
    for name, eq, k in KEEP:
        at_of[name] = (m4.E if eq.startswith("V9_") else m4.O)[eq]
        bk.named[name] = copy(at_of[name], k, name)
    ety = {}
    for t in TYPES:
        at, nf, fl = m4.ety[t]
        npv = 4 if fl & 0x40 else 3 if fl & 1 else 1
        tab = copy(at, npv * nf * 6)
        if t not in (0x01, 0x02):                                   # (nf7: a type without a gun shows the gunless picture whatever its number says;
            ent[at:at + len(tab)] = tab = [tab[i // 6 * 6 + i % 2] for i in range(len(tab))]                                  # $02 has one here)
        bk.sets[t] = {"at": at, "nf": nf, "npv": npv, "flags": fl, "tab": tab}
        ety[t] = (at, nf, fl)
    # --- the pen maps: round 4's rows, then this round's own
    z4 = np.load(C.G4 / "fit4.npz")
    rows = [r.astype(np.int64) for r in z4["penmap"]] + [np.zeros(16, np.int64) for _ in range(ROWS - len(z4["penmap"]))]
    bank_of = np.concatenate([z4["bank_of"].astype(np.int64), [1, 0, 0, 0, 1, 0, 0]])
    bk.last1 = last_colours(m4)
    rows[ROW_ROBOT][1:] = V.nearest(pal[256 + 16 * 13 + 1:256 + 16 * 14], bk.last1[1:]) + 1
    rows[ROW_FIRE][1:] = np.array(FIRE)[V.nearest(pal[256 + 16 * 4 + 1:256 + 16 * 5], m4.banks()[1][FIRE])]
    for r, who in ((ROW_TURRET, "turret"), (ROW_SPIKE, "spike"), (ROW_BOX, "box")):
        for p, e in fit["pens"][who].items():
            rows[r][p % 16] = e
    for p, e in fit["pens"]["car"].items():
        rows[ROW_CAR + p // 16 - 4][p % 16] = e
    raw, where = [], []

    def later(cs, put, row=None):
        """cs: cells in the arcade's order (back first); row: their pen maps' row, a number or a function of the cell."""
        rw = (lambda c: S4.pal_row(c[0] % n, c[1])) if row is None else row if callable(row) else (lambda c: row)
        raw.append([(c[0] % n, rw(c), c[2], c[3], c[4], c[5], c[6], 0) for c in cs if (cells[c[0] % n] != 0).any()][::-1])
        where.append(put)

    def piece_img(code, r, fx, fy):
        q = cells[code % n]
        v = np.where(q > 0, rows[r][q], 0).astype(np.uint8)
        assert (v[q > 0] > 0).all(), (hex(code), r, "a pen with no entry")
        v = v[:, ::-1] if fx else v
        return np.ascontiguousarray(v[::-1] if fy else v)

    def slot(name, size):
        bk.named.setdefault(name, [None] * size)

        def to(i):
            def put(r):
                bk.named[name][i] = r
            return put
        return to
    fire = lambda c: ROW_FIRE if c[1] == 4 else S4.pal_row(c[0] % n, c[1])                                           # noqa: E731
    s = slot("W2", 16)
    for d in range(16):
        later(S5.w2_cells(d), s(d))
    s = slot("FBF2", 9)
    for d in range(9):
        later(S5.flash2_cells(d), s(d))
    s = slot("ROBOT", 9)
    for f in range(9):
        later(robot_cells(f), s(f), ROW_ROBOT)
    s = slot("RFIRE", 4)
    for k in range(4):
        later(rfire_cells(k), s(k), fire)
    s = slot("BOMB", 2)
    for k in (0, 1):
        later(ball_cells(k, False, -8), s(k), fire)
    for name, typ, nf in (("TANK1", 0x01, 16), ("TANK2", 0x02, 7)):
        s = slot(name, 2 * nf)
        for f in range(1, nf + 1):
            for face in (0, 1):
                later(armed_cells(typ, f, face), s(2 * (f - 1) + face))
    # the men at the windows with their guns in hand: round 4 never sees them so, its numbers show them without
    for typ, f, kind in ARMED:
        t = bk.sets[typ]
        for face in (0, 1):
            i, bare = ((f - 1) * 3 + kind) * 2 + face, (f - 1) * 6 + face
            same = [t["at"] + 6 * t["nf"] * st + i for st in range(t["npv"]) if t["tab"][6 * t["nf"] * st + bare] == t["tab"][bare]]

            def put(r, same=same):
                for k in same:
                    ent[k] = r
            put.narrow = (typ, f) == (8, 3)
            later(armed_cells(typ, f, face, kind), put)
    s = slot("FLAME", 54)
    for d in range(9):
        for age in range(6):
            later(flame_cells(d, age), s(6 * d + age), fire)
    s = slot("TURRET", 7)
    for f in range(1, 8):
        later(C.frame_cells(0x1F, f, False, 0), s(f - 1), ROW_TURRET)
    s = slot("SHELL", 16)
    for d in range(16):
        later(shell_cells(d), s(d), fire)
    s = slot("SPIKE", 5)
    for f in range(1, 6):
        later(C.frame_cells(0x17, f, False, 0), s(f - 1), ROW_SPIKE)
    s = slot("BOX", 8)
    for f in range(9, 17):
        later(C.frame_cells(0x1B, f, False, 0), s(f - 9), ROW_BOX)
    s = slot("CAR", CAR[2])
    for f in range(CAR[2]):
        later(car_cells(f), s(f), lambda c: ROW_CAR + c[1] - 4)
    s = slot("LOB", 4)
    for m in (0, 1):
        for k in (0, 1):
            later(ball_cells(k, bool(m), -7), s(2 * m + k), fire)
    s = slot("LOBF", 8)
    for m in (0, 1):
        for k in range(4):
            later(lobfire_cells(k, bool(m)), s(4 * m + k), fire)
    new, NC, st = RC.recut_all(raw, piece_img, bank_of)
    for pcs, put in zip(new, where):
        out = []
        for cid, fx, fy, fl, ox, oy in pcs:
            px = NC.imgs[cid]
            px = px[:, ::-1] if fx else px
            out.append((px[::-1] if fy else px, NC.banks[cid], fl, ox, oy))
        if getattr(put, "narrow", False):
            out, lost = two_a_line(out)
            assert lost == 1, lost
        put(bk.add(out))
    bk.m4, bk.at_of, bk.ety, bk.all, bk.rows, bk.bank_of = m4, at_of, ety, ent, np.array(rows), bank_of
    store = dict(m4.store)                                          # maps 1's and 2's cells, round 4's own, round 5's own
    r5 = (C.G3 / "cells3.bin").read_bytes()
    store.update({C.OWN5 + k: r5[128 * k:128 * k + 128] for k in range(len(r5) // 128)})
    bk.store = store
    return bk


def add_covers(bk, covers):
    """The flights' covering cells as records of one piece each; returns {flight: [(x, y, its number in the table)]}."""
    bk.named["COVER"], out = [], []
    for cs in covers:
        out.append([(x, y, len(bk.named["COVER"]) + i) for i, (x, y, px) in enumerate(cs)])
        bk.named["COVER"] += [bk.add([(px, 0, False, 0, 0)]) for x, y, px in cs]
    return out


def place(bk):
    """The numbers: round 5's two tables at round 5's, this round's own from NEW_AT on."""
    ent = bk.all
    at = NEW_AT
    for name, tab in bk.named.items():
        if name in bk.at_of:
            continue
        a = dict([(k, q) for k, q, _ in OF5] + [("CAR", bk.m4.E[CAR[1]])]).get(name, at)
        assert all(v is None for v in ent[a:a + len(tab)]), name
        ent[a:a + len(tab)] = tab
        bk.at_of[name] = a
        at += len(tab) if a == at else 0
    last = max(i for i, v in enumerate(ent) if v is not None)
    bk.ent = ent[:last + 1]
    return bk


def pal_row(code, pal, typ=None):
    """The pen maps' row of an arcade cell in an arcade palette, round 4's but for this round's own pictures."""
    if pal == 15:
        return 15
    if typ == CAR_TYPE:
        return ROW_CAR + pal - 4
    if typ in OWN_ROWS and pal != 4:
        return OWN_ROWS[typ]
    if pal == 13:
        return ROW_ROBOT
    c = code & 0x1FFF
    if pal == 4 and (0x612 <= c <= 0x613 or 0x630 <= c <= 0x647 or 0x9A8 <= c <= 0x9B5 or 0xA00 <= c <= 0xA4D or 0x6A5 <= c <= 0x6A8):
        return ROW_FIRE
    return S4.pal_row(code, pal)


def banks_of(bk, scene):
    """The four banks' colours in a scene of the walk (bank 0 left as round 4's)."""
    b = bk.m4.banks()
    if scene >= 2:
        b[1] = bk.last1
    return b


if __name__ == "__main__":
    import om3_bank0 as B0
    import om3_layers as LY
    f = B0.fit(range(1), kicks=5, tune=5)
    b = build(f)
    cv = add_covers(b, LY.cover_cells(f))
    place(b)
    byp, own, keys = C.C4.by_pixels(b.store), {}, set()
    used = {}
    for k, r in enumerate(b.recs):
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
    ids = {h[0] for h in keys}
    print("records", len(b.recs), "ENTAB", len(b.ent), "own cells", len(own), "keys", len(keys), "cells", len(ids), "of maps 1 and 2", sum(i < 4096 for i in ids),
          "by page of rounds 4 and 5", [sum(4096 + 127 * p <= i < 4096 + 127 * (p + 1) for i in ids) for p in range(7)])
    print({k: (b.at_of[k], len(v), sum(q is None for q in v), max((len(b.recs[q]) for q in v if q is not None), default=0)) for k, v in b.named.items()})
    print("bank 1's last colours", {e: tuple(int(v) for v in b.last1[e]) for e in FREE1}, "robot's pens", b.rows[ROW_ROBOT].tolist(), "fire", b.rows[ROW_FIRE].tolist())
    print("covers", [len(c) for c in cv])
