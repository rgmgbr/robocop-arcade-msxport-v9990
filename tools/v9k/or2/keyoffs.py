#!/usr/bin/env python3
"""OR2 (2026-12-06): the OKI phrases' ends on the OPL4's wave part in a walk's io.txt (tools/v9k/tm3j's trace).

    keyoffs.py IO.TXT SFX_TAB.INC [FROM_S]

Each phrase start (ok_cmd: TL 7Fh + level direct, key off, octave, F-number, the tone 08h+s, TL, key on 68h+s = 80h)
and each end key-off (ok_tick: 50h+s = FFh, then 68h+s = 00h, with no octave write after it) are listed, one line a
phrase: the slot, the command (3Eh + the tone less 384), the key on's and the key off's times, the time between them
against the phrase's own length (sfx_tab's samples less its 64 zeros, at the chip's 7848.8 Hz). A phrase whose slot
starts another before its end is "cut" (the OKI's own rule: a new phrase stops its voice's)."""
import re
import sys

io, tab = sys.argv[1], sys.argv[2]
t_from = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
rows = []
for ln in open(tab):
    m = re.match(r'\s*db\s+([^;]*)', ln)
    if m:
        rows.append([x.strip() for x in m.group(1).split(',') if x.strip()])
length = {c: (int(rows[c][3]) | int(rows[c][4]) << 8) - 64 for c in range(0x3E, 0x50)}
pairs, sel = [], None
for ln in open(io):
    if not ln.startswith("A "):
        continue
    p = ln.split()
    port, d = int(p[5]), p[4]
    if d != "w" or port not in (126, 127):
        continue
    v = int(p[9])
    if port == 126:
        sel = v
    elif sel is not None and sel != 6 and int(p[3]) == 1:
        pairs.append((float(p[1]), sel, v))
on, tone, out, ends, cuts = {}, {}, [], 0, 0
for i, (t, r, v) in enumerate(pairs):
    if t < t_from:
        continue
    if 0x08 <= r <= 0x0B:
        tone[r - 0x08] = v
    elif 0x68 <= r <= 0x6B:
        s = r - 0x68
        nxt = pairs[i + 1][1] if i + 1 < len(pairs) else None
        if v & 0x80:
            on[s] = (t, 0x3E + tone.get(s, 0) - 0x80)
        elif nxt != 0x38 + s and s in on:
            t0, c = on.pop(s)
            exp = length.get(c, 0) / 7848.8
            out.append("slot %d $%02X on %.4f off %.4f after %.3f s (its length %.3f s, off %+.3f s later)"
                       % (s, c, t0, t, t - t0, exp, t - t0 - exp))
            ends += 1
        elif nxt == 0x38 + s and s in on:
            t0, c = on.pop(s)
            if t - t0 < length.get(c, 0) / 7848.8:
                cuts += 1
                out.append("slot %d $%02X on %.4f cut at %.4f by the next phrase on its slot" % (s, c, t0, t))
print("\n".join(out))
lat = [float(x.split("off ")[2].split(" s later")[0]) for x in out if " s later)" in x]
print("phrases ended by their key off: %d; cut by a new phrase on their slot: %d; the key off after the phrase's end: "
      "%.3f to %.3f s" % (ends, cuts, min(lat) if lat else 0, max(lat) if lat else 0))
