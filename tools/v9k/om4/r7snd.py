#!/usr/bin/env python3
"""r7snd.py PREFIX RUN... [--opl 0|1|01] [--gate] [--noise N] [--phase L] [--only HEX,HEX] [--cut] [--tunes] (om4s, 2026-12-23): round 7's sounds in the port beside the arcade's, command by command: the runs of
MAME (step om1's: $JY_RUNS) played by their own keys in the small machine (r7cmp.py play), every sound that the port asks for followed to its end.

For each command: how often the arcade sends it and how many of those the port asks for on the same tick (or within two), what the port plays for it (sfx_tabv.inc's row, an OPL4's phrase), and
what becomes of it, in the arcade (its driver's rule: a newer sound takes the YM2203's voices that it uses, a phrase the OKI's voice) and in the port (the SCC's one slot, as the machine plays it):
  whole     heard to its end                    cut       by a newer one: how much of its length was heard, in the mean
  none      never begun: a voice of higher priority was speaking (without an OPL4), or a newer sound came in the same frame
and of the port's effects also: late, the longest time from the request to the first sample, in ms; bad, samples other than the ROM's.
The runs in which he dies (n7d*, n7go) are played with his death. --tunes: the tunes, the fade, the stops and the phrases of each run by tick, the arcade's and under them the port's.
--cut: who cuts it, in both. --only: these commands. --gate: with the crowd's gate (the product's crowd; without it the arcade's). Exit 1 when a command that the arcade sends ends in an empty row, a
sample is not the ROM's, or an effect begins more than LATE after its request.
As a module: heard(prefix, run, ...) -> [Sound]."""
import argparse
import collections
import ctypes as C
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "om1"), str(HERE), str(HERE.parents[1])]
import msxsfx  # noqa: E402
import r7cmp  # noqa: E402
from machine import LN, S, Build, Machine, labels  # noqa: E402

LATE = {0x3F: 42.0}                                             # ms: a request waits for the V9958's next blank (16.7) and its line, 25 at most; his punch one blank more, for the cry (msx/sound.asm pv_hold)
SHELL = 0x28                                                    # the shell of ED-209, of round 2's van and of the turrets: from step fx72 on a phrase of an OPL4 with 256 KiB of wave RAM or more (msx/opl4/oki.asm OK_SHL)
COIN = 0x05                                                     # the coin slot's: no machine here has one
TUNE = {1: 0x33, 2: 0x38, 3: 0x32, 4: 0x3C, 5: 0x31, 6: 0x35, 7: 0x37, 8: 0x3A, 9: 0x39, 10: 0x3D, 11: 0x3B, 0xFE: 0xC2, 0xFF: 0x01}      # mus_q's requests (docs/HW_OPL4.md, 3): the fade as its first step, the stop
TUNES = set(range(0x31, 0x3E)) - {0x34, 0x36}
REST = {0x34: 0x14, 0x36: 0x0A}                                 # the port's own rows: the rest of the boss's shots, after the stomp (msx/boss5.asm b5s4)
CRIES = {0x45, 0x48, 0x49}                                      # the men's: too many for a list of the passage
Sound = collections.namedtuple("Sound", "t tick cmd heard end late bad")       # the seconds, its command, how long it was heard (s; None: never begun), the command that cut it (or "")


class Ear(Machine):
    """the machine with a list of what is asked for (msx/isr.asm sfx) and of the phrases that the OPL4 starts (msx/opl4/oki.asm okc1)"""

    def stop_at(self, a, bank=None, fn=None):
        if a == "sfx" and fn:
            f0, self.asks, self.phr, self.mus, self.tks = fn, [], [], [], []
            s = labels(self.b.prefix + ".snd.labels")

            def fn(q):
                a = q.L.m_get(q.m, 9)
                q.asks.append((q.t, None if a == 0x10 and q.peek(q.b.g["sfx"]) == 0xC3 else a))         # (a trooper's own request: it ends there, msx/v9k/v9gate5.asm j7i_tq)
                return f0(q)

            def phrase(q):
                if q.L.m_get(q.m, 2) == q.b.g["SND_BANK"]:
                    e = q.L.m_get(q.m, 11) & 255
                    q.phr.append((q.t, SHELL if e == 18 else 0x3E + e))

            def tune(q):
                if q.L.m_get(q.m, 2) == q.b.g["SND_BANK"]:
                    q.mus.append((q.t, TUNE.get(q.L.m_get(q.m, 9), 0)))
            super().stop_at(s["okc1"], None, phrase)
            super().stop_at(s["op_cmd"], None, tune)
            super().stop_at(s["mus_cmd"], None, tune)
        super().stop_at(a, bank, fn)

    def run(self, *a, **k):
        r = super().run(*a, **k)
        if r is not None and hasattr(self, "mus"):
            self.tks.append(self.t)
        return r

    def plays(self):
        """[(command, its first sample's place in samples(), the last's, the samples played before its volume, the line it begins on, the line it ends on)]"""
        n = self.L.m_get(self.m, 13)
        return [tuple(int(v) for v in r) for r in np.ctypeslib.as_array(C.cast(self.L.m_ptr(self.m, 6), C.POINTER(C.c_int)), (max(n, 1), 6))[:n]]


