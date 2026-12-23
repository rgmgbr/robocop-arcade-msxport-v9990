#!/usr/bin/env python3
"""r8cmp.py PREFIX RUN... (oc4, 2026-12-23): round 8 of the port with its whole crowd, played in the small machine (tools/v9k/sim) by the keys of a MAME run (step oc1's: $JY_RUNS, else
~/msxports-work/v9k/oc1_runs/mame), against that run, tick by tick: tools/v9k/om4/r7cmp.py with round 8's map, types, robots and places. The options are that script's (--force, --ep, --loss,
--shots, --his, --sounds, --score, --expl, --die, --gate, --from, --to, --types, --show). The crowd's gate is off (W8_OFF 1: everybody at once, as in MAME) unless --gate.

--far [--die]  only how far he goes with MAME's player (tools/v9k/oc2/r8cmp.py's way: his place, his state, the camera; at every parting his place is put right and the play goes on)
--bars         only the bars' picture: the ticks in which one is green from his punch (the arcade's palette 15: the punch's tick and the next), and each explosion of one, picture by picture
--jobs N       runs side by side (3 at most)
--no-slip      without the arcade's slip. The arcade's objects' loop (task_19) takes its count at the start: when one of them makes another in a free place after its own (an explosion, a
               grenade), that one has its turn in the same tick, and the last of the table has none (docs/ARCADE_ANALYSIS.md). The port has no such slip; so that everything else can be
               compared, whoever loses a turn in MAME is held for that tick in the port too (told: "slips"), and the robots' count of ticks is MAME's count of passes. With --no-slip
               the port plays by itself

The port's state before its tick n is MAME's after tick n; its keys of tick n are MAME's of tick n + 1. His energy is filled and the clock held as the runs' pilot did; a weapon that MAME's
player is given comes the same tick; a big robot's energy too, where the pilot has set it (a fall of more than 12), and so does --keep's: whoever the pilot kept alive (n8x, n8o).
As a module: play(prefix, trace, ...) -> r7cmp.Log, with W {n: who waits} and N {n: the places of the crowd taken}."""
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "oc1"), str(HERE.parent / "oc2"), str(HERE.parent / "om4")]
import occom  # noqa: E402

sys.modules["omcom"] = occom                                                # (r7cmp's main reads the runs through it)
import r7cmp  # noqa: E402
from r7cmp import KEYS, OBJ, Build, Log, Machine, death, enter  # noqa: E402
from r8pilot import Course8  # noqa: E402

TYPES = {0x01, 0x02, 0x0F, 0x1C, 0x1D, 0x2B, 0x2A, 0x2C}
FAR, KEEP, SLIP, RUN = [False], [False], [True], [""]
PH = [1]                                                                    # (the phase of $FF800A at a run's first tick: the same in all of them)
ROUND, READER = [8, 6], [None]                                              # (ot4) the player's round and the code's map, who reads the RAM (None: Course8): tools/v9k/ot4/r9cmp.py's differ
TIMEUP = [False]                                                            # (ot4) the death is by TIME: the clock at 0:00 kills him, not the hit


def slips(run):
    """{tick: [the slots that have no turn in it]}: the last of the table, unchanged, in a tick in which an object was made before it"""
    d, raw, new = occom.J.RUNS / run, {}, {}
    for ln in (d / "raw.txt").read_text().splitlines():
        if ln.startswith("T "):
            f = ln.split("|")
            raw[int(f[0].split()[1])] = {int(s): b for s, b in re.findall(r"(\d+):([0-9a-f]+)", f[2])}
    for ln in (d / "trace.txt").read_text().splitlines():
        if ln.startswith("T "):
            new[int(ln.split()[1])] = [int(s) for s in re.findall(r"\+(\d+):\w+/(?:new|pc)", ln.rsplit("| E", 1)[-1])]
    out = {}
    for n in sorted(new):
        a, b = raw.get(n - 1, {}), raw.get(n, {})
        if new[n] and a and b:
            last = sorted((s for s in b if s in a and s not in new[n]), reverse=True)
            for s in last[:len(new[n])]:
                if b[s] == a[s] and any(k < s for k in new[n]):
                    out.setdefault(n, []).append(s)
                else:
                    break
    return out


