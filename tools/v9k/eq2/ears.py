#!/usr/bin/env python3
"""tools/v9k/eq2/ears.py (eq2a, 2026-12-21): what a player hears in a whole game, round by round, held against round 1 and the arcade. Reads the runs of
tools/v9k/eq2/ears.tcl (ears.txt, all.wav, fx.wav).

    ears.py RUN... [--only=levels,silence,ticks,effects,ring,same,phrases,voiced,sides,quiet,clicks,sum,tails,balance,mix]     the tables (default: all)
    ears.py RUN... --check       exit 1 when something is worse than round 1 bears (verdict() names each way)
    --arcade=FILE                where the arcade's own levels are kept (made from build/mame at the first call)
    --fxgain=G                   fx.wav's gain in openMSX's own mix (--fit=WHOLE RUN measures it: the same course recorded whole and in stems)
    --seconds=DIR                DIR/NAME.tsv: every second of each run, each part's RMS and peak
    --mame=PLACE:FILE,...        the arcade's own logs of its sound commands (tools' "frame time tick cmd pc"): what it asks for in a round and this never does

  levels    each tune as it was heard: its loudness (K weighted) beside the arcade's own of the same tune, both under round 1's; its first second; RMS and peak
  silence   the longest stretches with no music in the sound itself, with what was asked for before and after
  ticks     the music's clock: the VBLs lost and the ones that came late: a note held, a tune that stumbles; its pace by the five seconds: a tune that drags
  effects   what became of each effect asked for on the SCC's one slot: whole, cut (by which, after how much), refused; and what the arcade's voices would have played
  ring      the effects' samples as the SCC gave them against the ROM's: a refill that comes late lets the ring play old samples
  same      each playing of a tune against its longest one: every note, level and pitch the same, in the same order, and how far its clock strays
  phrases   the voices on the OPL4's wave part: each heard to its end, or cut by the next one of its slot (the arcade's own voice, so the arcade cuts it too)
  voiced    the voices that sound alone against the ROM's own samples: the right phrase at its right pitch
  sides     what goes to one speaker alone (the recording has the sides added up): by the registers
  quiet     the chips that should be silent: with an OPL4 the PSG and the SCC's four music channels; without one, the FM
  clicks    jumps of the music's wave where no note, no level and no stop is written
  sum       openMSX's whole mix, and the OPL4's own two parts, added up: how often over the full scale
  tails     sound where there should be none: after a stop, between two phrases, between two effects
  balance   each effect and voice over the music that plays under it, beside the arcade's
  mix       the whole mix over the tune alone, half and nine tenths of the time: how much of the music is left to hear (needs --fxgain)
"""
import re
import bisect
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import earlib as E  # noqa: E402
from earlib import FX_RATE, HOP, TUNES, TUNE_IS, click_times, db, loud, punch  # noqa: E402

PLACES = {0: "the front", 1: "round 1", 2: "round 2", 3: "the bonus", 4: "round 4", 5: "round 5", 7: "round 7"}
ORDER = ["round 1", "round 2", "the bonus", "round 4", "round 5", "round 6", "round 7", "round 8", "round 9", "the ending", "the front", "the name entry"]
VBL = 262 * 1368 / 21477270.0
SILENT = -60.0                                      # dB: under it nobody hears the music
CARRIERS = {0x43, 0x44, 0x45, 0x4B, 0x4C, 0x4D, 0x53, 0x54, 0x55}


class Run:
    def __init__(self, d):
        self.d = Path(d)
        self.name = self.d.name if self.d.name not in ("BON",) else self.d.parent.name
        self.ev, self.line = [], []
        text = (self.d / "ears.txt").read_text()
        for ln in text[:text.rindex("\n") + 1].splitlines():
            f = ln.split(" ")
            self.ev.append((float(f[0]), f[1], f[2:]))
        self.by = defaultdict(list)
        self.soft = []                              # (levels(): the stretches of a tune softer than its own way)
        for t, k, r in self.ev:
            self.by[k].append((t, r))
        m = next(r for t, r in self.by["M"] if r[0] == "machine")
        self.opl, self.mix, self.prefix = m[2] == "1", m[4], " ".join(m[6:])
        self.t0 = next((t for t, r in self.by["M"] if r[0] == "wav"), None)
        self.end = self.ev[-1][0]
        self.rom = E.Rom(self.prefix)
        self.states = [(t, [int(x) for x in r]) for t, r in self.by["s"]]
        self.st_t = np.array([t for t, _ in self.states])
        self.fs, self.a = E.wav(self.d / "all.wav") if (self.d / "all.wav").exists() else (None, None)
        self.xs, self.x = E.wav(self.d / "fx.wav") if (self.d / "fx.wav").exists() else (None, None)
        if self.xs and abs(self.xs - E.SCC / 32) < 1:    # (the file's header has the chip's rate rounded: 8 of the effects' samples off after 500 s)
            self.xs = E.SCC / 32
        self._f, self._fx, self.dropped = {}, None, []

    # --- where and when
    def state(self, t):
        i = int(np.searchsorted(self.st_t, t, "right")) - 1
        return self.states[max(i, 0)][1]

    def place(self, t):
        s = self.state(t)
        if s[0] == 255:                             # (the ending is a front's page on the bonus round's machinery: front_mode 10)
            return "the ending" if s[3] == 10 else "the bonus"
        if s[1] == 0 and s[3] == 4:
            return "the name entry"
        return PLACES.get(s[1], f"round {s[1]}")

    def cmds(self):
        """the music's requests: (time, value 1-11, FEh, FFh)"""
        return [(t, int(r[1], 16)) for t, r in self.by["M"] if r[0] == "cmd"]

    def tunes(self):
        """(from, to, the tune, the place where it was asked for, what ends it)"""
        c = self.cmds() + [(self.end, 0)]
        inits = [t for t, r in self.by["M"] if r[0] == "init"]
        out = []
        for (t, q), (u, n) in zip(c, c[1:]):
            if 1 <= q <= 11:
                cut = next((i for i in inits if t < i < u), None)
                e = cut if cut else u
                p = self.place(t + 0.05)
                out.append((t, e, q, p, "a start-up" if cut else {0: "the run's end", 0xFE: "the fade", 0xFF: "the stop"}.get(n, TUNES.get(n, "?"))))
        return out

    # --- the sound: loudness frames of a stem ("L" the FM or the SCC's music, "R" the wave part or the PSG, "X" the effects)
    def p(self, stem, weight="K"):
        key = stem + weight
        if key not in self._f:
            g = E.k_gain if weight == "K" else E.flat
            if stem == "X" and self.x is None:      # (a record of tools/v9k/hs1/hsvol.tcl's: no wave of the effects)
                self._f[key] = np.zeros(len(self.p("L", "flat")))
            elif stem == "X":
                self._f[key] = E.frames(self.x[:, 0], self.xs, g) * self.fxg ** 2
            else:
                self._f[key] = E.frames(self.a[:, "LR".index(stem)], self.fs, g)
        return self._f[key]

    fxg = 1.0                                       # fx.wav's gain in openMSX's mix (fx_gain)

    def music(self, weight="K"):
        """the music's frames: the FM, or the SCC's four channels and the PSG together"""
        return self.p("L", weight) if self.opl else self.p("L", weight) + self.p("R", weight)

    def total(self):
        """the whole mix's frames, as openMSX adds the parts"""
        if "all" not in self._f:
            y = self.a[:, 0].astype(np.float32) / 32768 + self.a[:, 1].astype(np.float32) / 32768
            if self.x is not None:
                i = np.minimum((np.arange(len(y)) / self.fs * self.xs).astype(np.int64), len(self.x) - 1)
                y += self.x[i, 0].astype(np.float32) / 32768 * self.fxg
            self._f["all"] = E.frames(y, self.fs)
        return self._f["all"]

    def cut(self, p, t, u):
        i, j = int(round((t - self.t0) / HOP)), int(round((u - self.t0) / HOP))
        return p[max(0, i):max(0, j)]

    def raw(self, stem, t, u):
        a, fs, c = (self.x, self.xs, 0) if stem == "X" else (self.a, self.fs, "LR".index(stem))
        return a[max(0, int((t - self.t0) * fs)):max(0, int((u - self.t0) * fs)), c].astype(np.float64) / 32768

    def rms(self, stem, t, u):
        x = self.raw(stem, t, u)
        return (float(db((x ** 2).mean())), float(20 * np.log10(max(np.abs(x).max(), 1e-7)))) if len(x) else (-140.0, -140.0)


def by_place(d):
    return sorted(d, key=lambda p: ORDER.index(p) if p in ORDER else 99)


