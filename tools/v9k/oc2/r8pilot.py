#!/usr/bin/env python3
"""r8pilot.py PREFIX MODE... [--opl 0|1] [--noise N] [--from 8|7] [--shots T,T..] [--out DIR] (oc2, 2026-12-23): round 8, OMNI's own building (the code's map 6), played by keys in the small machine
(tools/v9k/sim): the walks of tools/mamewalk_map6.lua (step oc1's MAME pilot) on the port's RAM, a decision a tick (at tk_go). A course takes some seconds.

MODE: clear (shooting, up all six lifts, both robots destroyed, then what comes after it, to the front or the name entry), quiet (the same way, a punch only at what blocks him; --hold ticks at the
boss point), idle (no key, --idle seconds), lifts (each lift halfway, down, up again; off one by a jump; a floor down and up), back (in the fight he takes lift 6 down and comes up again),
die_hall, die_spikes, die_lift (on lift 2 between two floors), die_laser, die_bomb (on 2F, among the dome robots), die_boss (between the robots), die_time: his energy is filled up to the place, then his
next loss kills him (die_time: the clock at 0:01); after 400 ticks without one the clock does it; then 150 ticks of the new life. The place he dies at and the place he is back at are told.
What a course came to is told; an error of the program, a note or a stop is a fault. As a module: play(machine, mode, ...) -> Course."""
import argparse
import collections
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "om2"), str(HERE.parent / "sim")]
from machine import Build, Machine, enter, png  # noqa: E402
from r7pilot import AIMS, DOWN, FIRE, JUMP, KEYS, LEFT, OBJ, RIGHT, UP, Course  # noqa: E402,F401

LIFT = ((736, 1248, 1136), (288, 1136, 1008), (736, 1008, 880), (288, 880, 752), (736, 752, 624), (288, 624, 480))     # x, his y at the foot, at the top
FLOORS = (1248, 1136, 1008, 880, 752, 624, 480)
TARGET = {0x01: (24, 9, 20), 0x2B: (24, 9, 20), 0x1D: (24, 9, 20), 0x0F: (24, 9, 20), 0x1C: (16, 8, 16)}
ROBOT = collections.namedtuple("ROBOT", "x y f face act hp die")
B6O = 424                                                                   # (msx/boss6_eq.inc: the records from tc_slot + 424 on, 16 bytes $2A's, 19 $2C's)


