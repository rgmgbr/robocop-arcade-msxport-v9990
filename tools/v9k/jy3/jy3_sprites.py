#!/usr/bin/env python3
"""jy3_sprites.py: every sprite picture of map 4 as records of 16 x 16 pieces in the V9990's banks.

    build(pens) -> Book: the records and the places (ETYPE sets, the named tables) that hold them; pens: bank 0's pens of the
    machines' palettes (jy3_bank0.py)

A record is a list of pieces (pixels 16 x 16 in the bank's pens, bank 0-3, MXC06's flash, ox, oy), the front piece first.

- RoboCop, his shots, the bullets with their muzzle flashes, the police car, the solids with their overlays: map 2's own
  records, read back from its head, so that map 4 shows them as map 2 does.
- The enemies by (type, +$13): every frame of the arcade's frame table (enemy_frames.frame_set), both facings, the guns the
  runs show, as tools/v9k/m2f/m2f_gen.py builds map 2's, through map 2's pen maps (fit.npz), then the same re-cut.
- The objects with a draw routine of their own (the slab, the press, the rollers, the magnet, the vehicle, its arm and claws):
  jy1's pictures of them, seen in the runs, offsets from the object's x, y.
- The hit flash is not stored for any type: the cells are remapped at run time (mkv9map4.py's GMAPs), so a flash set (pv 2) holds the
  records of set 0.
"""
import collections
import json
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jy3com as C  # noqa: E402
from enemy_frames import ARMED, frame_set, gun as gun_rec  # noqa: E402
from robocop_frames import frames as robo_frames  # noqa: E402

J, V, MK, RC = C.J, C.V, C.MK, C.RC
LIFT_PAL, ROLL_PAL, MAG_PAL, W3_PAL = 16, 17, 18, 19      # bank 0's pens differ by object: the lift's palette 1, the rollers' 2; the
#                                                     magnet's palette 7 in bank 1 (its chain crosses the HUD's top band, where the
#                                                     HUD's colours are in bank 2; as near the arcade's there: dE 6.4 against 6.1);
#                                                     weapon 3's shot and the sniper's fireball: palette 4 with a white of their own
VEH_DY, MAG_DY = -72, -104                          # the vehicle's and the magnet's records hang from (x, y + this)
BANK_BITS = {0: 0x5000, 1: 0x4000, 2: 0, 3: 0x1000}
# the types page 0 draws through ETYPE: (the +$13 sets: set 0, 12's, the fourth), flashing by remap, or with map 2's green
# records; the others (press, magnet, vehicle, arm, claw) are in the named tables only
TYPES = {0x01: (10, True, 8), 0x02: (10, True, 8), 0x03: (10, False, None), 0x04: (8, False, None), 0x05: (0, False, None),
         0x06: (4, False, None), 0x08: (10, False, None), 0x09: (10, False, None), 0x0E: (4, False, None), 0x0F: (10, False, None),
         0x1D: (8, False, None), 0x29: (1, False, None), 0x2B: (10, False, None)}
FLASH_STORED = ()
FLASH_REMAP = (0x03, 0x05, 0x08, 0x09, 0x0F, 0x1D, 0x2B)
PROJ_FRAMES3, PROJ_DIRS, W3_LIST = 0x3897A, 0x70D2, 0x1590E


def L32(p, a):
    return struct.unpack_from(">I", p, a)[0]


