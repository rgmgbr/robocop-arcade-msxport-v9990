"""tools/v9k/eq2/earring.py (eq2a, 2026-12-22): the effects' ring on the SCC's channel 2, many runs at a time, from the folders of tools/v9k/eq2/ears.tcl.
    earring.py table RUN... [-v]          by place: the effects that began; whole; with a few old samples; standing still for a moment and going on late; rough
    earring.py lead RUN... [-v]           for every run of old samples: how many samples the refill before it had left in the ring, and the gap to the next refill (test ROM 61's ring: 31)
    earring.py race RUN...                (without an OPL4) effects whose channel the music's tick wrote anew after their start: silent to their end
    earring.py align RUN AT               which of its samples the effect that began at AT s gave, by pieces of 48
    earring.py around RUN AT SAMPLE [MS]  the log round a sample of the effect that began at AT s
The drift tool's own frames of 313 lines make an effect stumble twice: those effects are left out of the table."""
import bisect
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import ears  # noqa: E402

T = 1 / ears.FX_RATE
LINE = 1368 / 21477270


def refills_of(r):
    return [(t, int(f[0]), int(f[1])) for t, f in r.by["R"]]


def long_frames(R):
    """the drift tool's frames of 313 lines, from the blank before one to the line 0 after it: no other frame has a line past 261 (openMSX puts 27 of the 51 lines more before
    line 0 and 24 after the next blank, whose refill is at 273 and not at 246)"""
    out = []
    for t, _, line in R:
        if line >= 262 and (not out or t > out[-1][1]):
            blank = t - (line + 16) * LINE
            out.append((blank - 2 * LINE, blank + 375 * LINE))
    return out


KINDS = ["whole", "up to 8 old", "up to 5 %", "stood still", "rough"]


def table(dirs, verbose):
    tab, left = defaultdict(lambda: defaultdict(list)), 0
    for d in dirs:
        r = ears.Run(d)
        pal = long_frames(refills_of(r))
        pb = [b for _, b in pal]
        for f, n, w, first, g, dl in ears.ring_of(r):
            k = bisect.bisect_left(pb, f.z)
            if k < len(pal) and pal[k][0] < f.z + n * T + 0.002 or k and f.z - pb[k - 1] < 0.002:
                left += 1
                continue
            l, w2 = ears.stops(r, f, g) if w else ([], 0)
            kind = "whole" if not w else "stood still" if l and w2 <= 0.05 * n else "up to 8 old" if min(w, w2) <= 8 else "up to 5 %" if min(w, w2) <= 0.05 * n else "rough"
            tab[r.place(f.z)][kind].append(f"{d} {f.z:.3f} s ${f.c:02X}: of {n} samples {w} wrong" + (f", {w2} with its stops allowed, {l[-1][1]} late at the end" if l else ""))
    print(f"{'place':<16}{'effects':>9}" + "".join(f"{k:>14}" for k in KINDS))
    for p in ears.by_place(tab):
        print(f"{p:<16}{sum(len(v) for v in tab[p].values()):9d}" + "".join(f"{len(tab[p][k]):14d}" for k in KINDS))
    print(f"(left out, a frame of 313 lines of the drift tool's in them: {left})")
    for p in ears.by_place(tab):
        for k in KINDS[1 if verbose else 2:]:
            for s in tab[p][k][:None if verbose else 8]:
                print(f"   {p}, {k}: {s}")


def lead(dirs, verbose):
    tot = Counter()
    for d in dirs:
        r = ears.Run(d)
        R = refills_of(r)
        rt = [x[0] for x in R]
        for f, n, w, first, g, dl in ears.ring_of(r):
            tot["effects"] += 1
            if not w:
                continue
            q = (r.rom.pcm(f.c)[:f.n].astype(np.int32) * (f.vol or 15)) >> 4
            p0 = f.z + dl * T
            i = ((p0 - r.t0 + (np.arange(len(q)) + 0.5) * T) * r.xs).astype(np.int64)
            y = r.x[i[i < len(r.x)], 0] / g
            m = min(len(y), len(q)) - 2
            bad = np.flatnonzero(np.abs(y[7:m] - q[7:m]) > 0.75) + 7
            out = []
            for b in np.split(bad, np.flatnonzero(np.diff(bad) > 3) + 1):
                k = bisect.bisect(rt, p0 + (b[0] + 0.2) * T) - 1
                if k >= 0:
                    out.append((round(float(b[0] - (rt[k] - p0) / T), 1), round((rt[k + 1] - rt[k]) / LINE, 1) if k + 1 < len(rt) else 0, R[k][1], int(b[0]), len(b)))
            tot["with old samples"] += 1
            tot["of these with 27 samples left and more"] += all(o[0] >= 27 for o in out)
            if verbose or any(o[0] < 27 for o in out):
                print(f"{d} {f.z:.3f} s ${f.c:02X} of {f.n}, {w} wrong; (samples left, lines to the next refill, event, sample, old ones): {out[:7]}{' ...' if len(out) > 7 else ''}")
    print(dict(tot))


