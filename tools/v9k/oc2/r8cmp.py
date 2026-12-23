#!/usr/bin/env python3
"""r8cmp.py PREFIX RUN... (oc2, 2026-12-23): round 8 of the port, played in the small machine (tools/v9k/sim) by the keys of a MAME run (step oc1's: $JY_RUNS, else
~/msxports-work/v9k/oc1_runs/mame), against that run, tick by tick. It is tools/v9k/om4/r7cmp.py with round 8's map, types and robots: the options are that script's (--force, --ep, --loss, --shots,
--his, --sounds, --score, --expl, --die, --from, --to, --types, --show).

--far [--die] only how far he goes with MAME's player: the first tick at which his place, his state or the camera differs, what both have there, and (his place put right: --force's way) the next ones.

The port's state before its tick n is MAME's after tick n; its keys of tick n are MAME's of tick n + 1. His energy is filled and the clock held as the runs' pilot did; a weapon that MAME's player is
given comes the same tick; a robot's energy too, where the pilot has set it (a fall of more than 12). As a module: play(prefix, trace, ...) -> r7cmp.Log."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "oc1"), str(HERE.parent / "om4")]
import occom  # noqa: E402

sys.modules["omcom"] = occom                                                # (r7cmp's main reads the runs through it)
import r7cmp  # noqa: E402
from r7cmp import KEYS, OBJ, Build, Log, Machine, death, enter  # noqa: E402
from r8pilot import Course8  # noqa: E402

TYPES = {0x01, 0x02, 0x0F, 0x1C, 0x1D, 0x2B, 0x2A, 0x2C}
FAR = [False]


def play(prefix, tr, force=False, gate=False, until=None, opl=0, noise=0, poke=None, build=None, die=False):
    b = build or Build(prefix)
    g, lg = b.g, Log()
    m = Machine(b, opl, noise=noise)
    m.run(until=8.0)
    enter(m, 8)
    c = Course8(m, "idle", fill=False)
    m.stop_at("tk_go")
    n, last, score, hu = 0, max(tr) if until is None else until, 0, 0
    m.stop_at("sfx", fn=lambda q: lg.Z.append((n + 1, q.L.m_get(q.m, 9))))
    end, new = death(tr) if die else (None, None)
    end, new = end or last + 9, new or last + 9
    rob = g["tc_slot"] + 424
    try:
        while n < last:
            if m.run(12.0) is None:
                lg.end = f"no tick for 12 s after tick {n}: flow {m.peek('flow')}, map {m.peek('st_map')}"
                break
            if m.peek("st_map") != 6:
                lg.end = f"map {m.peek('st_map')} at tick {n}"
                break
            n += 1
            c.n = n
            c.read()
            q = tr.get(n)
            hu, was = m.peek("r_hurt"), hu
            if hu == 8 or hu > was:
                lg.I[n] = hu
            if not end <= n < new:
                m.poke("r_energy", 1 if n == end - 1 else m.peek("r_emax"))
                m.poke("t_min", 4)
            if not gate and "W8_OFF" in g:                                  # (oc4's gate of the crowd, when it has one)
                m.poke("W8_OFF", 1)
            if poke:
                poke(m, n)
            if q:
                if force and c.st == 0 and q["st"] == 0 and (c.x, c.y) != (q["x"], q["y"]):
                    lg.J.append((n, c.x - q["x"], c.y - q["y"]))
                    m.poke("rx", q["x"] & 255, q["x"] >> 8)
                    m.poke("ry", q["y"] & 255, q["y"] >> 8)
                    c.x, c.y = q["x"], q["y"]
                p = tr.get(n - 1, q)
                if q["wp"] and (q["wp"] != p["wp"] and q["wp"] != m.peek("wp_cur") or q["wp"] == m.peek("wp_cur") and int(q["ammo"], 16) > int(p["ammo"], 16)):
                    lg.Q.append(f"weapon {q['wp']} with {q['ammo']} shots at tick {n}")
                    m.poke("wp_cur", q["wp"])
                    m.poke("wp_ammo", int(q["ammo"], 16))
                for k, t in enumerate((0x2A, 0x2C)):                        # (the runs that end the fight: the pilot has set a robot's energy)
                    e0, e1 = ([o["energy"] for o in r["objs"].values() if o["type"] == t] for r in (p, q))
                    if c.robots and e0 and e1 and e0[0] - e1[0] > 12:
                        lg.Q.append(f"${t:02X}'s energy {e1[0]} at tick {n}")
                        m.poke(rob + 16 * k + 12, e1[0])
                        c.robots[k] = c.robots[k]._replace(hp=e1[0])
            lg.T[n] = dict(x=c.x, y=c.y, st=c.st, aim=c.aim, cx=c.cam, cy=c.cy, wp=m.peek("wp_cur"), ammo=m.peek("wp_ammo"), ed=c.ed)
            for t, r in zip((0x2A, 0x2C), c.robots):
                if r.f and r.die != 255:
                    c.objs.append(OBJ("robot", t, 2, r.x, r.y, r.f, r.face, r.act, r.hp, r.die))
            lg.O[n] = c.objs
            lg.X[n] = [(o.frame, o.x, o.y) for o in c.objs if o.type == 0x0E]
            a, k = g["eb_tab"], g["EB_N"]
            lg.E[n] = [tuple(m.peek(a + 16 * i + j) for j in range(16)) for i in range(k) if m.peek(a + 16 * i)]
            lg.E[n] += [(4, 0, 0, m.peek(a + 3), m.peek(a + 4), 0, m.peek(a + 6), m.peek(a + 7), 0, 0, 0, 0, m.peek(a + 11) >> 7) for a in (g[f"DBM_S{i}"] for i in range(4)) if m.peek(a) == g["DBM_T"]]
            a = g["shots"]
            lg.S[n] = [(m.peek(a + 8 * i), m.peek(a + 8 * i + 2, 2), m.peek(a + 8 * i + 5, 2)) for i in range(3) if m.peek(a + 8 * i) != 255]
            s = int.from_bytes(bytes(m.peek(g["score"] + i) for i in range(4)), "big")
            if s != score:
                lg.Y.append((n, int(f"{s:x}") - int(f"{score:x}")))
                score = s
            nx = tr.get(n + 1)
            if not nx:
                break
            m.joystick(sum(KEYS.get(k, 0) for k in nx["k"]))
    except RuntimeError as e:
        lg.end = str(e)
    lg.notes, lg.n, lg.m, lg.c = m.notes(), n, m, c
    if FAR[0]:
        far(lg, tr)
        raise SystemExit
    return lg


def far(lg, tr):
    """how far he goes with MAME's player"""
    run, out = 0, []
    for n in sorted(lg.T):
        q, p = tr.get(n), lg.T[n]
        if not q:
            continue
        a, b = (q["x"], q["y"], q["st"], q["cx"], q["cy"]), (p["x"], p["y"], p["st"], p["cx"], p["cy"])
        if a == b:
            run += 1
            continue
        if run:
            near = " ".join(f"${o.type:02X}({o.x},{o.y})" for o in lg.O[n] if abs(o.x - p["x"]) < 40 and abs(o.y - p["y"]) < 60)
            nearm = " ".join(f"${o['type']:02X}({o['x']},{o['y']})" for o in q["objs"].values() if abs(o["x"] - q["x"]) < 40 and abs(o["y"] - q["y"]) < 60)
            out.append(f"  {run} ticks alike, then at {n}: MAME ({a[0]}, {a[1]}) state {a[2]} camera {a[3:]} keys {q['k']}; the port ({b[0]}, {b[1]}) state {b[2]} camera {b[3:]}; near him: MAME {nearm or '-'} | port {near or '-'}")
            run = 0
    print(f"  {sum(1 for n in lg.T if n in tr)} ticks, {len(out)} places where they part" + (f"; ended: {lg.end}" if lg.end else "") + (f"; {lg.Q}" if lg.Q else "") + (f"; notes {lg.notes[:200]}" if lg.notes else ""))
    print("\n".join(out[:FAR[1]]) or "  alike to the end")


def main():
    if "--far" in sys.argv:                                                 # (one run after the other, his place put right at every parting)
        a, die = [k for k in sys.argv[1:] if k not in ("--far", "--die")], "--die" in sys.argv
        show = int(a[a.index("--show") + 1]) if "--show" in a else 12
        a = [k for i, k in enumerate(a) if k != "--show" and (not i or a[i - 1] != "--show")]
        FAR[:] = [True, show]
        for run in a[1:]:
            print(run + ":")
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
    r7cmp.play, r7cmp.TYPES = play, TYPES
    return r7cmp.main()


if __name__ == "__main__":
    sys.exit(main())
