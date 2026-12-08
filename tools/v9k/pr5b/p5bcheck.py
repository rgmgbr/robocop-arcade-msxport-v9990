#!/usr/bin/env python3
"""tools/v9k/pr5b/p5bcheck.py (PR5b, 2026-12-08): ROBOCOP V9990 PROBE 5B's openMSX runs (tools/v9k/pr5b/p5brun.tcl)
checked. PR5's tools/v9k/pr5/p5check.py with probe 5B's places, its build ID and its steps' times.

usage: p5bcheck.py DIR TAG ROM LABELS [--png]
For run TAG in DIR: the probe's text (its 32 x 26 buffer, 3200h in page 0's RAM) against what each screen shows: the MSX
VDP's SCREEN 5 bitmap read back as text (each 8 x 8 cell's pixels, colour 15 on colour 1, matched against the probe's
font, its copy at 3900h) and, when the run has a V9990, its layer A names at 7C000h (rows 0-25). The build ID: the
summary's row 1 against p5v_crc and against tools/v9k/pr5b/p5bid.py's CRC of ROM (LABELS: the probe's labels). From
DIR/p5.log: when each step started and the summary came (emulated seconds from the power-on), the tune requests, the
phrase starts, the mix writes, FM timer 1's writes; from DIR/TAG.wav (soundlog): the sound's level each second. With
--png both screens rendered (DIR/TAG_v58.png, DIR/TAG_v99.png). Exit 1 when a screen differs, the ID differs, or the
run ended at its time limit before the summary.
"""
import struct
import sys
import zlib
from math import log10, sqrt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import p5bid  # noqa: E402

ROWS, COLS = 26, 32


def png(path, w, h, px):
    raw = b"".join(b"\0" + bytes(px[y * w * 3:(y + 1) * w * 3]) for y in range(h))
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                     + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def shown(c):
    return chr(c) if 32 <= c < 127 else "."


