#!/usr/bin/env python3
"""Round 9's end (ED-209 with the missiles $25 and $26, the kidnapper $27, the president $28, the talk) in the small machine beside MAME's recordings, tick by
tick and field by field (step ot5).

    OT_RUNS=<recordings> python3 -I tools/v9k/ot5/fight9.py PREFIX [RUN ...] [--jobs 2] [--show 12] [--from N] [--to N]

PREFIX: a build's files (build/rom/game_v9k_test67_d4). Each recording's keys play the ROM from the round's start (tools/v9k/ot4/r9cmp.py play), his place put on
MAME's at every parting, and from the tick the two men appear (camera x 464) to the recording's end (the program's own command $C0 after the talk) each tick is compared:
  $25          x, y, frame, facing, action, timer, stride, energy, the hit's flash, the pause of the touch, the punch's mark, weapon 2's and 3's mark, the gun's frame,
               direction and counter, the tube, the stomp's stop; dying: the script's step and its count (all of them words of the object's $48 bytes in raw.txt)
  the missiles their places (with the fraction), their directions, in their slots' order
  the men      x (with the fraction), frame, facing, action, timer, the count of the feet, +$27 (the kidnapper's: 4 pistol, 5 a target; the president's: the shield)
  the shots    all of the enemies' by type and place, his own by their places; the explosions by their place and the tick they begin
  the sounds   $0B, $1D, $20, $21, $25, $28, $3F, $41, $48, $4A, $4B, $4C, the voices, on MAME's own tick; the tunes $38, $39 and the fade
  the bar      the cells lit, from the energy of the tick before ($343A), and in MAME's text layer every 20 ticks
  the end      the ticks of the end's states 1, 4, 6 and the last one, the talk's words as MAME's text layer has them every 20 ticks
  him          his place and state, the camera, the locks, the hits on him, the points
The length of the kidnapper's walk (a random word) is MAME's own, put in on its first tick. A line a run, then what differs. Exit code 1 when anything does."""
import collections
import os
import re
import struct
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "ot4"), str(HERE.parent / "ot2")]
import r9cmp  # noqa: E402  (first: it sets the recordings' folder)
from r9cmp import r7cmp, r8cmp  # noqa: E402
from r8cmp import Build  # noqa: E402
from r9pilot import rules  # noqa: E402

RUNS = "n9n n9q n9f n9k n9kn n9kb n9d5 n9d6 n9d7 n9d9 n9d10".split()
RUNDIR = Path(os.environ["JY_RUNS"])
VOICE = {0x42, 0x43, 0x44, 0x4E}
SOUNDS = {0x0B, 0x1D, 0x20, 0x21, 0x25, 0x28, 0x3F, 0x41, 0x48, 0x4A, 0x4B, 0x4C} | VOICE
F25 = "x y frame face act timer stride energy green cool punch mark gun dir count tube stop".split()
F26 = "x xf y yf dir".split()
F27 = "x xf frame face act timer count tg".split()
F28 = "x xf frame face count shield".split()
TUNE = {0xFE: 0xE0, 2: 0x38, 9: 0x39}                                          # the port's requests of music and the program's commands for them ($E0 the first of the fade's)
END = {1: 1, 4: 4, 6: 6}                                                       # the end's states told by the port (msx/kid27.inc k7_end) and by $FFB235


def raw(run):
    """{tick: {slot: its 72 bytes}} of the four types"""
    d = {}
    for ln in (RUNDIR / run / "raw.txt").open():
        if ln.startswith("T "):
            f = ln.split("|")
            d[int(f[0].split()[1])] = {int(s): bytes.fromhex(b) for s, b in re.findall(r"(\d+):([0-9a-f]+)", f[2]) if b[:2] in ("25", "26", "27", "28")}
    return d


def of(objs, t):
    return [b for _, b in sorted(objs.items()) if b[0] == t]