class Map2:
    """Map 2's head: its records as pieces, by ENTAB number or record number."""

    def __init__(self, store):
        self.E = C.equates(C.G2 / "v9k.inc")
        self.h = (C.G2 / "v9h.bin").read_bytes()
        self.store = store
        E = self.E
        self.ent = struct.unpack_from(f"<{C.BANK // 2}H", self.h, E["V9_ENTAB_B"] * C.BANK)
        self.keys = struct.unpack_from(f"<{E['V9_NKEY']}H", self.h, E["V9_STK_B"] * C.BANK)

    def rec(self, r):
        b, a = struct.unpack_from("<BH", self.h, self.E["V9_INDEX_B"] * C.BANK + 3 * r)
        at = b * C.BANK + a - 0x8000
        out = []
        for i in range(self.h[at]):
            w, ox, oy = struct.unpack_from("<Hbb", self.h, at + 1 + 4 * i)
            k = self.keys[w & 0xFFF]
            bank = {0: 2, 0x1000: 3, 0x4000: 1}[w & 0x5000]
            out.append((C.flip(C.unpack(self.store[k >> 2]), k & 3), bank, bool(w & 0x2000), ox, oy))
        return out

    def table(self, name, n):
        at = self.E[name]
        return [None if v == 0xFFFF else v for v in struct.unpack_from(f"<{n}H", self.h, at)]


class Book:
    def __init__(self):
        self.recs, self.ids, self.named, self.sets = [], {}, {}, {}
        self.notes = {}

    def add(self, pcs):
        pcs = [p for p in pcs if p[0].any()]
        k = tuple((p[0].tobytes(), p[1], p[2], p[3], p[4]) for p in pcs)
        if k not in self.ids:
            self.ids[k] = len(self.recs)
            self.recs.append([(np.ascontiguousarray(p[0]).astype(np.uint8), int(p[1]), bool(p[2]), int(p[3]), int(p[4])) for p in pcs])
        return self.ids[k]


OWN1 = (4, 8)                                        # bank 1's entries that nothing of maps 1 and 2 shown here uses: map 2 has its
#                                                     hostage's two there, and the top HUD group's (here in bank 0: jy3_bank0.py)
WHITE1 = 10                                          # and one that nothing on map 4 shows: the white at the heart of W3_PAL's fire
OWN1_FOR = {(0x09, 11): 3, (0x0F, 11): 1.5, (0x29, 11): 1, (0x22, 11): 1, (0x12, 11): 0.5}      # (type, palette): its weight
_fb = None


def sprite_banks():
    """The four banks as map 4 has them (0 left as map 2's: the scenes'): map 2's, with two colours of its own in bank 1 for the
    men in palette 11 (the chainsaw man, the sniper, the arresting man, the vehicles' riders) and the slab."""
    global _fb
    if _fb is None:
        b = np.load(C.M2F / "fit.npz")["banks"].astype(np.int64).copy()
        cells, seen = J.cells(), observed()
        w = np.zeros(16)
        for (t, p), f in OWN1_FOR.items():
            h = np.zeros(16)
            for k, pcs in seen.items():
                if k[0] == t and not k[5]:
                    for c in pcs:
                        if c[1] == p:
                            h += np.bincount(cells[c[0] % len(cells)].ravel(), minlength=16)
            h[0] = 0
            w += f * h / h.sum()
        i = np.nonzero(w)[0]
        fixed = [e for e in range(1, 16) if e not in OWN1 + (WHITE1,)]
        pal = J.Run("j4n").pal.astype(np.float64)
        b[1][WHITE1] = V.to5(pal[256 + 16 * 4 + 11])
        b[1][list(OWN1)] = V.fit_bank(pal[256 + 16 * 11 + i], w[i], 2, fixed5=b[1][fixed], restarts=20)[0]
        _fb = b
    return _fb


def maps(pens):
    """(the bank, the pens) of each sprite palette on map 4: map 2's (fit.npz), bank 0's for 1, 2 and 14, the rows 16-18, palette 11's
    with bank 1's two new colours."""
    s2 = np.load(C.M2F / "sprites2.npz", allow_pickle=True)
    bank_of = np.concatenate([s2["bank_of"].astype(np.int64), [0, 0, 1, 1]])
    penmap = np.concatenate([s2["penmap"].astype(np.int64), np.zeros((4, 16), np.int64)])
    bank_of[[1, 2, 14]] = 0
    for p, m in ((1, ("vehicle", 1)), (2, ("vehicle", 2)), (14, ("press", 14)), (LIFT_PAL, ("lift", 1)), (ROLL_PAL, ("rollers", 2))):
        penmap[p] = pens[m]
    fb = sprite_banks()
    pal = J.Run("j4n").pal.astype(np.int64)
    for row, p in ((MAG_PAL, 7), (11, 11), (W3_PAL, 4)):
        penmap[row, 1:] = V.nearest(pal[256 + 16 * p + 1:256 + 16 * p + 16], fb[1][1:]) + 1
    return bank_of, penmap


