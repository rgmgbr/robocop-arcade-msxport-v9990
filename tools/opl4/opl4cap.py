#!/usr/bin/env python3
"""The OPL4 study (docs/OPL4_STUDY.md): MAME's capture of the arcade's sound chips at work
(tools/opl4/mameopl.lua, `make opl4cap`) measured, and the probe's data made from it.

  opl4cap.py stats <opl.txt> <oki rom> <out.txt>
      per command: the chips written, the writes a second, how they are timed (in a sequencer
      tick's IRQ or in another), the YM3812's registers used, the tunes' loops and their streams'
      sizes (raw, deflate, lzma); the OKI's phrases and their sizes as wavetable PCM.
  opl4cap.py probe <opl.txt> <oki rom> <cmd hex> <seconds> <phrase> <out dir>
      the probe's FM streams (msx/opl4/probe.asm): the command's YM3812 writes for its first
      seconds, made for the OPL4's FM (33.8688 MHz / 684) and for an OPL3 (14.31818 MHz / 288),
      each timed as in the arcade ("x") and on a 60 Hz grid ("v"); and one OKI phrase as 16-bit PCM.
  opl4cap.py cmp <mame.wav> <start s> <msx.wav> <seconds> [label [msx from s]]
      a recording against MAME's output: the offset, the level, the octave bands, the dominant
      pitch frame by frame.

The probe's stream: entries of a word (the wait since the last entry, in turbo R E6h timer
counts: 3579545 / 14 Hz), a byte n (the writes; FFh ends) and n register-value pairs (bank 0).
"""
from __future__ import annotations

import lzma
import math
import struct
import sys
import wave
import zipfile
import zlib
from pathlib import Path

ARC_FS = 3_000_000 / 72                  # the arcade's YM3812 at 3 MHz: its sample rate
DEV_FS = {"opl4": 33_868_800 / 684, "opl3": 14_318_180 / 288}
E6_HZ = 3_579_545 / 14                   # the turbo R's system timer (ports E6h/E7h)
VBL_S = 262 * 228 / 3_579_545            # an MSX frame at 60 Hz
OKI_HZ = 1_000_000 / 132                 # MAME (-listxml robocop): the okim6295 at 1 MHz, pin 7 high
TUNES = [0x31, 0x32, 0x33, 0x34, 0x35, 0x36, 0x37, 0x38, 0x39, 0x3A, 0x3B, 0x3C, 0x3D]
KNOWN_LOOP = {0x33: 2496, 0x38: 624, 0x31: 768, 0x35: 3432, 0x39: 2496}


def parse(path):
    ev, cmds, addr = [], [], {"opl": 0, "opn": 0}
    with open(path) as f:
        for ln in f:
            if ln[0] == "#":
                continue
            p = ln.split()
            t, irq, tick, c, chip = float(p[0]), int(p[1]), int(p[2]), int(p[3]), p[4]
            off, d = int(p[5], 16), int(p[6], 16)
            if chip == "cmd":
                cmds.append((t, irq, tick, d))
            elif chip == "oki":
                ev.append((t, irq, tick, c, "oki", 0, d))
            elif off == 0:
                addr[chip] = d
            else:
                ev.append((t, irq, tick, c, chip, addr[chip], d))
    return ev, cmds


def segments(ev, cmds):
    out, j = [], 0
    for i, (t, irq, tick, cmd) in enumerate(cmds):
        t_end = cmds[i + 1][0] if i + 1 < len(cmds) else 1e9
        while j < len(ev) and ev[j][0] < t:
            j += 1
        k = j
        while k < len(ev) and ev[k][0] < t_end:
            k += 1
        if cmd != 0x01:
            out.append((cmd, t, tick, irq, ev[j:k], j))
    return out


def oki_rom(path):
    z = zipfile.ZipFile(path) if str(path).endswith(".zip") else None
    d = z.read("ep02") if z else Path(path).read_bytes()
    tab = []
    for i in range(128):
        e = d[i * 8:i * 8 + 8]
        s, t = int.from_bytes(e[0:3], "big"), int.from_bytes(e[3:6], "big")
        if 0 < s < t < len(d):
            tab.append((i, s, t))
    return d, tab