r7cmp.Machine = Ear


class Rom:
    """the effects of a build: rows, samples, the OKI's voices"""

    def __init__(self, prefix):
        self.rom = Path(prefix + ".rom").read_bytes()
        self.lab = {**labels(prefix + ".labels"), **labels(prefix + ".snd.labels")}
        self.oki = {0x3E + i: b >> 6 for i, b in enumerate(self.at("oki_tab", 18))}
        if "OK_SHL" in self.lab:
            self.oki[SHELL] = self.at("oki_tab", 1, self.lab["OK_SHL"])[0] >> 6

    def at(self, name, n, off=0):
        a = self.lab["SND_BANK"] * 8192 + self.lab[name] - 0x8000 + off
        return self.rom[a:a + n]

    def phrase(self, c, wave=640):
        """is this command a phrase of an OPL4's with so many KiB of wave RAM"""
        return c in self.oki and wave >= (256 if c == SHELL else 128)

    def cmd(self, a):
        """a request's command: a projectile's type 50h-5Fh, his weapon 60h-63h (pq_pseudo)"""
        return self.at("pq_pseudo", 1, a - 0x50)[0] if 0x50 <= a < 0x64 else a

    def row(self, c):
        r = self.at("sfx_tab", 8, 8 * c)
        return dict(n=r[3] | r[4] << 8, use=r[5], pri=r[6], vol=r[7], at=((r[0] + self.lab["SFX_BANK"]) & 255) * 8192 + (r[1] | r[2] << 8) - 0xA000)

    def pcm(self, c):
        """its samples, as the player goes through the banks"""
        r = self.row(c)
        a, out = r["at"], bytearray()
        while len(out) < r["n"]:
            k = min(r["n"] - len(out), 0x17C0 - a % 8192)
            out += self.rom[a:a + k]
            a += k + 8192 - 6080
        return bytes(out)


def arcade(run, cap, ks=None):
    """the run's sounds as the arcade's chips play them. cap: msxsfx.capture's spans with their lengths, {command: (voices, seconds)}; the OKI's voice in bits 8-11"""
    ev = []
    for ln in (Path(r7cmp.os.environ["JY_RUNS"]) / run / "sound.txt").read_text().splitlines():
        if ln[0] != "#":
            _, t, tick, c, _ = ln.split()
            ev.append((float(t), r7cmp.at(int(tick)), int(c, 16)))      # (round 9's runs with a death: 0, a tick of the gun draw, which the port does not have)
    out, told = [], set()
    for i, (t, tick, c) in enumerate(ev):
        if ks and not ks[0] <= tick <= ks[-1] or (tick, c) in told:
            continue
        told.add((tick, c))
        if c not in cap or not cap[c][1]:
            out.append(Sound(t, tick, c, 0.0, "", 0, 0))
            continue
        use, sec = cap[c]
        cut = next(((u - t, d) for u, k, d in ev[i + 1:] if (k, d) != (tick, c) and (d == 1 or d in cap and cap[d][0] & use)), (9e9, ""))
        out.append(Sound(t, tick, c, min(sec, cut[0]), cut[1] if cut[0] < sec - 0.02 else "", 0, 0))
    return out


def capture(rom, folder):
    cap = Path(folder)
    x, fs = msxsfx.read_wav(cap / "sound.wav")
    out = {}
    for c, (t0, t1, used, off) in msxsfx.capture(cap).items():
        if c > 255:
            continue
        got = msxsfx.sound_of(x, fs, t0, min(t1, t0 + msxsfx.SPAN.get(c, 4.0)))
        use = used & 0x3F | (0x100 << rom.oki[c] if 0x3E <= c < 0x50 else 0)
        out[c] = (use or off, len(got[0]) / msxsfx.RATE if got else 0.0)
    return out


