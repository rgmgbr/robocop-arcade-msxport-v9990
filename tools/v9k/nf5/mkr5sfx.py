#!/usr/bin/env python3
"""Round 5's two sounds that the port's set leaves out (nf5, docs/V9990_PLAN.md "NF5"): $1B, the crane's chain let out (once a throw),
and $1C, its ball at the lowest point of each pass; both asked by msx/crane.asm. From the same capture as every other effect
(build/mame/sfx: `make sfx`), in the same format, at the same scale and played by the same slot of msx/sound.asm, with an OPL4 and without.

  python3 -I tools/v9k/nf5/mkr5sfx.py <capture dir> <sfx_tabv.inc> <out dir>

Writes, for mkrom's command line (Makefile):
  <out>/r5s.bin       $1C, a bank of its own (--fill R5S=...)
  <out>/r5s1b.bin     $1B, at the end of a far bank's playable part (--fartail V5S=FAR42:...): zeros from B7C0h on
  <sfx_tabv.inc>      the effects' table given, in place, with the rows $1B and $1C, empty there (tools/v9k/jy5/mkr4sfx.py has just written it)
A sound as tools/msxsfx.py makes it (sound_of: its length by the -40 dB floor, its volume the arcade's level at the effects' scale,
priority 1). A bank's playable bytes are A000h-B7BFh; a sound ends with 64 zeros (msxsfx.py's PAD): $1C loses its last 50 ms, under -33 dB."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import numpy as np  # noqa: E402

import msxsfx as m  # noqa: E402

END = m.BANK_NEW                                                # a sound ends here in its bank, its zeros included (B7C0h)
FADE = 200                                                      # samples of a cut sound's fade


def main(argv):
    if len(argv) != 4:
        print(__doc__)
        return 1
    cap, tab, out = map(Path, argv[1:])
    out.mkdir(parents=True, exist_ok=True)
    spans = m.capture(cap)
    x, fs = m.read_wav(cap / "sound.wav")
    rows = {}
    for cmd, name, path in ((0x1B, "V5S", "r5s1b.bin"), (0x1C, "R5S", "r5s.bin")):
        t0, t1, used, _ = spans[cmd]
        pcm, clipped, peak, vol = m.sound_of(x, fs, t0, min(t1, t0 + 4.0))
        most, whole = END - m.PAD, len(pcm)
        if whole > most:
            print(f"${cmd:02X}: {whole} samples cut at {most}, its peak from there on {int(abs(pcm[most:].astype(int)).max())} of 127")
            pcm = pcm[:most].copy()
            pcm[-FADE:] = np.round(pcm[-FADE:] * np.linspace(1, 0, FADE))
        data = pcm.tobytes() + bytes(m.PAD)
        pri = m.priority(cmd, used)
        base = f"({name}_AT+2000h)" if name == "V5S" else "0A000h"
        rows[cmd] = (f"        db 0+({name}_BANK-SFX_BANK)&255,{base}&255,{base}/256,{len(data) & 255},{len(data) >> 8},"
                     f"{used},{pri},{vol}   ; ${cmd:02X} (round 5's: tools/v9k/nf5/mkr5sfx.py)")
        (out / path).write_bytes(data + bytes(m.BANK - END) if name == "V5S" else data)
        print(f"${cmd:02X} ({path}): {len(pcm)} samples, {len(pcm) / m.RATE:.3f} s of {whole / m.RATE:.3f} s, channels {used:07b}, "
              f"priority {pri}, peak {peak:.0f}, volume {vol}, clipped {clipped}")
    lines = tab.read_text().splitlines()
    first = lines.index("sfx_tab:") + 1
    for cmd, r in rows.items():
        old = lines[first + cmd]
        if "mkr5sfx" not in old and old.split(";")[0].split()[1].split(",")[3:5] != ["0", "0"]:
            raise SystemExit(f"{tab}: row ${cmd:02X} has a sound already")
        lines[first + cmd] = r
    tab.write_text("\n".join(lines) + "\n")
    print(f"{tab}: two rows")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
