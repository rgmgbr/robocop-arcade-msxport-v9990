#!/usr/bin/env python3
"""Round 1's ED-209 (step fx73): what hits it, what its body does to RoboCop, and his fist, by the arcade's own rules: the rules, MAME's recordings and the port's own code beside each other.

    python3 -I tools/v9k/fx73/edfight.py rule RUN ...            the rules (below) against the recordings, tick by tick
    python3 -I tools/v9k/fx73/edfight.py port PREFIX RUN ...     the port's code (a build's files, build/rom/game_v9k_test73_d4) against them
    python3 -I tools/v9k/fx73/edfight.py old RUN ...             what the boxes at 80 % of test ROM 72 and before would have made of the same ticks

RUN: a recording's folder (make walk with WALKPILOT=tools/v9k/fx73/edhits.lua: its trace.txt and raw.txt; the pilot's own lines, where it changed ED-209's energy, in run.log).

The rules (obj_step3 $4A40, obj_step4 $54F2, obj_step5 $560E, obj_2c $B606; REA, 2026-12-31), with each tick's own places, in this order:
  his shots   weapons 0 and 1: every one that meets its head's or its body's box ($D334 -> $D71A, by its frame, mirrored with it) is spent and costs it 1;
  his fist    (19, -45), half 11 x 12, crouched 34 up, none aiming up: within its boxes it makes his attack a punch ($FFB3C6 bit 2); punching (states 0 and 1) it costs 4, once a punch;
              standing beside it he does not reach it (its body ends a pixel above his fist): in a jump alone;
  its touch   ($CCD0 -> $D176, by its frame): not while he draws or holsters his gun, nor in his state 4, nor in the 24 ticks after another: it loses 1, he 10, and he is knocked back 32 px;
  beaten      from the tick after its energy's end on none of the three: it smokes and leaves."""
import collections
import re
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PROG = ROOT / "build/arcade/maincpu.bin"
TYPE = 0x2C
HIT_AT, TOUCH_AT, SHOT_AT = 0xD334, 0xCCD0, 0xCB0E
POSE = {(st, d): b for st in range(7) for d in range(9) for b in [(32, 24) if st == 1 else (20, 20) if d == 4 else (26, 26)]}                   # his body: how far up, half its height


class Arcade:
    """the boxes in the arcade's program"""

    def __init__(self, prog=PROG):
        self.p = Path(prog).read_bytes()
        by_frame = lambda t: [self.list(self.long(self.long(t + 4 * (TYPE - 1)) + 4 * f)) for f in range(8)]  # noqa: E731
        self.hit, self.touch = by_frame(HIT_AT), by_frame(TOUCH_AT)

    def long(self, a):
        return struct.unpack_from(">I", self.p, a)[0]

    def list(self, a):
        n, = struct.unpack_from(">h", self.p, a)
        return [struct.unpack_from(">4h", self.p, a + 2 + 8 * i) for i in range(n + 1)]

    def shot(self, weapon, way):
        return self.list(self.long(self.long(SHOT_AT + 4 * weapon) + 4 * way))


def over(a, b):
    return abs(a[0] - b[0]) < a[2] + b[2] and abs(a[1] - b[1]) < a[3] + b[3]


def body(r):
    up, h = POSE[r["st"], r["d"]]
    return r["x"], r["y"] - up, 4, h


def fist(r):
    return (r["x"] + (-19 if r["a"] & 4 else 19), r["y"] - (34 if r["d"] == 4 else 45), 11, 12) if r["a"] else None


def code(weapon, way):
    """the port's code of a shot of his by its weapon and its direction in 16 steps (0 up, 4 right): weapons 0 and 2 by his aim (msx/ram2.asm j_shot_kind3), weapons 1 and 3 by the direction"""
    return way + (16 if weapon == 1 else 48) if weapon & 1 else {0: 0, 2: 1, 4: 2, 12: 6, 14: 7}[way] + 4 * weapon


