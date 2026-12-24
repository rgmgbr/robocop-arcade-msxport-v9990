#!/usr/bin/env python3
"""tools/v9k/hs1/hswire.py (hs1, 2026-12-20): a game's passages on the OPL4's wire (tools/v9k/hs1/hspass.tcl's OUT/wire.txt).
    hswire.py OUT                 the passages (each music request: the start-up before it, the seconds since the last sound's
                                  write and the last start-up), the start-ups against map 1's write by write, the pace
    hswire.py OUT --same OUT2     the same passages of another run: each tune's first writes compared (a PAUSE held before it)
    hswire.py OUT --check         exit 1 when the run leaves docs/HW_OPL4.md (verdict() below names each way it can)
"""
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import startup  # noqa: E402

FM_NS, WV_NS = 1654, 2598       # the YMF278B's waits after an access (56 and 88 master clocks of 33.8688 MHz)
NAMES = {1: "map 1", 2: "map 2", 3: "the bonus round", 4: "round 4", 5: "round 5", 6: "round 6", 7: "round 7", 8: "round 8", 9: "round 9"}
ROUNDS = 9                      # the rounds this edition has so far: a whole run shows each of them (raise it with each new one)
SILENT = 10.5                   # seconds: G1's limit (a run with F5 in the bonus round; played to its end, 25.3 s there)
FRONT, NAME = 0x05, 0x0A        # the front's request (the attract's tune), the name entry's
STANDARD = Path(__file__).resolve().parents[3] / "tests/data/hs1_startup.txt"


def parse(text):
    ev = []
    for l in text.splitlines():
        t, p, *r = l.split(" ")
        t = float(t)
        if p == "M":
            ev.append((t, "M", r[0], " ".join(r[1:])))
        elif p == "m":
            ev.append((t, "m", int(r[0]), int(r[1]), int(r[2])))
        else:
            ev.append((t, p, int(r[0], 16), int(r[1], 16), int(r[2]), int(r[3], 16), *map(int, r[4:8])))
    return ev


def load(d):
    return parse((Path(d) / "wire.txt").read_text())


def startups(ev):
    """each start-up: [time, its length, its caller and state, its writes [(part, register, value) or ("m", n, sum)], the state at its end,
    the passage it is for: the next tune's (a restart has cleared the round's number), or the state's]"""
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
    for s in out:
        s.append(next((where(e[3]) for e in ev if e[0] > s[0] and tune(e)), where(s[2])))
    return out


def tune(e):
    """a request for a tune (not the fade, not the stop)"""
    return e[1] == "M" and e[2] == "cmd" and e[3][:2] not in ("FE", "FF")


def registers(s):
    """a start-up's registers, without the wave memory's accesses"""
    return startup.registers([x for x in s[3] if x[0] != "m"])


def st(s, k):
    m = re.search(rf"\b{k} (\w+)", s)
    return m.group(1) if m else "?"


def where(s):
    r = int(st(s, "round"))
    return NAMES.get(r, f"round {r}") if r else "the front"


def note(ev, t):
    """the time of the first FM key on after t"""
    return next((x[0] for x in ev if x[0] > t and x[1] in ("0", "1") and 0xB0 <= x[2] <= 0xB8 and x[3] & 0x20), None)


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


def silences(ev, least):
    """[(from, to)]: every time over least seconds between two of the chip's sounds with no key on, FM or wave"""
    on, last, out = set(), None, []
    for e in ev:
        if e[1] in ("0", "1") and 0xB0 <= e[2] <= 0xB8 or e[1] == "w" and 0x68 <= e[2] < 0x80:
            k = (e[1], e[2])
            if e[3] & (0x80 if e[1] == "w" else 0x20):
                if not on and last is not None and e[0] - last > least:
                    out.append((last, e[0]))
                on.add(k)
            elif k in on:
                on.discard(k)
                last = e[0]
    return out


