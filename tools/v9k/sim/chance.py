#!/usr/bin/env python3
"""chance.py PREFIX [--first K] [--plays N] [--seconds S] [--noise N] [--torn] [--as PREFIX] [--rounds N,N] (hw63f, 2026-12-22): whole games by chance. START at some moment of the attract, some round, RoboCop driven by a
random joystick with the sound's keys F1 to F3 now and then, deaths, the name entry, the attract again; the two video chips at some distance, the processor up to 15 per cent slower, with
an OPL4 or without, the memories full of noise as a real machine's at the power-on. On a cheat ROM F5 ends a round now and then, so that the ways between the rounds come up too; the
invulnerable twin goes furthest. PREFIX: a build with its label files.

Told, with exit 1: an error of the program (a store where there is no memory, an unknown instruction); what machine.c notes (a V9990 command over another, an unknown command, a mask not its
layer's, an unknown port); one picture for more than STILL seconds (the title stands for eight). --noise N plays each game N times more, the same keys at the same moments but other noise in
the memories: a picture, an effect's sample or an FM write that differs shows a byte that nobody wrote (the first 2.5 seconds, the power-on's own, left out).

--torn: every frame shown is held against the V9990's memory as it stood at its first line, each line with its own registers and colours (machine.c torn()): what was written into the
picture while it was drawn, by round and by the routine that wrote. It is a list to read, no judgement: right are the typed texts (a letter comes in two halves for one frame), the
windows that open and close by whole lines, and what comes into the view at once (round 2's rail, round 1's lamp). A body, a shot, a sprite's entry or a whole strip of scenery is a fault.
--as PREFIX (om0): the guard of what is closed: each game on that other build too, by the same keys at the same moments; a picture, a sample or an FM write that differs is told. A test's own
number in the HUD is made the same first. A tick that ends right at a frame's edge can fall on the other side of it: then the play is a frame off for some seconds and meets again, and that is
no fault; look at what stays. --rounds: START at these rounds only.
--cmd: the V9990's commands take so many per cent of openMSX's time; --bit: the line at which the chip takes R#8's display bit, -1 at once (no manual says: docs/HW_V9990.md rule 15)."""
import argparse
import collections
import random
import re
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1] / "hv1")]
from chip import Names  # noqa: E402
from machine import KEY, Build, Machine, S, enter  # noqa: E402

SOUND = ((6, 5), (6, 6), (6, 7))                                            # F1, F2, F3
WAYS = (0x08, 0x08, 0x08, 0x08, 0x04, 0x01, 0x02, 0x09, 0x0A, 0x05, 0x06, 0x00)
POWER_ON, STILL = 2.5, 12
F5 = (7, 1)


def game(build, seed, sec, noise, torn=False, cmd=100, bit=234, rounds=None):
    """(what is told of it, its faults, its frames, its samples, its FM writes)"""
    r = random.Random(seed)
    opl, phase, slow = r.randrange(2), r.randrange(262), r.choice([0, 0, 5, 10, 15])
    m = Machine(build, opl, phase, noise, slow)
    m.L.m_set(m.m, 3, cmd)
    m.L.m_set(m.m, 2, bit)
    if torn:
        m.torn()
    at, rnd = r.uniform(6.0, 45.0), r.choice(rounds or [1, *(k for k in KEY if k != 3)])
    seen, bad, turns, cheat = collections.Counter(), [], 0, build.g.get("CHEAT")
    try:
        m.run(until=at)
        enter(m, rnd)
        turn, end = m.t + r.uniform(8, 70), m.t + sec
        while m.t < end:
            way, fire = r.choice(WAYS), r.choice([0, 0x10, 0x10, 0x20, 0x30])
            m.joystick(way | fire)
            k = r.choice(SOUND) if r.random() < 0.03 else None
            if m.t > turn:
                turn = m.t + r.uniform(15, 80)
                if cheat:
                    k, turns = F5, turns + 1
            if k:
                m.key(*k, True)
            m.run(r.choice([0.05, 0.07, 0.12, 0.2, 0.35, 0.6]))
            if k:
                m.key(*k, False)
            if r.random() < 0.7:
                m.joystick(way)
                m.run(0.05)
            seen[m.peek("st_map")] += 1
    except RuntimeError as e:
        bad.append(str(e))
    if m.notes():
        bad.append("noted: " + m.notes()[:300].replace("\n", " | "))
    f = m.frames()
    told = (f"seed {seed}: OPL4 {opl}, {phase} lines, {slow} % slower, START at {at:.1f} s, round {rnd}: {len(f)} frames, {len(np.unique(f['h']))} pictures, "
            f"places {dict(sorted(seen.items()))}, F5 {turns} times")
    turn = np.concatenate([[0], np.flatnonzero(np.diff(f["h"])) + 1, [len(f) - 1]])
    long = int(np.diff(turn).argmax())
    if (f["t"][turn[long + 1]] - f["t"][turn[long]]) / S > STILL:
        bad.append(f"one picture for {(f['t'][turn[long + 1]] - f['t'][turn[long]]) / S:.1f} s from {f['t'][turn[long]] / S:.1f} s on")
    return told, bad, f, m.samples(), m.fm()


