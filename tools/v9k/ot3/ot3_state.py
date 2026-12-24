#!/usr/bin/env python3
"""ot3_state.py: a moment of ot1's captures of round 9 as the engine's state for v9pic9.py (rounds 4's, 5's, 7's and 8's readers for this map).

    Moments(run).state(tick) -> round 8's state (tools/v9k/oc3/oc3_state.py) with this round's own:
      "cam": the arcade's camera; in the boss's place its x is this edition's one place, LOCK_CX (so the window shows the arcade's world from there)
      "place": "shaft", "row" (the camera moves on the top row: the front is layer A's, the city layer B's), "fight" (the camera stands: one picture in
         layer B, the robot in layer A), "end" (after his end: as "row")
      "grid": with the beams and the spike the lifts' cages, ["cage", x, y, 1], in the shaft; on the top row a cage is one of the objs. "sprites": the same shaft
         with the cages as sprites ({"objs", "owners", "behind", "grid"} for a second state), or None: both must show one picture
      "robots": [[1, x, y, facing, body, gun, bob, flash]]: $25, whose pictures are round 8's $2C's with the pod before them
      "men": whether the two men's colours are bank 3's; "box": whether the talk's black box stands; "talk": its letters, [[row, column, word], ...] by the
         arcade's text layer (in the ticks that have it: each twentieth)

objs: front first; flags bit 0: the hit flash. The missile $26, the kidnapper $27 and the president $28 are sprites by their own tables
(ot3_sprites.py); the missile's launch flash is the lob's, at the launch's place."""
import collections
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ot3com as C  # noqa: E402
import nf3_state as ST5  # noqa: E402
import oc3_sprites as S8  # noqa: E402
import oc3_state as ST8  # noqa: E402
import om3_sprites as S7  # noqa: E402
import om3_state as ST7  # noqa: E402
import ot3_sprites as S9  # noqa: E402

J = C.J
POD = range(0x982, 0x989)                       # the pod's cells, drawn after the body: in front of it
TALK_ROWS = range(6, 18)                        # the text layer's rows between the HUD's two groups that the talk uses (all inside of the box's 4 to 17)


