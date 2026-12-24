#!/usr/bin/env python3
"""r9wait.py PREFIX (RUN | COURSE)... [--off] [--who] [--jobs N]  |  r9wait.py PREFIX --games N [--first K] [--jobs N]    (ot4, 2026-12-24)

What round 9's crowd gate (msx/v9k/v9gate9.inc) holds, on which floor and for how long, and a watch over it in the small machine, a look a tick.
    RUN     a run of MAME's (n9n ...): the port plays by its keys (tools/v9k/ot4/r9cmp.py, his place put right at every parting), and MAME's crowd in view at the same tick stands beside the port's
    COURSE  one of tools/v9k/ot2/r9pilot.py's (clear, quiet, lifts, back, idle; lifts:5:0 with noise 5 and no OPL4), or lives: the way up without a shot, a life lost on every floor
    --games N games by chance from the 9 key: a course whose keys are taken over again and again by others for a while, with an OPL4 or without, on slower processors, with and without his energy filled
    --off   everybody at once, as in the arcade; --who: each record that waited

By his floor: the ticks; those in which somebody waits whose floor is on the window, how many of them at once; the living people and robots in view, the port's and MAME's.
Faults (exit 1), looked for in every tick:
- a line with more than 16 sprites of the HUD, RoboCop, the floor's solids and the crowd, by the records' own rows (step ot3's), wherever the floors are on the window;
- who has waited stands inside the view when he comes, but at his door;
- somebody is lost: each record of a person that the climb has passed is on his way in the list, or has been made, once;
- somebody comes in from the boss's death on (RoboCop's state 5).
As a module: Watch(m) with .tick(n); told(...)."""
import collections
import os
import random
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
os.environ.setdefault("OT_RUNS", str(Path.home() / "msxports-work/v9k/ot1_runs/mame"))
os.environ["JY_RUNS"] = os.environ["OT_RUNS"]
for d in ("ot2", "ot3", "ot4", "oc3", "om3", "jy3", "sim"):
    sys.path.append(str(HERE.parent / d))
import numpy as np  # noqa: E402

FLOORS = (1759, 1647, 1519, 1391, 1263, 1135, 1007, 879, 751, 623, 479)
NAMES = "1F 2F 3F 4F 5F stop1 stop2 stop3 6F 7F row".split()
MEN, WHO = (0x01, 0x1D), (0x01, 0x1C, 0x1D)
SOLIDS = {0: (0, 503, 1511), 1: (1, 263, 1383), 2: (4, 263, 1255), 3: (7, 495, 1247), 4: (3, 495, 1255), 5: (7, 495, 863), 6: (3, 495, 871), 7: (7, 271, 735), 8: (3, 271, 743)}
HIS = ((-63, -33, 4), (-32, -22, 5), (-21, -16, 4), (-15, 0, 2))                    # (his widest pose by lines, without the gun's flash, which gives way)
ROWS = {}


def rows():
    """{(type, frame) or ("s", kind): ((first line from its y, last, sprites), ...)}: the records' own"""
    if not ROWS:
        import ot3_state
        import v9pic9
        d = v9pic9.Data()
        ot3_state.from_data(d)

        def of(no):
            v = np.zeros(260, int)
            for _, _, _, _, oy in d.rec(d.number(no)):
                v[oy + 112:oy + 128] += 1
            cut = np.flatnonzero(np.diff(np.concatenate([[0], v, [0]])))
            return tuple((int(a) - 112, int(b) - 113, int(v[a])) for a, b in zip(cut, cut[1:]) if v[a])
        for t, name, n in ((1, "TANK1", 16), (0x1D, "TANK8", 12), (0x1C, "T01", 12)):
            for f in range(1, n + 1):
                ROWS[t, f] = of(d.o["N9_" + name] + 2 * (f - 1))
        for f in range(1, 5):
            ROWS[2, f] = of(d.o["N9_T02"] + 6 * (f - 1))                                # (two sides, three colours)
        for k in (0, 1, 2, 3, 4, 7):
            ROWS["s", k] = of(d.o["N9_SOL"] + k)
    return ROWS


def floor(y):
    return min(range(len(FLOORS)), key=lambda i: abs(FLOORS[i] - y + (24 if i == 10 else 0)))