def heard(prefix, run, rom, opl=1, gate=False, noise=0, phase=0, build=None):
    """(the log of r7cmp.play, [Sound] of the port)"""
    from omcom import J
    tr = J.Run(run).trace
    init = Ear.__init__
    if phase:
        Ear.__init__ = lambda self, b, o=1, p=0, *a, **k: init(self, b, o, phase, *a, **k)
    try:
        lg = r7cmp.play(prefix, tr, gate=gate, opl=opl, noise=noise, build=build, die=run[2:3] in ("d", "g"))
    finally:
        Ear.__init__ = init
    m, out = lg.m, []
    smp, left, line = m.samples(), list(m.phr), LN / S
    pl = [(*p[:2], p[2] if p[2] > p[1] else len(smp), *p[3:]) for p in m.plays()]      # (the one that still sounds at the play's end)
    asks = {}                                                   # (a command asked for more than once in a tick, as every bullet of a crowd is, sounds once: the arcade's latch keeps one too)
    for (t, a), (tick, _) in zip(m.asks, lg.Z):
        if a is not None:
            asks.setdefault((tick, rom.cmd(a)), []).append(t)
    by, begun = collections.defaultdict(list), collections.defaultdict(list)     # each effect begun belongs to the last request of its command before it
    for (tick, c), ts in asks.items():
        by[c] += [(t, (tick, c)) for t in ts]
    for k, p in enumerate(pl):
        c = p[0] if p[0] < 0x50 else p[0] - 8                   # (a cry with his punch, 50h-51h: the pair's row)
        q = max(((t, g) for t, g in by[c] if t <= p[4] * line + line), default=None)
        if q:
            begun[q[1]].append((k, p[4] * line - q[0]))
            if p[0] >= 0x50 and (q[1][0], 0x3F) in asks:        # (the punch sounds in it)
                begun[q[1][0], 0x3F].append((k, p[4] * line - asks[q[1][0], 0x3F][0]))
    for (tick, c), ts in asks.items():
        t = ts[0]
        if opl and c == 0x3B:                                   # (the clear's jingle: the YM3812's tune)
            out.append(Sound(t, tick, c, rom.row(c)["n"] / msxsfx.RATE, "", 0, 0))
            continue
        if opl and rom.phrase(c, m.WAVE):                       # (the phrases: on the OPL4's wave part, a slot for each of the OKI's voices)
            k = next((i for i, (u, d) in enumerate(left) if d == c and -0.001 <= u - t < 0.06), None)
            if k is None:
                out.append(Sound(t, tick, c, None, "", 0, 0))
                continue
            u = left.pop(k)[0]
            sec = rom.row(c)["n"] / msxsfx.RATE
            cut = next(((w - u, d) for w, d in m.phr if w > u and rom.oki[d] == rom.oki[c]), (9e9, ""))
            out.append(Sound(t, tick, c, min(sec, cut[0]), cut[1] if cut[0] < sec - 0.02 else "", (u - t) * 1000, 0))
            continue
        if c >= 0x50 or not rom.row(c)["n"]:
            out.append(Sound(t, tick, c, 0.0, "", 0, 0))
            continue
        if not begun[tick, c]:
            out.append(Sound(t, tick, c, None, "", 0, 0))
            continue
        bad, n, sec = 0, 0.0, (rom.row(c)["n"] - 64) / msxsfx.RATE
        for k, _ in begun[tick, c]:
            p = pl[k]
            want = (rom.pcm(p[0]) + bytes(4096))[p[3]:]
            bad += sum(x != y for x, y in zip(smp[p[1]:p[2]], want))
            n += (p[2] - p[1]) / msxsfx.RATE
        nx, n = pl[k + 1] if k + 1 < len(pl) else None, min(sec, n)
        out.append(Sound(t, tick, c, n, nx[0] if n < sec - 0.02 and nx and (nx[4] - p[5]) * line < 0.05 else "", max(d for _, d in begun[tick, c]) * 1000, bad))
    return lg, out


def passage(run, ks):
    """the tunes, the fade's first step, the stops, the start's sound and the phrases of a run in MAME: [(tick, command)]"""
    out = []
    for ln in (Path(r7cmp.os.environ["JY_RUNS"]) / run / "sound.txt").read_text().splitlines():
        if ln[0] != "#":
            _, _, k, c, _ = ln.split()
            k, c = r7cmp.at(int(k)), int(c, 16)
            c = 0xC2 if 0xC1 <= c < 0xE0 else 0x01 if c == 0xC0 else c
            if ks[0] <= k <= ks[-1] and (c in TUNES or c in (0x01, 0x30, 0xC2) or 0x3E <= c < 0x50 and c not in CRIES) and not (c == 0xC2 and any(d == c and k - j < 60 for j, d in out)) and (k, c) not in out:
                out.append((k, c))
    return out


def passed(lg, v):
    """the same of the port"""
    m = lg.m
    out = [(sum(u <= t for u in m.tks) + 1, c) for t, c in m.mus]
    return sorted(set(out + [(s.tick, s.cmd) for s in v if s.cmd == 0x30 or 0x3E <= s.cmd < 0x50 and s.cmd not in CRIES]))


def total(v):
    """the seconds of it that are heard in all"""
    return sum(s.heard or 0 for s in v)


