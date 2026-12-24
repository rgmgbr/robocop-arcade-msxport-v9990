#!/usr/bin/env python3
"""r9boss.py PREFIX RUN... (ot5, 2026-12-24): round 9 with its last fight, the rescue and the talk against ot3's model, dot by dot: tools/v9k/ot2b/r9pix.py
(its options, what it holds and how) and in the places it leaves for them

- ED-209 in layer A: his picture, side, gun and bob by the rules' bytes, bank 3's colours by his hit, the dying;
- his lob with the flash of his mouth, the flash at his gun before a shell's first and third tick, the homing missiles with their launch's flash;
- the kidnapper and the president, their place in the list behind RoboCop and before the crowd;
- the talk: its box, and every letter that talk_type's calls so far have shown (tools/msxtalk.py sim7), until the last one takes them away.

With --arcade also against MAME's own tick: ED-209's picture field by field (the list's objects are r7pix.py lists'), and each twentieth tick the
letters against the arcade's text layer.

    r9boss.py PREFIX RUN... [r9pix.py's options]        RUN: a run of ot1's, or a course: tools/v9k/ot2/r9pilot.py's, tools/v9k/ot5/fightwalk9.py's (fight...)

Everything is written here anew from the rules' bytes, not taken from what the engine drew."""
import collections
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "ot2b"), str(HERE.parent / "oc5"), str(HERE.parents[1])]
import r9pix  # noqa: E402  (first: it sets the recordings' folder)
import msxtalk  # noqa: E402
from r9pilot import rules  # noqa: E402

r7pix = r9pix.r7pix
ROOT = HERE.parents[2]
MAN_Y = 479                                                     # the two men's feet: the top floor (msx/kid27.inc K7_Y)