# --- levels -----------------------------------------------------------------------------------------------------------------------------------------------------
def levels(runs, arc):
    print("LEVELS. Each tune as heard (dB, K weighted; its loud part, its first second, its first three), the same of the arcade's own; then both under round 1's $33")
    ref = None
    rows = []
    for r in runs:
        m = r.music()
        for t, u, q, place, why in r.tunes():
            if u - t < 1.0:
                continue
            p = r.cut(m, t, u)
            rows.append((r, t, u, q, place, why, loud(p), float(db(p[:100].mean())), float(db(p[:300].mean())), r.rms("L", t, u)[1]))
            if q == 1 and place == "round 1" and ref is None:
                ref = rows[-1]
    a33 = arc["tune"][0x33] if arc else None
    print(f"{'run':8s} {'time':>7s}  {'place':15s} tune  {'length':>7s}  {'loud':>6s} {'1st s':>6s} {'3 s':>6s} {'peak':>6s} | {'arcade':>6s} {'1st s':>6s} | under round 1's: here, arcade, softer than the arcade's way by")
    out = []
    for r, t, u, q, place, why, l, l1, l3, pk in rows:
        c = int(TUNES[q][1:], 16)
        d, al, a1, ad = l - ref[6] if ref else float("nan"), 0.0, 0.0, 0.0
        if arc:
            a = arc["tune"][c]
            n = min(len(a), int((u - t) / HOP))
            al, a1 = loud(a[:max(n, 300)]), float(db(a[:100].mean()))
            ad = al - loud(a33)
        out.append((r, t, q, place, l, l1, d, ad))
        way = ""
        if arc and u - t >= 4:                      # second by second against the arcade's own playing of it (the same clock)
            n = min(len(a), int((u - t) / HOP), len(r.cut(r.music(), t, u))) // 100     # (a tune that the recording's end cuts)
            x, y = db(r.cut(r.music(), t, u)[:n * 100].reshape(-1, 100).mean(1)), db(a[:n * 100].reshape(-1, 100).mean(1))
            k = np.flatnonzero(y > y.max() - 30)
            e = x[k] - y[k]
            m = float(np.median(e))
            w = int(k[np.argmin(e)])
            way = f"; over the arcade's, second by second: {m:+.1f} dB, nine of ten within {np.percentile(np.abs(e - m), 90):.1f}, the softest second {w} ({e.min() - m:+.1f})"
            for g in np.split(k, np.flatnonzero(np.diff(k) > 1) + 1):      # the stretches softer than its own way
                low = g[(x[g] - y[g]) - m < -HOLE[r.opl]]
                for h in np.split(low, np.flatnonzero(np.diff(low) > 1) + 1):
                    if len(h):
                        r.soft.append((t + float(h[0]), len(h), place, q, float((x[h] - y[h]).mean() - m)))
        print(f"{r.name:8s} {t:7.1f}  {place:15s} {TUNES[q]}  {u - t:6.1f}s  {l:6.1f} {l1:6.1f} {l3:6.1f} {pk:6.1f} | {al:6.1f} {a1:6.1f} | {d:+5.1f} {ad:+5.1f} {ad - d:+5.1f}   ({TUNE_IS[q]}; then {why}{way})")
    return out


# --- silence ----------------------------------------------------------------------------------------------------------------------------------------------------
def silences(r, least=1.0, whole=False):
    """the stretches with no music in the sound (whole: with nothing at all from the OPL4, its voices too): (from, to)"""
    m = r.p("L", "flat") + r.p("R", "flat") if whole else r.music("flat")
    if not whole and not r.opl:                     # (without an OPL4 STAGE CLEAR's jingle, a voice of the arcade's, plays on the effects' channel)
        x, m = r.p("X", "flat"), m.copy()
        for f in effects_of(r):
            if f.c == 0x3B and f.z is not None:
                i, j = int((f.z - r.t0) / HOP), min(len(m), len(x), int(((f.end or r.end) - r.t0) / HOP))
                m[i:j] += x[i:j]
    q = db(m) < (-85 if whole else SILENT)
    out = []
    edge = np.flatnonzero(np.diff(np.concatenate([[0], q.astype(np.int8), [0]])))
    for a, b in zip(edge[::2], edge[1::2]):
        if (b - a) * HOP >= least:
            out.append((r.t0 + a * HOP, r.t0 + b * HOP))
    return out


def silence(runs, least=1.5):
    print(f"\nSILENCE. Every stretch of {least} s and more without music in the sound (under {SILENT:.0f} dB), what was asked for before it and what ends it")
    worst = {}
    for r in runs:
        c = r.cmds()
        for a, b in silences(r, least):
            before = [q for t, q in c if t <= a + 0.05][-1:]
            after = [(t, q) for t, q in c if t > a + 0.05][:1]
            pa, pb = r.place(a), r.place(b)
            sa = r.state(a)
            name = {0xFE: "a fade", 0xFF: "a stop"}
            lb = name.get(before[0], TUNES.get(before[0])) if before else "nothing yet"
            la = "the run's end" if b > r.end - 0.3 or not after else name.get(after[0][1], TUNES.get(after[0][1]))
            print(f"  {r.name:8s} {a:7.1f}-{b:7.1f}  {b - a:5.1f} s  {pa:>14s} -> {pb:14s} after {lb}, ended by {la}   (flow {sa[2]}, dead {sa[5]}, boss {sa[6]})")
            k = (pa, pb)
            if la != "the run's end" and b - a > worst.get(k, (0,))[0]:
                worst[k] = (b - a, r.name, a)
    for r in runs:
        if r.opl:
            ph = voices_of(r)
            print(f"  {r.name}: the whole OPL4 silent for 3 s and more, and what ends it: " + "; ".join(
                f"{a:.1f}-{b:.1f} ({b - a:.1f} s, {r.place(a)}{'' if r.place(a) == r.place(b) else ' to ' + r.place(b)}) by "
                + next((f"the voice ${c:02X}" for t, c, _ in ph if abs(t - b) < 0.05), next((TUNES.get(q, "?") for t, q in r.cmds() if abs(t - b) < 0.05), "the run's end" if b > r.end - 0.3 else "?"))
                for a, b in silences(r, 3.0, True)))
    return worst


# --- the music's clock ------------------------------------------------------------------------------------------------------------------------------------------
def ticks(runs, late=0.025):
    print("\nTICKS. The music's VBLs while a tune plays: lost against the clock, the late ones, the longest gap (a note held that long)")
    out = defaultdict(lambda: [0, 0.0, 0, 0.0, 0.0, []])
    for r in runs:
        t = np.array([x for x, _ in r.by["t"]])
        r.pace = []
        play = [(a, u) for a, u, q, pl, why in r.tunes()]
        for a, u in play:
            x = t[(t >= a) & (t < u)]
            if len(x) < 3:
                continue
            d = np.diff(x)
            for i in range(0, len(x) - PACE, PACE):         # (its pace, some five seconds at a time)
                e = float((x[i + PACE] - x[i]) / VBL / PACE - 1)
                if abs(e) > DRAG:
                    r.pace.append((float(x[i]), r.place(x[i]), e))
            for i in range(0, len(d)):
                pl = r.place(x[i])
                o = out[pl]
                o[0] += 1
                o[1] += d[i]
                if d[i] > late:
                    o[2] += 1
                    o[5].append((d[i], r.name, x[i]))
                o[3] = max(o[3], d[i])
    for r in runs:
        for a, pl, e in r.pace[:6]:
            print(f"  {r.name} {a:.1f} s, {pl}: {abs(e) * 100:.1f} % {'slow' if e > 0 else 'quick'} for {PACE * VBL:.0f} s")
    print(f"  {'place':15s} {'VBLs':>7s} {'seconds':>8s} {'lost':>6s} {'over 25 ms':>10s} {'longest':>9s}   the longest ones")
    for p in by_place(out):
        n, s, k, mx, _, l = out[p]
        l.sort(reverse=True)
        print(f"  {p:15s} {n:7d} {s:8.1f} {s / VBL - n:6.1f} {k:10d} {mx * 1000:7.1f}ms   " + ", ".join(f"{a * 1000:.0f} ms at {b} {c:.2f}" for a, b, c in l[:4]))
    return out


# --- the effects' one slot --------------------------------------------------------------------------------------------------------------------------------------
class Fx:
    __slots__ = ("c", "t", "place", "z", "end", "why", "n", "total", "vol", "who", "state")

    def __init__(self, **k):
        for s in self.__slots__:
            setattr(self, s, k.get(s))


