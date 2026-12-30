"""tools/v9k/eq2/earlib.py (eq2a, 2026-12-21): what the ears' reader (ears.py) hears with: wave files, loudness, the build's own sounds, the arcade's.

Loudness is ITU-R BS.1770's K weighting (a level in dB as an ear takes it: the lows count less, 2 kHz and over count 4 dB more), in frames of 10 ms; a plain
RMS stands beside it where docs/HW_OPL4.md has one. Every level is in dB under the full scale of openMSX's output at its usual settings."""
import json
import re
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
HOP = 0.010                                         # a loudness frame, in seconds
SCC = 3579545.0
FX_RATE = SCC / 456                                 # the effects' samples a second
TUNES = {1: "$33", 2: "$38", 3: "$32", 4: "$3C", 5: "$31", 6: "$35", 7: "$37", 8: "$3A", 9: "$39", 10: "$3D", 11: "$3B"}
TUNE_IS = {1: "rounds 1 and 5", 2: "the bosses", 3: "the story", 4: "GAME OVER", 5: "the attract", 6: "rounds 2 and 4", 7: "a later round", 8: "the bonus round",
           9: "the ending", 10: "the name entry", 11: "STAGE CLEAR"}


def db(p):
    """a power (a mean square) in dB"""
    return 10 * np.log10(np.maximum(p, 1e-14))


def wav(path):
    """(the rate, an array of int16, a column a channel), read from the disk as it is needed"""
    b = np.memmap(path, np.uint8, "r")
    head = bytes(b[:4096])
    i = head.index(b"data") + 8
    ch, fs = int.from_bytes(head[22:24], "little"), int.from_bytes(head[24:28], "little")
    n = (len(b) - i) // (2 * ch) * ch
    return fs, np.frombuffer(b, "<i2", n, i).reshape(-1, ch)


def k_gain(f):
    """BS.1770's weighting, |H|, at the frequencies f (its two filters as given for 48 kHz)"""
    w = 2 * np.pi * np.minimum(f, 23900.0) / 48000
    z = np.exp(-1j * w)
    h1 = (1.53512485958697 - 2.69169618940638 * z + 1.19839281085285 * z * z) / (1 - 1.69065929318241 * z + 0.73248077421585 * z * z)
    h2 = (1 - 2 * z + z * z) / (1 - 1.99004745483398 * z + 0.99007225036621 * z * z)
    return np.abs(h1 * h2)


def filtered(x, fs, gain, block=1 << 19, margin=1 << 14):
    """x through a filter given by its gain over frequency (no phase), a block after another"""
    n = block + 2 * margin
    g = gain(np.fft.rfftfreq(n, 1 / fs)).astype(np.float32)
    for a in range(0, len(x), block):
        seg = np.zeros(n, np.float32)
        lo, hi = max(0, a - margin), min(len(x), a + block + margin)
        seg[lo - (a - margin):hi - (a - margin)] = x[lo:hi]
        y = np.fft.irfft(np.fft.rfft(seg) * g, n)
        yield a, y[margin:margin + min(block, len(x) - a)]


def frames(x, fs, gain=k_gain, hop=HOP):
    """the mean square of x (its values over 32768), through the weighting, in frames of hop seconds"""
    n = int(len(x) / fs / hop)
    edges = np.round(np.arange(n + 1) * hop * fs).astype(np.int64)
    out = np.zeros(n)
    x = x.astype(np.float32) / 32768 if x.dtype != np.float32 else x
    for a, y in filtered(x, fs, gain):
        c = np.concatenate([[0.0], np.cumsum(y.astype(np.float64) ** 2)])
        lo, hi = np.clip(edges[:-1], a, a + len(y)), np.clip(edges[1:], a, a + len(y))
        out += c[hi - a] - c[lo - a]
    return out / np.maximum(np.diff(edges), 1)


def flat(f):
    return np.ones_like(f)


# --- the build's own sounds -----------------------------------------------------------------------------------------------------------------------------------
def labels(path):
    return {m[1]: int(m[2], 16) for m in re.finditer(r"^(\w+):\s+equ\s+\$([0-9a-fA-F]+)", Path(path).read_text(), re.M)}