class Check(r9pix.Check):
    def __init__(self, prefix):
        super().__init__(prefix)
        self.F = {**self.build.g, **rules(self.build)}
        i = msxtalk.inc7(ROOT / "build/conv/talk7.inc")
        self.script = i[2]
        self.eq7 = i[0]
        self.code = None
        seen = [0x20, msxtalk.CURSOR]
        prog = (ROOT / "build/arcade/maincpu.bin").read_bytes()
        for _, _, _, codes, _ in msxtalk.script7(prog):
            seen += [c for k, c in enumerate(codes) if c not in seen and c not in codes[:k]]
        self.glyph7 = seen                                      # (the arcade's code of each glyph of the script)
        self.shells, self.made, self.rob = {}, {}, collections.Counter()
        self.robx = {}

    # --- ED-209
    def robot(self, p):
        """[1, x, y, facing, body 1-8, gun 0-2, bob, flash], or None: nobody has a frame, or he is gone. A dying one's body is frame 1, his gun hangs where it did as he fell"""
        f = self.F
        if p.b(f["e5_on"]) != 2 or p.b(f["e5_die"]) == 0xFF:
            return None
        die, frame = p.b(f["e5_die"]), p.b(f["e5_f"])
        fell = p.b(f["e5_lf"]) if die else frame
        return [1, p.w(f["e5_x"]), p.w(f["e5_y"]), p.b(f["e5_face"]) & 1, 1 if die else frame, p.b(f["e5_gf"]) - 1, self.d.bob[fell], int(p.b(f["e5_fl"]) != 0 and not p.b(self.L["V9_HOLD"]) and not self.own)]

    def big(self, p):
        r = self.robot(p)
        if r:
            self.seen["$25" + " dying" * (p.b(self.F["e5_die"]) != 0) + " green" * r[7]] += 1
        self.mine = [r] if r else []
        return self.mine

    # --- his shots
    @staticmethod
    def moves(b):
        """a shell's 16 bytes: its place and its step a tick, x and y, in 1/256 dots"""
        return [int.from_bytes(b[q:q + 3], "little") for q in (2, 5)], [int.from_bytes(b[q:q + 2], "little", signed=True) for q in (8, 10)]

    def poke(self, m, n):
        """at every tick's start: where each shell (5) and each lob (7) began: its place less the one step it has made in the tick that made it"""
        for i in range(20):
            a = self.L["eb_tab"] + 16 * i
            t = m.peek(a)
            if t in (5, 7) and not m.peek(a + 12):
                f, v = self.moves(m.peek(a, 16).to_bytes(16, "little"))
                old = self.made.get(i)
                if old and old[0] == t and self.goes(old, f, v, t):
                    old[4] += 1
                else:
                    self.made[i] = [t, [c - w for c, w in zip(f, v)], v, f, 1]
                self.made[i][3], self.made[i][2] = f, v
            elif t not in (5, 7):
                self.made.pop(i, None)
        return super().poke(m, n)

    @staticmethod
    def goes(old, f, v, t):
        """whether the shot of this tick is the last tick's, a step further (a lob falls faster by 64 a tick, 7 dots at the most; one that has struck stands still)"""
        _, _, w, g, _ = old
        return v[0] == w[0] and v[1] == (min(w[1] + 64, 0x700) if t == 7 else w[1]) and [c - u for c, u in zip(f, v)] == g

    def births(self, p):
        """(as each picture's drawing starts) the fireballs' as in round 7; the shots as poke has seen them at the last tick's start, and that tick itself"""
        super().births(p)
        p.age, was = {}, self.made
        for i in range(20):
            a = self.L["eb_tab"] + 16 * i
            t = p.b(a)
            if t not in (5, 7):
                continue
            f, v = self.moves(p.m(a, 16))
            old = was.get(i)
            if old and old[0] == t and self.goes(old, f, v, t):
                p.age[i] = old[1], old[4] + 1
            elif old and old[0] == t and f == old[3] and p.b(a + 12):
                p.age[i] = old[1], old[4]                       # (it has struck: it stands where it was, and the flash at the gun with it; one that strikes at once stays in its first tick)
            else:
                p.age[i] = [c - w for c, w in zip(f, v)], 1

    def fire(self, p, i, a, t, d, x, y, sp, tk, put):
        """the flash at his gun stands before a shell in its first tick (picture 0) and in its third (picture 1), where it began"""
        if t == 5 and i in p.age and p.b(self.F["e5_on"]) == 2 and d in (1, 2, 3, 5, 6, 7):
            f0, n = p.age[i]
            if n in (1, 3):
                put("ED-209's flash", self.o["N9_EDFL"] + 2 * (d - 1 if d < 4 else 10 - d) + n // 2, f0[0] >> 8, f0[1] >> 8)
        super().fire(p, i, a, t, d, x, y, sp, tk, put)

    def lob(self, p, i, d, x, y, sp, tk, put):
        o = self.o
        if sp:
            put("lob's spark", o["N9_SPARK"] + (d == 11), x, y)
            return
        f0, n = p.age[i]
        if n <= 8:
            put("lob's flash", o["N9_LOBF"] + (n - 1) // 2 + 4 * (d == 11), f0[0] >> 8, (f0[1] >> 8) + 2)
        put("lob", o["N9_LOB"] + (tk + 1 >> 1 & 1) + 2 * (d == 11), x, y)

    def mine_here(self, p):
        """[(what, number, x, y, flags)], front first: the missiles, each behind its launch's flash, the president, the kidnapper"""
        f, o, out = self.F, self.o, []
        if p.b(self.L["ED_PH"]) and p.b(f["e5_on"]) >= 2:
            for i in reversed(range(f["M26_N"])):              # (the later slot in front)
                a = f["M26"] + f["M26_LEN"] * i
                if not p.b(a):
                    continue
                age = p.b(a + f["M26_AGE"])
                if 1 <= age <= 8:
                    out.append(("missile's flash", o["N9_LOBF"] + 4 + (age - 1) // 2, p.w(a + f["M26_LX"]), p.w(a + f["M26_LY"]), 0))
                out.append(("missile", o["N9_MISSILE"] + p.b(a + f["M26_DIR"]) + 16 * (p.b(self.L["cr_tk"]) & 1), p.w(a + f["M26_X"]), p.w(a + f["M26_Y"]), 0))
        act = p.b(f["k7_act"]) if p.b(f["k7_on"]) == 1 else 0
        if act:
            out.append(("president", o["N9_PRES"] + 6 * (p.b(f["k8_f"]) - 1) + p.b(f["k8_fc"]), p.w(f["k8_x"]), MAN_Y, 0))
            if act < 10:
                out.append(("kidnapper", o["N9_KID"] + 6 * (p.b(f["k7_f"]) - 1) + p.b(f["k7_face"]), p.w(f["k7_x"]), MAN_Y, int(act == 9 and p.b(f["k7_f"]) == 5 and p.b(f["k7_n"]) >= 4)))
        return out

    def objects(self, p):
        out = super().objects(p)
        at, new = self.groups[1][1], self.mine_here(p)
        k = len(new)
        if k:
            out[at:at] = [[n, x, y, fl] for _, n, x, y, fl in new]
            self.beh[at:at] = [False] * k
            self.said = {i + k * (i >= at): w for i, w in self.said.items()}
            for j, (what, *_, fl) in enumerate(new):
                self.said[at + j] = what
                self.seen[what + " green" * fl] += 1
            self.each = [i + k * (i >= at) for i in self.each]
            first = [i for i in self.each if i < at]            # (his gun's flash; the missiles' flashes; the dome robots' fires: none up here)
            self.each = first + [at + j for j, q in enumerate(new) if q[0] == "missile's flash"] + self.each[len(first):]
        return out

    # --- the talk
    def talk(self, p):
        """(whether the box stands, its letters as the arcade's text layer has them: [[row, column, word], ...])"""
        f = self.F
        n = p.b(f["t7_td"])
        if p.b(f["k7_on"]) != 1 or p.b(f["k7_end"]) < 6 or not n:
            return False, []
        cells, over = msxtalk.sim7(self.script, n)
        if over:                                                # (FFFD's hold is over: talk_clear)
            cells = {}
        return True, [[(y + 48) // 8, x // 8, self.glyph7[g]] for (x, y), g in sorted(cells.items()) if g]

    def part(self, p, cam):
        st, may = super().part(p, cam)
        st["box"], st["talk"] = self.box, self.words
        self.seen["the talk's box"] += self.box
        self.seen["the talk's letters"] += len(self.words)
        return st, may

    def layers(self, p, cam, st):
        """as r9pix.py's, but for layer A's y while the box stands"""
        self.box, self.words = self.talk(p)
        if self.own:                                            # (the picture's registers are held with its first frames)
            return None
        if not self.box:
            return super().layers(p, cam, st)
        (ax, ay), (bx, by) = self.d.scrolls(st)
        assert st["place"] == "end" and ay == 292, (st["place"], ay)
        self.same(p, cam, {"layer A's bank": 0, "layer A's y": ay - 256, "layer B's y": by & 511, "layer A's x": ax & 511, "layer B's x": bx & 511,
                           "bank 3": bytes(int(v) for v in self.d.w("n9_b3" + self.d.owner3(st)))}, 0)

    # --- against MAME's own tick
    def look(self, p, frames):
        self.now = p.b(self.L["cr_tk"]) + 1
        self.own = False
        if p.b(self.L["r_state"]) == 6 and (r := self.robot(p)) and r[7] and (n := next((i for i, f in enumerate(frames) if (f != frames[0]).any()), None)):
            super().look(p, frames[:n])                         # (he dies in the tick of a hit: ED-209 is green until the window moves, and has his own colours in it)
            self.own, frames = True, frames[n:]
        super().look(p, frames)

    def play(self, run, a=1, b=None, step=1, gate=False, noise=0, opl=0, die=False, bad=None, arcade=False, tr=None):
        """a recording by its keys; beside MAME's own ticks (ARCADE) with what tools/v9k/ot5/fight9.py puts right on the way: his energy where the pilot set it, the kidnapper's random word"""
        if not arcade:
            return super().play(run, a, b, step, gate, noise, opl, die, bad, False, tr)
        import fight9
        ST, me, r9cmp = self.player()[1], self, fight9.r9cmp
        ticks = r9cmp.trace(run)
        self.begin(run, a, b or max(ticks) + 9, step, bad)
        if run.startswith("n9d"):
            self.new = r9cmp.death(ticks)[1] or 10 ** 6
        self.alias, self.looks = {}, {}
        self.arcs, self.both, self.alone, self.alonex, self.orders, self.orderx = [], collections.Counter(), collections.Counter(), {}, collections.Counter(), {}

        class Moments(ST.Moments):
            """MAME's tick with the port's clock: which of its two pictures a lob or a missile has goes by one clock in the arcade, wherever that stands when the round begins"""
            at = set(range(4))

            def state(self, t, strict=False):
                s, o, c = super().state(t, strict), me.o, me.now
                for q in s["objs"]:
                    lob, mis = (0 if isinstance(q[0], str) or not o["N9_" + n] <= q[0] < o["N9_" + n] + k else 1 + q[0] - o["N9_" + n] for n, k in (("LOB", 4), ("MISSILE", 32)))
                    if not lob and not mis:
                        continue
                    fits = {a for a in range(4) if (((t + a) >> 1 & 1) == (lob - 1 & 1) if lob else (t + a + 1 & 1) == mis - 1 >> 4)}
                    if not fits & self.at:
                        me.rob["the clock moves"] += 1
                        me.robx.setdefault("the clock moves", []).append((t, q))
                        self.at = fits
                    self.at &= fits
                    q[0] = o["N9_LOB"] + (lob - 1 & 2) + (c >> 1 & 1) if lob else o["N9_MISSILE"] + (mis - 1 & 15) + 16 * (c + 1 & 1)
                return s
        ST.from_data(self.d)
        self.arcm, keep = Moments(run), r9cmp.play
        r9cmp.play = lambda *v, poke=None, **k: keep(*v, poke=lambda m, n: (poke(m, n), self.poke(m, n)), opl=opl, noise=noise, gate=gate, **k)
        try:
            self.lg = fight9.playback(self.prefix, run, b, self.build).lg
        finally:
            r9cmp.play = keep
        self.flush(self.lg.m, True)
        return self

    def lists(self, t, s, objs):
        super().lists(t, s, objs)
        a, b = s["robots"], getattr(self, "mine", []) if s["place"] == "fight" else []
        self.rob["ticks"] += 1
        if [q[1:] for q in a] == [q[1:] for q in b]:
            self.rob["the same"] += len(a)
        else:
            k = "MAME's alone" if not b else "the ROM's alone" if not a else "another"
            self.rob[k] += 1
            self.robx.setdefault(k, []).append((t, a, b))
        if "talk" in s:
            q = sorted((r, c, w & 0xFFF) for r, c, w in s["talk"] if w & 0xFFF != 0x20)
            mine = sorted((r, c, w) for r, c, w in self.words if w != 0x20)
            self.rob["texts"] += 1
            self.rob["texts the same"] += q == mine
            if q != mine:
                self.robx.setdefault("texts", []).append((t, len(q), len(mine), sorted(set(q) ^ set(mine))[:6]))

    own = False

    def begin(self, *a):
        super().begin(*a)
        self.shells, self.made, self.rob, self.robx, self.mine, self.box, self.words = {}, {}, collections.Counter(), {}, [], False, []


def report(c, run, show=6, whole=r9pix.report):
    bad = whole(c, run, show)
    if c.rob:
        print("  ED-209 beside MAME's:", dict(c.rob), {k: v[:show] for k, v in c.robx.items()})
    sys.stdout.flush()
    return bad


if __name__ == "__main__":
    r9pix.Check, r9pix.report = Check, report
    sys.exit(r9pix.main())