def at(e, boxes):
    """the boxes of ED-209's frame where it stands"""
    s = -1 if e["face"] else 1
    return [(e["x"] + s * dx, e["y"] + dy, w, h) for dx, dy, w, h in boxes[max(e["f"], 1) - 1]]


def rule(rom, e, r, shots):
    """a tick: E: x, y, f(rame), face, hp, cool, mark, sm(oke); R: x, y, st, d, a, fl, sc; SHOTS: (weapon, way, x, y) in the air. -> what is then: hp, cool, mark, which shots are spent, near, touch"""
    hp, cool, mark, spent, near, touch = e["hp"], e["cool"], e["mark"], [], False, False
    if e["sm"]:
        return dict(hp=0, cool=cool, mark=mark, spent=spent, near=near, touch=touch)
    hit = at(e, rom.hit)
    if hp:
        spent = [i for i, (wp, way, x, y) in enumerate(shots) if any(over((x + dx, y + dy, w, h), b) for dx, dy, w, h in rom.shot(wp, way) for b in hit)]
        hp = max(0, hp - len(spent))
    f = fist(r)
    if f:
        there = any(over(f, b) for b in hit)
        if r["fl"] & 2 and r["st"] < 2:
            if there and not mark:
                mark, hp = 1, max(0, hp - 4)
        else:
            mark, near = 0, there
    if not r["sc"] & 3 and r["st"] != 4:
        if cool:
            cool -= 1
        elif any(over(body(r), b) for b in at(e, rom.touch)):
            touch, cool, hp = True, 24, max(0, hp - 1)
    return dict(hp=hp, cool=cool, mark=mark, spent=spent, near=near, touch=touch)


class Run:
    """a recording: ticks with ED-209 in them and in the tick before: (n, what stood when obj_step2 began, RoboCop, the shots in the air, what MAME had at the tick's end)"""

    def __init__(self, d):
        d = Path(d)
        self.name, self.t = d.name, {}
        for ln in (d / "trace.txt").read_text().splitlines():
            if ln.startswith("T "):
                p = ln.split(" | ")
                r = p[2].split()
                h = next((q for q in p if q.startswith("H ")), "H ")[2:]
                self.t[int(p[0].split()[1])] = dict(x=int(r[1]), y=int(r[2]), st=int(r[4]), d=int(r[6]), a=int(r[8]), en=int(r[10].split("/")[0]), fl=int(r[18], 16), h=int(r[20], 16), ps=int(r[22], 16),
                                                    sc=int(r[24], 16), shots=[(int(q.split()[0]), int(q.split()[1]), int(q.split()[2]), bytes.fromhex(q.split()[3])) for q in h.split(";") if q.strip()])
        for ln in (d / "raw.txt").read_text().splitlines():
            if ln.startswith("T "):
                f = ln.split("|")
                m = re.search(r"\d+:(2c[0-9a-f]+)", f[2])
                self.t[int(f[0].split()[1])]["ed"] = bytes.fromhex(m[1]) if m else None
        log = (d / "run.log").read_text()
        self.poked = {int(m[1]): 22 for m in re.finditer(r"-> 22 after tick (\d+)", log)}
        self.poked.update({int(m[1]): 0 for m in re.finditer(r"energy 0 by the pilot after tick (\d+)", log)})

    @staticmethod
    def ed(b):
        w = lambda o: struct.unpack_from(">h", b, o)[0]  # noqa: E731
        return dict(x=w(2), y=w(6), f=b[0x12], face=b[0x14], hp=b[0x17], cool=b[0x36], mark=b[0x31] & 1, sm=b[0x43], fl=b[0x2B])

    def ticks(self):
        for n in sorted(self.t):
            r, q = self.t[n], self.t.get(n - 1)
            if not q or not r.get("ed") or not q.get("ed"):
                continue
            now, was = self.ed(r["ed"]), self.ed(q["ed"])
            e = dict(now, hp=self.poked.get(n - 1, was["hp"]), cool=was["cool"], mark=was["mark"])
            old = {s: b for s, _, _, b in q["shots"]}
            fly = [v for v in r["shots"] if not (v[0] in old and old[v[0]][0] & 1 and old[v[0]][2:6] == v[3][2:6])]                         # (a spent one stays three ticks more)
            yield n, e, r, [(b[1], b[10], x, y) for _, x, y, b in fly], dict(
                hp=now["hp"], cool=now["cool"], mark=now["mark"], spent=[i for i, v in enumerate(fly) if v[3][0] & 1], near=bool(r["h"] & 4), touch=now["cool"] == 24 and not was["cool"])


