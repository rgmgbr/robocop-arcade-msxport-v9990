#!/usr/bin/env python3
"""mkplaces.py CONV OUT (ot0, 2026-12-23): what a set-up or the front reads, or the few bytes that are read of a blob made for the V9958, cut to pieces for the ends of banks that
hold something else, so that their own banks are free for round 9 and the ending (docs/ROM_BUDGET.md, "ot0"):
- the motorcycle's VDP pictures (CONV/bike.bin, two banks): the code that loaded them still runs in map 1, but its sender to the V9958 only counts here (msx/vdp.asm outi64), so not
  a byte of a picture is read. What it reads is the head of each of the six sections (msx/bikevdp.asm bk_seta, bk_load: 6 bytes and 8 a slab): OUT/bikeh.bin has those alone,
  their bytes as they were (the pictures' places in them too: what the code keeps of them stays the same), and OUT/bikeh_tab.inc the table with their new places (bk_dir;
  a name of its own: z80asm finds CONV's bike_tab.inc first).
It stops when a file is not laid out as the code takes it."""
import re
import sys
from pathlib import Path

BANK = 0x2000
ROW = re.compile(r"^        db (\d+), (\d+), (\d+)(   ; set \d facing \d)$", re.M)


def bike(blob: bytes, inc: str) -> tuple[bytes, str]:
    """(the six sections' heads one after another, bike_tab.inc with bk_dir naming their places in the piece BIKEH)"""
    top, mark, rows = inc.partition("bk_dir:")
    at = [(int(m[1]) * BANK + int(m[2]) + 256 * int(m[3]), m[4]) for m in ROW.finditer(rows)]
    if len(blob) != 2 * BANK or not mark or len(at) != 6 or ROW.sub("", rows).strip().count("\n"):
        raise ValueError(f"the motorcycle: {len(blob)} bytes, {len(at)} sections in bk_dir: not the two banks and the six that msx/bikevdp.asm takes")
    out, lines = b"", []
    for o, what in at:
        n = 6 + 8 * blob[o + 5]                 # (bk_load: its slabs' count in the head's sixth byte)
        if not 0 < blob[o + 5] <= 16 or (blob[o + 1] | blob[o + 2] << 8) != o % BANK + n:
            raise ValueError(f"the motorcycle: the section at {o:04X}h does not begin with its slabs' table, its pictures behind it")
        lines.append(f"        db 0{what}\n        dw BIKEH_AT-08000h+{len(out)}")
        out += blob[o:o + n]
    return out, (top + "bk_dir:                 ; (ot0) per set and facing: 0, its head's offset in the piece BIKEH's bank (tools/v9k/ot0/mkplaces.py: the heads alone,\n"
                 "                        ; the pictures for the V9958 are not in this edition's ROM)\n" + "\n".join(lines) + "\n")


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(__doc__.strip().splitlines()[0], file=sys.stderr)
        return 2
    conv, out = Path(argv[1]), Path(argv[2])
    out.mkdir(parents=True, exist_ok=True)
    try:
        heads, tab = bike((conv / "bike.bin").read_bytes(), (conv / "bike_tab.inc").read_text())
    except ValueError as e:
        print(e, file=sys.stderr)
        return 1
    (out / "bikeh.bin").write_bytes(heads)
    (out / "bikeh_tab.inc").write_text(tab)
    print(f"the motorcycle's heads: {len(heads)} bytes ({out}/bikeh.bin)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
