#!/usr/bin/env python3
"""tools/v9k/m2ts2/ts2_slots.py (m2ts2, 2026-12-14): the sprites' cells and the store in change dumps (m2r_pl's chgN, VRAM
only: no SLOTKEY), for way (ii)'s window (the store's rows under C and D sent after the opening).

For each dump A to B: every sprite of the V9990's table (3FE00h, 125 x 4 bytes, its 4th byte's bit 4 clear: shown) uses
slot = its pattern (30000h + (slot mod 16) x 8 + (slot / 16) x 2048, 16 lines 128 apart, msx/v9k/v9r.asm cu_cpu). Its 16
lines must be one of the map's key cells (GAMEDIR/v9h.bin's key table, GAMEDIR/v9c*.bin, flipped as cell_send flips them:
tools/v9k/m1e/slots.py's cell) or the slot's lines in dump A (the patterns the cache does not manage: the HUD's, the
texts'). A sprite whose lines are one of dump A's store places that is no key's cell (C's or D's pictures there) shows
garbage (a cell copied from the store's rows while C or D lay there); the others are counted (masked cells, the HUD's). And the
store: the keys 0..V9_NSTORE-1 whose place differs from the converter's cell (tools/v9k/v9check.py store_ref, with the cells by blob: map 1's
blobs from GAMEDIR/../game), their
count and lowest key. Prints a line a dump with a bad sprite or a changed store count, and a summary.

Usage: ts2_slots.py DIR GAMEDIR A B"""
import glob
import os
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "m1e"))
from v9check import equates  # noqa: E402


def rows_of(keys, cells, k):
    cid, fl = keys[k] >> 2, keys[k] & 3
    rows = [cells[cid * 128 + 8 * r:cid * 128 + 8 * r + 8] for r in range(16)]
    if fl & 1:
        rows = rows[::-1]
    if fl & 2:
        rows = [bytes(((b >> 4) | ((b & 15) << 4)) for b in r[::-1]) for r in rows]
    return b"".join(rows)


def main(a):
    d, game, n0, n1 = a[0], a[1], int(a[2]), int(a[3])
    E = equates(os.path.join(game, "v9k.inc"))
    head = open(os.path.join(game, "v9h.bin"), "rb").read()
    keys = struct.unpack_from("<%dH" % E["V9_NKEY"], head, E["V9_STK_B"] * 8192)
    # the cells by blob (msx/v9k/v9r.asm cell_send: blob = id / 512): blob b is v9c<b+1>.bin, map 1's (GAMEDIR/../game)
    # or the map's own, each 512 cells of 128 bytes
    cells = b""
    for b in range(16):
        f = [os.path.join(g, f"v9c{b + 1}.bin") for g in (game, os.path.join(os.path.dirname(game), "game"))]
        f = [x for x in f if os.path.exists(x)]
        if not f:
            break
        cells += open(f[0], "rb").read().ljust(65536, b"\0")
    kset = {rows_of(keys, cells, k) for k in range(E["V9_NKEY"])}
    ref = []
    for k in range(E["V9_NSTORE"]):
        row = k // 16
        y = E["V9_ST_Y1"] + 16 * row if row < E["V9_ST_R1"] else 1792 + 16 * (row - E["V9_ST_R1"])
        c = rows_of(keys, cells, k)
        ref.append((y * 128 + (k % 16) * 8, [c[8 * r:8 * r + 8] for r in range(16)]))
    first = None
    tot = totbad = toto = 0
    last = None
    for n in range(n0, n1 + 1):
        p = os.path.join(d, f"c{n:04d}.v9vram")
        if not os.path.exists(p):
            continue
        vram = open(p, "rb").read()
        if first is None:
            first = vram
            # the store's places under C and D in dump A (C's and D's pictures there): a cell copied from them is garbage
            gar = set()
            for k, (ad, rws) in enumerate(ref):
                c = b"".join(vram[ad + 128 * r:ad + 128 * r + 8] for r in range(16))
                if c not in kset:
                    gar.add(c)
        shown, bad, other = 0, [], 0
        for s in range(125):
            y, pat, x, at = vram[0x3FE00 + 4 * s:0x3FE04 + 4 * s]
            if at & 0x10:
                continue
            shown += 1
            base = 0x30000 + (pat % 16) * 8 + (pat // 16) * 2048
            c = b"".join(vram[base + 128 * r:base + 128 * r + 8] for r in range(16))
            c0 = b"".join(first[base + 128 * r:base + 128 * r + 8] for r in range(16))
            if c in gar:
                bad.append(pat)
            elif c not in kset and c != c0:
                other += 1
        sb = [k for k, (ad, rws) in enumerate(ref) if any(vram[ad + 128 * r:ad + 128 * r + 8] != rws[r] for r in range(16))]
        tot += shown
        totbad += len(bad)
        toto += other
        st = (len(sb), sb[0] if sb else -1, sb[-1] if sb else -1)
        if bad or st != last:
            print(f"  dump {n}: shown {shown}, bad {len(bad)} {bad[:8]}; store keys off {st[0]} (keys {st[1]}-{st[2]})")
        last = st
    print(f"{os.path.basename(d)} {n0}-{n1}: sprites shown {tot}, garbage {totbad} (a cell of dump A's store places off"
          f" the keys), other {toto} (neither a key's cell nor dump A's: the masked cells, the HUD's); store keys off at the"
          f" end {last[0]}")
    return 1 if totbad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
