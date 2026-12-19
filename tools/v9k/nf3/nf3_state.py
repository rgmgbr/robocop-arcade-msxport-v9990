#!/usr/bin/env python3
"""nf3_state.py: a moment of nf1's captures of round 5 as the engine's state for v9pic5.py (round 4's jy3_state.py for map 3).

    Moments(run).state(tick) -> {"cam", "objs": [[number, x, y, flags]], "behind": [...], "cab", "text", "owners", "notes", "depth"}

objs: front first, as round 4's state has them; flags bit 0: the hit flash. behind: for each, whether it is a sprite behind layer A (bit 5
of its attributes): what the arcade draws before the flight or the cab that it touches; what touches neither goes by its list (all that
the arcade draws before list 4 is behind a flight, before list 2 behind the cab). cab: [x, y, flash] while the crane's cab is drawn.
depth: the pairs that touch, for the engine's rule: (the object's type, "flight" or "cab", before or after)."""
import collections
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nf3com as C  # noqa: E402
import jy3_state as ST4  # noqa: E402

J = C.J
CLAMP, BAR, BALL, LINK = 2934, 2938, 2943, 2944                    # (nf3_sprites.py's numbers)
LINK_CELL = 0x424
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

    def state(self, t, strict=False):
        st = super().state(t, strict)
        tr = self.run.trace[t]
        gs = self.groups(t)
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
        st["both"] = sorted(str(typ.get(ow)) for ow, s in side.items() if s == "both")
        return st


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
