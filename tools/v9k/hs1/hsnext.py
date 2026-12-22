#!/usr/bin/env python3
"""tools/v9k/hs1/hsnext.py (eq1s, 2026-12-21): does a tune sound the same whatever came before it? The OPL4's music driver of a built ROM (msx/opl4/player.asm)
runs in a small Z80 (startup.py's): each tune after a whole start-up, then after each tune that comes before it in the game with no start-up between, ended
as the game ends it (a fade, a stop, or nothing). Every key struck is held against the same key after the start-up: the chip's registers of its voice (its
operators' levels, envelopes and waves, its connection and outputs), the depths, and the mix.

    hsnext.py PREFIX [SECONDS]        a line a way; exit 1 when a key differs or is struck with its carriers shut
PREFIX: a build's (startup.py). docs/HW_OPL4.md, rule E6. tests/test_eq1s.py runs it."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import startup  # noqa: E402

FADE, STOP = 0xFE, 0xFF
NAMES = {1: "$33", 2: "$38", 3: "$32", 4: "$3C", 5: "$31", 6: "$35", 7: "$37", 8: "$3A", 9: "$39", 10: "$3D", 11: "$3B"}
# (the tune before, how it ends, the frames till the next one, the tune, where)
WAYS = [(1, FADE, 126, 2, "rounds 1 and 5, the boss"), (6, FADE, 126, 2, "rounds 2 and 4, the boss"), (2, STOP, 224, 11, "a round's clear"),
        (11, None, 320, 5, "round 4's arrest, over the jingle"), (10, STOP, 1, 5, "the name entry to the attract"), (5, STOP, 34, 5, "the attract's round again"),
        (1, None, 1, 4, "the last life in rounds 1 and 5"), (6, None, 1, 4, "in rounds 2 and 4"), (2, None, 1, 4, "at a boss"),
        (1, FADE, 20, 4, "in the fade"), (1, FADE, 20, 2, "a boss's tune in the fade")]
OPS = [c // 3 * 8 + c % 3 for c in range(9)]                # a channel's first operator (its carrier 3 after it)


class Player:
    """a build's driver after a whole start-up, a frame at a time"""
    def __init__(self, prefix):
        self.chip, self.m, self.c, main = startup.run(prefix)
        self.lab = {**main, **startup.labels(prefix + ".snd.labels")}
        far = startup.labels(prefix + ".far16.labels")
        for n in ("mn_tick", "x_pw_tick"):                  # (the test builds' monitor and the watch of a chip without its proof: no music in them)
            if n in far:
                self.c.traps[far[n]] = lambda c: None
        self.reg = {}
        self.keys = [[], []]
        self.take()

    def take(self):
        """the writes since the last call; [(frame's keys)]: (bank, channel, F-number and block, its voice's registers)"""
        out = []
        for p, a, v in self.chip.w:
            old = self.reg.get((p, a), 0)
            self.reg[p, a] = v
            if p in "01" and 0xB0 <= a <= 0xB8 and v & 0x20 and not old & 0x20:
                out.append((p, a - 0xB0, (v & 0x1F) << 8 | self.reg.get((p, a - 0x10), 0), self.voice(p, a - 0xB0)))
        self.chip.w.clear()
        return out

    def voice(self, p, c):
        r = lambda q, a: self.reg.get((q, a), 0)
        ch = [c, c + 3] if c < 3 and r("1", 4) >> 3 * int(p) + c & 1 else [c]                    # (a four-operator voice, 104h: two channels')
        return tuple(r(p, b + OPS[x] + d) for x in ch for d in (0, 3) for b in (0x20, 0x40, 0x60, 0x80, 0xE0)) + tuple(r(p, 0xC0 + x) for x in ch) \
            + (r("0", 0xBD), r("0", 8), r("1", 4), r("1", 5), r("w", 0xF8), r("w", 0xF9))

    def play(self, request, frames):
        out = []
        for f in range(frames):
            if f == 0 and request is not None:
                self.m.raw[self.lab["mus_q"]] = request
            self.c.sp = 0xCFC0
            self.c.call(self.lab["opl_tick"])
            out += [(f, *k) for k in self.take()]
        return out


def shut(k):
    """the key's carriers all at TL 3Fh (its last operator's; both of an additive voice): it makes no sound"""
    v = k[4]
    n = 2 if len(v) == 4 * 5 + 2 + 6 else 1
    tl, con = [v[i * 5 + 1] & 0x3F for i in range(2 * n)], [x & 1 for x in v[10 * n:11 * n]]
    if n == 1:
        car = [1, 0] if con[0] else [1]
    else:                                                   # the four algorithms (the application manual's, by the two channels' connection bits)
        car = {(0, 0): [3], (0, 1): [1, 3], (1, 0): [0, 3], (1, 1): [0, 2, 3]}[tuple(con)]
    return all(tl[i] == 0x3F for i in car)


def ways(prefix, frames=360, before=300, only=None, spoil=None):
    """[(way, keys after the start-up, the keys after that way, the first that differs or None, how many are shut)]; spoil(player): a fault put in before the tune"""
    fresh, out = {}, []
    for w in WAYS:
        a, how, gap, b, _ = w
        if only is not None and w not in only:
            continue
        if b not in fresh:
            fresh[b] = Player(prefix).play(b, frames)
        p = Player(prefix)
        p.play(a, before)
        p.play(how, gap)
        if spoil:
            spoil(p)
        got = p.play(b, frames)
        d = next((i for i, (x, y) in enumerate(zip(fresh[b], got)) if x != y), None if len(got) == len(fresh[b]) else min(len(got), len(fresh[b])))
        out.append((w, fresh[b], got, d, sum(map(shut, got))))
    return out


def main(argv):
    bad = 0
    for (a, how, gap, b, name), fresh, got, d, n in ways(argv[0], int(float(argv[1]) * 60) if len(argv) > 1 else 360):
        end = {FADE: "faded", STOP: "stopped", None: "playing on"}[how]
        print(f"{NAMES[b]} {gap:3d} frames after {NAMES[a]} {end:10s} ({name}): {len(got)} keys, "
              + (f"the {d}th differs: {got[d] if d < len(got) else None} / {fresh[d] if d < len(fresh) else None}" if d is not None else "each as after a whole start-up")
              + (f", {n} SHUT" if n else ""))
        bad += d is not None or n > 0
    print("hsnext:", f"{bad} ways differ" if bad else "every tune starts the same whatever came before it")
    return int(bad > 0)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
