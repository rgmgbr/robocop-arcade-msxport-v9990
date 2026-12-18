#!/usr/bin/env python3
"""Step bn1: the shooting's rules in Python (the 68000's, as msx/far9.asm ports them: bonus_s1 $12EF0, bonus_crosshair
$1381C, bonus_movers $1413C, bonus_spawner $13C3A), to count the sprites a line over many rounds.

Tab(prog): the 68000's tables. Round(tab): the state at the shooting's set-up; step(joy, rnd) one arcade frame (joy: the
stick's bits 0-3 up, down, left, right, 4 attack; rnd: the random byte $FF8008), False at TIME OVER. check(run): the
rules against a MAME run (tools/v9k/bn1/bn1.lua), every slot of every frame.

Sprites(data): the V9990's sprites a line of a state, from the round's own tables (p1model.Data). rounds(): many rounds with
random bytes and several players: the most sprites on a line and in all, the lines every bank's sprites cover.

Usage: rules.py maincpu.bin RUN_DIR[:256] ...           the rules against MAME's runs (256: the camera's, map 2's way in)
       rules.py maincpu.bin --rounds N BONUS_DIR [JOBS]  N random rounds, and the bound for any round
"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import msxbonus as MB  # noqa: E402

W16, S16, L32 = MB.W, MB.S, MB.L


class Tab:
    def __init__(self, prog):
        self.prog = prog
        rec = lambda a, n: [[W16(prog, a + 16 * i + 2 * k) for k in range(8)] for i in range(n)]
        self.cnt0 = [W16(prog, 0x13CC4 + 2 * i) for i in range(11)]
        self.pat0 = [W16(prog, 0x13CD8 + 2 * i) for i in range(32)]
        self.rec0 = rec(0x13DF0, 8)
        self.cnt1 = [W16(prog, 0x13EAC + 2 * i) for i in range(13)]
        self.rec1 = rec(0x13F18, 6)
        self.msk1 = [W16(prog, 0x13FFA + 2 * i) for i in range(3)]
        self.rec2 = rec(0x1410C, 3)
        self.tim2 = [[W16(prog, L32(prog, 0x140AA + 4 * i) + 2 * k) for k in range(3)] for i in range(4)]
        self.dxy, self.dur, self.lists = [], [], []
        for dxy, dur, fr in ((0x14270, 0x14280, 0x1428A), (0x14424, 0x14434, 0x1443E), (0x1453E, 0x1454E, 0x14558)):
            self.dxy.append([(S16(prog, dxy + 4 * e), S16(prog, dxy + 4 * e + 2)) for e in range(4)])
            self.dur.append([W16(prog, dur + 2 * e) for e in range(5)])
            self.lists.append([[W16(prog, L32(prog, fr + 4 * e) + 2 * k) for k in range(16)] for e in range(4)])
        self.kind = [0 if L32(prog, 0x142EE + 4 * s) == 0x14306 else 1 for s in range(6)]
        self.dx1 = [S16(prog, L32(prog, 0x1467A + 4 * k)) for k in range(3)]
        self.lim1 = [W16(prog, 0x146A4 + 2 * k) for k in range(3)]
        self.mska = [W16(prog, 0x14692 + 2 * k) for k in range(3)]
        self.mskb = [W16(prog, 0x14698 + 2 * k) for k in range(3)]
        self.face1 = [W16(prog, 0x14744 + 2 * k) for k in range(3)]
        self.edge1 = [W16(prog, 0x1474A + 2 * k) for k in range(3)]
        self.stick = [(S16(prog, 0x13924 + 4 * k), S16(prog, 0x13926 + 4 * k)) for k in range(16)]
        self.bticks = [W16(prog, 0x13A70 + 2 * k) for k in range(6)]
        self.blive = [W16(prog, 0x13A7C + 2 * k) for k in range(6)]
        self.box = {}
        for pid in range(MB.FAM_BASE[4]):
            fam = max(f for f, b in MB.FAM_BASE.items() if b <= pid)
            fr, fc = divmod(pid - MB.FAM_BASE[fam], 2)
            a = MB.tree(prog, MB.BOXES, fam, fr, fc)
            self.box[fam, fr, fc] = None if W16(prog, a) == 0x5555 else (
                S16(prog, a), S16(prog, a + 2), W16(prog, a + 4), W16(prog, a + 6), W16(prog, a + 8))


class Slot:
    __slots__ = ("f", "f1", "x", "y", "fam", "fr", "e", "s10", "s12", "s14", "s16", "s22")

    def __init__(self):
        for n in self.__slots__:
            setattr(self, n, 0)                 # (x and y in 1/256 px)

    @property
    def px(self):
        return self.x >> 8 & 0xFFFF

    @property
    def py(self):
        return self.y >> 8 & 0xFFFF


class Round:
    def __init__(self, tab):
        self.t = tab
        self.s = [Slot() for _ in range(15)]
        self.gun = Slot()
        self.gun.f, self.gun.x, self.gun.y = 0x80, 128 << 8, 208 << 8
        self.k, self.c4, self.time = 0, 72, 30
        self.cx, self.cy = 128 << 8, 128 << 8
        self.bst = self.btk = self.lk = self.lfc = self.lsz = self.c0 = self.c1 = 0
        self.lt, self.hits, self.np, self.joy, self.held = None, 0, 0, 0, 0
        self.snd = []

    def step(self, joy, rnd):
        new, self.joy, self.rnd, self.snd = joy & ~self.joy, joy, rnd, []
        self.held = self.held + 1 if joy & 16 and not new & 16 else 0
        if self.held == 48:                     # (read_inputs, $18A2: attack held for 48 frames is a new press)
            new, self.held = new | 16, 0
        self.k += 1
        self.c4 -= 1
        if self.c4 == 0:
            self.c4 = 72
            self.time -= 1
            if self.time < 0:
                return False
        self.move(joy)
        self.burst(new)
        self.lockbox()
        self.lockhit()
        self.target()
        for s in self.s:
            if s.f & 0x80:
                (self.floor, self.plate, self.window, None, self.boom)[s.fam](s)
        if self.time >= 2:
            self.spawn0()
            self.spawn1()
            self.spawn2()
        return True

    # --- the crosshair's five parts
    def move(self, joy):
        dx, dy = self.t.stick[joy & 15]
        if self.lk:
            dx, dy = dx >> 2, dy >> 2
        self.cx = self.lim(self.cx + 3 * dx, 16, 240)
        self.cy = self.lim(self.cy + 3 * dy, 40, 208)
        self.gun.x = self.cx                    # (the gun stays under the crosshair)

    @staticmethod
    def lim(v, lo, hi):
        p = v >> 8
        return (hi << 8 | v & 255) if p > hi else (lo << 8 | v & 255) if p <= lo else v

    def burst(self, new):
        g = self.gun
        top = False
        if not g.f & 1 and self.bst == 0:
            if not new & 0x10:
                return
            top = True
        while True:
            if top:
                self.btk, g.fr = self.t.bticks[self.bst], self.t.blive[self.bst]
                if g.fr:
                    g.f |= 1
                    self.snd.append(0x0F)
                else:
                    g.f &= ~1
            if self.btk - 1:
                self.btk -= 1
                return
            self.bst += 1
            if self.bst >= 6:
                self.bst = self.btk = 0
                return
            top = True

    def lockbox(self):
        if not self.lk:
            self.lfc = self.lsz = 0
            return
        c = self.k & 3
        if self.lfc < 6:
            b = self.lfc
            if c == 0:
                self.lfc += 1
            self.lsz = 6 - b
        if c == 0:
            self.snd.append(0x0C)

    def inside(self, s):
        """2 in the box, 1 x inside and y outside, 0 x outside; None: no box."""
        b = self.t.box[s.fam, s.fr, s.f >> 6 & 1]
        if b is None:
            return None, None
        if abs(s.px + b[0] - (self.cx >> 8)) >= b[2]:
            return 0, b
        return (2 if abs(s.py + b[1] - (self.cy >> 8)) < b[3] else 1), b

    def lockhit(self):
        if self.lt is not None:
            s = self.s[self.lt]
            r, b = self.inside(s) if s.fam != 4 else (None, None)
            if r == 1:
                return
            if r == 2:
                self.lk = 1
                s.f1 |= 0x40
                if not self.gun.f & 1 or b[4]:
                    return
                s.f |= 0x10
                s.f1 &= ~0x40
        self.lk = self.lsz = 0
        self.lt = None

    def target(self):
        for n, s in enumerate(self.s):
            if s.f & 0xB0 == 0x80 and s.fam != 4 and self.inside(s)[0] == 2:
                self.lt = n
                return
            s.f1 &= ~0x40
        self.lt = None

    # --- the movers
    def hit(self, s):
        s.fam, s.fr = 4, 0
        s.f &= ~0x40
        self.hits += 1

    def floor(self, s):
        if s.s22:
            s.s22 -= 1
            return
        if not s.s14:
            s.e, s.s14 = 0, 1
            return
        if s.f & 0x10:
            self.hit(s)
            return
        t, p = self.t, s.s16
        if not s.f & 1:
            s.e += 1
            if t.dur[p][s.e] == 0xFFFF:
                s.f &= ~0x80
                return
            s.s12 = t.dur[p][s.e]
            s.f |= 1
        s.s12 -= 1
        if s.s12 == 0:
            s.f &= ~1
        else:
            dx, dy = t.dxy[p][s.e]
            s.x += -dx if s.f & 0x40 else dx
            s.y += dy
        lst = t.lists[p][s.e]
        if t.kind[s.e] == 0:
            s.s10 += not self.k & 3
            if s.s10 >= 2:
                s.s10 = 0
        else:
            s.s10 += not self.k & 7
            if s.s10 >= 15:
                s.s10 = 13
        s.fr = lst[s.s10]

    def plate(self, s):
        t, p = self.t, s.s16
        s.s10 += 1
        if not s.s14:
            if not s.f & 1:
                s.s12 = 0
                s.f |= 1
            s.x += -t.dx1[p] if s.f & 0x40 else t.dx1[p]
            s.s12 += 1
            if s.s12 > t.lim1[p]:
                s.f = s.f1 = 0
                return
            if s.s10 & (t.mskb if s.s22 else t.mska)[p]:
                return
            s.s14, s.s10 = 1, 0
            return
        if s.f & 4:
            s.f = s.f1 = 0
            return
        if s.f & 0x10:
            self.hit(s)
            return
        s.fr = t.face1[p]
        if s.s10 & 255:
            return
        s.s14 = s.s10 = 0
        s.fr = t.edge1[p]
        if s.s22:
            s.f = (s.f | 4) ^ 0x40

    def window(self, s):
        if s.f & 0x10:
            self.hit(s)
        elif s.s14 == 0:
            s.s10 -= 1
            if s.s10 == 0:
                s.s14 = 1
        elif s.s14 == 1:
            if not self.k & 3:
                s.fr += 1
                if s.fr >= 4:
                    s.s14, s.s10, s.fr = 2, 0xC0, 3
        elif s.s14 == 2:
            s.s10 -= 1
            if s.s10 == 0:
                s.s14 = 3
        elif not self.k & 3:
            s.fr -= 1
            if s.fr == 0:
                s.f = s.f1 = 0

    def boom(self, s):
        if not s.f & 8:
            s.f |= 8
            self.snd.append(0x23)
        if not self.k & 3:
            s.fr += 1
            if s.fr >= 4:
                s.f = s.f1 = s.fr = 0

    # --- the spawners
    def put(self, s, r):
        s.f, s.f1 = r[0] >> 8, r[0] & 255
        s.x, s.y = r[1] << 8 | s.x & 255, r[2] << 8 | s.y & 255
        s.fam, s.fr, s.s14, s.s16, s.s22 = r[3], r[4], r[5], r[6], r[7]
        self.np += 1

    def spawn0(self):
        if self.k != self.t.cnt0[self.c0]:
            return
        self.c0 += 1
        free = [s for s in self.s[9:15] if not s.f & 0x80]
        if len(free) < 4:
            return
        p = self.t.pat0[self.rnd & 31]
        recs = self.t.rec0[:4] if p == 0 else self.t.rec0[4:6] if p == 1 else [self.t.rec0[self.rnd & 7]]
        for s, r in zip(free, recs):
            self.put(s, r)
            s.e = 0

    def spawn1(self):
        if self.k != self.t.cnt1[self.c1]:
            return
        self.c1 += 1
        if not self.rnd & 1:
            if any(s.f & 0x80 for s in self.s[3:9]):
                return
            for s, r in zip(self.s[3:9], self.t.rec1):
                self.put(s, r)
                s.s22, s.s10 = 1, 0
            return
        for c in range(3):
            a, b = self.s[3 + 2 * c], self.s[4 + 2 * c]
            if a.f & 0x80 or b.f & 0x80:
                continue
            if self.k & self.t.msk1[c]:
                return
            self.put(a, self.t.rec1[2 * c + 1])
            a.s10 = 0

    def spawn2(self):
        if self.k & 255:
            return
        for c in range(3):
            s = self.s[c]
            if not s.f & 0x80:
                self.put(s, self.t.rec2[c])
                s.s10 = self.t.tim2[self.rnd & 3][s.s16]


def bound(tab, S):
    """The most sprites on each of our lines for any player and any random byte: the crosshair's line, 2 of the lock box, the
    gun's fuller frame, every window figure and plate in its fullest pose, and at every tick every spawn's worst choice of
    floor targets, all alive; each target counts as itself or as a burst, whichever has more on the line."""
    import numpy as np
    H, END = 212, 72 * 31

    def lines(a, y):
        return np.frombuffer((a << 8 * (y - 24)).to_bytes(400, "little"), np.uint8, H, Sprites.TOP).astype(np.int64)
    memo = {}

    def most(pid, y):
        if (pid, y) not in memo:
            memo[pid, y] = np.max([lines(S.pose[q, 0][0], y) for q in (pid, *range(52, 60))], 0)
        return memo[pid, y]
    still = sum(np.max([most(p, r[2]) for p in range(32 + 4 * r[6], 36 + 4 * r[6])], 0) for r in tab.rec1)
    still = still + sum(np.max([most(p, r[2]) for p in range(44, 52)], 0) for r in tab.rec2)
    still = still + np.max([lines(g[0], 208) for g in S.gun], 0) + 2
    still[8:200] += 1
    carts = np.zeros((END + 1, H), np.int64)
    for at in [t for k, t in enumerate(tab.cnt0) if t < END and t == max(tab.cnt0[:k + 1]) and t not in tab.cnt0[:k]]:
        lives = []
        for rec in tab.rec0:
            a, r = np.zeros((END + 1, H), np.int64), Round(tab)
            s, r.k = r.s[9], at
            r.put(s, rec)
            s.e = 0
            while s.f & 0x80 and r.k < END:
                r.k += 1                        # (a slot keeps its last target's fraction of y: both ends of it)
                a[r.k] = np.maximum(most(S.pid(s), s.py), most(S.pid(s), s.y + 255 >> 8))
                r.floor(s)
            lives.append(a)
        carts += np.max([sum(lives[:4]), sum(lives[4:6]), *lives], 0)
    return still + carts.max(0)


def check(tab, run, cam=0, rlag=0, jlag=0, show=5):
    """Every slot (live, hit, locked, facing, family, frame, x, y), the crosshair, the gun, the lock box and the hits
    against the run's RAM. Returns (frames, frames that differ)."""
    i0 = next(i for i in range(run.n) if run.line(i)["s"] == "1.0")
    r, bad, n = Round(tab), 0, 0
    for i in range(i0 + 1, run.n):
        j = int(run.line(i - jlag)["j"], 16)
        go = r.step(j, int(run.line(i - rlag)["rnd"]))
        if not go:
            if run.line(i)["s"] != "2.0":
                bad += 1
            break
        if run.line(i)["s"] != "1.0":
            bad += 1
            break
        n += 1
        dif = []
        a = run.var(i, 0xFFB4F0) - cam, run.var(i, 0xFFB4F4) - cam
        if a != (r.cx >> 8, r.cy >> 8):
            dif.append(("cross", a, (r.cx >> 8, r.cy >> 8)))
        a = run.obj(i, 0xFF921E + 2) - cam, run.obj(i, 0xFF921E + 6) - cam, run.obj(i, 0xFF921E + 12)
        if a != (r.gun.px, r.gun.py, r.gun.fr):
            dif.append(("gun", a, (r.gun.px, r.gun.py, r.gun.fr)))
        a = run.var(i, 0xFFB4FA), run.var(i, 0xFFB4FC)
        if a != (r.lsz, r.lfc):
            dif.append(("box", a, (r.lsz, r.lfc)))
        a = run.var(i, 0xFFB4CC), run.var(i, 0xFFB4CE)
        if a != (r.hits, r.np):
            dif.append(("hits", a, (r.hits, r.np)))
        for k, s in enumerate(r.s):
            o = 0xFF8FC6 + 40 * k
            f = run.byte(i, o)
            if (f ^ s.f) & 0x80:
                dif.append((k, "live", f, s.f))
                continue
            if not f & 0x80:
                continue
            a = (f & 0x70, run.byte(i, o + 1) & 0x40, run.obj(i, o + 2) - cam & 0xFFFF, run.obj(i, o + 6) - cam & 0xFFFF,
                 run.obj(i, o + 10), run.obj(i, o + 12))
            b = (s.f & 0x70, s.f1 & 0x40, s.px, s.py, s.fam, s.fr)
            if a != b:
                dif.append((k, a, b))
        if dif:
            bad += 1
            if bad <= show:
                print("   frame +%d k %d:" % (run.frame(i) - run.b0, r.k), dif[:4])
            if bad > 40:
                break
    return n, bad


