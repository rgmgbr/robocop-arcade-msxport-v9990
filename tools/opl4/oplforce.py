#!/usr/bin/env python3
"""oplforce.py ROM OUT VALUE SITE [SITE ...] (TM2B, 2026-12-02): a forced-status test build for openMSX.

Each SITE is LABELS:BANK:BASE:LABEL[+OFFSET]: the instruction at LABEL (+OFFSET) in the labels file LABELS, assembled
at BASE (hex) and stored in the ROM's 8 KiB bank BANK (decimal), must be a status read, `in a,(n)` (DB nn) or
`in a,(c)` (ED 78); it becomes `ld a,VALUE` (3E VALUE, the same two bytes). VALUE FFh stands for an OPL4 whose status
cannot be read (nothing drives C4h), 03h for BUSY and LD that never clear. The game's own status reads carry the
labels op_s2-op_s4, okc2 (msx/opl4/player.asm, oki.asm: the sound bank), okl_s1, okl_s2 (msx/opl4/okiload.asm, FAR16)
and (PW1) op_s1 (msx/opl4/pwdet.asm, FAR16). Never a product ROM: the result is for openMSX's checks only.
"""
import re
import sys


def main():
    if len(sys.argv) < 5:
        sys.exit(__doc__)
    rom = bytearray(open(sys.argv[1], 'rb').read())
    value = int(sys.argv[3], 16)
    for site in sys.argv[4:]:
        labels, bank, base, name = site.split(':')
        off = 0
        if '+' in name:
            name, o = name.split('+')
            off = int(o)
        m = re.search(r'^%s:\s+equ \$([0-9a-fA-F]+)' % re.escape(name), open(labels).read(), re.M)
        if not m:
            sys.exit('%s: no label %s' % (labels, name))
        addr = int(m.group(1), 16) + off
        pos = int(bank) * 8192 + addr - int(base, 16)
        op = bytes(rom[pos:pos + 2])
        if not (op[0] == 0xDB or op == b'\xed\x78'):
            sys.exit('%s at %04X (ROM %06X): %s is not a status read' % (name, addr, pos, op.hex()))
        rom[pos:pos + 2] = bytes([0x3E, value])
        print('%s %04X ROM %06X: %s -> 3e%02x' % (name, addr, pos, op.hex(), value))
    open(sys.argv[2], 'wb').write(rom)


main()
