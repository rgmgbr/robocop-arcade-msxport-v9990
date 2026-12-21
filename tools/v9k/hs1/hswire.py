#!/usr/bin/env python3
"""tools/v9k/hs1/hswire.py (hs1, 2026-12-20): a game's passages on the OPL4's wire (tools/v9k/hs1/hspass.tcl's OUT/wire.txt).
    hswire.py OUT                 the passages (each music request: the start-up before it, the seconds since the last sound's
                                  write and the last start-up), the start-ups against map 1's write by write, the pace
    hswire.py OUT --same OUT2     the same passages of another run: each tune's first writes compared (a PAUSE held before it)
    hswire.py OUT --check         exit 1 when a passage leaves docs/HW_OPL4.md: a round, the bonus round, the name entry or the
                                  front whose music starts without the whole start-up since the last passage, a start-up that writes
                                  other registers than map 1's, an access under the chip's waits
"""
import re
import sys
from collections import Counter
from pathlib import Path

FM_NS, WV_NS = 1654, 2598       # the YMF278B's waits after an access (56 and 88 master clocks of 33.8688 MHz)
NAMES = {1: "map 1", 2: "map 2", 3: "the bonus round", 4: "round 4", 5: "round 5"}


def load(d):
    ev = []
    for l in (Path(d) / "wire.txt").read_text().splitlines():
        t, p, *r = l.split(" ")
        t = float(t)
        if p == "M":
            ev.append((t, "M", r[0], " ".join(r[1:])))
        elif p == "m":
            ev.append((t, "m", int(r[0]), int(r[1]), int(r[2])))
        else:
            ev.append((t, p, int(r[0], 16), int(r[1], 16), int(r[2]), int(r[3], 16), *map(int, r[4:8])))
    return ev


def startups(ev):
    """each start-up: (time, its length, its caller and state, its writes [(part, register, value) or ("m", n, sum)])"""
    out, cur = [], None
    for e in ev:
        if e[1] == "M" and e[2] == "init":
            cur = [e[0], None, e[3], []]
        elif e[1] == "M" and e[2] == "done" and cur:
            cur[1] = e[0] - cur[0]
            cur.append(e[3])
            out.append(cur)
            cur = None
        elif cur and e[1] != "M":
            cur[3].append(e[1:4])
    return out


def st(s, k):
    m = re.search(rf"\b{k} (\w+)", s)
    return m.group(1) if m else "?"


def where(s):
    r, m = int(st(s, "round")), int(st(s, "map"))
    return NAMES.get(r, f"round {r}") if r else "the front"


def silence(ev, t):
    """the seconds since the chip last had a key on (an FM channel's B0h bit 5, a wave slot's 68h bit 7), before t"""
    on, last = set(), None
    for e in ev:
        if e[0] >= t:
            break
        if e[1] in ("0", "1") and 0xB0 <= e[2] <= 0xB8 or e[1] == "w" and 0x68 <= e[2] < 0x80:
            k = (e[1], e[2])
            bit = 0x80 if e[1] == "w" else 0x20
            if e[3] & bit:
                on.add(k)
            elif k in on:
                on.discard(k)
                last = e[0]
    return 0.0 if on else (t - last if last is not None else None)


