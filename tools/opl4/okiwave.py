#!/usr/bin/env python3
"""The OKI's phrases on an OPL4's wavetable (docs/OPL4_STUDY.md, step S1c).

The data are release 1.0.0's own: the OKI commands $3E-$4F as tools/msxsfx.py made them for the SCC (each
recorded alone by MAME, resampled to 7849.9 Hz, 8-bit signed, its peak at full scale; sfx.bin, and $4B in
sfx_m7.bin). The wavetable plays them at 8 bits, at 44,100 x 2^-3 x 1458 / 1024 = 7848.8 Hz (-0.24 cents), so no
new ROM room is needed: msx/opl4/okiload.asm copies them into the wave RAM at power-on.

  okiwave.py build <sfx capture dir> <conv dir> [dB]   oki_tab.inc (msx/opl4/oki.asm's oki_tab: per command a
        byte, bits 7-6 the OKI voice the arcade plays it on, read from MAME's writes to the OKI; bits 5-0 the
        slot's TL / 2, 0.75 dB steps: the level that gives back MAME's RMS against the loudest, plus dB for the
        balance against the FM) and oki_tab.txt (each phrase, the room it takes)
  okiwave.py check <sfx capture dir> <conv dir> <msx.wav> <log>   each phrase of the recording (msx/opl4's
        openMSX run, tools/opl4/s1c.tcl: the log gives each command's time in it) against MAME's
        (tools/opl4/opl4cap.py cmp: the level, the spectrum, the pitch), and its length against MAME's
"""
from __future__ import annotations

import math
import sys
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import opl4cap  # noqa: E402

RATE = 3579545 / 456            # v1.0.0's: a sample every 456 SCC clocks
OKI = list(range(0x3E, 0x50))
FLOOR_DB = -40.0                # tools/msxsfx.py's: a sound's end
PAD = 64                        # tools/msxsfx.py's zeros after each sound
PAIR = (0x3F, 0x48)             # his punch and a thug's cry, 70 us apart in the arcade


def mame_log(cap: Path):
    """Each command's first time alone in MAME's run, and the OKI voice its writes start."""
    t0, voice, cur = {}, {}, None
    for line in open(cap / "sound.txt"):
        p = line.split()
        if line.startswith("#") or len(p) < 5:
            continue
        if p[2] == "cmd":
            cur = int(p[4], 16) if p[3] == "0" else None
            if cur is not None and cur not in t0:
                t0[cur] = float(p[0])
                ok = []
            continue
        if p[2] == "oki" and cur in OKI and cur not in voice:
            ok.append(int(p[4], 16))
            if len(ok) >= 2 and ok[-2] == 0x80 + cur - 0x3E:
                voice[cur] = {0x10: 0, 0x20: 1, 0x40: 2, 0x80: 3}[ok[-1] & 0xF0]
    return t0, voice


def read_wav(path):
    with wave.open(str(path)) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64)
        if w.getnchannels() > 1:
            x = x.reshape(-1, w.getnchannels()).mean(axis=1)
        return x, w.getframerate()


def rows(conv: Path):
    """sfx_tab.inc's rows of the OKI commands: (blob, bank, address, samples without the padding)."""
    out = {}
    for line in open(conv / "sfx_tab.inc"):
        if "db " not in line or ";" not in line:
            continue
        v, c = line.split("db ", 1)[1].split(";", 1)
        c = c.strip()
        if not c.startswith("$"):
            continue
        cmd = int(c[1:3], 16)
        f = [s.strip() for s in v.split(",")]
        if cmd not in OKI or cmd in out:
            continue
        m7 = "SM7" in f[0]
        bank = int(f[0].split("+")[-1]) if m7 else int(f[0])
        addr = int(f[1]) + 256 * int(f[2].rstrip("h"), 16 if f[2].endswith("h") else 10)
        n = int(f[3]) + 256 * int(f[4])
        if n:
            out[cmd] = ("sfx_m7.bin" if m7 else "sfx.bin", bank, addr, n - PAD)
    return out


def pcm(conv: Path, row):
    blob = (conv / row[0]).read_bytes()
    b, addr, n, out = row[1], row[2], row[3], b""
    while n:
        take = min(n, 0xB7C0 - addr)
        o = b * 8192 + addr - 0xA000
        out += blob[o:o + take]
        n -= take
        b, addr = b + 1, 0xA000
    return np.frombuffer(out, dtype=np.int8).astype(np.float64)


def loud(x, fs, t0, span=4.0):
    seg = x[int(t0 * fs):int((t0 + span) * fs)]
    peak = np.abs(seg).max()
    k = np.nonzero(np.abs(seg) > peak * 10 ** (FLOOR_DB / 20))[0]
    return seg[max(0, k[0] - int(0.001 * fs)):k[-1] + int(0.010 * fs)]