class Moments(ST8.Moments):
    """Round 8's reader with round 9's objects."""

    def lock(self):
        """The first tick with the camera's x at BOSS_CX or over it; the tick of the robot's end; none: 1 << 30."""
        if not hasattr(self, "_lock"):
            ts = sorted(self.run.ticks)
            self._lock = next((t for t in ts if self.run.ticks[t][0] >= C.BOSS_CX), 1 << 30)
            big = [t for t, tr in self.run.trace.items() if any(q["type"] == C.BIG for q in tr["objs"].values())]
            self._last = max(big, default=1 << 30)
        return self._lock, self._last

    def place(self, t):
        lock, last = self.lock()
        if t >= lock:
            return "fight" if t <= last else "end"
        return "shaft" if self.run.ticks[t][1] > C.ROW_CY + 8 else "row"

    def fight(self, t):
        """Round 8's word for the ticks with the fight's bottom group: from the lock to the round's end (ENEMY stays written after it)."""
        return t >= self.lock()[0]

    def __init__(self, name):
        super().__init__(name)
        self.low_punch()
        T = self.t                                                  # (this round's own tables of $01, $02 and the solids: their rows of ETYPE)
        T.ety = {**T.ety, 0x01: (self.n7("T01", 0), S9.NF1, T.ety[0x01][2]), 0x02: (self.n7("T02", 0), S9.NF2, T.ety[0x02][2])}

    def solid(self, add, q, cs, ow, notes):
        """Round 4's reader, the solids' numbers in this round's own table."""
        sol, new = self.t.o["M4_SOL"], self.n7("SOL", 0)
        super().solid(lambda n, *more: add(new + n - sol if sol <= n < sol + 16 else n, *more), q, cs, ow, notes)

    def low_punch(self):
        """The punch while he aims up (round 5's UP_PUNCH: his torso a line lower on some of the walk's steps): the numbers that round 5 gave it."""
        t = self.t
        if getattr(t, "low", False):
            return
        t.low = True
        for ti in (6, 7, 8):
            i = ((8 * 9 + ti) * 2) * 2                              # (legs $12, a punch's torso)
            k, at = next((k, v[1]) for k, v in t.robo.items() if v[0] == ("ROBO", i))
            top = {c for c in k if c[4] < 32}
            low = frozenset((c[0], c[1], c[2], c[3], c[4] + (c in top) - 1) for c in k)       # (the key counts from the least y: the torso's, which is one lower)
            t.robo.setdefault(low, (("ROBO", i + 1), (at[0], at[1] + 1)))

    def grid_frame(self, typ, q, cs, notes):
        """Round 8's; a beam may stand over the picture's upper edge or under the lower one here, and the arcade's list lacks the cells outside."""
        cls = type(self)
        if not hasattr(cls, "_grid9"):
            n = self.t.n
            cls._grid9 = {(ty, f): {(c[0] % n, bool(c[2]), bool(c[3]), c[4], c[5]) for c in C.frame_cells(ty, f, False, 0) if self.drawn(c[0])}
                          for ty in (ST8.LASER, ST8.SPIKE) for f in range(1, 6)}
        here = {(c[0], c[2], c[3], c[4] - q["x"], c[5] - q["y"]) for c in cs if self.drawn(c[0])}
        if not here:
            return 0
        cx, cy, _ = self.run.ticks[self.now]
        out = lambda c: not -16 < q["x"] + c[3] - cx < 256 or not -16 < q["y"] + c[4] - cy < 256                         # noqa: E731
        for f in [q["frame"]] + [f for f in range(1, 6) if f != q["frame"]]:
            full = self._grid9.get((typ, f))
            if full and here <= full and all(out(c) for c in full - here):
                self.rules[(ST8.GRID[typ], "the frame drawn is the trace's", f == q["frame"])] += 1
                return f
        notes.append((ST8.GRID[typ], q["frame"], q["x"], q["y"], cx, cy, sorted((hex(c[0]), c[1], c[2], c[3], c[4]) for c in here)))
        return 0

    # --- the big robot
    def robot(self, q, cs, notes):
        cls = type(self)
        if not hasattr(cls, "_robots"):                             # (round 8's tables, with this robot's frames under $2C's type)
            n, ed = self.t.n, C.C8.ED
            cls._robots = {(ed, face, f): {(c[0] % n, bool(c[2]), bool(c[3]), c[4], c[5]) for c in C.frame_cells(C.BIG, f, face, 1)
                                           if self.drawn(c[0]) and c[0] not in POD} for face in (0, 1) for f in range(1, 9)}
            cls._guns = {(face, g, bob): {(c[0] % n, bool(c[2]), bool(c[3]), c[4], c[5]) for c in S8.gun_cells(g, bob, face) if self.drawn(c[0])}
                         for face in (0, 1) for g in range(3) for bob in (0, 3, 6)}
        cs = [c for c in cs if c[0] not in POD]                     # (the pod's cells hold no news: they go with the body)
        q = dict(q, type=C.C8.ED)
        return super().robot(q, cs, notes)

    def obj(self, add, q, gun, cs, ow, green, notes, cx):
        typ, f, face, x, y = q["type"], q["frame"], q["face"], q["x"], q["y"]
        if typ == C.BIG:
            return
        if typ == C.MISSILE:
            self.missile(add, q, cs, ow, notes)
        elif typ == 0x01 and gun == S7.TANK and any(c[1] == 8 for c in cs):
            add(self.n7("TANK8", 2 * (f - 1) + (1 if face else 0)), x, y, green, ow)
        elif typ in (C.KID, C.PRES):
            name = "KID" if typ == C.KID else "PRES"
            n = self.man(typ, f, face, x, y, cs, cx)
            if n is None:
                notes.append((ow, name, f, face, sorted((hex(c[0]), c[2], c[4] - x, c[5] - y) for c in cs)[:4]))
            else:
                add(self.n7(name, 6 * (n[0] - 1) + n[1]), n[2], n[3], green, ow)
        else:
            super().obj(add, q, gun, cs, ow, green, notes, cx)

    def man(self, typ, f, face, x, y, cs, cx):
        """(frame, facing, x, y) by the cells drawn: the trace's, else any other of his."""
        cls = type(self)
        if not hasattr(cls, "_men"):
            n = self.t.n
            cls._men = {(ty, fr, fc): {(c[0] % n, bool(c[2]), bool(c[3]), c[4], c[5]) for c in C.frame_cells(ty, fr, fc, p) if self.drawn(c[0])}
                        for ty, p, nf in ((C.KID, 2, 7), (C.PRES, 5, 9)) for fr in range(1, nf + 1) for fc in (0, 1)}
        for dx in (0, 1, -1, 2, -2):
            here = {(c[0], c[2], c[3], c[4] - x - dx, c[5] - y) for c in cs if self.drawn(c[0])}
            for k in [(typ, f, face)] + [k for k in cls._men if k[0] == typ]:
                full = cls._men.get(k)
                if full and here <= full and all(not -16 < x + dx + c[3] - cx < 256 for c in full - here):
                    self.rules[("KID" if typ == C.KID else "PRES", "his place - the trace's", dx, "frame", k[1] == f, "facing", k[2] == face)] += 1
                    return k[1], k[2], x + dx, y
        return None

    def missile(self, add, q, cs, ow, notes):
        """The missile by its cell; its launch flash (the lob's cells) by theirs: at the launch's place."""
        f, x, y = q["frame"], q["x"], q["y"]
        flash = [c for c in cs if c[0] in range(0x9A8, 0x9B6)]
        body = [c for c in cs if c not in flash]
        for c in body:
            cls = type(self)
            if not hasattr(cls, "_mis"):
                cls._mis = {}
                for fr in range(1, 33):
                    a = C.frame_cells(C.MISSILE, fr, False, 4)[0]
                    cls._mis.setdefault((a[0] % self.t.n, bool(a[2]), bool(a[3])), []).append((fr, a[4], a[5]))
            got = cls._mis.get((c[0], c[2], c[3]))
            if got is None:
                notes.append((ow, "missile", f, hex(c[0]), c[1], c[2], c[3], c[4] - x, c[5] - y))
                continue
            fr = next((g for g in got if g[0] == f), got[0])
            add(self.n7("MISSILE", fr[0] - 1), c[4] - fr[1], c[5] - fr[2], c[1] == 15, ow)
            self.rules[("missile", "frame", fr[0] == f, "place", c[4] - fr[1] - x, c[5] - fr[2] - y)] += 1
        if flash:
            t0, no = self.now, int(ow[1:])                         # it stays where the missile started, 6 px under its place in its first tick
            while self.now - t0 < 9 and (self.run.trace.get(t0 - 1, {"objs": {}})["objs"].get(no) or {}).get("type") == C.MISSILE:
                t0 -= 1
            q0 = self.run.trace[t0]["objs"][no]
            n = self.pic("LOBF", flash, None, (q0["x"], q0["y"] + 6))
            if n is None:
                notes.append((ow, "missile's flash", sorted((hex(c[0]), c[2], c[4] - x, c[5] - y) for c in flash)))
            else:
                add(self.n7("LOBF", n[0]), n[1], n[2], False, ow)
                self.rules[("missile's flash", "picture, its tick", n[0], self.now - t0, "from the missile's first place", n[1] - q0["x"], n[2] - q0["y"])] += 1

    def state(self, t, strict=False):
        st = super().state(t, strict)
        lock, last = self.lock()
        st["place"] = self.place(t)
        cx, cy = st["cam"]
        if st["place"] == "fight":
            st["arcade_cam"] = [cx, cy]
            st["cam"] = [C.LOCK_CX, cy]
        st["men"] = st["place"] == "end" or st["place"] == "row" and cx >= C.MEN_CX or lock <= t < lock + C.MEN_GONE       # (the engine's: until nobody of them is left)
        st["box"] = t >= self.talk()
        if st["box"] and "text" in st:
            st["talk"] = [q for q in st["text"] if q[0] in TALK_ROWS and q[2] & 0xFFF]
        self.cages(st, t)
        return st

    def cages(self, st, t):
        """In the shaft the lifts' cages go out of the sprites into layer A, and whoever touches one stands behind or before the layer as the arcade draws him: before the cages, or
        after them (their cells are a list of their own, and the arcade's order puts the back first). st["both"]: a type that would need both sides, a beam's and a cage's."""
        st["sprites"] = None
        if st["place"] != "shaft" or "lift" not in st["owners"]:
            return
        st["sprites"] = {k: list(st[k]) for k in ("objs", "owners", "behind", "grid")}
        whole, objs = self.groups(t), self.run.trace[t]["objs"]
        typ = {ow: (objs.get(int(ow[1:])) or {}).get("type") for ow, _ in whole if ow and ow[0] == "o"}
        lift = [(i, ST5.box([c])) for i, (ow, cs) in enumerate(whole) if ow == "l" for c in cs]
        beam = [(i, ST5.box([c])) for i, (ow, cs) in enumerate(whole) if typ.get(ow) in ST8.GRID for c in cs if self.drawn(c[0])]
        side = {}
        for i, (ow, cs) in enumerate(whole):
            if ow == "l" or typ.get(ow) in ST8.GRID:
                continue
            bs = [ST5.box([c]) for c in cs if self.drawn(c[0])]
            for k, at in (("cage", lift), ("beam", beam)):
                side.setdefault(ow, {}).setdefault(k, set()).update(j > i for j, a in at if any(ST5.touch(b, a) for b in bs))
        keep = [k for k, ow in enumerate(st["owners"]) if ow != "lift"]
        for k in keep:
            ow = st["owners"][k]
            here = side.get(ow, {"cage": set(), "beam": set()})
            if here["cage"]:
                self.rules[("the cages", typ.get(ow) if typ.get(ow) is not None else ow[0], "behind them", *sorted(here["cage"]))] += 1
                if len(here["cage"] | here["beam"]) > 1:
                    st["both"].append(str(typ.get(ow) if typ.get(ow) is not None else ow[0]) + " at a cage and a beam")
                st["behind"][k] = True in here["cage"]
        st["grid"] = st["grid"] + [["cage", x, y, 1] for (n, x, y, f), o in zip(st["objs"], st["owners"]) if o == "lift"]
        for f in ("objs", "owners", "behind"):
            st[f] = [st[f][k] for k in keep]

    def talk(self):
        """The first tick with the talk's box on the picture (step ot1's rule: the front layer has it from then to the round's end)."""
        if not hasattr(self, "_talk"):
            self._talk = next((t for t, tr in sorted(self.run.trace.items()) if tr["t02"] == 6), 1 << 30)
        return self._talk


