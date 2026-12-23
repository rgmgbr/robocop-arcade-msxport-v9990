#!/usr/bin/env python3
"""oterun.py PREFIX [--from9] [--from8] [--opl 0|1] [--noise N] [--phase LINES] [--slow PERCENT] [--shots DIR] (step ote, 2026-12-23): the ending as the ROM shows it in the small machine
(tools/v9k/sim), every picture of it, dot for dot, against what it must be. PREFIX: a build with its label files.

The way in: the 0 key at START (D4 builds); --from9: round 9 played to its end by keys (tools/v9k/ot2/r9pilot.py); --from8: end_go called on round 8's last scene, when its end is asked for.

What is held against what:
- state 1: each frame shown while the round's last picture fades is that picture itself, taken as it stood when end_go was called, line by line with the colours of its bands, each dot's colour
  less the level that the arcade's step has at that moment (otecom.OUT1), by the dot's group: the HUD's, the sprites', the layers'. At its end nothing is left;
- states 2 to 6: the V9990's frame number i after the first shows the arcade's frame 1031 + (i x 62,826) / 65,536 (57.4449 a second out of 59.9227), and that is otemodel.py's picture of it, which
  otecheck.py holds against MAME's: neither the content nor the moment may be off by one. The model's data are --data's (build/v9k/end: those of the build whose text the ROM has);
- no line drawn from a memory that changed under it (torn), nothing noted (a command over another, a wrong mask, an unknown port), the interrupts never off for long with the display on;
- the sounds asked for, and at which of the arcade's frames; the score, the name entry's round, the best players, the front, a new game."""
import argparse
import ctypes as C_
import sys
import zlib
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "sim")]
import otecom as C  # noqa: E402
from machine import S, Build, Machine, enter, press  # noqa: E402
from machine import png as spng  # noqa: E402

CLK = 62826
WINDOW, SEEN = 512, 1


def crc(p):
    return zlib.crc32(np.ascontiguousarray(p).tobytes())


def want(out=None):
    """[the checksum of the model's picture of every arcade frame from state 2's first on], kept beside the data they come from"""
    import otemodel
    out = Path(out or C.OUT)
    key = zlib.crc32(b"".join(p.read_bytes() for p in sorted(out.glob("end*.[jz]*")) + [HERE / n for n in ("otemodel.py", "otecom.py", "mkv9end.py")]))
    f = out / f"model_{key:08x}.npy"
    if f.exists():
        return np.load(f)
    m = otemodel.Model(out)
    v = np.array([crc(m.picture(C.S2 + i)) for i in range(m.frames)], np.uint32)
    for old in out.glob("model_*.npy"):
        old.unlink()
    np.save(f, v)
    return v


class Film:
    """every frame that the machine draws from here on, handed over in order"""

    def __init__(self, m):
        self.m, self.buf = m, np.zeros((WINDOW, 212, 256), "<u2")
        self.at = m.L.m_get(m.m, 7) + 1
        self.open()

    def open(self):
        self.m.L.m_cap(self.m.m, self.at, self.at + WINDOW, self.buf.ctypes.data)

    def run(self, sec):
        """(what m.run answers, the frames whole by then)"""
        r = self.m.run(sec=min(sec, 6.0))
        now = self.m.L.m_get(self.m.m, 7) - (self.m.L.m_get(self.m.m, 6) < 212)       # the last whole one
        got = [self.buf[k].copy() for k in range(now - self.at + 1)]
        if now >= self.at:
            rest = self.buf[now - self.at + 1:now - self.at + 2].copy()              # (the lines of the one that is being drawn)
            self.at = now + 1
            self.buf[:1] = rest
            self.open()
        return r, got


def shown(m):
    """the next whole frame as it is drawn, each line with its own colours (Machine.picture() has the moment's for all of them)"""
    f, got = Film(m), []
    while not got:
        got = f.run(0.05)[1]
    return got[0]


def in_by_key(m, title=34.0):
    """START with the 0 key held; True at end_in's first instruction"""
    m.run(until=title)
    m.key(0, 0, True)
    press(m, 0.9)
    m.stop_at(m.b.far(56)["end_in"], m.b.g["FAR56_BANK"])
    r = m.run(30.0)
    m.key(0, 0, False)
    m.go_on(m.b.far(56)["end_in"])
    return r is not None


