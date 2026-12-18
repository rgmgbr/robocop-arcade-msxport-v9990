#!/usr/bin/env python3
"""tools/v9k/m2brw/regscan.py (m2brw, 2026-12-17): z80asm's silent register-prefix miscompile, line by line.

    regscan.py FILE...

z80asm (Homebrew's, as the Makefile runs it) reads an 8-bit operand that begins with a register's letter and an
underscore (E_SH/256, h_x, ...) as that register and drops the rest without a word: "ld a,E_SH/256" is "ld a,e" (7Bh).
One line a hit: file, line number and the instruction. Parentheses (memory operands) and 16-bit loads are safe."""
import re
import sys

OPS = r"(?:ld\s+(?:[abcdehl]|\(hl\)|\(i[xy][^)]*\))\s*,|(?:add|adc|sbc)\s+a\s*,|(?:sub|and|or|xor|cp)\s+)"
RX = re.compile(r"^\s*(?:[A-Za-z_][\w]*:)?\s*" + OPS + r"\s*([+\-~(]*)\s*([A-Za-z_]\w*)", re.I)
REG = re.compile(r"^(?:[abcdehlir])_", re.I)


def main(argv):
    hits = 0
    for f in argv[1:]:
        for i, line in enumerate(open(f, encoding="latin-1"), 1):
            code = line.split(";", 1)[0]
            m = RX.match(code)
            if not m:
                continue
            pre, tok = m.group(1), m.group(2)
            if pre:          # "+E_SH" or "(E_SH)": an expression or a memory operand, read right
                continue
            if REG.match(tok):
                hits += 1
                print(f"{f}:{i}: {code.strip()}")
    print(f"{hits} hit(s)")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