def main(argv):
    if len(argv) < 5:
        print(__doc__, file=sys.stderr)
        return 2
    d, tag = Path(argv[1]), argv[2]
    rom, lab = Path(argv[3]).read_bytes(), p5bid.labels(argv[4])
    rd = lambda n: (d / f"{tag}_{n}.bin").read_bytes() if (d / f"{tag}_{n}.bin").exists() else None
    txb, v58, fnt, v9n, v9p, v9pal, var = (rd("txb"), rd("vram58"), rd("fnt"), rd("v9nam"), rd("v9pat"), rd("v9pal"),
                                           rd("var"))
    t0 = ["".join(shown(txb[r * COLS + c] & 0x7F) for c in range(COLS)) for r in range(ROWS)]
    print(f"== {tag}: the probe's text")
    for r, line in enumerate(t0):
        print(f"  {r:2d}|" + line.rstrip())
    bad = 0
    glyph = {}                          # the font's 8 bytes -> a character with them, the printable ones first
    for ch in list(range(32, 127)) + list(range(0, 32)) + [127]:
        glyph.setdefault(bytes(fnt[ch * 8:ch * 8 + 8]), ch)
    t58, odd = [], 0
    for r in range(ROWS):
        line = ""
        for c in range(COLS):
            g = bytearray(8)
            for y in range(8):
                for k in range(4):
                    b = v58[(r * 8 + y) * 128 + c * 4 + k]
                    for half, bit in ((b >> 4, 7 - 2 * k), (b & 15, 6 - 2 * k)):
                        if half == 15:
                            g[y] |= 1 << bit
                        elif half != 1:
                            odd += 1
            ch = glyph.get(bytes(g))
            line += "?" if ch is None else shown(ch)
        t58.append(line)
    print("MSX VDP (SCREEN 5 bitmap):", "same" if t58 == t0 and not odd else f"DIFFERENT (pixels in neither colour: {odd})")
    if t58 != t0:
        for r in range(ROWS):
            if t58[r] != t0[r]:
                print(f"  row {r}: |{t58[r]}|")
    bad += t58 != t0 or odd > 0
    if v9n:
        t99 = ["".join(shown(v9n[r * 128 + c * 2]) for c in range(COLS)) for r in range(ROWS)]
        hi = any(v9n[r * 128 + c * 2 + 1] for r in range(ROWS) for c in range(COLS))
        print("V9990 (layer A names):", "same" if t99 == t0 and not hi else "DIFFERENT")
        bad += t99 != t0 or hi
    else:
        print("V9990: none in this run")
    rid = p5bid.crc16(p5bid.program(rom, lab))
    vid = var[0x7E] | var[0x7F] << 8
    sid = t0[1].split("BUILD ")[1][:4] if "BUILD " in t0[1] else "?"
    idok = sid == f"{rid:04X}" and vid == rid
    print(f"build ID: the summary's {sid}H, p5v_crc {vid:04X}H, the ROM's {rid:04X}H:", "same" if idok else "DIFFERENT")
    bad += not idok
    if "--png" in argv:
        pal58 = {1: (0x24, 0x24, 0xB6), 15: (255, 255, 255)}
        px = []
        for y in range(212):
            for x in range(256):
                b = v58[y * 128 + x // 2]
                px += pal58.get(b >> 4 if x % 2 == 0 else b & 15, (255, 0, 255))
        png(d / f"{tag}_v58.png", 256, 212, px)
        print("png:", d / f"{tag}_v58.png")
        if v9n and v9p:
            if v9pal and len(v9pal) >= 48:
                step = 4 if len(v9pal) >= 256 else 3
                pal = [tuple((v9pal[i * step + k] & 31) * 255 // 31 for k in range(3)) for i in range(16)]
            else:                       # (no palette debuggable: msx/probe5/p5_txt.asm p5_pal, as written)
                pal = [(0, 0, 0), (0, 0, 98)] + [(65, 65, 65)] * 12 + [(255, 255, 0), (255, 255, 255)]
            px = []
            for y in range(212):
                for x in range(256):
                    e = (y // 8) * 128 + (x // 8) * 2
                    n = v9n[e] | (v9n[e + 1] & 0x1F) << 8
                    a = (n // 32) * 1024 + (y % 8) * 128 + (n % 32) * 4 + (x % 8) // 2
                    b = v9p[a] if a < len(v9p) else 0
                    px += pal[b >> 4 if x % 2 == 0 else b & 15]
            png(d / f"{tag}_v99.png", 256, 212, px)
            print("png:", d / f"{tag}_v99.png")
    log = (d / "p5.log").read_text().splitlines()
    runs, cur = {}, None
    for line in log:
        if line.startswith("RUN "):
            cur = runs.setdefault(line.split()[1], [])
            continue
        if cur is not None and not line.startswith("DBG"):
            cur.append(line.split())
    run = runs.get(tag)
    if run:
        steps, later = {}, False         # (p5v_stp: zeroed with the variables, then p5_step's writes; step 1's is the
        for w in run:                   # last 0 before another step)
            if w[0] != "STEP":
                continue
            if w[2] == "0" and not later:
                steps["0"] = float(w[1])
            elif w[2] != "0":
                later = True
                steps.setdefault(w[2], float(w[1]))
        print("steps (emulated s from the power-on):", ", ".join(
            (f"S{int(k) + 1} {v:.1f}" if k != "5" else f"summary {v:.1f}") for k, v in sorted(steps.items())))
        last = {w[0]: float(w[1]) for w in run if w[0] in ("T0", "T3", "SIT", "TG", "TE")}
        if "T0" in last and "T3" in last:
            print(f"snd_init's real span (T0-T3) {1000 * (last['T3'] - last['T0']):.0f} ms" +
                  (f", the load's (TG-TE) {1000 * (last['TE'] - last['TG']):.0f} ms" if "TG" in last and "TE" in last
                   and last["TE"] > last["TG"] else "") +
                  (f"; pcm_front and the rest till p5_sit {1000 * (last['SIT'] - last['T3']):.0f} ms" if "SIT" in last
                   else ""))
        for w in run:
            if w[0] in ("SUM", "CAP"):
                print(("summary drawn (T+ frozen) at" if w[0] == "SUM" else "TIME LIMIT before the summary at"),
                      f"{float(w[1]):.1f} s")
        bad += not any(w[0] == "SUM" for w in run)
        mq = [(float(w[1]), w[2]) for w in run if w[0] == "MQ"]
        print("tune requests (t, mus_q):", ", ".join(f"{t:.2f} {v}" for t, v in mq))
        tones = [(float(w[1]), w[3]) for w in run if w[0] == "TONE"]
        kon = [float(w[1]) for w in run if w[0] == "KON"]
        for v, name in (("88", "the voice $46"), ("81", "the punch $3F")):
            ts = [t for t, x in tones if x == v]
            print(f"{name}: {len(ts)} starts" + (f", at {' '.join(f'{t:.1f}' for t in ts[:8])}{' ...' if len(ts) > 8 else ''}"
                                                 if ts else ""))
        print(f"key ons: {len(kon)}; other tones: {sorted(set(x for _, x in tones) - {'88', '81'})}")
        print("mix writes:", ", ".join(f"{w[1]} {w[2]}={w[3]}" for w in run if w[0] == "MIX"))
        fm = [w for w in run if w[0] == "FM"]
        print(f"FM array 0 writes to 02h/04h: {len(fm)}" + (f", the first {' '.join(w[2] + '=' + w[3] for w in fm[:8])}"
                                                           if fm else ""))
        for w in run:
            if w[0] == "END":
                print(" ".join(w))
    wav = d / f"{tag}.wav"
    if wav.exists():
        b = wav.read_bytes()
        i, fmt, data = 12, None, b""
        while i + 8 <= len(b):
            cid, n = b[i:i + 4], struct.unpack("<I", b[i + 4:i + 8])[0]
            if cid == b"fmt ":
                fmt = struct.unpack("<HHIIHH", b[i + 8:i + 24])
            elif cid == b"data":
                data = b[i + 8:i + 8 + n]
            i += 8 + n + (n & 1)
        kind, ch, rate, _, _, bits = fmt
        if kind == 3 and bits == 32:
            s = struct.unpack(f"<{len(data) // 4}f", data[:len(data) // 4 * 4])
            full = 1.0
        else:
            s = struct.unpack(f"<{len(data) // 2}h", data[:len(data) // 2 * 2])
            full = 32768.0
        per = rate * ch
        lv = []
        for k in range(len(s) // per):
            seg = s[k * per:(k + 1) * per]
            r = sqrt(sum(v * v for v in seg[::4]) / len(seg[::4])) / full
            lv.append(-99 if r <= 0 else round(20 * log10(r)))
        print(f"sound: {rate} Hz, {ch} channels, {len(s) // per} s; dBFS each second from the run's start (soundlog):")
        for k in range(0, len(lv), 20):
            print(f"  {k:3d}s " + " ".join(f"{v:4d}" for v in lv[k:k + 20]))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