class Watch:
    """.T {tick: (his floor, those who wait whose floor is on the window, all who wait, the living in view, the fullest line)}, .R {record: [first tick, last, came]}, .B faults, .held {a fallen man
    who stays bent: ticks}, .early bodies gone before their time, .bodies, .stood the most men on a floor"""

    def __init__(self, m, gate=True):
        self.m, self.g, self.gate = m, m.b.g, gate
        self.T, self.R, self.B, self.recs = {}, {}, [], None
        self.was, self.wait, self.made, self.idx = {}, set(), 0, 0
        self.died, self.st = [], 0                                                          # the floors where he lost a life
        self.held, self.early, self.bodies, self.stood, self.E = collections.Counter(), 0, 0, collections.Counter(), []
        g = self.g
        self.at = [g["sl_blk"] + g["SL_LEN"]] + [g[a] + g["SL_LEN"] * i for a, n in (("XS7_A", "XS_N2"), ("XS_BB", "XS_N2B"), ("XS7_B", "XS_N7")) for i in range(g[n])]
        self.f = {k: g["en_" + k] - g["en_on"] for k in "type x y frame dead dstep dtick act".split()}

    def fault(self, n, s):
        if len(self.B) < 20:
            self.B.append(f"tick {n}: {s}")

    def tick(self, n):
        m, g, f = self.m, self.g, self.f
        if self.recs is None:
            at = m.peek("st_sbank") * 8192
            self.recs = [m.b.rom[at + 17 * k:at + 17 * k + 17] for k in range(m.peek("st_sn"))]
        cx, cy, y, ed, st = m.peek("cam_x", 2), m.peek("cam_y", 2), m.peek("ry", 2), m.peek("ED_PH"), m.peek("r_state")
        cx = (cx + 256) & 0xFFFF
        idx, k = m.peek("sp_idx"), m.peek("W7_N")
        now = [m.peek(g["W5_L"] + i) & 127 for i in range(k)]
        here = {}
        for i, a in enumerate(self.at):
            if m.peek(a):
                b = m.peek(a, g["SL_LEN"]).to_bytes(g["SL_LEN"], "little")
                w = lambda q: b[f[q]] | b[f[q] + 1] << 8                                                                          # noqa: E731
                here[i] = (b[f["type"]], w("x"), w("y"), b[f["frame"]], b[f["dead"]], b[f["dstep"]], b[f["dtick"]], b[f["act"]])
        if st == 6 and self.st != 6:
            self.died.append(NAMES[floor(y)])
        self.st = st
        # the lines
        if not ed:
            v = np.zeros(212 + 400, int)

            def put(rs, at):
                for a, b, c in rs:
                    v[max(0, at + a + 200):max(0, at + b + 201)] += c
            v[200:216] += 7
            v[216:232] += 6
            v[396:412] += 5
            put(HIS, y - cy - 36)
            for i, (kind, _, sy) in SOLIDS.items():
                if m.peek(g["H_BLK"] + g["SDO_ST"] + i):
                    put(rows()["s", kind], sy - cy - 36)
            for t, x, ey, fr, dead, _, _, act in here.values():
                if -400 < ey - cy < 700 and not (t == 0x1C and dead) and not (act == 0xFF and not dead and t == 1):
                    put(rows().get((t, fr), ()), ey - cy - 36)
            full = int(v[200:412].max())
            if full > 16 and self.gate:
                self.fault(n, f"{full} sprites on line {int(v[200:412].argmax())}, camera ({cx}, {cy}): {sorted(here.values())}")
        else:
            full = 0
        # who has come, and from where
        if idx < self.idx:                                                                  # (another life or round from a place before)
            self.made, self.was, self.wait = 0, {}, set()
            self.made = sum(1 for r in self.recs[:idx] if r[0] in WHO) - len(now) - sum(1 for q in here.values() if q[0] in WHO and not q[4])
        self.idx = idx
        born = [i for i, q in here.items() if q[0] in WHO and not q[4] and (i not in self.was or self.was[i][4])]
        self.made += len(born)
        due = sum(1 for r in self.recs[:idx] if r[0] in WHO)
        if due != self.made + len(now):
            self.fault(n, f"{due} records passed, {self.made} made, {len(now)} wait")
            self.made = due - len(now)
        for r in self.wait - set(now):
            self.R[r][2] = n
            q = self.recs[r]
            ry, line = q[8] | q[9] << 8, (q[8] | q[9] << 8) - cy - 36
            new = [here[i] for i in born if here[i][0] == q[0] and abs(here[i][2] - ry) < 8]
            if not new:
                self.fault(n, f"record {r} has left the list and is nowhere")
            elif q[13] != 0xFF and -12 <= line < 274 and all(cx - 4 < o[1] < cx + 260 for o in new):
                self.fault(n, f"record {r} comes in at {[(o[1], o[2]) for o in new]}, camera ({cx}, {cy})")
            if st == 5:
                self.fault(n, f"record {r} comes in after the end")
        for r in now:
            self.R.setdefault(r, [n, n, None])[1] = n
        self.wait = set(now)
        # the fallen
        for i, q in here.items():
            if q[0] in MEN and q[4]:
                want = q[5] + (9 if q[0] == 1 else 8)
                self.held[want] += want > q[3]
                if want > q[3]:
                    self.E.append(f"bent for want of room: tick {n}, ${q[0]:02X} ({q[1]}, {q[2]}), pose {q[3]} for {want}")
                self.bodies += want == 12 and q[6] == 16
        for i, q in self.was.items():
            if q[0] in MEN and q[4] and q[3] == 12 and q[6] > 1 and (i not in here or not here[i][4]):
                self.early += 1
                self.E.append(f"gone early: tick {n}, ${q[0]:02X} ({q[1]}, {q[2]}), {q[6]} ticks left, now {here.get(i)}, RoboCop's state {st}")
        self.was = here
        for fy in set(q[2] for q in here.values() if q[0] in WHO and not q[4]):
            self.stood[fy] = max(self.stood[fy], sum(1 for q in here.values() if q[0] in WHO and not q[4] and q[2] == fy))
        seen = [r for r in now if -13 <= (self.recs[r][8] | self.recs[r][9] << 8) - cy - 36 < 276]
        shown = sum(1 for q in here.values() if q[0] in WHO and not q[4] and q[7] != 0xFF and cx - 12 < q[1] < cx + 268 and 0 <= q[2] - cy - 36 < 236)
        self.T[n] = ("fight" if ed else NAMES[floor(y)], len(seen), len(now), shown, full)