def effects_of(r):
    """every effect asked for on the SCC: what became of it"""
    if r._fx is not None:
        return r._fx
    out, cur, want = [], None, None
    asked = []                                      # (requests on their way: time, command, who)
    for t, k, f in r.ev:
        if k == "Q":
            asked.append((t, int(f[0], 16), f[1] + ":" + f[2]))
        elif k == "q":
            q = int(f[0], 16)
            c = r.rom.command(q)
            i = next((i for i, a in enumerate(asked) if a[1] == q), None)
            who = (t, q, "?") if i is None else asked[i]
            if i:                                   # (older requests that never came to the VBL: the queue of eight was full)
                r.dropped += asked[:i]
            if i is not None:
                del asked[:i + 1]
            row = r.rom.row(c) if c < 0x52 else (0, 0, 0, 0, 0, 0)
            oki = r.opl and (0x3E <= c <= 0x4F or c == 0x3B)
            want = None
            if oki or not row[2] or row[3] & 0x80:  # (a voice of the OPL4's; a stop; no sound)
                continue
            want = Fx(c=c, t=who[0], place=r.place(t), why="refused", n=0, total=row[2] - 64, vol=0, who=who[2], state=(cur.c if cur else None))
            out.append(want)
        elif k == "T":
            c = int(f[0], 16)
            left = int(f[3])
            if cur and int(f[1]):
                if cur.z is None:
                    cur.why, cur.n, cur.end = f"never began, for ${c:02X}", 0, t
                else:
                    cur.n = min(cur.total, int((t - cur.z) * FX_RATE))
                    cur.end = t
                    cur.why = f"cut by ${c:02X}" if cur.n < cur.total else "whole"
            if want is None or want.c != c:          # (the pair $3F with a cry has a row of its own)
                want = Fx(c=c, t=t, place=r.place(t), total=r.rom.row(c)[2] - 64, who="?")
                out.append(want)
            want.why, cur = "?", want
        elif k == "V" and cur:
            cur.vol = int(f[2])
        elif k == "Z" and cur:
            cur.z = t
        elif k == "F" and cur:
            if cur.z is None:
                cur.why, cur.n = "never began, stopped", 0
            else:
                cur.n = min(cur.total, int((t - cur.z) * FX_RATE))
                cur.why = "whole" if cur.n >= cur.total else "stopped"
            cur.end = t
            cur = None
        elif k == "M" and f[0] == "init":           # (the start-up clears the slot at its beginning and silences the channel at its end)
            asked = []
            if cur:
                cur.n = min(cur.total, int((t - cur.z) * FX_RATE)) if cur.z else 0
                cur.why, cur.end = ("whole" if cur.n >= cur.total else "stopped by a start-up"), t
                cur = None
    if cur and cur.z and cur.why == "?":
        cur.n = min(cur.total, int((r.end - cur.z) * FX_RATE))
        cur.why = "whole"
    r._fx = out
    return out


ENERGY = {}


def heard(rom, c, n):
    """the part of the effect's energy in its first n samples"""
    if c not in ENERGY:
        e = np.concatenate([[0.0], np.cumsum(rom.pcm(c).astype(np.float64) ** 2)])
        ENERGY[c] = e / max(e[-1], 1.0)
    e = ENERGY[c]
    return float(e[min(max(int(n), 0), len(e) - 1)])


def arcade_way(r, fx):
    """for each effect, how many of its samples the arcade's voices would have played: a newer one takes the YM2203's voices that it needs, no others"""
    out = []
    for i, f in enumerate(fx):
        use = r.rom.row(f.c)[3] & 0x3F
        end = f.t + f.total / FX_RATE
        for g in fx[i + 1:]:
            if g.t >= end:
                break
            if r.rom.row(g.c)[3] & use:
                end = g.t
                break
        out.append(int((end - f.t) * FX_RATE))
    return out


def effects(runs):
    print("\nEFFECTS on the SCC's one slot (the voices $3E-$4F are the OPL4's when there is one): asked for, heard whole, cut, refused; the energy heard, and what the arcade's\n"
          "six voices would give of the same requests; lost: heard under a quarter here and over three quarters there")
    tot = defaultdict(list)
    for r in runs:
        fx = effects_of(r)
        way = arcade_way(r, fx)
        for f, w in zip(fx, way):
            tot[f.place].append((r, f, heard(r.rom, f.c, f.n), heard(r.rom, f.c, w)))
        if r.dropped:
            print(f"  {r.name}: {len(r.dropped)} requests that the queue of eight had no room for: " + ", ".join(f"${c:02X} at {t:.2f} s" for t, c, w in r.dropped[:9]))
    mins = defaultdict(float)
    for r in runs:
        ts = np.array([t for t, _ in r.by["t"]])
        for t in ts:
            mins[r.place(t)] += VBL / 60
    print(f"  {'place':15s} {'minutes':>7s} {'asked':>6s} {'whole':>6s} {'cut':>5s} {'refused':>7s} {'never began':>11s} | {'heard':>6s} {'arcade':>6s} | {'lost':>5s} {'a minute':>8s}")
    for p in by_place(tot):
        l = tot[p]
        w = Counter(re.sub(r"[ ,].*", "", f.why) for _, f, _, _ in l)
        lost = [x for x in l if x[2] < 0.25 and x[3] > 0.75]
        print(f"  {p:15s} {mins[p]:7.2f} {len(l):6d} {w['whole']:6d} {w['cut'] + w['stopped']:5d} {w['refused']:7d} {w['never']:11d} | {np.mean([x[2] for x in l]) * 100:5.0f}% {np.mean([x[3] for x in l]) * 100:5.0f}% | "
              f"{len(lost):5d} {len(lost) / max(mins[p], 1e-9):8.1f}")
        late = sorted((f.z - f.t) * 1000 for _, f, _, _ in l if f.z)
        if late:
            print(f"      from the request to the first sample: {late[len(late) // 2]:.0f} ms, 95 of a hundred within {late[len(late) * 95 // 100]:.0f}, the latest {late[-1]:.0f}")
        c = Counter((f"${f.c:02X}", f.why if f.why != "refused" else f"refused, ${f.state or 0:02X} plays") for _, f, _, _ in lost)
        print("      lost: " + "; ".join(f"{a} {b} x{n}" for (a, b), n in c.most_common(9)))
        by = defaultdict(list)
        for _, f, a, b in l:
            by[f.c].append((a, b))
        print("      each: " + "; ".join(f"${c:02X} x{len(v)} {np.mean([a for a, _ in v]) * 100:.0f}/{np.mean([b for _, b in v]) * 100:.0f}%" for c, v in sorted(by.items())))
    return tot