def race(dirs):
    tot = Counter()
    for d in dirs:
        r = ears.Run(d)
        if r.opl:
            continue
        on, tick = None, 0.0
        for t, k, f in r.ev:
            if k == "t":
                tick = t
            elif k == "Z":
                on = (t, f[0])
                tot["effects"] += 1
            elif k in "FT":
                on = None
            elif k == "S" and on and f[:2] == ["4", "00"]:
                tot["silent"] += 1
                print(f"{d} {on[0]:.5f} s ${on[1]}: its channel's period written to 0 {1000 * (t - on[0]):.2f} ms after its start; the music's tick had begun {1000 * (on[0] - tick):.2f} ms before it")
                on = None
    print(dict(tot))


def nearest(r, at):
    return min((f for f in ears.effects_of(r) if f.z is not None), key=lambda f: abs(f.z - at))


def align(d, at):
    r = ears.Run(d)
    f = nearest(r, at)
    q = (r.rom.pcm(f.c).astype(np.int32) * (f.vol or 15)) >> 4
    best = None
    for sub in np.arange(0, 1, 0.125):                          # (the place in a sample: where the record moves least)
        i = ((f.z - r.t0 + (np.arange(f.n) + 0.5 + sub) * T) * r.xs).astype(np.int64)
        i = i[i < len(r.x) - 6]
        c = float((r.x[i + 5, 0] != r.x[np.maximum(i - 5, 0), 0]).mean())
        if best is None or c < best[0]:
            best = (c, r.x[i, 0] / 256.0)
    y = best[1]
    print(f"${f.c:02X} at {f.z:.4f} s, {f.n} samples played of {len(q)}, volume {f.vol or 15}")
    for a in range(0, len(y) - 48, 48):
        s = y[a:a + 48]
        k, _, b = max((int((np.abs(s - q[b:b + 48]) <= 0.75).sum()), -abs(a - b), b) for b in range(0, len(q) - 48))
        print(f"   heard {a:5d}: fits {k:2d} of 48 at {b} (late by {a - b})" + ("   " + " ".join(str(int(round(v))) for v in s[:20]) if k < 40 else ""))


def around(d, at, k, ms=12.0):
    r = ears.Run(d)
    f = nearest(r, at)
    t0, last = f.z + k * T, None
    print(f"the effect ${f.c:02X} began at {f.z:.5f} s, its sample {k} is played at {t0:.5f} s")
    for t, e, a in r.ev:
        if t0 - ms / 1000 < t < t0 + ms / 2000 and e in "RtkqQTZFVM":
            print(f"   {t:.5f} ({(t - t0) / LINE:7.1f} lines) {e} {' '.join(a)[:100]}" + (f"  +{(t - last) / LINE:.1f} lines" if e == "R" and last else ""))
            last = t if e == "R" else last


def main(argv):
    a, v = [x for x in argv if x != "-v"], "-v" in argv
    if len(a) < 2 or a[0] not in ("table", "lead", "race", "align", "around"):
        sys.exit(__doc__)
    if a[0] == "table":
        table(a[1:], v)
    elif a[0] == "lead":
        lead(a[1:], v)
    elif a[0] == "race":
        race(a[1:])
    elif a[0] == "align":
        align(a[1], float(a[2]))
    else:
        around(a[1], float(a[2]), int(a[3]), *(float(x) for x in a[4:5]))


if __name__ == "__main__":
    main(sys.argv[1:])
