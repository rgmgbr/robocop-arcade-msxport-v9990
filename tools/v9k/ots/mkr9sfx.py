#!/usr/bin/env python3
"""Round 9's own sounds (ots, docs/V9990_PLAN.md "OTS"), the last two that the port's set left out: $21, ED-209's missile going up (obj_26 + $56; msx/ed25.asm m26_one asks for it), a
hiss that falls for half a second, and $4B, the voice that says his name in the talk (talk_type + $12A), which tools/msxsfx.py had cut out already (sfx_m7.bin) but no bank of this edition held.
From the same capture as every other effect (build/mame/sfx: `make sfx`), in the same format, at the same scale and played by the same slot of msx/sound.asm; with an OPL4 the voice is
one of its phrases (msx/opl4/okiload.asm loads it from here).

  python3 -I tools/v9k/ots/mkr9sfx.py <capture dir> <sfx_tabv.inc> <out dir>

Writes, for mkrom's command line (Makefile):
  <out>/r9s.bin       both, one behind the other, 64 zeros after each: $21 begins at the end of what is played of the last bank of round 9's map, ROOM bytes there, and goes on in the bank
                      behind it, which $4B fills up (--behind R9S=M7:...)
  <sfx_tabv.inc>      the effects' table given, in place, with the rows $21, empty there, and $4B, whose bank was a stub (tools/v9k/ocs/mkr8sfx.py has just written it)
Sounds as tools/msxsfx.py makes them (sound_of: the volume the arcade's level at the effects' scale). $4B is whole. Of the 0.53 s of $21 the first 0.44 are kept, all that is left of the bank,
let down over the last FADE: it ends 10 dB under its start, and what goes has 3 % of its energy. In the arcade the next sound on the same voice of the YM2203 cuts every third one sooner."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import numpy as np  # noqa: E402

import msxsfx as m  # noqa: E402

UP, NAME = 0x21, 0x4B
BANK = m.BANK_NEW                                               # what the player reads of a bank (msx/sound.asm ps_refill, pr_bank)
ROOM = 2 * m.BANK - (m.BANK - BANK) - 12441                     # what round 9's list and grid (blob M7) leave of it in their second bank: 1,831 bytes
FADE = 200


def sound(cap, wav, cmd):
    """the whole sound, the channels it uses, its priority, its volume"""
    t0, t1, used, _ = cap[cmd]
    pcm, clipped, _, vol = m.sound_of(*wav, t0, min(t1, t0 + 4.0), m.CLIP.get(cmd, 0.0))
    if clipped:
        raise SystemExit(f"mkr9sfx: ${cmd:02X}: {clipped} samples clipped")
    return pcm, used, m.priority(cmd, used), vol


def both(folder):
    """(the file's bytes, {command: (the first byte's place in it, bytes, channels, priority, volume)}, the whole $21)"""
    cap, wav = m.capture(folder), m.read_wav(folder / "sound.wav")
    name, *n = sound(cap, wav, NAME)
    up, *u = sound(cap, wav, UP)
    k = ROOM + BANK - len(name) - 2 * m.PAD
    y = up[:k].astype(float)
    y[-FADE:] *= np.linspace(1, 0, FADE)
    a, b = np.round(y).astype(np.int8).tobytes() + bytes(m.PAD), name.tobytes() + bytes(m.PAD)
    return a + b, {UP: (0, len(a), *u), NAME: (len(a), len(b), *n)}, up


def main(argv):
    if len(argv) != 4:
        print(__doc__)
        return 1
    folder, tab, out = map(Path, argv[1:])
    out.mkdir(parents=True, exist_ok=True)
    data, at, up = both(folder)
    if len(data) != ROOM + BANK or at[NAME][0] < ROOM:
        raise SystemExit(f"mkr9sfx: {len(data)} bytes, {at}: not the end of one bank and a whole one")
    (out / "r9s.bin").write_bytes(data)
    lines = tab.read_text().splitlines()
    row = {UP: lines.index("sfx_tab:") + 1 + UP, NAME: next(i for i, v in enumerate(lines) if f"; ${NAME:02X} (map 7" in v or f"; ${NAME:02X} (round 9" in v)}
    was = lines[row[UP]]
    if "mkr9sfx" not in was and was.split(";")[0].split()[1].split(",")[3:5] != ["0", "0"]:
        raise SystemExit(f"{tab}: row ${UP:02X} has a sound already")
    for c, (o, n, used, pri, vol) in at.items():
        place = "0+(R9S_BANK-SFX_BANK)&255,(R9S_AT+2000h)&255,(R9S_AT+2000h)/256" if not o else f"1+(R9S_BANK-SFX_BANK)&255,{o - ROOM & 255},{0xA0 + (o - ROOM >> 8)}"
        lines[row[c]] = f"        db {place},{n & 255},{n >> 8},{used},{pri},{vol}   ; ${c:02X} (round 9's: tools/v9k/ots/mkr9sfx.py)"
        whole = len(up) if c == UP else n - m.PAD
        print(f"${c:02X} (r9s.bin + {o}): {n - m.PAD} samples, {(n - m.PAD) / m.RATE:.3f} s of {whole / m.RATE:.3f} s, channels {used:07b}, priority {pri}, volume {vol}")
    tab.write_text("\n".join(lines) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
