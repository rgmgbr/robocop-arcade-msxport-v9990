#!/usr/bin/env python3
"""Round 8's own sound (ocs, docs/V9990_PLAN.md "OCS"). The one that the port's set leaves out: $27, a ceiling laser's beam (obj_18 + $52; msx/fighters.inc ff_laser asks for it), a
rough hum on 159 Hz that stands for 0.70 s and dies away. From the same capture as every other effect (build/mame/sfx: `make sfx`), in the same format, at the same scale and
played by the same slot of msx/sound.asm, with an OPL4 and without.

  python3 -I tools/v9k/ocs/mkr8sfx.py <capture dir> <sfx_tabv.inc> <out dir>

Writes, for mkrom's command line (Makefile):
  <out>/r8s.bin       the sound, 64 zeros after it: what one bank can play, A000h-B7BFh (--fill R8S=...)
  <sfx_tabv.inc>      the effects' table given, in place, with the row $27, empty there (tools/v9k/om4/mkr7sfx.py has just written it)
A sound as tools/msxsfx.py makes it (sound_of: its volume the arcade's level at the effects' scale, priority 1). Of its 0.97 s the first SAMPLES are kept (0.766 s), let
down over the last FADE: what goes begins 10 dB under the hum and falls 1.3 dB more every 10 ms, 0.3 % of the sound's energy."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import numpy as np  # noqa: E402

import msxsfx as m  # noqa: E402

CMD = 0x27
BANK = 0xB7C0 - 0xA000                                          # what the player reads of a bank (msx/sound.asm ps_refill)
SAMPLES = BANK - m.PAD
FADE = 200


def beam(cap):
    """the samples kept, the whole sound, the channels it uses, its volume"""
    t0, t1, used, _ = m.capture(cap)[CMD]
    pcm, clipped, _, vol = m.sound_of(*m.read_wav(cap / "sound.wav"), t0, min(t1, t0 + 4.0))
    if clipped:
        raise SystemExit(f"mkr8sfx: {clipped} samples clipped")
    y = pcm[:SAMPLES].astype(float)
    y[-FADE:] *= np.linspace(1, 0, FADE)
    return np.round(y).astype(np.int8), pcm, used, vol


def main(argv):
    if len(argv) != 4:
        print(__doc__)
        return 1
    cap, tab, out = map(Path, argv[1:])
    out.mkdir(parents=True, exist_ok=True)
    pcm, whole, used, vol = beam(cap)
    data, pri = pcm.tobytes() + bytes(m.PAD), m.priority(CMD, used)
    if len(data) > BANK:
        raise SystemExit(f"mkr8sfx: {len(data)} bytes, a bank plays {BANK}")
    (out / "r8s.bin").write_bytes(data)
    lines = tab.read_text().splitlines()
    at = lines.index("sfx_tab:") + 1 + CMD
    if "mkr8sfx" not in lines[at] and lines[at].split(";")[0].split()[1].split(",")[3:5] != ["0", "0"]:
        raise SystemExit(f"{tab}: row ${CMD:02X} has a sound already")
    lines[at] = (f"        db 0+(R8S_BANK-SFX_BANK)&255,0,0A0h,{len(data) & 255},{len(data) >> 8},{used},{pri},{vol}"
                 f"   ; ${CMD:02X} (round 8's: tools/v9k/ocs/mkr8sfx.py)")
    tab.write_text("\n".join(lines) + "\n")
    print(f"${CMD:02X} (r8s.bin): {len(pcm)} samples, {len(pcm) / m.RATE:.3f} s of {len(whole) / m.RATE:.3f} s, the largest cut away {int(np.abs(whole[SAMPLES:].astype(int)).max(initial=0))} of 127, "
          f"channels {used:07b}, priority {pri}, volume {vol}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
