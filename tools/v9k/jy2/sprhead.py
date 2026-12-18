#!/usr/bin/env python3
"""RoboCop's V9958 sprite blob cut to its head for the V9990 edition (jy2, 2026-12-18).

The V9990 edition draws RoboCop from the arcade's cells (msx/v9k/v9r.asm), never from the blob SPR's patterns. What its
rules read of SPR is the head (tools/msxsprites.py FORMAT; tools/sprblob.py): the compositions' index, the lookups by
frame (SPR_LOOK, SPR_BODY: msx/robosprites.asm robo_frames_comp -> r_comp, which the bullets' logic reads) and the
shots' 18 sprites (SPR_SHOTS: msx/sprinit_far.asm, msx/pvdp.asm x_pv_pics map them at the set-up). The records and the
pool after it are the V9958's alone: their readers (rec_of, pool_src and the like) run from robo_sprites only, which
this edition never calls (tools/stublint.py's DEAD list; the poison build is the proof by running).

The head stays byte for byte at its place in the blob's first bank; the other banks become room.

usage: sprhead.py SPR.bin OUT.bin [--banks N]   (SPR.inc beside SPR.bin, its equates; OUT.inc gets the same text)
--banks N: fail unless the cut frees exactly N banks (the Makefile's room of that size takes their place).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import sprblob                                              # noqa: E402


def head_len(blob: bytes, eq: dict) -> int:
    """The head's length; ValueError if a record or a lookup does not fit the format."""
    n = eq["SPR_COMPS"]
    end = eq["SPR_SHOTS"] + sprblob.ENTRY * sprblob.SPR_NSHOTS
    if not 3 * n <= eq["SPR_LOOK"] < eq["SPR_BODY"] < eq["SPR_SHOTS"] < end <= sprblob.BANK:
        raise ValueError(f"the head's parts are out of order: {eq}")
    for k in range(n):
        bank, off = blob[3 * k], blob[3 * k + 1] | blob[3 * k + 2] << 8
        if bank * sprblob.BANK + off < end:
            raise ValueError(f"composition {k}'s record at {bank}:{off:04X}h lies in the head (to {end:04X}h)")
    bad = sorted({v for v in blob[eq["SPR_LOOK"]:eq["SPR_SHOTS"]] if v >= n and v != 0xFF})
    if bad:
        raise ValueError(f"the lookups name compositions {bad} of {n}")
    return end


def main(argv: list) -> int:
    banks = None
    if "--banks" in argv:
        i = argv.index("--banks")
        banks = int(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    if len(argv) != 3:
        print(__doc__.strip().splitlines()[-3], file=sys.stderr)
        return 2
    src, out = Path(argv[1]), Path(argv[2])
    blob, inc = src.read_bytes(), src.with_suffix(".inc").read_text()
    eq = sprblob.equates(inc)
    try:
        end = head_len(blob, eq)
    except ValueError as e:
        print(f"sprhead.py: {src}: {e}", file=sys.stderr)
        return 1
    freed = (len(blob) + sprblob.BANK - 1) // sprblob.BANK - 1
    if banks is not None and freed != banks:
        print(f"sprhead.py: {src}: {freed} banks past the head's, not {banks} (the Makefile's room)", file=sys.stderr)
        return 1
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(blob[:end])
    out.with_suffix(".inc").write_text(inc)
    print(f"{out}: the head of {src.name}, {end} of {len(blob)} bytes; {freed} banks freed")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
