#!/usr/bin/env python3
"""speed.py PREFIX RUN [OPL] (fx72, 2026-12-30): the ticks and the pictures a second of a fight with ED-209 in the small machine (tools/v9k/sim).

RUN: r1 (round 1: he walks to it, stands and shoots every 8 ticks, 40 s), n8q or n9q (rounds 8 and 9 by the arcade's own keys, MAME's runs of steps oc1 and ot1 in ~/msxports-work/v9k, the run's last 60 s).
OPL: 1 (the default) or 0."""
import ctypes as C
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RUNS = Path.home() / "msxports-work/v9k"
SEG, NPIC = 9, 0x3902                                           # (page 0's segment while a picture is built, msx/v9k/v9boot.asm R4_SEG, and v9_npic in it)


def fight1(M, pre, opl, at):
    b = M.Build(pre)
    m = M.Machine(b, opl=opl)
    m.run(6)
    M.enter(m, 1)
    end = m.t + 60
    while not m.peek("t_run") and m.t < end:
        m.run(0.05)
    t0, k, last, still = m.t, 0, 0, 0
    while m.peek("ED_PH") == 0 and m.t < t0 + 240:
        x = m.peek("rx", 2)
        still, last = still + 1 if x == last else 0, x
        way = 8 if x < 1660 else 4 if (k // 45) % 2 and x > 1600 else 8 if x < 1720 else 0
        m.poke("r_energy", 40)
        m.joystick(way | (0x10 if k % 6 < 2 else 0) | (0x20 if still > 25 and x < 1600 and k % 20 < 4 else 0))
        m.run(1 / 30)
        k += 1
    n = [0]

    def tick(p):
        n[0] += 1
        at(p, n[0])
        p.poke("r_energy", 40)
        if "ex_hp" in b.g:
            p.poke("ex_hp", 30)
        p.joystick(0x10 if n[0] % 8 < 2 else 0)
        return False
    m.stop_at("tk_go", None, tick)
    m.run(40)


def main():
    pre, run, opl = str(Path(sys.argv[1]).absolute()), sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1
    os.environ.setdefault("OT_RUNS", str(RUNS / "ot1_runs/mame"))
    os.environ.setdefault("OC_RUNS", str(RUNS / "oc1_runs/mame"))
    sys.path[:0] = [str(HERE.parent / d) for d in ("ots", "ocs", "ot4", "om4", "om2", "sim")]
    q, ram = [], []

    def at(m, n):
        if not ram:
            ram.append(np.ctypeslib.as_array(C.cast(m.L.m_ptr(m.m, 9), C.POINTER(C.c_uint8)), (256 * 1024,)))
        a = SEG * 16384 + NPIC
        q.append((m.t, int(ram[0][a]) | int(ram[0][a + 1]) << 8, m.peek("cr_tk")))
    if run == "r1":
        import machine
        fight1(machine, pre, opl, at)
    elif run[1] == "9":
        import r9cmp
        tr = r9cmp.trace(run)
        r9cmp.play(pre, run, tr, opl=opl, poke=at, until=max(tr))
    else:
        import r8snd
        from omcom import J
        r8snd.r8cmp.play(pre, J.Run(run).trace, opl=opl, poke=at)
    q = [x for x in q if x[0] >= q[-1][0] - 60]
    dt, dn, dp = q[-1][0] - q[0][0], sum(x[2] != y[2] for x, y in zip(q, q[1:])), q[-1][1] - q[0][1] & 0xFFFF     # (tk_go is met twice in a tick that an interrupt began in: cr_tk tells)
    print(f"{Path(pre).name} {run} opl {opl}: {dn} ticks in {dt:.2f} s, {dn / dt:.2f} a second" + (f"; {dp} pictures, {dp / dt:.2f} a second" if dp else ""))


if __name__ == "__main__":
    main()
