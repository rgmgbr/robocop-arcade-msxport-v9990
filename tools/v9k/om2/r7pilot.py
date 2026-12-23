#!/usr/bin/env python3
"""r7pilot.py PREFIX MODE... [--opl 0|1] [--from 7|6] [--shots T,T..] [--out DIR] (om2, 2026-12-22): round 7, the OMNI headquarters, played by keys in the small machine
(tools/v9k/sim): the courses of tools/mamewalk_map5.lua (step om1's MAME pilot) on the port's RAM, a decision a tick (at tk_go). A course takes some seconds.

MODE: clear (shooting, to the boss's end, then what comes after it, to the front or the name entry), quiet (the same way without a shot, 1500 ticks at the boss), idle (no key, --idle
seconds), die_street, die_spikes, die_flight, die_boss, die_time (his energy 1 at the place, still till he dies, by the clock after 300 ticks, then 150 ticks of the new life). His energy is kept at its most on the way.
It tells what a course came to; an error of the program, a note or a stop is a fault. As a module: play(machine, mode, ...) -> Course."""
import argparse
import collections
import ctypes
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sim"))
from machine import Build, Machine, enter, png  # noqa: E402

RIGHT, LEFT, UP, DOWN, FIRE, JUMP = 8, 4, 1, 2, 0x10, 0x20
RUL = 15 * 0x4000  # R4_RUL (msx/v9k/v9rul4.inc): the rules' mapper segment, page 0 while a tick runs: the crowd's second run of slots lives there
KEYS = {"R": RIGHT, "L": LEFT, "U": UP, "D": DOWN, "A": FIRE, "J": JUMP}
AIMS = (("R", 20, -44, 12, 0), ("L", -20, -44, -12, 0), ("U", 4, -64, 0, -16), ("UR", 28, -60, 8.5, -11.25), ("UL", -16, -60, -8.5, -11.25))
TARGET = {0x01: (24, 9, 20), 0x02: (24, 9, 20), 0x2B: (24, 9, 20), 0x1D: (24, 9, 20), 0x0F: (24, 9, 20), 0x08: (24, 9, 20), 0x1C: (16, 8, 16)}
OBJ = collections.namedtuple("OBJ", "slot type var x y frame face act hp dead")
BOSS = collections.namedtuple("BOSS", "x y f face act hp die")