def mame(b):
    w = lambda o: b[o] << 8 | b[o + 1]
    d = dict(x=w(2), xf=b[4], y=w(6), yf=b[8], frame=b[0x12], face=b[0x14], act=b[0x18], timer=w(0x1A), stride=w(0x1C), count=w(0x1C), energy=b[0x17], green=b[0x2B], cool=b[0x36], punch=b[0x31] & 1,
             mark=bool(b[0x2A]), gun=b[0x38], dying=b[0x16], tg=b[0x27], shield=b[0x27])
    if b[0] == 0x25:
        d.update(dir=b[0x45], count=b[0x46], tube=b[0x40], stop=b[0x41])
    if b[0] == 0x26:
        d["dir"] = b[0x12] - 1 & 15
    return d


def port(m, f):
    """what stands in the port's RAM: ED-209, the missiles, the men, the phase"""
    p = lambda n, k=1: m.peek(f[n], k)
    d = {"on": p("e5_on"), "ph": m.peek("ED_PH"), "end": p("k7_end"), "step": p("t7_td"), "ev": m.peek("clr_ev")}
    d[0x25] = dict(x=p("e5_x", 2), y=p("e5_y", 2), frame=p("e5_f"), face=p("e5_face"), act=p("e5_act"), timer=p("e5_tk", 2), stride=p("e5_str"), energy=p("e5_hp"), green=max(0, p("e5_fl") - 1),
                   cool=p("e5_cool"), punch=p("E5_PH"), mark=bool(p("e5_mk")), gun=p("e5_gf"), dir=p("e5_dir"), count=p("e5_gc"), tube=p("e5_tube"), stop=p("e5_stop"), die=p("e5_die"), dw=p("e5_dw"),
                   lf=p("e5_lf"))
    r = []
    for i in range(f["M26_N"] if d["on"] > 1 else 0):
        a = f["M26"] + f["M26_LEN"] * i
        if m.peek(a):
            r.append(dict(x=m.peek(a + 2, 2), xf=m.peek(a + 1), y=m.peek(a + 5, 2), yf=m.peek(a + 4), dir=m.peek(a + 11)))
    d[0x26] = r
    act, tk, n = p("k7_act"), p("k7_tk", 2), p("k7_n")
    d[0x27] = dict(x=p("k7_x", 2), xf=p("k7_xf"), frame=p("k7_f"), face=p("k7_face"), act=act, count=(p("k7_an") - 1) & 255, tg=p("k7_tg"), new=p("k7_new"),
                   timer={4: 48 - tk, 5: n, 6: 8 - tk, 8: 16 - tk, 9: n}.get(act) if not p("k7_new") else 0)
    d[0x28] = dict(x=p("k8_x", 2), xf=p("k8_xf"), frame=p("k8_f"), face=p("k8_fc"), count=(p("k8_an") - 1) & 255 if not p("k7_end") else p("k8_c"), shield=p("k8_sh"))
    d["walk"] = act == 5 and not p("k7_new")
    return d


def cells(e, step):
    n = 1 if e else 0
    e = max(0, e - step)
    while n and n < 8 and e >= step:
        n, e = n + 1, e - step
    return n


def text_rows(run, t):
    f = RUNDIR / run / f"v9k_text_{t:05d}.bin"
    if not f.exists():
        return None
    v = struct.unpack(">1024H", f.read_bytes()[:2048])
    return [v[32 * r:32 * r + 32] for r in range(32)]


class Play:
    """a recording played in the port: b, f the build and its labels; tr, R MAME's ticks and objects; T the boss point's tick, t0 the men's first; ends, fin the end's ticks; lg
    the play's log; P {tick: port()}, bar, lock; tune the music asked for; right, poked what was put right"""


