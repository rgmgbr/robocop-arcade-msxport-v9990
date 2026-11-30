#!/usr/bin/env python3
"""The arcade's YM2203 FM voices as OPL3 four-operator voices (S1d, docs/OPL4_STUDY.md section 4).

The YM2203 (its FM at 3 MHz / 72 = 41,667 Hz in MAME's dec0, as the YM3812: V, its notes' pitch in MAME's output) plays FM voices in tunes $31,
$32, $3C and $3D (and $36, which the port never asks for) and the effects $05-$2F. Here its register writes
(tools/opl4/mameopl.lua's capture) become writes to an OPL3's bank 1, its channels 0-2 as four-operator voices
(register 104h bits 3-5: channels 0+3, 1+4, 2+5), the OPN's channel c on voice c:
- operators: MUL to the OPL's nearest (11 -> 10, 13 -> 12, 14 -> 15), TL as is (0.75 dB steps both, at most 63),
  SL as is; DT1, SSG-EG and the key-scale levels have no OPL counterpart (DT1: a few cents; the others unused
  in the tunes); KS 2-3 -> KSR 1.
- the envelope's rates: the OPN counts its envelope every 3 of its samples, the OPL every sample, so a rate
  number runs 3 x fs_OPL / fs_OPN = 3.57 times faster on the OPL: 4 x log2(3.57) = 7.3 rate units less there
  (EG_SHIFT; checked against MAME's recordings by `fit`). AR, D1R as 2 x R, RR as 4 x RR + 2 (the OPN's rate
  units), then / 4 for the OPL's 4-bit fields. The OPN's D2R (a decay after SL while the key is held) is the
  OPL's percussive mode (EGT 0: after SL the envelope falls at RR): RR holds D2R's rate while the key is on and
  RR's at the key-off (two writes more a note); D2R 0 is the OPL's sustain (EGT 1).
- the algorithms: 0 and 4 are the OPL3's FM-FM and FM-AM exactly; the others are mapped to the connection and
  operator order that measured closest (MAPS, chosen by `fit` against MAME's recordings by pitch and timbre).
- the pitch: the F-number and block as the YM3812's at 3 MHz (the arcade's other chip): the OPN's F-number at
  block b is the YM3812's at block b - 1 (both at 41,667 Hz; the OPN's 11-bit F-number counts half steps of
  the OPL's), so S1ab's F-number tables (x 0.84148 for the OPL4, x 0.83810 for an OPL3) scale them too.

Usage:
  opnvoice.py fit CAP WAV_OPN WAV_OPL OUT_DIR   renders each tune's candidates through MAME's vgmplay (YMF262)
                                                 and compares them with MAME's YM2203 alone (WAV_OPN, the capture
                                                 CAP's times) and its YM3812 alone (WAV_OPL): pitch, timbre, level
  opnvoice.py fx CAP WAV OUT_DIR                 the effects $05-$2F the same way (their writes on the MSX's
                                                 60 Hz grid), against MAME's effects in WAV (the closeness of
                                                 OPL3 voices, against the samples')
"""
import math
import os
import struct
import subprocess
import sys
from pathlib import Path

