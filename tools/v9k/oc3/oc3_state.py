#!/usr/bin/env python3
"""oc3_state.py: a moment of oc1's captures of round 8 as the engine's state for v9pic8.py (rounds 4's, 5's and 7's readers for this map).

    Moments(run).state(tick) -> {"cam", "objs": [[number, x, y, flags]], "behind": [...], "grid": [[kind, x, y, frame]],
                                 "fight": from the tick the big robots are made on, "robots": [[which, x, y, facing, body, gun, bob, flash]],
                                 "text", "owners", "notes", "depth"}

objs: front first, as round 7's state has them; flags bit 0: the hit flash. behind: for each, whether it is a sprite behind layer A (bit 5
of its attributes): what the arcade draws before the beam or the spike that it touches; what touches none goes by its list (whoever the
arcade draws before list 4, but his shots). grid: the beams ("laser") and the spikes ("spike") that layer A shows, frame 1-5.
robots: the two big ones, layer A's in the fight: which 0 = $2A, 1 = $2C; body 1-8, gun 0-2 (ED-209's; -1: none), bob: the gun's place
above its first one (0, 3 or 6 px: by the body's frame, but while it dies the body is 1 and the gun stays where it was).
depth: the pairs that touch, for the engine's rule: (the object's type, "laser" or "spike", before or behind)."""
import collections
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import oc3com as C  # noqa: E402
import oc3_sprites as S  # noqa: E402
import om3_state as ST7  # noqa: E402
import nf3_state as ST5  # noqa: E402
import jy3_state as ST4  # noqa: E402

J = C.J
LASER, SPIKE = 0x18, 0x17
GRID = {LASER: "laser", SPIKE: "spike"}
RIFLE = ST7.RIFLE
box, touch = ST5.box, ST5.touch