def playback(prefix, run, until=None, build=None, extra=None):
    """the run's keys played in the port, UNTIL a tick or to its end; EXTRA(m, n, d) is called at every tick from the men's first on"""
    r8cmp.RUN[0] = run
    p = Play()
    bd = p.b = build or Build(prefix)
    f = p.f = {**bd.g, **rules(bd)}
    R, tr = raw(run), r9cmp.trace(run)
    die = run.startswith("n9d")
    end, new = r9cmp.death(tr) if die else (None, None)
    r7cmp.CUT[0] = p.new = new                                                  # (he dies in it: his new life's still ticks of the gun draw left out)
    p.dead = end
    if new:
        tr = {r7cmp.at(n): q for n, q in tr.items() if n <= new or r7cmp.at(n)}
        R = {r7cmp.at(n): q for n, q in R.items() if n <= new or r7cmp.at(n)}
    p.T = r9cmp.boss(tr)
    t0 = p.t0 = min(n for n in R if of(R[n], 0x27))
    P, bar, lock, tune, poked, right = p.P, p.bar, p.lock, p.tune, p.poked, p.right = {}, {}, {}, [], set(), []
    p.kept, over = [], []
    even = tr[p.T]["cx"] == 512                                                 # (the camera comes to rest at 514 in this run; the port's is at 515 in every one)

    def look(m, n):
        if n < t0 - 1:
            return
        if n == t0 - 1:
            m.stop_at(f["e9_tune"], bd.g["FAR58_BANK"], lambda q: tune.append((max(P) + 1, q.L.m_get(q.m, 9))))
            m.stop_at(f["k7_over"], bd.g["FAR58_BANK"], lambda q: over.append(max(P) + 1))
        d = P[n] = port(m, f)
        bar[n], lock[n] = (m.peek("b_on"), m.peek("b_hp"), m.peek("b_step")), m.peek("cam_blk")
        o = of(R.get(n, {}), 0x27)
        if d["walk"] and not P.get(n - 1, {}).get("walk") and o and o[0][0x18] == 5:       # the random word is MAME's own
            m.poke(f["k7_n"], mame(o[0])["timer"])
            d[0x27]["timer"] = mame(o[0])["timer"]
        if o and o[0][0x17] > 1 and o[0][0x18] == 8 and d[0x27]["act"] == 9:    # (the pilot has given him more energy than one: hit, he kneels on)
            for k, v in (("k7_act", 8), ("k7_f", 4), ("k7_tg", 5), ("k8_sh", 0)):
                m.poke(f[k], v)
            p.kept.append(n)
            d = P[n] = port(m, f)
        r, r0 = of(R.get(n, {}), 0x25), of(R.get(n - 1, {}), 0x25)
        if new and n == new + 1 and r:                                          # (the pause of the touch stands still a tick longer than the ticks left out)
            m.poke(f["e5_cool"], mame(r[0])["cool"])
            d[0x25]["cool"] = mame(r[0])["cool"]
        if even and r and d["on"] == 2 and not d[0x25]["die"]:                  # (a dot to the left of the port's place he is pushed against the picture's edge: what a blow or a touch
            q = mame(r[0])                                                      #  then does a tick earlier or later is put right, and told)
            if (q["energy"], q["cool"]) != (d[0x25]["energy"], d[0x25]["cool"]) and q["energy"]:
                right.append(n)
                m.poke(f["e5_hp"], q["energy"])
                m.poke(f["e5_cool"], q["cool"])
        if r and (r0 and r0[0][0x17] - r[0][0x17] > 12 or r0 and r[0][0x17] > r0[0][0x17] or not r0 and r[0][0x17] != 60):     # (the pilot set its energy there)
            m.poke(f["e5_hp"], r[0][0x17])
            d[0x25]["energy"] = r[0][0x17]
            poked.add(n)
        if extra:
            extra(m, n, d)
    snd, p.voices = collections.defaultdict(list), collections.defaultdict(list)
    p.snd = snd
    for ln in (RUNDIR / run / "sound.txt").read_text().splitlines():
        v = ln.split()
        if ln[0] != "#":
            snd[r7cmp.at(int(v[2]))].append(int(v[3], 16))
            if int(v[3], 16) in VOICE:
                p.voices[int(v[2])].append(int(v[3], 16))
    ends = p.ends = states(run, tr)
    fin = p.fin = next((n for n in sorted(snd) if ends.get(6) and n > ends[6] and 0xC0 in snd[n]), None)
    last = p.last = min(x for x in (until, max(R), fin) if x)
    if fin and not until:                                                       # (the recording's last tick is the one before the program's own $C0)
        for n in range(max(tr) + 1, fin + 4):
            tr[n] = dict(tr[n - 1], k="")
    p.tr, p.R = tr, R
    p.lg = r9cmp.play(prefix, run, tr, until=fin + 3 if fin and not until else last, force=True, poke=look, die=die, build=bd)
    for n in over[:1]:                                                          # (that tick ends the round's loop: no tick behind it)
        P[n] = dict(P[n - 1], end=7)
    return p


