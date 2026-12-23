#!/usr/bin/env python3
"""mkpat.py GAME GAME2 OUT (oc0, 2026-12-23): what only a set-up reads, made ready for the ends of banks that hold something else, so that whole banks are free for round 8:
- map 1's blob V9P (GAME/v9p.bin, tools/v9k/mkv9game.py) taken apart. Its two layers' patterns (V9_FA_N bytes from bank V9_FA_B on, V9_BA_N from V9_BA_B: GAME/v9k.inc) as ZX0
  streams of 8 KiB each, OUT/v1p0.zx0 to v1p6.zx0 (small enough for the ends of single banks; 16 KiB each would save 97 bytes): msx/v9k/v9zt.asm unpacks them into segments of the
  machine's memory mapper (zt_tp), msx/v9k/v9rset.asm blob_up sends them from there. Its columns (from bank V9_FC_B on), which play reads, plain as they were: OUT/v9pc.bin, a blob of
  its own (V9PC) in the banks they had, so that no byte of the code that reads them changes (V9P_BANK stays, a room: tools/mkrom.py NAME=~N);
- map 2's streams (GAME2/zxtit.bin and zxfar.bin, tools/v9k/m2g/mkv9p2.py) cut anew: they filled the ends of two banks that held little else, the title's last and FAR32's.
  OUT/v2z.bin is the unpacker's image with layer A's stream, as they stood in zxfar.bin; OUT/v2p0.zx0 and v2p1.zx0 are layer B's rows from 16 on, cut where the larger
  of the two is smallest. The set-up's list with them (GAME2/v9zx.inc: OUT/v9zx.inc, msx/v9k/v9rset.asm mp_zl) has as many entries as before: no byte of its bank moves.
Every stream is unpacked again here and held against its bytes. It stops when the layout is not what the code takes: map 1's two sizes in whole blocks of 256 bytes, the first layer
from bank 0, the second from bank 4 at the end of the first, the columns past both; map 2's list with one entry for zxtit.bin and, after it, one for zxfar.bin's second stream."""
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import zx0  # noqa: E402

BANK, SEG = 0x2000, 0x2000
PAT_N = 7                                                                   # (msx/v9k/v9zt.asm ZT_NP)
ROW = 1024                                                                  # a VRAM row of 8 lines' cells (tools/v9k/m2g/mkv9p2.py)
RING = 256                                                                  # map 2's unpacker (msx/v9k/v9unz.asm) looks no further back
TWO = re.compile(r"        db (\d+)\n        dw 0([0-9A-F]{4})h\n        db V9ZT_BANK\n        dw V9ZT_AT .*\n        db \1\n        dw 0([0-9A-F]{4})h\n"
                 r"        db V9ZF_BANK\n        dw V9ZF_AT\+V9ZX_LEN\+(\d+) .*\n")


def layout(inc: str) -> dict:
    """map 1's blob's equates"""
    got = {m[1]: int(m[2]) for m in re.finditer(r"^V9_((?:FA|BA|FC|BC)_[BN]):\s+equ\s+(\d+)", inc, re.M)}
    if len(got) != 8:
        raise ValueError(f"v9k.inc: the patterns' and the columns' places not found ({sorted(got)})")
    return got


def parts(blob: bytes, at: dict) -> tuple[list[bytes], bytes, int]:
    """(the patterns in pieces of half a segment, the columns, the columns' first bank)"""
    end, col = at["BA_B"] * BANK + at["BA_N"], at["FC_B"]
    if at["FA_B"] or at["FA_N"] != at["BA_B"] * BANK or at["FA_N"] & 0xFF or at["BA_N"] & 0xFF or at["BC_B"] != col or end > col * BANK:
        raise ValueError(f"map 1's patterns: not laid out as msx/v9k/v9rset.asm blob_up takes them ({at})")
    if any(blob[end:col * BANK]):
        raise ValueError("map 1's patterns: bytes between them and the columns")
    cut = [blob[i:min(i + SEG, end)] for i in range(0, end, SEG)]
    if len(cut) != PAT_N:
        raise ValueError(f"map 1's patterns: {end} bytes are {len(cut)} pieces, not {PAT_N} (msx/v9k/v9zt.asm zt_tp)")
    return cut, blob[col * BANK:], col