def energies(q, t):
    return [o["energy"] for o in q["objs"].values() if o["type"] == t]


def passes(run):
    """{tick: its number among the arcade's passes, the slow ones that hold no tick with them ($FF800A, which a dome robot's walk goes by)}"""
    out, k = {}, 0
    for ln in (occom.J.RUNS / run / "trace.txt").read_text().splitlines():
        if ln.startswith("T "):
            k += 1 + int(re.search(r" lg (\d+) ", ln)[1])
            out[int(ln.split()[1])] = k
    return out


def fracs(run):
    """{tick: the fractions of his x and y}, $FFB23A and $FFB23E: put back with his place, or a throw comes out a pixel off later"""
    out = {}
    for ln in (occom.J.RUNS / run / "raw.txt").open():
        if ln.startswith("T "):
            r = bytes.fromhex(ln.split("|")[1].split()[1])
            out[int(ln.split()[1])] = r[6], r[10]
    return out


def fighters(b):
    """{the number of a fixed fighter's record on this map: (its type, x, y)} (msx/fighters.inc ff_tab, FAR28)"""
    f, at = b.far(28), b.g["FAR28_BANK"] * 0x2000 - 0xA000
    w = lambda a: b.rom[at + a] | b.rom[at + a + 1] << 8
    t = w(f["ff_tab"] + 2 * (ROUND[1] - 2))
    return {i: (b.rom[at + t + 1 + 13 * i], w(t + 3 + 13 * i), w(t + 5 + 13 * i)) for i in range(b.rom[at + t])}


def flights(run):
    """{tick: [the places of his shots]}"""
    rows = (re.match(r"T (\d+) .*\| H (.*?) \| C", ln) for ln in (occom.J.RUNS / run / "trace.txt").read_text().splitlines())
    return {int(r[1]): [tuple(int(v) for v in e.split()[1:3]) for e in r[2].split(";") if e.strip()] for r in rows if r}


def bars(prefix, run, tr):
    """(MAME's green bars {(tick, y)}, the port's, MAME's explosions {the bar's y: [(tick, picture)]}, the port's) up to the last fight. In MAME's sprite list a bar that his punch leaves alive
    has palette 15 in the punch's tick (the trace's flash) and in the next one: 21 of 21 in n8b, n8n, n8q, n8t"""
    last = max(n for n, q in tr.items() if not any(o["type"] in (0x2A, 0x2C) for o in q["objs"].values()))
    ys = {o["y"] for q in tr.values() for o in q["objs"].values() if o["type"] == 0x11}
    is_bar = lambda x, y: x == 503 and y - 24 in ys
    port = set()

    def look(m, n):
        g, k = m.b.g, m.peek("m3_fli") - 1
        if k >= 0 and m.peek("m3_flt"):
            a = g["PAL_RAM"] + g["SDR_OBJ"] + g["SO_LEN"] * k
            if m.peek(a + g["SO_KIND"]) == 2 and m.peek(g["H_BLK"] + g["SDO_ST"] + k) and not m.peek(a + g["SO_HID"]):
                port.add((n, m.peek(a + g["SO_Y"], 2)))
    lg = play(prefix, tr, poke=look, until=last)
    green = {(n + k, o["y"]) for n, q in tr.items() for o in q["objs"].values() if o["type"] == 0x11 and o["flash"] == "1" and not o["dying"] for k in (0, 1) if n + k <= last}
    boom, ours = {}, {}
    for n in range(1, last + 1):
        for o in tr.get(n, {"objs": {}})["objs"].values():
            if o["type"] == 0x0E and is_bar(o["x"], o["y"]):
                boom.setdefault(o["y"] - 24, []).append((n, o["frame"]))
        for f, x, y in lg.X.get(n, []):
            if is_bar(x, y):
                ours.setdefault(y - 24, []).append((n, f))
    return green, port, boom, ours