class Moments(ST7.Moments):
    """Round 7's reader with round 8's objects. bk: the book of oc3_sprites.py (its numbers)."""
    layers = {"covers_at": []}

    def groups(self, t):
        """Round 7's, with the cells of an object far off the window put right: the sprites' x is modulo 512 (a robot 130 px left of it has cells at 376)."""
        gs, objs = super().groups(t), self.run.trace[t]["objs"]
        for i, (ow, cs) in enumerate(gs):
            q = objs.get(int(ow[1:])) if ow and ow[0] == "o" else None
            if q and any(abs(c[4] - q["x"]) > 256 for c in cs):
                gs[i] = (ow, [c[:4] + ((c[4] - q["x"] + 256) % 512 - 256 + q["x"],) + c[5:] for c in cs])
        return gs

    def fight(self, t):
        """Whether the big robots have been made: from that tick to the round's end the robots' layer and the fight's bottom group are on (while the
        camera is high enough: v9pic8.py), also in the ticks between the last one's end and the round's."""
        if not hasattr(self, "_made"):
            self._made = min((k for k, tr in self.run.trace.items() if any(q["type"] in C.BOSSES for q in tr["objs"].values())), default=1 << 30)
        return t >= self._made

    def shots(self, add, ow, cs, t, notes):
        """Round 7's, with the flash at ED-209's gun that a shell (type 5) of its own shows in its first and third tick, before the shell (or before its
        spark, when it strikes at the muzzle)."""
        fl = [c for c in cs if c[0] in S.EDFL_CODES]
        if not fl:
            return super().shots(add, ow, cs, t, notes)
        rest = [c for c in cs if c[0] not in S.EDFL_CODES]
        done = super().shots(add, ow, rest, t, notes) if rest else True
        q = next(p for p in self.run.trace[t]["projs"] if int(p[0]) == int(ow[1:]))
        sx, sy, here = int(float(q[10])), int(float(q[11])), {(c[0], c[2], c[3], c[4], c[5]) for c in fl}
        k = next((k for k in range(12) if here == {(c[0], c[2], c[3], sx + c[4], sy + c[5]) for c in S.edfl_cells(k)}), None)
        if k is None:
            notes.append((ow, "ED-209's flash", q[5], sorted((hex(c[0]), c[2], c[4] - sx, c[5] - sy) for c in fl)))
        else:
            add(self.n7("EDFL", k), sx, sy, False, ow)
            self.rules[("ED-209's flash: number", k, "direction", int(q[5]), "gone" if int(q[7]) else "")] += 1
        self.rules[("ED-209's flash before the shell", cs.index(fl[0]) >= len(rest))] += 1
        return done

    def cage_groups(self, cs):
        """The lifts' cages in one group: each its ten cells in the arcade's order (a cell off the screen is not in the list)."""
        out = {}
        for c in cs:
            k = next((q for q in S.CAGE if q[0] == c[0]), None)
            if k is None:
                return None
            out.setdefault((c[4] - k[4], c[5] - k[5]), []).append(c)
        return out

    def robot(self, q, cs, notes):
        """[which, x, y, facing, body, gun, bob, flash] by the cells drawn; None: not on the picture."""
        cls = type(self)
        n = self.t.n
        if not hasattr(cls, "_robots"):
            cls._robots = {(typ, face, f): {(c[0] % n, bool(c[2]), bool(c[3]), c[4], c[5]) for c in C.frame_cells(typ, f, face, 1) if self.drawn(c[0])}
                           for typ in C.BOSSES for face in (0, 1) for f in range(1, 9)}
            cls._guns = {(face, g, bob): {(c[0] % n, bool(c[2]), bool(c[3]), c[4], c[5]) for c in S.gun_cells(g, bob, face) if self.drawn(c[0])}
                         for face in (0, 1) for g in range(3) for bob in (0, 3, 6)}
        typ, x, y = q["type"], q["x"], q["y"]
        cx = self.run.ticks[self.now][0]
        here = {(c[0], c[2], c[3], c[4] - x, c[5] - y) for c in cs if self.drawn(c[0])}
        if not here:
            return None
        guns = {c for c in here if c[0] in S.GUN_CODES} if typ == C.ED else set()
        body = here - guns
        off = lambda full, part: all(not -16 < x + c[3] - cx < 256 for c in full - part)                              # noqa: E731
        green = int(any(c[1] == 15 for c in cs))
        for f in [q["frame"]] + [f for f in range(1, 9) if f != q["frame"]]:
            full = self._robots.get((typ, q["face"], f))
            if full is None or not (body <= full and off(full, body)):
                continue
            if typ == C.OLIVE:
                return [0, x, y, q["face"], f, -1, 0, green]
            for bob in [S.BOB[f]] + [b for b in (0, 3, 6) if b != S.BOB[f]]:
                for g in range(3):
                    if guns <= self._guns[q["face"], g, bob] and off(self._guns[q["face"], g, bob], guns):
                        self.rules[("ED-209's gun: dying" if q["dying"] else "ED-209's gun", "its place by the body's frame", bob == S.BOB[f])] += 1
                        return [1, x, y, q["face"], f, g, bob, green]
        notes.append(("robot", f"{typ:02X}", q["frame"], q["face"], q["dying"], sorted((hex(c[0]), c[1], c[3], c[4]) for c in here)[:6]))
        return None

    def obj(self, add, q, gun, cs, ow, green, notes, cx):
        typ, f, x, y = q["type"], q["frame"], q["x"], q["y"]
        if typ in GRID or typ in C.BOSSES:
            return                                                 # layer A has them
        if typ == 0x11:
            if f:
                add(self.n7("BAR", f - 1), x, y, green, ow)
        else:
            super().obj(add, q, gun, cs, ow, green, notes, cx)

    def state(self, t, strict=False):
        self.now = t
        if not hasattr(self, "rules"):
            self.rules = collections.Counter()
        tr = self.run.trace[t]
        keep = self.groups
        whole = keep(t)
        if whole and whole[-1][0] in (None, "?") and self.remains(t):
            whole = whole[:-1]
        # the lifts' cages are read here, the rest by the earlier rounds' readers: which must not see them
        cages, notes = {}, []
        for i, (ow, cs) in enumerate(whole):
            if ow == "l":
                g = self.cage_groups(cs)
                if g is None:
                    notes.append(("lift", [hex(c[0]) for c in cs][:12]))
                cages[i] = [[self.n7("CAGE"), x, y, 0] for x, y in (g or {})]
        gs = [g for i, g in enumerate(whole) if i not in cages]
        self.groups = lambda q: gs if q == t else keep(q)
        try:
            st = super().state(t, False)
        finally:
            self.__dict__.pop("groups", None)                      # (round 7's reader takes its own away itself)
        st["notes"] += notes
        for i, new in sorted(cages.items()):                       # their place in the list: list 3's first, behind RoboCop and before the people
            after = {ow for ow, _ in whole[i + 1:]}
            k = next((k for k, ow in enumerate(st["owners"]) if ow not in after), len(st["owners"]))
            st["objs"][k:k] = new
            st["owners"][k:k] = ["lift"] * len(new)
        typ = {}
        for ow, _ in whole:
            q = tr["objs"].get(int(ow[1:])) if ow and ow[0] == "o" else None
            typ[ow] = q["type"] if q else None
        # layer A's: the beams, the spikes and the robots
        st["grid"], st["robots"] = [], []
        for ow, cs in whole:
            if typ.get(ow) in GRID:
                q = tr["objs"][int(ow[1:])]
                f = self.grid_frame(typ[ow], q, cs, st["notes"])
                if f:
                    st["grid"].append([GRID[typ[ow]], q["x"], q["y"], f])
            elif typ.get(ow) in C.BOSSES:
                r = self.robot(tr["objs"][int(ow[1:])], cs, st["notes"])
                if r:
                    st["robots"].append(r)
        # before or behind layer A: by what they touch
        at = [(i, box([c]), GRID.get(typ[ow]) or "robot") for i, (ow, cs) in enumerate(whole) if typ.get(ow) in GRID or typ.get(ow) in C.BOSSES
              for c in cs if self.drawn(c[0])]
        counts = self.run.own[t][0]
        side, pairs = {}, []
        for i, (ow, cs) in enumerate(whole):
            if typ.get(ow) in GRID or typ.get(ow) in C.BOSSES:
                continue
            bs = [box([c]) for c in cs if self.drawn(c[0])]
            near = [(j, k) for j, b, k in at if any(touch(b, a) for a in bs)]
            for k in {k for _, k in near}:
                for a in {j < i for j, k2 in near if k2 == k}:
                    pairs.append((typ[ow] if typ.get(ow) is not None else ow[0], k, "before" if a else "behind"))
            sides = {j < i for j, _ in near}
            now = None if not sides else "both" if len(sides) == 2 else sides == {False}
            if ow in side and side[ow] is not None and now is not None and side[ow] != now:
                now = "both"
            if now is not None or ow not in side:
                side[ow] = now
        st["both"] = sorted(str(typ.get(ow)) for ow, s in side.items() if s == "both")
        st["behind"] = []
        for ow in st["owners"]:
            s = side.get("l" if ow == "lift" else ow)
            if s is None:                                          # it touches nothing: people and solids behind, the rest before
                s = (ow[0] == "o" and typ.get(ow) not in (0x0E, 0x1E)) or ow[0] == "c"
            st["behind"].append(bool(s))
        st["depth"], st["fight"] = pairs, self.fight(t)
        del st["boss"], st["covers"]
        return st

    def grid_frame(self, typ, q, cs, notes):
        """The frame of a beam or a spike by its cells (the one drawn: the trace has the next one in the tick of a change)."""
        cls = type(self)
        if not hasattr(cls, "_grid"):
            n = self.t.n
            cls._grid = {(ty, f): {(c[0] % n, bool(c[2]), bool(c[3]), c[4], c[5]) for c in C.frame_cells(ty, f, False, 0) if self.drawn(c[0])}
                         for ty in (LASER, SPIKE) for f in range(1, 6)}
        here = {(c[0], c[2], c[3], c[4] - q["x"], c[5] - q["y"]) for c in cs if self.drawn(c[0])}
        if not here:
            return 0
        cx = self.run.ticks[self.now][0]
        for f in [q["frame"]] + [f for f in range(1, 6) if f != q["frame"]]:
            full = self._grid.get((typ, f))
            if full and here <= full and all(not -16 < q["x"] + c[3] - cx < 256 for c in full - here):
                self.rules[(GRID[typ], "the frame drawn is the trace's", f == q["frame"])] += 1
                return f
        notes.append((GRID[typ], q["frame"], sorted((hex(c[0]), c[1], c[2], c[3], c[4]) for c in here)))
        return 0


