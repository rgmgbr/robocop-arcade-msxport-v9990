#!/usr/bin/env python3
"""Map 4's two sounds the port's set leaves out (jy5, docs/V9990_PLAN.md "JY5"): $26, the junk slab's bounce and hop ($1D87A, $1D88E),
and $0E, the claws' grip at each change of his struggle ($B18E); from the same capture (build/mame/sfx: `make sfx`), in the same
format, at the same scale and played by the same slot of msx/sound.asm as map 4's other effects, with an OPL4 and without.

  python3 -I tools/v9k/jy5/mkr4sfx.py <capture dir> <sfx_tabv.inc> <out dir> <rom dir>

Writes, for mkrom's command line (Makefile):
  <out>/r4s.bin      two banks (--blobhi R4S=...): $26 from A000h of the first, on into the second, as the player goes on; $0E after it
  <rom>/sfx_tabv.inc  the effects' table given (tools/v9k/bn2/mkbnsfx.py's) with the rows $0E and $26, empty there
A sound as tools/msxsfx.py makes it (sound_of: its length by the -40 dB floor, its volume the arcade's level at the effects' scale,
priority 1). A bank's readable bytes are A000h-B7BFh, then 64 more: the next bank's first ones (msxsfx.py's layout)."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import numpy as np  # noqa: E402

import msxsfx as m  # noqa: E402

def row(cmd, at, n, used, pri, vol):
    bank, at = divmod(at, m.BANK)
    return (f"        db {bank}+(R4S_BANK-SFX_BANK)&255,{at & 255},{0xA0 + (at >> 8)},{n & 255},{n >> 8},"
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
    room = m.BANK_NEW + m.BANK_NEW + m.OVERLAP                  # two banks' readable bytes
    for cmd in (0x0E, 0x26):                                    # ($26 takes what $0E leaves: its last 60 ms, under -30 dB, cut)
        t0, t1, used, _ = spans[cmd]
        pcm, clipped, peak, vol = m.sound_of(x, fs, t0, min(t1, t0 + 4.0))
        most = room - m.PAD - (len(data[0x0E]) if cmd == 0x26 else 0)
        if len(pcm) > most:
            print(f"${cmd:02X}: {len(pcm)} samples cut at {most}, its peak from there on {int(abs(pcm[most:].astype(int)).max())} of 127")
            pcm = pcm[:most].copy()
            pcm[-200:] = np.round(pcm[-200:] * np.linspace(1, 0, 200))
        data[cmd] = pcm.tobytes() + bytes(m.PAD)
        pri = m.priority(cmd, used)
        rows[cmd] = (used, pri, vol)
        print(f"${cmd:02X}: {len(pcm)} samples, {len(pcm) / m.RATE:.3f} s, channels {used:07b}, priority {pri}, peak {peak:.0f}, volume {vol}, "
              f"clipped {clipped}")
    a, b = data[0x26][:m.BANK_NEW], data[0x26][m.BANK_NEW:] + data[0x0E]
    if len(b) > m.BANK_NEW + m.OVERLAP or len(a) < m.BANK_NEW:
        raise SystemExit("mkr4sfx: the second bank is too small, or the first one is not full")
    at = {0x26: 0, 0x0E: m.BANK + len(b) - len(data[0x0E])}
    rows = {c: row(c, at[c], len(data[c]), *rows[c]) for c in rows}
    (out / "r4s.bin").write_bytes((a + b[:m.OVERLAP]).ljust(m.BANK, b"\0") + b.ljust(m.BANK, b"\0"))
    lines = tab.read_text().splitlines()
    first = lines.index("sfx_tab:") + 1
    for cmd, r in rows.items():
        if lines[first + cmd].split(";")[0].split()[1].split(",")[3:5] != ["0", "0"]:
            raise SystemExit(f"{tab}: row ${cmd:02X} has a sound already")
        lines[first + cmd] = r
    lines += ["        if R4S_AT-8000h", '        error "sfx_tabv.inc: blob R4S does not start its bank (Makefile)"', "        endif"]
    (rom / "sfx_tabv.inc").write_text("\n".join(lines) + "\n")
    print(f"{out}/r4s.bin: $26 {len(data[0x26])} bytes, $0E {len(data[0x0E])}, {2 * m.BANK_NEW + m.OVERLAP - len(a) - len(b)} free; "
          f"{rom / 'sfx_tabv.inc'}: two rows")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