OPN_FS = 3_000_000 / 72
ARC_FS = 3_000_000 / 72
DEV_FS = {"opl4": 33_868_800 / 684, "opl3": 14_318_180 / 288}
EG_SHIFT = 4 * math.log2(3 * DEV_FS["opl4"] / OPN_FS)
MULT = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 10, 12, 12, 15, 15]
O1 = [0, 1, 2, 8, 9, 10, 16, 17, 18]
SLOT = (0, 8, 4, 12)                     # the OPN's S1-S4 register offsets
OPN_TUNES = [0x31, 0x32, 0x3C, 0x3D]
# (connection: the first channel's CNT, the second's), each OPL operator 1-4: (OPN slot 0-3 or None, TL change)
MAPS = {
    0: [((0, 0), [(0, 0), (1, 0), (2, 0), (3, 0)])],
    1: [((0, 0), [(0, 0), (1, 0), (2, 0), (3, 0)]), ((0, 0), [(1, 0), (0, 0), (2, 0), (3, 0)])],
    2: [((0, 0), [(0, 0), (1, 0), (2, 0), (3, 0)]),
        ((0, 1), [(0, -8), (3, 8), (2, -8), (3, 8)]),
        ((0, 1), [(0, 0), (3, 0), (None, 0), (None, 0)]),
        ((0, 0), [(None, 0), (1, 0), (2, 0), (3, 0)])],
    3: [((0, 0), [(0, 0), (1, 0), (2, 0), (3, 0)]), ((0, 0), [(None, 0), (0, 0), (1, 0), (3, 0)])],
    4: [((0, 1), [(0, 0), (1, 0), (2, 0), (3, 0)])],
    5: [((0, 1), [(0, 0), ("sum", 0), (None, 0), (None, 0)]),
        ((0, 1), [(0, 0), (1, 0), (0, 0), (3, 0)]),
        ((1, 1), [(2, 0), (0, 0), (1, 0), (3, 0)])],
    6: [((1, 1), [(2, 0), (0, 0), (1, 0), (3, 0)])],
    7: [((1, 1), [(0, 0), (None, 0), (2, 0), (3, 0)]), ((1, 1), [(0, 0), (1, 0), (2, 0), (3, 0)])],
}
CHOICE = {2: 0, 5: 0}                    # (an index into MAPS per algorithm; others 0)
# `fit`'s choices (build/archive/s1d/s1d.md): per tune, the mapping of each algorithm, and the carriers' TL change
# that gives MAME's balance of the YM2203 against the YM3812 on the OPL's scale (S1ab's YM3812 renders +8.33 dB).
TUNE_CHOICE = {0x31: {}, 0x32: {2: 0}, 0x3C: {}, 0x3D: {2: 1, 5: 2}}
TUNE_BAL = {0x31: -8, 0x32: -4, 0x3C: -8, 0x3D: -10}


def rate(r, shift):
    """An OPN rate in its own units (0-63) to the OPL's 4-bit field."""
    if r <= 0:
        return 0
    if r >= 62:
        return 15
    return max(1, min(15, round((r - shift) / 4)))