def prepare(book):
    Moments.book = book


class _Book(ST7._Book):
    """The numbers and the pieces of build/v9k/r8 (v9pic8.Data) in the place of oc3_sprites' book."""

    def __init__(self, d):
        self.d, self.at_of = d, {k[3:]: v for k, v in d.o.items() if k.startswith("N8_")}


def from_data(d):
    """The reader for the generator's files alone."""
    prepare(_Book(d))


def survey(names, every=1):
    """Every moment read once: what the reader cannot tell, its rules, the pairs of depth."""
    notes, ex, n = collections.Counter(), {}, 0
    rules, depth, both = collections.Counter(), collections.Counter(), collections.Counter()
    for name in names:
        m = Moments(name)
        for t in sorted(m.run.ticks)[::every]:
            if t in m.run.own and t in m.run.trace:
                s = m.state(t)
                n += 1
                depth.update(s["depth"])
                for d in s["depth"]:
                    ex.setdefault(d, (name, t))
                both.update((b,) for b in s["both"])
                for q in s["notes"]:
                    k = (str(q[0])[0], str(q[1:4])[:60])
                    notes[k] += 1
                    ex.setdefault(k, (name, t, q))
        rules.update(m.rules)
    return n, notes, ex, rules, depth, both


if __name__ == "__main__":
    prepare(S.place(S.build(S.stub())))
    n, notes, ex, rules, depth, both = survey(C.runs(sys.argv[1:] or None))
    print(n, "moments")
    for k, v in notes.most_common(30):
        print(v, k, str(ex[k])[:420])
    for k, v in sorted(depth.items(), key=str):
        print("  depth", k if not isinstance(k[0], int) else (f"{k[0]:02X}",) + k[1:], v, ex[k])
    print("  both sides at once:", dict(both))
    for k, v in sorted(rules.items(), key=str):
        print("  rule", k, v)