def main():
    a = sys.argv[1:]
    ev = load(a[0])
    su = startups(ev)
    ref = next((s for s in su if where(s[2]) == "map 1"), None)
    bad = []
    print("START-UPS (time, length, for, registers written, against map 1's)")
    for s in su:
        w = [x for x in s[3] if x[0] != "m"]
        d = "-"
        if ref:
            rw = [x for x in ref[3] if x[0] != "m"]
            k = next((i for i, (x, y) in enumerate(zip(w, rw)) if x != y), None)
            d = "the same, write by write" if w == rw else f"{len(w)} against {len(rw)}, the first other at {k}: " \
                f"{'%s %02X=%02X' % w[k] if k is not None else '-'} / {'%s %02X=%02X' % rw[k] if k is not None else '-'}"
        mem = sum(x[1] for x in s[3] if x[0] == "m")
        print(f"  {s[0]:8.3f} {s[1] * 1000:7.1f} ms  {where(s[2]):16s} {len(w):5d} + {mem} memory bytes  opl_on {st(s[4], 'opl_on')}  "
              f"from {s[2].split(' ')[1]} bank {s[2].split(' ')[3]} im {st(s[2], 'im')} iff {st(s[2], 'iff')}  {d}")
    print("MUSIC REQUESTS (the start-up before each, the seconds since its end, since the chip's last sound, to the first key on)")
    cmds = [e for e in ev if e[1] == "M" and e[2] == "cmd"]
    prev_place, ntune = None, 0
    for e in cmds:
        rq = e[3].split(" ")[0]
        pl = where(e[3])
        s = [x for x in su if x[0] < e[0]]
        first = next((x[0] for x in ev if x[0] > e[0] and x[1] in ("0", "1") and 0xB0 <= x[2] <= 0xB8 and x[3] & 0x20), None)
        if rq in ("FE", "FF"):
            print(f"  {e[0]:8.3f} {pl:16s} {'fade' if rq == 'FE' else 'stop'}")
            continue
        since = e[0] - s[-1][0] - s[-1][1] if s else None
        fresh = bool(s) and where(s[-1][2]) == pl and (pl != prev_place or ntune == 0 or s[-1][0] > last_cmd)
        note = ""
        if pl != prev_place and not (s and where(s[-1][2]) == pl):
            note = "  <- NO START-UP OF ITS OWN"
            bad.append(f"{pl}: its first tune (request {rq}, {e[0]:.2f} s) without a start-up of its own")
        q = silence(ev, e[0])
        print(f"  {e[0]:8.3f} {pl:16s} tune {int(rq, 16):2d}  start-up {since:7.2f} s before  silence {'-' if q is None else format(q, '7.2f')} s  "
              f"first note {'-' if first is None else format((first - e[0]) * 1000, '5.1f')} ms{note}")
        prev_place, last_cmd, ntune = pl, e[0], ntune + 1
    if ref:
        rw = [x[:2] for x in ref[3] if x[0] != "m"]
        for s in su:
            if [x[:2] for x in s[3] if x[0] != "m"] != rw and st(s[4], "opl_on") == st(ref[4], "opl_on") and not any(x[0] == "m" for x in s[3]):
                bad.append(f"{where(s[2])}: its start-up at {s[0]:.2f} s writes other registers than map 1's")
    print("THE PACE (nanoseconds, the shortest): last access to select, select to data; status reads before each, the fewest; the writes' PCs")
    seg, cur = [], "power-on"
    place = {}
    now = "the front"
    inst = False
    for e in ev:
        if e[1] == "M":
            if e[2] == "init":
                inst = True
                now = where(e[3])
            elif e[2] == "done":
                inst = False
            elif e[2] == "cmd":
                now = where(e[3])
            continue
        if e[1] == "m":
            place.setdefault((now, "memory bytes"), []).append((e[4], 0, e[4], 0, 0))
            continue
        k = (now, ("the start-up's " if inst else "") + ("wave" if e[1] == "w" else "FM"))
        place.setdefault(k, []).append((e[6], e[7], e[8], e[9], e[5]))
    for (pl, kind), v in place.items():
        g1, n1, g2, n2 = min(x[0] for x in v), min(x[1] for x in v), min(x[2] for x in v), min(x[3] for x in v)
        pcs = Counter(x[4] for x in v)
        need = WV_NS if "wave" in kind or "memory" in kind else FM_NS
        flag = ""
        if min(g1, g2) < need:
            flag = "  <- UNDER THE CHIP'S WAIT"
            bad.append(f"{pl}: {kind}: {min(g1, g2)} ns between two accesses, under {need}")
        print(f"  {pl:16s} {kind:20s} {len(v):6d} writes  {g1:6d} {g2:6d} ns  reads {n1} {n2}  "
              f"{' '.join('%04X' % p for p, _ in pcs.most_common(4))}{flag}")
    if "--same" in a:
        e2 = load(a[a.index("--same") + 1])
        c2 = [e for e in e2 if e[1] == "M" and e[2] == "cmd"]
        print("THE SAME PASSAGES, the other run")
        key = lambda x: (where(x[3]), x[3].split(" ")[0])
        for e in cmds:
            if key(e)[1] in ("FE", "FF"):
                continue
            o = next((x for x in c2 if key(x) == key(e)), None)
            if not o:
                print(f"  {key(e)}: not in the other run")
                continue
            c2 = c2[c2.index(o) + 1:]
            fm = lambda E, t: [(round((x[0] - t) * 60), *x[1:4]) for x in E if t < x[0] < t + 6 and x[1] in ("0", "1")]
            x, y = fm(ev, e[0]), fm(e2, o[0])
            n = next((i for i, (p, q) in enumerate(zip(x, y)) if p[1:] != q[1:]), min(len(x), len(y)))
            print(f"  {key(e)[0]:16s} tune {int(key(e)[1], 16):2d}: {len(x)} and {len(y)} FM writes in its first 6 s, the first {n} the same")
    if "--check" in a:
        for b in bad:
            print("DEPARTURE:", b)
        print("OK: every passage as docs/HW_OPL4.md" if not bad else f"{len(bad)} departures")
        sys.exit(1 if bad else 0)


main()