class Conv:
    """The OPN's FM registers in, the OPL3's bank-1 writes out (as tokens: ("r", reg, val), ("tl", reg, val)
    for a carrier's TL, ("f", voice, key | block, F-number as the YM3812's))."""

    def __init__(self, choice=None, shift=EG_SHIFT, bal=0):
        self.bal = bal
        self.r = {}
        self.choice = dict(CHOICE)
        self.choice.update(choice or {})
        self.shift = shift
        self.key = [False] * 3
        self.hi = [0] * 3
        self.out = {}                    # the OPL registers as written
        self.f = [None] * 3

    def mapping(self, c):
        alg = self.r.get(0xB0 + c, 0) & 7
        return MAPS[alg][self.choice.get(alg, 0) if self.choice.get(alg, 0) < len(MAPS[alg]) else 0]

    def ops(self, c):
        """The four OPL operators' registers (20h, 40h, 60h, 80h key on, 80h key off), carrier flags."""
        (c1, c2), order = self.mapping(c)
        carriers = {(0, 0): (3,), (1, 0): (0, 3), (0, 1): (1, 3), (1, 1): (0, 2, 3)}[(c1, c2)]
        res = []
        for k, (s, dtl) in enumerate(order):
            if s is None:
                res.append((0, 63, 0xF0, 0x0F, 0x0F, k in carriers))
                continue
            if s == "sum":                # the carriers S2-S4 in phase: one at their summed level
                amp = sum(10 ** (-(self.r.get(0x40 + c + SLOT[j], 0x7F) & 0x7F) * 0.75 / 20) for j in (1, 2, 3))
                dtl = round(-20 * math.log10(amp) / 0.75) - (self.r.get(0x40 + c + SLOT[1], 0x7F) & 0x7F)
                s = 1
            g = lambda base: self.r.get(base + c + SLOT[s], 0)
            mul, tl, ks, ar = g(0x30) & 15, g(0x40) & 0x7F, g(0x50) >> 6, g(0x50) & 31
            d1r, d2r, sl, rr = g(0x60) & 31, g(0x70) & 31, g(0x80) >> 4, g(0x80) & 15
            egt = 0 if d2r else 1
            r20 = egt << 5 | (1 if ks >= 2 else 0) << 4 | MULT[mul]
            r40 = max(0, min(63, tl + dtl + (self.bal if k in carriers else 0)))
            r60 = rate(2 * ar, self.shift) << 4 | rate(2 * d1r, self.shift)
            rr_off = rate(4 * rr + 2, self.shift)
            rr_on = rate(2 * d2r, self.shift) if d2r else rr_off
            res.append((r20, r40, r60, sl << 4 | rr_on, sl << 4 | rr_off, k in carriers))
        return res

    def fnum(self, c):
        hi, lo = self.r.get(0xA4 + c, 0), self.r.get(0xA0 + c, 0)
        f, b = (hi & 7) << 8 | lo, hi >> 3 & 7
        v = f * 2 ** b / 2                # the YM3812's F-number at block 0 for this pitch
        b2 = 0
        while v / 2 ** b2 > 1023:
            b2 += 1
        return b2, min(1023, round(v / 2 ** b2))

    def put(self, toks, kind, reg, val):
        if self.out.get(reg) != val:
            self.out[reg] = val
            toks.append((kind, reg, val))

    def voice(self, c, toks):
        """Every register of voice c written again (those that changed)."""
        (c1, c2), _ = self.mapping(c)
        fb = self.r.get(0xB0 + c, 0) >> 3 & 7
        for k, (r20, r40, r60, r80on, r80off, car) in enumerate(self.ops(c)):
            o = (O1[c] + 3 * (k & 1)) if k < 2 else (O1[c + 3] + 3 * (k & 1))
            self.put(toks, "r", 0x20 + o, r20)
            self.put(toks, "tl" if car else "r", 0x40 + o, r40)
            self.put(toks, "r", 0x60 + o, r60)
            self.put(toks, "r", 0x80 + o, r80on if self.key[c] else r80off)
            self.put(toks, "r", 0xE0 + o, 0)
        self.put(toks, "r", 0xC0 + c, 0x30 | fb << 1 | c1)
        self.put(toks, "r", 0xC0 + c + 3, 0x30 | c2)

    def freq(self, c, toks):
        b2, fy = self.fnum(c)
        new = ((8 if self.key[c] else 0) | b2, fy)
        if self.f[c] != new:
            self.f[c] = new
            toks.append(("f", c, new[0], fy))

    def write(self, reg, val):
        toks = []
        if reg == 0x28:
            c = val & 3
            if c > 2:
                return toks
            on = bool(val & 0xF0)
            if on != self.key[c]:
                self.key[c] = on
                if on:
                    self.voice(c, toks)
                self.freq(c, toks)
                if not on:
                    self.voice(c, toks)
            return toks
        self.r[reg] = val
        if 0x30 <= reg <= 0x9E or 0xB0 <= reg <= 0xB2:
            c = reg & 3
            if c <= 2:
                self.voice(c, toks)
        elif 0xA0 <= reg <= 0xA2:
            self.freq(reg - 0xA0, toks)
        return toks

    def state(self):
        """Every bank-1 register as written so far, and each voice's frequency (a loop's start)."""
        toks = [("tl" if r & 0xE0 == 0x40 and self.is_car(r) else "r", r, v) for r, v in sorted(self.out.items())]
        toks += [("f", c, self.f[c][0], self.f[c][1]) for c in range(3) if self.f[c]]
        return toks

    def is_car(self, reg):
        for c in range(3):
            for k, op in enumerate(self.ops(c)):
                o = (O1[c] + 3 * (k & 1)) if k < 2 else (O1[c + 3] + 3 * (k & 1))
                if reg == 0x40 + o:
                    return op[5]
        return False