class Sprites:
    """Sprites a line as sums of big integers, a byte a line (line 0 at byte 64)."""
    TOP = 64

    def __init__(self, D):
        e = D.eq
        self.D, self.e = D, e
        one = sum(1 << 8 * r for r in range(16))
        prof = lambda pcs: (sum(one << 8 * (self.TOP + dy + 1 + 24) for dy, _, _, _ in pcs), len(pcs))     # (shifted by y - 24)
        self.pose = {}
        for pid in range(60):
            for lock in (0, 1):
                at, pcs = e["V9B_PO"] + 16 * (pid + 60 * lock), []
                for k in range(4):
                    if D.tab[at + 4 * k] == 0x80:
                        break
                    dy, dx, p, a = D.tab[at + 4 * k:at + 4 * k + 4]
                    pcs.append((dy - 256 * (dy > 127), dx - 256 * (dx > 127), p, a))
                self.pose[pid, lock] = prof(pcs) + (pcs,)
        self.gun = [prof(D.pieces(e[n])) + (D.pieces(e[n]),) for n in ("V9B_GI", "V9B_GF")]
        self.box = []
        for k in range(7):
            o = e["V9B_LB"] + 2 * k
            pcs = D.pieces(e["V9B_LB"] + D.tab[o] + 256 * D.tab[o + 1])
            k1, k2, span, _, lo, hi = D.tab[e["V9B_LE"] + 8 * k:e["V9B_LE"] + 8 * k + 6]
            mid = D.pieces(e["V9B_LB"] + lo + 256 * hi) if k1 else []
            self.box.append(prof(pcs) + (pcs, [q for j in (k1, k2) if j for q in (-j, j)], prof(mid)))
        self.line = sum(1 << 8 * (self.TOP + y) for y in range(8, 200))

    @staticmethod
    def pid(s):
        return (0, 32, 44, None, 52)[s.fam] + 2 * s.fr + (s.f >> 6 & 1)

    def count(self, r):
        """(sprites by line as bytes, all the sprites) of a round's state: what the next picture shows."""
        t, n = self.line, 12
        if r.lk and (r.lsz or r.lfc):
            a, k, _, edges, (b, m) = self.box[r.lsz]
            y = (r.cy >> 8) - 24
            t += a << 8 * y
            n += k
            for q in edges:                     # (the edges' middle: sprites on our rows 0, 1, 25 and 26)
                if (y - 1 >> 3) + q in (0, 1, 25, 26):
                    t += b << 8 * (y + 8 * q)
                    n += m
        a, k, _ = self.gun[r.gun.fr]
        t += a << 8 * (r.gun.py - 24)
        n += k
        for s in r.s:
            if s.f & 0xA0 == 0x80:
                a, k, _ = self.pose[self.pid(s), s.f1 >> 6 & 1]
                t += a << 8 * (s.py - 24)
                n += k
        return t.to_bytes(340, "little")[self.TOP:self.TOP + 212], n