class Reached(Exception):
    """end_go is there"""


def in_by_play(m, rnd):
    """round 9 played to its end by keys, or round 8 to its last scene and out of it as round 9 goes; at end_go's first instruction"""
    def go(q):
        raise Reached
    sys.path[:0] = [str(HERE.parent / "ot2"), str(HERE.parent / "oc2")]
    m.stop_at(m.b.far(56)["end_go"], m.b.g["FAR56_BANK"], go)
    m.run(until=8.0)
    enter(m, rnd)
    if rnd == 9:
        from r9pilot import Course9 as Course
    else:
        from r8pilot import Course8 as Course
        m.stop_at(m.b.far(37)["sh_end"], m.b.g["FAR37_BANK"], lambda q: q.poke("st_map", 7))               # (None: it goes on)
    c = Course(m, "clear")
    c.log, c.bad = [], False
    try:
        c.play()
        m.run(40.0)                                                         # (round 9's pilot stops at r4_end, round 8's with its robots)
    except Reached:
        m.go_on(m.b.far(56)["end_go"])
        return True
    return False


# --- state 1
def runs(m, a):
    """the entries of a list of msx/v9k/v9r.asm swap's"""
    n, a, out = m.peek(a), a + 1, []
    for _ in range(n):
        out += range(m.peek(a) >> 2, (m.peek(a) >> 2) + m.peek(a + 1) // 3)
        a += 2 + m.peek(a + 1)
    return out


def state1(m, bad, shots=None, step=0, slow=0):
    """from end_go's first instruction to end_in's: the round's last picture fades out. STEP: first the same with the V9990's frame every STEP lines later"""
    f, g, bank, out = m.b.far(56), m.b.far(31), m.b.g["FAR56_BANK"], {}
    start = m.clone() if step else None
    q = m.clone()                                                           # each dot's palette entry: the same memory with a palette that tells
    pal = np.ctypeslib.as_array(C_.cast(q.L.m_ptr(q.m, 3), C_.POINTER(C_.c_uint8)), (64, 4))
    pal[:, 0], pal[:, 1], pal[:, 2] = np.arange(64) & 31, np.arange(64) >> 5, 0
    now, p = m.picture(), q.picture()
    e = (p >> 10 & 31).astype(int) + 32 * (p >> 5 & 31)
    mid, low = (runs(m, m.peek(g[a] + 1, 2)) for a in ("mp_swm", "mp_swo"))
    t0 = m.t
    m.L.m_set(m.m, 9, 0)
    m.L.m_set(m.m, 6, 0)
    m.torn(1)
    film, seq = Film(m), []
    m.stop_at(f["ee_blk"], bank)
    r = None
    while r is None and m.t < t0 + 3:
        r, got = film.run(0.5)
        seq += got
    m.go_on(f["ee_blk"])
    out["state 1, seconds"], out["the arcade's"] = round(m.t - t0, 3), round(78 / 57.444853, 3)
    out["its longest DI, us"] = round(m.L.m_get64(m.m, 0) / S * 1e6, 1)
    if r is None:
        bad.append("state 1 never ended")
        return out
    base = seq[0]
    out["dots that the bands colour otherwise"] = int((base != now).sum())
    ev = m.events()
    ev = ev[(ev["frame"] == ev["frame"][0] + 1) & (ev["line"] < 212) & (ev["kind"] == ord("P"))]                 # (the first one whole)
    line = {}
    for l, a in zip(ev["line"].tolist(), ev["a"].tolist()):
        line.setdefault(a >> 2, []).append(l)
    y = np.arange(212)[:, None]
    texts = np.zeros((212, 256), bool)
    for k in mid:
        texts |= (e == k) & (y <= line[k][0])
    for k in low:
        texts |= (e == k) & (y > line[k][-1])
    grp = np.where(texts, 0, np.where(e < 16, 2, 1))
    out["dots: the texts', the sprites', the layers'"] = [int((grp[base > 0] == k).sum()) for k in range(3)]
    five = np.stack([base >> 10, base >> 5 & 31, base & 31], -1).astype(int)
    eight = five << 3 | five >> 2

    def pic(k):
        lv = []
        for g_ in "TSA":
            at, v = C.OUT1[g_]
            j = (k - (at - C.S1)) // 4
            lv.append(0 if j < 0 else 255 if j >= len(v) or k >= C.S2 - C.S1 else v[j])
        c = C.five(np.maximum(0, eight - np.array(lv)[grp][..., None]))
        return (c[..., 0] << 10 | c[..., 1] << 5 | c[..., 2]).astype(np.uint16)
    must, best = [pic(k) for k in range(C.S2 - C.S1 + 1)], None
    for lines in range(0, 262, step) if step else ():
        q = start.clone()
        if slow:
            q.L.m_set(q.m, 12, slow)
        q.shift(lines)
        q.torn(1)
        may, qfilm, t1, seen, r = {0}, Film(q), q.t, 0, None
        q.stop_at(f["ee_blk"], bank)
        while r is None and may and q.t < t1 + 3:
            r, got = qfilm.run(0.5)
            for p in got:
                may = {k for j in may for k in (j, j + 1) if k < len(must) and (p == must[k]).all()}
                seen += 1
                if not may:
                    bad.append(f"state 1, {lines} lines later: frame {seen} is not the picture's fade")
                    break
        t = q.frames()
        if may and (C.S2 - C.S1 not in may or q.t - t1 > 1.46 or (t["tn"] > 0).any()):
            bad.append(f"state 1, {lines} lines later: at step {may} after {q.t - t1:.3f} s, {int((t['tn'] > 0).sum())} torn")
        out["frames at other places of the two chips' frames"] = out.get("frames at other places of the two chips' frames", 0) + seen
    for d in range(-2, 5):
        n = np.clip((np.arange(len(seq)) - d) * CLK // 65536, 0, C.S2 - C.S1)
        off = [i for i, k in enumerate(n) if (seq[i] != must[k]).any()]
        if best is None or len(off) < len(best[1]):
            best = d, off, n
    d, off, n = best
    out["frames"], out["unlike"], out["seen after"] = len(seq), len(off), d
    if off:
        bad.append(f"state 1: {len(off)} frames of {len(seq)} are not the picture's fade; {[(i, int(n[i]), int((seq[i] != must[n[i]]).sum())) for i in off[:6]]}")
    if seq[-1].any() or n[-1] < C.S2 - C.S1:
        bad.append("state 1's end is not black")
    fr = m.frames()
    out["torn"] = int((fr["tn"] > 0).sum())
    if out["torn"]:
        bad.append(f"state 1, torn: {[(int(x['n']), int(x['t0']), int(x['t1']), hex(x['tpc'])) for x in fr[fr['tn'] > 0][:6]]}")
    if shots:
        shots.mkdir(parents=True, exist_ok=True)
        for i in (0, len(seq) // 3, 2 * len(seq) // 3):
            spng(shots / f"fade{i:03d}.png", seq[i])
    t1, seq = m.t, []
    m.stop_at(f["end_in"], bank)
    r = None
    while r is None and m.t < t1 + 3:
        r, got = film.run(0.5)
        seq += got
    m.go_on(f["end_in"])
    out["then to end_in, ms"] = round((m.t - t1) * 1000, 1)
    if r is None or any(p.any() for p in seq):
        bad.append("something shows behind state 1, or end_in never came")
    return out


# --- the way out
BONUS = 270000


def bcd(m, a, n=4):
    return int("".join(f"{m.peek(a + i):02x}" for i in range(n)))


def table(m):
    """BEST PLAYERS: [(name, score, round, minutes, seconds)]"""
    t = m.b.g["hs_tab"]
    r = [[m.peek(t + 16 * k + i) for i in range(16)] for k in range(10)]
    return [("".join(chr(c) if 32 <= c < 127 else "." if c else "" for c in v[:8]), int("".join(f"{c:02x}" for c in v[8:12])), v[13], f"{v[14]:02x}:{v[15]:02x}") for v in r]


def full(m):
    """every record of the table made 99,000,000: nobody comes in"""
    t = m.b.g["hs_tab"]
    for k in range(10):
        m.poke(t + 16 * k + 8, 0x99, 0, 0, 0)
    v = sum(m.peek(t + i) for i in range(160))
    m.poke("hs_sum", v & 255, v >> 8)
    m.poke("hs_sig", m.b.far(15)["BT_SIG"] & 255, m.b.far(15)["BT_SIG"] >> 8)


def way_out(m, bad, had, shots=None, low=False):
    """from the end of state 6 to a new game. had: (score, lives) that the last round left"""
    g, out = m.b.g, {}
    f15, b15 = m.b.far(15), g["FAR15_BANK"]
    t0 = m.t
    if low:
        full(m)
    m.stop_at(m.b.far(34)["m2_rec"], g["FAR34_BANK"])
    if m.run(3.0) is None:
        bad.append("the record's place never came")
        return out
    m.go_on(m.b.far(34)["m2_rec"])
    got = bcd(m, g["score"]) * 10 if g.get("SCORE_X10") else bcd(m, g["score"])
    out["score"], out["lives"], out["map for RD"] = got, m.peek("lives"), m.peek("st_map")
    if got != had[0] + BONUS or m.peek("st_map") != 8 or m.peek("lives") != had[1]:
        bad.append(f"the score {had[0]} became {got}, lives {had[1]} -> {m.peek('lives')}, RD {m.peek('st_map')}")
    play = f"{m.peek('hs_min'):02x}:{m.peek('hs_sec'):02x}"
    m.stop_at(f15["x_bt_entry"], b15)
    m.stop_at(f15["be_loop"], b15)
    m.stop_at(m.b.far(3)["x_front"], g["FAR3_BANK"])
    r, n = m.run(5.0), 0
    if r != m.b.far(3)["x_front"]:
        bad.append(f"no front after the ending: {r}")
        return out
    m.go_on(m.b.far(3)["x_front"])
    r = m.run(4.0)
    if low:
        out["a score too low"] = "straight to the attract" if r is None else "the name entry all the same"
        if r is not None:
            bad.append("the name entry for a score under the table's")
    else:
        if r is None:
            bad.append("no name entry")
            return out
        m.go_on(f15["x_bt_entry"])
        r = m.run(4.0)
        m.go_on(f15["be_loop"])
        out["black before the name entry, s"] = round(m.t - t0, 2)
        m.run(1.5)
        if shots:
            spng(shots / "out1_entry.png", shown(m))
        for k in range(3):                                                  # its three letters: right a little, fire
            m.joystick(8)
            m.run(0.12 + 0.05 * k)
            m.joystick(0)
            m.run(0.1)
            m.joystick(0x10)
            m.run(0.1)
            m.joystick(0)
            m.run(0.25)
        if shots:
            spng(shots / "out2_named.png", shown(m))
        t = table(m)
        n = next((i for i, x in enumerate(t) if x[1] == got), None)
        out["the record"] = n is not None and (n + 1, *t[n])
        if n is None or t[n][2] != 8 or len(t[n][0]) < 3 or t[n][3] != play:
            bad.append(f"the record is not right: {t}, the play time {play}")
    m.joystick(0)
    f3 = m.b.far(3)
    m.stop_at(f3["bp_screen"], g["FAR3_BANK"])
    if m.run(60.0) is None:
        bad.append("BEST PLAYERS never came")
        return out
    m.go_on(f3["bp_screen"])
    out["BEST PLAYERS after, s"] = round(m.t - t0, 1)
    m.run(4.0)
    if shots:
        spng(shots / "out3_best.png", shown(m))
    return out


def new_game(m, bad, shots=None):
    """START in the front: the story's pictures, then round 1 up to its tick 40, against those of a machine just powered"""
    sys.path[:0] = [str(HERE.parent / "sim")]
    from startany import TITLE, story
    seen = []
    ref = Machine(m.b, opl=1)
    ref.run(until=TITLE)
    for q in (ref, m):
        p = story(q)
        if p is None:
            bad.append("START was not read" + (" after the ending" if q is m else ""))
            return {}
        press(q)
        q.stop_at("tk_go", fn=lambda x: x.peek("cr_tk") >= 40 and x.peek("st_map") == 1)
        r = q.run(60.0)
        q.go_on("tk_go")
        seen.append((p + [shown(q)], (r is not None, q.peek("st_round"), q.peek("lives"), q.peek("r_energy"), bcd(q, q.b.g["score"]), q.peek("cr_tk"))))
    unlike = [int((a != b).sum()) for a, b in zip(seen[0][0], seen[1][0])]
    if shots:
        spng(shots / "out4_new_game.png", seen[1][0][-1])
    if any(unlike) or seen[0][1] != seen[1][1]:
        bad.append(f"the new game is not a first one's: dots unlike {unlike}, {seen[1][1]} for {seen[0][1]}")
    return {"a new game": "as a first one's" if not any(unlike) and seen[0][1] == seen[1][1] else unlike, "its round, lives, energy, score": seen[1][1][1:5]}


def sweep(m, step, data=None, parts=((40, 5.0), (2500, 6.0)), slow=0):
    """from ez_lp on, at each part (the arcade's frame it begins at, seconds): the V9990's frame every STEP lines later against the V9958's (a real machine's two frames drift through every
    place): each frame shown must be the model's picture of the arcade's frame it had before or of the next, none skipped. [(part, lines, what is wrong)]"""
    f, w, bad, n = m.b.far(56), want(data), [], 0
    m.torn(1)
    for at, sec in parts:
        m.stop_at(f["ez_lp"], m.b.g["FAR56_BANK"], lambda q: q.peek(f["ez_f"], 2) >= at)
        if m.run(80.0) is None:
            return bad + [(at, 0, "the place never came")]
        m.go_on(f["ez_lp"])
        for lines in range(0, 262, step):
            q = m.clone()
            q.torn(1)
            q.L.m_set(q.m, 9, 0)
            if slow:
                q.L.m_set(q.m, 12, slow)
            q.shift(lines)
            now = q.peek(f["ez_f"], 2)
            may, film, end, first = set(range(max(0, now - 2), now + 2)), Film(q), q.t + sec, True
            while q.t < end and may:
                for p in film.run(1.0)[1]:
                    c = crc(p)
                    may = {k for j in may for k in ((j, j + 1) if not first else (j,)) if k < len(w) and w[k] == c}
                    first = False
                    n += 1
                    if not may:
                        bad.append((at, lines, f"a frame that is not the model's, {end - sec - q.t:.2f} s in"))
                        break
            clock = (q.peek(f["ez_f"], 2) - now) / (q.t - end + sec)
            if abs(clock - 57.444853) > 0.5:
                bad.append((at, lines, f"the clock: {clock:.2f} a second"))
            t = q.frames()
            if (t["tn"] > 0).any():
                bad.append((at, lines, f"{int((t['tn'] > 0).sum())} torn"))
            if q.notes():
                bad.append((at, lines, q.notes()[:80]))
    print(f"oterun: {n} frames in {len(parts)} parts at every {step} lines of the two chips' frames" + (f", the processor slower by {slow} %" if slow else "") + f": {len(bad)} faults")
    return bad


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("prefix")
    ap.add_argument("--from9", action="store_true")
    ap.add_argument("--from8", action="store_true")
    ap.add_argument("--opl", type=int, default=1)
    ap.add_argument("--noise", type=int, default=0)
    ap.add_argument("--phase", type=int, default=0)
    ap.add_argument("--slow", type=int, default=0)
    ap.add_argument("--shots", type=Path)
    ap.add_argument("--at", default="", help="of which arcade's frames (0: state 2's first), else every 256th of the V9990's")
    ap.add_argument("--data", type=Path)
    ap.add_argument("--out", action="store_true", help="the way out too: the record, the name entry, BEST PLAYERS, a new game")
    ap.add_argument("--sweep", type=int, default=0, help="instead: two parts of it with the V9990's frame every SWEEP lines later against the V9958's")
    ap.add_argument("--low", action="store_true", help="with a table that the score does not get into")
    a = ap.parse_args()
    b = Build(a.prefix)
    m = Machine(b, opl=a.opl, phase=a.phase, noise=a.noise, slow=a.slow)
    bad = []
    if not (in_by_play(m, 9 if a.from9 else 8) if a.from9 or a.from8 else in_by_key(m)):
        sys.exit("oterun: the ending did not begin")
    if a.sweep and (a.from9 or a.from8):
        print("oterun:", state1(m, bad, None, a.sweep, a.slow))
        for t in bad[:12]:
            print("  BAD", t)
        return bool(bad)
    if a.sweep:
        m.L.m_set(m.m, 12, 0)
        for t in sweep(m, a.sweep, a.data, slow=a.slow)[:12]:
            print("  BAD", t)
            bad.append(t)
        return bool(bad)
    had = bcd(m, b.g["score"] if a.from9 or a.from8 else b.g["st_carry"]), m.peek("lives" if a.from9 or a.from8 else b.g["st_carry"] + 4)
    if a.from9 or a.from8:
        print("oterun:", state1(m, bad, a.shots))
    print("oterun:", states26(m, bad, a.shots, a.data, [int(t) for t in a.at.split(",") if t]))
    if a.out:
        print("oterun:", way_out(m, bad, had, a.shots, a.low))
        print("oterun:", new_game(m, bad, a.shots))
        if m.notes():
            bad.append("notes: " + m.notes()[:300])
    for t in bad[:12]:
        print("  BAD", t)
    return bool(bad)


def states26(m, bad, shots=None, data=None, at=()):
    """from end_in's first instruction to the end of state 6"""
    f, bank, out = m.b.far(56), m.b.g["FAR56_BANK"], {}
    t0, w = m.t, want(data)
    n_ = len(w)                                                             # the arcade's frames of states 2 to 6
    m.L.m_set(m.m, 9, 0)                                                    # (the record of frames anew)
    m.torn(1)
    film, seq, keep = Film(m), [], {}
    pick = {-(-t * 65536 // CLK) + SEEN: t for t in at}
    m.stop_at(f["ez_lp"], bank)
    r, got = film.run(5.0)
    if r is None:
        bad.append("the picture never stood")
        return out
    m.go_on(f["ez_lp"])
    out["black before the clock starts, ms"] = round((m.t - t0) * 1000, 1)
    if any(p.any() for p in got):
        bad.append("something shows while the memory is loaded")
    m.L.m_set(m.m, 6, 0)                                                    # (the longest DI anew: the display is on)
    m.stop_at(f["ez_out"], bank)
    r, t1 = None, m.t
    while r is None and m.t < t1 + n_ / 57.4 + 6:
        r, got = film.run(5.0)
        for p in got:
            seq.append(crc(p))
            if shots and (len(seq) - 1 in pick if pick else len(seq) % 256 == 1):
                keep[pick.get(len(seq) - 1, len(seq) - 1)] = p
    out["the longest DI, us"] = round(m.L.m_get64(m.m, 0) / S * 1e6, 1)
    out["its place"] = hex(m.L.m_get(m.m, 18))
    if r is None:
        bad.append("state 6 never ended")
    m.go_on(f["ez_out"])
    t2 = m.t
    _, got = film.run(0.06)                                                 # the last picture's own frame, then black
    seq += [crc(p) for p in got]
    out["seconds"] = round(t2 - t1, 3)
    out["the arcade's"] = round(n_ / 57.444853, 3)
    out["frames"] = len(seq)
    seq = np.array(seq, np.uint32)
    best = None
    w = np.append(w, crc(np.zeros((212, 256), "<u2")))                      # behind the last one: black
    for d in range(-4, 5):                                                  # how many frames after the clock's start the first picture is seen
        i = np.arange(len(seq)) - d
        n = np.clip(i * CLK // 65536, 0, n_)
        off = np.flatnonzero(seq != w[n])
        if best is None or len(off) < len(best[1]):
            best = d, off, n
    d, off, n = best
    out["seen after the clock's start, frames"] = d
    if d != SEEN:
        bad.append(f"the first picture is seen {d} frames after the clock's start, not {SEEN}")
    out["frames unlike the model's"] = len(off)
    out["the arcade's frames seen"] = f"{len(np.unique(n[n < n_]))} of {n_}"
    if len(off):
        bad.append(f"{len(off)} frames of {len(seq)} are not the model's; the first {off[:8].tolist()} (the arcade's {(C.S2 + n[off[:8]]).tolist()})")
    fr = m.frames()
    out["torn"] = int((fr["tn"] > 0).sum())
    if out["torn"]:
        bad.append(f"torn: {[(int(x['n']), int(x['t0']), int(x['t1']), hex(x['tpc'])) for x in fr[fr['tn'] > 0][:6]]}")
    if m.notes():
        bad.append("notes: " + m.notes()[:300])
    if shots:
        shots.mkdir(parents=True, exist_ok=True)
        for k, p in keep.items():
            spng(shots / f"s{k:04d}.png", p)
    return out


if __name__ == "__main__":
    sys.exit(main())
