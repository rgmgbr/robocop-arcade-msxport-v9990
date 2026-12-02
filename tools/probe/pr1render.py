#!/usr/bin/env python3
"""tools/probe/pr1render.py OUT: PR1's openMSX dumps (tools/probe/pr1run.tcl) as pictures and text. Each NAME.vram's
TEXT2 screen (80 x 24: the names at 0000h, the patterns at 1000h, 6 dots a character) becomes NAME.png (white on
blue, a dot 2 x 4 pixels) and NAME.txt; NAME.vars gives the probe's result code (E03Ch-E03Fh)."""
import pathlib
import struct
import sys
import zlib


def png(path, width, height, rows):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    raw = b"".join(b"\x00" + row for row in rows)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
                     + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main(out):
    for vram_path in sorted(pathlib.Path(out).glob("*.vram")):
        vram = vram_path.read_bytes()
        names, patterns = vram[0:1920], vram[0x1000:0x1800]
        text = "\n".join("".join(chr(c) if 32 <= c < 127 else "." for c in names[r * 80:(r + 1) * 80]).rstrip()
                         for r in range(24))
        vram_path.with_suffix(".txt").write_text(text + "\n")
        fg, bg = bytes((255, 255, 255)), bytes((36, 36, 218))
        rows = []
        for r in range(24):
            for y in range(8):
                line = bytearray()
                for c in range(80):
                    bits = patterns[names[r * 80 + c] * 8 + y]
                    for x in range(6):
                        line += (fg if bits & (0x80 >> x) else bg) * 2
                rows += [bytes(line)] * 4
        png(vram_path.with_suffix(".png"), 960, 768, rows)
        code = int.from_bytes(vram_path.with_suffix(".vars").read_bytes()[60:64], "little")
        print(f"== {vram_path.stem}: result code {code >> 16:04X} {code & 0xFFFF:04X}")
        print(text)


if __name__ == "__main__":
    main(sys.argv[1])
