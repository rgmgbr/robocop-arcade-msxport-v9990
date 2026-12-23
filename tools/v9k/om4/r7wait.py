#!/usr/bin/env python3
"""r7wait.py PREFIX [--step PX] [--wait TICKS] [--jobs N] [--shoot] (om5a, 2026-12-22): does everybody who waits to come in on round 7 come in at last?

The pilot (tools/v9k/om2/r7pilot.py) walks the round without a shot, so that the queue is the longest there is (--shoot: shooting, as a player does). Every PX of the camera's way, and every
100 ticks at its end, the machine is cloned; in the clone he stands still and whoever is in the view is taken away tick by tick. The queue (W7_N) must be empty within TICKS, and at the
street's end the boss must come (ED_PH 2). A record that never comes in would hold the boss for ever: until om5a the gunmen of the windows at x 1567 and 1631 did
(since ck7c 600 ticks at the most: msx/boss5.asm b5_wait; the queue must be empty within TICKS all the same).

One may stay on the way: record 33, a gunman of the bridge's wall, whose ground begins at x 1024: he has none at either edge from camera 720 to 792, and comes once RoboCop walks on."""
import argparse
import sys
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "om2"), str(HERE.parent / "sim")]
import r7pilot  # noqa: E402
from machine import Build, Machine, enter  # noqa: E402

PEOPLE = 0x01, 0x02, 0x08, 0x0F, 0x1C, 0x1D, 0x2B
STAYS = {33: range(720, 793)}                                               # a record that may wait on while RoboCop stands: the cameras


def queue(c):
    """the records that wait: (number, how often refused)"""
    m, a, n = c.m, c.g["W5_L"], c.m.peek("W7_N")
    return [(m.peek(a + i) & 127, m.peek(a + c.g["W5_M"] + i)) for i in range(n)]


def alone(c, most):
    """a clone in which he stands still and nobody stays in the view: the ticks until nobody waits (None: longer than MOST), the ticks until the boss is there, who waits still"""
    d = r7pilot.Course(c.m.clone(), "idle")
    empty, end = None, c.ed
    d.m.joystick(0)
    for n in range(1, 4 * most):
        if d.m.run(12.0) is None:
            raise RuntimeError("no tick for 12 s")
        d.m.poke("r_energy", d.m.peek("r_emax"))
        for _, on, a in d.blk:
            if d.b(on) and d.b(a + d.off["type"]) in PEOPLE:
                if on >= r7pilot.RUL:
                    d.rom[on] = 0
                else:
                    d.m.poke(on, 0)
        if empty is None and not d.m.peek("W7_N"):
            empty = n
            if not end:
                return empty, None, []
        if d.m.peek("ED_PH") >= 2:
            return empty, n, []
        if n >= most and (empty is None or n > empty + 100):
            return empty, None, queue(d)
    return empty, None, queue(d)


def walk(job):
    prefix, mode, step, most, part, parts = job
    m = Machine(Build(prefix), 1)
    m.run(until=8.0)
    enter(m, 7)
    c, out, read, last = r7pilot.Course(m, mode), [], None, [-step, 0, 0]
    read = c.read

    def then():
        read()
        if c.cam - last[0] >= step and not c.ed or c.ed and c.n - last[1] >= 100:
            last[:] = c.cam, c.n, last[2] + 1
            if last[2] % parts == part and c.ed < 2:
                out.append((c.n, c.cam, c.ed, len(queue(c)), *alone(c, most)))
    c.read = then
    c.play(limit=3500)
    return out


def faults(rows):
    """the places where somebody waits for ever or the boss does not come"""
    return [r for r in rows if r[4] is None and any(r[1] not in STAYS.get(k, ()) for k, _ in r[6]) or r[2] and r[5] is None]


def course(prefix, mode="quiet", step=16, most=200, jobs=5):
    with Pool(jobs) as p:
        return sorted(r for part in p.map(walk, [(str(prefix), mode, step, most, i, jobs) for i in range(jobs)]) for r in part)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("prefix")
    ap.add_argument("--step", type=int, default=16)
    ap.add_argument("--wait", type=int, default=200)
    ap.add_argument("--jobs", type=int, default=5)
    ap.add_argument("--shoot", action="store_true")
    a = ap.parse_args()
    rows = course(a.prefix, "clear" if a.shoot else "quiet", a.step, a.wait, a.jobs)
    bad = faults(rows)
    print(f"{len(rows)} places from camera {rows[0][1]} to {rows[-1][1]}; the longest queue {max(r[3] for r in rows)}; empty after {max((r[4] or 0) for r in rows)} ticks at most; the boss after "
          + (f"{max((r[5] or 0) for r in rows)} at most" if any(r[2] for r in rows) else "-"))
    for n, cam, ed, q, empty, boss, who in bad[:20]:
        print(f"  tick {n}, camera {cam}, phase {ed}: {q} waited; " + (f"still {who} after {a.wait} ticks" if empty is None else "nobody waits, and the boss does not come"))
    stay = [r[1] for r in rows if r[4] is None and r not in bad]
    print("everybody comes in" + (f" (record 33 only once he walks on, at {len(stay)} places)" if stay else "") if not bad else f"FAULT at {len(bad)} places")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
