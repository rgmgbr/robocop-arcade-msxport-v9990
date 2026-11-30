#!/usr/bin/env python3
"""Builds the V9990 bench's test ROM (K0, 2026-11-30): `make v9k`.

    mkv9test.py ASM OUTDIR

- encodes tools/v9k/v9scene.py into OUTDIR/v9data.inc (the uploads, the registers, the palette, the sprite
  tables, the B1 rows), from the V9990 programmer's manual's layouts ([PM]: "Pattern display function", "Sprite
  attribute table", R#13-R#27, "Access of palette"; docs/V9990_PLAN.md's ledger);
- assembles ASM (msx/v9k/v9test.asm) with the data into OUTDIR/game_v9test.rom: a 2 MiB Konami SCC ROM, as the
  edition's (its code and data in banks 0-3, the rest FFh), with OUTDIR/game_v9test.labels;
- writes OUTDIR/game_v9test.frames (the frames the gate dumps: tools/gate/v9k.tcl) and OUTDIR/v9test.json (each
  dumped frame's scene, for tests/test_v9990screen.py).
"""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v9scene as S  # noqa: E402

ROM_SIZE = 2 * 1024 * 1024
NAME_A, NAME_B = 0x7C000, 0x7E000       # P1's name tables ([PM] P1 VRAM map)
PAT_A, PAT_B = 0x00000, 0x40000         # P1's pattern areas
SPRITE_WINDOW = 0x30000                 # R#25 = 0Ch: SGBA17-15 = 110b (the window holds 256 cells)
SAT = 0x3FE00
# The frames (the ROM's own count, msx/v9k/v9test.asm frame): 1 after scene 1's uploads, then each scene's.
SC1_N, SC2_N, TIMING_N, SC2B_N, SC3_N = 40, 40, 5, 10, 40


def frame_plan():
    """{frame: scene} for the dumps: two frames in a row in each scene (a picture must hold), and scene 2 again
    after the timings (they must leave the picture as it was)."""
    s1 = 2                                  # frame 1: scene 1's uploads end (display off)
    s2 = s1 + SC1_N
    s2b = s2 + SC2_N + TIMING_N
    s3 = s2b + SC2B_N + 1                   # one frame for B1's drawing (display off)
    return {s1 + 18: 1, s1 + 19: 1, s2 + 18: 2, s2 + 19: 2, s2b + 8: 2, s3 + 17: 3, s3 + 18: 3}


def pack4(pixels):
    """Two pixels a byte, the left one in the high nibble ([PM]: P1 and B1 at 4 bits a pixel)."""
    return [(pixels[i] << 4) | pixels[i + 1] for i in range(0, len(pixels), 2)]


def pattern_runs(cell):
    """An 8x8 pattern: 8 runs of 4 bytes, 128 bytes apart (P1's 256-dot-wide pattern bitmap)."""
    return [b for row in cell for b in pack4(row)]


