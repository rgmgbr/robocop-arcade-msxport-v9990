#!/usr/bin/env python3
"""om3_state.py: a moment of om1's captures of round 7 as the engine's state for v9pic7.py (rounds 4's and 5's readers for this map).

    Moments(run).state(tick) -> {"cam", "objs": [[number, x, y, flags]], "behind": [...], "boss", "text", "owners", "notes", "depth"}

objs: front first, as round 5's state has them; flags bit 0: the hit flash. behind: for each, whether it is a sprite behind layer A (bit 5
of its attributes): at the boss's place what the arcade draws before the boss. boss: [x, y, facing, frame (1-8), flash] while he is drawn.
The flights' covering cells stand in objs too (owner "cover"): one for each that a piece of somebody behind the flight touches, in front of
all that the arcade draws before the flight, behind what it draws after it (explosions only).

The numbers come by the engine's rules from the trace's fields where it holds them; the shots, the bursts and the flashes at the guns'
mouths, which it only has in part, are told by the arcade's cells. `rules` counts where each picture stands from its object's place: what
the engine's drawing has to add."""
import collections
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import om3com as C  # noqa: E402
import om3_sprites as S  # noqa: E402
import jy3_state as ST4  # noqa: E402
import nf3_state as ST5  # noqa: E402

J = C.J
BOOM = 6                                                           # the explosion's pictures
RIFLE = [0x95, 0x96, 0x97]                                         # the cells of the sniper's rifle on the ground, a solid of type 5
key = ST4.key


