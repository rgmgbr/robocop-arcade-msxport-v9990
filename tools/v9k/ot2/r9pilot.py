#!/usr/bin/env python3
"""r9pilot.py PREFIX MODE... [--opl 0|1] [--noise N] [--from8] [--shots T,T..] [--out DIR] (ot2, 2026-12-23): round 9, the OMNI tower (the code's map 7), played by keys in the small machine
(tools/v9k/sim): the walks of tools/mamewalk_map7.lua (step ot1's MAME pilot) on the port's RAM, a decision a tick (at tk_go). A course takes some seconds.

MODE: clear (shooting, up all seven lifts, ED-209 destroyed, the kidnapper shot in the only ticks in which he can be, the talk, then what comes after it, to the front or the name entry), quiet (the same way,
a punch only at what blocks him; --hold ticks at the boss point), idle (no key, --idle seconds), lifts (halfway, down, up again; off one by a jump, called down from below; the long one
with a stop on its way, let go between two floors, and down again as far as it goes), back (on the top row to the camera's x 500, back, down lifts 7 and 6, up again, then as clear), die_foot, die_lift (on lift 2 between two floors), die_long (on
the long lift), die_laser, die_spike, die_row (on the top row), die_missile (in the fight, far from ED-209), die_run (on the way to the row's end), die_kid (in the rescue), die_time, die_time_fight, die_time_rescue: his energy is filled up to the place, then his next loss
kills him (die_time: the clock at 0:01); after 400 ticks without one the clock does it; then 150 ticks of the new life. over: he dies on the foot three times: GAME OVER, the name entry or the front.
f5_foot, f5_lift, f5_long, f5_row, f5_lock (the boss point's tick), f5_fight, f5_dying ($25's explosions), f5_run, f5_kid, f5_talk: on a cheat build, F5 at that moment. After the round's end a new game by START.
What a course came to is told; an error of the program, a note or a stop is a fault. As a module: play(machine, mode, ...) -> Course."""
import argparse
import collections
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "oc2"), str(HERE.parent / "om2"), str(HERE.parent / "sim")]
from machine import Build, Machine, clear, enter, png  # noqa: E402
from r7pilot import AIMS, KEYS, Course  # noqa: E402
from r8pilot import Course8  # noqa: E402

LIFT = ((480, 1760, 1648), (288, 1648, 1520), (480, 1520, 1392), (288, 1392, 1264), (384, 1264, 752), (480, 752, 624), (288, 624, 480))   # x, his y at the foot, at the top; the fifth stops at 1136, 1008, 880
FLOORS = (1760, 1648, 1520, 1392, 1264, 1136, 1008, 880, 752, 624, 480)
ED = collections.namedtuple("ED", "x y f face act hp die")
KID = collections.namedtuple("KID", "x act f face end px")


def rules(b):
    """(ot5) the labels of FAR58, the rules of the round's end (msx/v9k/v9ed9.asm): its label file has the number of its place among the far banks, less than 58 while a branch lacks one before it"""
    return next(d for n in range(58, 54, -1) if Path(f"{b.prefix}.far{n}.labels").exists() for d in [b.far(n)] if "x9_tick" in d)


def score(m):
    return int("".join(f"{m.peek(m.b.g['score'] + i):02x}" for i in range(3))) * 100


def from8(m, log):
    """into round 9 by round 8's end (F5 on a cheat build, else its clear asked for): what he brings along, and the times of the way"""
    enter(m, 8)
    m.stop_at("tk_go", fn=lambda q: q.peek("st_map") == 6 and q.peek("cr_tk") > 40)
    m.run(60.0)
    m.go_on("tk_go")
    m.poke("score", 0, 0x12, 0x34)
    m.poke("lives", 2)
    m.poke("r_energy", 23)
    had = (score(m), m.peek("lives"), m.peek("r_energy"))
    if m.b.g.get("CHEAT"):
        m.key(7, 1, True)
        m.run(0.15)
        m.key(7, 1, False)
    else:
        clear(m)
    t0 = m.t
    m.stop_at("tk_go", fn=lambda q: q.peek("st_map") == 7 and q.peek("r_energy"))
    came = m.run(90.0) is not None
    m.go_on("tk_go")
    has = (score(m), m.peek("lives"), m.peek("r_energy"))
    log.append(f"round 8's end: score, lives, energy {had}; round 9's first tick {m.t - t0:.1f} s later: {has}")
    return came and has[1:] == had[1:] and has[0] >= had[0]


