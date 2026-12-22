#!/usr/bin/env python3
"""The name entry's letter (eq1s, 2026-12-21, docs/HW_OPL4.md, section 7): the arcade's $2D, sent at each letter that the player enters ($1E07A), which the port's
set left out: msx/far15.asm asked for it and its row was empty. From the same capture as every other effect (build/mame/sfx: `make sfx`), in the same
format, at the same scale and played by the same slot of msx/sound.asm, with an OPL4 and without.

  python3 -I tools/v9k/eq1s/mkq15sfx.py <capture dir> <sfx_tabv.inc> <out dir>

Writes, for mkrom's command line (Makefile):
  <out>/q15.bin       the sound at the end of a far bank's playable part (--fartail Q15S=FAR27:..., 3 KiB free there): zeros from B7C0h on
  <sfx_tabv.inc>      the effects' table given, in place, with the row $2D, empty there (tools/v9k/nf5/mkr5sfx.py has just written it)
A sound as tools/msxsfx.py makes it (sound_of: its volume the arcade's level at the effects' scale, priority 1). The arcade's rings for 0.95 s to its
-40 dB: no bank has room for that below B7C0h, so it keeps its first FIT samples (0.39 s, 14 dB down), let down to nothing over the last FADE.
In the arcade the next letter cuts it too: the same voice of the YM2203."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import numpy as np  # noqa: E402

import msxsfx as m  # noqa: E402

CMD = 0x2D
END = m.BANK_NEW                                                # a sound ends here in its bank, its zeros included (B7C0h)
START = 0xB80                                                   # the first byte of FAR27's bank that it takes (its code: 2,907 bytes)
FIT = END - START - m.PAD                                       # 3,072 samples
FADE = int(0.150 * m.RATE)


def letter(cap):
    """the samples, the whole sound's length, the channels it uses, its volume"""
    t0, t1, used, _ = m.capture(cap)[CMD]
    pcm, clipped, _, vol = m.sound_of(*m.read_wav(cap / "sound.wav"), t0, min(t1, t0 + 4.0))
    if clipped:
        raise SystemExit(f"mkq15sfx: {clipped} samples clipped")
    y = pcm[:FIT].astype(float)
    y[-FADE:] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, FADE))
    return np.round(y).astype(np.int8), len(pcm), used, vol


def main(argv):
    if len(argv) != 4:
        print(__doc__)
        return 1
    cap, tab, out = map(Path, argv[1:])
    out.mkdir(parents=True, exist_ok=True)
    pcm, whole, used, vol = letter(cap)
    data = pcm.tobytes() + bytes(m.PAD)
    pri, base = m.priority(CMD, used), "(Q15S_AT+2000h)"
    (out / "q15.bin").write_bytes(data + bytes(m.BANK - END))
    row = (f"        db 0+(Q15S_BANK-SFX_BANK)&255,{base}&255,{base}/256,{len(data) & 255},{len(data) >> 8},{used},{pri},{vol}"
           f"   ; ${CMD:02X} (the name entry's letter: tools/v9k/eq1s/mkq15sfx.py)")
    lines = tab.read_text().splitlines()
    at = lines.index("sfx_tab:") + 1 + CMD
    if "mkq15sfx" not in lines[at] and lines[at].split(";")[0].split()[1].split(",")[3:5] != ["0", "0"]:
        raise SystemExit(f"{tab}: row ${CMD:02X} has a sound already")
    lines[at] = row
    tab.write_text("\n".join(lines) + "\n")
    print(f"${CMD:02X} (q15.bin): {len(pcm)} samples, {len(pcm) / m.RATE:.3f} s of {whole / m.RATE:.3f} s, channels {used:07b}, priority {pri}, volume {vol}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
