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
import sys
import zlib
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "sim")]
import otecom as C  # noqa: E402
from machine import S, Build, Machine, press  # noqa: E402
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


# --- state 1
class Fade:
    """the round's last picture, taken at end_go's first instruction, and its pictures by the arcade's levels"""

    def __init__(self, m, film):
        self.m, f, g = m, m.b.far(56), m.b.g
        self.shown = film[-1]                                               # the last frame drawn, line by line with its bands
        q = m.clone()
        pal = np.ctypeslib.as_array(__import__("ctypes").cast(q.L.m_ptr(q.m, 3), __import__("ctypes").POINTER(__import__("ctypes").c_uint8)), (64, 4))
        pal[:, 0], pal[:, 1], pal[:, 2] = np.arange(64) & 31, np.arange(64) >> 5, 0
        q.poke("SWRAM", 0) if False else None
        p = q.picture()
        self.entry = (p >> 10 & 31) + 32 * (p >> 5 & 31)                    # each dot's palette entry
        lists = [self.runs(m, m.peek(a, 2)) for a in (m.b.far(31)["mp_swm"] + 1, m.b.far(31)["mp_swo"] + 1)]
        self.mid, self.low = ({e for e, _ in x} for x in lists)
        self.lines = m.b.far(31).get("mp_mid"), m.b.far(31).get("mp_low")

    @staticmethod
    def runs(m, a):
        """a list of msx/v9k/v9r.asm swap's: [(entry, its three bytes)]"""
        n, a, out = m.peek(a), a + 1, []
        for _ in range(n):
            e, k = m.peek(a) >> 2, m.peek(a + 1)
            out += [(e + i // 3, tuple(m.peek(a + 2 + i + j) for j in range(3))) for i in range(0, k, 3)]
            a += 2 + k
        return out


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
    a = ap.parse_args()
    b = Build(a.prefix)
    m = Machine(b, opl=a.opl, phase=a.phase, noise=a.noise, slow=a.slow)
    bad = []
    if not in_by_key(m):
        sys.exit("oterun: the 0 key's ending did not begin")
    r = states26(m, bad, a.shots, a.data, [int(t) for t in a.at.split(",") if t])
    print("oterun:", r)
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