class Course9(Course8):
    MAP = 7

    def __init__(self, m, mode, fill=True, shots=(), out=None, hold=1500):
        Course.__init__(self, m, mode, fill, shots, out)
        self.hold, self.leg, self.leg_t, self.ended, self.g_ed = hold, 0, 0, False, 0
        self.f55 = f = m.b.far(55)
        self.legs = self.way(mode)
        b = m.b.rom[m.b.g["FAR58_BANK"] * 8192 + rules(m.b)["e5_bhd"] - 0xA000:][:24]
        self.heads = [[tuple(v - 256 * (v > 127) for v in b[8 * k + 4 * j:8 * k + 4 * j + 2]) + tuple(b[8 * k + 4 * j + 2:8 * k + 4 * j + 4]) for j in (0, 1)] for k in range(3)]

    def read(self):
        Course.read(self)
        m, f = self.m, self.f55
        self.cy, self.riding, self.boss = self.w("cam_y"), bool(m.peek("r_f236") & 0x10), None
        self.on5 = m.peek(f["e5_on"]) if self.ed else 0
        self.e5 = self.kid = None
        self.flying = 0
        if self.ed:
            if 2 <= self.on5 <= 3:
                self.e5 = ED(self.w(f["e5_x"]), self.w(f["e5_y"]), *(m.peek(f[k]) for k in ("e5_f", "e5_face", "e5_act", "e5_hp", "e5_die")))
                self.flying = sum(m.peek(f["M26"] + k * 20) > 0 for k in range(3))
            self.kid = KID(self.w(f["k7_x"]), *(m.peek(f[k]) for k in ("k7_act", "k7_f", "k7_face", "k7_end")), self.w(f["k8_x"]))

        if self.mode in ("die_kid", "die_run", "die_time_rescue") and self.on5 >= 3 and self.kid.act < 9 and not m.peek("t_run"):
            m.poke("t_run", 1)                                              # (the arcade's clock runs on to the kidnapper's end, and with it he shoots: step ot5's rule, not in yet)
            self.log.append(f"the clock had stopped at tick {self.n}: set going")
        # the picture's part (msx/v9k/v9part9.asm) and the camera: 0 with the camera at the shaft alone, 1 on the row up to 511, 2 with the camera at 515 alone, 3 to the end
        part, shown = m.peek(f["m9_ask"]), m.peek(f["m9_shown"])
        if (part, shown) != self.seen["part"]:
            self.seen["part"] = (part, shown)
            if part == shown:
                self.log.append(f"part {part} at tick {self.n}: ({self.x}, {self.y}), camera ({self.cam}, {self.cy}), tick {self.g_ed} from ED-209's death" if part == 3 else
                                f"part {part} at tick {self.n}: ({self.x}, {self.y}), camera ({self.cam}, {self.cy})")
        wrong = (part == 0 and self.cam > 256 + 16 or part and self.cy != 256 or part == 1 and self.cam > 511 or part == 2 and self.cam != 515 or shown == 2 and part == 3 and self.cam != 515
                 or part == 3 and shown != 3 and self.cam != 515)
        if wrong and not self.seen["wrong"]:
            self.seen["wrong"], self.bad = 1, True
            self.log.append(f"WRONG: part {part}, shown {shown}, camera ({self.cam}, {self.cy}) at tick {self.n}")
        self.g_ed += bool(self.e5 and not self.e5.hp or self.on5 >= 3)
        if self.cam != self.seen["cam"] and self.on5 >= 3 and not self.seen["run"]:
            self.seen["run"] = 1
            self.log.append(f"the camera's first step at tick {self.n}, {self.g_ed} from ED-209's death")
        self.seen["cam"] = self.cam

    def floor(self):
        return next((i for i, y in enumerate(FLOORS) if self.y > y - 56), len(FLOORS) - 1)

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

    def fight(self, t):
        """ED-209, then on to the right; None: it is gone and the camera stands at the row's end"""
        if self.on5 >= 4 and self.cam >= 768:
            self.log.append(f"the row's end at tick {self.n}: ({self.x}, {self.y}), camera ({self.cam}, {self.cy}), TIME {self.m.peek('t_min')}:{self.m.peek('t_sec'):02x}")
            return None
        if self.st:
            return ""
        if self.on5 != self.seen["on5"]:
            self.seen["on5"] = self.on5
            self.log.append(f"ED-209 {self.on5} at tick {self.n}: ({self.x}, {self.y}), camera ({self.cam}, {self.cy})")
        a = self.aim_at(110)
        if a:
            return self.shoot(t, a[0])
        b = self.e5
        if not b or b.die:
            return (self.go_to(t, 930, "punch") if self.on5 >= 3 else "") or ""     # (the camera ends where he stands 138 px from its left edge)
        s = -1 if b.face else 1
        boxes = self.heads[min((max(b.f, 1) - 1) & 3, 2)]
        for keys, dx, dy, mx, my in AIMS:
            for k in range(13):
                x, y = self.x + dx + mx * k - b.x, self.y + dy + my * k - b.y
                if any(abs(x - s * p) <= hw and abs(y - q) <= hh for p, q, hw, hh in boxes):
                    return self.shoot(t, keys)
        want = max(self.cam + 24, min(self.cam + 232, b.x + (66 if self.x > b.x else -66)))
        if abs(self.x - want) > 5:
            return "R" if self.x < want else "L"
        if (self.aim < 4) != (b.x > self.x):
            return "R" if b.x > self.x else "L"
        return ""

    def fight_till(self, done):
        return lambda t: None if done() else self.fight(t) or ""

    def rescue_till(self, done):
        return lambda t: None if done() else self.rescue(t) or ""

    def rescue(self, t):
        """the kidnapper shot while he kneels out (action 8); None: the round is over"""
        k = self.kid
        if (k.act, k.end) != self.seen["kid"]:
            self.seen["kid"] = (k.act, k.end)
            if k.act > 7 or k.act < 5:
                self.log.append(f"the kidnapper {k.act}, the end's state {k.end} at tick {self.n}: he {k.x}, the president {k.px}, RoboCop {self.x}, camera {self.cam}, TIME {self.m.peek('t_min')}:{self.m.peek('t_sec'):02x}")
        if self.st or k.act >= 9:
            return ""
        if abs(self.x - 888) > (10 if self.seen["there"] else 3):
            return self.go_to(t, 888, "walk") or ""
        self.seen["there"] = 1
        if self.aim >= 4:
            return "R"
        return ("A" if t % 4 < 2 else "") if k.act == 8 else ""

    def again(self):
        """the next death is another"""
        def leg(t):
            self.seen["back"] = self.seen["dying"] = self.seen["wait"] = 0
            self.fill = True
            return None
        return leg

    def f5(self):
        """the cheat build's key, for three ticks; then nothing till the round is over"""
        def leg(t):
            self.seen["f5"] += 1
            if self.seen["f5"] == 1:
                self.log.append(f"F5 at tick {self.n}: ({self.x}, {self.y}), camera ({self.cam}, {self.cy}), state {self.st}, part {self.m.peek(self.f55['m9_ask'])}")
            self.m.key(7, 1, self.seen["f5"] < 4)
            if self.seen["f5"] > 200:
                self.bad = True
                return None
            return ""
        return leg

    def way(self, mode):
        up = lambda how, a=1, b=7: [self.lift(n, "U", how) for n in range(a, b + 1)]                     # noqa: E731
        row = lambda x, how="punch": self.to(x, how)                                                     # noqa: E731
        boss = lambda how: [self.to_boss(how)]                                                           # noqa: E731
        return {
            "clear": lambda: up("shoot") + boss("shoot") + [self.fight, self.rescue],
            "quiet": lambda: up("punch") + boss("punch") + [self.stand(self.hold)],
            "idle": lambda: [lambda t: ""],
            "lifts": lambda: [self.lift(1, "U", "punch", 1700), self.stand(20), self.lift(1, "D"), self.stand(20), self.lift(1), self.stand(20), self.lift(1, "D", "punch", 1700), self.stand(60), self.lift(1, "D"), self.lift(1),
                              self.lift(2, "U", "punch", 1580), self.stand(60), self.jump_off("R", 360), self.stand(60), self.lift(2, "U", "punch", 1560), self.stand(20), self.lift(2, "D"), self.lift(2), self.lift(3),
                              self.lift(4), self.lift(5, "U", "punch", 1200), self.stand(60), self.lift(5, "D"), self.lift(5, "U", "punch", 1136), self.stand(60), self.lift(5, "U", "punch", 1080), self.stand(60),
                              self.lift(5, "D", "punch", 1136), self.stand(60), self.lift(5, "U", "punch", 880), self.lift(5), self.lift(5, "D", "punch", 880), self.stand(90, "D"), self.lift(5), self.lift(6), self.lift(7), self.to(420)],
            "back": lambda: up("punch") + [row(630), self.stand(30), row(300), self.lift(7, "D"), self.lift(6, "D"), self.stand(30), self.lift(6), self.lift(7)] + boss("shoot") + [self.fight, self.rescue],
            "die_foot": lambda: [self.to(400), self.die()],
            "f5_foot": lambda: [self.stand(3), self.f5()],
            "f5_lift": lambda: [self.lift(1), self.lift(2, "U", "punch", 1580), self.f5()],
            "f5_long": lambda: up("punch", 1, 4) + [self.lift(5, "U", "punch", 1072), self.f5()],
            "f5_row": lambda: up("punch") + [self.to(420), self.f5()],
            "f5_lock": lambda: up("punch") + boss("punch") + [self.f5()],
            "f5_fight": lambda: up("punch") + boss("punch") + [self.stand(300), self.f5()],
            "f5_dying": lambda: up("punch") + boss("punch") + [self.fight_till(lambda: self.e5 and self.e5.die), self.stand(40), self.f5()],
            "f5_run": lambda: up("punch") + boss("punch") + [self.fight_till(lambda: self.on5 >= 4 and self.cam > 560), self.f5()],
            "f5_kid": lambda: up("punch") + boss("punch") + [self.fight, self.to(850, "walk"), self.stand(100), self.f5()],
            "f5_talk": lambda: up("punch") + boss("punch") + [self.fight, self.rescue_till(lambda: self.kid.end == 6), self.stand(120), self.f5()],
            "over": lambda: [self.to(400), self.die(), self.again(), self.die(), self.again(), self.die()],
            "die_lift": lambda: [self.lift(1), self.lift(2, "U", "punch", 1580), self.die(), self.lift(2), self.to(400)],
            "die_long": lambda: up("punch", 1, 4) + [self.lift(5, "U", "punch", 1072), self.die(), self.lift(5), self.to(420)],
            "die_laser": lambda: [self.lift(1), self.to(392), self.die()],
            "die_spike": lambda: up("punch", 1, 4) + [self.to(343), self.die()],
            "die_row": lambda: up("punch") + [self.to(560), self.die(), self.to(700)],
            "die_run": lambda: up("punch") + boss("punch") + [self.fight_till(lambda: self.on5 >= 4 and self.cam > 600), self.die("time"), self.fight],
            "die_missile": lambda: up("punch") + boss("punch") + [self.to(560), self.stand(240), self.die()],
            "die_kid": lambda: up("punch") + boss("punch") + [self.fight, self.to(850, "walk"), self.stand(6, "R"), self.die()],
            "die_time": lambda: [self.lift(1), self.to(330), self.die("time")],
            "die_time_fight": lambda: up("punch") + boss("punch") + [self.stand(200), self.die("time")],
            "die_time_rescue": lambda: up("punch") + boss("punch") + [self.fight, self.to(850, "walk"), self.die("time")],
        }[mode]()

    def play(self, limit=14000):
        """from the round's text to the course's end; True: it came to it"""
        m, over = self.m, False
        m.stop_at("tk_go")
        out = m.b.far(54)["r4_end"]                                         # (the way out: msx/v9k/v9map7.asm)
        m.stop_at(out, m.b.g["FAR54_BANK"])
        t0, still, was = m.t, 0, None
        while self.n < limit:
            pc = m.run(16.0)
            if pc == out:
                self.log.append(f"the round is over after tick {self.n} at {m.t - t0:.1f} s: score {score(m)}, {m.peek('lives')} lives, energy {m.peek('r_energy')}, TIME {m.peek('t_min')}:{m.peek('t_sec'):02x}")
                self.ended = over = True
                break
            if pc is None and self.mode == "over" and self.seen["dying"] and not m.peek("st_map"):
                self.log.append(f"the game is over after tick {self.n}")
                self.ended = over = True
                break
            if pc is None:
                self.log.append(f"no tick for 16 s after tick {self.n} at {m.t - t0:.1f} s: flow {m.peek('flow')}, map {m.peek('st_map')}, front {m.peek('front_mode')}")
                break
            if m.peek("st_map") != self.MAP:
                self.log.append(f"map {m.peek('st_map')} at tick {self.n}")
                break
            self.n += 1
            self.read()
            if self.n in self.shots and self.out:
                png(self.out / f"{self.mode}_{self.n:05d}.png", m.picture())
            if self.fill and self.st != 6:
                m.poke("r_energy", m.peek("r_emax"))
                if not self.mode.startswith("die_time") and not self.seen["wait"]:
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
            keys = self.step()
            if keys is None:
                over = True
                break
            self.moving = any(k in keys for k in "RL")
            m.joystick(sum(KEYS[k] for k in keys))
        m.go_on("tk_go")
        m.go_on(out)
        m.joystick(0)
        self.ticks_s = self.n / max(m.t - t0, 1e-9)
        return over