def pattern_addr(base, p):
    return base + (p // 32) * 1024 + (p % 32) * 4


def cell_addr(n):
    """A sprite cell: 16 runs of 8 bytes, 128 bytes apart; 16 cells a 2 KB row of the window."""
    return SPRITE_WINDOW + (n // 16) * 2048 + (n % 16) * 8


def name_table(fn):
    out = []
    for row in range(64):
        for col in range(64):
            p = fn(col, row)
            out += [p & 0xFF, p >> 8]          # the low byte first
    return out


def sat(sprites):
    out = []
    for x, y, pat, bank, back, off in sprites:
        out += [y, pat, x & 0xFF, (bank << 6) | (back << 5) | (off << 4) | ((x >> 8) & 3)]
    assert len(out) == 500
    return out


def regs(scene, display):
    """R#6-R#28 as a run for v9_regs (first register, count, bytes)."""
    r = [0] * 29
    if scene["mode"] == "P1":
        r[6] = 0x05                             # P1: DSPM 0, DCKM 0, XIMM 1 (512), CLRM 1 (4 bpp)
        r[8] = (0x80 if display else 0) | 0x02  # DISP, sprites on, VRAM 512 KB
        r[13] = (scene["bank_b"] << 2) | scene["bank_a"]
        ax, ay = scene["scroll_a"]
        bx, by = scene["scroll_b"]
        r[17], r[18], r[19], r[20] = ay & 0xFF, (ay >> 8) & 0x1F, ax & 7, ax >> 3
        r[21], r[22], r[23], r[24] = by & 0xFF, (by >> 8) & 1, bx & 7, bx >> 3
        r[25] = SPRITE_WINDOW >> 14
        r[27] = (scene["pry"] << 2) | scene["prx"]
    else:
        r[6] = 0x81                             # B1: DSPM 2, DCKM 0, XIMM 0 (256), CLRM 1 (4 bpp)
        r[8] = (0x80 if display else 0) | 0x40 | 0x02   # SPD: no cursors
        r[13] = scene["bank"] << 2              # BP4: PLTO5-4 pick the bank
    r[15] = scene["backdrop"]
    return [6, 23] + r[6:29]


def db(label, data):
    lines = [f"{label}:"] if label else []
    for i in range(0, len(data), 16):
        lines.append("        db " + ",".join(f"0{b:02X}h" for b in data[i:i + 16]))
    return lines


def build(asm_path, out):
    os.makedirs(out, exist_ok=True)
    L = ["", "; --- build/v9k/v9data.inc: tools/v9k/mkv9test.py from tools/v9k/v9scene.py (generated)"]
    L += [f"SC1_N:  equ {SC1_N}", f"SC2_N:  equ {SC2_N}", f"SC2B_N: equ {SC2B_N}", f"SC3_N:  equ {SC3_N}"]
    c1 = cell_addr(1)
    L += [f"S1_A:   equ {c1 >> 16}", f"S1_DE:  equ 0{c1 & 0xFFFF:04X}h"]
    L += db("pal_tab", [v for rgb in S.PALETTE for v in rgb])
    L += db("rg_p1_off", regs(S.SCENES[1], False))
    L += db("rg_s1", regs(S.SCENES[1], True))
    L += db("rg_s2", regs(S.SCENES[2], True))
    L += db("rg_b1_off", regs(S.SCENES[3], False))
    L += db("rg_s3", regs(S.SCENES[3], True))
    ups = []                                    # (label, kind, address, count or (runs, length), bytes)
    ups.append(("nt_a", 1, NAME_A, 8192, name_table(S.a_name)))
    ups.append(("nt_b", 1, NAME_B, 8192, name_table(S.b_name)))
    used_a = sorted({S.a_name(c, r) for c in range(64) for r in range(64)})
    used_b = sorted({S.b_name(c, r) for c in range(64) for r in range(64)})
    for p in used_a:
        ups.append((f"pa_{p}", 2, pattern_addr(PAT_A, p), (8, 4), pattern_runs(S.a_cell(p))))
    for p in used_b:
        ups.append((f"pb_{p}", 2, pattern_addr(PAT_B, p), (8, 4), pattern_runs(S.b_cell(p))))
    for n, cell in sorted(S.SPRITE_CELLS.items()):
        if n in S.MIRRORED:
            continue
        lab = "spr_s0" if n == 0 else f"spr_{n}"
        ups.append((lab, 2, cell_addr(n), (16, 8), [b for row in cell for b in pack4(row)]))
    L.append("ul_p1:")
    for lab, kind, addr, cnt, _ in ups:
        tail = f"dw {cnt}" if kind == 1 else f"db {cnt[1]},{cnt[0]}"
        L.append(f"        db {kind}\n        dw {lab}\n        db {addr >> 16}\n        dw 0{addr & 0xFFFF:04X}h\n        {tail}")
    L.append("        db 0")
    for lab, _, _, _, data in ups:
        L += db(lab, data)
    L += db("sat_1", sat(S.SCENES[1]["sprites"]))
    L += db("sat_2", sat(S.SCENES[2]["sprites"]))
    L += db("b1_rows", [b for k in range(8) for b in pack4([S.b1_row(k, x) for x in range(256)])])
    L += db("b1_map", [S.b1_row_of_line(y) for y in range(212)])
    L.append("rom_end:")
    inc = os.path.join(out, "v9data.inc")
    with open(inc, "w") as f:
        f.write("\n".join(L) + "\n")
    full = os.path.join(out, "v9test_full.asm")
    with open(asm_path) as f:
        src = f.read()
    with open(full, "w") as f:
        f.write(src + "\n" + "\n".join(L) + "\n")
    binp = os.path.join(out, "v9test.bin")
    labels = os.path.join(out, "game_v9test.labels")
    r = subprocess.run(["z80asm", "-o", binp, "--label=" + labels, full], capture_output=True, text=True)
    if r.returncode:
        sys.exit("mkv9test: z80asm failed:\n" + r.stdout + r.stderr)
    with open(binp, "rb") as f:
        code = f.read()
    if len(code) > 0x8000:
        sys.exit(f"mkv9test: the ROM's code and data take {len(code)} bytes, over banks 0-3 (32 KB)")
    rom = code + b"\xff" * (ROM_SIZE - len(code))
    with open(os.path.join(out, "game_v9test.rom"), "wb") as f:
        f.write(rom)
    plan = frame_plan()
    with open(os.path.join(out, "game_v9test.frames"), "w") as f:
        f.write(" ".join(str(k) for k in sorted(plan)) + "\n")
    with open(os.path.join(out, "v9test.json"), "w") as f:
        json.dump({"frames": {str(k): v for k, v in sorted(plan.items())}, "code_bytes": len(code)}, f, indent=1)
    print(f"mkv9test: {out}/game_v9test.rom (2 MiB; code and data {len(code)} bytes), dumps at frames "
          f"{sorted(plan)}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    build(sys.argv[1], sys.argv[2])