class Course:
    def __init__(self, m, mode, fill=True, shots=(), out=None):
        self.m, self.g, self.mode, self.fill, self.shots, self.out = m, m.b.g, mode, fill, set(shots), out
        g = self.g
        self.off = {k: g["en_" + k] - g["en_on"] for k in ("type", "x", "y", "frame", "face", "var", "act", "hp", "dead")}
        n = g["SL_LEN"]
        self.rom, rb = ctypes.cast(m.L.m_ptr(m.m, 9), ctypes.POINTER(ctypes.c_uint8)), g["RBM_AT"]
        # (name, where its first byte is, where the others are less one): the fixed places, the crowd's three runs (msx/ram.inc XS7_A, XS_BB, XS7_B), the robots' (msx/far23.asm)
        self.blk = [(k, a, a) for k, a in [(f"S{i}", g["sl_blk"] + i * n) for i in range(2)] + [(f"F{i}", g["fo_blk"] + i * n) for i in range(5)] + [(f"A{i}", g["XS7_A"] + i * n) for i in range(9)]
                    + [(f"B{i}", RUL + g["XS_BB"] + i * n) for i in range(6)] + [(f"C{i}", g["XS7_B"] + i * n) for i in range(6)]] + [(f"R{i}", rb + 2 * (n - 1) + i, rb + i * (n - 1) - 1) for i in range(2)]
        self.b5 = m.b.far(26)
        self.n, self.stuck, self.last_x, self.moving, self.punching, self.skip, self.tslot, self.tt = 0, 0, -1, False, False, {}, None, 0
        self.seen, self.log, self.types, self.why = collections.Counter(), [], collections.Counter(), ""
        self.alive, self.bad = set(), False

    def w(self, a):
        return self.m.peek(a, 2)

    def b(self, a, n=1):
        """a byte or word of a place: of the rules' segment from RUL on, else as the program sees it"""
        return sum(self.rom[a + i] << 8 * i for i in range(n)) if a >= RUL else self.m.peek(a, n)

    def read(self):
        m, g, o = self.m, self.g, self.off
        self.x, self.y, self.st, self.aim, self.cam, self.ed = self.w("rx"), self.w("ry"), m.peek("r_state"), m.peek("r_aim"), self.w("cam_x") + 256, m.peek("ED_PH")
        self.close, self.joy = m.peek("close_any"), m.peek("joy")
        self.objs = []
        for k, on, a in self.blk:
            if self.b(on):
                self.objs.append(OBJ(k, self.b(a + o["type"]), self.b(a + o["var"]), self.b(a + o["x"], 2), self.b(a + o["y"], 2), self.b(a + o["frame"]), self.b(a + o["face"]),
                                     self.b(a + o["act"]), self.b(a + o["hp"]), self.b(a + o["dead"])))
        now = {(q.slot, q.type, q.var) for q in self.objs}
        for q in now - self.alive:
            self.types[q[1]] += 1
        self.alive = now
        self.boss = None
        if self.ed >= 2:
            f = self.b5
            self.boss = BOSS(self.w(f["b5_x"]), self.w(f["b5_y"]), m.peek(f["b5_f"]), m.peek(f["b5_face"]), m.peek(f["b5_act"]), m.peek(f["b5_hp"]), m.peek(f["b5_die"]))

    # --- the pilot (tools/mamewalk_map5.lua's functions)
    def line_to(self, x, y, hw, hh, far=22):
        best, bk = 99, None
        for keys, dx, dy, mx, my in AIMS:
            ox, oy = x - (self.x + dx), y - (self.y + dy)
            k = ox / mx if mx else oy / my
            if -2 <= k <= far:
                k = max(k, 0)
                if abs(ox - mx * k) <= hw and abs(oy - my * k) <= hh and k < best:
                    best, bk = k, keys
        return best, bk

    def aim_at(self, near=0):
        best, r = 99, None
        for q in self.objs:
            h = TARGET.get(q.type)
            if not h or q.dead or not q.hp or self.n <= self.skip.get(q.slot, -1) or not self.cam - 8 < q.x < self.cam + 264 or near and abs(q.x - self.x) >= near:
                continue
            k, keys = self.line_to(q.x, q.y - h[0], h[1], h[2])
            if keys and k < best:
                best, r = k, (keys, q.slot)
        return r

    def shoot(self, t, keys):
        press = t % 4 < 2
        if keys in "RL":
            if (self.aim < 4) != (keys == "R"):
                return keys
            return "A" if press else ""
        return keys + "A" if press else keys

    def fire(self, t):
        a = self.aim_at()
        if not a:
            self.tslot = None
            return None
        if a[1] != self.tslot:
            self.tslot, self.tt = a[1], 0
        self.tt += 1
        if self.tt > 40:
            self.skip[a[1]] = self.n + 60
            self.tslot = None
            return None
        return self.shoot(t, a[0])

    def go_to(self, t, x, how):
        go = "R" if self.x < x else "L"
        if abs(self.x - x) <= 2:
            return None
        if self.st:
            return go
        if self.stuck >= 14 and not self.joy & JUMP:
            return go + "J"
        if how == "shoot":
            k = self.fire(t)
            if k is not None:
                return k
            ph = t % 8
            return go if ph < 3 else go + "A" if ph < 5 else "D" if ph < 6 else "DA"
        if how == "punch":
            if self.stuck < 6 and not self.punching:
                return go
            self.punching = t % 12 != 11
            if self.punching:
                ph = t % 12
                return (go + "A" if self.close else go) if ph == 2 else ("DA" if self.close else "D") if ph == 7 else "D" if 5 <= ph <= 9 else go
        return go

    def hunt(self, t):
        """whoever is in line shot, or the way to a place under the nearest one"""
        k = self.fire(t)
        if k is not None:
            return k
        near = [q for q in self.objs if q.type in TARGET and not q.dead and q.hp and self.cam < q.x < self.cam + 256]
        if not near:
            return ""
        x = max(self.cam + 24, min(self.cam + 236, min(near, key=lambda q: abs(q.x - self.x)).x - 4))
        return "" if abs(self.x - x) <= 5 else "R" if self.x < x else "L"

    def fight(self, t):
        b = self.boss
        if self.st:
            return ""
        if not b:                                                           # (he waits until nobody waits to come in any more: msx/boss5.asm b5_wait)
            return self.hunt(t) if abs(self.x - 1640) < 90 and self.ed else self.go_to(t, 1640, "shoot") or ""
        a = self.aim_at(110)
        if a:
            return self.shoot(t, a[0])
        if b.die:
            return ""
        s = -1 if b.face else 1
        for keys, dx, dy, mx, my in AIMS:
            for k in range(13):
                x, y = self.x + dx + mx * k - b.x, self.y + dy + my * k - b.y
                if abs(x - 3 * s) <= 14 and abs(y + 80) <= 20 or abs(x - 7 * s) <= 17 and abs(y + 66) <= 14:
                    return self.shoot(t, keys)
        want = max(self.cam + 24, min(self.cam + 236, b.x - 64))
        if abs(self.x - want) > 5:
            return "R" if self.x < want else "L"
        if (self.aim < 4) != (b.x > self.x):
            return "R" if b.x > self.x else "L"
        return ""

    def step(self):
        """the keys of this tick; None: the course is over"""
        t, mode = self.n, self.mode
        if mode == "clear":
            return self.fight(t) if self.ed else self.go_to(t, 3000, "shoot")
        if mode == "quiet":
            if self.ed:
                self.seen["boss"] += 1
                return None if self.seen["boss"] > 1500 else ""
            return self.go_to(t, 3000, "punch")
        if mode == "idle":
            return ""
        at = {"die_street": 540, "die_spikes": 743, "die_flight": 1000, "die_time": 640, "die_boss": 3000}[mode]
        if self.seen["back"]:
            self.seen["back"] += 1
            return None if self.seen["back"] > 150 else ""
        if self.seen["dying"]:
            if self.st != 6 and not self.m.peek("flow"):
                self.seen["back"], self.fill = 1, True
                self.log.append(f"back at tick {self.n}: ({self.x}, {self.y}), camera {self.cam}, {self.m.peek('lives')} lives")
            return ""
        if mode == "die_boss" and self.ed and not self.boss and not self.st:  # (as fight(): the boss waits until nobody waits to come in)
            return self.fight(t)
        if not self.seen["there"]:
            k = self.go_to(t, at, "shoot" if mode != "die_flight" else "punch")
            if k is not None and not (mode == "die_boss" and self.boss and self.boss.x < 1800):
                return k
            self.seen["there"], self.fill = 1, False
            if mode == "die_time":
                self.m.poke("t_min", 0)
                self.m.poke("t_sec", 1)
                self.fill = True
        if mode != "die_time" and self.m.peek("r_energy"):                  # (at 0 the next tick's rules see it: put back to 1, nobody killed him but the clock)
            self.m.poke("r_energy", 1)
        self.seen["wait"] += 1
        if self.st == 6:
            self.seen["dying"] = 1
            self.log.append(f"dies at tick {self.n}: ({self.x}, {self.y}), camera {self.cam}")
        if self.seen["wait"] == 300 and not self.seen["dying"]:
            self.log.append(f"nobody has killed him in 300 ticks at ({self.x}, {self.y}): the clock does")
            self.m.poke("t_min", 0)
            self.m.poke("t_sec", 1)
        if self.seen["wait"] > 900:
            self.log.append(f"he has not died in 900 ticks at ({self.x}, {self.y})")
            self.bad = True
            return None
        return ""

    def play(self, limit=9000):
        """from the round's text to the course's end; True: it came to it"""
        m, over = self.m, False
        m.stop_at("tk_go")
        t0 = m.t
        while self.n < limit:
            if m.run(12.0) is None:
                self.log.append(f"no tick for 12 s after tick {self.n} at {m.t - t0:.1f} s: flow {m.peek('flow')}, map {m.peek('st_map')}, front {m.peek('front_mode')}")
                break
            if m.peek("st_map") != 5:
                self.log.append(f"map {m.peek('st_map')} at tick {self.n}")
                break
            self.n += 1
            self.read()
            if self.n in self.shots and self.out:
                png(self.out / f"{self.mode}_{self.n:05d}.png", m.picture())
            if self.fill and self.st != 6:
                m.poke("r_energy", m.peek("r_emax"))
            moved = self.x != self.last_x
            self.stuck = 0 if moved else self.stuck + self.moving
            self.last_x = self.x
            if self.ed != self.seen["ed"]:
                self.seen["ed"] = self.ed
                self.log.append(f"phase {self.ed} at tick {self.n}: ({self.x}, {self.y}), camera {self.cam}, TIME {m.peek('t_min')}:{m.peek('t_sec'):02x}")
            if self.ed == 3:
                over = True
                break
            keys = self.step()
            if keys is None:
                over = True
                break
            self.moving = any(k in keys for k in "RL")
            m.joystick(sum(KEYS[k] for k in keys))
        m.go_on("tk_go")
        m.joystick(0)
        self.ticks_s = self.n / max(m.t - t0, 1e-9)
        return over


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("prefix")
    ap.add_argument("modes", nargs="+")
    ap.add_argument("--opl", type=int, default=1)
    ap.add_argument("--noise", type=int, default=0)
    ap.add_argument("--idle", type=float, default=240.0)
    ap.add_argument("--shots", type=lambda x: [int(k) for k in x.split(",")], default=[])
    ap.add_argument("--after", type=float, default=40.0)
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    b, bad = Build(a.prefix), 0
    if a.out:
        a.out.mkdir(parents=True, exist_ok=True)
    for mode in a.modes:
        m = Machine(b, a.opl, noise=a.noise)
        m.run(until=8.0)
        enter(m, 7)
        c = Course(m, mode, shots=a.shots, out=a.out, fill=mode != "idle")
        fault = ""
        try:
            over = c.play(limit=int(a.idle * 30) if mode == "idle" else 9000)
            if mode == "clear" and over:
                m.run(a.after)
        except RuntimeError as e:
            over, fault = False, str(e)
        fault = fault or m.notes()[:300]
        ok = (over or mode == "idle") and not fault and not c.bad
        bad += not ok
        print(f"{mode}: {'ok' if ok else 'FAULT'}: {c.n} ticks, {c.ticks_s if hasattr(c, 'ticks_s') else 0:.1f} a second, to x {c.x}; made: "
              + " ".join(f"{k:02X}x{v}" for k, v in sorted(c.types.items())) + (f"; {fault}" if fault else ""))
        for s in c.log:
            print("   " + s)
        if mode == "clear":
            print(f"   {a.after:.0f} s after: map {m.peek('st_map')}, round {m.peek('st_round')}, front {m.peek('front_mode')}, flow {m.peek('flow')}, score {m.peek('score', 3):06x}")
    return bad


if __name__ == "__main__":
    sys.exit(main())