def after(c, sec, out=None, name=""):
    """what comes after the round, a line at each change of the game's state; with OUT a picture each 2 s. The arcade's ending (step ote: st_map 0FFh) does not count into SEC"""
    m, last, end, k = c.m, None, c.m.t + sec, 0
    cap = end + 110
    while m.t < end:
        m.run(0.1)
        if m.peek("st_map") == 0xFF and m.t + sec < cap:
            end = m.t + sec
        s = tuple(m.peek(q) for q in ("st_map", "st_round", "flow", "front_mode", "V9_HOLD", "mus_q", "lives"))
        if s != last:
            c.log.append(f"{m.t - end + sec:6.1f} s after: map {s[0]}, round {s[1]}, flow {s[2]}, front {s[3]}, hold {s[4]}, tune asked {s[5]}, {s[6]} lives, score {score(m)}")
            last = s
        k += 1
        if out and k % 20 == 0:
            png(out / f"{name}_after{k // 10:03d}.png", m.picture())


def newgame(c, sec=15.0):
    """START in the front: round 1, whole"""
    m = c.m
    enter(m, 1)
    m.run(sec)
    k = tuple(m.peek(q) for q in ("st_map", "st_round", "lives", "r_energy", "cr_tk"))
    m.run(1.0)
    ok = k[:3] == (1, 1, 3) and m.peek("cr_tk") != k[4]
    c.log.append(f"START: map {k[0]}, round {k[1]}, {k[2]} lives, energy {k[3]}, score {score(m)}, " + ("it plays" if ok else "NO GAME"))
    c.bad |= not ok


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
    ap.add_argument("--from8", action="store_true")
    a = ap.parse_args()
    b, bad = Build(a.prefix), 0
    if a.out:
        a.out.mkdir(parents=True, exist_ok=True)
    for mode in a.modes:
        m = Machine(b, a.opl, noise=a.noise)
        m.run(until=8.0)
        way, brought = [], True
        if a.from8:
            brought = from8(m, way)
        else:
            enter(m, 9)
        c = Course9(m, mode, shots=a.shots, out=a.out, fill=mode != "idle", hold=a.hold)
        c.log, c.bad = way + c.log, not brought
        fault = ""
        try:
            over = c.play(limit=int(a.idle * 30) if mode == "idle" else 14000)
            if c.ended:
                after(c, a.after, a.out, mode)
                if a.after >= 40:
                    newgame(c)
        except RuntimeError as e:
            over, fault = False, str(e)
        fault = fault or m.notes()[:300]
        ok = (over or mode == "idle") and not fault and not c.bad
        bad += not ok
        print(f"{mode}: {'ok' if ok else 'FAULT'}: {c.n} ticks, {getattr(c, 'ticks_s', 0):.1f} a second, to ({getattr(c, 'x', 0)}, {getattr(c, 'y', 0)}); made: "
              + " ".join(f"{k:02X}x{v}" for k, v in sorted(c.types.items())) + (f"; {fault}" if fault else ""), flush=True)
        for s in c.log:
            print("   " + s)
    return bad


if __name__ == "__main__":
    sys.exit(main())