def build(cap: Path, conv: Path, db=0.0):
    t0, voice = mame_log(cap)
    x, fs = read_wav(cap / "sound.wav")
    r = rows(conv)
    gain, lines = {}, []
    for cmd in OKI:
        seg = loud(x, fs, t0[cmd])
        p = pcm(conv, r[cmd])
        gain[cmd] = math.sqrt(np.mean(seg ** 2)) / (math.sqrt(np.mean(p ** 2)) * 256)
    top = max(gain.values())
    tab, total = [], 0
    for cmd in OKI:
        att = 20 * math.log10(top / gain[cmd]) + db
        tl2 = max(0, min(63, round(att / 0.75)))
        n = r[cmd][3] + 1                        # (with one zero after it: the loop)
        total += n
        tab.append(f"        db {voice[cmd] << 6 | tl2:3d}   ; ${cmd:02X}: OKI voice {voice[cmd] + 1}, "
                   f"TL {tl2 * 0.75:4.1f} dB, {n} samples ({n / RATE:.3f} s)")
        lines.append(f"${cmd:02X}: voice {voice[cmd] + 1}, {n:6d} bytes, {r[cmd][0]} bank {r[cmd][1]} "
                     f"{r[cmd][2]:04X}h, MAME's RMS / the PCM's {20 * math.log10(gain[cmd]):+6.2f} dB, TL "
                     f"{tl2 * 0.75:.2f} dB")
    no4b = total - r[0x4B][3] - 1
    lines += [f"all 18: {total} bytes of 8-bit PCM at 7849.9 Hz (+ 256 for the headers and the signature: "
              f"{total + 256}); 128 KiB holds the 17 but $4B ({no4b + 256} bytes), 256 KiB all",
              "the OKI's own phrases (docs/OPL4_STUDY.md 5): 129,408 samples at 7575.8 Hz: 8-bit 129,408 bytes, "
              "12-bit 194,112 bytes (exact), + 216 for the headers",
              f"global attenuation {db:+.2f} dB"]
    (conv / "oki_tab.inc").write_text(
        "; generated by tools/opl4/okiwave.py: per OKI command $3E-$4F, bits 7-6 the OKI voice (the slot),\n"
        "; bits 5-0 the slot's TL / 2 (msx/opl4/oki.asm)\noki_tab:\n" + "\n".join(tab) + "\n")
    (conv / "oki_tab.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


def env_len(x, fs):
    """The sound's length: its 10 ms RMS envelope above its peak less 40 dB, first to last."""
    h = int(fs / 100)
    e = np.sqrt(np.convolve(x * x, np.ones(h) / h, "same")[::h] + 1e-9)
    k = np.nonzero(e > e.max() * 10 ** (FLOOR_DB / 20))[0]
    return (k[-1] - k[0] + 1) / 100.0


def check(cap: Path, conv: Path, msx_wav: Path, log: Path):
    t0, _ = mame_log(cap)
    r = rows(conv)
    x, fs = read_wav(cap / "sound.wav")
    y, fy = read_wav(msx_wav)
    puts = []
    for line in open(log):
        p = line.split()
        if len(p) >= 3 and p[1] == "put":
            puts.append((float(p[0]), [int(c) for c in p[2:]]))
    for t, cmds in puts:
        if len(cmds) == 1:
            cmd = cmds[0]
            secs = r[cmd][3] / RATE + 0.15
            print(f"--- ${cmd:02X} at {t:.3f} s of the recording")
            opl4cap.cmp(str(cap / "sound.wav"), t0[cmd], str(msx_wav), secs, f"${cmd:02X}", t)
            lm = env_len(loud(x, fs, t0[cmd]), fs)
            ly = env_len(y[int(t * fy):int((t + secs + 0.2) * fy)], fy)
            print(f"   length (10 ms envelope above its peak less 40 dB): MAME {lm:.2f} s, openMSX {ly:.2f} s "
                  f"({(ly - lm) * 1000:+.0f} ms)")
        else:
            key = min((k for k in t0 if k > 0xFF), default=None)
            tp = None
            for line in open(cap / "sound.txt"):      # MAME's pair: $3F then $48 70 us later
                p = line.split()
                if len(p) >= 5 and p[2] == "cmd" and p[3] == "1" and int(p[4], 16) == PAIR[1]:
                    tp = float(p[0]) - 0.0001
                    break
            print(f"--- the pair ${PAIR[0]:02X}+${PAIR[1]:02X} at {t:.3f} s (MAME's from {tp:.3f} s)")
            opl4cap.cmp(str(cap / "sound.wav"), tp, str(msx_wav), 0.45, "pair", t)
            lm = env_len(x[int(tp * fs):int((tp + 0.6) * fs)], fs)
            ly = env_len(y[int(t * fy):int((t + 0.6) * fy)], fy)
            print(f"   length: MAME {lm:.2f} s, openMSX {ly:.2f} s ({(ly - lm) * 1000:+.0f} ms)")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "build":
        build(Path(a[1]), Path(a[2]), float(a[3]) if len(a) > 3 else 0.0)
    elif a and a[0] == "check":
        check(Path(a[1]), Path(a[2]), Path(a[3]), Path(a[4]))
    else:
        sys.exit(__doc__)