STEPS = [int(16.0 * 1.1 ** i) for i in range(49)]


def oki_decode(rom, s, t):
    """The MSM6295's ADPCM (MAME's msm6295/okiadpcm): 12-bit samples, the high nibble first."""
    sig, step, out = -2, 0, []
    for b in rom[s:t + 1]:
        for nib in (b >> 4, b & 15):
            ss = STEPS[step]
            diff = ss >> 3
            if nib & 1: diff += ss >> 2
            if nib & 2: diff += ss >> 1
            if nib & 4: diff += ss
            sig = sig - diff if nib & 8 else sig + diff
            sig = max(-2048, min(2047, sig))
            step = max(0, min(48, step + [-1, -1, -1, -1, 2, 4, 6, 8][nib & 7]))
            out.append(sig)
    return out


def group(reg):
    for lo, hi, name in ((0x01, 0x01, "01"), (0x08, 0x08, "08"), (0x20, 0x35, "20 mult"), (0x40, 0x55, "40 tl"),
                         (0x60, 0x75, "60 ar/dr"), (0x80, 0x95, "80 sl/rr"), (0xA0, 0xA8, "A0 fnum"),
                         (0xB0, 0xB8, "B0 key"), (0xBD, 0xBD, "BD"), (0xC0, 0xC8, "C0 fb"), (0xE0, 0xF5, "E0 ws")):
        if lo <= reg <= hi:
            return name
    return f"{reg:02X}"


