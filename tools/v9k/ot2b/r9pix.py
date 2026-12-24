#!/usr/bin/env python3
"""r9pix.py PREFIX RUN... (ot2b, 2026-12-23): round 9's own pictures against ot3's model, dot by dot (tools/v9k/oc2b/r8pix.py for the code's map 7).

    r9pix.py PREFIX RUN... [--from A] [--to B] [--step N] [--noise N] [--opl 0|1] [--gate] [--die] [--bad OUT.png] [--show N] [--arcade] [--after S] [--drift D] [--from8]
        RUN: a MAME run of step ot1's (n9n ...: $OT_RUNS, or ~/msxports-work/v9k/ot1_runs/mame), played in the small machine by its own keys
        (tools/v9k/ot4/r9cmp.py play), or a course of tools/v9k/ot2/r9pilot.py (clear, quiet, idle, lifts, back, die_*, on a cheat build f5_*) or of r9walk.py; the options as r8pix.py's;
        --from8: into the round by round 8's end instead of by the key; --slow N: a processor slower by N per cent (tools/v9k/sim/machine.py), so that pictures are left out

For every picture the ROM builds: the list that the rules' bytes ask for, by ot3's numbers (build/archive/ot3/format.md), front to back, written here anew, not
taken from what the engine drew: its pieces against the sprite table, each entry's place, cell, bank and side of layer A, in order, none missing, none too many;
which of the four parts the picture is (the shaft, the row, the fight, the run after it) by the rules' own words, both layers' scrolls, layer A's bank and bank 3's
colours by it, in the very blank that shows it; and every dot of the V9990's frames that show it (drawn line by line, with the palette's bands as they were
written) against the picture of tools/v9k/ot3/v9pic9.py. That model has layer A's front and layer B's city whole from the first picture that has them: so a
name that comes late, or one that is wiped too early, or a change of hands that comes half, is a dot that differs.
As a module: Check(prefix).play(run, ...) or .course(mode, ...) -> self; .res = [(picture, tick, camera, dots that differ, ...)]."""
import argparse
import collections
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNS = Path(os.environ.get("OT_RUNS", Path.home() / "msxports-work/v9k/ot1_runs/mame"))
os.environ.setdefault("OT_RUNS", str(RUNS))
os.environ["JY_RUNS"] = str(RUNS)                               # (jycom's place of the recordings, read when it is imported)
sys.path[:0] = [str(HERE), str(HERE.parent / "ot2"), str(HERE.parent / "ot3"), str(HERE.parent / "ot4"), str(HERE.parent / "ot1"), str(HERE.parent / "ot5"), str(HERE.parent / "oc2b")]
import r8pix  # noqa: E402
import v9pic9  # noqa: E402
from bosspix import Boss  # noqa: E402
from machine import clear, enter  # noqa: E402

r7pix, j4chk = r8pix.r7pix, r8pix.j4chk
GF = {r: k for k, r in enumerate((3, 4, 5, 10, 11, 12, 16, None, None, 35, 36, 37))}    # msx/v9k/v9pic9.asm n9_grp: the place of a beam's or the spike's record in m8_gf
OWNERS = ("walk", "men", "robot", "hit")                        # bank 3's, by msx/v9k/v9pic9.asm m9_ow
PARTS = ("shaft", "row", "fight", "end")
TANK = r7pix.TANK                                               # the gun kind of the flamethrower's man


class Data(r8pix.Data, v9pic9.Data):
    """ot3's model with what r8pix.Data adds to round 8's: the state's lives, TIME's red pen, the order of the sprites behind layer A, a list longer than the table"""

    def power(self, state):
        """POWER and its bar stay sprites on every floor (the lifts' cages are to have layer A: build/archive/ot2b/progress.txt)"""
        return False

    def sprites(self, state):
        """(no solid is on the window in the fight, and none has a number there)"""
        o = self.o
        if self.fight(state):
            keep = [not (not isinstance(q[0], str) and o["N9_SOL"] <= q[0] < o["N9_SOL"] + 16) for q in state["objs"]]
            state = dict(state, objs=[q for q, k in zip(state["objs"], keep) if k], behind=[q for q, k in zip(state["behind"], keep) if k])
        return super().sprites(state)


