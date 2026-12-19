#!/usr/bin/env python3
"""jy3_state.py: a moment of jy1's captures as the engine's state for v9pic4.py: the camera and the objects' ENTAB numbers with
their places, front first (step jy3).

    Moments(run).state(tick) -> {"cam", "objs": [[number, x, y, flags]], "blink", "text", "owners": [...], "notes": [...]}

The numbers come from the trace's fields by the engine's own rules where the trace holds them (the enemies: ETYPE's base, the
frame, +$13, the facing, the gun; the objects with their own routines). RoboCop's parts, the shots and the bullets, whose frames the
trace does not hold, are told by the arcade's cells: each table entry's cells are known from the program. Places are the trace's."""
import collections
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jy3com as C  # noqa: E402
import jy3_sprites as S  # noqa: E402

J, V, MK = C.J, C.V, C.MK


def key(cells):
    """Cells [(code, fx, fy, x, y)] as a key that does not depend on the place, and its place (the least x, the least y)."""
    x0, y0 = min(c[3] for c in cells), min(c[4] for c in cells)
    return frozenset((c, fx, fy, x - x0, y - y0) for c, fx, fy, x, y in cells), (x0, y0)


class Tables:
    """{the cells' key: (number, dx, dy)}: the object's place = the first cell's place - (dx, dy)."""

    def __init__(self):
        prog, n = J.prog(), len(J.cells())
        self.n = n
        frs = S.robo_frames(prog)
        e = C.equates(C.G4 / "v9k.inc")
        o = C.equates(C.G4 / "v9k4.inc")
        self.e, self.o = e, o
        ety = (C.G4 / "v9h.bin").read_bytes()[e["V9_ETYPE"]:e["V9_ETYPE"] + 256]
        self.ety = {t: (ety[4 * t] | ety[4 * t + 1] << 8, ety[4 * t + 2], ety[4 * t + 3]) for t in range(64) if ety[4 * t + 3] & 0x80}

        def robo(parts):
            out = []
            for fr, lf, mirror in parts:
                m = mirror and not fr["flags"] & 0x8000
                for code, dx, dy, tall in fr["pieces"]:
                    h = 2 if tall else 1
                    dxe = -16 - dx if m else dx
                    base = code & ~(h - 1) if tall else code
                    for r in range(h):
                        out.append(((base + r) % n, bool(m), False, -16 - dxe, -16 - dy - lf - 16 * (h - 1) + 16 * r))
            return out

        def lift(legs):
            return -11 if legs == 0x13 else 0 if legs == 0x14 else (-1 if (legs - 0x0A) & 2 else 0)
        self.robo = {}

        def put(cells, num):
            k, at = key(cells)
            self.robo.setdefault(k, (num, at))
        for li, legs in enumerate(MK.LEGS):
            for ti, t in enumerate(MK.TORSOS):
                for fl in (0, 1):
                    for left in (0, 1):
                        lg = 0x12 if t == 0x04 and legs != 0x14 else legs
                        i = ((li * 9 + ti) * 2 + fl) * 2 + left
                        parts = [(frs[lg], 0, left), (frs[t], lift(legs), left)]
                        if fl and t in MK.GUN_TORSOS:
                            parts.append((frs[t + 5], lift(legs), False))
                        put(robo(parts), ("ROBO", i))
                        if t in MK.GUN_TORSOS:
                            parts = [(frs[lg], 0, left), (frs[0x24 + t], lift(legs), False)]
                            if fl:
                                parts.append((frs[0x2E if t == 4 else 0x2C if t & 1 else 0x2A], lift(legs), t in (2, 3)))
                            put(robo(parts), ("ROBO3", (li * 5 + t) * 2 + left) + ((t, lift(legs)) if fl else ()))
        for li, legs in enumerate(MK.LEGS):
            for left in (0, 1):
                put(robo([(frs[legs], 0, left), (frs[0x21], lift(legs), left)]), ("POSE", 2 * li + left))
        for b in MK.BODIES:
            for left in (0, 1):
                put(robo([(frs[b], 0, left)]), ("BODY", (b - 0x1E) * 2 + left))
        for st in range(3):
            for up in (0, 1):
                put(robo([(frs[0x1C], 0, 0), (frs[0x19 + st], -up, 0)]), ("HELD", 2 * st + up))
            put(robo([(frs[0x1D], 0, 0), (frs[0x19 + st], -11, 0)]), ("HELD", 6 + st))
        # one cell each: his shots (weapon 0's by its kind, weapon 1's by its direction), the bullets, their muzzle flashes
        self.shot, self.bullet = {}, {}
        for i, (code, fx) in enumerate(MK.SHOTS):
            self.shot.setdefault((code, fx, False), e["V9_SH_BASE"] + i)
        L32 = S.L32
        for d in range(16):
            at = L32(prog, L32(prog, L32(prog, 0x1583E + 4) + 4 * d))
            code = int.from_bytes(prog[at + 8:at + 10], "big")
            self.shot.setdefault((code, 9 <= d <= 15, 5 <= d <= 11), e["V9_W1_BASE"] + d)
            frame, fx, fy = prog[0x70D2 + 12 * d + 8], bool(prog[0x70D2 + 12 * d + 10]), bool(prog[0x70D2 + 12 * d + 11])
            at = L32(prog, L32(prog, 0x3893E + 4) + 4 * frame)
            self.bullet[("bullet", int.from_bytes(prog[at + 4:at + 6], "big"), d)] = e["V9_EBD_BASE"] + d
            at = L32(prog, L32(prog, 0x389CE + 4) + 4 * frame)
            self.bullet[("flash", int.from_bytes(prog[at + 4:at + 6], "big"), d)] = e["V9_EBF_BASE"] + d
        self.spark = o["M4_SPARK"]                                   # + the flips (bit 0 x, bit 1 y)