def summary(v):
    """(whole, cut, the cut ones' mean seconds, none) of a command's sounds"""
    cut = [s for s in v if s.heard is not None and s.end != ""]
    none = sum(s.heard is None for s in v)
    return len(v) - none - len(cut), len(cut), float(np.mean([s.heard for s in cut])) if cut else 0.0, none


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prefix")
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--opl", default="10")
    ap.add_argument("--only", type=lambda x: {int(k, 16) for k in x.split(",")})
    ap.add_argument("--noise", type=int, default=0)
    ap.add_argument("--phase", type=int, default=0)
    ap.add_argument("--gate", action="store_true")
    ap.add_argument("--cut", action="store_true")
    ap.add_argument("--tunes", action="store_true")
    z = ap.parse_args()
    rom, bad = Rom(z.prefix), 0
    cap = capture(rom, r7cmp.HERE.parents[2] / "build/mame/sfx")
    A, P, T = [], {o: [] for o in z.opl}, collections.Counter()
    build = Build(z.prefix)
    for run in z.runs:
        for o in z.opl:
            lg, port = heard(z.prefix, run, rom, int(o), z.gate, z.noise, z.phase, build)
            ks = sorted(lg.T)
            P[o] += port
            bad += "is full" in lg.notes                        # (what comes after the end of the small machine's record is not looked at)
            if o == z.opl[0]:
                m = arcade(run, cap, ks)
                A += m
                left = collections.Counter((s.tick, s.cmd) for s in port)
                for s in m:
                    d = next((d for d in (0, 1, -1, 2, -2) if left.get((s.tick + d, s.cmd))), None)
                    if d is not None:
                        left[s.tick + d, s.cmd] -= 1
                        T[s.cmd, "same" if not d else "near"] += 1
            if z.tunes:
                say = lambda w: " ".join(("fade" if c == 0xC2 else "stop" if c == 1 else f"${c:02X}") + f"@{k}" for k, c in w)
                if o == z.opl[0]:
                    print(f"  {run} the arcade: {say(passage(run, ks))}")
                print(f"  {run} {'with an OPL4' if o == '1' else 'without one'}: {say(passed(lg, port))}")
            print(f"{run}, {'with an OPL4' if o == '1' else 'without'}: ticks {ks[0]}-{ks[-1]}, {len(port)} requests" + (f"; ended: {lg.end}" if lg.end else "") + (f"; notes: {lg.notes[:200]}" if lg.notes else ""))
    print("cmd  arcade: sent whole  cut (mean s) in all | port: same tick, near | " + " | ".join(f"{'OPL4' if o == '1' else 'none'}: asked whole cut (mean s) none in all late bad" for o in z.opl) + " | what the port plays")
    for c in sorted({s.cmd for s in A} | {s.cmd for o in P for s in P[o]}):
        if z.only and c not in z.only or 0xC0 <= c < 0xE0:
            continue
        a, r = [s for s in A if s.cmd == c], rom.row(c)
        q = summary(a)
        what = ("a tune" if c in TUNES else f"the rest of ${REST[c]:02X}, {(r['n'] - 64) / msxsfx.RATE:.2f} s, priority {r['pri']}" if c in REST and r["n"] else
                f"{(r['n'] - 64) / msxsfx.RATE:.2f} s of {cap.get(c, (0, 0))[1]:.2f}, volume {r['vol']}, priority {r['pri']}" + (", a phrase of the OPL4's" if rom.phrase(c) else "") if r["n"]
                else "a stop" if r["use"] & 0x80 else "the coin's: none here" if c == COIN else "nothing, as the arcade" if c not in cap or not cap[c][1] else "AN EMPTY ROW")
        cells = []
        for o in z.opl:
            v = [s for s in P[o] if s.cmd == c]
            w = summary(v)
            late, wrong = max([s.late for s in v] or [0]), sum(s.bad for s in v)
            bad += bool(late > LATE.get(c, 25.0)) + bool(wrong)
            cells.append(f"{len(v):5d} {w[0]:5d} {w[1]:4d} ({w[2]:.2f}) {w[3]:4d} {total(v):6.1f} {late:5.1f} {wrong:3d}")
        bad += what == "AN EMPTY ROW" and bool(a)
        print(f"${c:02X} {len(a):11d} {q[0]:5d} {q[1]:4d} ({q[2]:.2f}) {total(a):6.1f} | {T[c, 'same']:14d} {T[c, 'near']:5d}  | " + " | ".join(cells) + f" | {what}")
        if z.cut:
            for name, v in [("the arcade", a)] + [("with an OPL4" if o == "1" else "without", [s for s in P[o] if s.cmd == c]) for o in z.opl]:
                n = collections.Counter(s.end for s in v if s.end != "" and s.heard is not None)
                print(f"       {name}: " + (", ".join(f"${k:02X} {n[k]}" for k in sorted(n, key=lambda k: -n[k])[:10]) or "nobody cuts it"))
    print(f"r7snd: {len(A)} commands of the arcade's, {bad} faults")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