def stats(cap, rom_path, out_path):
    ev, cmds = parse(cap)
    rom, tab = oki_rom(rom_path)
    lines = []
    w = lines.append
    w(f"capture {cap}: {len(ev)} writes, {len(cmds)} commands")
    tot = {"tune": [0, 0], "eff": [0, 0]}
    okimap = {}
    for cmd, t0, tick0, irq0, seg, _ in segments(ev, cmds):
        chips = {}
        for e in seg:
            chips[e[4]] = chips.get(e[4], 0) + 1
        fm = [e for e in seg if e[4] in ("opl", "opn") and e[0] > t0 + 0.004]
        if not seg:
            w(f"cmd {cmd:02X}: no writes")
            continue
        dur = max(seg[-1][0] - seg[0][0], 1e-3)
        ntick = sum(1 for e in fm if e[3] == 1)
        kind = "tune" if cmd in TUNES else "eff"
        tot[kind][0] += ntick
        tot[kind][1] += len(fm)
        off = {}
        for e in fm:
            if e[3] == 0:
                g = f"{e[4]}:{group(e[5]) if e[4] == 'opl' else format(e[5], '02X')}"
                off[g] = off.get(g, 0) + 1
        irqs = {e[1] for e in fm}
        tirqs = {e[1] for e in fm if e[3] == 1}
        per_irq = {}
        for e in fm:
            per_irq[e[1]] = per_irq.get(e[1], 0) + 1
        sec = {}
        for e in seg:
            sec[int(e[0] - t0)] = sec.get(int(e[0] - t0), 0) + 1
        w(f"cmd {cmd:02X} ({kind}): " + ", ".join(f"{k} {v}" for k, v in sorted(chips.items()))
          + f"; active {dur:.2f} s, {len(seg) / dur:.0f} writes/s (busiest second {max(sec.values())}),"
          f" FM writes in tick IRQs {ntick}/{len(fm)}"
          f" ({100 * ntick / max(1, len(fm)):.1f} %), IRQs with writes {len(irqs)} (ticks {len(tirqs)}),"
          f" most writes in one IRQ {max(per_irq.values()) if per_irq else 0}")
        if off:
            w("   outside tick IRQs: " + ", ".join(f"{k} {v}" for k, v in sorted(off.items(), key=lambda x: -x[1])[:8]))
        opl = [e for e in seg if e[4] == "opl"]
        if opl:
            g = {}
            for e in opl:
                g[group(e[5])] = g.get(group(e[5]), 0) + 1
            ws = sorted({e[6] for e in opl if 0xE0 <= e[5] <= 0xF5})
            amv = sum(1 for e in opl if 0x20 <= e[5] <= 0x35 and e[6] & 0xC0)
            bd = sorted({e[6] for e in opl if e[5] == 0xBD})
            w("   opl regs: " + ", ".join(f"{k} {v}" for k, v in sorted(g.items()))
              + f"; WS values {ws}; AM/VIB set in {amv} writes; BD {[hex(b) for b in bd]}")
        opn = [e for e in seg if e[4] == "opn"]
        if opn:
            fmch = sorted({e[6] & 3 for e in opn if e[5] == 0x28 and e[6] & 0xF0})
            ssg = sum(1 for e in opn if e[5] < 0x10)
            w(f"   opn: FM key-ons on channels {fmch}, {sum(1 for e in opn if e[5] == 0x28 and e[6] & 0xF0)} key-ons;"
              f" SSG writes {ssg}; FM writes {len(opn) - ssg}")
        oki = [e[6] for e in seg if e[4] == "oki"]
        if oki:
            ph, i = [], 0
            while i < len(oki):
                if oki[i] & 0x80 and i + 1 < len(oki):
                    ph.append((oki[i] & 0x7F, oki[i + 1] >> 4, oki[i + 1] & 15))
                    i += 2
                else:
                    i += 1
            okimap[cmd] = ph
            w(f"   oki: phrase, voice bits, attenuation {ph}")
        if kind == "tune" and fm:
            byt = {}
            for e in fm:
                byt.setdefault(e[2] - tick0, []).append((e[4], e[5], e[6]))
            n = max(byt) + 1
            seq = [tuple(byt.get(i, ())) for i in range(n)]
            L, I = None, None
            cands = [KNOWN_LOOP[cmd]] if cmd in KNOWN_LOOP else range(16, n - 40)
            for c in cands:
                if c >= n:
                    continue
                m = 0
                while m < n - c and seq[n - c - 1 - m] == seq[n - 1 - m]:
                    m += 1
                if m >= min(n - c, 300) - 1 and m >= 40:
                    L, I = c, n - c - m
                    break
            end = (I + L) if L else n
            raw = bytearray()
            gap = 0
            for i in range(end):
                if not seq[i]:
                    gap += 1
                    continue
                while gap:
                    raw.append(0x80 | min(gap, 127))
                    gap -= min(gap, 127)
                raw.append(len(seq[i]))
                for chip, r, v in seq[i]:
                    raw += bytes((r, v)) if chip == "opl" else bytes((0xFF, r, v))
            sz = (len(raw), len(zlib.compress(bytes(raw), 9)), len(lzma.compress(bytes(raw), preset=9)))
            w(f"   stream: {n} ticks captured; " + (f"intro {I} ticks + loop {L} ticks" if L else "no loop found")
              + f"; {end} ticks to keep: raw {sz[0]} B, deflate {sz[1]} B, lzma {sz[2]} B")
            tot.setdefault("sizes", []).append((cmd, sz))
    w(f"tunes: FM writes in tick IRQs {tot['tune'][0]}/{tot['tune'][1]}; effects {tot['eff'][0]}/{tot['eff'][1]}")
    s = tot.get("sizes", [])
    w("tunes' streams together: raw %d B, deflate %d B, lzma %d B" % tuple(sum(x[1][i] for x in s) for i in range(3)))
    w(f"OKI ROM: {len(tab)} phrases, rate {OKI_HZ:.1f} Hz")
    allb = 0
    for i, st, en in tab:
        nb = en - st + 1
        allb += nb
        cm = [f"{c:02X}" for c, ph in okimap.items() if any(p[0] == i for p in ph)]
        w(f"   phrase {i}: {nb} B ADPCM, {2 * nb} samples, {2 * nb / OKI_HZ:.3f} s; commands {cm}")
    ns = 2 * allb
    w(f"   all: {allb} B ADPCM, {ns} samples, {ns / OKI_HZ:.2f} s; as PCM 8-bit {ns} B, 12-bit {ns * 3 // 2} B,"
      f" 16-bit {ns * 2} B")
    Path(out_path).write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


