#!/usr/bin/env python3
"""Map 4's two sounds the port's set leaves out (jy5, docs/V9990_PLAN.md "JY5"): $26, the junk slab's bounce and hop ($1D87A, $1D88E),
and $0E, the claws' grip at each change of his struggle ($B18E); from the same capture (build/mame/sfx: `make sfx`), in the same
format, at the same scale and played by the same slot of msx/sound.asm as map 4's other effects, with an OPL4 and without.

  python3 -I tools/v9k/jy5/mkr4sfx.py <capture dir> <sfx_tabv.inc> <out dir> <rom dir>

Writes, for mkrom's command line (Makefile):
  <out>/r4s1.bin   $26's first part, to its bank's B7BFh (--blobtail R4S1=RTX:...: the end of blob RTX's last bank)
  <out>/r4s2.bin   its rest, from A000h of the next bank (--blobhi R4S2=... straight after RTX: the player goes on in the next bank)
  <out>/r4s3.bin   $0E (--blobtail R4S3=S3:...)
  <rom>/sfx_tabv.inc  the effects' table given (tools/v9k/bn2/mkbnsfx.py's) with the rows $0E and $26, empty there
A sound as tools/msxsfx.py makes it (sound_of: its length by the -40 dB floor, its volume the arcade's level at the effects' scale,
priority 1). A bank's readable bytes are A000h-B7BFh, then 64 more: the next bank's first ones (msxsfx.py's layout)."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import numpy as np  # noqa: E402

import msxsfx as m  # noqa: E402

R4S1 = 0x17C0 - 0x0C7F - 0x100   # $26's bytes in the first bank: RTX's last bank holds 0C7Fh bytes (256 more left to it)


def row(cmd, name, at, n, used, pri, vol):
    return (f"        db 0+({name}_BANK-SFX_BANK)&255,({name}_AT+{at})&255,({name}_AT+{0x2000 + at})/256,{n & 255},{n >> 8},"
            f"{used},{pri},{vol}   ; ${cmd:02X} (map 4's: tools/v9k/jy5/mkr4sfx.py)")


def main(argv):
    if len(argv) != 5:
        print(__doc__)
        return 1
    cap, tab, out, rom = map(Path, argv[1:])
    out.mkdir(parents=True, exist_ok=True)
    spans = m.capture(cap)
    x, fs = m.read_wav(cap / "sound.wav")
    rows, data = {}, {}
    for cmd in (0x26, 0x0E):
        t0, t1, used, _ = spans[cmd]
        pcm, clipped, peak, vol = m.sound_of(x, fs, t0, min(t1, t0 + 4.0))
        most = (R4S1 if cmd == 0x26 else 0) + m.BANK_NEW - m.PAD
        if len(pcm) > most:             # ($26: 24 ms too long for the two places, its last ones at -40 dB)
            print(f"${cmd:02X}: {len(pcm)} samples cut at {most}, its peak from there on {int(abs(pcm[most:].astype(int)).max())} of 127")
            pcm = pcm[:most].copy()
            pcm[-80:] = np.round(pcm[-80:] * np.linspace(1, 0, 80))
        data[cmd] = pcm.tobytes() + bytes(m.PAD)
        pri = m.priority(cmd, used)
        rows[cmd] = row(cmd, "R4S1" if cmd == 0x26 else "R4S3", 0, len(data[cmd]), used, pri, vol)
        print(f"${cmd:02X}: {len(pcm)} samples, {len(pcm) / m.RATE:.3f} s, channels {used:07b}, priority {pri}, peak {peak:.0f}, volume {vol}, "
              f"clipped {clipped}")
    zeros = bytes(m.BANK - m.PAGE)
    a, b = data[0x26][:R4S1], data[0x26][R4S1:]
    if len(b) > m.BANK_NEW or len(data[0x0E]) > m.BANK_NEW:
        raise SystemExit("mkr4sfx: a part is longer than a bank")
    (out / "r4s1.bin").write_bytes(a + b[:m.OVERLAP].ljust(m.OVERLAP, b"\0") + zeros)
    (out / "r4s2.bin").write_bytes(b.ljust(m.BANK, b"\0"))
    (out / "r4s3.bin").write_bytes(data[0x0E] + bytes(m.OVERLAP) + zeros)
    lines = tab.read_text().splitlines()
    first = lines.index("sfx_tab:") + 1
    for cmd, r in rows.items():
        if lines[first + cmd].split(";")[0].split()[1].split(",")[3:5] != ["0", "0"]:
            raise SystemExit(f"{tab}: row ${cmd:02X} has a sound already")
        lines[first + cmd] = r
    lines += ["        if R4S2_BANK-R4S1_BANK-1", '        error "sfx_tabv.inc: $26\'s second part is not in the bank after its first (Makefile)"',
              "        endif"]
    (rom / "sfx_tabv.inc").write_text("\n".join(lines) + "\n")
    print(f"{out}: r4s1.bin {len(a)} bytes of $26, r4s2.bin {len(b)}; r4s3.bin {len(data[0x0E])}; {rom / 'sfx_tabv.inc'}: two rows")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
