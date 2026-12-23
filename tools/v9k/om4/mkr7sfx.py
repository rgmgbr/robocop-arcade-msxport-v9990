#!/usr/bin/env python3
"""Round 7's sound that the port's set leaves out (om4s, docs/V9990_PLAN.md "OM4S"): $29, a floor spike coming up ($1777A; msx/fighters.inc fsp_step asks for it), a
hiss that climbs for 0.82 s and dies away. From the same capture as every other effect (build/mame/sfx: `make sfx`), in the same format, at the same scale and
played by the same slot of msx/sound.asm, with an OPL4 and without.

  python3 -I tools/v9k/om4/mkr7sfx.py <capture dir> <sfx_tabv.inc> <out dir>

Writes, for mkrom's command line (Makefile):
  <out>/r7s.bin       the sound, 64 zeros after it (--span V7S=FAR46:...: over the end of one bank's playable part and the empty start of the next)
  <sfx_tabv.inc>      the effects' table given, in place, with the row $29, empty there (tools/v9k/eq1s/mkq15sfx.py has just written it)
A sound as tools/msxsfx.py makes it (sound_of: its volume the arcade's level at the effects' scale, priority 1). Of its 1.09 s the first SAMPLES are kept (0.876 s), let
down over the last FADE: what goes is under -34 dB, the hiss itself stands at -23. In the arcade half of them are cut within 0.28 s, by the next spike or a shot on
the same voice of the YM2203; one in five rings to its end."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import numpy as np  # noqa: E402

import msxsfx as m  # noqa: E402

CMD = 0x29
SAMPLES = 3008 + 3931 - m.PAD                                   # AC00h-B7BFh of a bank and what the next one has empty at its start
FADE = 200


def spike(cap):
    """the samples, the whole sound's length, the largest of those cut away, the channels it uses, its volume"""
    t0, t1, used, _ = m.capture(cap)[CMD]
    pcm, clipped, _, vol = m.sound_of(*m.read_wav(cap / "sound.wav"), t0, min(t1, t0 + 4.0))
    if clipped:
        raise SystemExit(f"mkr7sfx: {clipped} samples clipped")
    y = pcm[:SAMPLES].astype(float)
    y[-FADE:] *= np.linspace(1, 0, FADE)
    return np.round(y).astype(np.int8), len(pcm), int(np.abs(pcm[SAMPLES:].astype(int)).max(initial=0)), used, vol


def main(argv):
    if len(argv) != 4:
        print(__doc__)
        return 1
    cap, tab, out = map(Path, argv[1:])
    out.mkdir(parents=True, exist_ok=True)
    pcm, whole, cut, used, vol = spike(cap)
    data, pri = pcm.tobytes() + bytes(m.PAD), m.priority(CMD, used)
    (out / "r7s.bin").write_bytes(data)
    base = "(V7S_AT+2000h)"
    row = (f"        db 0+(V7S_BANK-SFX_BANK)&255,{base}&255,{base}/256,{len(data) & 255},{len(data) >> 8},{used},{pri},{vol}"
           f"   ; ${CMD:02X} (round 7's: tools/v9k/om4/mkr7sfx.py)")
    lines = tab.read_text().splitlines()
    at = lines.index("sfx_tab:") + 1 + CMD
    if "mkr7sfx" not in lines[at] and lines[at].split(";")[0].split()[1].split(",")[3:5] != ["0", "0"]:
        raise SystemExit(f"{tab}: row ${CMD:02X} has a sound already")
    lines[at] = row
    tab.write_text("\n".join(lines) + "\n")
    print(f"${CMD:02X} (r7s.bin): {len(pcm)} samples, {len(pcm) / m.RATE:.3f} s of {whole / m.RATE:.3f} s, the largest cut away {cut} of 127, channels {used:07b}, priority {pri}, volume {vol}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