class Rom:
    """the effects of a build as its driver plays them: rows of sfx_tab, the PCM, the volumes"""

    def __init__(self, prefix):
        self.img = Path(f"{prefix}.rom").read_bytes()
        self.lb, self.sn = labels(f"{prefix}.labels"), labels(f"{prefix}.snd.labels")
        self.bank3f = self.lb["SND_BANK"] * 0x2000
        self.up = list(self.at("fx_up", 16))
        self.pseudo = list(self.at("pq_pseudo", 20))
        self.voices = {*range(0x3E, 0x50), 0x3B, *([0x28] if "OK_SHL" in self.sn else [])}      # what an OPL4 plays (fx72: ED-209's shell with 256 KiB of wave RAM or more, as openMSX's has)

    def at(self, label, n):
        a = self.bank3f + self.sn[label] - 0x8000
        return self.img[a:a + n]

    def row(self, c):
        """(bank, address, length with its 64 zeros, the arcade's voices, priority, the table's volume)"""
        a = self.bank3f + self.sn["sfx_tab"] - 0x8000 + 8 * c
        r = self.img[a:a + 8]
        return (self.lb["SFX_BANK"] + r[0]) & 255, r[1] | r[2] << 8, r[3] | r[4] << 8, r[5], r[6], r[7]

    def pcm(self, c):
        """the effect's samples as the refills read them (with the zeros after it)"""
        bank, adr, n, *_ = self.row(c)
        out, off = bytearray(), adr - 0xA000
        while len(out) < n:                         # (pr_bank: past B7C0h the next bank, 6080 bytes back)
            k = min(n - len(out), 0x17C0 - off)
            out += self.img[bank * 0x2000 + off:bank * 0x2000 + off + k]
            bank, off = bank + 1, 0
        return np.frombuffer(bytes(out[:n]), np.int8)

    def command(self, c):
        """a request's command: 50h-63h a shot by its kind (msx/sound.asm pcm_req)"""
        return self.pseudo[c - 0x50] if 0x50 <= c < 0x64 else c


def click_times(x, fs, win=0.05, ratio=5.0, least=0.004):
    """the times at which x jumps: a step from a sample to the next more than ratio times the largest usual one about it"""
    d = np.abs(np.diff(x.astype(np.float32)))
    w = int(fs * 0.005)
    n = len(d) // w
    m = d[:n * w].reshape(n, w).max(1)
    k = int(win / 0.005)
    pad = np.pad(m, k, mode="edge")
    view = np.lib.stride_tricks.sliding_window_view(pad, 2 * k + 1)
    med = np.percentile(view, 75, axis=1)
    hit = np.flatnonzero((m > ratio * np.maximum(med, 1e-9)) & (m > least))
    return [(float((h * w + int(np.argmax(d[h * w:h * w + w]))) / fs), float(m[h]), float(med[h])) for h in hit]


# --- the arcade's sounds, each alone in MAME -------------------------------------------------------------------------------------------------------------------
def spans(txt):
    """{command: (its start, its end)} of a capture of tools/mamesound.lua"""
    out, cur = {}, None
    for line in open(txt):
        if " cmd " not in line or line[0] == "#":
            continue
        t, _tick, _c, off, d = line.split()
        t, d = float(t), int(d, 16)
        if off != "0":
            cur = (cur[0] << 8 | d, cur[1])
            continue
        if cur:
            out.setdefault(cur[0], (cur[1], t))
        cur = None if d == 1 else (d, t)
    if cur:
        out.setdefault(cur[0], (cur[1], cur[1] + 60))
    return out


def arcade(build=ROOT / "build/mame", cache=None):
    """{"tune": {command: loudness frames}, "fx": {command: loudness frames}, "steps": {tune: the seconds at which its wave jumps}} of the arcade's own output (both
    channels' mean), kept in a file"""
    if cache and Path(cache).exists():
        z = np.load(cache)
        out = {"tune": {}, "fx": {}, "tuneflat": {}, "fxflat": {}, "steps": {}}
        for k in z.files:
            a, c = k.split("_")
            out[a][int(c, 16)] = z[k]
        return out
    out = {}
    for kind, d in (("tune", "tunes"), ("fx", "sfx")):
        sp = spans(Path(build) / d / "sound.txt")
        fs, x = wav(Path(build) / d / "sound.wav")
        out[kind], out[kind + "flat"] = {}, {}
        for c, (a, b) in sp.items():
            y = x[int(a * fs):int(b * fs)].astype(np.float32).mean(1) / 32768
            out[kind][c] = frames(y, fs)
            out[kind + "flat"][c] = frames(y, fs, flat)
            if kind == "tune":                      # (the port's music is some 9 dB louder: its steps too)
                out.setdefault("steps", {})[c] = np.array([t for t, _, _ in click_times(y, fs, ratio=4.0, least=0.001)])
    if cache:
        np.savez(cache, **{f"{a}_{c:x}": v for a, m in out.items() for c, v in m.items()})
    return out


def loud(p):
    """how loud a passage is (dB): the mean power of the frames that are within 20 dB of its loud ones: a tune's rests do not make it soft"""
    p = np.asarray(p)
    if not len(p) or p.max() <= 0:
        return -140.0
    top = np.percentile(p, 95)
    return float(db(p[p >= top / 100].mean()))


def punch(p, n=5):
    """how loud an effect is (dB): its loudest 50 ms"""
    p = np.asarray(p)
    if not len(p):
        return -140.0
    if len(p) < n:
        return float(db(p.mean()))
    c = np.concatenate([[0.0], np.cumsum(p)])
    return float(db((c[n:] - c[:-n]).max() / n))


def save_json(path, d):
    Path(path).write_text(json.dumps(d, indent=1, sort_keys=True))