# --- the ring ---------------------------------------------------------------------------------------------------------------------------------------------------
def ring_of(r):
    """each effect that began, sample by sample: (effect, samples compared, wrong ones, the first wrong one, the gain, the delay in samples)"""
    if r.x is None:
        return []
    T = 1 / FX_RATE
    x = r.x[:, 0].astype(np.float64)
    out = []
    fx = [f for f in effects_of(r) if f.z is not None and f.n > 40]
    # the delay between the log and the record, and the gain: from the first effects
    def look(f, dl, n):
        i = ((f.z - r.t0 + (np.arange(n) + 0.5 + dl) * T) * r.xs).astype(np.int64)
        i = i[(i >= 0) & (i < len(x))]
        return x[i]
    best = Counter()
    gains = []
    for f in fx[:60]:
        q = ((r.rom.pcm(f.c)[:f.n].astype(np.int32) * (f.vol or 15)) >> 4)[8:600].astype(np.float64)
        if len(q) < 100 or not (q ** 2).sum():
            continue
        b = (0, 0, 0)
        for dl in np.arange(-4, 6, 0.125):
            y = look(f, dl, len(q) + 8)[8:]
            if len(y) < len(q):
                continue
            c = (y * q).sum() / np.sqrt(((y ** 2).sum() + 1e-9) * (q ** 2).sum())
            if c > b[0]:
                b = (c, dl, (y * q).sum() / (q ** 2).sum())
        if b[0] > 0.98:
            best[b[1]] += 1
            y, k = look(f, b[1], len(q) + 8)[8:], np.abs(q) >= 30
            if k.sum() > 20:
                gains.append(np.median(y[k] / q[k]))        # (the median of the samples: a few wrong ones do not move it)
    if not fx:
        return []
    g = float(np.median(gains)) if gains else 256.0     # (no effect whole: the gain that every record has had)
    dls = sorted(d for d in best.elements() if d <= 1.0)       # (the record's own delay; an effect begun behind another interrupt comes later than that)
    d0 = dls[len(dls) // 2] if dls else 0.0
    r.ring_gain, r.ring_delay = g, d0
    for f in fx:
        q = (r.rom.pcm(f.c)[:f.n].astype(np.int32) * (f.vol or 15)) >> 4
        b = None
        for dl in (d0, d0 - 0.25, d0 + 0.25, d0 - 0.5, d0 + 0.5, d0 - 1, d0 + 1, *(d0 + k for k in range(2, 15))):      # (from 2 on: an effect that began late,
            y = look(f, dl, len(q)) / g                 # its line interrupt behind the V9990's)
            m = min(len(y), len(q)) - 2                 # (the cut falls within a sample)
            if m <= 8:
                break
            bad = np.flatnonzero(np.abs(y[7:m] - q[7:m]) > 0.75) + 7
            if b is None or len(bad) < len(b[1]):
                b = (m - 7, bad, dl)
            if not len(bad) or dl > d0 + 1 and len(bad) < 0.02 * m:
                break
        if b:
            out.append((f, b[0], len(b[1]), int(b[1][0]) if len(b[1]) else None, g, b[2]))
    return out


def slips(y, q):
    """an effect that stood still for a moment and went on: ([(the sample at which it does, how many it is late from there on)], the samples wrong that are left)"""
    out, i, s, wrong, m = [], 7, 0, 0, min(len(y), len(q)) - 2
    fit = lambda i, s, n: np.abs(y[i:i + n] - q[i - s:i - s + n]) <= 0.75
    while i < m:
        k = np.flatnonzero(~fit(i, s, m - i))
        if not len(k):
            break
        i += int(k[0])
        n = min(48, m - i)
        if n >= 24:                                             # (not a lone sample: where does it go on?)
            now = float(fit(i, s, n).mean())
            c = [(float(fit(i, a, n).mean()), a) for a in range(s + 1, min(s + 120, i))] if now < 0.8 else []
            b = max(c, default=(0, 0), key=lambda x: (x[0], -x[1]))
            if b[0] > 0.95 and b[0] - now > 0.15 and q[i - b[1]:i - b[1] + n].std() > 0.5:
                s = b[1]
                out.append((i, s))
                continue
        wrong += 1
        i += 1
    return out, wrong


def stops(r, f, g):
    """slips() from the delay at which the effect's first 64 samples fit best (one that stood still later fits as a whole at another)"""
    q = (r.rom.pcm(f.c)[:f.n].astype(np.int32) * (f.vol or 15)) >> 4
    best = None
    for dl in (r.ring_delay + k / 4 for k in range(-2, 61)):
        i = ((f.z - r.t0 + (np.arange(len(q)) + 0.5 + dl) / FX_RATE) * r.xs).astype(np.int64)
        y = r.x[i[i < len(r.x)], 0] / g
        n = min(71, len(y), len(q))
        k = int((np.abs(y[7:n] - q[7:n]) > 0.75).sum())
        if best is None or k < best[0]:
            best = (k, y)
    return slips(best[1], q)


def ring(runs):
    print("\nRING. The effects' samples as the SCC gave them against the ROM's (the first seven left out: the channel begins under them)")
    tot = defaultdict(lambda: [0, 0, 0, 0, []])
    slip = defaultdict(list)
    late = defaultdict(lambda: [0, 0, 0, 0, Counter()])
    for r in runs:
        at = [t for t, _ in r.by["R"]]
        for f, n, bad, first, g, dl in ring_of(r):
            o = tot[f.place]
            o[0] += 1
            o[1] += n
            o[2] += bad
            # an effect begins at the first line interrupt after its request (line 34 to 38): one that comes later, behind the V9990's, puts the ring's reader
            # behind the place that every refill counts with, and each writes over samples not played yet: rough from the first sample to the last
            i = bisect.bisect(at, f.z)
            if i < len(at) and at[i] - f.z < 0.004:
                ev, ln = (int(x) for x in r.by["R"][i][1][:2])
                h = late[f.place]
                h[0] += 1
                if ev == 1 and 41 <= ln < 34 + 27:              # (27 lines later: the drift tool's own frame of 313 lines)
                    h[1] += 1
                    h[2] += bad > 0.05 * n
                    h[3] += n
                    h[4][ln - 36] += 1
            if bad:
                o[3] += 1
                o[4].append((bad, r.name, f.z, f.c, first))
                l, w = stops(r, f, g)
                if l and w < 0.5 * bad:
                    slip[f.place].append((l[-1][1], l[0][0], w, r.name, f.z, f.c, len(l)))
    print(f"  {'place':15s} {'effects':>7s} {'samples':>9s} {'wrong':>7s} {'in effects':>10s}   the worst")
    for p in by_place(tot):
        a, n, bad, k, l = tot[p]
        l.sort(reverse=True)
        print(f"  {p:15s} {a:7d} {n:9d} {bad:7d} {k:10d}   " + ", ".join(f"${c:02X} {b} at {nm} {t:.2f} (from {i})" for b, nm, t, c, i in l[:4]))
    for p in by_place(slip):
        print(f"  {p:15s} {len(slip[p])} effects stand still for a moment and go on whole, later by: " + ", ".join(
            f"{1000 * a / FX_RATE:.1f} ms (${c:02X} at {nm} {t:.2f}, from its {i}th sample, {k} time{'s' if k > 1 else ''}, {w} samples wrong)" for a, i, w, nm, t, c, k in sorted(slip[p], reverse=True)[:6]))
    for p in by_place(late):
        a, k, b, _, c = late[p]
        if k:
            print(f"  {p:15s} {k} of {a} effects began late, {min(c)} to {max(c)} lines; {b} of them with over 5 % of their samples wrong")
        tot[p].append((a, k, b))
    return tot


# --- a tune against itself ---------------------------------------------------------------------------------------------------------------------------------------------
def playings(ev, cmds, end, inits=()):
    """{tune: [(start, the FM's writes: time from the start, bank and register, value)]}: keys, pitches and levels, up to the fade, the stop, the next tune or a start-up"""
    out = defaultdict(list)
    t = np.array([x[0] for x in ev])
    for (a, q), (b, _) in zip(cmds, cmds[1:] + [(end, 0)]):
        if 1 <= q <= 11 and len(t):
            i, j = np.searchsorted(t, [a, min([b] + [u for u in inits if u > a])])
            w = [(u - a, k, v) for u, k, v in ev[i:j]]
            out[q].append((a, w))
    return out


def fm_writes(r):
    return sorted((t, int(k) << 8 | int(f[0], 16), int(f[1], 16)) for k in "01" for t, f in r.by[k] if 0x40 <= int(f[0], 16) <= 0x55 or 0xA0 <= int(f[0], 16) <= 0xB8)


def tone_writes(r):
    """without an OPL4: the SCC's four music channels (200h + the register) and the PSG (300h +)"""
    return sorted([(t, 0x200 + int(f[0]), int(f[1], 16)) for t, f in r.by["S"] if int(f[0]) not in (4, 5, 12, 15)] + [(t, 0x300 + int(f[0]), int(f[1], 16)) for t, f in r.by["P"]],
                  key=lambda x: x[0])          # (writes of one instant in the log's order)


def same(runs):
    print("\nSAME. Every playing of a tune against the longest one of it: the first write that differs (none: the same music), and the most that its clock is off (s, one VBL is 0.017)")
    all_, out = defaultdict(list), []
    for r in runs:
        for q, l in playings(fm_writes(r) if r.opl else tone_writes(r), r.cmds(), r.end, [t for t, f in r.by["M"] if f[0] == "init"]).items():
            all_[r.opl, q] += [(r.name, r.place(a + 0.05), a, w) for a, w in l]
    for (opl, q), l in sorted(all_.items()):
        ref = max(l, key=lambda x: len(x[3]))
        if not ref[3]:
            continue
        line = []
        for nm, p, a, w in l:
            if (nm, a) == (ref[0], ref[2]):
                continue
            n = min(len(w), len(ref[3]))
            bad = next((i for i in range(n) if w[i][1:] != ref[3][i][1:]), None)
            m = n if bad is None else bad
            off = max((abs(w[i][0] - ref[3][i][0]) for i in range(m)), default=0.0)
            line.append(f"{nm} {a:.0f} s {p}: {n} writes, " + ("the same" if bad is None else f"DIFFERENT from {w[bad][0]:.2f} s on ({w[bad][1]:03X} {w[bad][2]:02X} for {ref[3][bad][1]:03X} {ref[3][bad][2]:02X})") + f", clock {off:.3f}")
            out.append((nm, a, p, q, None if bad is None else w[bad][0], off))
        print(f"  {TUNES[q]}{'' if opl else ', no OPL4,'} (the longest: {ref[0]} {ref[2]:.0f} s, {ref[1]}, {len(ref[3])} writes)" + "".join("\n      " + x for x in line))
    return out


# --- the voices -------------------------------------------------------------------------------------------------------------------------------------------------
def phrases(runs):
    print("\nPHRASES on the OPL4's wave part: whole, or cut by the next of its slot after how much; the start after the request")
    tot = defaultdict(list)
    for r in runs:
        if not r.opl:
            continue
        ph = [(t, int(f[1], 16)) for t, f in r.by["M"] if f[0] == "phrase"]
        keys = [(t, int(f[0], 16) - 0x68, int(f[1], 16)) for t, f in r.by["w"] if 0x68 <= int(f[0], 16) < 0x80]
        for t, c in ph:
            on = next(((u, s) for u, s, v in keys if u >= t and v & 0x80), None)
            if on is None or on[0] > t + 0.02:
                tot[r.place(t)].append((r, t, c, 0.0, "never began"))
                continue
            u, s = on
            off = next((x for x, z, v in keys if z == s and x > u + 1e-6), r.end)
            need = (r.rom.row(c)[2] - 64) / 7848.8
            by = next((d for x, d in ph if abs(x - off) < 0.002 and x > t), None)
            tot[r.place(t)].append((r, t, c, min(1.0, (off - u) / need), "whole" if off - u >= need else f"cut by ${by:02X}" if by else "the run's end" if off == r.end else "stopped"))
    for p in by_place(tot):
        l = tot[p]
        w = Counter(x[4] for x in l)
        print(f"  {p:15s} {len(l):4d} asked, {w['whole']:4d} whole; " + "; ".join(f"${c:02X} {why} x{n}" for (c, why), n in Counter((x[2], x[4]) for x in l if x[4] != "whole").most_common(8)))
    return tot


def sides(runs):
    """[(run, time, place, what)]: with an OPL4, whatever goes to one speaker alone, or to the chip's other output (the recording has the two sides added up): a channel's output bits
    (C0h-C8h, 5-4), a voice's PAN and CH at its key-on (68h-7Fh, 4-0), the two mixes (F8h, F9h) left against right"""
    print("\nSIDES. The music's channels, the voices and the mixes that do not go to both speakers alike")
    out = []
    for r in runs:
        v = [(t, f"the FM's channel {int(f[0], 16) - 0xC0 + 9 * int(k)} to {('no side', 'the left alone', 'the right alone')[int(f[1], 16) >> 4 & 3]}")
             for k in "01" for t, f in r.by[k] if 0xC0 <= int(f[0], 16) <= 0xC8 and int(f[1], 16) >> 4 & 3 != 3] if r.opl else []
        for t, f in r.by["w"] if r.opl else []:
            a, b = int(f[0], 16), int(f[1], 16)
            if 0x68 <= a < 0x80 and b & 0x80 and b & 0x1F:
                v.append((t, f"a voice with PAN {b & 15}, CH {b >> 4 & 1}"))
            elif a in (0xF8, 0xF9) and b >> 3 & 7 != b & 7:
                v.append((t, f"{'the FM' if a == 0xF8 else 'the voices'} mixed {b & 7} left, {b >> 3 & 7} right"))
        v.sort()
        print(f"  {r.name:8s} {len(v)}" + "".join(f"; {t:.2f} s, {r.place(t)}: {w}" for t, w in v[:4]))
        out += [(r.name, t, r.place(t), w) for t, w in v]
    return out


def quiet(runs):
    print("\nQUIET. What the chips that have nothing to play are told: writes that could be heard")
    out = []
    for r in runs:
        if r.opl:
            v = [(t, "SCC channel %d at volume %d" % (int(f[0]) - 9, int(f[1], 16) & 15)) for t, f in r.by["S"] if 10 <= int(f[0]) <= 14 and int(f[0]) != 12 and int(f[1], 16) & 15]
            v += [(t, "PSG channel %s at volume %d" % ("ABC"[int(f[0]) - 8], int(f[1], 16) & 31)) for t, f in r.by["P"] if 8 <= int(f[0]) <= 10 and int(f[1], 16) & 31]
        else:
            v = [(t, "the FM is written") for t, f in r.by["0"] + r.by["1"] if 0xB0 <= int(f[0], 16) <= 0xB8 and int(f[1], 16) & 0x20]
        v.sort()
        print(f"  {r.name:8s} {len(v)}" + "".join(f"; {t:.2f} s, {r.place(t)}: {w}" for t, w in v[:4]))
        out += [(r.name, t, r.place(t), w) for t, w in v]
    return out


# --- what the arcade asks for --------------------------------------------------------------------------------------------------------------------------------------
def asked(runs, logs):
    """the commands of the arcade's own logs of a round, a minute, beside the port's requests there"""
    print("\nASKED. The arcade's sound commands in its own logs of each round (times a minute of play) that this never asks for there, and the other way")
    out = []
    port, mins = defaultdict(Counter), Counter()
    for r in runs:
        for t, f in r.by["Q"]:
            port[r.place(t)][ARCADES.get(r.rom.command(int(f[0], 16)), r.rom.command(int(f[0], 16)))] += 1
        for t, _ in r.by["t"]:
            mins[r.place(t)] += VBL / 60
    for p, files in logs.items():
        n, m = Counter(), 0.0
        for f in files:
            ln = [x.split() for x in open(f) if x[0] != "#"]
            t = [float(x[1]) for x in ln]
            n.update(int(x[3], 16) for x in ln)
            m += (max(t) - min(t)) / 60
        eff = {c: k for c, k in n.items() if 6 <= c <= 0x30 or 0x3E <= c <= 0x4F}
        have = port.get(p, Counter())
        miss = {c: k / m for c, k in eff.items() if not have[c]}
        more = {c: k / mins[p] for c, k in have.items() if c < 0x52 and not eff.get(c)}
        print(f"  {p:10s} the arcade {m:.1f} min, this {mins[p]:.1f} min; never here: " + (", ".join(f"${c:02X} {v:.1f}" for c, v in sorted(miss.items())) or "none") +
              "; here alone: " + (", ".join(f"${c:02X} {v:.1f}" for c, v in sorted(more.items())) or "none"))
        print("      both: " + ", ".join(f"${c:02X} {k / m:.1f}/{have[c] / max(mins[p], 1e-9):.1f}" for c, k in sorted(eff.items()) if have[c]))
        out.append((p, miss, more))
    return out


# --- second by second --------------------------------------------------------------------------------------------------------------------------------------------
def seconds(r, d):
    """DIR/NAME.tsv: a line a second: when, where, the tune, and the RMS and peak (dBFS) of the music, of the voices' part (the PSG without an OPL4), of the effects"""
    Path(d).mkdir(parents=True, exist_ok=True)
    tn = r.tunes()
    p = r.music()
    with open(Path(d) / f"{r.name}.tsv", "w") as f:
        f.write("second\tplace\ttune\tmusic_loudness\tleft_rms\tleft_peak\tright_rms\tright_peak\teffects_rms\teffects_peak\n")
        t = r.t0
        while t + 1 <= r.end:
            q = next((TUNES[x[2]] for x in tn if x[0] <= t < x[1]), "-")
            v = [x for st in "LRX" for x in r.rms(st, t, t + 1)]
            f.write(f"{t:.1f}\t{r.place(t)}\t{q}\t{db(r.cut(p, t, t + 1).mean()):.1f}\t" + "\t".join(f"{x:.1f}" for x in v) + "\n")
            t += 1


def fit(r, w):
    """the gains of a run's parts in openMSX's own mix, by the same course recorded whole: the least squares second by second, each part with the samples beside it (the
    two records begin within a sample of each other, openMSX filters the SCC's); fx.wav's delay is found first"""
    fs, t0 = r.fs, max(r.t0, w.t0)
    n = int(min(r.end, w.end) - t0) - 1
    m = int(fs)

    def part(a, c, t, d):
        i = int(round((t - r.t0) * fs)) + d
        return a[i:i + m, c].astype(np.float64) / 32768

    def effects(t, d):
        i = np.round((t - r.t0 + (np.arange(m) + d) / fs) * r.xs).astype(np.int64)
        return np.stack([r.x[np.clip(i + k, 0, len(r.x) - 1), 0].astype(np.float64) for k in (-1, 0, 1)]).mean(0) / 32768

    def whole(t):
        i = int(round((t - w.t0) * fs))
        return w.a[i:i + m, 0].astype(np.float64) / 32768

    secs = [t0 + 1 + k for k in range(n - 2) if r.a[int((t0 + 1 + k - r.t0) * fs):int((t0 + 2 + k - r.t0) * fs), 0].any()]
    loudest = sorted(secs, key=lambda t: -float(effects(t, 0).std()))
    lags = Counter()
    for t in loudest[:12]:
        y = whole(t)
        A = np.stack([part(r.a, c, t, d) for c in (0, 1) for d in (-2, -1, 0, 1, 2)], 1)
        y = y - A @ np.linalg.lstsq(A, y, rcond=None)[0]
        z = np.fft.irfft(np.fft.rfft(y, 2 * m) * np.conj(np.fft.rfft(effects(t, 0), 2 * m)))
        k = int(np.argmax(np.abs(z)))
        lags[k if k < m else k - 2 * m] += 1
    lag = lags.most_common(1)[0][0]
    out = []
    for t in loudest[:40]:
        y = whole(t)
        A = np.stack([part(r.a, c, t, d) for c in (0, 1) for d in (-2, -1, 0, 1, 2)] + [effects(t, d - lag) for d in range(-3, 4)], 1)
        g = np.linalg.lstsq(A, y, rcond=None)[0]
        left = float(((y - A @ g) ** 2).mean() / max((y ** 2).mean(), 1e-12))
        out.append((g[:5].sum(), g[5:10].sum() if part(r.a, 1, t, 0).any() else np.nan, g[10:].sum(), left))
    return lag, np.array(out)


def refills(runs):
    print("\nREFILLS. How late the ring's refills begin, in lines of the V9958 after their usual line (each writes five samples ahead, ten lines: later than that and old samples play)")
    base = defaultdict(list)
    for r in runs:
        for t, f in r.by["R"]:
            if int(f[1]) >= 0:
                base[r.place(t), int(f[0])].append(int(f[1]))
    use = {e: int(np.percentile(l, 10)) for e, l in base.items()}           # (the front and the bonus round have their own schedules)
    tot = defaultdict(list)
    for r in runs:
        for t, f in r.by["R"]:
            if int(f[1]) >= 0:
                d = int(f[1]) - use[r.place(t), int(f[0])]
                tot[r.place(t)].append((d + 262 if d < -100 else d, r.name, t, int(f[0])))
    for w in sorted({tuple(use.get((p, e), -1) for e in range(6)) for p, _ in use}):
        print("  usual lines (events 0-5) " + " ".join(f"{x:3d}" for x in w) + "   " + ", ".join(p for p in by_place({p for p, _ in use}) if tuple(use.get((p, e), -1) for e in range(6)) == w))
    for p in by_place(tot):
        l = tot[p]
        d = np.array([x[0] for x in l])
        w = sorted(l, reverse=True)[:3]
        print(f"  {p:15s} {len(l):7d} refills; half within {np.percentile(d, 50):.0f} lines, 99 of a hundred within {np.percentile(d, 99):.0f}, 999 of a thousand {np.percentile(d, 99.9):.0f}; the latest "
              + ", ".join(f"{a} (event {e}, {n} {t:.2f})" for a, n, t, e in w))
    return tot


# --- clicks -----------------------------------------------------------------------------------------------------------------------------------------------------
def clicks(runs, arc=None):
    print("\nCLICKS. The music's wave jumps five times farther than it does about there: with a note's start, a level or a stop written there, at a place where the arcade's own playing\n"
          "of the tune jumps too, in every turn of a note's own wave, and with nothing")
    tot = defaultdict(lambda: [Counter(), [], {}])
    for r in runs:
        w = [(t, k, f) for t, k, f in r.ev if k in ("0", "1") and (0xB0 <= int(f[0], 16) <= 0xB8 or int(f[0], 16) in CARRIERS or 0x40 <= int(f[0], 16) <= 0x55)] if r.opl else \
            [(t, k, f) for t, k, f in r.ev if k in ("S", "P")]
        wt = np.array([t for t, _, _ in w]) if w else np.array([0.0])
        tn = r.tunes()
        for ch in ("L",) if r.opl else ("L", "R"):
            for t, h, m in click_times(r.a[:, "LR".index(ch)].astype(np.float32) / 32768, r.fs):
                at = r.t0 + t
                i = np.searchsorted(wt, at - 0.030)
                near = [w[j] for j in range(i, min(len(w), i + 400)) if w[j][0] < at + 0.004]
                kind = "nothing"
                if near:
                    kind = "a note" if any(k in "01" and 0xB0 <= int(f[0], 16) <= 0xB8 and int(f[1], 16) & 0x20 for _, k, f in near if k in "01") else \
                        "a key off" if any(k in "01" and 0xB0 <= int(f[0], 16) <= 0xB8 for _, k, f in near if k in "01") else "a write"
                if kind == "nothing" and arc and r.opl:
                    now = next((x for x in tn if x[0] <= at < x[1]), None)
                    if now and np.any(np.abs(arc["steps"].get(int(TUNES[now[2]][1:], 16), np.zeros(0)) - (at - now[0])) < 0.05 + 0.0012 * (at - now[0])):   # (the port's clock runs 0.09 % faster)
                        kind = "the arcade's own"
                if kind == "nothing":               # (a bass note's wave has such a step in each of its turns: four like it within 60 ms and more are no click)
                    d = np.abs(np.diff(r.raw(ch, at - 0.06, at + 0.06)))
                    if len(set((np.flatnonzero(d > 0.6 * h) / r.fs / 0.004).astype(int))) >= 4:
                        kind = "the wave's own"
                o = tot[r.place(at)]
                o[0][kind] += 1
                o[2][kind] = max(o[2].get(kind, (0,)), (h, r.name, at))
                if kind == "nothing":
                    o[1].append((h, r.name, at, m))
    for p in by_place(tot):
        c, l, top = tot[p]
        l.sort(reverse=True)
        print(f"  {p:15s} " + ", ".join(f"{k} {c[k]} (the largest {top[k][0]:.2f} at {top[k][1]} {top[k][2]:.2f})" for k in sorted(c)) + "   " + ", ".join(f"{h:.3f} (usual {m:.3f}) at {n} {t:.3f}" for h, n, t, m in l[:4]))
    return tot


# --- the sums ---------------------------------------------------------------------------------------------------------------------------------------------------
def chip_scale(r):
    """the OPL4's own full scale in the record: a voice's highest sample there over its data's (the voices play at TL 0 and a mix of 0 dB)"""
    out = []
    ph = [(t, c) for t, c, _ in voices_of(r)]
    for i, (t, c) in enumerate(ph):
        n = (r.rom.row(c)[2] - 64) / 7848.8
        if n < 0.2 or any(abs(u - t) < n + 0.1 for j, (u, _) in enumerate(ph) if j != i) or any(u < t < u + 4 for u, _ in ph[max(0, i - 1):i]):
            continue
        out.append(np.abs(r.raw("R", t, t + n)).max(initial=0) / (np.abs(r.rom.pcm(c).astype(int)).max() / 128))
    return float(np.median(out)) if out else None


def sums(runs, block=1 << 20):
    print("\nSUM. The parts added up as openMSX's own mix has them: the peak, and the time at or over its full scale; and the OPL4's two parts alone against the chip's own full scale\n"
          "(a voice's loudest sample, TL 0): openMSX never adds them inside the chip, a real one does")
    tot = defaultdict(lambda: [0.0, 0, 0.0, 0, 0.0, 0, -9.0])
    scale = [x for x in (chip_scale(r) for r in runs if r.opl) if x]
    scale = float(np.median(scale)) if scale else None
    for r in runs:
        n = len(r.a)
        for a in range(0, n, block):
            y = r.a[a:a + block].astype(np.float32) / 32768
            chip = y[:, 0] + y[:, 1]
            z = chip
            if r.x is not None:
                i = ((a + np.arange(len(y))) / r.fs * r.xs).astype(np.int64)
                z = chip + r.x[np.minimum(i, len(r.x) - 1), 0].astype(np.float32) / 32768 * r.fxg
            for k in range(0, len(y), 4410):
                t = r.t0 + (a + k) / r.fs
                o = tot[r.place(t)]
                c, m = np.abs(chip[k:k + 4410]), np.abs(z[k:k + 4410])
                o[0] = max(o[0], float(m.max()))
                o[1] += int((m >= 1.0).sum())
                o[2] = max(o[2], float(c.max()))
                if r.opl and scale:
                    w = int((c > scale).sum())
                    o[3] += w
                    if w and t - o[6] > 0.35:
                        o[5] += 1
                    if w:
                        o[6] = t
                o[4] += len(m) / r.fs
    if scale:
        print(f"  the chip's full scale lies at {20 * np.log10(scale):.1f} dB in the mix")
    print(f"  {'place':15s} {'seconds':>8s} | {'whole peak':>10s} {'over, ms':>9s} | " + (f"{'FM + voices':>11s} {'over the chip, ms a minute':>27s} {'times a minute':>15s}" if scale else f"{'music peak':>11s}"))
    for p in by_place(tot):
        a, b, c, d, s, e, _ = tot[p]
        print(f"  {p:15s} {s:8.1f} | {20 * np.log10(max(a, 1e-6)):8.1f}dB {b / 44.1:9.1f} | {20 * np.log10(max(c, 1e-6) / (scale or 1)):+9.1f}dB" + (f" {d / 44.1 / (s / 60):26.1f} {e / (s / 60):15.1f}" if scale else ""))
    return tot


# --- tails ------------------------------------------------------------------------------------------------------------------------------------------------------
def tails(runs):
    print("\nTAILS. Sound where nothing should sound: the music from 0.3 s after a stop, the wave part with no phrase in play, the effects' channel with its slot free")
    out = []
    for r in runs:
        m = r.music("flat")
        c = r.cmds()
        for (t, q), (u, n) in zip(c, c[1:] + [(r.end, 0)]):
            if q == 0xFF and u - t > 0.5:
                p = r.cut(m, t + 0.3, u - 0.02)
                if len(p) and db(p.max()) > -70:
                    i = int(np.argmax(p))
                    k = min(100, len(p) - 10)               # (a note let go dies away by its own release: a second later it is softer, and it never grows)
                    fall = float(db(p[:10].mean()) - db(p[k:k + 10].mean())) / (k * HOP) if k > 20 else 0.0
                    dying = fall > 3.0 and i < 10
                    out.append((r.name, t + 0.3 + i * HOP, f"a dying note after a stop ({fall:.0f} dB a second)" if dying else "music after a stop", float(db(p.max()))))
        if r.opl:
            on, busy = {}, []
            for t, k, f in r.ev:
                if k == "w":
                    a, v = int(f[0], 16), int(f[1], 16)
                    if 0x68 <= a < 0x80:
                        if v & 0x80:
                            on.setdefault(a, t)
                        elif a in on:
                            busy.append((on.pop(a), t))
            busy += [(t, r.end) for t in on.values()]
            p = r.p("R", "flat").copy()
            for a, b in busy:
                p[max(0, int((a - r.t0) / HOP) - 1):int((b - r.t0) / HOP) + 4] = 0
            for i in np.flatnonzero(db(p) > -70)[:5]:
                out.append((r.name, r.t0 + i * HOP, "wave part with no phrase", float(db(p[i]))))
        p = r.p("X", "flat").copy()
        for f in effects_of(r):
            if f.z:
                p[max(0, int((f.z - r.t0) / HOP) - 1):int(((f.end or r.end) - r.t0) / HOP) + 3] = 0
        for i in np.flatnonzero(db(p) > -70)[:5]:
            out.append((r.name, r.t0 + i * HOP, "effects' channel, slot free", float(db(p[i]))))
    for x in out[:20]:
        print(f"  {x[0]:8s} {x[1]:8.2f}  {x[2]}: {x[3]:.1f} dB")
    if not out:
        print("  none")
    return out


# --- the balance ------------------------------------------------------------------------------------------------------------------------------------------------
def voices_of(r):
    """the OPL4's phrases: (time, command, place)"""
    return [(t, int(f[1], 16), r.place(t)) for t, f in r.by["M"] if f[0] == "phrase"]


VOICE_RATE = 44100 * 2 ** -3 * (1024 + 434) / 1024      # the wave part's own rate for the voices (tools/opl4/okiwave.py)
VOICED = 0.90                                       # (a voice that sounds alone fits the ROM's samples by 0.97 and more)


def voiced(runs):
    """{place: [(how well it fits, run, time, command, seconds looked at)]}: the voices that sound alone against the ROM's own samples: the right phrase, at its pitch, from its start"""
    print("\nVOICES against the ROM's samples of them (200 to 3400 Hz), where one sounds alone for a tenth of a second and more: 1.00 is the phrase itself")
    out, seen = defaultdict(list), defaultdict(set)
    for r in runs:
        if not r.opl or r.a is None:
            continue
        keys = [(t, int(f[0], 16) - 0x68, int(f[1], 16)) for t, f in r.by["w"] if 0x68 <= int(f[0], 16) < 0x80]
        on = []
        for t, c, pl in voices_of(r):
            k = next(((u, s) for u, s, v in keys if t <= u < t + 0.02 and v & 0x80), None)
            if k:
                need = (r.rom.row(c)[2] - 64) / VOICE_RATE
                on.append((k[0], min([k[0] + need, r.end] + [x for x, z, v in keys if z == k[1] and x > k[0] + 1e-6]), c, pl))
                seen[pl].add(c)
        for i, (u, e, c, pl) in enumerate(on):
            if any(j != i and x <= u < y + 0.02 for j, (x, y, _, _) in enumerate(on)):
                continue
            e = min([e] + [x for x, *_ in on if x > u])
            if e - u < 0.1:
                continue
            x = r.raw("R", u - 0.001, e - 0.002)
            q = r.rom.pcm(c).astype(np.float64) / 128
            n = 1 << (len(x) + 400).bit_length()
            y = np.interp(np.arange(len(x)) / r.fs * VOICE_RATE, np.arange(len(q)), q, left=0, right=0)
            f = np.fft.rfftfreq(n, 1 / r.fs)
            X, Y = (np.fft.rfft(z, n) * ((f > 200) & (f < 3400)) for z in (x, y))
            k = np.fft.irfft(X * np.conj(Y), n)[:int(0.006 * r.fs)]
            out[pl].append((float(k.max() / max(np.sqrt((np.fft.irfft(X, n) ** 2).sum() * (np.fft.irfft(Y, n) ** 2).sum()), 1e-12)), r.name, u, c, e - u))
    for p in by_place(out):
        l = sorted(out[p])
        have = {x[3] for x in l}
        print(f"  {p:15s} {len(l):4d} alone, {len(have)} phrases of {len(seen[p])}: half {l[len(l) // 2][0]:.3f}, the worst " + "; ".join(f"${c:02X} {v:.3f} ({nm} {t:.2f} s)" for v, nm, t, c, _ in l[:3]))
    return out


ARCADES = {0x02: 0x0F, 0x04: 0x0A, 0x50: 0x48, 0x51: 0x49}      # rows of the port's own: the bonus round's shot, the sniper's, his punch with the cry after it


def balance(runs, arc):
    """({place: {command: (over its tune, the arcade's, how many)}}, {command: [(its loudest 50 ms in dB, place, run, time)]})"""
    if arc:
        print("\nBALANCE. Each effect (its loudest 50 ms, K weighted) over the tune that plays under it, beside the arcade's own two: the difference (0: the arcade's balance)")
    acc = defaultdict(lambda: defaultdict(list))
    lev = defaultdict(list)
    for r in runs:
        m = r.music()
        tn = r.tunes()
        px = r.p("X")
        ev = [(f.z, f.c, f.place, min(f.n, f.total) / FX_RATE, px) for f in effects_of(r) if f.z and f.n > 0.6 * f.total]
        if r.opl:
            pw = r.p("R")
            ev += [(t, c, pl, 0.6, pw) for t, c, pl in voices_of(r)]
        for t, c, pl, n, stem in ev:
            now = next((x for x in tn if x[0] <= t < x[1] - 0.2), None)
            e = punch(r.cut(stem, t, t + max(n, 0.1)))
            lev[c].append((e, pl, r.name, t))
            if now is None or not arc:
                continue
            tl = loud(r.cut(m, now[0], now[1]))
            tc = int(TUNES[now[2]][1:], 16)
            ac = ARCADES.get(c, c)
            if ac in arc["fx"] and tc in arc["tune"]:
                a = punch(arc["fx"][ac]) - loud(arc["tune"][tc])
                acc[pl][c].append((e - tl, a))
    out = {}
    if not arc:
        return out, lev
    for p in by_place(acc):
        l = acc[p]
        alls = [x - a for v in l.values() for x, a in v]
        out[p] = {c: (float(np.median([x for x, _ in v])), v[0][1], len(v)) for c, v in l.items()}
        print(f"  {p:15s} all of them, the median: {np.median(alls):+.1f} dB from the arcade's")
        print("      " + "; ".join(f"${c:02X} {m:+.0f} ({a:+.0f}: {m - a:+.1f})" for c, (m, a, n) in sorted(out[p].items())))
    sounds(lev, arc)
    return out, lev


def sounds(lev, arc):
    """each effect and voice as loud in every round? And against the arcade's own of it, beside what round 1's sounds have"""
    print("\nSOUNDS. Each effect and voice (its loudest 50 ms, dB): in round 1 (or where it is met first), how much softer or louder in the other places; then over the arcade's own of it,\n"
          "against the median of round 1's sounds: under 0, softer than round 1's way")
    med = {c: {p: float(np.median([x[0] for x in l if x[1] == p])) for p in {x[1] for x in l}} for c, l in lev.items()}
    over = {c: float(np.median([x[0] for x in l])) - punch(arc["fx"][ARCADES.get(c, c)]) for c, l in lev.items() if ARCADES.get(c, c) in arc["fx"]}
    for what, cs in (("effects", [c for c in med if not (0x3E <= c < 0x50 and c in over)]), ("voices", [c for c in med if 0x3E <= c < 0x50 and c in over])):
        one = [over[c] for c in cs if c in over and "round 1" in med[c]]
        base = float(np.median(one)) if one else 0.0
        print(f"  the {what}: round 1's stand {base:+.1f} dB over the arcade's scale (its median)")
        for c in sorted(cs):
            pl = by_place(med[c])
            first = med[c][pl[0]]
            other = ", ".join(f"{p} {med[c][p] - first:+.1f}" for p in pl[1:])
            print(f"    ${c:02X}  {pl[0]} {first:6.1f}" + (f"; {other}" if other else "") + (f"; against round 1's way {over[c] - base:+.1f}" if c in over else ""))
    return med, over


def mix(runs):
    print("\nMIX. The whole mix over the tune alone (dB, K weighted, 50 ms at a time): a tenth, half, nine tenths of the time under it; and the part of the time that the music is the loudest thing")
    out = []
    for r in runs:
        m, z = r.music(), r.total()
        for t, u, q, place, why in r.tunes():
            if u - t < 8:
                continue
            a, b = r.cut(m, t, u), r.cut(z, t, u)
            n = min(len(a), len(b)) // 5
            a, b = a[:n * 5].reshape(n, 5).mean(1), b[:n * 5].reshape(n, 5).mean(1)
            v = db(b) - loud(r.cut(m, t, u))
            p = np.percentile(v, [10, 50, 90])
            top = float((a > 0.5 * b).mean())
            out.append((r.name, t, q, place, *p, top))
            print(f"  {r.name:8s} {t:6.1f} {place:15s} {TUNES[q]}  {p[0]:+5.1f} {p[1]:+5.1f} {p[2]:+5.1f}   the music on top {100 * top:3.0f}% of the time")
    return out


# --- the verdict ------------------------------------------------------------------------------------------------------------------------------------------------
SOFT = 3.0                                          # dB: a tune softer than round 1's by more than the arcade has it so
HOLE = {True: 2.2, False: 6.0}                      # dB: a second of a tune softer than the tune's own way over the arcade's (good games: 1.3 at the most with an OPL4, 4.7 without)
REST = {0xFE: 3.0, 0xFF: 5.0, 4: 3.5}               # seconds without music inside a round, after a fade, a stop and GAME OVER's tune: round 1's 2.1, 3.8 and 2.8
WAY = {("the bonus", "round 4"): 28.0, ("the front", "the front"): 16.0, ("the front", "round 4"): 13.0, ("the front", "round 5"): 13.0, ("the front", "round 7"): 13.0, ("the front", "round 8"): 13.0, ("the front", "round 9"): 13.0}       # and on the way from a passage to another: round 1 to 2 takes 9.9 (docs/HW_OPL4.md
#                                                     G1); the attract's tune stops before COMMAND.COM as the arcade's does (docs/PORT_PLAN.md, test64), its round 14.9 s later
WAY_MOST, HELD = 11.5, 0.060                        # (HELD: seconds without a tick of the music)
PACE, DRAG = 300, 0.02                              # ticks looked at together, and how far their pace may stray (the drift tool's frames of 313 lines: 1.4 % at the most)
LOST, ONE = 2.0, {True: 45.0, False: 131.0}         # effects lost a minute, times round 1's: test ROM 60's own with an OPL4 and without (a run where nobody plays round 1 has less)
WEAK = 3.0                                          # dB: an effect or a voice softer in a place than in the first one that has it (round 1)
OWN = {"round 1": {0x33, 0x38, 0x3B}, "round 2": {0x35, 0x38, 0x3B}, "the bonus": {0x3A}, "round 4": {0x35, 0x38, 0x3B, 0x31}, "round 5": {0x33, 0x38, 0x3B}, "round 7": {0x33, 0x38, 0x3B}, "round 8": {0x35, 0x38, 0x3B},
       "round 9": {0x37, 0x38, 0x39}, "the ending": {0x33}}


def report(runs, arc, only=None):
    """prints the tables; what verdict() needs of them"""
    want = lambda k: only is None or k in only
    res = {"runs": runs}
    if want("levels"):
        res["levels"] = levels(runs, arc)
    if want("silence"):
        silence(runs)
        res["silence"] = [(r, a, b) for r in runs for a, b in silences(r, 1.5)]
    if want("ticks"):
        res["ticks"] = ticks(runs)
    if want("effects"):
        res["effects"] = effects(runs)
    if want("ring"):
        res["ring"] = ring(runs)
        for r in runs:
            print(f"  {r.name}: gain {getattr(r, 'ring_gain', 0):.2f} a step, delay {getattr(r, 'ring_delay', 0)} samples")
        refills(runs)
    if want("same"):
        res["same"] = same(runs)
    if want("phrases"):
        res["phrases"] = phrases(runs)
    if want("voiced"):
        res["voiced"] = voiced(runs)
    if want("sides"):
        res["sides"] = sides(runs)
    if want("quiet"):
        res["quiet"] = quiet(runs)
    if want("clicks"):
        res["clicks"] = clicks(runs, arc)
    if want("sum"):
        res["sum"] = sums(runs)
    if want("tails"):
        res["tails"] = tails(runs)
    if want("balance"):
        res["balance"] = balance(runs, arc)
    if want("mix"):
        res["mix"] = mix(runs)
    return res


def verdict(res):
    """what a player hears that round 1 has not"""
    bad = []
    for r, t, q, place, l, l1, d, ad in res.get("levels", []):
        c = int(TUNES[q][1:], 16)
        if place in OWN and c not in OWN[place] | {0x3C, 0x3D}:         # (GAME OVER and the name entry come in any)
            bad.append(f"{r.name} {t:.1f} s, {place}: {TUNES[q]} plays, a tune that the arcade has not there")
        if ad - d > SOFT:
            bad.append(f"{r.name} {t:.1f} s, {place}: {TUNES[q]} is {ad - d:.1f} dB softer against round 1's $33 than the arcade has it")
    for r in res["runs"]:
        bad += [f"{r.name} {t:.0f} s, {place}: {TUNES[q]} is {-d:.1f} dB softer than its own way for {n} s" for t, n, place, q, d in r.soft]
    for r, a, b in res.get("silence", []):
        c = [q for t, q in r.cmds() if t <= a + 0.05]
        nxt = [t for t, q in r.cmds() if t > a + 0.05]
        if not c or not nxt or b > r.end - 0.3:
            continue
        pa, pb = r.place(a), r.place(b)
        most = REST.get(c[-1], 2.0) if pa == pb and pa.startswith("round") else WAY.get((pa, pb), WAY_MOST)
        if b - a > most:
            bad.append(f"{r.name} {a:.1f} s, {pa}{'' if pa == pb else ' to ' + pb}: no music for {b - a:.1f} s ({most:.1f} at the most)")
    for p, (n, s, k, mx, _, l) in res.get("ticks", {}).items():
        for d, nm, t in sorted(l, reverse=True)[:3]:
            if d > HELD:
                bad.append(f"{nm} {t:.2f} s, {p}: the music stands still for {d * 1000:.0f} ms")
    for r in res["runs"] if "ticks" in res else []:
        bad += [f"{r.name} {a:.1f} s, {pl}: the music's clock is {abs(e) * 100:.1f} % {'slow' if e > 0 else 'quick'} for {PACE * VBL:.0f} s" for a, pl, e in r.pace[:3]]
    for p, (a, n, w, k, l, *late) in res.get("ring", {}).items():
        if late and late[0][2]:
            bad.append(f"{p}: {late[0][2]} of {late[0][0]} effects are rough from end to end: they began behind another interrupt")
        for b, nm, t, c, first in l[:3]:
            bad.append(f"{nm} {t:.2f} s, {p}: the effect ${c:02X} has {b} wrong samples, from its {first}th on")
    for p, (c, l, _) in res.get("clicks", {}).items():
        for h, nm, t, m in l[:3]:
            bad.append(f"{nm} {t:.3f} s, {p}: the music's wave jumps by {h:.3f} (usual {m:.3f}) with nothing written there")
    bad += [f"{nm} {t:.1f} s, {p}: {TUNES[q]} plays other notes from its second {d:.2f} on" for nm, t, p, q, d, off in res.get("same", []) if d is not None]
    for nm, t, p, what in res.get("sides", [])[:5]:
        bad.append(f"{nm} {t:.2f} s, {p}: not to both speakers alike: {what}")
    for nm, t, p, what in res.get("quiet", [])[:5]:
        bad.append(f"{nm} {t:.2f} s, {p}: {what}")
    for p, l in res.get("phrases", {}).items():
        bad += [f"{r.name} {t:.2f} s, {p}: the voice ${c:02X} {why}" for r, t, c, n, why in l if why in ("never began", "stopped")][:5]
    for p, l in res.get("voiced", {}).items():
        bad += [f"{nm} {t:.2f} s, {p}: the voice ${c:02X} is not the ROM's phrase at its pitch (it fits by {v:.2f})" for v, nm, t, c, _ in sorted(l)[:5] if v < VOICED]
    for nm, t, what, v in res.get("tails", []):
        if what.startswith("a dying note"):
            continue
        pl = next(r.place(t) for r in res["runs"] if r.name == nm)
        bad.append(f"{nm} {t:.2f} s, {pl}: {what} at {v:.0f} dB")
    for c, l in res.get("balance", (0, {}))[1].items():
        first = by_place({x[1] for x in l})[0]
        m = {p: float(np.median([x[0] for x in l if x[1] == p])) for p in {x[1] for x in l}}
        for p in by_place(m):
            if m[p] < m[first] - WEAK:
                bad.append(f"{p}: the {'voice' if 0x3E <= c < 0x50 else 'effect'} ${c:02X} is {m[first] - m[p]:.1f} dB softer than in {first}")
    if "effects" in res:
        a = {}
        for p, l in res["effects"].items():
            m = sum(1 for r in res["runs"] for t, _ in r.by["t"] if r.place(t) == p) * VBL / 60
            a[p] = sum(1 for x in l if x[2] < 0.25 and x[3] > 0.75) / max(m, 0.2)
        one = max(a.get("round 1", 0), ONE[res["runs"][0].opl])
        bad += [f"{p}: {v:.1f} effects a minute cut or refused that the arcade would play, round 1 {one:.1f}" for p, v in a.items() if v > LOST * one]
    return bad


def main(argv):
    dirs = [a for a in argv if not a.startswith("--")]
    opt = {a.split("=", 1)[0]: a.split("=", 1)[1] for a in argv if a.startswith("--") and "=" in a}
    runs = [Run(d) for d in dirs]
    Run.fxg = float(opt.get("--fxgain", Run.fxg))
    arc = E.arcade(cache=opt.get("--arcade"))
    for r in runs:
        print(f"{r.name}: {'with' if r.opl else 'without'} an OPL4, {r.end:.0f} s, {len(r.ev)} lines, {Path(r.prefix).name}")
    if "--fit" in opt:
        lag, g = fit(runs[0], Run(opt["--fit"]))
        print("the whole mix over the parts, second by second: left x%.3f, right x%.3f, fx x%.4f (fx.wav %+d samples of the mix's), left over %.1f %% (medians of %d seconds)"
              % (*np.nanmedian(g[:, :3], 0), lag, 100 * np.median(g[:, 3]), len(g)))
        return 0
    if "--seconds" in opt:
        for r in runs:
            seconds(r, opt["--seconds"])
    res = report(runs, arc, opt["--only"].split(",") if "--only" in opt else None)
    if "--mame" in opt:
        logs = defaultdict(list)
        for x in opt["--mame"].split(","):
            logs[x.split(":", 1)[0]].append(x.split(":", 1)[1])
        asked(runs, logs)
    bad = verdict(res)
    print()
    for b in bad:
        print("NOT AS ROUND 1: " + b)
    print(f"ears: {len(bad)} things that round 1 has not" if bad else "ears: nothing that round 1 has not")
    return 1 if bad and "--check" in argv else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