def play(prefix, tr, force=False, gate=False, until=None, opl=0, noise=0, poke=None, build=None, die=False):
    b = build or Build(prefix)
    g, lg = b.g, Log()
    lg.N = {}
    m = Machine(b, opl, noise=noise)
    m.run(until=8.0)
    enter(m, ROUND[0])
    c = (READER[0] or Course8)(m, "idle", fill=False)
    m.stop_at("tk_go")
    n, last, score, hu, seen = 0, max(tr) if until is None else until, 0, 0, (-1, 0.0)
    m.stop_at("sfx", fn=lambda q: lg.Z.append((n + 1, q.L.m_get(q.m, 9))))      # (asked in the tick that runs: n's successor)
    end, new = death(tr) if die else (None, None)
    end, new = end or last + 9, new or last + 9
    rob = g["tc_slot"] + 424                                                # (msx/boss6_eq.inc)
    lost, held, lg.H = slips(RUN[0]) if SLIP[0] and RUN[0] else {}, [], []
    ps = passes(RUN[0]) if SLIP[0] and RUN[0] else {}
    if die:                                                                 # (from his death on MAME's ticks are not this trace's any more: the gun draw is left out)
        lost, ps = ({n: v for n, v in q.items() if n < end} for q in (lost, ps))
    fr = fracs(RUN[0]) if force and RUN[0] else {}
    his_shots = flights(RUN[0]) if lost else {}
    fixed = fighters(b)

    def cell(a, v=None):
        if a >= 0x10000:
            if v is None:
                return c.rom[a]
            c.rom[a] = v
        elif v is None:
            return m.peek(a)
        else:
            m.poke(a, v)
    try:
        while n < last:
            if m.run(12.0) is None:
                lg.end = f"no tick for 12 s after tick {n}: flow {m.peek('flow')}, map {m.peek('st_map')}"
                break
            if m.peek("st_map") != ROUND[1]:
                lg.end = f"map {m.peek('st_map')} at tick {n}"
                break
            now = m.peek("cr_tk"), m.t                                      # (an interrupt that comes at tk_go itself returns there: the same tick's second stop, once in some thousands. Counted
            if n > 3 and now[0] == seen[0] and now[1] - seen[1] < 0.012:    # as a tick, it gave him the recording's keys a tick late from there on: n8q's fight on c8936ca4)
                continue
            seen = now
            n += 1
            for hp, had, row, flew in held:                                 # (no turn in this tick: as it was before it; a shot of his that has met them in it flies on,
                if cell(hp) != had:                                         # to where MAME has it)
                    free = [g["shots"] + 8 * i for i in range(3) if m.peek(g["shots"] + 8 * i) == 255]
                    here = [(m.peek(g["shots"] + 8 * i + 2, 2), m.peek(g["shots"] + 8 * i + 5, 2)) for i in range(3) if m.peek(g["shots"] + 8 * i) != 255]
                    for x, y in his_shots.get(n, []):
                        e = next((e for e in flew if e[0] != 255 and abs((e[2] | e[3] << 8) - x) <= 12 and abs((e[5] | e[6] << 8) - y) <= 12), None)
                        if (x, y) not in here and e and free:
                            m.poke(free.pop(0), *e[:2], x & 255, x >> 8, e[4], y & 255, y >> 8, e[7])
                for a, v in row:
                    cell(a, v)
            held = []
            c.n = n
            c.read()
            q = tr.get(n)
            hu, was = m.peek("r_hurt"), hu                                  # ($FFB25C: 8 at a hit, one less a tick)
            if hu == 8 or hu > was:
                lg.I[n] = hu
            if not end <= n < new:
                m.poke("r_energy", 1 if n == end - 1 and not TIMEUP[0] else m.peek("r_emax"))
                m.poke("t_min", 0 if n == end - 1 and TIMEUP[0] else 4)
                if n == end - 1 and TIMEUP[0]:
                    m.poke("t_sec", 0)
            if not gate:
                m.poke("W8_OFF", 1)
            if poke:
                poke(m, n)
            lg.W[n], lg.N[n] = m.peek("W7_N"), sum(1 for o in c.objs)
            if q:
                if force and c.st == 0 and q["st"] == 0 and (c.x, c.y) != (q["x"], q["y"]):
                    lg.J.append((n, c.x - q["x"], c.y - q["y"]))
                    m.poke("rx", q["x"] & 255, q["x"] >> 8)
                    m.poke("ry", q["y"] & 255, q["y"] >> 8)
                    if n in fr:
                        m.poke("rx_f", fr[n][0])
                        m.poke("ry_f", fr[n][1])
                    c.x, c.y = q["x"], q["y"]
                p = tr.get(n - 1, q)
                if q["wp"] and (q["wp"] != p["wp"] and q["wp"] != m.peek("wp_cur") or q["wp"] == m.peek("wp_cur") and int(q["ammo"], 16) > int(p["ammo"], 16)):
                    lg.Q.append(f"weapon {q['wp']} with {q['ammo']} shots at tick {n}")
                    m.poke("wp_cur", q["wp"])
                    m.poke("wp_ammo", int(q["ammo"], 16))
                elif ROUND[0] == 9 and p["wp"] and not q["wp"] and m.peek("wp_cur"):     # (ot4: the pilot took it from him, n9t 2512)
                    lg.Q.append(f"no weapon at tick {n}")
                    m.poke("wp_cur", 0)
                for k, t in enumerate((0x2A, 0x2C)):                        # (the runs that end the fight: the pilot has set a robot's energy)
                    e0, e1 = energies(p, t), energies(q, t)
                    if c.robots and e0 and e1 and e0[0] - e1[0] > 12:
                        lg.Q.append(f"${t:02X}'s energy {e1[0]} at tick {n}")
                        m.poke(rob + 16 * k + 12, e1[0])
                        c.robots[k] = c.robots[k]._replace(hp=e1[0])
                if KEEP[0]:                                                 # (the pilot kept them alive: the energies as MAME's, by type and place)
                    for o in c.objs:
                        near = [e for e in q["objs"].values() if e["type"] == o.type and (e["x"], e["y"]) == (o.x, o.y) and not e["dying"]]
                        if near and near[0]["energy"] > o.hp and not o.dead:
                            on = next(a for k, _, a in c.blk if k == o.slot) + c.off["hp"]
                            if on < 0x10000:
                                m.poke(on, near[0]["energy"])
                            else:
                                c.rom[on] = near[0]["energy"]
            lg.T[n] = dict(x=c.x, y=c.y, st=c.st, aim=c.aim, cx=c.cam, cy=c.cy, wp=m.peek("wp_cur"), ammo=m.peek("wp_ammo"), ed=c.ed)
            for t, r in zip((0x2A, 0x2C), c.robots):
                if r.f and r.die != 255:
                    c.objs.append(OBJ("robot", t, 2, r.x, r.y, r.f, r.face, r.act, r.hp, r.die))
            lg.O[n] = c.objs
            lg.X[n] = [(m.peek(a), m.peek(a + 2, 2), m.peek(a + 4, 2)) for a in range(g["EX7"], g["EX7"] + 64, 8) if m.peek(a)]
            a, k = g["eb_tab"], g["EB_N"]
            lg.E[n] = [tuple(m.peek(a + 16 * i + j) for j in range(16)) for i in range(k) if m.peek(a + 16 * i)]
            lg.E[n] += [(4, 0, 0, m.peek(a + 3), m.peek(a + 4), 0, m.peek(a + 6), m.peek(a + 7), 0, 0, 0, 0, m.peek(a + 11) >> 7)
                        for a in (g[f"DBM_S{i}"] for i in range(g["DBM_N6"])) if m.peek(a) == g["DBM_T"]]
            a = g["shots"]
            lg.S[n] = [(m.peek(a + 8 * i), m.peek(a + 8 * i + 2, 2), m.peek(a + 8 * i + 5, 2)) for i in range(3) if m.peek(a + 8 * i) != 255]
            s = int.from_bytes(bytes(m.peek(g["score"] + i) for i in range(4)), "big")
            if s != score:
                lg.Y.append((n, int(f"{s:x}") - int(f"{score:x}")))
                score = s
            nx = tr.get(n + 1)
            if not nx:
                break
            if n + 1 in ps:
                m.poke("RB_TKG", (ps[n + 1] + PH[0]) & 255)
            for s in lost.get(n + 1, []):
                o = q and q["objs"].get(s)
                if o and o["type"] in (0x17, 0x18, 0x1F):                   # (a spike, a laser, a turret: its five bytes and its pause)
                    i = next((i for i in range(g["FF_SLOTS"]) if fixed.get(m.peek(g["FF_OWN"] + i)) == (o["type"], o["x"], o["y"])), None)
                    if i is not None:
                        on = g["FF_S"] + i * g["FF_LEN"]
                        held.append((on, cell(on), [(on + j, cell(on + j)) for j in range(g["FF_LEN"])] + ([(g["J8_FP"] + i, cell(g["J8_FP"] + i))] if "J8_FP" in g else []), []))
                        lg.H.append(n + 1)
                    continue
                k = o and next((p for p in c.objs if p.type == o["type"] and (p.x, p.y) == (o["x"], o["y"]) and p.slot != "robot"), None)
                if k:
                    on, at = next((on, at) for name, on, at in c.blk if name == k.slot)
                    held.append((at + c.off["hp"], cell(at + c.off["hp"]), [(on, cell(on))] + [(at + i, cell(at + i)) for i in range(1, g["SL_LEN"])],
                                 [[m.peek(g["shots"] + 8 * i + j) for j in range(8)] for i in range(3)]))
                    lg.H.append(n + 1)
            m.joystick(sum(KEYS.get(k, 0) for k in nx["k"]))
    except RuntimeError as e:
        lg.end = str(e)
    lg.notes, lg.n, lg.m, lg.c = m.notes(), n, m, c
    if lg.H:
        lg.Q.append(f"{len(lg.H)} slips")
    if FAR[0]:
        import importlib.util
        s = importlib.util.spec_from_file_location("oc2_r8cmp", HERE.parent / "oc2" / "r8cmp.py")
        far = importlib.util.module_from_spec(s)
        s.loader.exec_module(far)
        far.FAR[:] = FAR
        far.far(lg, tr)
        raise SystemExit
    return lg


