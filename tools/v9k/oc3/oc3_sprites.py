#!/usr/bin/env python3
"""oc3_sprites.py: every sprite picture of round 8 as records of 16 x 16 pieces in the V9990's banks.

    build(fit) -> Book: the records and the places (ENTAB numbers, the named tables) that hold them

Round 7's records are round 8's wherever the arcade's pictures are the same, so that one code draws both: every ENTAB number that round 8
shares with round 7 keeps round 7's value (which is round 4's, or 5's, where they come from there); the bar $11 has round 5's. What round 8
never shows is out (FFFFh). Banks 1 to 3 are round 7's, with the four entries of bank 1 that change by scene (FREE1): on the ground floor they
are the sniper's, from the lift on the dome robots' and RoboCop's navy (`last1`: round 7's last scene).

Round 8's own pictures stand at numbers from NEW_AT on: the lift's cage (palette 14, bank 0), the flash at ED-209's gun, the turret once more in
bank 1 for the HUD's lines (TURTOP). The turret keeps round 7's numbers with pens of its own: bank 2, whose fifteen colours take it at 2.0 dE
(bank 0, that the scenery fills, at 5 to 9). What stands on the grid of names (the lasers $18, the spikes $17) and both big robots are layer A's
(oc3_layers.py): no records.

A record is a list of pieces (pixels 16 x 16 in the bank's pens, bank 0-3, MXC06's flash, ox, oy), the front piece first."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import oc3com as C  # noqa: E402
import om3_sprites as S7  # noqa: E402
import jy3_sprites as S4  # noqa: E402
import nf3_sprites as S5  # noqa: E402

J, V, MK, RC, L32 = C.J, C.V, C.MK, C.RC, S4.L32
TYPES = (0x01, 0x02, 0x0E, 0x0F, 0x1D, 0x2B)                       # drawn through ETYPE
SUITS = {0x01: (0, 2, 3), 0x02: (0, 2, 3), 0x0F: (0, 2), 0x1D: (0, 2), 0x2B: (0, 2)}       # the sets of suits that come (0 +$13 10, 1 12, 2 the hit's 15, 3 8)
KEEP = S7.KEEP
HIS = ("ROBO", "BODY", "ROBO3")
OF5 = S7.OF5 + (("BAR", 2938, 7),)                                 # round 5's numbers (its bar has five lengths; six and seven take the two after)
NEW_AT = 3563                                                      # the first number after round 7's last
FREE1, NAVY, FIRE = S7.FREE1, S7.NAVY, S7.FIRE
ROW_ROBOT, ROW_TURRET, ROW_CAGE, ROW_BAR, ROW_FIRE, ROW_TURTOP, ROW_SPIKE, ROW_ROBTOP = range(20, 28)      # rows of the pen maps after round 4's
ROWS = 28                                                          # twenty: round 7's numbers first; TURTOP and ROBTOP: the turret and the dome robot on
#                                                                    the HUD's lines; SPIKE: layer A's
ICON = (4, 8)                                                      # bank 1's entries that the weapon's icon wears on those lines (oc3_hud.BLUES)
NO_SOLID = (4, 12, 14, 15)                                         # types of solid that round 8 does not have (its table: 0 to 3 and 11; 5 is the sniper's
#                                                                    rifle): they show the crate's, 11's, and their 19 places in the store are ROBTOP's,
#                                                                    which leaves it full. 6 to 10 and 13 never come either; they keep their cells
# the entries (bank, entry) that a pickup may wear: those that neither the HUD's top group nor POWER's bar takes nor a scene changes (bank 2's
# black and the hit flash's greens; bank 1's FIRE; bank 3). The sniper's rifle lies on the ground floor alone, never under the top group
STILL = [(2, e) for e in (4, 7, 8, 12)] + [(1, e) for e in FIRE] + [(3, e) for e in range(1, 16)]
FREE = {**{i: STILL for i in (0, 1, 2, 3)}, 5: [(2, e) for e in range(1, 16) if e not in S5.BAR_ENT] + [(1, e) for e in FIRE]}
# The solids of 6F, the small can $2 and the crate $B, once more for the fight (SOLF: SOL's sixteen numbers, these two with other records): bank 3 is
# the robots' then, its entries the bottom group's from line 186 on, and he can walk back and ride down to them. By entries that hold there:
# the can by the nearest of bank 1's and 2's (the bottom group leaves bank 2 alone in the fight), the crate by hand: a brown one, for the
# arcade's olive has no second home (31 dE in the nearest of the fires' colours)
IN_FIGHT = {2: None, 11: {2: (2, 13), 3: (2, 15), 4: (1, 13), 9: (2, 9)}}
OWN_ROWS = {0x1C: ROW_ROBOT, 0x1F: ROW_TURRET, 0x11: ROW_BAR}
CAGE = tuple((c, 14, False, False, 16 * (i // 5) - 15, 16 * (i % 5) - 79, False) for i, c in enumerate((0x4C2, 0x4C4, 0x4C5, 0x4C6, 0x4C7, 0x4C3, 0x4C8, 0x4C9, 0x4CA, 0x4CB)))
#                                                                    the lift's cage from its place (the lift's x, y)
robot_cells, rfire_cells, shell_cells, ball_cells, lobfire_cells, observed, flipped = (
    S7.robot_cells, S7.rfire_cells, S7.shell_cells, S7.ball_cells, S7.lobfire_cells, S7.observed, S7.flipped)


# ED-209's gun ($2C v2), an object of its own in the arcade's drawing: three pictures of seven cells before the body, (code, dx, dy) facing
# right with the body's frame 1 or 5; facing left it is mirrored about the same axis as the body (dx -> -14 - dx). BOB: how far up it stands by
# the body's frame. While the robot dies its body is frame 1 and the gun stays where it was.
GUN = (((0x96A, 4, -89), (0x96B, 4, -73), (0x96C, 20, -89), (0x96D, 20, -73), (0x96E, 36, -89), (0x96F, 36, -73), (0x970, 52, -73)),
       ((0x972, 4, -89), (0x973, 4, -73), (0x974, 20, -89), (0x975, 20, -73), (0x976, 20, -57), (0x977, 36, -73), (0x978, 36, -57)),
       ((0x97A, 4, -89), (0x97B, 4, -73), (0x97C, 4, -57), (0x97D, 20, -89), (0x97E, 20, -73), (0x97F, 20, -57), (0x8F4, 20, -41)))
BOB = {1: 0, 5: 0, 2: 3, 6: 3, 3: 6, 4: 6, 7: 6, 8: 6}
GUN_CODES = {c for g in GUN for c, _, _ in g}


def gun_cells(g, bob, face):
    """ED-209's gun as cells (code, palette, flip x, flip y, dx, dy, blink) from the robot's place."""
    return [(c, 1, not face, False, -14 - dx if face else dx, dy - bob, False) for c, dx, dy in GUN[g]]


# The flash at ED-209's gun (the program's lists at $3AC74, two pictures by the gun's): number 2 x (gun + 3 x facing) + picture, from the
# shell's first place. A shell of the robot's shows picture 0 in its first tick and picture 1 in its third; one that strikes in that tick keeps
# it for its four last ones. (A turret's shell, the same type, has none.)
EDFL_AT = 0x3AC74


def edfl_cells(k):
    prog = J.prog()
    cs = MK.mxc06_cells(MK.enemy_ents(prog, L32(prog, EDFL_AT + 4 * (k % 6)), False, 4), 0, 0)
    left = k >= 6
    return [(c[0], c[1], bool(c[2]) ^ left, bool(c[3]), -14 - c[4] if left else c[4], c[5], c[6]) for c in cs]


EDFL_CODES = {c[0] for k in range(6) for c in edfl_cells(k)}


def build(fit, log=print):
    m4 = C.C3.Map4()
    cells, pal, n = J.cells(), C.pal(), len(J.cells())
    bk = S5.Book()
    ent, at_of = [None] * C.BANK, {}
    foot = S5.boots(m4.banks())

    def own(name, i, rec):
        """Round 4's record as round 8 has it: round 5's changes, for the ground of the climb is the window's line 204, as there."""
        if name in S5.BULLETS:                                      # (nf8: round 4's records have them a pixel off)
            return [p[:3] + (p[3] + 1, p[4] + 1) + p[5:] for p in rec]
        if name in HIS:                                             # his boots without the entries of POWER's bar
            return [(foot[p[0]].astype(np.uint8),) + p[1:] if p[1] == 2 and p[4] >= S5.BOOTS_OY else p for p in rec]
        if name == "SOL" and i in FREE:                             # what lies on a floor: through POWER's lines and the HUD's top group's
            return solid(i)
        return rec
    fb = m4.banks()

    def solid(i, free=None, hand=None):
        """A pickup by its own colours, each in the nearest of the entries that no run of the HUD's changes: a piece for each bank it needs. free, hand:
        the fight's (SOLF; kept in `solids` as i + 16)."""
        out, late = [], np.load(C.G7 / "fit7.npz")["last1"]
        for (ox, oy), (pens, p) in S5.solid_cells(i).items():
            to = [0] * 16
            for pen in np.unique(pens[pens > 0]).tolist():
                if hand:
                    b, e = hand[pen]
                else:
                    es = free or FREE[i]
                    b, e = es[int(V.nearest(pal[256 + 16 * p + pen][None], np.array([late[e] if b == 1 and free else fb[b][e] for b, e in es]))[0])]
                to[pen] = 16 * b + e
            v = np.array(to)[pens]
            solids[(i + 16 * bool(free or hand), ox, oy)] = np.array(to)
            for b in range(4):
                px = np.where((v >> 4 == b) & (v > 0), v & 15, 0).astype(np.uint8)
                if px.any():
                    out.append((px, b, False, ox, oy))
        return out
    solids = {}
    fire1 = lambda p: np.concatenate([[0], np.array(FIRE)[V.nearest(pal[256 + 16 * p + 1:256 + 16 * p + 16], fb[1][FIRE])]])                   # noqa: E731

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
        if name == "SOL":
            a, tab = at_of[name], bk.named[name]
            ent[a:a + k] = tab[:] = [tab[11 if i in NO_SOLID else i] for i in range(k)]
    ety = {}
    for t in TYPES:
        at, nf, fl = m4.ety[t]
        npv = 4 if fl & 0x40 else 3 if fl & 1 else 1
        tab = copy(at, npv * nf * 6)
        if t not in (0x01, 0x02):                                   # (nf7: a type without a gun shows the gunless picture whatever its number says)
            ent[at:at + len(tab)] = tab = [tab[i // 6 * 6 + i % 2] for i in range(len(tab))]
        for q in range(npv):                                        # (a set of suits that never comes here shows set 0's: no cells of its own)
            if q not in SUITS.get(t, (0, 1, 2, 3)):
                ent[at + 6 * nf * q:at + 6 * nf * (q + 1)] = tab[6 * nf * q:6 * nf * (q + 1)] = tab[:6 * nf]
        bk.sets[t] = {"at": at, "nf": nf, "npv": npv, "flags": fl, "tab": tab}
        ety[t] = (at, nf, fl)
    # --- the pen maps: round 4's rows, then this round's own
    z4, z7 = np.load(C.G4 / "fit4.npz"), np.load(C.G7 / "fit7.npz")
    rows = [r.astype(np.int64) for r in z4["penmap"]] + [np.zeros(16, np.int64) for _ in range(ROWS - len(z4["penmap"]))]
    bank_of = np.concatenate([z4["bank_of"].astype(np.int64), [1, 2, 0, 1, 1, 1, 1, 1]])
    bk.last1 = z7["last1"].astype(np.int64)
    assert (S7.last_colours(m4) == bk.last1).all(), "the robots' palette is not round 7's"
    rows[ROW_ROBOT], rows[ROW_FIRE] = z7["penmap"][S7.ROW_ROBOT].astype(np.int64), z7["penmap"][S7.ROW_FIRE].astype(np.int64)
    for r, p in ((ROW_BAR, 12), (ROW_SPIKE, 12), (ROW_TURTOP, 0)):
        rows[r] = fire1(p)
    rows[ROW_TURRET][1:] = V.nearest(pal[256 + 1:256 + 16], m4.banks()[2][1:]) + 1
    still = np.array([e for e in range(1, 16) if e not in S7.FREE1])  # (oc2b) the dome robot under the weapon's icon: his grey that is one of the
    rows[ROW_ROBTOP][:] = rows[ROW_ROBOT]                              # icon's entries takes the nearest that neither the icon nor a scene changes
    for p in np.flatnonzero(np.isin(rows[ROW_ROBOT], ICON)):
        rows[ROW_ROBTOP][p] = still[V.nearest(pal[256 + 16 * 13 + p][None], bk.last1[still])[0]]
    for p, e in fit["pens"]["cage"].items():
        rows[ROW_CAGE][p % 16] = e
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
    s = slot("TURRET", 7)
    for f in range(1, 8):
        later(C.frame_cells(0x1F, f, False, 0), s(f - 1), ROW_TURRET)
    s = slot("SHELL", 16)
    for d in range(16):
        later(shell_cells(d), s(d), fire)
    s = slot("LOB", 4)
    for m in (0, 1):
        for k in (0, 1):
            later(ball_cells(k, bool(m), -7), s(2 * m + k), fire)
    s = slot("LOBF", 8)
    for m in (0, 1):
        for k in range(4):
            later(lobfire_cells(k, bool(m)), s(4 * m + k), fire)
    s = slot("CAGE", 1)
    later(CAGE, s(0), ROW_CAGE)
    s = slot("EDFL", 12)
    for k in range(12):
        later(edfl_cells(k), s(k), fire)
    s = slot("TURTOP", 7)
    for f in range(1, 8):
        later(C.frame_cells(0x1F, f, False, 0), s(f - 1), ROW_TURTOP)
    s = slot("SOLF", 16)
    in_fight = [(1, e) for e in range(1, 16) if e not in (4, 8)] + [(2, e) for e in range(1, 16) if e not in (7, 12)]
    for i, r in enumerate(bk.named["SOL"]):
        s(i)(bk.add(solid(i, None if IN_FIGHT[i] else in_fight, IN_FIGHT[i])) if i in IN_FIGHT else r)
    s = slot("BAR", 7)
    for f in range(1, 8):
        later(C.frame_cells(0x11, f, False, 0), s(f - 1), ROW_BAR)
    s = slot("ROBTOP", 9)                                               # (the last, so that every other number stays)
    for f in range(9):
        later(robot_cells(f), s(f), ROW_ROBTOP)
    new, NC, st = RC.recut_all(raw, piece_img, bank_of)
    for pcs, put in zip(new, where):
        out = []
        for cid, fx, fy, fl, ox, oy in pcs:
            px = NC.imgs[cid]
            px = px[:, ::-1] if fx else px
            out.append((px[::-1] if fy else px, NC.banks[cid], fl, ox, oy))
        put(bk.add(out))
    bk.m4, bk.at_of, bk.ety, bk.all, bk.rows, bk.bank_of, bk.solids = m4, at_of, ety, ent, np.array(rows), bank_of, solids
    store = dict(m4.store)                                          # maps 1's and 2's cells, round 4's own, rounds 5's and 7's own
    for own_at, f in ((C.OWN5, C.G3 / "cells3.bin"), (C.OWN7, C.G7 / "cells7.bin")):
        r = f.read_bytes()
        store.update({own_at + k: r[128 * k:128 * k + 128] for k in range(len(r) // 128)})
    bk.store = store
    return bk


def place(bk):
    """The numbers: rounds 5's and 7's at theirs, this round's own from NEW_AT on."""
    ent = bk.all
    at, of7 = NEW_AT, C.equates(C.G7 / "v9k7.inc")
    for name, tab in bk.named.items():
        if name in bk.at_of:
            continue
        a = {k: q for k, q, _ in OF5}.get(name, of7.get("N7_" + name, at))
        assert all(v is None for v in ent[a:a + len(tab)]), name
        ent[a:a + len(tab)] = tab
        bk.at_of[name] = a
        at += len(tab) if a == at else 0
    last = max(i for i, v in enumerate(ent) if v is not None)
    bk.ent = ent[:last + 1]
    # the records that no number shows any more (the suits that never come) go out
    used = sorted({v for v in bk.ent if v is not None} | {v for tab in bk.named.values() for v in tab if v is not None})
    new = {r: i for i, r in enumerate(used)}
    of = lambda tab: [None if v is None else new[v] for v in tab]                                                     # noqa: E731
    bk.recs, bk.ent = [bk.recs[r] for r in used], of(bk.ent)
    bk.named = {k: of(tab) for k, tab in bk.named.items()}
    for q in bk.sets.values():
        q["tab"] = of(q["tab"])
    return bk


def pal_row(code, pal, typ=None):
    """The pen maps' row of an arcade cell in an arcade palette, round 4's but for this round's own pictures."""
    if pal == 15:
        return 15
    if typ in OWN_ROWS and pal != 4:
        return OWN_ROWS[typ]
    if pal == 13:
        return ROW_ROBOT
    if pal == 14:
        return ROW_CAGE
    c = code & 0x1FFF
    if pal == 4 and (0x612 <= c <= 0x613 or 0x630 <= c <= 0x647 or 0x989 <= c <= 0x99C or 0x9A8 <= c <= 0x9B5 or 0xA00 <= c <= 0xA4D or 0x6A5 <= c <= 0x6A8):
        return ROW_FIRE
    return S4.pal_row(code, pal)


def banks_of(bk, late):
    """The four banks' colours (bank 0 left as round 4's): late: from the first lift on."""
    b = bk.m4.banks()
    if late:
        b[1] = bk.last1
    return b


def stub(view=None):
    """Pens for the pictures in bank 0 by the nearest of round 7's first colours: for the tools that need no more than the records."""
    z7 = np.load(C.G7 / "fit7.npz")
    out = {}
    for who, p in (("cage", 14),):
        near = V.nearest(C.pal()[256 + 16 * p + 1:256 + 16 * p + 16], z7["banks"][0][1:]) + 1
        out[who] = {16 * p + 1 + i: int(e) for i, e in enumerate(near)}
    return {"pens": out}


if __name__ == "__main__":
    import collections
    b = place(build(stub()))
    byp, own, keys = C.C4.by_pixels(b.store), {}, collections.defaultdict(set)
    for name_of, recs in (("all", range(len(b.recs))),):
        for r in recs:
            for px, bank, fl, ox, oy in b.recs[r]:
                h = byp.get(px.tobytes())
                if h is None:
                    q = next((q for q in range(4) if C.flip(px, q).tobytes() in own), None)
                    if q is None:
                        own[px.tobytes()] = len(own)
                        h = (99999 + own[px.tobytes()], 0)
                    else:
                        h = (99999 + own[C.flip(px, q).tobytes()], q)
                keys[h].add(r)
    ids = {h[0] for h in keys}
    print("records", len(b.recs), "ENTAB", len(b.ent), "own cells", len(own), "keys", len(keys), "cells", len(ids), "of maps 1 and 2", sum(i < 4096 for i in ids),
          "by page of rounds 4 (0-4), 5 (5, 6) and 7 (7, 8)", [sum(4096 + 127 * p <= i < 4096 + 127 * (p + 1) for i in ids) for p in range(9)])
    print({k: (b.at_of[k], len(v), sum(q is None for q in v), max((len(b.recs[q]) for q in v if q is not None), default=0)) for k, v in b.named.items()})
    of = collections.Counter()
    for t, s in b.sets.items():
        of[f"{t:02X}"] = len({h for h, rs in keys.items() if rs & set(s["tab"])})
    for k, v in b.named.items():
        of[k] = len({h for h, rs in keys.items() if rs & set(v)})
    print("keys by picture", dict(of))