class Course8(Course):
    def __init__(self, m, mode, fill=True, shots=(), out=None, hold=1500):
        super().__init__(m, mode, fill, shots, out)
        if "r5_spw" not in m.b.far(51):                                     # (oc4's crowd not in: the second run of slots, in the rules' page, holds nothing)
            self.blk = [q for q in self.blk if q[0][0] != "B"]
        self.hold, self.leg, self.leg_t = hold, 0, 0
        self.legs = self.way(mode)
        f = m.b.far(29)
        b = m.b.rom[m.b.g["FAR29_BANK"] * 8192 + f["b6_bhd"] - 0xA000:][:24]
        self.heads = [[tuple(v - 256 * (v > 127) for v in b[8 * k + 4 * j:8 * k + 4 * j + 2]) + tuple(b[8 * k + 4 * j + 2:8 * k + 4 * j + 4]) for j in (0, 1)] for k in range(3)]

    # --- what the pilot reads
    def read(self):
        super().read()
        m, a = self.m, self.g["tc_slot"] + B6O
        self.cy, self.riding, self.boss = self.w("cam_y"), bool(m.peek("r_f236") & 0x10), None
        self.robots = []
        if self.ed == 2:
            for k in (a, a + 16):
                self.robots.append(ROBOT(self.w(k), self.w(k + 2), *(m.peek(k + j) for j in (4, 5, 6, 12, 14))))

    def floor(self):
        return next((i for i, y in enumerate(FLOORS) if self.y > y - 56), 6)

    # --- the aims
    def aim_at(self, near=0):
        best, r = 99, None
        for q in self.objs:
            h = TARGET.get(q.type)
            if not h or q.dead or not q.hp or self.n <= self.skip.get(q.slot, -1) or not self.cam - 8 < q.x < self.cam + 264 or not self.y - 118 < q.y <= self.y + 10 or near and abs(q.x - self.x) >= near:
                continue
            k, keys = self.line_to(q.x, q.y - h[0], h[1], h[2])
            if q.type == 0x1C and abs(q.y - self.y) < 8 and abs(q.x - self.x) < 120:                        # (a dome robot: from a crouch)
                k, keys = abs(q.x - self.x) / 12, "D>" if q.x > self.x else "D<"
            if keys and k < best:
                best, r = k, (keys, q.slot)
        return r

    def shoot(self, t, keys):
        if keys[0] == "D" and len(keys) == 2:
            if (self.aim < 4) != (keys == "D>"):
                return "R" if keys == "D>" else "L"
            return "DA" if t % 4 < 2 else "D"
        return super().shoot(t, keys)

    def go_to(self, t, x, how):
        go = "R" if self.x < x else "L"
        if abs(self.x - x) <= 2:
            return None
        if self.riding:                                                     # (a crouch would take the lift down)
            return go
        if self.stuck < 40:
            return super().go_to(t, x, how) if self.stuck < 14 or how else go
        if not self.st and not self.joy & JUMP:
            return go + "J"
        return super().go_to(t, x, how)

    # --- the legs: each a function of the tick; None: done
    def to(self, x, how="punch"):
        return lambda t: self.go_to(t, x, how)

    def stand(self, n, keys=""):
        return lambda t: None if self.n - self.leg_t >= n else keys

    def lift(self, n, key="U", how="punch", stop=None):
        x, foot, top = LIFT[n - 1]
        goal = stop or (top if key == "U" else foot)

        def leg(t):
            if (self.y <= goal if key == "U" else self.y >= goal) and (stop or not self.riding or self.y == goal) and (self.riding or abs(self.x - x) < 30):
                self.log.append(f"lift {n} {key}: y {self.y} at tick {self.n}, camera ({self.cam}, {self.cy})")
                return None
            if self.riding and abs(self.x - x) < 30:
                return key
            if abs(self.x - x) > 6:
                return self.go_to(t, x, how) or ""
            return "" if self.st else key
        return leg

    def jump_off(self, go, x):
        """off a lift by a jump to a side, then to X"""
        jumped = []

        def leg(t):
            if not jumped:
                if not self.st:
                    return go if self.joy & JUMP else go + "J"
                jumped.append(1)
                self.log.append(f"off the lift at tick {self.n}: ({self.x}, {self.y}), camera ({self.cam}, {self.cy})")
            return go if self.st else self.go_to(t, x, "punch")
        return leg

    def to_boss(self, how):
        return lambda t: None if self.ed else self.go_to(t, 3000, how)

    def fight(self, t):
        if self.st and not (self.st == 1 and self.y == 480 and abs(self.x - 288) < 16):                      # (on lift 6 at its top: a tick's fall there is the port's: iface.md)
            return ""
        a = self.aim_at(110)
        if a:
            return self.shoot(t, a[0])
        live = [k for k in (1, 0) if len(self.robots) == 2 and not self.robots[k].die]                      # ($2C first)
        if not live:
            return self.go_to(t, 512, "punch") or ""
        b, right = self.robots[live[0]], live[0] == 1
        s = -1 if b.face else 1
        boxes = self.heads[min((max(b.f, 1) - 1) & 3, 2)]
        for keys, dx, dy, mx, my in AIMS:
            for k in range(13):
                x, y = self.x + dx + mx * k - b.x, self.y + dy + my * k - b.y
                if any(abs(x - s * p) <= hw and abs(y - q) <= hh for p, q, hw, hh in boxes):
                    return self.shoot(t, keys)
        want = max(272, min(752, b.x + (66 if right else -66)))
        if abs(self.x - want) > 5:
            return "R" if self.x < want else "L"
        if (self.aim < 4) != (b.x > self.x):
            return "R" if b.x > self.x else "L"
        return ""

    def die(self, what=None):
        """the next loss kills him; the clock after 400 ticks without one; then 150 ticks of the new life"""
        def leg(t):
            m, s = self.m, self.seen
            if s["back"]:
                s["back"] += 1
                return None if s["back"] > 150 else ""
            if s["dying"]:
                if self.st != 6 and not m.peek("flow"):
                    s["back"], self.fill = 1, True
                    self.back = (self.x, self.y, self.cam, self.cy)
                    self.log.append(f"back at tick {self.n}: ({self.x}, {self.y}), camera ({self.cam}, {self.cy}), {m.peek('lives')} lives, riding {int(self.riding)}, TIME {m.peek('t_min')}:{m.peek('t_sec'):02x}")
                return ""
            self.fill = False
            s["wait"] += 1
            if self.st == 6:
                s["dying"] = 1
                self.died = (self.x, self.y, self.cam, self.cy)
                self.log.append(f"dies at tick {self.n}: ({self.x}, {self.y}), camera ({self.cam}, {self.cy}), after {s['wait']} ticks there")
                return ""
            if m.peek("r_energy") and what != "time":
                m.poke("r_energy", 1)
            if what == "time" and s["wait"] == 1 or s["wait"] == 400:
                if what != "time":
                    self.log.append(f"nobody has killed him in 400 ticks at ({self.x}, {self.y}): the clock does")
                self.fill = True
                m.poke("t_min", 0)
                m.poke("t_sec", 1)
            if s["wait"] > 1000:
                self.bad = True
                return None
            return ""
        return leg

    def way(self, mode):
        up = lambda how, a=1, b=6: [self.lift(n, "U", how) for n in range(a, b + 1)]                     # noqa: E731
        return {
            "clear": lambda: up("shoot") + [self.to_boss("shoot"), self.fight],
            "quiet": lambda: up("punch") + [self.to_boss("punch"), self.stand(self.hold)],
            "idle": lambda: [lambda t: ""],
            "lifts": lambda: [self.to(272), self.stand(20), self.to(752), self.lift(1, "U", "punch", 1190), self.stand(20), self.lift(1, "D"), self.stand(20), self.lift(1, "U", "punch", 1170), self.jump_off("L", 690),
                              self.stand(60), self.lift(1), self.stand(20), self.lift(1, "D", "punch", 1190), self.stand(60), self.lift(1, "D"), self.lift(1), self.to(650), self.lift(1, "D"), self.to(640),
                              self.stand(60), self.lift(1), self.lift(2, "U", "punch", 1070), self.stand(100), self.lift(2, "D"), self.lift(2), self.to(400), self.lift(2, "D"), self.lift(2), self.lift(3), self.lift(4),
                              self.lift(5), self.lift(6), self.to(330)],
            "back": lambda: up("punch") + [self.to_boss("punch"), self.stand(100), self.lift(6, "D"), self.stand(60), self.to(480), self.stand(60), self.lift(6), self.stand(60), self.fight],
            "die_hall": lambda: [self.to(440), self.die()],
            "die_spikes": lambda: [self.to(551), self.die()],
            "die_lift": lambda: [self.lift(1), self.lift(2, "U", "punch", 1080), self.die(), self.lift(2), self.to(400)],
            "die_laser": lambda: [self.lift(1), self.to(599), self.die()],
            "die_bomb": lambda: [self.lift(1), self.to(440), self.die()],
            "die_boss": lambda: up("punch") + [self.to_boss("punch"), self.stand(160), self.die()],
            "die_time": lambda: [self.lift(1), self.to(660), self.die("time")],
        }[mode]()

    def step(self):
        while self.leg < len(self.legs):
            k = self.legs[self.leg](self.n)
            if k is not None:
                return k
            self.log.append(f"leg {self.leg + 1} ends at tick {self.n}: ({self.x}, {self.y})")
            self.leg, self.leg_t = self.leg + 1, self.n
        return None

    def play(self, limit=12000):
        """from the round's text to the course's end; True: it came to it"""
        m, over = self.m, False
        m.stop_at("tk_go")
        t0, still, was = m.t, 0, None
        while self.n < limit:
            if m.run(12.0) is None:
                self.log.append(f"no tick for 12 s after tick {self.n} at {m.t - t0:.1f} s: flow {m.peek('flow')}, map {m.peek('st_map')}, front {m.peek('front_mode')}")
                break
            if m.peek("st_map") != 6:
                self.log.append(f"map {m.peek('st_map')} at tick {self.n}")
                break
            self.n += 1
            self.read()
            if self.n in self.shots and self.out:
                png(self.out / f"{self.mode}_{self.n:05d}.png", m.picture())
            if self.fill and self.st != 6:
                m.poke("r_energy", m.peek("r_emax"))
                if self.mode != "die_time" and not self.seen["wait"]:
                    m.poke("t_min", 4)                                      # (as MAME's pilot: the clock is not what is tried)
            moved = self.x != self.last_x
            self.stuck = 0 if moved or self.st else self.stuck + self.moving
            self.last_x = self.x
            still = still + 1 if (self.x, self.y, self.leg) == was else 0
            was = (self.x, self.y, self.leg)
            if still > 900 and self.mode not in ("idle", "quiet") and not self.ed:
                self.log.append(f"he does not come on: tick {self.n}, leg {self.leg + 1}, ({self.x}, {self.y}), camera ({self.cam}, {self.cy})")
                break
            if self.ed != self.seen["ed"]:
                self.seen["ed"] = self.ed
                self.log.append(f"phase {self.ed} at tick {self.n}: ({self.x}, {self.y}), camera ({self.cam}, {self.cy}), TIME {m.peek('t_min')}:{m.peek('t_sec'):02x}")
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
    ap.add_argument("--hold", type=int, default=1500)
    ap.add_argument("--shots", type=lambda x: [int(k) for k in x.split(",")], default=[])
    ap.add_argument("--after", type=float, default=60.0)
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    b, bad = Build(a.prefix), 0
    if a.out:
        a.out.mkdir(parents=True, exist_ok=True)
    for mode in a.modes:
        m = Machine(b, a.opl, noise=a.noise)
        m.run(until=8.0)
        enter(m, 8)
        c = Course8(m, mode, shots=a.shots, out=a.out, fill=mode != "idle", hold=a.hold)
        fault = ""
        try:
            over = c.play(limit=int(a.idle * 30) if mode == "idle" else 12000)
            if mode in ("clear", "back") and over:
                m.run(a.after)
        except RuntimeError as e:
            over, fault = False, str(e)
        fault = fault or m.notes()[:300]
        ok = (over or mode == "idle") and not fault and not c.bad
        bad += not ok
        print(f"{mode}: {'ok' if ok else 'FAULT'}: {c.n} ticks, {c.ticks_s if hasattr(c, 'ticks_s') else 0:.1f} a second, to ({c.x}, {c.y}); made: "
              + " ".join(f"{k:02X}x{v}" for k, v in sorted(c.types.items())) + (f"; {fault}" if fault else ""))
        for s in c.log:
            print("   " + s)
        if mode in ("clear", "back"):
            print(f"   {a.after:.0f} s after: map {m.peek('st_map')}, round {m.peek('st_round')}, front {m.peek('front_mode')}, flow {m.peek('flow')}, score {m.peek('score', 3):06x}")
    return bad


if __name__ == "__main__":
    sys.exit(main())
