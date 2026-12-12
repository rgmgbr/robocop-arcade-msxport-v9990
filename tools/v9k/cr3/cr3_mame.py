#!/usr/bin/env python3
"""tools/v9k/cr3/cr3_mame.py (CR3, 2026-12-12): the arcade's own street, from tools/mamewalk.lua's trace (round 1).

    cr3_mame.py bullets TRACE        the projectiles on the street walkers' lines, by tick, against the walkers on the window
    cr3_mame.py deaths TRACE         each street walker's death: its frames, y and ticks from the kill to its removal

Lines are the world's y (map 1's street: the ground 479; the port's window line = y - 292). A projectile is one 16 x 16 cell
centred on its place (the port's obj_bullets, msx/v9k/v9r.asm): lines y - 8 .. y + 7. The window: x within cam .. cam + 255.
"""
import sys
from collections import Counter, defaultdict

WALK = {0x01, 0x1D, 0x2B}


def ticks(path):
    for ln in open(path):
        if not ln.startswith("T "):
            continue
        f = ln.rstrip("\n").split(" | ")
        tick = int(f[0].split()[1])
        cam = int(f[1].split()[1])
        sec = {s.split(" ", 1)[0]: (s.split(" ", 1)[1] if " " in s else "") for s in f[1:]}
        objs = [e.split() for e in sec.get("O", "").split(";") if len(e.split()) >= 22]
        projs = [e.split() for e in sec.get("P", "").split(";") if len(e.split()) >= 12]
        yield tick, cam, objs, projs


def bullets(path):
    band = range(464, 480)             # dy -15..0
    lowband = range(480, 489)          # dy 1..9
    body = range(432, 464)             # dy -47..-16
    hist = {k: Counter() for k in ("lying", "low", "body")}
    joint = defaultdict(Counter)
    types = Counter()
    for tick, cam, objs, projs in ticks(path):
        nw = sum(1 for o in objs if int(o[1], 16) in WALK and cam <= int(o[3]) < cam + 256)
        cnt = Counter()
        for p in projs:
            typ, x, y = int(p[1], 16), int(p[3]), int(p[4])
            if not cam - 16 <= x < cam + 272:
                continue
            types[typ] += 1
            for l in range(y - 8, y + 8):
                cnt[l] += 1
        for k, b in (("lying", band), ("low", lowband), ("body", body)):
            m = max(cnt[l] for l in b)
            hist[k][m] += 1
            if k == "lying":
                joint[min(nw, 5)][m] += 1
    print(f"{path}: projectile types seen (tick-entries): {dict(types)}")
    for k, h in hist.items():
        print(f"  most projectiles on one line of the {k} band, ticks: {dict(sorted(h.items()))}")
    for nw in sorted(joint):
        print(f"  walkers on the window {nw}: most on a lying-band line, ticks: {dict(sorted(joint[nw].items()))}")


def deaths(path):
    live = {}
    out = []
    for tick, cam, objs, projs in ticks(path):
        seen = set()
        for o in objs:
            slot, typ = int(o[0]), int(o[1], 16)
            if typ not in WALK:
                continue
            seen.add(slot)
            x, y, frame, dying, air, vy = int(o[3]), int(o[4]), int(o[7]), int(o[11]), int(o[19]), float(o[21])
            k = (slot, typ)
            if dying and k not in live:
                live[k] = {"typ": typ, "t0": tick, "rows": []}
            if k in live:
                live[k]["rows"].append((tick, frame, y, air, vy, x - cam))
        for k in list(live):
            if k[0] not in seen or all(not (int(o[0]) == k[0] and int(o[1], 16) == k[1]) for o in objs):
                d = live.pop(k)
                d["t1"] = tick
                out.append(d)
    for d in out:
        rows = d["rows"]
        still = [r for r in rows if r[2] == rows[-1][2] and r[1] == rows[-1][1]]
        fr = []
        for r in rows:
            if not fr or fr[-1][0] != r[1]:
                fr.append([r[1], 0])
            fr[-1][1] += 1
        ys = [r[2] for r in rows]
        print(f"  ${d['typ']:02X} killed at tick {d['t0']}: {d['t1'] - d['t0']} ticks to its removal; frames (frame, ticks) {fr}; "
              f"y from {ys[0]} (least {min(ys)}) to {ys[-1]}; lying still (last frame, last y) {len(still)} ticks; x on the window "
              f"{rows[-1][5]}")
    c = Counter((d["typ"], d["t1"] - d["t0"]) for d in out)
    print("  (type, ticks from kill to removal): " + " ".join(f"${t:02X}:{n}x{v}" for (t, n), v in sorted(c.items())))


if __name__ == "__main__":
    if sys.argv[1] != "muzzles":
        {"bullets": bullets, "deaths": deaths}[sys.argv[1]](sys.argv[2])


def muzzles(path):
    """each new projectile (a slot not seen the tick before) against the nearest shooter ($01, $02, $1D): its start's dy
    from the shooter's y, its direction; and the most projectiles of one start point (one shooter's burst) on one line"""
    prev = set()
    mz = Counter()
    per_src = Counter()
    for tick, cam, objs, projs in ticks(path):
        cur = set()
        by_src = defaultdict(Counter)
        for p in projs:
            slot, typ, x, y, d, sx, sy = int(p[0]), int(p[1], 16), int(p[3]), int(p[4]), int(p[5]), int(p[10]), int(p[11])
            if typ not in (1, 2):
                continue
            key = (slot, sx, sy)
            cur.add(key)
            if key not in prev:
                best = None
                for o in objs:
                    ot, ox, oy = int(o[1], 16), int(o[3]), int(o[4])
                    if ot in (0x01, 0x02, 0x1D, 0x2B) and abs(ox - sx) <= 40 and -80 <= sy - oy <= 40:
                        dd = abs(ox - sx) + abs(oy - sy) / 4
                        if best is None or dd < best[0]:
                            best = (dd, ot, int(o[7]), sy - oy)
                if best:
                    mz[(best[1], best[2], best[3], d)] += 1
            for l in range(y - 8, y + 8):
                by_src[(sx // 64, sy // 32)][l] += 1
        for src, c in by_src.items():
            per_src[max(c.values())] += 1
        prev = cur
    print(f"{path}: new projectiles of types 1-2 by (shooter type, its frame, start dy from its y, direction): count")
    for k, v in sorted(mz.items()):
        print(f"  ${k[0]:02X} frame {k[1]} dy {k[2]} dir {k[3]}: {v}")
    print(f"  one start point's projectiles on one line at once (ticks x sources): {dict(sorted(per_src.items()))}")


if __name__ == "__main__" and sys.argv[1] == "muzzles":
    muzzles(sys.argv[2])
