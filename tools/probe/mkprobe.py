#!/usr/bin/env python3
"""tools/probe/mkprobe.py BUILDDIR ROM: PR1's probe ROM from z80asm's output in BUILDDIR (probe.bin, the loader with
probe_ram.bin inside): the RAM code at most 8 KiB (C000h-DFFFh), the ROM padded with FFh to 16 KiB; prints the sizes
and the ROM's SHA-256."""
import hashlib
import pathlib
import sys

build, rom = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
code = (build / "probe_ram.bin").read_bytes()
image = (build / "probe.bin").read_bytes()
assert len(code) <= 8192, f"the RAM code is {len(code)} bytes, over C000h-DFFFh"
assert len(image) <= 16384, f"the ROM is {len(image)} bytes, over 16 KiB"
data = image + bytes([255]) * (16384 - len(image))
rom.write_bytes(data)
print(f"code {len(code)} bytes, ROM {len(image)} of 16384; {rom.name} sha256 {hashlib.sha256(data).hexdigest()}")
