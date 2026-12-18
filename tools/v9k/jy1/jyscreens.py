#!/usr/bin/env python3
"""jyscreens.py: a recorder run's screens, frame by frame (section i of step jy1's survey, 2026-12-18).

    jyscreens.py RUN [FROM [TO]]

From rec.txt (tools/v9k/jy1/jyext.lua: a line a frame with the round's state and the sounds), the pictures it saved
(snap/rec: one for every frame that differed from the one before) and rec_text.txt (the text layer's cells as they
changed). A line for each thing that changes: the state ($FF8000's mode, $FFB235, $FFB234, RoboCop's state), a sound, the
picture turned black or no longer, the rows it shows (raster lines, when black bands cover the rest), a text typed (a
row's characters in a run of frames are one line), a text wiped, the picture still for 12 frames or more."""
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jycom as J  # noqa: E402


def char(code):
    if 0x20 <= code < 0x60:
        return chr(code)
    if 0x90 <= code <= 0xA9:
        return chr(code - 0x90 + 97)
    return {0: " ", 0x8B: ""}.get(code, "#")


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    d = J.RUNS / argv[1]
    f0, f1 = (int(argv[2]) if len(argv) > 2 else 0), (int(argv[3]) if len(argv) > 3 else 1 << 30)
    ev = []
    text = {}
    for ln in open(d / "rec_text.txt"):
        if ln[0] == "#":
            continue
        p = ln.split()
        text.setdefault(int(p[0]), []).append((int(p[1]), int(p[2]), [int(x, 16) for x in p[3:]]))
    prev, last, black, band, still = None, None, None, None, None
    wiped = {}
    typed = {}                                  # row -> [first frame, last frame, column, string, palettes]
    shown = {}                                  # row -> [first frame, last frame, string, the palettes in turn]
    recs = [ln.rstrip("\n").split(" ") for ln in open(d / "rec.txt") if ln[0] != "#"]

    def cycle(row):
        a, b, t, pl = shown.pop(row)
        if len(pl) > 2:
            ev.append((a + 1, f"text row {row} \"{t}\" changes its colour {len(pl) - 1} times to {b}: palettes "
                       + ", ".join(map(str, pl[:8])) + (", ..." if len(pl) > 8 else "")))

    def close(row):
        a, b, c, s, pl = typed.pop(row)
        t = s.strip()
        if not t:
            return
        if row in shown and shown[row][2] == t:
            shown[row][1] = b
            shown[row][3] += sorted(pl)
            return
        if row in shown:
            cycle(row)
        shown[row] = [a, b, t, sorted(pl)]
        c += len(s) - len(s.lstrip())
        ev.append((a, f"text row {row} from column {c}: \"{t}\" palette {'/'.join(map(str, sorted(pl)))}"
                   + (f", a character {'a frame' if b - a < len(t) * 1.4 else f'every {(b - a) / max(1, len(t) - 1):.0f} frames'} to {b}"
                      if b - a > 1 else "")))
    for r in recs:
        f, tick, mode, b235, b234, st, snap = int(r[0]), r[1], r[2], r[3], r[4], r[5], r[6]
        snd = r[7] if len(r) > 7 else ""
        if f < f0 or f > f1:
            continue
        state = (mode, b235, b234, st)
        if state != prev:
            ev.append((f, f"state: mode {mode}, $FFB235 {b235}, $FFB234 {b234}, his state {st} (tick {tick})"))
            prev = state
        if snd:
            ev.append((f, "sound " + ", ".join(f"${x.upper()}" for x in snd.split(",") if x)))
        if snap != "=":
            p = d / "snap/rec" / (snap + ".png")
            if not p.exists():
                p = d / "snap/rec" / f"{snap}.png"
            a = np.asarray(Image.open(p).convert("RGB")).max(2) if p.exists() else None
            if still is not None and f - still >= 12:
                ev.append((still, f"the picture still to {f - 1} ({f - still} frames)"))
            still = f
            if a is not None:
                rows = np.nonzero((a > 8).any(1))[0]
                bl = len(rows) == 0
                if bl != black:
                    ev.append((f, "BLACK" if bl else "the picture is back"))
                    black = bl
                b = (0, 0) if bl else (int(rows[0]) + 8, int(rows[-1]) + 8)
                share = float((a <= 8).mean())
                if band is None or abs(b[0] - band[0]) + abs(b[1] - band[1]) > 24 or (bl != (band == (0, 0))):
                    if not bl:
                        ev.append((f, f"lit raster lines {b[0]}-{b[1]}, {100 * share:.0f} % black"))
                    band = b
        for row, col, ws in text.get(f, []):
            s = "".join(char(w & 0xFFF) for w in ws)
            pl = {w >> 12 for w in ws if w & 0xFFF}
            if not s.strip():
                if row in typed and f - typed[row][1] <= 2:
                    continue                    # the cursor's blink
                if row in typed:
                    close(row)
                if len(ws) > 1 and f != int(recs[0][0]):
                    wiped.setdefault(f, []).append(row)
                if row in shown and len(ws) > 4:
                    cycle(row)
                continue
            t = typed.get(row)
            if t and col == t[2] + len(t[3]) and f - t[1] <= 3:
                t[3] += s
                t[1] = f
                t[4] |= pl
            else:
                if t:
                    close(row)
                typed[row] = [f, f, col, s, pl]
        for row in [q for q, t in typed.items() if f - t[1] > 3]:
            close(row)
        last = f
    for row in list(typed):
        close(row)
    for row in list(shown):
        cycle(row)
    for f, rows in wiped.items():
        ev.append((f, "text wiped in rows " + ", ".join(map(str, sorted(set(rows))))))
    if still is not None and last - still >= 12:
        ev.append((still, f"the picture still to the recording's end ({last})"))
    ev.sort(key=lambda e: e[0])
    for f, s in ev:
        print(f, s)


if __name__ == "__main__":
    main(sys.argv)