def opl_state(ev, upto):
    st = {}
    for e in ev[:upto]:
        if e[4] == "opl":
            st[e[5]] = e[6]
    return st


class Conv:
    """The arcade's YM3812 writes made for an OPL3-compatible FM (the OPL4's) in OPL3 mode: the
    F-numbers scaled by the clocks' ratio (block kept), C0-C8 with both outputs on, E0-F5 at 0 (the
    YM3812 ignores them with register 1 = 0; an OPL3 always selects), register 1 dropped."""

    def __init__(self, dev):
        self.k = ARC_FS / DEV_FS[dev]
        self.a, self.b, self.out_a, self.out_b = [0] * 9, [0] * 9, [None] * 9, [None] * 9

    def write(self, r, v):
        if r == 0x01:
            return []
        if 0xE0 <= r <= 0xF5:
            return [(r, 0)]
        if 0xC0 <= r <= 0xC8:
            return [(r, v | 0x30)]
        if 0xA0 <= r <= 0xA8 or 0xB0 <= r <= 0xB8:
            ch = r & 0x0F
            if r < 0xB0:
                self.a[ch] = v
            else:
                self.b[ch] = v
            f = self.a[ch] | ((self.b[ch] & 3) << 8)
            f2 = min(1023, int(round(f * self.k)))
            na, nb = f2 & 0xFF, (self.b[ch] & 0xFC) | (f2 >> 8)
            res = []
            if na != self.out_a[ch]:
                res.append((0xA0 + ch, na))
                self.out_a[ch] = na
            if nb != self.out_b[ch] or r >= 0xB0:
                res.append((0xB0 + ch, nb))
                self.out_b[ch] = nb
            return res
        return [(r, v)]