def told(name, w, tr=None, who=True):
    out, by = [], collections.defaultdict(list)
    for n, r in w.T.items():
        if tr is None or n in tr:
            q = tr[n] if tr else None
            r = (*r, sum(1 for o in q["objs"].values() if o["type"] in WHO and o["energy"] and not o["dying"] and o["act"] != "ff" and q["cx"] - 12 < o["x"] < q["cx"] + 268 and 0 <= o["y"] - q["cy"] - 36 < 236) if q else 0)
            by[r[0]].append(r)
            by["all"].append(r)
    k = sum(len(v) for f, v in by.items() if f != "all")
    out.append(f"{name}: {k} ticks; {sum(1 for r in w.R.values())} records waited, {sum(1 for r in w.R.values() if r[2])} of them came; {w.bodies} bodies lay down, {w.early} gone early, "
               f"bent for want of room {sum(w.held.values())} ticks; the fullest line {max([r[4] for r in w.T.values()] or [0])}" + (f"; lives lost on {' '.join(w.died)}" if w.died else ""))
    for f in [f for f in (*NAMES, "fight", "all") if f in by]:
        r = by[f]
        s = [q[1] for q in r if q[1]]
        out.append(f"  {f:6s}{len(r):6d} ticks; somebody waits {len(s) / len(r):6.1%}, at once {sum(s) / max(1, len(s)):4.2f}, the most {max([*s, 0])}; in view {sum(q[3] for q in r) / len(r):5.2f}"
                   + (f", MAME {sum(q[5] for q in r) / len(r):5.2f}" if tr else ""))
    if who:
        for k in sorted(w.R):
            a, b, c = w.R[k]
            q = w.recs[k]
            out.append(f"  record {k}: ${q[0]:02X} of {NAMES[FLOORS.index(q[8] | q[9] << 8)]}, waits from tick {a} to {c or 'the end'} ({(c or b) - a} ticks)")
        out += ["  " + e for e in w.E[:1] + w.E[1:-1][::8] + w.E[1:][-1:]]
    return out + ["  FAULT: " + b for b in w.B]


def mame(prefix, run, gate=True):
    import r9cmp
    tr, box = r9cmp.trace(run), []

    def poke(m, n):
        if not box:
            box.append(Watch(m, gate))
        box[0].tick(n)
    lg = r9cmp.play(prefix, run, tr, force=True, gate=gate, poke=poke)
    w = box[0]
    if lg.notes:
        w.B.append("noted: " + str(lg.notes)[:200])
    return w, tr


