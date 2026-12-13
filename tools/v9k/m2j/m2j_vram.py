#!/usr/bin/env python3
"""tools/v9k/m2j/m2j_vram.py (m2j, 2026-12-13): what a V9990 dump's P1 picture uses of the VRAM, for the van's room.

    m2j_vram.py PREFIX        (a dump of tools/openmsx_game.tcl rg_dump9; tools/v9k/m2j/m2j_lab.tcl kind m2jvr takes
                               one in the arena, 2 s after the van's arrival)

Reads the dump as tools/v9990screen.py does (its loader and openMSX 22's address rules, cited there) and prints, by 8 KiB
block of the 512 KiB: its bytes that are not 0, and who reads it in this state: layer A's or B's patterns named anywhere
in their 64 x 64 rings (7C000h, 7E000h), those named in the window, the sprites' pattern window (R#25) and the table
(3FE00h). A block named by nothing and read by no sprite is free in this state (I: another state may name it; the
build's own map is the proof)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import v9990screen as S  # noqa: E402

BLK = 8192


def main(argv):
    if len(argv) != 2:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    d = S.load(argv[1])
    r = d.regs
    vram = bytes(d.v(a) for a in range(0x80000))
    reads = {}                                         # block -> set of readers

    def mark(lo, hi, who):
        for b in range(lo // BLK, (hi - 1) // BLK + 1):
            reads.setdefault(b, set()).add(who)

    for name, nt, base in (("A", 0x7C000, 0x00000), ("B", 0x7E000, 0x40000)):
        nums = set()
        for e in range(64 * 64):
            a = nt + 2 * e
            nums.add((vram[a] | vram[a + 1] << 8) & 0x1FFF)
        for n in nums:
            p = base + (n // 32) * 1024 + (n % 32) * 4
            mark(p, p + 7 * 128 + 4, name)
        print(f"layer {name}: {len(nums)} patterns named in its ring, numbers {min(nums)}-{max(nums)}; the highest "
              f"pattern row {max(nums) // 32} ends at {base + (max(nums) // 32 + 1) * 1024:05X}h")
    win = ((r[25] & 0x0E) << 14)
    mark(win, win + 0x8000, "sprite patterns")
    mark(0x3FE00, 0x40000, "sprite table")
    used = set()
    for s in range(125):
        a = 0x3FE00 + 4 * s
        used.add(vram[a + 1])
    print(f"sprites: R#25 {r[25]:02X}h, pattern window {win:05X}h-{win + 0x7FFF:05X}h; {len(used)} pattern numbers in "
          "the table")
    print("| block | not 0 | read by |")
    print("|---|---|---|")
    for b in range(0x80000 // BLK):
        nz = sum(1 for x in vram[b * BLK:(b + 1) * BLK] if x)
        who = ", ".join(sorted(reads.get(b, ()))) or "nothing (free here)"
        print(f"| {b * BLK:05X}h | {nz} | {who} |")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