def tune_ticks(seg, first, n, cmd, loop_at=None):
    """A tune's YM2203 writes (opl4music's segment events: e[2] the tick, e[4] the chip, e[5], e[6]) as bank-1
    tokens a tick (writes before the first tick in tick 0), and the whole state at tick loop_at."""
    cv = Conv(TUNE_CHOICE.get(cmd), EG_SHIFT, TUNE_BAL.get(cmd, 0))
    out, state = [[] for _ in range(n)], None
    for e in seg:
        if e[4] != "opn":
            continue
        k = max(0, e[2] - first)
        if loop_at is not None and state is None and k >= loop_at:
            state = cv.state()
        if k < n:
            out[k] += cv.write(e[5], e[6])
    if loop_at is not None and state is None:
        state = cv.state()
    return out, state


def parse(cap):
    """The capture's writes: (time, irq, tick, chip, register, value) and the commands (time, command)."""
    ev, cmds, a = [], [], {"opl": 0, "opn": 0}
    for line in open(cap):
        if line[0] == "#":
            continue
        p = line.split()
        t, chip, off, d = float(p[0]), p[4], int(p[5]), int(p[6], 16)
        if chip == "cmd":
            cmds.append((t, d))
            continue
        if chip not in a:
            continue
        if off == 0:
            a[chip] = d
            continue
        ev.append((t, int(p[1]), int(p[2]), chip, a[chip], d))
    return ev, cmds


def seg(ev, cmds, cmd):
    """The writes from the command's time to the next command's."""
    for i, (t, c) in enumerate(cmds):
        if c == cmd:
            t1 = cmds[i + 1][0] if i + 1 < len(cmds) else 1e9
            return t, [e for e in ev if t <= e[0] < t1]
    raise SystemExit(f"${cmd:02X} not in the capture")


def opl_tokens_to_regs(toks, dev="opl3"):
    """Tokens to (port, register, value) of a YMF262 (the F-numbers scaled for dev)."""
    out, k = [], ARC_FS / DEV_FS[dev]
    for t in toks:
        if t[0] == "f":
            _, c, kb, fy = t
            f = min(1023, round(fy * k))
            out += [(1, 0xA0 + c, f & 0xFF), (1, 0xB0 + c, (kb & 8) << 2 | (kb & 7) << 2 | f >> 8)]
        else:
            out.append((1, t[1], t[2]))
    return out


def vgm(path, timed, secs, opn=False):
    """A VGM file: timed = [(seconds, port, register, value)], a YMF262 (or the YM2203 when opn)."""
    data, now = bytearray(), 0
    if not opn:
        for p, r, v in ((1, 0x05, 0x01), (1, 0x04, 0x38)):
            data += bytes((0x5F, r, v))
    for t, p, r, v in sorted(timed, key=lambda x: x[0]):
        s = int(round(t * 44100))
        while s > now:
            n = min(65535, s - now)
            data += bytes((0x61, n & 0xFF, n >> 8))
            now += n
        data += bytes((0x55, r, v)) if opn else bytes((0x5E + p, r, v))
    end = int(secs * 44100)
    while end > now:
        n = min(65535, end - now)
        data += bytes((0x61, n & 0xFF, n >> 8))
        now += n
    data += b"\x66"
    hdr = bytearray(0x100)
    hdr[0:4] = b"Vgm "
    struct.pack_into("<I", hdr, 0x08, 0x151)
    struct.pack_into("<I", hdr, 0x18, now)
    struct.pack_into("<I", hdr, 0x34, 0x100 - 0x34)
    if opn:
        struct.pack_into("<I", hdr, 0x44, 1_500_000)
    else:
        struct.pack_into("<I", hdr, 0x5C, 14_318_180)
    struct.pack_into("<I", hdr, 0x04, 0x100 + len(data) - 4)
    Path(path).write_bytes(bytes(hdr) + bytes(data))


