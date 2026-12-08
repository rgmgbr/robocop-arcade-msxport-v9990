#!/usr/bin/env python3
"""tools/v9k/pr5b/p5bid.py (PR5b, 2026-12-08): probe 5B's build ID (the review's N10) from its ROM.

usage: p5bid.py ROM LABELS
The ID is the CRC-16 (CCITT: x^16 + x^12 + x^5 + 1, from FFFFh, no reflection: "123456789" gives 29B1h) of the program's
bytes, P5J to p5_iend, as msx/probe5/p5_tb.asm p5_crc computes it at the start, before any of them changes. In the ROM
they are FAR33's bank (FAR33_BANK) from p5_img to its end, then P5X_BANK's from its start (msx/probe5/p5.asm, mkrom
--farx). LABELS: the probe's assembly labels (build/rom/game_v9k_test36_probe5.far33.labels). Prints the ID as the
summary shows it ("BUILD xxxxH").
"""
import sys
from pathlib import Path

BANK = 8192


def crc16(data, crc=0xFFFF):
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if crc & 0x8000 else (crc << 1) & 0xFFFF
    return crc


def labels(path):
    out = {}
    for line in Path(path).read_text().splitlines():
        name, _, val = line.partition(":")
        val = val.strip()
        if val.startswith("equ $"):
            out[name.strip()] = int(val[5:], 16)
    return out


def program(rom, lab):
    n = lab["p5_iend"] - lab["P5J"]
    first = rom[lab["FAR33_BANK"] * BANK + (lab["p5_img"] - lab["FAR_AT"]):(lab["FAR33_BANK"] + 1) * BANK]
    data = first[:n]
    if len(data) < n:
        data += rom[lab["P5X_BANK"] * BANK:lab["P5X_BANK"] * BANK + n - len(data)]
    return data


def main(argv):
    if len(argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    assert crc16(b"123456789") == 0x29B1
    rom, lab = Path(argv[1]).read_bytes(), labels(argv[2])
    data = program(rom, lab)
    print(f"BUILD {crc16(data):04X}H ({len(data)} bytes, P5J-p5_iend)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
