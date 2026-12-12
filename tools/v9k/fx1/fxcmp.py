#!/usr/bin/env python3
"""FX1: compare fxrun.tcl's runs. fxcmp.py DIR: DIR/a (test 40 + moonsound), b (test 39 + moonsound), c (test 40),
d (test 39). Checks: a's effect volumes = fx_up(b's), the same commands in the same order; a's phrase TLs 01, b's as
oki_tab; c = d (the volumes, the commands, the sound); the shutter $30's level in a against b."""
import sys, os, wave, struct, math

FX_UP = [0, 7, 13, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15]
root = sys.argv[1]


def parse(run):
    ev, snd0, done = [], None, False
    for ln in open(os.path.join(root, run, "run.log")):
        p = ln.split()
        if not p:
            continue
        if p[0] == "SND":
            snd0 = float(p[1])
        elif p[0] in ("VOL", "CMD", "MQ"):
            ev.append((float(p[1]), p[0], int(p[2], 16) if p[0] != "VOL" else int(p[2])))
        elif p[0] == "TL":
            ev.append((float(p[1]), "TL", (int(p[2], 16), int(p[3], 16))))
        elif p[0] == "DONE":
            done = True
    return ev, snd0, done


def effects(ev):
    """each VOL write with the command written last before it (pq_take writes PS_CMD first or after: the nearest
    within 1 ms)."""
    out = []
    cmds = [(t, v) for t, k, v in ev if k == "CMD"]
    for t, k, v in ev:
        if k != "VOL":
            continue
        near = min(cmds, key=lambda c: abs(c[0] - t)) if cmds else (t, -1)
        out.append((t, near[1] if abs(near[0] - t) < 0.001 else -1, v))
    return out


def wav(run):
    w = wave.open(os.path.join(root, run, "snd.wav"))
    n, ch, sw, fs = w.getnframes(), w.getnchannels(), w.getsampwidth(), w.getframerate()
    raw = w.readframes(n)
    assert sw == 2, sw
    x = struct.unpack("<%dh" % (len(raw) // 2), raw)
    mono = [sum(x[i:i + ch]) / ch for i in range(0, len(x), ch)]
    return mono, fs, raw


def rms_db(x):
    s = sum(v * v for v in x) / max(1, len(x))
    return 10 * math.log10(s) if s > 0 else -999.0


runs = {}
for r in "abcd":
    ev, snd0, done = parse(r)
    runs[r] = (ev, snd0, done, effects(ev))
    print(r, "done" if done else "NOT DONE", "events", len(ev), "effects", len(runs[r][3]),
          "TL writes", sum(1 for e in ev if e[1] == "TL"))
bad = 0
# a against b: the volumes through fx_up
ea, eb = runs["a"][3], runs["b"][3]
print("a/b effects", len(ea), len(eb))
for i, (x, y) in enumerate(zip(ea, eb)):
    ok = x[1] == y[1] and x[2] == FX_UP[y[2]]
    if not ok or i < 3 or y[1] == 0x30:
        print("  %s a %.3f $%02X vol %d | b %.3f $%02X vol %d" % ("ok " if ok else "BAD", x[0], x[1] & 255, x[2], y[0],
                                                               y[1] & 255, y[2]))
    bad += not ok
if len(ea) != len(eb):
    print("  BAD: counts differ"); bad += 1
# a's and b's phrase TLs (a phrase's start: a TL write other than 7Fh's FF and the start-up's 00, opl_init's clear
# of the wave registers)
for r in "ab":
    tls = [v for t, k, v in runs[r][0] if k == "TL" and v[1] not in (0x00, 0xFF)]
    vals = sorted(set(v[1] for v in tls))
    print(r, "phrase TL writes", len(tls), "values", " ".join("%02X" % v for v in vals))
    if r == "a" and vals and vals != [1]:
        print("  BAD: a's phrase TLs not all 01"); bad += 1
# c against d: the same effects and the same sound
ec, ed = runs["c"][3], runs["d"][3]
same = [(x[1], x[2]) for x in ec] == [(y[1], y[2]) for y in ed]
dt = max((abs(x[0] - y[0]) for x, y in zip(ec, ed)), default=0)
print("c/d effects", len(ec), len(ed), "same" if same else "DIFFER", "max time difference %.4f s" % dt)
bad += not same
wc, wd = wav("c"), wav("d")
print("c/d sound", "IDENTICAL" if wc[2] == wd[2] else "differs", len(wc[2]), len(wd[2]))
if wc[2] != wd[2]:
    m = min(len(wc[0]), len(wd[0]))
    diff = [wc[0][i] - wd[0][i] for i in range(m)]
    print("  c-d difference %.1f dB against d's %.1f dB" % (rms_db(diff), rms_db(wd[0][:m])))
# the shutter $30 in a and b
wa, wb = wav("a"), wav("b")
for r, w in (("a", wa), ("b", wb)):
    ev, snd0 = runs[r][0], runs[r][1]
    for t, c, v in runs[r][3]:
        if c == 0x30:
            i0 = int((t - snd0) * w[1])
            seg = w[0][i0:i0 + int(0.6 * w[1])]
            pre = w[0][max(0, i0 - int(0.6 * w[1])):i0]
            print("%s $30 at %.3f vol %d: 0.6 s after %.1f dB, 0.6 s before %.1f dB" % (r, t, v, rms_db(seg), rms_db(pre)))
print("BAD", bad)
sys.exit(1 if bad else 0)
