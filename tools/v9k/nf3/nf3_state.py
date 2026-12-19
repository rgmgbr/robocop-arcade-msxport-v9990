#!/usr/bin/env python3
"""nf3_state.py: a moment of nf1's captures of round 5 as the engine's state for v9pic5.py (round 4's jy3_state.py for map 3).

    Moments(run).state(tick) -> {"cam", "objs": [[number, x, y, flags]], "behind": [...], "cab", "text", "owners", "notes", "depth"}

objs: front first, as round 4's state has them; flags bit 0: the hit flash. behind: for each, whether it is a sprite behind layer A (bit 5
of its attributes): what the arcade draws before the flight or the cab that it touches; what touches neither goes by its list (all that
the arcade draws before list 4 is behind a flight, before list 2 behind the cab). cab: [x, y, flash] while the crane's cab is drawn. late:
whether the broken flight is there yet (nf3com.LATE).
depth: the pairs that touch, for the engine's rule: (the object's type, "flight" or "cab", before or after)."""
import collections
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nf3com as C  # noqa: E402
import nf3_sprites as S  # noqa: E402
import jy3_state as ST4  # noqa: E402

J = C.J
CLAMP, BAR, BALL, LINK, W2, FBF2 = 2934, 2938, 2943, 2944, 2945, 2961              # (nf3_sprites.py's numbers)
LINK_CELL = 0x424
MARKER = (0x165, 0x166)                                            # the marker over a solid
LAYER_A = (0x0A, 0x0B, 0x16)                                       # the types that layer A shows


def box(cs):
    return min(c[4] for c in cs), min(c[5] for c in cs), max(c[4] for c in cs) + 16, max(c[5] for c in cs) + 16


