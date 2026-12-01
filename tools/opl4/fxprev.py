# S1e: the 8 FM effects' previews (MAME, then the product ROM's SCC, then the MoonSound's wavetable; each RMS-matched
# to MAME's, 0.5 s of silence between) and their measures; the wave RAM's cost of the FM effects' PCM.
import re, sys, wave, pathlib
import numpy as np
C, W, OUT = (pathlib.Path(a) for a in sys.argv[1:4])
FS = 44100
RATE = 3579545 / 456            # msxsfx.RATE (7849.9 Hz)
def rd(p):
    w = wave.open(str(p)); n = w.getnframes(); ch = w.getnchannels(); fs = w.getframerate()
    a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float64).reshape(-1, ch).mean(axis=1)
    if fs != FS:
        t = np.arange(int(len(a) * FS / fs)) * fs / FS
        a = np.interp(t, np.arange(len(a)), a)
    return a
rows = {}
for ln in (C / "build/conv/sfx_tab.inc").read_text().splitlines():
    m = re.match(r"\s*db\s+([\d,\s]+);\s*\$([0-9A-F]{2})", ln)
    if m: rows[int(m.group(2), 16)] = [int(x) for x in m.group(1).split(",")]
FX = [0x07, 0x18, 0x09, 0x0B, 0x0F, 0x10, 0x25, 0x20]
# MAME: each command's first write by the 68000 in build/mame/sfx/sound.txt (FXLIST, 4 s each)
tc = {}
with open(C / "build/mame/sfx/sound.txt") as f:
    for ln in f:
        q = ln.split()
        if len(q) >= 5 and q[2] == "cmd":
            c = int(q[4], 16)
            if c in FX and c not in tc: tc[c] = float(q[0])
mame = rd(C / "build/mame/sfx/sound.wav")
scc = rd(W / "chk/fx_scc.wav"); wav = rd(W / "chk/fx_wave.wav")
puts = []; game = []
for ln in (W / "chk/fx_scc.txt").read_text().splitlines():
    q = ln.split()
    if len(q) >= 3 and q[1] == "put": puts.append((float(q[0]), int(q[2])))
    elif len(q) >= 4 and q[1] == "game": game.append((float(q[0]), int(q[3])))
wts = {}
for ln in (W / "chk/fx_wave.txt").read_text().splitlines():
    q = ln.split()
    if len(q) == 3 and not ln.startswith("#"): wts[int(q[1], 16)] = float(q[0])
def cut(a, t, d):
    s = a[int(t * FS): int((t + d) * FS)]
    pk = np.max(np.abs(s)) if len(s) else 0
    if pk <= 0: return s
    on = np.argmax(np.abs(s) > 0.05 * pk)
    return s[max(0, on - int(0.01 * FS)):]
def rms(s): return float(np.sqrt(np.mean(s ** 2))) if len(s) else 0.0
def bands(s):
    sp = np.abs(np.fft.rfft(s * np.hanning(len(s)))) ** 2; fr = np.fft.rfftfreq(len(s), 1 / FS)
    return np.array([10 * np.log10(sp[(fr >= f / 2 ** .5) & (fr < f * 2 ** .5)].sum() + 1e-9) for f in [125 * 2 ** k for k in range(5)]])
def hf(s):
    sp = np.abs(np.fft.rfft(s * np.hanning(len(s)))) ** 2; fr = np.fft.rfftfreq(len(s), 1 / FS)
    return 10 * np.log10(sp[fr >= 4000].sum() / (sp.sum() + 1e-9) + 1e-12)
def env(s):
    k = int(0.01 * FS); n = len(s) // k
    return np.sqrt((s[:n * k].reshape(n, k) ** 2).mean(axis=1))
def cmpm(a, b):
    n = min(len(a), len(b)); a, b = a[:n], b[:n]
    d = bands(b) - bands(a); d -= np.median(d)
    ea, eb = env(a), env(b); m = min(len(ea), len(eb))
    r = float(np.corrcoef(ea[:m], eb[:m])[0, 1]) if m > 2 else 0.0
    return float(np.sqrt(np.mean(d ** 2))), r, hf(b) - hf(a)
OUT.mkdir(parents=True, exist_ok=True)
gap = np.zeros(int(0.5 * FS)); rep = []
for c in FX:
    n = rows[c][3] + 256 * rows[c][4]; d = n / RATE + 0.25
    a = cut(mame, tc[c], d)
    cand = [t for t, cc in puts if cc == c]
    best = None
    for t in cand:
        hit = [g for g in game if t - 0.05 <= g[0] <= t + d]
        if best is None or len(hit) < len(best[1]): best = (t, hit)
    s = cut(scc, best[0], d); w = cut(wav, wts[c], d)
    ra = rms(a); s2 = s * ra / max(rms(s), 1e-9); w2 = w * ra / max(rms(w), 1e-9)
    bs, rs, hs = cmpm(a, s); bw, rw, hw = cmpm(a, w)
    y = np.concatenate([a, gap, s2, gap, w2]); y = np.clip(y, -32767, 32767).astype(np.int16)
    p = OUT / f"s1e_fx{c:02X}_arcade_scc_wavetable.wav"
    with wave.open(str(p), "w") as o:
        o.setnchannels(1); o.setsampwidth(2); o.setframerate(FS); o.writeframes(y.tobytes())
    rep.append(f"${c:02X}: {n} samples ({n / RATE:.2f} s); SCC bands 125-2000 Hz RMS {bs:.2f} dB, envelope corr {rs:.3f}, over 4 kHz {hs:+.1f} dB (level {20*np.log10(max(rms(s),1e-9)/ra):+.1f} dB); "
               f"wavetable bands RMS {bw:.2f} dB, corr {rw:.3f}, over 4 kHz {hw:+.1f} dB (level {20*np.log10(max(rms(w),1e-9)/ra):+.1f} dB); game's own commands in the SCC window: {[hex(g[1]) for g in best[1]]}")
# the cost: every FM effect $05-$2F with its own PCM (rows sharing a PCM counted once)
seen = {}; 
for c in range(0x05, 0x30):
    r = rows.get(c)
    if r and (r[3] + 256 * r[4]) > 0 and not (r[5] & 0x80):
        seen.setdefault((r[0], r[1], r[2]), (c, r[3] + 256 * r[4]))
tot = sum(n for _, n in seen.values()); cnt = len(seen)
eight = sum(rows[c][3] + 256 * rows[c][4] for c in FX)
rep.append(f"FM effects with a PCM: {cnt} ({', '.join('$%02X' % c for c, _ in sorted(seen.values()))}), {tot} bytes; the 8: {eight} bytes; "
           f"wave RAM with the headers (12 each) and a loop zero each: {tot + 13 * cnt} (all), {eight + 13 * 8} (the 8)")
(W / "fxprev.txt").write_text("\n".join(rep) + "\n"); print("\n".join(rep))