class Round(r8pix.Check):
    """the shaft, the top row, the fight's place and the run after it; who is step ot5's: Check"""
    ROUND, MAP, CAGES = 9, 7, 7
    KINDS = ("SPARK", "SOL", "MARK", "W2", "W3", "ROBO3", "ROBOT", "RFIRE", "BOMB", "TURRET", "SHELL", "LOBF", "LOB", "BLAST", "BAR", "CAGE", "EDFL", "TURTOP", "ROBTOP", "MISSILE", "KID", "PRES", "TANK1", "TANK8",
             "FLAME")

    def __init__(self, prefix):
        super().__init__(prefix)
        self.d = Data()
        self.o, self.e = self.d.o, self.d.e
        self.o["N7_COVER"], self.o["N7_CAR"] = 0xF000, 0xF100
        rom = Path(f"{self.prefix}.rom").parent
        rom = rom if (rom / "ff_tab.inc").exists() else HERE.parents[2] / "build/rom"
        h, at = Path(f"{self.prefix}.rom").read_bytes()[self.L["V9H9_BANK"] * 8192:], self.e["V9_ETYPE"]
        self.ety = {t: (h[at + 4 * t] | h[at + 4 * t + 1] << 8, h[at + 4 * t + 2], h[at + 4 * t + 3]) for t in range(64)}
        self.fixed_at = r8pix.fixed_records(rom, 7)
        self.S, self.R, self.N9 = self.build.far(54), self.build.far(55), self.build.far(57)      # (page 0's places; the rules'; the layers')
        self.pens = {0: self.N9["M9_PENR"], 1: self.N9["M8_PENW"], 3: self.N9["M8_PENF"]}
        self.stand = self.stand_ins()

    def stand_ins(self):
        """the numbers of the men's tables that hold another picture, since the one meant never comes (tools/v9k/ot3/ot3_sprites.py build): one that comes all the same is a fault"""
        a, b, t8, t1 = (self.o["N9_" + k] for k in ("T01", "T02", "TANK8", "TANK1"))
        out = {b + 6 * (4 * s + f) + i for s in range(4) for f in (0, 1) for i in range(6)} | {t8 + 8, t8 + 9, t8 + 16, t8 + 17, t1 + 8, t1 + 9}
        for f in range(1, 17):
            for k in range(3):
                olive, blue = f in (9, 10, 11, 12) or f != 5 and k == 1, f not in (5, 9) and (k or f in (10, 11, 12))
                out |= {a + 6 * (16 * s + f - 1) + 2 * k + e for s, there in ((0, olive), (1, blue)) if not there for e in (0, 1)}
        return out

    @staticmethod
    def courses():
        from r9pilot import Course9
        return Course9

    @staticmethod
    def player():
        import ot3_state as ST
        import r9cmp
        return r9cmp.r8cmp, ST                                  # (round 8's player with round 9's map, types and ways to die: tools/v9k/ot4/r9cmp.py)

    def course(self, mode, *a, pilot=None, **k):
        if mode.startswith(("loose", "row", "drop")) and not pilot:
            import r9walk
            pilot = r9walk.PILOT(mode)
        return super().course(mode, *a, pilot=pilot, **k)

    def begin(self, *a):
        super().begin(*a)
        self.lock, self.was = None, None

    way8, slow = False, 0

    def arrive(self, m):
        """by the round's key, or (--from8) by round 8's end after a second and a half of it (F5 on a cheat build): as far as the set-up of round 9's names"""
        if self.slow:
            m.L.m_set(m.m, 12, self.slow)
        if not self.way8:
            return super().arrive(m)
        enter(m, 8)
        m.stop_at("tk_go", fn=lambda q: q.peek("st_map") == 6 and q.peek("cr_tk") > 40)
        m.run(60.0)
        m.go_on("tk_go")
        if m.b.g.get("CHEAT"):
            m.key(7, 1, True)
            m.run(0.15)
            m.key(7, 1, False)
        else:
            clear(m)
        at = self.N9["n9_names"], m.b.g["FAR57_BANK"]
        m.stop_at(*at)
        assert m.run(90.0) is not None, "round 9 does not come"
        m.go_on(at[0])

    def watch(self, p):
        """(every picture that is built, also one that is not looked at) the tick of the fight's first picture"""
        super().watch(p)
        ask = p.b(self.R["m9_ask"])
        self.lock = None if ask < 2 else p.tick if self.lock is None else self.lock
        p.lock = self.lock

    def look(self, p, frames):
        if p.b(self.L["flow"]) == self.L["FL_CLEAR"]:           # (the round's last picture: what the same memory shows after it is the ending's fade, whose every frame tools/v9k/ote/oterun.py --from9 judges)
            n = next((i for i, f in enumerate(frames) if (f != frames[0]).any()), len(frames))
            self.seen["frames of the ending's fade"] += len(frames) - n
            frames = frames[:n]
        super().look(p, frames)

    # --- the list
    def cages(self):
        """the lifts whose cages are sprites: in the shaft none (layer A's), on the top row the seventh"""
        return [] if self.pt == 0 else [6]

    def bombs(self):
        return reversed(super().bombs())

    def crowd(self, p):
        """the later slot in front, as the arcade's; nobody who waits behind his door"""
        E = self.en
        return [a for a in super().crowd(p)[::-1] if not (p.b(a + E["type"]) == 1 and p.b(a + E["act"]) == 0xFF)]

    def objects(self, p):
        """round 8's list; the grenades stand behind layer A with the enemies"""
        self.pt = p.e(self.S["m9_pt"])[0]                                    # (the part of the round that the picture shows)
        out = super().objects(p)
        a, b = self.groups[1]
        self.beh[a:b] = [True] * (b - a)
        for q in out:
            if not isinstance(q[0], str) and q[0] in self.stand:
                self.bad("a picture in another's place", p, f"{q}")
        return out

    def man(self, p, a, out):
        """the thug $01 with a tank on his back (gun kind 5) has pictures of his own, in his olive or in palette 8's suit: frames 1 to 12, the last four without the tank"""
        E = self.en
        if p.b(a + E["type"]) == 1 and p.b(a + E["f1e"]) == TANK:
            g, suit = int(p.b(a + E["flash"]) != 0), "TANK8" if self.suit(p, a) else "TANK1"
            self.seen[f"{suit}{' green' if g else ''}"] += 1
            out.append([self.o["N9_" + suit] + 2 * (p.b(a + E["frame"]) - 1) + (p.b(a + E["face"]) & 1), p.w(a + E["x"]), p.w(a + E["y"]), g])
            return None
        return super().man(p, a, out)

    def suit(self, p, a):
        return p.b(a + self.en["pal"]) == 8

    def big_fire(self, p, i, t, d, x, y, sp, tk, put):
        """a thug's flame (6); ED-209's lob (7)"""
        if t == 6:
            r7pix.Check.fire(self, p, i, self.L["eb_tab"] + 16 * i, t, d, x, y, sp, tk, put)
        elif t == 7:
            self.lob(p, i, d, x, y, sp, tk, put)

    def lob(self, p, i, d, x, y, sp, tk, put):
        self.seen["a lob that nobody draws"] += 1

    def grid(self, p):
        """layer A's beams and the spike by the fixed fighters' bytes: those that touch the window; the lifts' cages by their own"""
        out, S = [], self.S
        there, left = p.e(S["m8_gf"], 12), p.e(S["m8_left"])[0]
        for r, (t, x, y) in enumerate(self.fixed_at):
            if t not in r8pix.GRID:
                continue
            f, top = self.fixed(p, r), y - p.w(self.L["cam_y"]) - 36 - (111 if t == 0x18 else 79)
            f = f if 1 <= f <= 5 else 0
            if top >= 212 or top + 16 * (7 if t == 0x18 else 5) <= 0:
                continue
            if (g := there[GF[r]]) != f:                        # (a blank has time for so many; what waits comes with the next picture)
                self.seen[r8pix.GRID[t] + " that waits for the next blank"] += 1
                if left >= (S["M8_LBEAM"] if t == 0x18 else S["M8_LSPIK"]) or self.waits.get(r) == p.tick - 1:
                    self.bad("the grid", p, f"record {r}: {g} for {f}, {left} lines left")
                self.waits[r], f = p.tick, g
            if f:
                self.seen[r8pix.GRID[t]] += 1
                out.append([r8pix.GRID[t], x, y, f])
        for i in range(self.CAGES):
            a = self.L["LF_RAM"] + self.L["LF_LEN"] * i
            if p.b(a) & 0x80:
                out.append(["cage", p.w(a + 2), p.w(a + 4), 1])
                self.seen["cage"] += -88 < (p.w(a + 4) & ~7) - 80 - p.w(self.L["cam_y"]) - 36 < 212
        return out

    def in_view(self, q, cam):
        if q[0] == "cage":                                      # (a lift's: 11 rows of 5 names)
            return -88 < (q[2] & ~7) - 80 - cam[1] - 36 < 212
        return super().in_view(q, cam)

    # --- the layers
    def layers(self, p, cam, st):
        (ax, ay), (bx, by) = self.d.scrolls(st)
        bank = {"shaft": 1, "row": 0, "fight": 3, "end": 0}[st["place"]]
        want = {"layer A's bank": bank, "layer A's y": ay & 511, "layer B's y": by & 511, "layer A's x": ax & 511, "layer B's x": bx & 511,
                "bank 3": bytes(int(v) for v in self.d.w("n9_b3" + self.d.owner3(st)))}
        self.same(p, cam, want, self.pens[3] if bank == 3 else 0)

    def part(self, p, cam):
        """which part the picture is by the rules' bytes (msx/v9k/v9part9.asm's word, ED-209's end), the city by the camera; what the layers hold unseen must be whole by then"""
        S, R, o = self.S, self.R, self.o
        self.closing = p.b(self.L["flow"]) != 0                              # (the round's last picture: then black, or the ending's)
        ask, before = p.b(R["m9_ask"]), lambda k: p.s[S[k]]                                                  # (as this picture's drawing began)
        if ask < 2:
            place = "shaft" if cam[1] >= 265 else "row"
        else:
            place = "end" if ask == 3 or p.b(R["e5_on"]) >= 2 and p.b(R["e5_die"]) == 0xFF else "fight"
            if place == "end" and before("m9_fe") != 15:
                self.bad("the run's names", p, f"{before('m9_fe')} of 15 when the fight's picture goes")
                place = "fight"
        if (got := PARTS[p.e(S["m9_pt"])[0]]) != place:
            self.bad("the picture's part", p, f"{got} for {place}, camera {cam}")
        if self.was and self.was[0] == p.n - 1 and p.b(R["m9_shown"]) != self.was[1]:   # (what the rules are told: the part of the picture that is on the screen; the picture before this one, if it was looked at)
            self.bad("m9_shown", p, f"{p.b(R['m9_shown'])}, the last picture's part is {self.was[1]}")
        self.was = p.n, PARTS.index(got)
        fr = p.e(S["m9_fr"])[0]
        st = {"cam": list(cam), "place": place, "grid": [], "robots": [], "city": place == "end" or cam[0] >= o["N9_CITYCX"]}
        if st["city"] and place == "row" and before("m9_fr") != 14:
            self.bad("the front's names", p, f"{before('m9_fr')} of 14 at camera {cam}")
            st["city"] = False
        if place == "row" and not st["city"]:
            st["hands"] = 2 * fr
        since = p.tick - p.lock if ask >= 2 else 0
        st["men"] = place == "end" or place == "row" and cam[0] >= o["N9_SCNCX"] or place == "fight" and since < self.N9["M9_MEN"]
        if place == "shaft":
            st["grid"] = self.grid(p)
        elif place == "fight":
            st["robots"] = self.big(p)
        self.arn[place + (", the city" if st["city"] else "") + ", bank 3 " + self.d.owner3(st)] += 1
        self.layers(p, cam, st)
        st["fight"] = place in ("fight", "end")
        return st, place == "shaft"

    def big(self, p):
        return []                                               # (ED-209: Boss)

    def births(self, p):
        r7pix.Check.births(self, p)

    def fire(self, p, i, a, t, d, x, y, sp, tk, put):
        r7pix.Check.fire(self, p, i, a, t, d, x, y, sp, tk, put)

    def poke(self, m, n):
        if self.drift and n >= self.a:
            m.L.m_shift(m.m, 0, int(self.drift * 2736))
        return r7pix.Check.poke(self, m, n)

    def places(self, p, objs, cam, fight):
        """round 8's rules for a turret and a dome robot under the HUD's lines; the solids of the shaft have no number in the fight (the model leaves them out)"""
        return super().places(p, objs, cam, False)