def fight(prefix, run, show=12, a=0, b=None, build=None):
    """(what was compared, a line; {what differs: how many times}; [the first SHOW of each])"""
    z = playback(prefix, run, b, build)
    P, R, tr, lg, bar, lock, tune, snd, ends, fin, last, bp, t0, new, right = z.P, z.R, z.tr, z.lg, z.bar, z.lock, z.tune, z.snd, z.ends, z.fin, z.last, z.T, z.t0, z.new, z.right
    ks = [n for n in range(max(t0, a or 0), last + 1) if n in R and n in P]
    out, bad = [], collections.Counter()

    def tell(n, what, *v):
        bad[what] += 1
        if bad[what] <= show:
            out.append((n, what, *v))
    same, seen = collections.Counter(), collections.Counter()

    def field(n, who, q, p, names):
        d = [f"{k} {q[k]}/{p[k]}" for k in names if q[k] != p[k]]
        seen[who] += 1
        same[who] += not d
        for k in d:
            tell(n, f"{who} " + k.split()[0], f"(MAME/port) {k}")
    for n in ks:
        o, p = R[n], P[n]
        for t, there in ((0x25, p["on"] == 2), (0x27, 0 < p[0x27]["act"] < 10), (0x28, p[0x27]["act"] > 0)):
            q = of(o, t)
            if bool(q) != there:
                tell(n, f"${t:02X} there", "MAME " + ("there" if q else "not there"))
            if not q or not there:
                continue
            q, d = mame(q[0]), dict(p[t])
            names = {0x25: F25, 0x27: F27, 0x28: F28}[t]
            if t == 0x25 and q["dying"]:                                        # (the script's step and count in the action and the timer; the rest is at rest)
                d.update(act=d["die"] - 1, timer=d["dw"])
                names = "x y frame face energy green gun act timer".split()
            if t == 0x27 and q["dying"]:
                d["act"] = d["frame"] - 4
                names = "x frame act timer".split()
            elif t == 0x27 and q["act"] not in (4, 5, 6, 8):
                names = [k for k in names if k != "timer"]
            field(n, f"${t:02X}", q, d, names)
        qs, ps = [q for q in (mame(e) for e in of(o, 0x26)) if not q["dying"]], p[0x26]       # (its object stands two ticks more without a picture, frame F2h)
        seen["$26"] += len(qs)
        if len(qs) != len(ps):
            tell(n, "$26 there", f"MAME {[(e['x'], e['y']) for e in qs]}, port {[(e['x'], e['y']) for e in ps]}")
        else:
            key = lambda e: tuple(e[k] for k in F26)
            for q, e in zip(sorted(qs, key=key), sorted(ps, key=key)):
                d = [f"{k} {q[k]}/{e[k]}" for k in F26 if q[k] != e[k]]
                same["$26"] += not d
                for k in d:
                    tell(n, "$26 " + k.split()[0], f"(MAME/port) {k}")
    for n in ks:                                                                # his place, the camera
        q, p = tr[n], lg.T[n]
        if (q["cx"], q["cy"]) != (p["cx"], p["cy"]):
            tell(n, "the camera", f"MAME {q['cx'], q['cy']}, port {p['cx'], p['cy']}")
        if n > bp and int(q["lk2"], 16) & 15 != lock[n] & 15:                   # ($FFB540)
            tell(n, "the locks", f"MAME {q['lk2']}, port {lock[n]:02x}")
        if (q["x"], q["y"], q["st"]) != (p["x"], p["y"], 0 if p["st"] == 5 and P[n]["end"] else p["st"]):      # (5: the port's own for the holster at a round's end)
            tell(n, "he", f"MAME {q['x'], q['y'], q['st']}, port {p['x'], p['y'], p['st']}")
    M = r7cmp.shots_m(run, ks[0], ks[-1])                                       # the shots
    shots = collections.Counter()
    for n in ks:
        x = collections.Counter(e[:3] for e in M.get(n, []))
        y = collections.Counter((e[0], e[3] | e[4] << 8, e[6] | e[7] << 8) for e in lg.E.get(n, []))
        shots.update(e[0] for e in x.elements())
        for e in (x - y).elements():
            tell(n, f"shot {e[0]}", "MAME alone", e[1:])
        for e in (y - x).elements():
            tell(n, f"shot {e[0]}", "port alone", e[1:])
    b0 = lambda d: {(n, x, y) for n in ks for (_, x, y) in d(n) if not any((x, y) == w[1:] for w in d(n - 1))}
    X, Y = (b0(lambda n: [(o["frame"], o["x"], o["y"]) for o in tr[n]["objs"].values() if o["type"] == 0x0E] if n in tr else []), b0(lambda n: lg.X.get(n, [])))
    for e in sorted(X - Y):
        tell(e[0], "explosion", "MAME alone", e[1:])
    for e in sorted(Y - X):
        tell(e[0], "explosion", "port alone", e[1:])
    Z = collections.defaultdict(collections.Counter)                            # the sounds: MAME's by the tick, the port's by the tick
    for n, s in lg.Z:
        Z[n][r7cmp.PSEUDO[s - 0x50] if 0x50 <= s < 0x64 else s] += 1
    heard = collections.Counter()
    if new:                                                                     # (the voices' count goes on in the ticks of the gun draw, which the port does not have)
        for n in range(new, ks[-1] + 1):
            snd[n] = [s for s in snd.get(n, []) if s not in VOICE] + z.voices.get(n, [])
    for n in ks:
        for s in sorted(SOUNDS):
            x, y = snd[n].count(s), Z[n][s] and not (n in z.kept and s == 0x48)
            heard[s] += bool(x)
            if bool(x) != bool(y):
                tell(n, f"sound ${s:02X}", "MAME alone" if x else "port alone")
    tunes = [(n, TUNE[v]) for n, v in tune]
    want = [(n, s) for n in ks for s in snd[n] if s in (0x38, 0x39) and not (new and n > new)]       # (a continue starts the tune again; the port's new life does not)
    if want != [e for e in tunes if e[1] != 0xE0]:
        tell(0, "the tunes", "MAME", [(n, hex(s)) for n, s in want], "port", [(n, hex(s)) for n, s in tunes])
    texts = 0
    unseen = set()                                                              # (the arcade writes the bar at a loss alone: what the pilot does is not seen before the next one)
    for k in z.poked:
        unseen |= set(range(k - 1, next((n for n in ks if n > k and of(R[n], 0x25) and of(R[n], 0x25)[0][0x2B]), k) + 2))
    for n in ks[1:]:                                                            # the bar
        e = of(R[n - 1], 0x25)
        on, hp, step = bar[n]
        have = cells(hp, step) if on else -1
        if e and n - 1 not in z.poked and have != cells(e[0][0x17], 7):
            tell(n, "bar", f"MAME {cells(e[0][0x17], 7)} cells, port {have}")
        q = text_rows(run, n) if n + 1 in bar and not (new and n >= new - 20) and n not in unseen else None
        if q:                                                                   # (read once the next tick has written it)
            texts += 1
            q = sum(v == 0x2064 for v in q[30][13:21]) if q[30][8] == 0x2045 else -1
            on, hp, step = bar[n + 1]
            have = cells(hp, step) if on else -1
            if q != have:
                tell(n, "bar's text", f"MAME {q}, port {have}")
    first = {s: next((n for n in sorted(P) if n >= ks[0] and P[n]["end"] >= s), None) for s in (1, 4, 6, 7)}
    for s in (1, 4, 6):
        if ends.get(s) and ends[s] <= last and first[s] != ends[s]:
            tell(ends[s], f"the end's state {s}", f"MAME {ends[s]}, port {first[s]}")
    if fin and not b and first[7] != fin:
        tell(fin, "the end", f"MAME {fin}, port {first[7]}")
    v = [(r7cmp.at(int(ln.split()[1])), int(re.search(r" pt (\w+)", ln)[1])) for ln in (RUNDIR / run / "trace.txt").read_text().splitlines() if ln.startswith("T ")]
    pm = [(n, q - p) for (_, p), (n, q) in zip(v, v[1:]) if q != p and n in range(ks[0] + 1, ks[-1] + 1)]
    pp = [y for y in lg.Y if ks[0] < y[0] <= ks[-1]]
    if new:
        pm, pp = [e for e in pm if e[0] < new], [e for e in pp if e[0] < new]    # (the arcade's continue takes his points)
    if pm != pp:
        for e in sorted(set(pm) ^ set(pp)):
            tell(e[0], "points", "MAME alone" if e in pm else "port alone", e[1])
    hits, was = set(), 0
    for ln in (RUNDIR / run / "raw.txt").open():
        v = ln.split("|")
        if len(v) > 1 and v[0].startswith("T"):
            r, n = bytes.fromhex(v[1].replace("R", "").strip()), r7cmp.at(int(v[0].split()[1]))
            if len(r) > 0x28:
                if (r[0x28] == 8 or r[0x28] > was) and n in range(ks[0], ks[-1] + 1):
                    hits.add(n)
                was = r[0x28]
    mine = {n for n in lg.I if ks[0] <= n <= ks[-1]}
    for n in sorted(hits ^ mine):
        tell(n, "hit on him", "MAME alone" if n in hits else "port alone")
    line = (f"{run}: ticks {ks[0]} to {ks[-1]} (T {bp}): the same: " + ", ".join(f"{k} {same[k]} of {seen[k]}" for k in ("$25", "$26", "$27", "$28")) + f"; shots {dict(shots)}; explosions {len(X)}; sounds "
            f"{ {f'${s:02X}': c for s, c in sorted(heard.items()) if c} }; tunes {[(n, hex(s)) for n, s in tunes]}; hits on him {len(hits)}; points {sum(e[1] for e in pm)} (in hex digits); the bar's text {texts}; "
            f"the end {ends} {fin}, the port's {first}; forced {len([j for j in lg.J if j[0] >= t0])}; put right {len(right)} {right[:8]}, kept alive {len(z.kept)}; {lg.Q}" + (f"; notes {lg.notes[:300]}" if lg.notes else "") + (f"; ended: {lg.end}" if lg.end and lg.n < last else ""))
    return line, dict(bad), sorted(out, key=lambda e: e[0])