def unlike(a, b):
    """what two plays of one game differ in, past the power-on"""
    out, n = [], min(len(a[2]), len(b[2]))
    d = np.flatnonzero((a[2]["h"][:n] != b[2]["h"][:n]) & (a[2]["t"][:n] > POWER_ON * S))
    if len(d):
        at = [a[2]["t"][k] / S for k in d]
        cut = [0, *(k for k in range(1, len(d)) if d[k] - d[k - 1] > 30), len(d)]                                  # (places more than half a second apart)
        out.append(f"{len(d)} pictures unlike in {len(cut) - 1} places: " + ", ".join(f"{k - i} at {at[i]:.2f}-{at[k - 1]:.2f} s" for i, k in zip(cut[:6], cut[1:])) + (" ..." if len(cut) > 7 else ""))
    if len(a[2]) != len(b[2]):
        out.append(f"{len(a[2])} and {len(b[2])} frames")
    if a[3] != b[3]:
        out.append("the effects' samples unlike")
    if a[4] != b[4]:
        out.append("the FM's writes unlike")
    return out


NUMBER = (("RAM2_BANK", rb"\x21..\x36(.)\x23\x36.\x23\x36.\x23\x36\1\x23\x36(?P<a>.)\x23\x36(?P<b>.)"),     # (a test's number in the HUD: msx/weapons.asm, TEST and two digits,
          ("FAR30_BANK", rb"\x3E(?P<a>.)\x32\x81\x37\x3E(?P<b>.)\x32\x82\x37"))                          #  and the V9990's cells of the two, msx/v9k/v9boot.asm V9_TESTID)


def numbered(build, other):
    """BUILD with OTHER's test number"""
    for bank, how in NUMBER:
        at = [re.search(how, b.rom[b.g[bank] * 8192:][:8192], re.S) for b in (build, other)]
        if all(at):
            for k in "ab":
                build.buf[build.g[bank] * 8192 + at[0].start(k)] = at[1][k]
        elif any(at):
            raise SystemExit(f"chance: only one of the two builds has a test number in {bank}")
    return build


def told_torn(names, seed, f, into):
    """the torn frames of F, a game's record, added to INTO: {(map, routine): [how many, the most lines, an example]}"""
    for r in f[(f["tn"] > 0) & (f["t"] > POWER_ON * S)]:
        mp = int(r["st"][1])
        k = mp, names.name(int(r["tpc"]), int(r["tbk"]), str(mp)).rsplit("+", 1)[0] if r["tpc"] != 0xFFFF else "more than one byte"
        n = into.setdefault(k, [0, 0, ""])
        n[0] += 1
        if r["tn"] > n[1]:
            n[1:] = int(r["tn"]), f"seed {seed}, {r['t'] / S:.2f} s, lines {r['t0']}-{r['t1']}, {int(r['tad']):05X}h"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("prefix")
    ap.add_argument("--first", type=int, default=0)
    ap.add_argument("--plays", type=int, default=5)
    ap.add_argument("--seconds", type=float, default=260.0)
    ap.add_argument("--noise", type=int, default=0)
    ap.add_argument("--torn", action="store_true")
    ap.add_argument("--cmd", type=int, default=100)
    ap.add_argument("--bit", type=int, default=234)
    ap.add_argument("--as", dest="other", metavar="PREFIX")
    ap.add_argument("--rounds", type=lambda x: [int(k) for k in x.split(",")])
    a = ap.parse_args()
    b, faults, torn, shown = Build(a.prefix), 0, {}, 0
    names = Names(a.prefix) if a.torn else None
    b2 = numbered(Build(a.other), b) if a.other else None
    for k in range(a.first, a.first + a.plays):
        one = game(b, k, a.seconds, k + 1, a.torn, a.cmd, a.bit, a.rounds)
        shown += len(one[2])
        if a.torn:
            told_torn(names, k, one[2], torn)
        bad = one[1] + [f"noise {k + 1} and {k + 1 + 1000 * n}: {x}" for n in range(1, a.noise + 1) for x in unlike(one, game(b, k, a.seconds, k + 1 + 1000 * n, False, a.cmd, a.bit, a.rounds))]
        if b2:
            bad += ["the other build: " + x for x in unlike(one, game(b2, k, a.seconds, k + 1, False, a.cmd, a.bit, a.rounds))]
        faults += bool(bad)
        print(one[0] + "".join("\n    " + x for x in bad), flush=True)
    for (mp, who), (n, most, ex) in sorted(torn.items(), key=lambda q: (q[0][0], -q[1][0])):
        print(f"written while it was drawn: map {mp}, {who}: {n} frames, at most {most} lines ({ex})")
    print(f"chance: {a.plays} games, {shown} frames, {faults} with something told")
    return bool(faults)


if __name__ == "__main__":
    sys.exit(main())