def tunes(ev):
    """each tune asked for: (time, place, request, its start-up or None, whether it is the passage's first)
    its start-up: the last one before it, when no other passage's tune came between"""
    su, out, last = startups(ev), [], None
    for e in filter(tune, ev):
        pl = where(e[3])
        s = next((x for x in reversed(su) if x[0] + x[1] <= e[0]), None)
        first = last is None or last[1] != pl
        last = (e[0], pl, int(e[3][:2], 16), s if s and s[5] == pl else None, first)
        out.append(last)
    return out


def pace(ev):
    """{(place, kind): [(ns from the last access to the select, status reads in it, ns from the select to the data, reads, PC)]}"""
    out, now, inst = {}, "the front", ""
    for e in ev:
        if e[1] == "M":
            if e[2] in ("init", "cmd"):
                now = where(e[3])
            inst = "the start-up's " if e[2] == "init" else "" if e[2] == "done" else inst
        elif e[1] == "m":
            out.setdefault((now, "memory bytes"), []).append((e[4], 1, e[4], 1, 0))
        else:
            out.setdefault((now, inst + ("wave" if e[1] == "w" else "FM")), []).append((e[6], e[7], e[8], e[9], e[5]))
    return out


def need(kind):
    return FM_NS if kind.endswith("FM") else WV_NS


def verdict(ev, standard=None, rounds=ROUNDS):
    """how the run leaves docs/HW_OPL4.md: a line for each way, none when it keeps to it"""
    bad, su, tu = [], startups(ev), tunes(ev)
    # a passage missing: a run that never came to it proves nothing of it
    seen = {t[1] for t in tu}
    bad += [f"{NAMES[r]}: not in the run (or without a tune)" for r in range(1, rounds + 1) if NAMES[r] not in seen]
    bad += [f"{n}: not in the run" for q, n in ((FRONT, "the front's tune"), (NAME, "the name entry's tune")) if not any(t[2] == q for t in tu)]
    # B1: the whole start-up before each passage's first tune
    for t, pl, rq, own, first in tu:
        if first and not own:
            bad.append(f"{pl}: its first tune (request {rq}, {t:.2f} s) without a start-up of its own")
        n = note(ev, t)
        if n is None or n - t > 0.5:
            bad.append(f"{pl}: the tune of {t:.2f} s (request {rq}) has no first note within half a second")
    # B2: every start-up map 1's, and map 1's the standard
    ref = next((s for s in su if s[5] == "map 1"), None)
    if ref:
        want = registers(ref)
        if standard is not None and startup.runs(want) != standard:
            bad.append("map 1's start-up is not the standard's (tests/data/hs1_startup.txt)")
        for s in su:
            if registers(s) != want:
                bad.append(f"{s[5]}: its start-up at {s[0]:.2f} s is not map 1's: {other(registers(s), want)}")
            if st(s[4], "opl_on") != st(ref[4], "opl_on"):
                bad.append(f"{s[5]}: its start-up at {s[0]:.2f} s leaves opl_on {st(s[4], 'opl_on')}, map 1's {st(ref[4], 'opl_on')}")
    else:
        bad.append("map 1: no start-up")
    # A: each access after a status read and after the chip's wait; no deadline passed
    for (pl, kind), v in pace(ev).items():
        g = min(min(x[0], x[2]) for x in v)
        if g < need(kind):
            bad.append(f"{pl}: {kind}: {g} ns between two accesses, under the chip's {need(kind)}")
        if min(min(x[1], x[3]) for x in v) < 1:
            bad.append(f"{pl}: {kind}: an access with no status read before it")
    # G1: a way between two passages keeps the chip silent no longer than round 1 to 2's (9.8 s on the real machine, 9.91 s from key to key here)
    bad += [f"the OPL4 silent for {t1 - t0:.1f} s, {t0:.2f} to {t1:.2f} s" for t0, t1 in silences(ev, SILENT)]
    late = next((e for e in ev if su and e[0] > su[0][0] and e[1] == "M" and st(e[3], "op_fix") not in ("?", "00")), None)     # (before: the power-on's RAM)
    if late:
        bad.append(f"{where(late[3])}: a deadline of the chip's status passed (op_fix {st(late[3], 'op_fix')} at {late[0]:.2f} s)")
    return bad