class Check(Boss, Round):
    """the whole round: with ED-209, his lob and missiles, the kidnapper and the president, the talk (tools/v9k/ot5/bosspix.py)"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prefix")
    ap.add_argument("runs", nargs="+", help="or a course of tools/v9k/ot2/r9pilot.py, or looseN, rowN, dropN (r9walk.py)")
    ap.add_argument("--after", type=float, default=0.0)
    ap.add_argument("--idle", type=int, default=20)
    ap.add_argument("--from", dest="a", type=int, default=1)
    ap.add_argument("--to", dest="b", type=int)
    ap.add_argument("--step", type=int, default=1)
    ap.add_argument("--noise", type=int, default=0)
    ap.add_argument("--opl", type=int, default=0)
    ap.add_argument("--drift", type=float, default=0.0)
    ap.add_argument("--slow", type=int, default=0)
    ap.add_argument("--show", type=int, default=6)
    ap.add_argument("--bad", type=Path)
    for k in ("gate", "die", "arcade", "from8"):
        ap.add_argument("--" + k, action="store_true")
    z = ap.parse_args()
    fail = 0
    for run in z.runs:
        c = Check(z.prefix)
        c.drift, c.way8, c.slow = z.drift, z.from8, z.slow
        if not run.startswith("n9"):
            c.course(run, z.a, z.b or 10 ** 6, z.step, z.noise, z.opl, 8 if z.bad else 0, z.after, idle=z.idle)
        else:
            c.play(run, z.a, z.b, z.step, z.gate, z.noise, z.opl, z.die, 8 if z.bad else 0, z.arcade)
        fail += report(c, run, z.show)
        if z.bad and c.sheet:
            r7pix.sheet(c.sheet, z.bad.with_name(f"{z.bad.stem}_{run}{z.bad.suffix}"))
    return 1 if fail else 0


def report(c, run, show=6):
    r = c.res
    bad = [q for q in r if q[3]]
    print(f"{run}: ticks {c.a}-{c.lg.n}: {len(r)} pictures ({sum(q[5] for q in r)} frames), camera y {min((q[2][1] for q in r), default=0)}-{max((q[2][1] for q in r), default=0)}, x to {max((q[2][0] for q in r), default=0)}: "
          f"{len(r) - len(bad)} equal to the model in every dot, {len(bad)} not; lines over 16 in {sum(q[7] > 16 for q in r)}, the most {max((q[7] for q in r), default=0)}"
          + (f"; ended: {c.lg.end[-300:]}" if c.lg.end else "") + (f"; notes: {c.lg.notes[:200]}" if c.lg.notes else ""))
    for q in bad[:show]:
        print(f"    tick {q[1]} camera {q[2]}: {q[3]} dots in {q[8]}")
    if c.nwin:
        print(f"  {len(c.nwin)} frames of windows, each dot the picture's or black: ticks {sorted(set(c.nwin))}"[:300])
    for k, v in c.err.items():
        print(f"  WRONG {k}: {v}; first", *[f"\n      {t}: {w}" for t, w in c.first[k][:show]])
    if c.arc:
        print(f"  equal to the model's picture of MAME's own tick: {c.arc['equal']} of {c.arc['ticks']}")
        print("  in both lists:", dict(sorted(c.both.items())))
        for k, v in sorted(c.alone.items()):
            print(f"    {k[0]}: {k[1]} {v}; first", *c.alonex[k][:show // 2])
        for k, v in sorted(c.arc.items()):
            if k.startswith("the grid"):
                print(f"    {k} {v}", *(c.alonex[k][:show] if k in c.alonex else ()))
        print("  the first that stands in another order:", {f"{k[0]} before {k[1]} in MAME" if k != "lists" else k: v for k, v in c.orders.most_common(8)})
    print("  parts:", dict(c.arn))
    if c.tint:
        print("  the play in a colour of the HUD's, in pictures:", dict(sorted(c.tint.items())), "; the most dots:", sorted(c.tints, key=lambda q: -q[3])[:3])
    if getattr(c, "rob", None):
        print("  ED-209 beside MAME's:", dict(c.rob), {k: v[:show] for k, v in c.robx.items()})
    if c.lost:
        print("  past a line's 16th sprite, in pictures:", dict(sorted(c.lost.items())))
    print("  seen:", dict(sorted(c.seen.items())))
    sys.stdout.flush()
    return bool(bad or c.err)


if __name__ == "__main__":
    sys.exit(main())
