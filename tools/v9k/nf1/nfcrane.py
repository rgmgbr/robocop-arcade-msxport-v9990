#!/usr/bin/env python3
"""nfcrane.py: map 3's crane tick by tick (section j of step nf1's survey; 2026-12-19): the arcade's, and the port's rules run beside it.

    nfcrane.py RUN [RUN ...]            the checks and the events of each run
    nfcrane.py --table RUN [FROM TO]    its ticks one by one (from the crane's coming: tick 0 is the tick that makes it)
    nfcrane.py --links RUN [RUN ...]    the chain in the sprites: how many links by radius, and their places against the rule
    nfcrane.py --touch RUN [RUN ...]    what knocks him back: the cab's two boxes, the ball's, and the port's smaller ball; the ball over him crouched

The chain goes by the arcade's pass counter, so the model hears of the late passes of the trace (cranerules.py); what the port's own count, the
crane's age, gives instead is printed beside it.

The port's rules are msx/crane.asm's (cn_turn, cn_pivot, cr_pump, bl_tick), written out number by number in cranerules.py; the table of
the pendulum is the program's ($A496). Compared each tick with MAME's trace: the cab's x, the ball's place. The angle, the radius and the
speed are the model's: the trace does not hold them, but the ball's place is theirs. The links are the drawing's ($A13E): their count and
places come from the sprites of every tick; the rule they are held against is links()."""
import collections
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nfcom import J  # noqa: E402
from cranerules import CY, Crane  # noqa: E402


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


def walk(name, late=True):
    """(the tick the crane is made in, [(tick from there, trace, model or None)]). late: the model hears of the arcade's late passes; without
    it the chain goes by the crane's age, as msx/crane.asm's does."""
    tr = J.Run(name).trace
    t0 = next((t for t in sorted(tr) if seen(tr[t])[0]), None)
    if t0 is None:
        return None, []
    m, out = Crane(J.prog()), []
    t = t0
    import copy
    while t in tr:
        cab = seen(tr[t])[0]
        if t > t0:
            m.tick(alive=bool(cab) and not dying(tr, t), lag=tr[t]["lag"] if late else 0)
        out.append((t - t0, tr[t], copy.copy(m)))
        t += 1
    return t0, out


def dying(tr, t):
    c = seen(tr[t])[0]
    return bool(c and c["dying"])


LINK, LINK_AT = 0x424, -11          # the link's cell, and the cell's corner from the link's place


def check_links(name):
    run = J.Run(name)
    t0, w = walk(name)
    n, good, bad, cnt = 0, 0, [], collections.defaultdict(collections.Counter)
    energy, hits, green = None, 0, 0
    for k, q, m in w:
        cab, ball, _ = seen(q)
        if cab:
            hits += energy is not None and cab["energy"] < energy
            energy = cab["energy"]
            if t0 + k in run.ticks and t0 + k in run.own:
                own = "o" + str(next(s for s, o in q["objs"].items() if o["type"] == 0x16))
                green += any(c[1] == 15 and c[7] == own for c in J.spr_cells(run.ticks[t0 + k][2], run.own[t0 + k][1]))
        if not ball or t0 + k not in run.ticks or t0 + k not in run.own:
            continue
        got = sorted((x + q["cx"], y + q["cy"]) for code, pal, fx, fy, x, y, *_ in J.spr_cells(run.ticks[t0 + k][2], run.own[t0 + k][1])
                     if code & 0xFFF == LINK)
        want = sorted((x + LINK_AT, y + LINK_AT) for x, y in m.links() if -16 < x + LINK_AT - q["cx"] <= 256)
        n += 1
        cnt[m.r][len(got)] += 1
        if got == want:
            good += 1
        else:
            bad.append((k, m.r, got[:2], want[:2], len(got), len(want)))
    print(f"{name}: {n} ticks with the ball; the links' cells at the rule's places in {good}" + (f"; other in {len(bad)}, first {bad[:3]}" if bad else ""))
    print("   links by radius: " + "; ".join(f"{r}: " + ", ".join(f"{c} in {v} ticks" for c, v in sorted(cnt[r].items())) for r in sorted(cnt)))
    print(f"   the cab is hit in {hits} ticks and drawn in palette 15 in {green}")