def state(r):
    """p1model's state of a round's: the next picture."""
    objs = [(Sprites.pid(s), s.f1 >> 6 & 1, s.px, s.py) for s in reversed(r.s) if s.f & 0xA0 == 0x80]
    return {"play": True, "shown": True, "up1": True, "score": [None] * 6 + [0, 0], "hi": [None] * 3 + [5, 0, 0, 0, 0],
            "hits": [r.hits // 10 % 10, r.hits % 10], "time": [max(r.time, 0) // 10, max(r.time, 0) % 10],
            "bar": [8] * 5 + [None] * 4, "texts": ["TGTH"], "cycle": (0, 2, 4, 6, 5, 0, 2, 4)[r.k // 4 % 8],
            "pct": [None] * 3, "points": [None] * 5, "objs": objs, "gun": (r.gun.fr, r.gun.px, r.gun.py),
            "cross": (r.cx >> 8, r.cy >> 8), "box": r.lsz if r.lk and (r.lsz or r.lfc) else None}


def player(kind, rng, tab):
    """A player's stick by frame. idle; random (a direction for a while, the trigger at random); aim (tools/mamebonus.lua's
    bot, with a delay); spare (aims, locks and never fires); late (idle, then aims: the targets gather first); lazy (aims a part
    of the time, fires at random)."""
    st = {"d": 0, "n": 0, "on": 0, "late": rng.randrange(400, 1800)}

    def rand(r):
        if st["n"] == 0:
            st["d"], st["n"] = rng.choice((0, 1, 2, 4, 8, 5, 6, 9, 10)), rng.randrange(1, 40)
        st["n"] -= 1
        return st["d"] | (16 if rng.random() < .3 else 0)

    def aim(r, fire=True):
        cx, cy, best = r.cx >> 8, r.cy >> 8, None
        for s in r.s:
            if s.f & 0xB0 == 0x80 and s.fam < 3:
                b = tab.box[s.fam, s.fr, s.f >> 6 & 1]
                if b and not b[4]:
                    x, y = s.px + b[0], s.py + b[1]
                    d = abs(x - cx) + abs(y - cy)
                    if best is None or d < best[0]:
                        best = d, x, y
        if not best:
            return 0
        _, x, y = best
        return ((8 if x > cx + 1 else 4 if x < cx - 1 else 0) | (2 if y > cy + 1 else 1 if y < cy - 1 else 0)
                | (16 if fire and r.lk and r.k & 1 else 0))
    if kind == "idle":
        return lambda r: 0
    if kind == "random":
        return rand
    if kind == "aim":
        return aim
    if kind == "spare":
        return lambda r: aim(r, False) | (16 if not r.lk and rng.random() < .2 else 0)
    if kind == "late":
        return lambda r: rand(r) & 15 if r.k < st["late"] else aim(r)

    def lazy(r):
        if st["n"] == 0:
            st["on"] = rng.random() < .5
            j = rand(r)
        st["n"] = max(st["n"] - 1, 0)
        return aim(r, rng.random() < .5) if st["on"] else st["d"] | (16 if rng.random() < .3 else 0)
    return lazy


KINDS = ("idle", "random", "aim", "spare", "late", "lazy")


def rounds(args):
    """Rounds a..b - 1. Returns {"max", "all", "where" (the worst line's first state), "hist", "seen" ((what, y) pairs)}."""
    prog, folder, a, b = args
    from p1model import Data
    tab, D = Tab(Path(prog).read_bytes()), Data(folder)
    S = Sprites(D)
    out = {"max": 0, "all": 0, "where": None, "hist": [0] * 40, "seen": set(), "frames": 0, "hits": 0, "lines": [0] * 212}
    for n in range(a, b):
        rng = random.Random(n)
        kind = KINDS[n % len(KINDS)]
        play, r = player(kind, rng, tab), Round(tab)
        while r.step(play(r), rng.randrange(65536)):
            c, k = S.count(r)
            m = max(c)
            out["frames"] += 1
            out["hist"][m] += 1
            out["all"] = max(out["all"], k)
            if m > out["max"]:
                y = c.index(m)
                out["max"], out["where"] = m, (n, kind, r.k, y, r.cx >> 8, r.cy >> 8, r.lk and r.lsz, r.gun.fr,
                                               [(S.pid(s), s.f1 >> 6 & 1, s.px, s.py) for s in r.s if s.f & 0xA0 == 0x80])
            if m >= 12:
                for y, v in enumerate(c):
                    if v > out["lines"][y]:
                        out["lines"][y] = v
            out["seen"].add(("gun", r.gun.fr, r.gun.py))
            if r.lk and (r.lsz or r.lfc):
                out["seen"].add(("box", r.lsz, r.cy >> 8))
            for s in r.s:
                if s.f & 0xA0 == 0x80:
                    out["seen"].add((S.pid(s), s.f1 >> 6 & 1, s.py))
        out["hits"] += r.hits
    return out


def bank_lines(S, seen):
    """{(what, the bank, locked): (our first line, the last)}: the lines that a kind's pixels covered, from seen."""
    import numpy as np
    out = {}
    for q in seen:
        if q[0] == "box":
            what, pcs, y, lock = f"box {q[1]}", S.box[q[1]][2], q[2], 0
        elif q[0] == "gun":
            what, pcs, y, lock = "gun", S.gun[q[1]][2], q[2], 0
        else:
            pid, lock, y = q
            what, pcs = ("cart", "plate", "window", "burst")[(pid >= 32) + (pid >= 44) + (pid >= 52)], S.pose[pid, lock][2]
        for dy, _, p, a in pcs:
            r = np.nonzero(S.D.spr(p).any(1))[0]
            k, l = (what, a >> 6, lock), [y + dy + 1 + int(v) for v in (r[0], r[-1])] if len(r) else []
            if l:
                o = out.get(k, l)
                out[k] = [min(l[0], o[0]), max(l[1], o[1])]
    return out


def simulate(prog, folder, n, jobs):
    from concurrent.futures import ProcessPoolExecutor
    step = max(1, min(50, n // (4 * jobs)))
    parts = [(prog, folder, a, min(n, a + step)) for a in range(0, n, step)]
    t = None
    with ProcessPoolExecutor(jobs) as ex:
        for o in ex.map(rounds, parts):
            if t is None:
                t = o
                continue
            if o["max"] > t["max"]:
                t["max"], t["where"] = o["max"], o["where"]
            t["all"] = max(t["all"], o["all"])
            t["hist"] = [x + y for x, y in zip(t["hist"], o["hist"])]
            t["lines"] = [max(x, y) for x, y in zip(t["lines"], o["lines"])]
            t["seen"] |= o["seen"]
            t["frames"] += o["frames"]
            t["hits"] += o["hits"]
    return t


def main(argv):
    from arc import Run
    tab = Tab(Path(argv[1]).read_bytes())
    if argv[2] == "--rounds":
        t = simulate(argv[1], argv[4], int(argv[3]), int(argv[5]) if len(argv) > 5 else 4)
        print(f"{argv[3]} rounds, {t['frames']} frames, {t['hits']} hits: {t['max']} sprites a line at most, {t['all']} in all")
        print("  the first at (round, player, k, line, cross x, y, box, gun, targets (pid, locked, x, y)):", t["where"])
        print("  frames by their fullest line:", {k: v for k, v in enumerate(t["hist"]) if v})
        print("  the most by line (from 12 on):", {y: v for y, v in enumerate(t["lines"]) if v >= 12})
        from p1model import Data
        b = bound(tab, Sprites(Data(argv[4]))).tolist()
        print(f"  whatever a player does: {max(b)} at most, on lines", [y for y, v in enumerate(b) if v == max(b)])
        print("  our lines by what, bank and lock:")
        for k, (a, b) in sorted(bank_lines(Sprites(Data(argv[4])), t["seen"]).items()):
            print(f"    {k[0]}, bank {k[1]}{', locked' if k[2] else ''}: {a}-{b}")
        return 0
    for d in argv[2:]:
        d, _, cam = d.partition(":")
        run = Run(d)
        n, bad = check(tab, run, int(cam or 0))
        print(f"{d}: {n} frames, {bad} differ")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