def relist(inc: str, first: int, sizes: list[tuple[int, int]]) -> str:
    """map 2's list with its last two entries for layer B's rows from 16 on, given to V2P0 and V2P1: SIZES, their bytes and their packed bytes"""
    m, va, new = TWO.search(inc), first, ""
    for i, (raw, z) in enumerate(sizes):
        new += f"        db {m[1]}\n        dw 0{va:04X}h\n        db V2P{i}_BANK\n        dw V2P{i}_AT          ; (oc0) layer B's VRAM rows from {va // 1024} on: {raw} B, {z} B packed\n"
        va += raw
    return inc[:m.start()] + new + inc[m.end():]


def packed(a) -> bytes:
    data, far = a
    z = zx0.pack(data, max_offset=far) if far else zx0.pack(data)
    if zx0.unpack(z) != data:
        raise ValueError("a stream does not give its bytes back")
    return z


def main():
    game, game2, out = map(Path, sys.argv[1:4])
    cut, cols, col = parts((game / "v9p.bin").read_bytes(), layout((game / "v9k.inc").read_text()))
    inc, far = (game2 / "v9zx.inc").read_text(), (game2 / "zxfar.bin").read_bytes()
    m, n = TWO.findall(inc), re.search(r"^V9ZX_LEN: equ (\d+)", inc, re.M)
    if len(m) != 1 or not n:
        raise ValueError(f"v9zx.inc: {len(m)} places where V9ZT's stream and V9ZF's second one follow each other")
    second = int(n[1]) + int(m[0][3])                                                           # (where layer B's last rows begin in zxfar.bin)
    rows, first = zx0.unpack((game2 / "zxtit.bin").read_bytes()), int(m[0][1], 16)
    if first + len(rows) != int(m[0][2], 16):
        raise ValueError("map 2's layer B: zxfar.bin's rows do not follow zxtit.bin's")
    rows += zx0.unpack(far[second:])
    cuts = range(ROW * (len(rows) // ROW // 2 - 1), ROW * (len(rows) // ROW // 2 + 3), ROW)     # (whole rows, near the middle)
    out.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(4) as ex:
        got = list(ex.map(packed, [(c, 0) for c in cut] + [(h, RING) for k in cuts for h in (rows[:k], rows[k:])]))
    k, halves = min(((k, got[PAT_N + 2 * i:PAT_N + 2 * i + 2]) for i, k in enumerate(cuts)), key=lambda c: max(map(len, c[1])))
    for i, z in enumerate(got[:PAT_N]):
        (out / f"v1p{i}.zx0").write_bytes(z)
    for i, z in enumerate(halves):
        (out / f"v2p{i}.zx0").write_bytes(z)
    (out / "v2z.bin").write_bytes(far[:second])
    (out / "v9pc.bin").write_bytes(cols)
    (out / "v9zx.inc").write_text(relist(inc, first, [(k, len(halves[0])), (len(rows) - k, len(halves[1]))]))
    print(f"map 1's patterns: {sum(map(len, cut))} bytes packed to {sum(map(len, got[:PAT_N]))} in {PAT_N} streams ({', '.join(str(len(z)) for z in got[:PAT_N])}); its columns, "
          f"{len(cols)} bytes, plain from bank {col} on; map 2's: {second} bytes as they were, {len(rows)} bytes in two streams ({', '.join(str(len(z)) for z in halves)})")


if __name__ == "__main__":
    try:
        main()
    except ValueError as e:
        sys.exit(f"mkpat: {e}")
