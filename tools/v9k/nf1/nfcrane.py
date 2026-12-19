#!/usr/bin/env python3
"""nfcrane.py: map 3's crane tick by tick (section j of step nf1's survey; 2026-12-19): the arcade's, and the port's rules run beside it.

    nfcrane.py RUN [RUN ...]            the checks and the events of each run
    nfcrane.py --table RUN [FROM TO]    its ticks one by one (from the crane's coming: tick 0 is the tick that makes it)

The port's rules are msx/crane.asm's (cn_turn, cn_pivot, cr_pump, bl_tick), written out here number by number; the table of the
pendulum is the program's ($A496). Compared each tick with MAME's trace: the cab's x, the ball's place. The angle, the radius and the
speed are the model's: the trace does not hold them, but the ball's place is theirs. The links are the drawing's: their count and places
come from the sprites (links())."""
import collections
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nfcom import J  # noqa: E402

CY, OPDX, OPY = 431, -8, 407


class Crane:
    """msx/crane.asm's crane: kr_init, then one tick() a logic tick. 8.8 numbers as the Z80 keeps them."""

    def __init__(self):
        p = J.prog()
        self.sin = [int.from_bytes(p[0xA496 + 2 * i:0xA498 + 2 * i], "big") for i in range(65)]
        self.x, self.vx, self.st, self.pump = 1855 << 8, -0x280, 1, 0
        self.f39, self.f3b, self.f3c, self.age = 0, 1, 0, 0
        self.ang, self.spd, self.r, self.px, self.py = 64 << 8, 0x280, 88, 1816, 320 - 136
        self.bx, self.by, self.side, self.bage, self.snd = 1816, 320, 0, 0, []

    def turn(self):
        if self.age == 1:
            return
        x = self.x >> 8
        if self.st == 1:
            if x < 1631:
                self.st, self.vx = 2, -self.vx
        elif x >= 1769:
            self.st, self.pump, self.vx = 1, 1, -0x200

    def swing(self):
        if not self.pump:
            return
        a = (self.ang >> 8) & 255
        if not self.f39:
            if self.spd >= 0 and a >= 64:
                if self.f3c:
                    self.f3b = self.f3b + 1 if self.f3b < 4 else 1
                if self.spd >= 0x280:
                    self.spd, self.f3c = 0x200, 1
                self.spd += 0xC0
                self.f39 = 1
        elif self.spd < 0 and a < 64:
            self.f39 = 0
            return
        if a < 64 or self.f3b == 1:
            return
        if self.spd >= 0:
            if self.r < 136 and not self.age & 1:
                if self.r == 96:
                    self.snd.append("$1B")
                self.r += 8
        elif self.r != 88 and self.age & 1:
            self.r -= 8

    def ball(self):
        self.bage += 1
        a = (self.ang >> 8) & 255
        if a >= 64:
            self.spd -= 0x28
            if not self.side & 1:
                self.side = 1
                self.snd.append("$1C")
        else:
            self.spd += 0x28
            if not self.side & 2:
                self.side = 2
                self.snd.append("$1C")
        self.ang = (self.ang + self.spd) & 0xFFFF
        a = self.ang >> 8
        d6 = a if a < 64 else 128 - a
        h = self.r * self.sin[64 - d6]
        self.bx = self.px + (h >> 8 if a < 64 else -((h + 255) >> 8))
        self.by = self.py + (self.r * self.sin[d6] >> 8)

    def tick(self, alive=True):
        self.snd = []
        self.age += 1
        if alive:
            self.turn()
        if self.bage:
            self.px, self.py = (self.x >> 8) + (self.vx >> 8) - 36, CY - 102
        self.swing()
        self.ball()
        if alive:
            self.x += self.vx


def seen(q):
    """The crane's parts in a tick of the trace: the cab, the ball, the operator (a $01 v5, or what he became)."""
    o = q["objs"]
    cab = next((v for v in o.values() if v["type"] == 0x16), None)
    ball = next((v for v in o.values() if v["type"] == 0x14), None)
    op = next((v for v in o.values() if v["type"] == 0x01 and v["v"] == 5), None)
    return cab, ball, op


def sounds(name):
    out = collections.defaultdict(list)
    for ln in open(J.RUNS / name / "timeline.txt"):
        p = ln.rstrip("\n").split("\t")
        if len(p) >= 5 and p[3] in ("sound", "fired"):
            out[int(p[0])].append(p[4])
    return out


def walk(name):
    """(the tick the crane is made in, [(tick from there, trace, model or None)])."""
    tr = J.Run(name).trace
    t0 = next((t for t in sorted(tr) if seen(tr[t])[0]), None)
    if t0 is None:
        return None, []
    m, out = Crane(), []
    t = t0
    import copy
    while t in tr:
        cab = seen(tr[t])[0]
        if t > t0:
            m.tick(alive=bool(cab) and not dying(tr, t))
        out.append((t - t0, tr[t], copy.copy(m)))
        t += 1
    return t0, out


