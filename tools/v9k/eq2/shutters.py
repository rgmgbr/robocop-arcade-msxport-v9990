#!/usr/bin/env python3
"""Every closing and every opening of a film (tools/v9k/eq2/eyes.tcl) by itself (eq2v, 2026-12-22): the picture goes by black lines, and comes by them; the lines must be black.

    shutters.py RUN...          a line a closing or an opening; "WRONG" where more than 100 dots of a picture are neither black nor what stands there

- a closing (from the last picture before its black lines come to the display-off): between two pictures a dot turns black or stays as it is;
- an opening (from the display-on to the picture without its black lines): a dot is black or what the opening's last picture has there (READY? stands on the black before it: left out).
A dot counts when the next picture has it so too, and the picture before the last has not: the film draws a frame from the memory at its first line, and what is written ahead of the beam in that frame (a line's sprites after its
scenery in round 2's openings, the rows of the closing's names in its van's fight) is not in it yet.

look.py's kinds are flashes, jumps and things that are not the map's: a colour that is wrong all the time it is shown is none of them. The builds between two test ROMs had round 5's closing on the roof with bright pink in
place of black on its lowest 16 lines, and only two films laid beside each other showed it (beside.py); this check finds it in one film."""
import sys
from collections import Counter, deque
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parent)]
from film import Film  # noqa: E402
from look import place  # noqa: E402

LIMIT = 100                                 # dots of one picture
READY = (96, 72, 160, 100)                  # READY?'s place: x0, y0, x1, y1


def black(p):
    """how many of a picture's lines are black from end to end"""
    return int((~(p != 0).any(1)).sum())


def seen(new, bad):
    """the dots in BAD: how many, their box, their commonest colours"""
    ys, xs = np.nonzero(bad)
    return dict(dots=len(ys), box=(int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1), colours=Counter(new[bad].tolist()).most_common(3))


def closing(l):
    """l: the last pictures (time, dots) before a display-off. None: no closing; else (from, to, the worst picture's time or None, what)"""
    if len(l) < 4:
        return None
    n = [black(p) for _, p in l]
    k = max(i for i, b in enumerate(n) if b <= min(n) + 3)
    if n[-1] - n[k] < 100 or len(l) - k < 4:
        return None
    worst = (0, None, None)
    for (_, b), (_, a), (t, p), (_, z) in zip(l[max(k - 1, 0):] if k else l[:1] + l, l[k:], l[k + 1:], l[k + 2:] + l[-1:]):
        bad = (p != a) & (p != b) & (p != 0) & (p == z)
        if bad.sum() > worst[0]:
            worst = (int(bad.sum()), t, seen(p, bad))
    return l[k][0], l[-1][0], worst[1], worst[2]


def opening(l):
    """l: the first pictures after a display-on; as closing()"""
    if len(l) < 4:
        return None
    n = [black(p) for _, p in l]
    k = next(i for i, b in enumerate(n) if b <= min(n) + 3)
    if n[0] - n[k] < 100 or k < 4:
        return None
    end, worst = l[k][1], (0, None, None)
    x0, y0, x1, y1 = READY
    for (t, p), (_, z) in zip(l[:k], l[1:]):
        bad = (p != 0) & (p != end) & (p == z)
        if n[0] < 205:                      # (READY? on the black: the round's opening)
            bad[y0:y1, x0:x1] = False
        if bad.sum() > worst[0]:
            worst = (int(bad.sum()), t, seen(p, bad))
    return l[0][0], l[k][0], worst[1], worst[2]


def shutters(pictures):
    """pictures: (time, the display on, the round, the dots) in order, a picture that stands once; yields (kind, round, closing()'s or opening()'s)"""
    first, last, on, t_on, name = [], deque(), False, 0.0, ""
    for t, lit, at, p in pictures:
        if on and not lit:
            for kind, r in (("opening", opening(first)), ("closing", closing(list(last)))):
                if r:
                    yield kind, name, r
        if lit:
            if not on:
                first, last, t_on, name = [], deque(), t, at
            if t < t_on + 2.4:
                first.append((t, p))
            last.append((t, p))
            while last[0][0] < t - 1.8 and len(last) > 2:
                last.popleft()
        on = lit


def pictures(run):
    on = None
    for fr in Film(Path(run) / "ey.bin").frames(amid=False):
        if fr.on != on or fr.on and fr.fresh:
            p = fr.rgb.copy()
            p[:9, :25] = 0                  # (the test's number)
            yield fr.t, fr.on, place(fr.s), p
        on = fr.on


def main(argv):
    wrong = 0
    for run in argv:
        print(run)
        for kind, at, (t0, t1, t, w) in shutters(pictures(run)):
            if at == "front" or at == "bonus":              # (the front's pages fade; the bonus round has no black lines)
                continue
            bad = w is not None and w["dots"] > LIMIT
            wrong += bad
            print(f"  round {at}, {kind} {t0:.2f}-{t1:.2f} s: " + ("only black" if w is None else f"{'WRONG: ' if bad else ''}{w['dots']} dots at {t:.3f} s in {w['box']}: " + ", ".join(
                "(%d,%d,%d) %d" % (c >> 10, c >> 5 & 31, c & 31, n) for c, n in w["colours"])))
        sys.stdout.flush()
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