def probe(cap, rom_path, cmd, secs, phrase, out_dir):
    ev, cmds = parse(cap)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    seg = [s for s in segments(ev, cmds) if s[0] == cmd][0]
    _, t0, _, _, sev, j0 = seg
    opl = [e for e in sev if e[4] == "opl"]
    tstart = opl[0][0]
    init = opl_state(ev, j0)
    info = [f"; probe data (tools/opl4/opl4cap.py probe): command {cmd:02X}, {secs} s from its first YM3812 write"
            f" at MAME time {tstart:.6f}"]
    for dev in ("opl4", "opl3"):
        for mode in ("x", "v"):
            cv = Conv(dev)
            first = []
            for r in sorted(init):
                if r not in (0x02, 0x03, 0x04) and not (0xB0 <= r <= 0xB8):
                    first += cv.write(r, init[r])
            for ch in range(9):
                first += cv.write(0xB0 + ch, init.get(0xB0 + ch, 0) & 0xDF)
            ents, cur, last_e6 = [(0, first)], None, 0
            irq_t = {}
            for e in opl:
                irq_t.setdefault(e[1], e[0])
            for e in opl:
                t = e[0] - tstart
                if t > secs:
                    break
                if mode == "v":                  # a whole IRQ's writes at the next 60 Hz frame
                    t = math.ceil((irq_t[e[1]] - tstart) / VBL_S - 1e-9) * VBL_S
                e6 = int(round(t * E6_HZ))
                w = cv.write(e[5], e[6])
                if not w:
                    continue
                if cur is not None and e6 - cur[0] <= 1:
                    cur[1].extend(w)
                else:
                    cur = [e6, list(w)]
                    ents.append(cur)
            blob = bytearray()
            for e6, ws in ents:
                d = e6 - last_e6
                while d > 30000:             # (the player compares times as signed words)
                    blob += struct.pack("<HB", 30000, 0)
                    d -= 30000
                for i in range(0, len(ws), 250):
                    part = ws[i:i + 250]
                    blob += struct.pack("<HB", d if i == 0 else 0, len(part))
                    for r, v in part:
                        blob += bytes((r, v))
                last_e6 = e6
            blob += struct.pack("<HB", 0, 0xFF)
            (out / f"fm_{dev}_{mode}.bin").write_bytes(blob)
            info.append(f"; fm_{dev}_{mode}.bin: {len(ents)} entries, {len(blob)} bytes")
    rom, tab = oki_rom(rom_path)
    _, s, t = [x for x in tab if x[0] == phrase][0]
    pcm = oki_decode(rom, s, t)
    n = len(pcm)
    pcm += [0] * 16                      # a one-shot: the loop runs over 16 silent samples after the phrase
    big = len(pcm)
    pcm += [0] * (-len(pcm) % 128)       # whole 256-byte blocks for the player's OTIR
    (out / "oki.bin").write_bytes(b"".join(struct.pack(">h", v << 4) for v in pcm))
    (out / "oki.raw16").write_bytes(b"".join(struct.pack("<h", v << 4) for v in pcm[:n]))
    start = 0x20000C                     # the RAM's start (200000h): tone 384's header, then the samples
    hdr = bytes([0x80 | ((start >> 16) & 0x3F), (start >> 8) & 0xFF, start & 0xFF, n >> 8, n & 0xFF,
                 ((-big) & 0xFFFF) >> 8, (-big) & 0xFF, 0x00, 0xF0, 0x00, 0x0F, 0x00])
    (out / "hdr.bin").write_bytes(hdr)
    rate = OKI_HZ / 44100
    oct_ = math.floor(math.log2(rate))
    fn = int(round((rate / 2 ** oct_ - 1) * 1024))
    info += [f"OKI_BLK: equ {len(pcm) * 2 // 256}         ; phrase {phrase}: {n} samples (16-bit, big-endian), in 256-byte blocks",
             f"OKI_R38: equ {((oct_ & 15) << 4) | (fn >> 7)}       ; OCT {oct_}, FN {fn}: {OKI_HZ:.1f} Hz = 44100 x 2^{oct_} x (1024 + FN) / 1024",
             f"OKI_R20: equ {((fn & 0x7F) << 1) | 1}       ; FN's low 7 bits, the tone's bit 8 (tone 384)",
             f"; hdr.bin: {hdr.hex()} (16-bit, start {start:06X}h, loop {n}, end -{big})"]
    (out / "probe.inc").write_text("\n".join(info) + "\n")
    print("\n".join(info))


def read_wav(path):
    import numpy as np
    with wave.open(str(path)) as f:
        n, ch, rate, sw = f.getnframes(), f.getnchannels(), f.getframerate(), f.getsampwidth()
        x = np.frombuffer(f.readframes(n), dtype={2: np.int16, 4: np.int32}[sw]).astype(np.float64)
    return x.reshape(-1, ch).mean(axis=1), rate