def dying(tr, t):
    c = seen(tr[t])[0]
    return bool(c and c["dying"])


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    if argv[1] == "--table":
        name = argv[2]
        a, b = (int(argv[3]), int(argv[4])) if len(argv) > 4 else (0, 10 ** 6)
        t0, w = walk(name)
        snd = sounds(name)
        print(f"# {name}: tick 0 = the run's tick {t0}; the cab at y {CY}; the pivot (cab x - 36 + its speed's pixels, {CY - 102}); st: 1 runs left, 2 right")
        print("tick | cab x | speed | st | angle | angle's speed | radius | ball | operator: act frame | cab's energy | sounds (the cab's, the ball's, the operator's)")
        for k, q, m in w:
            cab, ball, op = seen(q)
            if not a <= k <= b or cab is None:
                continue
            s = [x.split()[0] for x in snd.get(t0 + k, ()) if re.match(r"\$(1B|1C|4D|10|0F|25|49|48|0B|1D)\b", x)]
            print(f"{k} | {cab['x']} | {m.vx / 256:+.1f} | {m.st} | {m.ang / 256:.2f} | {m.spd / 256:+.3f} | {m.r} | "
                  f"{(str(ball['x']) + ', ' + str(ball['y'])) if ball else 'gone'} | {(op['act'] + ' ' + str(op['frame'])) if op else 'gone'} | "
                  f"{cab['energy']} | {' '.join(s)}")
        return
    for name in argv[1:]:
        t0, w = walk(name)
        if t0 is None:
            print(f"{name}: no crane")
            continue
        bad, n, sb, sn = [], 0, [], 0
        snd = sounds(name)
        ev = []
        was = None
        for k, q, m in w:
            cab, ball, op = seen(q)
            if cab and not cab["dying"]:
                n += 1
                if cab["x"] != m.x >> 8 or (ball and (ball["x"], ball["y"]) != (m.bx, m.by)):
                    bad.append((k, (cab["x"], m.x >> 8), (ball and (ball["x"], ball["y"]), (m.bx, m.by))))
                real = sorted(x.split()[0] for x in snd.get(t0 + k, ()) if x.split()[0] in ("$1B", "$1C"))
                if real != sorted(m.snd):
                    sb.append((k, real, m.snd))
                sn += len(real)
            st = (bool(cab), bool(cab and cab["dying"]), bool(ball), bool(op), bool(op and op["dying"]))
            if st != was:
                ev.append((k, st))
                was = st
        print(f"{name}: made at tick {t0}; alive {n} ticks: the cab's x and the ball's place as msx/crane.asm's rules in {n - len(bad)}"
              + (f", other in {len(bad)}: first {bad[:3]}" if bad else "") + f"; $1B and $1C {sn}, at other ticks {len(sb)}" + (f": {sb[:3]}" if sb else ""))
        names = ("cab", "cab dying", "ball", "operator", "operator dying")
        for k, st in ev:
            print(f"   tick {k} ({t0 + k}): " + ", ".join(nm for nm, v in zip(names, st) if v))
        d = next((k for k, q, m in w if seen(q)[0] and seen(q)[0]["dying"]), None)
        if d is not None:
            ex, live = [], set()
            cx = seen(w[d][1])[0]["x"]
            for k, q, m in w[d:]:
                now = {s for s, o in q["objs"].items() if o["type"] == 0x0E}
                for s in sorted(now):
                    o = q["objs"][s]
                    if s not in live or o["frame"] == 1 and prev[s]["frame"] != 1:
                        ex.append((k - d, o["x"] - cx, o["y"] - CY))
                live, prev = now, {s: dict(q["objs"][s]) for s in now}
            print(f"   the cab's death at {d}, x {cx}: {len(ex)} explosions (ticks after, x - cab, y - {CY}): " + " ".join(f"{a},{b},{c}" for a, b, c in ex))
            print("   as msx/crane.asm's cr_die:", port_die() == ex, "" if port_die() == ex else f"(the port's: {' '.join(','.join(map(str, e)) for e in port_die())})")


def port_die():
    src = (J.REPO / "msx" / "crane.asm").read_text()
    body = re.search(r"\ncr_die:(.*?)\nCR_DIE_N", src, re.S)[1]
    nums = []
    for ln in body.split("\n"):
        ln = ln.split(";")[0]
        if "db" in ln:
            nums += [int(x.replace("&255", "")) for x in ln.split("db")[1].split(",")]
    return [tuple(nums[i:i + 3]) for i in range(0, len(nums), 3)]


if __name__ == "__main__":
    main(sys.argv)