def compare(run, judge, show=8, say=print):
    """JUDGE(e, r, shots) -> what it makes of a tick, against MAME's: (ticks, what happened, {field: how many differ})"""
    seen, bad, n = collections.Counter(), collections.Counter(), 0
    for t, e, r, shots, want in run.ticks():
        got, n = judge(e, r, shots), n + 1
        for k, v in want.items():
            if k == "spent":                                                    # (one that ends on the ground is spent as well: told apart by its loss)
                if set(got[k]) - set(v):
                    bad[k] += 1
                    if bad[k] <= show:
                        say(f"  {run.name} {t}: shots spent: here {got[k]}, MAME {v}; {e}")
            elif got[k] != v and not (k in ("cool", "mark") and e["sm"]):        # (the pause and the punch's mark of a beaten one: read no more; MAME's pause goes to 0)
                bad[k] += 1
                if bad[k] <= show:
                    say(f"  {run.name} {t}: {k}: here {got[k]}, MAME {v}; {e}; his {[r[i] for i in 'x y st d a fl sc'.split()]}; shots {shots}")
        seen["shots"] += len(got["spent"])
        seen["punches"] += got["mark"] > e["mark"]
        seen["touches"] += got["touch"]
        seen["ticks within his fist's reach"] += got["near"]
        seen["ticks it smokes"] += bool(e["sm"])
    return n, seen, bad