def cmp(mame_wav, start, msx_wav, secs, label="msx", msx_from=0.0):
    import numpy as np
    a, ra = read_wav(mame_wav)
    b, rb = read_wav(msx_wav)
    R = 44100
    if rb != R:
        b = np.interp(np.arange(0, len(b) / rb, 1 / R), np.arange(len(b)) / rb, b)
    if ra != R:
        a = np.interp(np.arange(0, len(a) / ra, 1 / R), np.arange(len(a)) / ra, a)
    a = a[int(start * R):int((start + secs + 1) * R)]
    b = b[int(msx_from * R):int((msx_from + secs + 2) * R)]
    nb = np.nonzero(np.abs(b) > 0.05 * np.abs(b).max())[0]
    b = b[nb[0]:] if len(nb) else b
    na = np.nonzero(np.abs(a) > 50)[0]
    a = a[na[0]:] if len(na) else a
    H = 441
    env = lambda x: np.sqrt(np.convolve(x * x, np.ones(H) / H, "same")[::H] + 1e-9)
    ea, eb = env(a), env(b)
    m = min(len(ea), len(eb), int(secs * 100))
    best = max(range(-20, 21), key=lambda s: np.corrcoef(ea[max(0, s):m + min(0, s)], eb[max(0, -s):m - max(0, s)])[0, 1])
    sh = best * H
    if sh > 0:
        a = a[sh:]
    elif sh < 0:
        b = b[-sh:]
    n = int(min(len(a), len(b), secs * R))
    a, b = a[:n], b[:n]
    gain = np.sqrt(np.mean(a * a) / np.mean(b * b))
    lvl = 20 * np.log10(gain)
    b = b * gain
    ea, eb = env(a), env(b)
    m = min(len(ea), len(eb))
    on = (ea[:m] > ea.max() * 0.03) & (eb[:m] > eb.max() * 0.03)
    dlev = 20 * np.log10(eb[:m][on] / ea[:m][on])
    F = 4096
    win = np.hanning(F)
    fr = np.fft.rfftfreq(F, 1 / R)
    def spec(x):
        return np.array([np.abs(np.fft.rfft(x[i:i + F] * win)) for i in range(0, len(x) - F, F // 2)])
    sa, sb = spec(a), spec(b)
    bands, rows = [], []
    for k in range(6, 15):
        lo, hi = 2 ** k / math.sqrt(2), 2 ** k * math.sqrt(2)
        sel = (fr >= lo) & (fr < hi)
        pa, pb = (sa[:, sel] ** 2).sum(), (sb[:, sel] ** 2).sum()
        bands.append(10 * math.log10(pb / pa))
        rows.append(f"{2 ** k:>5} Hz {bands[-1]:+5.1f} dB")
    bands = np.array(bands)
    bands -= np.median(bands)
    band = (fr > 60) & (fr < 4000)
    pk_a = fr[band][np.argmax(sa[:, band], axis=1)]
    pk_b = fr[band][np.argmax(sb[:, band], axis=1)]
    loud = (sa[:, band].max(axis=1) > sa[:, band].max() * 0.05)
    cents = 1200 * np.log2(pk_b[loud] / pk_a[loud])
    within = np.mean(np.abs(cents) < 30) * 100
    S = sb[:, band]                                  # the recording's 5 strongest spectral peaks a frame
    pk = (S[:, 1:-1] > S[:, :-2]) & (S[:, 1:-1] >= S[:, 2:])
    S2 = np.where(pk, S[:, 1:-1], 0)
    top = fr[band][1:-1][np.argsort(S2, axis=1)[:, -5:]]
    hit = np.mean(np.any(np.abs(1200 * np.log2(top[loud] / pk_a[loud][:, None])) < 30, axis=1)) * 100
    cc = np.corrcoef(ea[:m], eb[:m])[0, 1]
    res = [f"{label}: {secs} s against MAME from {start:.3f} s; aligned by the level envelopes ({best * 10} ms),"
           f" envelopes' correlation {cc:.3f}",
           f"   level: the recording {-lvl:+.2f} dB against MAME's (RMS); frame by frame (10 ms, both sounding)"
           f" after the gain: median {np.median(dlev):+.2f} dB, quartiles {np.percentile(dlev, 25):+.2f}/"
           f"{np.percentile(dlev, 75):+.2f} dB",
           f"   octave bands (each against MAME's, the median taken out): " + ", ".join(
               f"{2 ** (k + 6)} {bands[k]:+.1f}" for k in range(len(bands))) + f"; RMS {np.sqrt(np.mean(bands ** 2)):.2f} dB",
           f"   dominant pitch (93 ms frames, 60 Hz-4 kHz): {within:.1f} % of {loud.sum()} frames within 30 cents;"
           f" median |diff| {np.median(np.abs(cents)):.1f} cents; MAME's dominant among the recording's 5 strongest"
           f" peaks (30 cents): {hit:.1f} %"]
    print("\n".join(res))
    return res


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "stats":
        stats(a[1], a[2], a[3])
    elif a and a[0] == "probe":
        probe(a[1], a[2], int(a[3], 16), float(a[4]), int(a[5]), a[6])
    elif a and a[0] == "cmp":
        cmp(a[1], float(a[2]), a[3], float(a[4]), *(a[5:6]), *map(float, a[6:7]))
    else:
        sys.exit(__doc__)