def pal_row(code, pal):
    """The pen maps' row of an arcade cell in an arcade palette."""
    c = code & 0x1FFF
    if pal == 1 and c in (0x4CC, 0x4CD):
        return LIFT_PAL
    if pal == 2 and 0x4B2 <= c <= 0x4C1:
        return ROLL_PAL
    if pal == 7 and (0x6A2 <= c <= 0x6A4 or 0x16F <= c <= 0x175):      # the magnet; the sniper's rifle: with him in bank 1, whose
        return MAG_PAL                                                # entries the top HUD group does not change (0.9 of dE)
    if pal == 4 and 0x568 <= c <= 0x698:
        return W3_PAL
    return pal


def observed():
    """jy1's pictures: {(type, frame, +$13, facing, gun, flash): [(code, pal, fx, fy, dx, dy, blink)]} in the arcade's order."""
    z = np.load(Path.home() / "msxports-work/v9k/jy1_runs/out/objs.npz")
    out = {}
    for k, p in zip(z["keys"], z["pics"]):
        k = json.loads(str(k))
        if k[0] == "o":
            out[(k[1], k[2], k[3], k[4], k[5], k[6] == 15)] = [tuple(q) for q in json.loads(str(p))]
    return out


def shown(rec):
    """A record's picture: {(x, y): (bank, flash, pen)}, its first piece in front."""
    d = {}
    for px, bank, fl, ox, oy in rec:
        for y, x in zip(*np.nonzero(px)):
            d.setdefault((ox + int(x), oy + int(y)), (bank, fl, int(px[y, x])))
    return d


def overlay(rec):
    """(jy8) rec with its overlay in fewer pieces. The ammunition crate's symbol has an outline in a colour that the crate's bank
    has not: map 2 gives each quarter of the crate a second piece for it, four sprites on each line of the crate. The symbol is 16
    dots wide, in the crate's middle: one piece a row of the crate holds it, three sprites a line, the same picture. (The crate
    beside RoboCop at round 4's start shares its lines with him, the car and the magnet.) A record without such pieces, or whose
    overlay is wider, comes back as it is."""
    at = collections.Counter(p[3:5] for p in rec)
    over = [p for i, p in enumerate(rec) if at[p[3:5]] == 2 and any(q[3:5] == p[3:5] for q in rec[i + 1:])]
    if len(over) < 2 or len({p[1:3] for p in over}) != 1:
        return rec
    d = {}
    for px, _, _, ox, oy in over:
        for y, x in zip(*np.nonzero(px)):
            assert d.setdefault((ox + int(x), oy + int(y)), int(px[y, x])) == px[y, x]
    x0, rows = min(x for x, _ in d), sorted({p[4] for p in over})
    if max(x for x, _ in d) - x0 > 15 or len(rows) >= len(over):
        return rec
    new = []
    for oy in rows:
        px = np.zeros((16, 16), over[0][0].dtype)
        for (x, y), v in d.items():
            if 0 <= y - oy < 16:
                px[y - oy, x - x0] = v
        if px.any():
            new.append((px,) + over[0][1:3] + (x0, oy))
    new += [p for p in rec if not any(p is q for q in over)]
    assert shown(new) == shown(rec)
    return new


