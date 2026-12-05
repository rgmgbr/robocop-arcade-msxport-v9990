#!/usr/bin/env python3
"""YM3: openMSX's per-channel recordings (tools/v9k/ym3/h3.tcl) measured in the story and in the play.

Usage: chan.py DIR TAG [TAG...]   (DIR/h3.log: REC start, START, R; DIR/TAG-*.wav: record_channels' files)
Each channel's 20 ms frames, their mean removed (a held DC level is silent): the AC level in dBFS, and the level of
the first difference (the content above about 4 kHz: a hiss). The story = START + 1 s to R - 3 s; the play = R + 1 s
to R + 61 s (R: v9_round). The floor = the 10th percentile of the frames (between the effects); listed: every
channel louder than -90 dBFS anywhere, the floor and the median of the story and the play, the high band's floor."""
import sys, os, re, glob, wave
import numpy as np

def log_times(d, tag):
    t = {}
    for ln in open(os.path.join(d, 'h3.log')):
        p = ln.split()
        if len(p) < 3 or p[1] != tag: continue
        if p[2] == 'REC' and p[3] == 'start': t['rec'] = float(p[0])
        if p[2] == 'START': t['start'] = float(p[0])
        if p[2] == 'R' and 'R' not in t: t['R'] = float(p[0])
    return t

def frames(x, sr, a, b, n):
    s = x[int(a * sr):int(b * sr)]
    s = s[:len(s) // n * n].reshape(-1, n)
    ac = s - s.mean(axis=1, keepdims=True)
    lv = 20 * np.log10(np.sqrt((ac ** 2).mean(axis=1)) + 1e-9)
    dd = np.diff(s, axis=1)
    hv = 20 * np.log10(np.sqrt((dd ** 2).mean(axis=1)) / 2 + 1e-9)
    return lv, hv

def main():
    d, tags = sys.argv[1], sys.argv[2:]
    for tag in tags:
        t = log_times(d, tag)
        if not {'rec', 'start', 'R'} <= set(t): print(tag, 'times missing', t); continue
        st = (t['start'] + 1 - t['rec'], t['R'] - 3 - t['rec']); pl = (t['R'] + 1 - t['rec'], t['R'] + 61 - t['rec'])
        print('%s: REC %.2f START %.2f R %.2f; the story %.1f-%.1f s, the play %.1f-%.1f s of the recording' % (
            tag, t['rec'], t['start'], t['R'], st[0], st[1], pl[0], pl[1]))
        print('  %-34s %6s %6s %6s %6s | %6s %6s  %s' % ('channel', 'st p10', 'st med', 'pl p10', 'pl med', 'hfS10', 'hfP10', 'max'))
        for fn in sorted(glob.glob(os.path.join(d, tag + '-*.wav'))):
            w = wave.open(fn); sr = w.getframerate(); ch = w.getnchannels(); sw = w.getsampwidth()
            raw = w.readframes(w.getnframes()); w.close()
            x = np.frombuffer(raw, dtype={1: np.uint8, 2: np.int16, 4: np.int32}[sw]).astype(np.float64)
            x = (x - 128) / 128 if sw == 1 else x / (2 ** (8 * sw - 1))
            if ch > 1: x = x.reshape(-1, ch).mean(axis=1)
            mx = 20 * np.log10(np.abs(x).max() + 1e-9)
            if mx < -90: continue
            n = max(1, int(sr * 0.02))
            sl, sh = frames(x, sr, *st, n); pl_, ph = frames(x, sr, *pl, n)
            name = os.path.basename(fn)[len(tag) + 1:].replace('.wav', '')
            flag = '  <- a floor in the play' if np.percentile(pl_, 10) > max(np.percentile(sl, 10) + 10, -90) else ''
            print('  %-34s %6.1f %6.1f %6.1f %6.1f | %6.1f %6.1f  %6.1f%s' % (name[:34], np.percentile(sl, 10),
                  np.median(sl), np.percentile(pl_, 10), np.median(pl_), np.percentile(sh, 10), np.percentile(ph, 10), mx, flag))

main()