def states(run, tr):
    """{the end's state ($FFB235): its first tick}"""
    d = {}
    for ln in (RUNDIR / run / "trace.txt").open():
        if ln.startswith("T "):
            s = int(re.search(r"\| G st (\w+)", ln)[1], 16)
            n = r7cmp.at(int(ln.split()[1]))
            for k in range(1, s + 1):
                d.setdefault(k, n)
    return d


def one(prefix, run, show, a, b):
    line, bad, out = fight(prefix, run, show, a, b)
    print(line)
    print("  differs:", bad or "nothing")
    for e in out:
        print("   ", *e)
    return 1 if bad else 0


def main():
    a = sys.argv[1:]
    opt = lambda k, d: int(a.pop(a.index(k) + 1)) if k in a and (a.index(k) + 1) < len(a) else d
    show, jobs, lo, hi = opt("--show", 12), opt("--jobs", 1), opt("--from", 0), opt("--to", 0)
    a = [v for v in a if v[:2] != "--"]
    runs = a[1:] or RUNS
    if len(runs) == 1:
        return one(a[0], runs[0], show, lo, hi or None)
    live, rc = [], 0
    for r in runs + [None] * jobs:
        while live and (r is None or len(live) >= min(3, jobs)):
            p = live.pop(0)
            print(p.communicate()[0], end="", flush=True)
            rc |= p.returncode != 0
        if r:
            live.append(subprocess.Popen([sys.executable, "-I", __file__, a[0], r, "--show", str(show)] + (["--from", str(lo)] if lo else []) + (["--to", str(hi)] if hi else []),
                                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True))
    return rc


if __name__ == "__main__":
    sys.exit(main())