def touch(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


class Moments(ST4.Moments):
    """Round 4's reader with round 5's objects: the numbers of nf3_sprites.py, no press, no vehicle."""

    def pressed(self, t, x):
        return False

    def moving(self, t):
        return None

    def cover(self, objs, who, nop):
        return objs, who

    @staticmethod
    def data():
        return _Rec()

    def obj(self, add, q, gun, cs, ow, green, notes, cx):
        typ, f, face, x, y = q["type"], q["frame"], q["face"], q["x"], q["y"]
        if typ in (0x0A, 0x0B, 0x15, 0x16):
            return                                                 # the layers have them
        if typ == 0x13:
            add(CLAMP + 2 * (1 if face else 0) + f - 1, x, y, green, ow)
        elif typ == 0x11:
            add(BAR + f - 1, x, y, green, ow)
        elif typ == 0x14:
            # (the arcade draws the ball, then the links from the pivot on: the last one is the front one)
            if any(c[0] != LINK_CELL for c in cs):
                add(BALL, x, y, green, ow)
            for c in cs:
                if c[0] == LINK_CELL:
                    add(LINK, c[4], c[5], False, ow)
        else:
            super().obj(add, q, gun, cs, ow, green, notes, cx)

    def by_cells(self, add, name, table, cs, at, ow, notes):
        """His shots and the fireball by their cells: weapon 2's too."""
        if not hasattr(self, "_w2"):
            self._w2 = {}
            for d in range(16):
                self._w2.setdefault(frozenset((c[0] % self.t.n,) + c[2:6] for c in S.w2_cells(d)), d)
        n = self._w2.get(frozenset((c[0], c[2], c[3], c[4] - at[0], c[5] - at[1]) for c in cs)) if at else None
        if n is not None:
            add(W2 + n, at[0], at[1], False, ow)
        else:
            super().by_cells(add, name, table, cs, at, ow, notes)

    def bullets(self):
        """(first number, how many) of the records of nf3_sprites.BULLETS."""
        if not hasattr(self, "_bul"):
            m4 = C.Map4()
            self._bul = [((m4.E if eq.startswith("V9_") else m4.O)[eq], n) for name, eq, n in S.KEEP if name in S.BULLETS]
        return self._bul

    def groups(self, t):
        """Round 4's, with the capture's marks put right: a solid that the trace has and no cell carries (it is drawn under the mark of what strikes it in
        that tick, or under another entry's for a while) is the group that stands at its place."""
        gs = super().groups(t)
        there = {ow for ow, _ in gs}
        for n, q in self.solids.get(t, {}).items():
            if f"c{n}" in there:
                continue
            if self.split(gs, f"c{n}", t):
                continue
            for i, (ow, cs) in enumerate(gs):
                own = [c for c in cs if c[0] not in MARKER]
                if not own or ow == "r" or (ow and ow[0] == "c" and int(ow[1:]) in self.solids[t]):
                    continue
                x0, y0, x1, y1 = box(own)
                if x1 - x0 <= 32 and abs((x0 + x1) // 2 - q[2] - 1) <= 1 and abs((y0 + y1) // 2 - q[3] - 1) <= 1:
                    gs[i] = (f"c{n}", cs)
                    break
        return gs

    def split(self, gs, ow, t):
        """Two solids or more under one mark: the one that stood there a tick before takes its cells back."""
        was = [c[0] for o, cs in super().groups(t - 1) if o == ow for c in cs]
        for i, (o, cs) in enumerate(gs):
            codes = [c[0] for c in cs]
            k = next((k for k in range(len(codes) - len(was) + 1) if codes[k:k + len(was)] == was), None) if was and len(was) < len(codes) else None
            if k is not None and o != "r" and box(cs[k:k + len(was)])[2] - box(cs[k:k + len(was)])[0] <= 32:
                gs[i:i + 1] = [g for g in ((o, cs[:k]), (ow, cs[k:k + len(was)]), (o, cs[k + len(was):])) if g[1]]
                return True
        return False

    def solid(self, add, q, cs, ow, notes):
        """In the tick of a hit the arcade still draws what stood there, in its flash; the trace, read after the tick, has the broken one's type."""
        old = self.solids.get(self.now - 1, {}).get(int(ow[1:]))
        if old and old[1] != q[1]:
            before = next((c for o, c in self.groups(self.now - 1) if o == ow), [])
            if sorted(c[0] for c in before if c[0] not in MARKER) == sorted(c[0] for c in cs if c[0] not in MARKER):
                q = (q[0], old[1]) + tuple(q[2:])
        super().solid(add, q, cs, ow, notes)

    def flash2(self, st, gs):
        """The flash at the sniper's rifle: its second picture where the arcade shows that one."""
        if not hasattr(self, "_f2"):
            self._f2 = {c[0] % self.t.n for d in range(9) for c in S.flash2_cells(d)} - {c[0] % self.t.n for c in _flash1()}
        at = self.t.o["M4_FBF"]
        late = {ow for ow, cs in gs if ow and ow[0] == "p" and any(c[0] in self._f2 for c in cs)}
        for o, ow in zip(st["objs"], st["owners"]):
            if ow in late and isinstance(o[0], int) and at <= o[0] < at + 9:
                o[0] += FBF2 - at

    def state(self, t, strict=False):
        self.now = t
        st = super().state(t, strict)
        for q in st["objs"]:                                      # (nf8: these records have the arcade's own place in them, 1 px right and down)
            if isinstance(q[0], int) and any(a <= q[0] < a + n for a, n in self.bullets()):
                q[1], q[2] = q[1] - 1, q[2] - 1
        tr = self.run.trace[t]
        gs = self.groups(t)
        self.flash2(st, gs)
        # the spark of his punch: in front of him when the arcade draws it after him
        sp = range(self.t.spark, self.t.spark + 4)
        his = [i for i, ow in enumerate(st["owners"]) if ow == "r"]
        cs = next((cs for ow, cs in gs if ow == "r"), [])
        if len(his) > 1 and st["objs"][his[-1]][0] in sp and cs[-1][0] == 0x167:
            for q in (st["objs"], st["owners"]):
                q.insert(his[0], q.pop(his[-1]))
        typ = {}
        for ow, _ in gs:
            q = tr["objs"].get(int(ow[1:])) if ow and ow[0] == "o" else None
            typ[ow] = q["type"] if q else None
        fl = [(i, box([c]), ow) for i, (ow, cs) in enumerate(gs) if typ[ow] in LAYER_A for c in cs]
        cab = [i for i, (ow, cs) in enumerate(gs) if typ[ow] == 0x16]
        st["cab"] = None
        for i in cab[:1]:
            q = tr["objs"][int(gs[i][0][1:])]
            st["cab"] = [q["x"], q["y"], int(any(c[1] == 15 for c in gs[i][1]))]
        # each object before or behind layer A: by the parts of the layer that its cells touch
        counts, _ = self.run.own[t]
        side, pairs = {}, []
        for i, (ow, cs) in enumerate(gs):
            if typ[ow] in LAYER_A or typ[ow] == 0x15:
                continue
            bs = [box([c]) for c in cs]
            after = {j < i for j, b, _ in fl if any(touch(b, a) for a in bs)}          # True: drawn after the part it touches: in front
            kinds = {"cab" if typ[o] == 0x16 else "flight" for j, b, o in fl if any(touch(b, a) for a in bs)}
            for k in kinds:
                for a in after:
                    pairs.append((typ[ow] if typ[ow] is not None else ow[0], k, "front" if a else "behind"))
            side[ow] = None if not after else (False if after == {True} else True if after == {False} else "both")
            if side[ow] is None:                                  # it touches nothing of the layer: by its list
                first = min(cab) if cab else min([j for j, _, _ in fl], default=len(gs))
                side[ow] = i < first
        st["behind"] = [bool(side.get(ow, False)) for ow in st["owners"]]
        st["depth"] = pairs
        if not hasattr(self, "late_at"):                          # the first tick with the broken flight in the arcade's list
            there = [u for u, q in self.run.trace.items() if any(o["type"] == 0x0A and (o["x"], o["y"]) == C.LATE[2:] for o in q["objs"].values())]
            self.late_at = min(there, default=1 << 30)
        st["late"] = t >= self.late_at
        st["both"] = sorted(str(typ.get(ow)) for ow, s in side.items() if s == "both")
        return st


def _flash1():
    """The cells of the flash's first pictures (the same list, three classes before)."""
    prog = J.prog()
    r = S.S4.L32(prog, 0x389CE + 12)
    return [c for k in (0, 1, 2, 3) for c in C.MK.mxc06_cells(C.MK.enemy_ents(prog, S.S4.L32(prog, r + 4 * k), False, 4), 0, 0)]


class _Rec:
    """jy3_state's solid() asks for a solid's record to find its place: round 4's head serves (the solids are the same)."""
    m4 = None

    def __init__(self):
        if _Rec.m4 is None:
            _Rec.m4 = C.Map4()

    def number(self, n):
        return _Rec.m4.ent[n]

    def rec(self, r):
        return [(None, b, fl, ox, oy) for px, b, fl, ox, oy in _Rec.m4.rec(r)]


if __name__ == "__main__":
    depth, both, notes, ex = collections.Counter(), collections.Counter(), collections.Counter(), {}
    n = 0
    for name in sys.argv[1:] or C.runs():
        m = Moments(name)
        for t in sorted(m.run.ticks):
            if t in m.run.own and t in m.run.trace:
                s = m.state(t)
                n += 1
                depth.update(s["depth"])
                both.update(s["both"])
                for q in s["notes"]:
                    k = (str(q[0])[0], str(q[1])[:40])
                    notes[k] += 1
                    ex.setdefault(k, (name, t, q))
                for d in s["depth"]:
                    ex.setdefault(d, (name, t))
    print(n, "moments")
    for k, v in sorted(depth.items(), key=str):
        print(" ", k if not isinstance(k[0], int) else (f"{k[0]:02X}",) + k[1:], v, ex[k])
    print("both sides at once:", both)
    for k, v in notes.most_common(20):
        print(v, k, str(ex[k])[:300])