class Moments(ST5.Moments):
    """Round 5's reader with round 7's objects. bk: the book of om3_sprites.py (its numbers), layers: om3_layers.py's (the covers)."""
    book = layers = None

    def cover(self, objs, who, nop):
        return objs, who

    def n7(self, name, i=0):
        return self.book.at_of[name] + i

    # --- the objects of the list
    def obj(self, add, q, gun, cs, ow, green, notes, cx):
        typ, f, face, x, y = q["type"], q["frame"], q["face"], q["x"], q["y"]
        if typ in (0x0A, C.BOSS):
            return                                                 # layer A has them
        if q["dying"] and typ in (0x17, 0x1C, 0x1F):               # (drawn, then gone in the same tick: what it was a tick before)
            old = self.run.trace.get(self.now - 1, {"objs": {}})["objs"].get(int(ow[1:]))
            if old and old["type"] == typ:
                f = old["frame"]
        if typ == 0x1C:
            for name, part in (("ROBOT", [c for c in cs if c[0] < 0x630]), ("RFIRE", [c for c in cs if c[0] >= 0x630])):
                n = self.pic(name, part, place=(x, y)) if part else None
                if n:
                    add(self.n7(name, n[0]), n[1], n[2], green, ow)
                    self.rules[(f"{name}: picture - frame" if name == "ROBOT" else name, n[0] - f if name == "ROBOT" else f, n[1] - x, n[2] - y)] += 1
                elif part:
                    notes.append((ow, name, f, q["dying"], sorted((hex(c[0]), c[2], c[3], c[4] - x, c[5] - y) for c in part)))
        elif typ in (0x17, 0x1B, 0x1F):
            name = {0x17: "SPIKE", 0x1B: "BOX", 0x1F: "TURRET"}[typ]
            if not (typ == 0x17 and f == 0):
                add(self.n7(name, f - (9 if typ == 0x1B else 1)), x, y, green, ow)
        elif typ in (0x01, 0x02) and gun == S.TANK:
            add(self.n7("TANK1" if typ == 1 else "TANK2", 2 * (f - 1) + (1 if face else 0)), x, y, green, ow)
        else:
            super().obj(add, q, gun, cs, ow, green, notes, cx)

    # --- pictures by their cells (a cell without a pixel does not count)
    def drawn(self, code):
        if not hasattr(Moments, "_drawn"):
            Moments._drawn = (J.cells() != 0).any((1, 2))
        return bool(self._drawn[code % self.t.n])

    def tables(self):
        """{table: {the cells' key: [(index, its place's offset)]}} of the round's own pictures without a frame in the trace."""
        if not hasattr(Moments, "_tab"):
            n = self.t.n
            bare = lambda cs: [(c[0] % n, bool(c[2]), bool(c[3]), c[4], c[5]) for c in cs if self.drawn(c[0])]      # noqa: E731
            tab = {}

            def put(name, i, cs):
                k, at = key(bare(cs))
                tab.setdefault(name, {}).setdefault(k, []).append((i, at))
            for f in range(9):
                put("ROBOT", f, S.robot_cells(f))
            for k in range(4):
                put("RFIRE", k, S.rfire_cells(k))
            for k in (0, 1):
                put("BOMB", k, S.ball_cells(k, False, -8))
                for m in (0, 1):
                    put("LOB", 2 * m + k, S.ball_cells(k, bool(m), -7))
            for m in (0, 1):
                for k in range(4):
                    put("LOBF", 4 * m + k, S.lobfire_cells(k, bool(m)))
            for d in range(9):
                for age in range(6):
                    put("FLAME", 6 * d + age, S.flame_cells(d, age))
            for d in range(16):
                put("SHELL", d, S.shell_cells(d))
            seen = {k[1]: v for k, v in S.observed().items() if k[0] == 0x0E and k[3] == 0}
            for f in range(1, BOOM + 1):
                for face in (0, 1):
                    put("BOOM", 6 * (f - 1) + face, S.flipped(seen[f], True, False) if face else seen[f])
            Moments._class = {c[0]: typ for typ, names in ((6, ("FLAME",)), (5, ("SHELL",)), (7, ("LOBF",)), (4, ("BOOM", "BOMB")))
                              for nm in names for k in tab[nm] for c in k}
            Moments._tab = tab
        return self._tab

    def pic(self, name, cs, prefer=None, place=None):
        """(index, x, y) of the picture whose cells these are; prefer: a test on the index where two pictures are the same; place: where it
        stands, for a picture that the screen's edge cuts (the arcade's list lacks the cells outside)."""
        cs = [c for c in cs if self.drawn(c[0])]
        if not cs:
            return None
        k, at = key([(c[0], c[2], c[3], c[4], c[5]) for c in cs])
        got = self.tables().get(name, {}).get(k)
        if not got and place:
            cx, here = self.run.ticks[self.now][0], {(c[0], c[2], c[3], c[4], c[5]) for c in cs}
            for full, q in self.tables().get(name, {}).items():
                for i, org in q:
                    all_ = {(c, fx, fy, place[0] + org[0] + x, place[1] + org[1] + y) for c, fx, fy, x, y in full}
                    if here <= all_ and all(not -16 < c[3] - cx < 256 for c in all_ - here):
                        return i, place[0], place[1]
        if not got:
            return None
        i, org = next((g for g in got if prefer and prefer(g[0])), got[0])
        return i, at[0] - org[0], at[1] - org[1]

    def shots(self, add, ow, cs, t, notes):
        """An enemy's shot of the types 4 to 8 by its cells. Returns whether it was one."""
        no = int(ow[1:])
        q = next((p for p in self.run.trace[t]["projs"] if int(p[0]) == no), None)
        was = next((p for p in self.run.trace.get(t - 1, {"projs": []})["projs"] if int(p[0]) == no), None)
        self.tables()
        w = next((p for p in (q, was) if p and int(p[1]) in (4, 5, 6, 7, 8)), None)
        typ = int(w[1]) if w else next((self._class[c[0]] for c in cs if c[0] in self._class), None)
        if typ is None:
            return False
        w = w or (no, typ, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0)            # (a slot that a new shot took in the same tick)
        d, x, y, age, sx, sy = int(w[5]), int(w[3]), int(w[4]), int(w[7]), float(w[10]), float(w[11])
        rest = []
        for c in cs:                                               # the spark of a shot that a wall stops
            if c[0] == 0x167:
                add(self.t.spark + c[2] + 2 * c[3], c[4] + 7, c[5] + 7, False, ow)     # (nf8: 7 px, not 8)
            else:
                rest.append(c)
        cs = rest
        if not cs:
            return True

        def put(name, part, prefer=None, at=(x, y), what=None):
            n = self.pic(name, part, prefer, at) if part else None
            if n is None:
                return False
            base = 0 if name == "BOOM" else self.n7(name)
            add(base + n[0], n[1], n[2], False, ow)
            self.rules[(f"shot {typ} {name}", int(w[2]) if typ == 4 else "", n[1] - at[0], n[2] - at[1], "" if q else "gone")] += 1
            if what:
                self.rules[what(n[0])] += 1
            return True
        if typ == 4:
            ok = put("BOMB", cs, what=lambda i: ("bomb's ball by age & 1", (i - age) & 1, "state", int(w[2]))) or put("BOOM", cs, what=lambda i: ("bomb's burst: picture, age", i // 6 + 1, age, "facing", i % 6))
        elif typ == 5:
            ok = put("SHELL", cs, lambda i: i == d, what=lambda i: ("shell: its direction's cell", i == d))
        elif typ == 6:
            ok = put("FLAME", cs, lambda i: i // 6 == d, what=lambda i: ("flame: picture, age", i % 6, age, "its direction", i // 6 == d))
        elif typ == 7:
            ball = [c for c in cs if c[0] in (0x612, 0x613)]
            flash = [c for c in cs if c not in ball]
            ok = (not ball or put("LOB", ball, lambda i: i // 2 == (d == 11), what=lambda i: ("lob's ball by age & 1", (i - age) & 1, "dir", d, "mirrored", i // 2))) and \
                (not flash or put("LOBF", flash, at=(sx, sy), what=lambda i: ("lob's flash: picture, age", i % 4, age, "dir", d, "mirrored", i // 4)))
        else:
            flash = [c for c in cs if c[0] in self.fb_flash()]
            n0 = len(notes)
            ball = [c for c in cs if c not in flash]
            if ball:
                self.by_cells(add, "M4_FB", self.fb(), ball, (x, y), ow, notes)
            if flash:
                k = next((k for k, p in (("FBF", self.flash_of(0, d)), ("FBF2", self.flash_of(1, d)))
                          if {(c[0], c[2], c[3], c[4] - sx, c[5] - sy) for c in flash} == p), None)
                if k:
                    add(self.n7(k, d), sx, sy, False, ow)
                    self.rules[("cannon's flash", k, "age", age, "gone" if not q else "")] += 1
                else:
                    notes.append((ow, "flash", d, age, sorted((hex(c[0]), c[2], c[3], c[4] - sx, c[5] - sy) for c in flash)))
            ok = len(notes) == n0
        if not ok:
            notes.append((ow, "shot", typ, "dir", d, "age", age, sorted((hex(c[0]), c[2], c[3], c[4] - x, c[5] - y) for c in cs)))
        return True

    def flash_of(self, second, d):
        """The cells of the fireball's flash by direction: its first picture (ticks 1 and 2) or its second, three classes on."""
        if not hasattr(Moments, "_fbf12"):
            Moments._fbf12 = {}
        if (second, d) not in self._fbf12:
            prog, L32 = J.prog(), S.L32
            q = prog[S.S4.PROJ_DIRS + 12 * d:S.S4.PROJ_DIRS + 12 * d + 12]
            cls, fx, fy = q[8], bool(q[10]), bool(q[11])
            r = L32(prog, L32(prog, 0x389CE + 4 * 3) + 4 * (cls + 3 if second and cls <= 3 else cls))
            cs = C.MK.mxc06_cells(C.MK.enemy_ents(prog, r, False, 4), 0, 0)
            self._fbf12[second, d] = {(c[0] % self.t.n, bool(c[2] ^ fx), bool(c[3] ^ fy), -14 - c[4] if fx else c[4], -14 - c[5] if fy else c[5]) for c in cs}
        return self._fbf12[second, d]

    def groups(self, t):
        """Round 5's, and three things of this map: the sniper's rifle lies 48 px wide (round 5's test of a solid's place asks for 32); what is
        wholly above or below the window is nobody's (a shot's cells come round at y 512); in REMAINS ticks the arcade's list has no end and goes
        on with entries of an older one: those are left out."""
        gs = super().groups(t)
        y0 = self.run.ticks[t][1] + J.WIN0
        gs = [g for g in gs if any(y0 - 16 < c[5] < y0 + J.WINH for c in g[1])]
        for n, q in self.solids.get(t, {}).items():
            if any(ow == f"c{n}" for ow, _ in gs):
                continue
            for i, (ow, cs) in enumerate(gs):
                if [c[0] for c in cs] == RIFLE and abs(cs[0][4] + 23 - q[2]) <= 1 and abs(cs[0][5] + 7 - q[3]) <= 1:
                    gs[i] = (f"c{n}", cs)
        if self.remains(t):
            gs = gs[:-1]
        return gs

    def remains(self, t):
        """Whether the marks of this tick's list go past its entries: its last group is the rest of an older list."""
        return len(self.run.own[t][1]) > sum(len(e[2]) for e in self.run.ticks[t][2])


    def state(self, t, strict=False):
        self.now = t
        if not hasattr(self, "rules"):
            self.rules = collections.Counter()
        tr = self.run.trace[t]
        for ow, cs in self.groups(t):                              # (drawn, then gone in the same tick: the trace, read after it, lacks it)
            if ow and ow[0] == "o" and int(ow[1:]) not in tr["objs"] and int(ow[1:]) in self.run.trace.get(t - 1, {"objs": {}})["objs"]:
                tr["objs"][int(ow[1:])] = dict(self.run.trace[t - 1]["objs"][int(ow[1:])], gone=1)
            if ow and ow[0] == "c" and [c[0] for c in cs] == RIFLE and all(int(ow[1:]) not in self.solids.get(u, {}) for u in (t, t - 1)):
                self.solids[t][int(ow[1:])] = (132, 5, cs[0][4] + 23, cs[0][5] + 7, 0)
        # the shots of the types 4 to 8 are read here, the rest by rounds 4's and 5's readers: which must not see them
        whole = self.groups(t)
        mine, extra = {}, []
        for i, (ow, cs) in enumerate(whole):
            if ow and ow[0] == "p":
                got, notes = [], []
                if self.shots(lambda n, x, y, fl, o, got=got: got.append([n, int(x), int(y), int(fl)]), ow, cs, t, notes):
                    mine[i] = got
                    extra += notes
        gs = whole
        self.groups = lambda q, keep=self.groups: [g for i, g in enumerate(gs) if i not in mine] if q == t else keep(q)
        try:
            st = super().state(t, False)
        finally:
            del self.groups
        self.gone(st, whole, tr)
        # their places in the list: by the arcade's order
        order = {}
        for i, (ow, _) in enumerate(whole):
            order.setdefault(ow if ow != "l" else "lift", []).append(i)
        at = []
        seen = collections.Counter()
        for ow in st["owners"][::-1]:                              # (a group's pieces stay together: its number in the arcade's order)
            q = order[ow]
            at.append(q[0] if len(q) == 1 else q[min(seen[ow], len(q) - 1)])
            seen[ow] += len(q) > 1
        rows = [(i, k, o, ow) for k, (i, o, ow) in enumerate(zip(at, st["objs"][::-1], st["owners"][::-1]))]
        for i, got in mine.items():
            rows += [(i, k, o, whole[i][0]) for k, o in enumerate(got)]
        rows.sort(key=lambda r: (r[0], r[1]))
        rows.reverse()
        st["notes"] += extra
        # layer A's things
        typ = {}
        for i, (ow, _) in enumerate(whole):
            q = tr["objs"].get(int(ow[1:])) if ow and ow[0] == "o" else None
            typ[i] = q["type"] if q else None
        boss = [i for i in typ if typ[i] == C.BOSS]
        st["boss"] = self.boss(tr["objs"][int(whole[boss[0]][0][1:])], whole[boss[0]][1], st["notes"]) if boss else None
        st["behind"] = [bool(boss) and i < boss[0] for i, _, _, _ in rows]
        st["objs"], st["owners"] = [r[2] for r in rows], [r[3] for r in rows]
        st["covers"] = []
        for i in typ:
            if typ[i] == 0x0A:
                q = tr["objs"][int(whole[i][0][1:])]
                self.covered(st, [r[0] for r in rows], i, [k for k, f in enumerate(C.FLIGHTS) if (f[2], f[3]) == (q["x"], q["y"])][0], typ)
                break
        st.pop("cab", None)
        st.pop("late", None)
        st.pop("both", None)
        st["depth"] = []
        return st

    def gone(self, st, whole, tr):
        """A bullet or a grenade that was drawn and gone in the same tick is not in the trace: the bullet's direction is told by its cell's flips,
        the grenade's picture and place by its cell."""
        prog, cs = J.prog(), dict(whole)
        if not hasattr(Moments, "_flips"):
            Moments._flips = {}
            for (kind, code, d), n in self.t.bullet.items():
                self._flips.setdefault((code, bool(prog[0x70D2 + 12 * d + 10]), bool(prog[0x70D2 + 12 * d + 11])), n)
        there = {int(p[0]) for p in tr["projs"]}
        for q, ow in zip(st["objs"], st["owners"]):
            if ow[0] == "p" and int(ow[1:]) not in there:
                c = next((c for c in cs[ow] if self._flips.get((c[0], c[2], c[3])) and any(k[1] == c[0] and v == q[0] for k, v in self.t.bullet.items())), None)
                if c:
                    q[0] = self._flips[c[0], c[2], c[3]]
            elif ow[0] == "o" and tr["objs"][int(ow[1:])].get("gone") and tr["objs"][int(ow[1:])]["type"] == 0x1E:
                c = cs[ow][0]
                for f in range(1, 5):
                    b = C.frame_cells(0x1E, f, 0, 0)[0]
                    if b[0] % self.t.n == c[0]:
                        q[0], q[1], q[2] = self.t.e["V9_GR_BASE"] + f - 1, c[4] - b[4], c[5] - b[5]

    def covered(self, st, at, i, k, typ):
        """The covering cells of flight k (the i-th group): of all whose group comes before it, the cells that their pieces touch."""
        cells, front = self.layers["covers_at"][k], sum(1 for q in at if q > i)
        hit = set()
        for n, x, y, fl in st["objs"][front:]:
            for px, bank, blink, ox, oy in self.pieces(n):
                for j, (cx, cy, no) in enumerate(cells):
                    if abs(cx - x - ox) < 16 and abs(cy - y - oy) < 16:
                        hit.add(j)
        new = [[self.n7("COVER", cells[j][2]), cells[j][0], cells[j][1], 0] for j in sorted(hit)]
        st["objs"][front:front] = new
        st["owners"][front:front] = ["cover"] * len(new)
        st["behind"][front:front] = [False] * len(new)
        st["covers"] = len(new)

    def pieces(self, n):
        bk = self.book
        if isinstance(bk, _Book):
            return bk.pieces(n)
        if isinstance(n, str):
            t, i = n.split("+")
            r = bk.named[t][int(i)]
        else:
            r = bk.ent[n]
        return bk.recs[r]

    def boss(self, q, cs, notes):
        """[x, y, facing, frame, flash] by the cells drawn (his frame in the trace is 1 again while he dies)."""
        if not hasattr(Moments, "_boss"):
            n = self.t.n
            Moments._boss = {(face, f): {(c[0] % n, bool(c[2]), bool(c[3]), c[4], c[5]) for c in C.frame_cells(C.BOSS, f, face, 1) if self.drawn(c[0])}
                             for face in (0, 1) for f in range(1, 9)}
        x, y = q["x"], q["y"]
        cx = self.run.ticks[self.now][0]
        for dx in (0, -16, 16):
            k = {(c[0], c[2], c[3], c[4] - x - dx, c[5] - y) for c in cs if self.drawn(c[0])}
            for (face, f), full in self._boss.items():
                if k <= full and all(not -16 < x + dx + c[3] - cx < 256 for c in full - k):
                    self.rules[("boss: his cells' place - the trace's", dx, "frame", f == q["frame"], "facing", face == q["face"], "dying", q["dying"])] += 1
                    return [x + dx, y, face, f, int(any(c[1] == 15 for c in cs))]
        notes.append(("boss", q, len(cs)))
        return None


def prepare(book, layers):
    """The numbers and the covering cells that the reader needs; places: om3_sprites.add_covers()'s answer in layers["covers_at"]."""
    Moments.book, Moments.layers = book, layers


class _Book:
    """The numbers and the pieces of build/v9k/r7 (v9pic7.Data) in the place of om3_sprites' book."""

    def __init__(self, d):
        self.d, self.at_of = d, {k[3:]: v for k, v in d.o.items() if k.startswith("N7_")}

    def pieces(self, n):
        return self.d.rec(self.d.number(n))


def from_data(d):
    """The reader for the generator's files alone."""
    prepare(_Book(d), {"covers_at": d.cov})


if __name__ == "__main__":
    import om3_bank0 as B0
    import om3_layers as LY
    f = B0.fit(range(1), kicks=2, tune=2)
    b = S.build(f)
    prepare(b, {"covers_at": S.add_covers(b, LY.cover_cells(f))})
    S.place(b)
    notes, ex, n = collections.Counter(), {}, 0
    rules = collections.Counter()
    for name in C.runs(sys.argv[1:] or None):
        m = Moments(name)
        for t in sorted(m.run.ticks):
            if t in m.run.own and t in m.run.trace:
                s = m.state(t)
                n += 1
                for q in s["notes"]:
                    k = (str(q[0])[0], str(q[1:4])[:60])
                    notes[k] += 1
                    ex.setdefault(k, (name, t, q))
        rules.update(m.rules)
    print(n, "moments")
    for k, v in notes.most_common(30):
        print(v, k, str(ex[k])[:420])
    for k, v in sorted(rules.items(), key=str):
        print("  rule", k, v)