CAB_TOUCH = ((-8, -72, 24, 24), (24, -24, 40, 24))      # $CCD0 by type, $D018
BALL, PORT_BALL = (16, 16), (13, 15)                    # $D00A; msx/crane.asm bl_box


def body(q):
    """His body's box ($C92E): in the air, crouched, else."""
    dy, h = (-32, 24) if q["st"] == 1 else (-20, 20) if q["d"] == 4 else (-26, 26)
    return q["x"], q["y"] + dy, 4, h


def over(a, b):
    return abs(a[0] - b[0]) < a[2] + b[2] and abs(a[1] - b[1]) < a[3] + b[3]


def check_touch(name):
    """Every knock of the fight (his state 4 from the next tick) with the boxes as they lie in its tick; the ticks in which the
    ball's box lies on him, its 24 ticks since its last touch are over and no knock comes; and, when he crouches, the ball's passes within
    20 px of his place: its y, the chain's radius, touched or not."""
    t0, w = walk(name)
    knocks, missed, wait, low = [], [], 0, []
    for (k, q, m), (_, r, _) in zip(w, w[1:]):
        cab, ball, _ = seen(q)
        if not cab or not ball or cab["dying"] or q["st"] > 1:
            continue
        b = body(q)
        by_cab = any(over(b, (cab["x"] + x, CY + y, a, h)) for x, y, a, h in CAB_TOUCH)
        hit, port = (over(b, (ball["x"], ball["y"], a, h)) for a, h in (BALL, PORT_BALL))
        if q["d"] == 4 and q["st"] == 0 and abs(ball["x"] - q["x"]) < 20:
            if not low or k - low[-1]["to"] > 2:
                low.append({"at": k, "ys": [], "rs": set(), "hit": False})
            low[-1].update(to=k, hit=low[-1]["hit"] or r["st"] == 4)
            low[-1]["ys"].append(ball["y"])
            low[-1]["rs"].add(m.r)
        if r["st"] == 4:
            knocks.append((k, by_cab, hit, port))
            wait = 25 if hit else wait      # (the 24 ticks begin after the touch's own)
        elif hit and not wait:
            missed.append(k)
        wait = max(0, wait - 1)
    ball = [n for n in knocks if n[2]]
    print(f"{name}: {len(knocks)} knocks; by the cab's boxes alone {sum(c and not h for _, c, h, _ in knocks)}, by the ball's 16 x 16 {len(ball)} (of them "
          f"{sum(not p for *_, p in ball)} in a tick in which the port's 13 x 15 does not reach him), by neither {[k for k, c, h, _ in knocks if not (c or h)]}; "
          f"the ball on him and no knock: {len(missed)} ticks {missed[:6]}")
    for v in low:
        print(f"   he crouches, the ball passes at ticks {v['at']}-{v['to']}: y {min(v['ys'])} to {max(v['ys'])}, radius {', '.join(map(str, sorted(v['rs'])))}: "
              + ("touched" if v["hit"] else "not touched"))


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    if argv[1] == "--touch":
        for name in argv[2:]:
            check_touch(name)
        return
    if argv[1] == "--links":
        for name in argv[2:]:
            check_links(name)
        return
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
        own = []
        if any(q["lag"] for k, q, _ in w if k):
            own = [(k, (q, m)) for k, q, m in walk(name, late=False)[1] if all(seen(q)[:2]) and not seen(q)[0]["dying"]
                   and (seen(q)[1]["x"], seen(q)[1]["y"]) != (m.bx, m.by)]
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
        late = [k for k, q, _ in w if k and q["lag"]]
        print("   no late pass after its coming" if not late else
              f"   late passes after its coming: {late}; by the crane's age alone, as the port counts, the ball lies elsewhere in {len(own)} ticks"
              + (f", by {max(abs(seen(q)[1]['x'] - m.bx) + abs(seen(q)[1]['y'] - m.by) for _, (q, m) in own)} px at most (dx + dy)" if own else ""))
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