def prepare(book):
    Moments.book = book
    ST8.C.BOSSES = (C.BIG,)
    ST8.C.OLIVE, ST8.C.ED = -1, C.C8.ED


class _Book(ST7._Book):
    """The numbers and the pieces of build/v9k/r9 (v9pic9.Data) in the place of ot3_sprites' book. A table of round 8's that this round never asks for (LOB, FB)
    has its number there: the readers' tables name them; a piece of theirs has no cell in this round's store, and the drawing says so."""

    def __init__(self, d):
        self.d = d
        self.at_of = {k[3:]: v for k, v in C.equates(C.G8 / "v9k8.inc").items() if k.startswith("N8_")}
        self.at_of.update({k[3:]: v for k, v in d.o.items() if k.startswith("N9_")})


def from_data(d):
    """The reader for the generator's files alone."""
    prepare(_Book(d))


def survey(names, every=1):
    notes, ex, n = collections.Counter(), {}, 0
    rules, depth, both, used = collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter()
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
                used.update(o[0] for o in s["objs"])
                for q in s["notes"]:
                    k = (str(q[0])[0], str(q[1:4])[:60])
                    notes[k] += 1
                    ex.setdefault(k, (name, t, q))
        rules.update(m.rules)
    return n, notes, ex, rules, depth, both, used


class _Names:
    """The numbers alone: round 8's (v9k8.inc), the ones given, round 7's under theirs (for the survey before the tables are made)."""

    def __init__(self, more):
        self.at_of = {k[3:]: v for k, v in C.equates(C.G7 / "v9k7.inc").items() if k.startswith("N7_")}
        self.at_of.update({k[3:]: v for k, v in C.equates(C.G8 / "v9k8.inc").items() if k.startswith("N8_")})
        self.at_of.update(more)


if __name__ == "__main__":
    import ot3_sprites as S
    b = S.build()
    prepare(_Names(b.at_of))
    n, notes, ex, rules, depth, both, used = survey(C.runs(sys.argv[1:] or None))
    print(n, "moments; numbers used", len(used))
    for k, v in notes.most_common(40):
        print(v, k, str(ex[k])[:420])
    for k, v in sorted(depth.items(), key=str):
        print("  depth", k if not isinstance(k[0], int) else (f"{k[0]:02X}",) + k[1:], v, ex[k])
    print("  both sides at once:", dict(both))
    for k, v in sorted(rules.items(), key=str):
        print("  rule", k, v)
