#!/usr/bin/env python3
"""The shooting bonus round's sounds for this edition (bn2, docs/V9990_PLAN.md "BN2"): the lock's beep $0C, a hit's burst
$23 and the results' count $2B, which the port's set (tools/msxsfx.py STAGE_CMDS) leaves out, and his gun's $0F in a row
of its own; from the same capture (build/mame/sfx: `make sfx`), in the same format and played by the same slot of
msx/sound.asm, with an OPL4 and without.

  python3 -I tools/v9k/bn2/mkbnsfx.py <capture dir> <conv dir> <out dir>

writes <out>/bnf1.bin ($23: tail of blob SPN) and <out>/bnf2.bin ($0C and $2B: tail of blob S5), for mkrom's --blobtail
V9F1 and V9F2, and <out>/sfx_tabv.inc: <conv>/sfx_tab.inc with four rows changed ($02, $0C, $23, $2B: empty there).

- Each sound as tools/msxsfx.py makes it (its length by the same -40 dB floor), less what lies under 40 Hz: the capture's
  $23 and $2B ride on a slow wander (an amplifier's blocked DC) that would take half of the slot's 8 bits.
- The level: the arcade's balance against the music, which needs tools/msxsfx.py's BALANCE_DB over the other effects' (as
  his gun's shots and the stage clear's jingle there), full scale at most: volume 15.
- The player reads a bank's A000h-B7BFh and then goes on in the next bank: a sound here must end under B7C0h with its 64
  zeros, so the files end with zeros from there on. $23 is cut at FIT samples (0.64 s of its 0.93 s, 16 dB down and
  faded over 40 ms): the longest free run of any bank. In the arcade the gun's next shot cuts it within 35 frames while
  the attack is held.
- The priority: 0 for all four, so that the newer plays, as between equals everywhere: the one slot then gives every
  sound its attack (the arcade plays the beep on another FM voice than the gun and the burst).
- $02 (nothing in the arcade; as $04 for weapon 3's gun) is the bonus round's gun: $0F's own samples at his guns' level;
  $0F stays the enemies' bullet.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import numpy as np  # noqa: E402

import msxsfx as m  # noqa: E402

GUN_ROW = 0x02                   # the round's gun: $0F's samples (msx/far9.asm gb1)
END = m.BANK_NEW                 # a sound ends here in its bank, its zeros included (B7C0h)
SPN_FROM = 0x400                 # the first byte of SPN's bank that bnf1.bin may take (the spawn list's end: 341h)
FIT = END - SPN_FROM - m.PAD     # 4,992 samples
LEVEL = 10 ** (m.BALANCE_DB / 20)
FADE = int(0.040 * m.RATE)


def highpass(seg, fs, lo=30.0, hi=50.0):
    """The segment less its content under 40 Hz (a raised cosine from lo to hi)."""
    pad = fs // 4
    y = np.concatenate([np.zeros(pad), seg, np.zeros(pad)])
    f = np.fft.rfftfreq(len(y), 1 / fs)
    g = np.clip((f - lo) / (hi - lo), 0, 1)
    return np.fft.irfft(np.fft.rfft(y) * (0.5 - 0.5 * np.cos(np.pi * g)), len(y))[pad:pad + len(seg)]


def sound(x, fs, span, most=None):
    """A command's samples at volume 15, and the decibels that full scale took from the arcade's balance."""
    t0, t1 = span[0], min(span[1], span[0] + 4.0)
    seg = highpass(x[int(t0 * fs):int(t1 * fs)], fs)
    loud = np.nonzero(np.abs(seg) > np.abs(seg).max() * 10 ** (m.FLOOR_DB / 20))[0]
    a, b = max(0, loud[0] - int(0.001 * fs)), min(len(seg), loud[-1] + int(0.010 * fs))
    y = m.resample(seg[a:b], fs) * m.GAIN * LEVEL
    whole = len(y)
    if most and whole > most:
        y = y[:most]
        y[-FADE:] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, FADE))
    over = max(1.0, np.abs(y).max() / 127.0)
    return np.clip(np.round(y / over), -127, 127).astype(np.int8), 20 * np.log10(over), whole


def main(argv):
    if len(argv) != 4:
        print(__doc__)
        return 1
    cap, conv, out = map(Path, argv[1:])
    spans = m.capture(cap)
    x, fs = m.read_wav(cap / "sound.wav")
    files = {"V9F1": (0x23,), "V9F2": (0x0C, 0x2B)}
    rows = {}
    for (name, cmds), path in zip(files.items(), ("bnf1.bin", "bnf2.bin")):
        data, at = bytearray(), {}
        for cmd in cmds:
            pcm, over, whole = sound(x, fs, spans[cmd], FIT if cmd == 0x23 else None)
            at[cmd] = (len(data), len(pcm) + m.PAD)
            data += pcm.tobytes() + bytes(m.PAD)
            print(f"${cmd:02X} ({path}): {len(pcm)} samples, {len(pcm) / m.RATE:.3f} s of {whole / m.RATE:.3f} s, channels "
                  f"{spans[cmd][2]:07b}, {-over:.1f} dB from the arcade's balance (full scale)")
        if len(data) > END:
            raise SystemExit(f"{path}: {len(data)} bytes, over a bank's {END}")
        data += bytes(m.BANK - END)                       # (B7C0h-BFFFh: zeros)
        (out / path).write_bytes(data)
        for cmd, (o, n) in at.items():
            rows[cmd] = (f"        db 0+({name}_BANK-SFX_BANK)&255,({name}_AT+{o})&255,({name}_AT+{0x2000 + o})/256,{n & 255},"
                         f"{n >> 8},{spans[cmd][2]},0,15   ; ${cmd:02X} (the bonus round's: tools/v9k/bn2/mkbnsfx.py)")
    lines = (conv / "sfx_tab.inc").read_text().splitlines()
    first = lines.index("sfx_tab:") + 1
    if any(len(ln.split(";")[0].split(",")) != 8 for ln in lines[first:first + 0x30]):
        raise SystemExit("sfx_tab.inc: rows $00-$2F are not one line each")
    f = lines[first + 0x0F].split(";")[0].split()[1].split(",")
    rows[GUN_ROW] = (f"        db {','.join(f[:6])},0,15   ; $02: the bonus round's gun ($0F's samples at his guns' level)")
    for cmd, row in rows.items():
        if lines[first + cmd].split(";")[0].split()[1].split(",")[3:5] != ["0", "0"]:
            raise SystemExit(f"sfx_tab.inc: row ${cmd:02X} has a sound already")
        lines[first + cmd] = row
    lines[0] = "; generated by tools/v9k/bn2/mkbnsfx.py from sfx_tab.inc (tools/msxsfx.py): per command 0-4Fh the bank (from SFX_BANK), the address,"
    (out / "sfx_tabv.inc").write_text("\n".join(lines) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