class Port:
    """the port's own code: the game in the small machine (tools/v9k/sim), held where msx/ed209.asm ed_fight calls ed_hits, and run from there to ed_want, once for each tick given"""

    def __init__(self, prefix, build=None):
        sys.path[:0] = [str(ROOT / "tools/v9k/sim")]
        import machine
        self.b = build or machine.Build(prefix)
        self.g, self.f = self.b.g, self.b.far(1)
        self.m = m = machine.Machine(self.b)
        m.run(until=6)
        machine.enter(m, 1)
        end = m.t + 60
        while not m.peek("t_run") and m.t < end:
            m.run(0.05)
        far = self.b.rom[self.g["FAR_BANK"] * 8192:][:8192]
        call = bytes([0xCD, self.f["ed_hits"] & 255, self.f["ed_hits"] >> 8, 0xCD, self.f["ed_touch"] & 255, self.f["ed_touch"] >> 8])
        assert far.count(call) == 1, "ed_hits and ed_touch are not called one behind the other"
        self.start = 0xA000 + far.index(call)
        self.end = self.start + 6
        # any place of the fixed code where the main thread stands will do: the far bank is put in, and the stack stays
        tick = self.f["ed_tick"]
        m.stop_at(tick, self.g["FAR_BANK"])
        if m.run(20) != tick:
            raise RuntimeError("ed_tick does not come")
        m.go_on(tick)
        for a in (self.start, self.end):                                        # (both: the machine passes over the break point that it stopped at last)
            m.stop_at(a, self.g["FAR_BANK"])
        self.sp = m.L.m_get(m.m, 1)
        self.calls = 0

    def tick(self, e, r, shots, invul=0, knock=0, energy=40):
        m, f, g = self.m, self.f, self.g
        w = lambda v: (v & 255, v >> 8 & 255)  # noqa: E731
        for a, v in ((f["ex_x"], w(e["x"])), (f["ex_y"], w(e["y"])), (f["ex_f"], (max(e["f"], 1),)), (f["ex_face"], (e["face"],)), (f["ex_hp"], (e["hp"],)), (f["ex_cool"], (e["cool"],)),
                     (f["ex_op"], (e["mark"],)), (f["ex_sm"], (e["sm"],)), (f["ex_fl"], (0,)), (g["rx"], w(r["x"])), (g["ry"], w(r["y"])), (g["r_state"], (r["st"],)), (g["r_dir"], (r["d"],)),
                     (g["r_aim"], (r["a"],)), (g["r_f236"], (r["fl"],)), (g["r_seq"], (r["sc"],)), (g["r_invul"], (invul,)), (g["r_knock"], (knock,)), (g["r_kfrom"], (0, 0)), (g["r_energy"], (energy,)),
                     (g["close_any"], (0,)), (g["pk_f"], (0,)), (g["r_nshots"], (len(shots),))):
            m.poke(a, *v)
        for i in range(3):
            m.poke(g["shots"] + 8 * i, 0xFF)
        for i, (wp, way, x, y) in enumerate(shots):
            m.poke(g["shots"] + 8 * i, code(wp, way), 0, *w(x), 0, *w(y))
        m.L.m_set(m.m, 0, self.start)
        m.L.m_set(m.m, 1, self.sp)
        if m.run(1) != self.start or m.run(1) != self.end:
            raise RuntimeError("the port's code does not come back")
        self.calls += 1
        left = [m.peek(g["shots"] + 8 * i) != 0xFF for i in range(len(shots))]
        hp, cool = m.peek(f["ex_hp"]), m.peek(f["ex_cool"])
        return dict(hp=hp, cool=cool, mark=m.peek(f["ex_op"]), spent=[i for i, v in enumerate(left) if not v], near=bool(m.peek(g["close_any"])), touch=cool == 24 and e["cool"] == 0,
                    knock=m.peek(g["r_knock"]), kfrom=m.peek(g["r_kfrom"], 2), energy=m.peek(g["r_energy"]), flash=m.peek(f["ex_fl"]), spark=m.peek(g["pk_f"]), fly=m.peek(g["r_nshots"]))


def main(argv):
    if len(argv) < 2 or argv[0] not in ("rule", "port", "old"):
        print(__doc__)
        return 2
    how, rest = argv[0], argv[1:]
    rom = Arcade()
    if how == "port":
        p = Port(rest.pop(0))
        judge = p.tick
    elif how == "rule":
        judge = lambda e, r, s: rule(rom, e, r, s)  # noqa: E731
    else:
        sc = lambda v: int(v * 0.8 + (0.5 if v >= 0 else -0.5))  # noqa: E731
        small = Arcade()
        small.hit = [[(sc(dx), sc(rom.hit[0][i][1]) + sc(dy - rom.hit[0][i][1]), sc(w), sc(h)) for i, (dx, dy, w, h) in enumerate(q)] for q in rom.hit]
        small.touch = [[tuple(map(sc, v)) for v in rom.touch[0]]] * 8

        def judge(e, r, s):                                                     # (no punch, and a beaten one went on hurting him)
            g = rule(small, dict(e, sm=0, mark=1), r, s)
            return dict(g, near=False, mark=e["mark"])
    faults = 0
    for d in rest:
        run = Run(d)
        n, seen, bad = compare(run, judge, show=0 if how == "old" else 8)
        print(f"{run.name}: {n} ticks; {', '.join(f'{v} {k}' for k, v in seen.items())}; {'as MAME' if not bad else 'DIFFERS: ' + ', '.join(f'{k} {v} times' for k, v in bad.items())}")
        faults += sum(bad.values())
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