def main():
    a = sys.argv[1:]
    if "--jobs" in a:                                                       # (each run a process of its own, told in their order)
        i = a.index("--jobs")
        k, a = min(3, int(a[i + 1])), a[:i] + a[i + 2:]
        runs = [v for v in a[1:] if v[:2] == "n8" and "=" not in v]
        opts = [v for v in a[1:] if v not in runs]
        live, out = [], {}
        for r in runs + [None] * k:
            while live and (r is None or len(live) >= k):
                q, p = live.pop(0)
                out[q] = p.communicate()[0]
                print(out[q], end="", flush=True)
            if r:
                live.append((r, subprocess.Popen([sys.executable, "-I", __file__, a[0], r, *opts], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)))
        return 0
    if "--no-slip" in a:
        a.remove("--no-slip")
        SLIP[0] = False
    if "--keep" in a:
        a.remove("--keep")
        KEEP[0] = True
    if "--bars" in a:
        for run in [v for v in a[1:] if v[:2] == "n8"]:
            RUN[0] = run
            m, p, x, y = bars(a[0], run, occom.J.Run(run).trace)
            print(f"{run}: a bar green in {len(m)} pictures in MAME, {len(p)} in the port, {len(m & p)} the same; explosions of bars: {len(x)} and {len(y)}, on the same tick "
                  f"{sum(k in y and x[k][0][0] == y[k][0][0] for k in x)}, every picture on MAME's tick {sum(x[k] == y.get(k) for k in x)}")
        return 0
    if "--far" in a:                                                        # (one run after the other, his place put right at every parting)
        die, show = "--die" in a, int(a[a.index("--show") + 1]) if "--show" in a else 12
        FAR[:] = [True, show]
        for run in [v for v in a[1:] if v[:2] == "n8"]:
            print(run + ":")
            RUN[0] = run
            tr = occom.J.Run(run).trace
            new = death(tr)[1] if die else None
            if new:                                                         # (his new life: the arcade's still ticks of the gun draw left out, as r7cmp's main does)
                print(f"  he dies at {death(tr)[0]}, back at {new}")
                tr = {n - (r7cmp.DRAW if n > new else 0): q for n, q in tr.items() if not new < n <= new + r7cmp.DRAW}
            try:
                play(a[0], tr, force=True, die=die)
            except SystemExit:
                pass
        return 0
    sys.argv[1:] = a
    r7cmp.play, r7cmp.TYPES = play, TYPES
    RUN[0] = next((v for v in a[1:] if v[:2] == "n8"), "")                      # (one run a process: --jobs)
    return r7cmp.main()


if __name__ == "__main__":
    sys.exit(main())