def other(w, want):
    """where two lists of writes part"""
    k = next((i for i, (x, y) in enumerate(zip(w, want)) if x != y), min(len(w), len(want)))
    at = lambda l: "%s %02X=%02X" % l[k] if k < len(l) else "its end"
    return f"{len(w)} registers against {len(want)}, the first other at {k}: {at(w)} / {at(want)}"


def show(ev):
    su = startups(ev)
    ref = next((s for s in su if s[5] == "map 1"), None)
    print("START-UPS (time, length, for, registers written, against map 1's)")
    for s in su:
        w = registers(s)
        d = "-" if not ref else "map 1's, write by write" if w == registers(ref) else other(w, registers(ref))
        print(f"  {s[0]:8.3f} {s[1] * 1000:7.1f} ms  {s[5]:16s} {len(w):5d} + {sum(x[1] for x in s[3] if x[0] == 'm')} memory bytes  "
              f"opl_on {st(s[4], 'opl_on')}  from {s[2].split(' ')[1]} bank {s[2].split(' ')[3]} im {st(s[2], 'im')} iff {st(s[2], 'iff')}  {d}")
    print("TUNES (the start-up before each: the seconds since its end; the chip's silence before it; to the first key on)")
    for t, pl, rq, own, first in tunes(ev):
        q, n = silence(ev, t), note(ev, t)
        print(f"  {t:8.3f} {pl:16s} tune {rq:2d}  start-up {'NONE OF ITS OWN' if not own else format(t - own[0] - own[1], '7.2f') + ' s before'}  "
              f"silence {'-' if q is None else format(q, '7.2f')} s  first note {'-' if n is None else format((n - t) * 1000, '5.1f')} ms{'' if first else '  (later in the passage)'}")
    print("SILENCES over 3 s (no key on, FM or wave): " + ", ".join(f"{a:.2f}-{b:.2f} {b - a:.2f} s" for a, b in silences(ev, 3)))
    print("THE PACE (nanoseconds, the shortest): last access to select, select to data; the fewest status reads in each; the writes' PCs")
    for (pl, kind), v in pace(ev).items():
        pcs = Counter(x[4] for x in v)
        print(f"  {pl:16s} {kind:20s} {len(v):6d} writes  {min(x[0] for x in v):6d} {min(x[2] for x in v):6d} ns  reads {min(x[1] for x in v)} "
              f"{min(x[3] for x in v)}  {' '.join('%04X' % p for p, _ in pcs.most_common(4))}")


def same(ev, e2):
    """the tunes of two runs, each one's FM writes of its first 6 s"""
    print("THE SAME PASSAGES, the other run")
    left, ok = tunes(e2), True
    fm = lambda E, t: [x[1:4] for x in E if t < x[0] < t + 6 and x[1] in ("0", "1")]
    for t in tunes(ev):
        o = next((x for x in left if x[1:3] == t[1:3]), None)
        if not o:
            print(f"  {t[1]:16s} tune {t[2]:2d}: not in the other run")
            continue
        left = left[left.index(o) + 1:]
        x, y = fm(ev, t[0]), fm(e2, o[0])
        n = next((i for i, (p, q) in enumerate(zip(x, y)) if p != q), min(len(x), len(y)))
        ok = ok and n >= min(len(x), len(y)) - 24       # (the last tick of the 6 s falls in one run only)
        print(f"  {t[1]:16s} tune {t[2]:2d}: {len(x)} and {len(y)} FM writes in its first 6 s, the first {n} the same")
    return ok


def main(a):
    ev = load(a[0])
    show(ev)
    if "--same" in a:
        same(ev, load(a[a.index("--same") + 1]))
    if "--check" in a:
        bad = verdict(ev, STANDARD.read_text().split())
        for b in bad:
            print("DEPARTURE:", b)
        print(f"{len(bad)} departures" if bad else "OK: every passage as docs/HW_OPL4.md")
        return bool(bad)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