def course(prefix, mode, seed=None, gate=True):
    """a course of the pilot's ("lifts:5:0": with that noise, with an OPL4 or without); SEED: by chance"""
    mode, _, how = mode.partition(":")
    lives = mode == "lives"
    mode = "quiet" if lives else mode
    import r9pilot
    from machine import Build, Machine, enter
    r = random.Random(seed)
    b = Build(prefix) if isinstance(prefix, str) else prefix
    fill = seed is None or r.random() < 0.6
    opl, phase, noise, slow = (1, 0, 0, 0) if seed is None else (r.randrange(2), r.randrange(262), r.randrange(1, 1000), r.choice([0, 0, 5, 10, 15]))
    if how:
        noise, opl = (int(v) for v in how.split(":"))
    m = Machine(b, opl, phase, noise, slow)
    mix = 0 if seed is None else r.choice([0.004, 0.01, 0.02])
    keys = ("", "L", "R", "U", "D", "LF", "RF", "UF", "F", "F", "P", "RP", "LP", "J", "LJ", "RJ", "DF")

    class C(r9pilot.Course9):
        left, other, here, at, low = 0, "", 0, "", False

        def read(self):
            super().read()
            if not hasattr(self, "watch"):
                self.watch = Watch(m, gate)
                if not gate:
                    m.poke("W7_OFF", 1)
            self.watch.tick(self.n)
            if lives:                                                                       # (30 ticks on each floor, then he stands until a touch takes his life; 400 ticks without one and he goes on)
                f, st = NAMES[floor(self.y)], m.peek("r_state")
                self.here = self.here + 1 if f == self.at else 0
                self.at = f
                self.low = 30 < self.here < 430 and st != 6 and f not in self.watch.died and f not in ("fight", "row") and not m.peek("ED_PH")
                self.fill = not self.low
                if self.low:
                    m.poke("r_energy", 0)
                    m.poke("lives", 3)

        def step(self):
            k = super().step()
            if self.low and k is not None:
                k = ""
            if k is not None and mix:
                if self.left:
                    self.left -= 1
                elif r.random() < mix:
                    self.left, self.other = r.randrange(8, 90), r.choice(keys)
                if self.left:
                    k = "".join(c for c in self.other if c in r9pilot.KEYS)
            return k
    m.run(until=8.0 if seed is None else r.uniform(6.0, 30.0))
    enter(m, 9)
    c = C(m, mode, fill=fill)
    try:
        c.play()
    except RuntimeError as e:
        c.log.append(str(e))
        c.watch.B.append(str(e)[:200])
    if m.notes():
        c.watch.B.append("noted: " + m.notes()[:200].replace("\n", " | "))
    c.watch.log = c.log
    c.watch.how = f"OPL4 {opl}, {phase} lines, {slow} % slower, {'his energy filled' if fill else 'his own energy'}, chance {mix}"
    return c.watch


def main():
    a = sys.argv[1:]
    off, who = "--off" in a, "--who" in a
    num = lambda k, d: int(a[a.index(k) + 1]) if k in a else d                                                                    # noqa: E731
    jobs, games, first = num("--jobs", 1), num("--games", 0), num("--first", 0)
    names = [v for i, v in enumerate(a[1:], 1) if v[:2] != "--" and a[i - 1] not in ("--jobs", "--games", "--first")] or [f"g{first + i}" for i in range(games)]
    if not names:
        print(__doc__)
        return 2
    if len(names) > 1:
        live, bad = [], 0
        for r in names + [None] * jobs:
            while live and (r is None or len(live) >= min(3, jobs)):
                p = live.pop(0)
                print(p.communicate()[0], end="", flush=True)
                bad |= p.returncode
            if r:
                live.append(subprocess.Popen([sys.executable, "-B", "-I", __file__, a[0], r] + ["--off"] * off + ["--who"] * who, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True))
        return bad
    n, tr = names[0], None
    if n[:2] == "n9":
        w, tr = mame(a[0], n, not off)
    elif n[0] == "g" and n[1:].isdigit():
        w = course(a[0], random.Random(int(n[1:]) * 7 + 1).choice(["clear", "clear", "quiet", "lifts", "back"]), int(n[1:]), not off)
        n += f" ({w.how})"
    else:
        w = course(a[0], n, None, not off)
    out = told(n, w, tr, who)
    print("\n".join(out if n[0] != "g" or w.B or who else out[:1]), flush=True)
    for s in getattr(w, "log", None) or []:
        print("    " + s[:200])
    return bool(w.B)


if __name__ == "__main__":
    sys.exit(main())