def build(pens, car=None, log=print):
    prog, cells = J.prog(), J.cells()
    n = len(cells)
    store = C.stores()
    m2 = Map2(store)
    E2 = m2.E
    s2 = np.load(C.M2F / "sprites2.npz", allow_pickle=True)
    bank_of, penmap = maps(pens)
    bk = Book()

    def piece_img(code, pal, fx, fy):
        q = cells[code % n]
        v = np.where(q > 0, penmap[pal][q], 0).astype(np.uint8)
        assert (v[q > 0] > 0).all(), (hex(code), pal, "a pen with no entry")
        v = v[:, ::-1] if fx else v
        return np.ascontiguousarray(v[::-1] if fy else v)
    raw, where = [], []                                  # the pictures to re-cut together, and what takes their numbers

    def later(cells_, put, group=None):
        """cells_: mxc06_cells' list in the arcade's order (back first); put(record number) once the re-cut is done."""
        pcs = [(c[0] % n, pal_row(c[0] % n, c[1]), c[2], c[3], c[4], c[5], c[6], 0 if group is None else group[i]) for i, c in enumerate(cells_)
               if (cells[c[0] % n] != 0).any()][::-1]
        raw.append(pcs)
        where.append(put)
    named = bk.named

    def slot(name, size):
        named.setdefault(name, [None] * size)

        def to(i):
            def put(r):
                named[name][i] = r
            return put
        return to
    # --- map 2's records as they are: RoboCop and his flash, the shots, the bullets, the car
    nrobo, nbody = (E2["V9_BODY"] - E2["V9_ROBO"]) // 2, (E2["V9_ETYPE"] - E2["V9_BODY"]) // 2
    for name, rs in (("ROBO", m2.table("V9_ROBO", nrobo)), ("BODY", m2.table("V9_BODY", nbody)),
                     ):
        named[name] = [None if r is None else bk.add(m2.rec(r)) for r in rs]
    for name, size in (("EB", 9), ("SH", 5), ("GR", 4), ("EBD", 32), ("EBF", 16), ("W1", 16)):
        a = E2[f"V9_{name}_BASE"]
        named[name] = [None if r == 0xFFFF else bk.add(m2.rec(r)) for r in m2.ent[a:a + size]]
    eb = bk.recs[named["EB"][8]]                         # the spark of a hit with the bullet's flips (maps 1 and 2 show it one way)
    named["SPARK"] = [bk.add([(np.ascontiguousarray(p[0][::-1 if q & 2 else 1, ::-1 if q & 1 else 1]),) + p[1:] for p in eb]) for q in range(4)]
    if car is not None:                                  # the police car has cells of its own in bank 1 (jy3_car.py)
        named["CAR"] = [bk.add(r) for r in car["recs"]]
    # --- RoboCop's pictures that maps 1 and 2 never show: the rifle's torsos $24-$28 where the gun's are $00-$04, with their
    # blast $2A, $2C, $2E (player_torso $18EEC, player_flash $18F98, the legs $12 aiming up: docs/FULL_PORT_PLAN.md F7r), the end's
    # pose (torso $21 over the standing legs), a punch right after aiming up (the legs $12 under any torso) and the claw's grip
    # (the legs $1C under the torsos $19-$1B, never mirrored; the torso at the legs' top or a line into them)
    frs = robo_frames(prog)

    def robo_cells(parts):
        out = []
        for part, (fr, lf, mirror) in enumerate(parts):
            m = mirror and not fr["flags"] & 0x8000
            for code, dx, dy, tall in fr["pieces"]:
                h = 2 if tall else 1
                dxe = -16 - dx if m else dx
                base = code & ~(h - 1) if tall else code
                for r in range(h):
                    out.append((base + r, fr["w2"] >> 12, bool(m), False, -16 - dxe, -16 - dy - lf - 16 * (h - 1) + 16 * r, False, part))
        return out

    def robo(parts, put):
        cs = robo_cells(parts)
        later([c[:7] for c in cs], put, [c[7] for c in cs])

    def rlift(legs):
        return -11 if legs == 0x13 else 0 if legs == 0x14 else (-1 if (legs - 0x0A) & 2 else 0)
    # weapon 3: the rifle's torsos alone, + ((legs - 0Ah) x 5 + the gun torso 0-4) x 2 + left (his other torsos are ROBO's), and the
    # rifle's blast apart, by torso: from his place, as many lines up as the torso stands on those legs (RLIFT)
    blast = {0: (0x2A, False), 1: (0x2C, False), 2: (0x2A, True), 3: (0x2C, True), 4: (0x2E, False)}
    for li, legs in enumerate(MK.LEGS):
        for ti, t in enumerate(MK.TORSOS):
            for fl in (0, 1):
                for left in (0, 1):
                    i = ((li * 9 + ti) * 2 + fl) * 2 + left
                    lg = 0x12 if t == 0x04 and legs != 0x14 else legs
                    if legs == 0x12:
                        parts = [(frs[lg], 0, left), (frs[t], rlift(legs), left)]
                        if fl and t in MK.GUN_TORSOS:
                            parts.append((frs[t + 5], rlift(legs), False))

                        def both(r, i=i):
                            named["ROBO"][i] = r
                        robo(parts, both)
                    if t in MK.GUN_TORSOS and not fl:
                        robo([(frs[lg], 0, left), (frs[0x24 + t], rlift(legs), False)], slot("ROBO3", 110)((li * 5 + t) * 2 + left))
    for t, (f, mir) in blast.items():
        robo([(frs[f], 0, mir)], slot("BLAST", 5)(t))
    bk.rlift = [rlift(legs) for legs in MK.LEGS]
    for li, legs in enumerate(MK.LEGS):
        for left in (0, 1):
            robo([(frs[legs], 0, left), (frs[0x21], rlift(legs), left)], slot("POSE", 22)(2 * li + left))
    for st in range(3):
        for low in (0, 1):
            robo([(frs[0x1C], 0, False), (frs[0x19 + st], -low, False)], slot("HELD", 9)(2 * st + low))
        robo([(frs[0x1D], 0, False), (frs[0x19 + st], -11, False)], slot("HELD", 9)(6 + st))        # caught crouching ($1911A)
    # --- the enemies by type
    seen = observed()
    guns = collections.defaultdict(set)
    for t, f, w, face, g, fl in seen:
        guns[t].add(g)
    import re
    wheel_dx = int(re.search(r"WHEEL_DX:\s*equ\s*(-?\d+)", (C.ROOT / "build/conv/enemies_spr.inc").read_text()).group(1))

    def comp(typ, f, face, flash=False):
        if typ == 0x05:
            e = []
            for table, i in zip((0x3900A, 0x39086, 0x390E6), ((1, 1, 1), (2, 1, 2), (3, 2, 3), (4, 2, 4), (5, 3, 5))[f - 1]):
                e += MK.enemy_ents(prog, L32(prog, table + 4 * (i - 1)), face, 0)
            if flash:
                e = [(fl, dy, dx, code, 15, cb) for fl, dy, dx, code, pal, cb in e]
            return MK.mxc06_cells(e, 0, 0)
        if typ == 0x06:
            rot, t = 1 + (f - 1) // MK.WHEEL_T, (f - 1) % MK.WHEEL_T
            one = MK.mxc06_cells(MK.enemy_ents(prog, L32(prog, 0x39182 + 4 * (rot - 1)), False, 0), 0, 0)
            return [(c, p, fx, fy, x - wheel_dx + d, y, fl) for d in (-8 * t, 8 * t) for c, p, fx, fy, x, y, fl in one]
        return MK.mxc06_cells(MK.enemy_ents(prog, L32(prog, L32(prog, 0x39716 + 4 * (typ - 0x0D)) + 4 * (f - 1)), face, 4), 0, 0)
    for typ, (w0, own12, w3) in TYPES.items():
        comp_t = typ in (0x05, 0x06, 0x0E)
        fs = None if comp_t else frame_set(prog, typ)
        nf = MK.COMP_N[typ] if comp_t else len(fs)
        flash = typ in FLASH_STORED
        pvs = [(0, w0)] + ([(1, 12)] if own12 else []) + ([(2, 15)] if flash else []) + ([(3, w3)] if w3 else [])
        own = own12 or flash or typ in FLASH_REMAP or w3 is not None
        npv = 4 if w3 is not None else 3 if own else 1
        tab = [None] * (npv * nf * 6)
        bk.sets[typ] = {"nf": nf, "npv": npv, "own": own, "pv3": w3, "remap": typ in FLASH_REMAP, "tab": tab, "w0": w0}
        kinds = sorted({0} | {k for k in guns[typ] if 0 < k < 3}) if typ in ARMED else [0]
        for pv, w in pvs:
            for f in range(1, nf + 1):
                for kind in kinds:
                    for face in (0, 1):
                        if comp_t:
                            cl = comp(typ, f, bool(face), pv == 2)
                        else:
                            g = gun_rec(prog, typ, f, kind) if (typ in ARMED and kind) else None
                            cl = MK.mxc06_cells(MK.enemy_ents(prog, fs[f - 1], bool(face), w, g), 0, 0)
                        at = ((pv * nf + f - 1) * 3 + kind) * 2 + face

                        def put(r, tab=tab, at=at):
                            tab[at] = r
                        later(cl, put)
    # the hostage's bubble and the taker's kinds: as map 2's
    # --- the objects with their own draw routines, from the runs' pictures
    sub = lambda cs, f: [f(c) for c in cs]                                     # noqa: E731
    one = lambda t, f, w, face, g=0: seen[(t, f, w, face, g, False)]            # noqa: E731
    later(one(0x12, 1, 14, 0), slot("SLAB", 1)(0))
    later([c for c in one(0x1A, 1, 10, 0) if c[0] not in C.GANTRY], slot("PRESS", 1)(0))
    for f in range(1, 9):
        later(sub(one(0x1B, f, 10, 0), lambda c: (c[0], ROLL_PAL) + c[2:]), slot("ROLL", 8)(f - 1))
    later(sub(one(0x21, 1, 10, 0), lambda c: (c[0], MAG_PAL) + c[2:5] + (c[5] - MAG_DY,) + c[6:]), slot("MAG", 1)(0))
    later([(0x4CC, LIFT_PAL, False, False, -15, -15, False), (0x4CD, LIFT_PAL, False, False, 1, -15, False)], slot("LIFT", 1)(0))
    for face in (0, 1):
        for f in (1, 2):
            cs = one(0x22, f, 1, face)
            later(sub(cs, lambda c: c[:5] + (c[5] - VEH_DY,) + c[6:]), slot("VEH", 4)(2 * face + f - 1))
        later(one(0x23, 1, 1, face), slot("ARM", 2)(face))
        for f in (1, 2):
            later(one(0x24, f, 1, face), slot("CLAW", 4)(2 * face + f - 1))
    # --- weapon 3's shot by direction and age (shot_frames[3]; the shot's own records: 16, not 15, from its place), the sniper's
    # fireball by the projectile's direction and age (proj_frames_3 by proj_dirs' class, its flips)
    w3 = slot("W3", 96)
    for d in (0, 1, 2, 3, 4, 12, 13, 14, 15):
        lst = L32(prog, W3_LIST + 4 * d)
        for age in range(6):
            r, cs = L32(prog, lst + 4 * age), []
            for i in range(9):
                w, dy, dx, pw, code, w5 = struct.unpack_from(">HhhHHH", prog, r + 12 * i)
                if w == 0xFFFF:
                    break
                cs.append((code, pw >> 12, d >= 9, False, -16 - dx, -16 - dy, False))
            later(cs, w3(6 * d + age))
    fb = slot("FB", 96)
    for d in range(9):
        q = prog[PROJ_DIRS + 12 * d:PROJ_DIRS + 12 * d + 12]
        cls, fx, fy = q[8], bool(q[10]), bool(q[11])
        for age in range(6):
            r = L32(prog, L32(prog, PROJ_FRAMES3 + 4 * cls) + 4 * age)
            cs = MK.mxc06_cells(MK.enemy_ents(prog, r, False, 4), 0, 0)
            cs = [(c[0], c[1], c[2] ^ fx, c[3] ^ fy, -14 - c[4] if fx else c[4], -14 - c[5] if fy else c[5], c[6]) for c in cs]
            later(cs, fb(6 * d + age))
        r = L32(prog, L32(prog, 0x389CE + 4 * 3) + 4 * cls)         # its flash at the rifle's mouth (task_14's second FUN_74BA)
        cs = MK.mxc06_cells(MK.enemy_ents(prog, r, False, 4), 0, 0)
        later([(c[0], c[1], c[2] ^ fx, c[3] ^ fy, -14 - c[4] if fx else c[4], -14 - c[5] if fy else c[5], c[6]) for c in cs], slot("FBF", 9)(d))
    new, NC, st = RC.recut_all(raw, piece_img, bank_of)
    for pcs, put in zip(new, where):
        out = []
        for cid, fx, fy, fl, ox, oy in pcs:
            px = NC.imgs[cid]
            px = px[:, ::-1] if fx else px
            out.append((px[::-1] if fy else px, NC.banks[cid], fl, ox, oy))
        put(bk.add(out))
    for typ, s in bk.sets.items():                            # what a set does not hold is its own of kind 0 (fx58: a man thrown, $02, has no gun
        t, nf = s["tab"], s["nf"]                             # and keeps his gun's number here: set 0's at that number made the blue and the grey
        have = list(t)                                        # gunmen khaki in the air); a set that holds nothing (the flash's) is set 0's
        for i in range(len(t)):
            if t[i] is None:
                f6 = i % (6 * nf)
                t[i] = next(v for v in (have[i // 6 * 6 + i % 2], t[f6], t[f6 // 6 * 6 + f6 % 2]) if v is not None)
        assert all(v is not None for v in t), hex(typ)
    # --- the solids by type with their overlays, HELP and the ITEM marker: map 2's way (m2i2_extra.py)
    sys.path.insert(0, str(C.ROOT / "tools/v9k/m2i2"))
    import m2i2_extra as X2
    fb5 = np.load(C.M2F / "fit.npz")["banks"].astype(np.int64)
    x = X2.records(C.ROOT, s2["penmap"].astype(np.int64), s2["bank_of"], fb5)
    named["SOL"] = [None] * 16
    for t in range(16):
        if f"SOL{t:X}" in x:
            named["SOL"][t] = bk.add(overlay(x[f"SOL{t:X}"][0]))
            continue
        try:
            ents = X2._solid_ents(prog, t)
            cl = MK.mxc06_cells(ents, 0, 0)
            if any(s2["bank_of"][c[1]] <= 0 for c in cl) or not cl:
                continue
            named["SOL"][t] = bk.add(X2._record(cl, cells, s2["penmap"].astype(np.int64), s2["bank_of"]))
        except Exception as ex:
            bk.notes[f"solid {t:X}"] = repr(ex)[:80]
    named["HELP"] = [bk.add(x["HELP"][0])]
    named["MARK"] = [bk.add(r) for r in x["MARK"]]
    bk.penmap, bk.bank_of, bk.store, bk.m2 = penmap, bank_of, store, m2
    return bk


if __name__ == "__main__":
    import jy3_bank0 as B0
    f = B0.fit(seeds=range(1))
    b = build(f["pens"])
    byp = C.by_pixels(b.store)
    own, keys = {}, set()
    for r in b.recs:
        for px, bank, fl, ox, oy in r:
            h = byp.get(px.tobytes())
            if h is None:
                for q in range(4):
                    if C.flip(px, q).tobytes() in own:
                        h = (4096 + own[C.flip(px, q).tobytes()], q)
                        break
                else:
                    own[px.tobytes()] = len(own)
                    h = (4096 + own[px.tobytes()], 0)
            keys.add(h)
    print("records", len(b.recs), "own cells", len(own), "keys", len(keys), "notes", b.notes)
    for k, v in b.named.items():
        print(k, len(v), "missing", sum(1 for q in v if q is None))
    print({f"{t:02X}": (s["nf"], s["npv"]) for t, s in b.sets.items()})