_tables = None
_data = None


class Moments:
    def __init__(self, name):
        global _tables
        self.run = J.Run(name)
        if _tables is None:
            _tables = Tables()
        self.t = _tables
        self.solids = {}
        self.guns = {}
        self.off = collections.Counter()                        # his drawn place - the trace's
        for ln in open(self.run.dir / "trace.txt"):
            if not ln.startswith("T "):
                continue
            tk = int(ln.split()[1])
            c, g = {}, {}
            for e in re.search(r"\| C (.*?) \| S", ln)[1].split(";"):
                f = e.split()
                if f:
                    c[int(f[0])] = (int(f[1], 16), int(f[2], 16), int(f[3]), int(f[4]), int(f[6], 16) if len(f) > 6 else 0)
            for e in re.search(r"\| O (.*?) \| P", ln)[1].split(";"):
                f = e.split()
                if f:
                    g[int(f[0])] = int(f[16], 16)
            h = {}
            for e in re.search(r"\| H (.*?) \| C", ln)[1].split(";"):
                f = e.split()
                if f:
                    h[int(f[0])] = (int(f[1]), int(f[2]), " ".join(f[3:]))
            self.solids[tk], self.guns[tk] = c, (g, h)

    def groups(self, t):
        """[(owner, [(code, pal, fx, fy, world x, world y, blink)])] in the arcade's draw order (the back one first)."""
        cx, cy, ent = self.run.ticks[t]
        own = self.run.own[t][1]
        out = []
        for code, pal, fx, fy, x, y, i, ow in J.spr_cells(ent, own):
            x -= 512 if x >= 384 else 0
            c = (code % self.t.n, pal, bool(fx), bool(fy), x + cx, y + cy, bool(ent[i][1] & 0x0800))
            if out and out[-1][0] == ow:
                out[-1][1].append(c)
            else:
                out.append((ow, [c]))
        return out

    def state(self, t, strict=False):
        run, T = self.run, self.t
        cx, cy, _ = run.ticks[t]
        tr = run.trace[t]
        guns, shots = self.guns[t]
        objs, who, notes = [], [], []
        o = T.o
        nop = [k for k, x in enumerate(C.PRESS_X) if self.pressed(t, x)]

        def add(n, x, y, fl, ow):
            objs.append([n, int(x), int(y), int(fl)])
            who.append(ow)
        for ow, cs in self.groups(t):
            green = any(c[1] == 15 for c in cs)
            if ow == "r":
                for c in [c for c in cs if c[0] == 0x167]:              # a spark at his gun's mouth
                    add(T.spark + c[2] + 2 * c[3], c[4] + 8, c[5] + 8, False, "r")
                cs = [c for c in cs if c[0] != 0x167]
                k, at = key([(c[0], c[2], c[3], c[4], c[5]) for c in cs])
                num = T.robo.get(k)
                if num is None:
                    notes.append(("RoboCop", sorted(k)))
                    continue
                num, org = num
                more = num[2:]
                ax, ay = at[0] - org[0], at[1] - org[1]
                self.off[(ax - tr["x"], ay - tr["y"])] += 1
                num = o["M4_" + num[0]] + num[1] if num[0] in ("HELD", "ROBO3", "POSE") else f"{num[0]}+{num[1]}"
                add(num, ax, ay, green, "r")
                if more:                                                # weapon 3's blast, in front of him
                    add(o["M4_BLAST"] + more[0], ax, ay - more[1], green, "r")
            elif ow == "l":
                c = [c for c in cs if c[0] == 0x4CC]
                add(o["M4_LIFT"], c[0][4] + 15, c[0][5] + 15, False, "lift")
            elif ow and ow[0] == "o":
                q = tr["objs"].get(int(ow[1:]))
                if q is None:
                    notes.append((ow, "no object in the trace"))
                    continue
                self.obj(add, q, guns.get(int(ow[1:]), 0), cs, ow, green, notes, cx)
            elif ow and ow[0] == "c":
                q = self.solids[t].get(int(ow[1:])) or self.solids.get(t - 1, {}).get(int(ow[1:]))   # (drawn, then gone in the same tick)
                if q is None:
                    notes.append((ow, "no solid in the trace"))
                    continue
                self.solid(add, q, cs, ow, notes)
            elif ow and ow[0] == "h":
                q = shots.get(int(ow[1:]))
                for c in cs[:1]:
                    n = T.spark + c[2] + 2 * c[3] if c[0] == 0x167 else T.shot.get((c[0], c[2], c[3]))
                    if n is not None and len(cs) == 1:
                        add(n, c[4] + 8, c[5] + 8, False, ow)
                    else:
                        self.by_cells(add, "M4_W3", self.w3(), cs, (q[0], q[1]) if q else None, ow, notes)
            elif ow and ow[0] == "p":
                q = [p for p in tr["projs"] if int(p[0]) == int(ow[1:])]
                q = q[0] if q else None
                if q and int(q[1]) == 3 and cs[0][0] != 0x167:
                    flash = [c for c in cs if c[0] in self.fb_flash()]
                    self.by_cells(add, "M4_FB", self.fb(), [c for c in cs if c not in flash], (int(q[3]), int(q[4])), ow, notes)
                    if flash:
                        add(o["M4_FBF"] + int(q[5]), float(q[10]), float(q[11]), False, ow)
                    continue
                for c in cs:
                    d = int(q[5]) if q else None
                    if c[0] == 0x167:
                        add(T.spark + c[2] + 2 * c[3], c[4] + 8, c[5] + 8, False, ow)
                        continue
                    n = [v for k, v in T.bullet.items() if k[1] == c[0] and (k[2] == d or d is None)]
                    if not n:
                        notes.append((ow, "bullet", hex(c[0]), d))
                        continue
                    add(n[0], c[4] + 8, c[5] + 8, False, ow)
            else:
                notes.append((ow, [hex(c[0]) for c in cs]))
        objs, who = self.cover(objs[::-1], who[::-1], nop)
        st = {"cam": [int(cx), int(cy)], "objs": objs, "blink": 1, "owners": who, "notes": notes}
        if nop:
            st["nop"] = nop
        mv = self.moving(t)
        if mv is not None:
            st["moving"] = mv
        w = run.text(t)
        if w is not None:
            st["text"] = [[i // 32, i % 32, int(v)] for i, v in enumerate(w[:1024]) if v & 0xFFF or v >> 12]
        if strict:
            assert not notes, notes
        return st

    def moving(self, t):
        """The facing of the vehicle that layer A shows: the only one; the one not at its rest; of two at rest the one that moved last; at
        the entrance, where both move, the right one (0). None: no vehicle."""
        if not hasattr(self, "_moving"):
            self._moving, last, moved = {}, {}, 0
            for q, tr in sorted(self.run.trace.items()):
                ve = {1 if v["face"] else 0: v["x"] for v in tr["objs"].values() if v["type"] == 0x22}
                for f, x in ve.items():
                    if last.get(f, x) != x:
                        moved = f
                    last[f] = x
                away = [f for f, x in ve.items() if x != (1791 if f else 2046)]
                if ve and self.run.ticks.get(q, (0,))[0] == 1792:
                    self._moving[q] = next(iter(ve)) if len(ve) == 1 else away[0] if len(away) == 1 else 0 if len(away) == 2 else moved
        return self._moving.get(t)

    @staticmethod
    def data():
        from v9pic4 import Data
        global _data
        if _data is None:
            _data = Data()
        return _data

    def pressed(self, t, x):
        """Whether the press at x is destroyed at tick t: seen before and no longer there while the camera is near."""
        if not hasattr(self, "_gone"):
            self._gone = {}
            for k in C.PRESS_X:
                seen = [q for q, tr in self.run.trace.items() if any(v["type"] == 0x1A and v["x"] == k for v in tr["objs"].values())]
                self._gone[k] = max(seen) if seen else None
        g = self._gone[x]
        if g is None or t <= g:
            return False
        cam = self.run.ticks[t][0]
        return x - 300 < cam < x + 60                                 # (behind the camera it has only been put away)

    def cover(self, objs, who, nop):
        """The gantries' covering cells, in front of all the arcade draws before the press: one a place that a piece of theirs touches
        (the press's own records hold only what its gantry leaves visible)."""
        _data = self.data()
        o = self.t.o
        out, ow = [], []
        for k, x in enumerate(C.PRESS_X):
            at = [i for i, w in enumerate(who) if isinstance(objs[i][0], int) and 0 <= objs[i][0] - o["M4_PMID"] < 2 and objs[i][1] == x]
            if k in nop or not at:
                if k in nop:
                    continue
                at = [-1]                                             # (the press itself out of the list: all are behind)
            w = [int(v) for v in _data.words(f"m4_gcov{k}")[1:]]
            hit = set()
            for n, ox, oy, fl in objs[at[0] + 1:]:
                for place, bank, flash, dx, dy in _data.rec(_data.number(n)):
                    for j in range(0, len(w), 3):
                        if abs(w[j] - (ox + dx)) < 16 and abs(w[j + 1] - (oy + dy)) < 16:
                            hit.add(j)
            out.append((at[0] + 1, [[w[j + 2], w[j], w[j + 1], 0] for j in sorted(hit)]))
        for i, cs in sorted(out, key=lambda q: -q[0]):
            objs = objs[:i] + cs + objs[i:]
            who = who[:i] + ["cover"] * len(cs) + who[i:]
        return objs, who

    # --- the objects by type
    def obj(self, add, q, gun, cs, ow, green, notes, cx):
        T, o = self.t, self.t.o
        typ, f, face, x, y = q["type"], q["frame"], q["face"], q["x"], q["y"]
        if typ in T.ety:
            base, nf, fl = T.ety[typ]
            w0 = S.TYPES[typ][0]
            st = 0
            if fl & 1:
                st = 1 if q["pal"] == 12 and S.TYPES[typ][1] else 2 if q["pal"] == 15 else 3 if fl & 0x40 and q["pal"] == (fl >> 1 & 7) + 8 else 0
            kind = gun if gun < 3 else 0
            # the hostage's bubble: list 4, its own number
            if typ == 4 and all(c[1] == 4 for c in cs):
                add(o["M4_HELP"], x, y, False, ow)
                return
            if not 1 <= f <= nf:
                notes.append((ow, f"type {typ:02X} frame {f} past {nf}"))
                return
            if typ == 5:
                f = self.bike(cs, x, y, cx)
                if f is None:
                    notes.append((ow, "no composite of $05", sorted((c[0], c[4] - x, c[5] - y) for c in cs)))
                    return
            add(base + ((st * nf + f - 1) * 3 + kind) * 2 + (1 if face else 0), x, y, green, ow)
        elif typ == 0x12:
            add(o["M4_SLAB"], x, y, False, ow)
        elif typ == 0x19:
            add(T.e["V9_CAR_BASE"] + f - 1, x, y, False, ow)
        elif typ == 0x1A:
            for n, at in ((o["M4_PMID"] + (y == 670), y), (o["M4_PCAP"] + max(0, y - 735), y), (o["M4_PROD"] + max(0, (751 - y) >> 4), 670),
                          (o["M4_PCOL"] + y - 670, 670)):
                add(n, x, at, False, ow)
        elif typ == 0x1B:
            add(o["M4_ROLL"] + f - 1, x, y, False, ow)
        elif typ == 0x1E:
            add(T.e["V9_GR_BASE"] + f - 1, x, y, False, ow)
        elif typ == 0x21:
            add(o["M4_MAG"], x, y + o["M4_MAG_DY"], False, ow)
        elif typ == 0x22:
            add(o["M4_VEH"] + 2 * face + f - 1, x, y + o["M4_VEH_DY"], green, ow)
        elif typ == 0x23:
            add(o["M4_ARM"] + face, x, y, green, ow)
        elif typ == 0x24:
            add(o["M4_CLAW"] + 2 * face + f - 1, x, y, green, ow)
        else:
            notes.append((ow, f"type {typ:02X}", [hex(c[0]) for c in cs][:6]))

    def solid(self, add, q, cs, ow, notes):
        o = self.t.o
        flags, typ, x, y, mark = q
        # one that flies is drawn where it stood before the tick's move: its place from its cells
        rec = self.data().rec(self.data().number(o["M4_SOL"] + typ))
        own = [c for c in cs if c[0] not in (0x165, 0x166)]
        x, y = min(c[4] for c in own) - min(r[3] for r in rec), min(c[5] for c in own) - min(r[4] for r in rec)
        add(o["M4_SOL"] + typ, x, y, any(c[1] == 15 for c in cs), ow)
        if any(c[0] == 0x165 for c in cs):                            # (the marker's entries come after the solid's: in front)
            add(o["M4_MARK"] + (mark & 7), x, y, False, ow)

    # --- weapon 3's shot and the fireball: told by their cells
    def w3(self):
        if not hasattr(self, "_w3"):
            prog, self._w3 = J.prog(), {}
            for d in (0, 1, 2, 3, 4, 12, 13, 14, 15):
                lst = S.L32(prog, S.W3_LIST + 4 * d)
                for age in range(6):
                    r, cs = S.L32(prog, lst + 4 * age), []
                    for i in range(9):
                        w = [int.from_bytes(prog[r + 12 * i + 2 * k:r + 12 * i + 2 * k + 2], "big", signed=k in (1, 2)) for k in range(6)]
                        if w[0] == 0xFFFF:
                            break
                        cs.append((w[4] % self.t.n, d >= 9, False, -16 - w[2], -16 - w[1]))
                    if cs:
                        self._w3.setdefault(frozenset(cs), []).append(6 * d + age)
        return self._w3

    def fb(self):
        if not hasattr(self, "_fb"):
            prog, self._fb = J.prog(), {}
            for d in range(9):
                q = prog[S.PROJ_DIRS + 12 * d:S.PROJ_DIRS + 12 * d + 12]
                cls, fx, fy = q[8], bool(q[10]), bool(q[11])
                for age in range(6):
                    r = S.L32(prog, S.L32(prog, S.PROJ_FRAMES3 + 4 * cls) + 4 * age)
                    cs = MK.mxc06_cells(MK.enemy_ents(prog, r, False, 4), 0, 0)
                    cs = [(c[0] % self.t.n, c[2] ^ fx, c[3] ^ fy, -14 - c[4] if fx else c[4], -14 - c[5] if fy else c[5]) for c in cs]
                    self._fb.setdefault(frozenset(cs), []).append(6 * d + age)
        return self._fb

    def bike(self, cs, x, y, cx):
        """The composite (1-5) of the motorcycle $05 whose cells these are; at the screen's edge the list lacks the cells outside."""
        if not hasattr(self, "_bike"):
            prog, self._bike = J.prog(), {}
            for f, idx in enumerate(((1, 1, 1), (2, 1, 2), (3, 2, 3), (4, 2, 4), (5, 3, 5)), 1):
                for fc in (False, True):
                    e = []
                    for table, i in zip((0x3900A, 0x39086, 0x390E6), idx):
                        e += MK.enemy_ents(prog, S.L32(prog, table + 4 * (i - 1)), fc, 0)
                    cells = J.cells()
                    self._bike.setdefault(frozenset((c[0] % self.t.n, c[2], c[3], c[4], c[5]) for c in MK.mxc06_cells(e, 0, 0)), f)
        k = frozenset((c[0], c[2], c[3], c[4] - x, c[5] - y) for c in cs)
        return self._bike.get(k) or next((f for q, f in self._bike.items() if k < q and all(not -16 < x + c[3] - cx < 256 for c in q - k)), None)

    def fb_flash(self):
        if not hasattr(self, "_fbf"):
            prog, self._fbf = J.prog(), set()
            for k in range(6):
                r = S.L32(prog, S.L32(prog, 0x389CE + 12) + 4 * k)
                if 0x10000 < r < 0x40000 and int.from_bytes(prog[r:r + 2], "big") <= 9:
                    self._fbf |= {c[0] % self.t.n for c in MK.mxc06_cells(MK.enemy_ents(prog, r, False, 4), 0, 0)}
        return self._fbf

    def by_cells(self, add, name, table, cs, at, ow, notes):
        if at is None:
            notes.append((ow, name, "no place"))
            return
        k = frozenset((c[0], c[2], c[3], c[4] - at[0], c[5] - at[1]) for c in cs)
        n = table.get(k)
        if n is None:
            notes.append((ow, name, at, sorted(k)))
            return
        add(self.t.o[name] + n[0], at[0], at[1], False, ow)


if __name__ == "__main__":
    m = Moments(sys.argv[1])
    cnt = collections.Counter()
    ex = {}
    for t in sorted(m.run.ticks):
        if t in m.run.own and t in m.run.trace:
            for q in m.state(t)["notes"]:
                k = (str(q[0])[0], str(q[1])[:40])
                cnt[k] += 1
                ex.setdefault(k, (t, q))
    for k, v in cnt.most_common(30):
        print(v, k, str(ex[k])[:700])
    print("his place - the trace's:", m.off.most_common(12))