def render(vgm_path, wav_path, secs):
    env = dict(os.environ, SDL_VIDEO_DRIVER="dummy", SDL_AUDIO_DRIVER="dummy")
    cmd = ["mame", "vgmplay", "-quik", str(Path(vgm_path).resolve()), "-noreadconfig", "-video", "none",
           "-sound", "none", "-keyboardprovider", "none", "-mouseprovider", "none", "-joystickprovider", "none",
           "-uifontprovider", "none", "-skip_gameinfo", "-nothrottle", "-samplerate", "44100",
           "-wavwrite", str(Path(wav_path).resolve()), "-seconds_to_run", str(int(secs) + 2)]
    subprocess.run(cmd, env=env, cwd=Path(wav_path).parent, capture_output=True, timeout=300)


def read_wav(path):
    import numpy as np
    raw = Path(path).read_bytes()
    ch = struct.unpack_from("<H", raw, 22)[0]
    i = 12
    while raw[i:i + 4] != b"data":
        i += 8 + struct.unpack_from("<I", raw, i + 4)[0]
    rate = struct.unpack_from("<I", raw, 24)[0]
    x = np.frombuffer(raw[i + 8:i + 8 + struct.unpack_from("<I", raw, i + 4)[0]], dtype="<i2").astype(float)
    x = x[:len(x) // ch * ch].reshape(-1, ch).mean(axis=1)
    if rate != 44100:
        x = np.interp(np.arange(0, len(x) / rate, 1 / 44100) * rate, np.arange(len(x)), x)
    return x


def metrics(ref, x, fs=44100):
    """x against ref (both from their sound's start): aligned by the 10 ms envelopes; the level (RMS, dB), the
    1/3-octave bands (dB RMS apart, the median out), the dominant pitch (93 ms frames, within 30 cents)."""
    import numpy as np
    def env(s):
        n = len(s) // 441
        return np.sqrt((s[:n * 441].reshape(n, 441) ** 2).mean(axis=1) + 1e-9)
    ea, eb = env(ref), env(x)
    best, lag = -2, 0
    for L in range(-60, 61):
        a = ea[max(0, L):]
        b = eb[max(0, -L):]
        n = min(len(a), len(b))
        if n < 20:
            continue
        c = np.corrcoef(a[:n], b[:n])[0, 1]
        if c > best:
            best, lag = c, L
    a, b = (ref[lag * 441:], x) if lag >= 0 else (ref, x[-lag * 441:])
    n = min(len(a), len(b))
    a, b = a[:n], b[:n]
    lev = 10 * math.log10(max(1e-9, (b ** 2).mean()) / max(1e-9, (a ** 2).mean()))
    N = 4096
    win = np.hanning(N)
    fr = np.fft.rfftfreq(N, 1 / fs)
    bands = [(lo, lo * 2 ** (1 / 3)) for lo in [50 * 2 ** (k / 3) for k in range(25)]]
    sa, sb, pin, ptot = np.zeros(len(bands)), np.zeros(len(bands)), 0, 0
    top = max(np.abs(a).max(), 1)
    for i in range(0, n - N, N):
        A = np.abs(np.fft.rfft(a[i:i + N] * win)) ** 2
        B = np.abs(np.fft.rfft(b[i:i + N] * win)) ** 2
        for j, (lo, hi) in enumerate(bands):
            m = (fr >= lo) & (fr < hi)
            sa[j] += A[m].sum()
            sb[j] += B[m].sum()
        if np.abs(a[i:i + N]).max() > top / 100:
            m = (fr > 60) & (fr < 4000)
            fa = fr[m][A[m].argmax()]       # MAME's strongest partial among the render's 5 strongest
            pk = fr[m][np.argsort(B[m])[-5:]]
            ptot += 1
            pin += min(abs(1200 * math.log2(g / fa)) for g in pk) <= 30
    ok = (sa > sa.max() * 1e-4)
    d = np.clip(10 * np.log10((sb[ok] + 1e-9) / (sa[ok] + 1e-9)), -20, 20)
    d -= np.median(d)
    lo = np.array([b[1] <= 3925 for b in bands])[ok]
    dl = d[lo] - np.median(d[lo])
    return {"corr": best, "lag_ms": lag * 10, "level_db": lev, "bands_rms": float(np.sqrt((d ** 2).mean())),
            "bands_lo": float(np.sqrt((dl ** 2).mean())),
            "pitch_pct": 100 * pin / max(1, ptot), "frames": ptot}


def conv_writes(writes, t0, choice=None, shift=EG_SHIFT, grid=None):
    """OPN writes [(t, reg, val)] to timed YMF262 writes and the tokens per write."""
    cv, timed = Conv(choice, shift), []
    for t, r, v in writes:
        tt = t - t0
        if grid:
            tt = math.ceil(tt * grid) / grid
        for p, rr, vv in opl_tokens_to_regs(cv.write(r, v), "opl4"):
            timed.append((tt, p, rr, vv))
    return timed


def plan(cap, fx_cap, out_dir):
    """The candidates' renders as an openMSX script: each candidate's bank-1 writes through the MoonSound's FM
    register debuggable at their times (the tunes' as MAME's, the effects' on the 60 Hz grid), 1.5 s apart,
    recorded in one WAV (s1d.tcl's s1d_render); the manifest: what starts when."""
    import itertools
    import json
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    jobs, at = [], 0.5
    ev, cmds = parse(cap)
    for cmd in OPN_TUNES:
        t0, s = seg(ev, cmds, cmd)
        w = [(e[0], e[4], e[5]) for e in s if e[3] == "opn"]
        secs = min(20.0, w[-1][0] - t0 + 1.0)
        w = [x for x in w if x[0] - t0 < secs]
        algs = sorted({v & 7 for _, r, v in w if 0xB0 <= r <= 0xB2})
        cands = [(dict(zip(algs, idx)), EG_SHIFT) for idx in itertools.product(*[range(len(MAPS[a])) for a in algs])]
        cands += [({a: 0 for a in algs}, sh) for sh in (EG_SHIFT - 2, EG_SHIFT + 2)]
        for ch, sh in cands:
            jobs.append({"kind": "tune", "cmd": cmd, "t0": t0, "secs": secs, "at": at, "maps": ch, "shift": sh,
                         "writes": conv_writes(w, t0, ch, sh)})
            at += secs + 1.5
    ev, cmds = parse(fx_cap)
    for cmd in range(0x05, 0x30):
        t0, s = seg(ev, cmds, cmd)
        w = [(e[0], e[4], e[5]) for e in s if e[3] == "opn"]
        if len(w) < 4 or any(r < 0x10 for _, r, _v in w):
            continue                    # (a key-off alone, or the SSG's: not an FM effect alone)
        secs = 2.0
        jobs.append({"kind": "fx", "cmd": cmd, "t0": t0, "secs": secs, "at": at, "maps": {}, "shift": EG_SHIFT,
                     "writes": conv_writes([x for x in w if x[0] - t0 < secs], t0, None, EG_SHIFT, grid=60)})
        at += secs + 1.0
    lines = ["# generated by tools/opl4/opnvoice.py plan (never committed)", "proc s1d_render {wav done} {",
             '    set ::mute false', '    set r "Sunrise MoonSound FM regs"', "    debug write $r 0x105 3", "    debug write $r 0x104 0x38",
             "    record start -audioonly $wav"]
    byt = {}
    for j in jobs:
        for t, p, r, v in j["writes"]:
            byt.setdefault(round(j["at"] + t, 4), []).append(f"debug write $r {0x100 * p + r} {v}")
        for c in range(3):
            byt.setdefault(round(j["at"] + j["secs"] + 0.05, 4), []).append(f"debug write $r {0x1B0 + c} 0")
    for t in sorted(byt):
        lines.append(f"    after time {t} {{set r \"Sunrise MoonSound FM regs\"; " + "; ".join(byt[t]) + "}")
    lines.append(f"    after time {at + 0.5} [list s1d_stop $done]")
    lines += ["}", "proc s1d_stop {done} {", "    record stop", "    set f [open $done w]", "    close $f", "}"]
    (out / "render.tcl").write_text("\n".join(lines) + "\n")
    for j in jobs:
        del j["writes"]
    (out / "manifest.json").write_text(json.dumps(jobs, indent=1))
    print(f"{len(jobs)} renders, {at:.1f} s emulated: {out / 'render.tcl'}")


def fx_rows(conv):
    """sfx_tab.inc's rows of every command with a PCM: (blob, bank, address, samples without the padding)."""
    out = {}
    for line in open(conv / "sfx_tab.inc"):
        if "db " not in line or ";" not in line:
            continue
        v, c = line.split("db ", 1)[1].split(";", 1)
        c = c.strip()
        if not c.startswith("$") or int(c[1:3], 16) in out:
            continue
        f = [x.strip() for x in v.split(",")]
        m7 = "SM7" in f[0]
        bank = int(f[0].split("+")[-1]) if m7 else int(f[0])
        addr = int(f[1]) + 256 * int(f[2].rstrip("h"), 16 if f[2].endswith("h") else 10)
        n = int(f[3]) + 256 * int(f[4])
        if n:
            out[int(c[1:3], 16)] = ("sfx_m7.bin" if m7 else "sfx.bin", bank, addr, n - 64)
    return out


def score(manifest, wav, wav_opn, wav_opl, wav_fx, conv, out_dir):
    """The renders against MAME: each tune's candidates (the best by timbre, pitch and envelope), the effects as
    OPL3 voices and as release 1.0.0's PCM (the samples the wavetable would play)."""
    import json
    import numpy as np
    jobs = json.loads(Path(manifest).read_text())
    rec = read_wav(wav)
    xo, xl, xf = read_wav(wav_opn), read_wav(wav_opl), read_wav(wav_fx)
    rep, best = [f"EG_SHIFT {EG_SHIFT:.2f} rate units (the OPL4's clock)"], {}
    sys.path.insert(0, str(Path(__file__).parent))
    import okiwave
    rows = fx_rows(Path(conv))
    for k, j in enumerate(jobs):
        cut = rec[int(j["at"] * 44100):int((j["at"] + j["secs"]) * 44100)]
        src = xo if j["kind"] == "tune" else xf
        ref = src[int(j["t0"] * 44100):int((j["t0"] + j["secs"]) * 44100)]
        m = metrics(ref, cut)
        j["m"] = m
        line = (f"${j['cmd']:02X} {j['kind']} maps {j['maps']} shift {j['shift']:.1f}: " + ", ".join(
            f"{a} {b:.2f}" if isinstance(b, float) else f"{a} {b}" for a, b in m.items()))
        if j["kind"] == "fx" and j["cmd"] in rows:
            pc = np.repeat(okiwave.pcm(Path(conv), rows[j["cmd"]]).astype(float), 1)
            x = np.interp(np.arange(0, len(pc) / 7849.9, 1 / 44100) * 7849.9, np.arange(len(pc)), pc)
            mp = metrics(ref, x)
            j["pcm"] = mp
            line += (f" | PCM: bands_rms {mp['bands_rms']:.2f}, bands_lo {mp['bands_lo']:.2f}, pitch_pct "
                     f"{mp['pitch_pct']:.2f}, corr {mp['corr']:.2f}")
        rep.append(line)
        if j["kind"] == "tune":
            sc = m["bands_rms"] - m["pitch_pct"] / 20 - 3 * m["corr"]
            if j["cmd"] not in best or sc < best[j["cmd"]][0]:
                best[j["cmd"]] = (sc, k)
    for cmd, (sc, k) in sorted(best.items()):
        j = jobs[k]
        ref = xo[int(j["t0"] * 44100):int((j["t0"] + j["secs"]) * 44100)]
        refl = xl[int(j["t0"] * 44100):int((j["t0"] + j["secs"]) * 44100)]
        bal = 10 * math.log10((ref ** 2).mean() / max(1e-9, (refl ** 2).mean()))
        rep.append(f"${cmd:02X} best: maps {j['maps']} shift {j['shift']:.1f}, level {j['m']['level_db']:+.2f} dB "
                   f"against MAME's YM2203 alone; MAME: the YM2203 {bal:+.2f} dB against the YM3812")
    fx = [j for j in jobs if j["kind"] == "fx" and "pcm" in j]
    if fx:
        f = lambda key, src: sum(j[src][key] for j in fx) / len(fx)
        rep.append(f"effects ({len(fx)} FM alone with a PCM), means: OPL3 voices bands {f('bands_rms', 'm'):.2f} dB "
                   f"(under 3.9 kHz {f('bands_lo', 'm'):.2f}), pitch {f('pitch_pct', 'm'):.1f} %, envelope corr "
                   f"{f('corr', 'm'):.2f}; release 1.0.0's PCM bands {f('bands_rms', 'pcm'):.2f} dB (under 3.9 kHz "
                   f"{f('bands_lo', 'pcm'):.2f}), pitch {f('pitch_pct', 'pcm'):.1f} %, corr {f('corr', 'pcm'):.2f}")
    Path(out_dir, "fit.txt").write_text("\n".join(rep) + "\n")
    print("\n".join(rep))


def fit(cap, wav_opn, wav_opl, out_dir):
    import itertools
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    ev, cmds = parse(cap)
    xo, xl = read_wav(wav_opn), read_wav(wav_opl)
    rep = [f"EG_SHIFT {EG_SHIFT:.2f} rate units (the OPL4's clock)"]
    best = {}
    for cmd in OPN_TUNES:
        t0, s = seg(ev, cmds, cmd)
        w = [(e[0], e[4], e[5]) for e in s if e[3] == "opn"]
        secs = w[-1][0] - t0 + 1.5
        algs = sorted({v & 7 for _, r, v in w if 0xB0 <= r <= 0xB2})
        cands = [dict(zip(algs, idx)) for idx in itertools.product(*[range(len(MAPS[a])) for a in algs])]
        cands = [(c, EG_SHIFT) for c in cands] + [({a: 0 for a in algs}, sh) for sh in (EG_SHIFT - 4, EG_SHIFT + 4)]
        ref = xo[int(t0 * 44100):int((t0 + secs) * 44100)]
        refl = xl[int(t0 * 44100):int((t0 + secs) * 44100)]
        res = []
        for n, (ch, sh) in enumerate(cands):
            v, wv = out / f"t{cmd:02x}_{n}.vgm", out / f"t{cmd:02x}_{n}.wav"
            vgm(v, conv_writes(w, t0, ch, sh), secs)
            render(v, wv, secs)
            m = metrics(ref, read_wav(wv)[:len(ref) + 4410])
            res.append((m["bands_rms"] - m["pitch_pct"] / 20 - 3 * m["corr"], n, ch, sh, m))
            rep.append(f"${cmd:02X} cand {n} maps {ch} shift {sh:.1f}: " + ", ".join(
                f"{k} {v:.2f}" if isinstance(v, float) else f"{k} {v}" for k, v in m.items()))
        res.sort(key=lambda r: r[0])
        best[cmd] = res[0]
        lvl_ref = 10 * math.log10((ref ** 2).mean() / max(1e-9, (refl ** 2).mean()))
        rep.append(f"${cmd:02X} best: cand {res[0][1]} maps {res[0][2]} shift {res[0][3]:.1f}; MAME: the YM2203 "
                   f"{lvl_ref:+.2f} dB against the YM3812 (RMS over the tune)")
    (out / "fit.txt").write_text("\n".join(rep) + "\n")
    print("\n".join(rep))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "plan":
        plan(*a[1:4])
    elif a and a[0] == "score":
        score(*a[1:8])
    else:
        sys.exit(__doc__)
