#!/usr/bin/env python3
"""The V9990 edition's picture checks on a run's band dumps (K3d, 2026-11-30).

    v9check.py RUNDIR GAMEDIR

For each dump RUNDIR/d* (tools/v9k/v9run.tcl; .v9vars holds 3900h-3AFFh of the renderer's RAM):
- tiles: every name-table entry of both layers' visible columns against the column stream of GAMEDIR/v9p.bin
  (tools/v9k/mkv9game.py, the equates of GAMEDIR/v9k.inc), the camera taken from the scroll registers (the shown
  frame's) and the renderer's camxw (the nearest value with those low 9 bits): a wrong or late column is a mismatch;
- swaps: the pixels on the lines a raster swap is in progress (from its line, the swap's length in lines rounded up,
  .v9bands' timing) whose colour differs between the two bands' palettes: they would change in mid-line;
- coherence (dumps of one burst, dSSS.S_KK in a row): each layer's colour index at every image pixel visible in two
  consecutive frames must not change (a pixel the scenery keeps between frames shown in a row must not change).
- store (F16): every key of the sprites' store (layer A's VRAM from line V9_ST_Y1: msx/v9k/v9r.asm st_line, st_load) against
  the converter's own cells (GAMEDIR/v9h.bin's key table, GAMEDIR/v9c*.bin, flipped as cell_send flips them), not
  against what the ROM's tables point at: a key whose 16 lines differ is a mismatch (test ROM 16: K10a's opening drew its
  bitmaps over 448 keys, and the enemies and his shots showed garbage while the tiles passed).
(K4c) Layer A's entries that point into the crowds' canvases (GAMEDIR/v9k_scenes.inc's V9_CVY, msx/v9k/v9ovf.asm: the
objects drawn into layer A over their cells) are not mismatches: they are counted (canvas), and their pixels are left
out of the coherence check (an object there moves as the arcade's does).
Prints a line a dump and a summary; exit 1 on any mismatch.
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import v9990screen as V  # noqa: E402


def equates(path):
    e = {}
    for line in open(path):
        m = re.match(r"(\w+):\s+equ\s+(\S+)", line)
        if m:
            v = m.group(2)
            try:
                e[m.group(1)] = int(v[:-1], 16) if v.endswith("h") else int(v)
            except ValueError:          # (TM2A) an equate of another's name (V9_BL_LT: equ V9_IL_LT): not needed here
                continue
    return e


def column(data, E, layer, w):
    """The NROWS name entries of world column w for a layer ('A' or 'B'), or None outside the stream."""
    c0, n, b = (E["V9_FC_C0"], E["V9_FC_N"], E["V9_FC_B"]) if layer == "A" else (E["V9_BC_C0"], E["V9_BC_N"], E["V9_BC_B"])
    i = w - c0
    if not 0 <= i < n:
        return None
    if layer == "B":
        i += E["V9_BC_I0"]
    off = (b + i // E["V9_COLS_PB"]) * 8192 + (i % E["V9_COLS_PB"]) * 2 * E["V9_NROWS"]
    return [data[off + 2 * r] + 256 * data[off + 2 * r + 1] for r in range(E["V9_NROWS"])]


def nearest(v, low9):
    base = v - (v & 511) + low9
    return min((base - 512, base, base + 512), key=lambda x: abs(x - v))


class Ranges:
    """Pattern-number ranges as one (in, len)."""
    def __init__(self, rs):
        self.rs = rs

    def __contains__(self, n):
        return any(n in r for r in self.rs)

    def __len__(self):
        return sum(len(r) for r in self.rs)


def canvas(E):
    """The canvases' pattern numbers (K4c), and (K3p) the police car's light's 16 in layer A (its names change with its
    phase: tools/v9k/v9car.py; K3t: its 16 in layer B are allowed in tiles()), or none."""
    rs = []
    if "V9_CVY" in E:
        rs.append(range(E["V9_CVY"] // 8 * 32, (E["V9_CVY"] + 192) // 8 * 32))
    if "V9_CAR_P0" in E:
        rs.append(range(E["V9_CAR_P0"], E["V9_CAR_P0"] + 16))
    return Ranges(rs)


def light_block(E, camxw):
    """(K3v) map 1's traffic light's block in layer B while the window shows it (msx/v9k/v9r.asm obj_lt, lt_vbl;
    tools/v9k/v9light.py): {(the back's world column, row from row0): its name}, or {} (none shown)."""
    if "V9_LTB" not in E or not 0 <= camxw - E["V9_LT_X0"] < E["V9_LT_NX"]:
        return {}
    cam_x = camxw - 256
    x0 = E["V9_LT_XW"] + (cam_x >> 2) - cam_x
    s, p = (x0 >> 3) - 1, x0 & 7
    return {(s + c, r): E["V9_LTB"] + p * E["V9_LTPH"] + 9 * r + c if 0 < c < 8 else 0     # (M17) its edge columns:
            for r in range(6) for c in range(9)}                                            # the back's sky name 0


def tiles(d, vars_, data, E):
    r = d.regs
    sa = (r[19] & 7) + 8 * (r[20] & 0x3F)
    sb = (r[23] & 7) + 8 * (r[24] & 0x3F)
    camxw = nearest(vars_[17] + 256 * vars_[18], sa)
    back = nearest(256 + (camxw - 256) // 4, sb)
    row0 = (E["V9_NT_A"] - 0xC000) // 128
    bad = []
    cv = canvas(E)
    ncv = 0
    lt = light_block(E, camxw)
    for layer, x, base in (("A", camxw, 0x7C000), ("B", back, 0x7E000)):
        row0 = (E["V9_NT_A"] - 0xC000) // 128 if layer == "A" else (E["V9_NT_B"] - 0xE000) // 128  # (TM3F) B: rows 4-30
        for w in range(x // 8, (x + 255) // 8 + 1):
            exp = column(data, E, layer, w)
            if exp is None:
                continue
            for rr, e in enumerate(exp):
                a = base + (row0 + rr) * 128 + (w & 63) * 2
                got = d.vram[a] + 256 * d.vram[a + 1]
                if layer == "B" and (w, rr) in lt:
                    e = lt[(w, rr)]         # (K3v) the traffic light's block, from the shown picture's camera
                    if got == e:
                        ncv += 1
                        continue
                if got != e and layer == "A" and got in cv:
                    ncv += 1
                elif got != e and layer == "B" and 0 <= got - E.get("V9_CAR_PBL", -99) < 16:
                    ncv += 1                # (K3t) the police car's light in layer B: its names change with its phase
                elif got != e:
                    bad.append((layer, w, rr, got, e))
    tiles.canvas = ncv
    return camxw, back, bad


def swaps(d):
    if len(d.bands) < 2 or "timing" not in d.info:
        return None
    t = d.info["timing"].split()
    tm = dict(zip(t[0::2], t[1::2]))
    n = 0
    base, _ = V.render(d)
    for k in range(1, len(d.bands)):
        line = d.bands[k][0]
        length = math.ceil(float(tm.get(f"hi{k}_swap", "2")))
        prev = d.bands[k - 1]
        alt = V.Dump(d.vram, d.regs, d.pal, d.info, [b if j != k else (b[0] + length, b[1]) for j, b in enumerate(d.bands)])
        other, _ = V.render(alt)
        for y in range(line, min(V.H, line + length)):
            n += sum(1 for x in range(V.W) if base[y][x] != other[y][x])
        del prev
    return n


def canvas_px(d, E, layer="A"):
    """Layer A's image pixels whose name entry points into a canvas (K4c); (K3t) layer B's, into the police car's
    light's 16 there (their names change with its phase)."""
    cv = canvas(E) if layer == "A" else Ranges([range(E["V9_CAR_PBL"], E["V9_CAR_PBL"] + 16)] if "V9_CAR_PBL" in E else [])
    if layer == "B" and "V9_LTB" in E:          # (K3v) the traffic light's block: its names change with its phase
        cv = Ranges(list(cv.rs) + [range(E["V9_LTB"], E["V9_LTB"] + 8 * E["V9_LTPH"])])
    base = 0x7C000 if layer == "A" else 0x7E000
    out = set()
    if not len(cv):
        return out
    for cy in range(64):
        for cx in range(64):
            a = base + cy * 128 + cx * 2
            if d.vram[a] + 256 * d.vram[a + 1] in cv:
                out |= {(cx * 8 + i, cy * 8 + j) for i in range(8) for j in range(8)}
    return out


def layer_idx(d, layer):
    r = d.regs
    if layer == "A":
        sx, base, pat = (r[19] & 7) + 8 * (r[20] & 0x3F), 0x7C000, 0x00000
        sy = r[17] + 256 * r[18]
    else:
        sx, base, pat = (r[23] & 7) + 8 * (r[24] & 0x3F), 0x7E000, 0x40000
        sy = r[21] + 256 * r[22]
    out = {}
    for y in range(V.H):
        iy = (y + sy) & 0x1FF
        for x in range(V.W):
            ix = (x + sx) & 511
            out[(ix, iy)] = V.layer_index(d, base, pat, ix, iy)
    return out


def store_ref(game, E):
    """The store's expected bytes: [(VRAM address of its line 0, 16 lines of 8 bytes)] for keys 0..V9_NSTORE-1."""
    import glob
    import struct
    head = open(os.path.join(game, "v9h.bin"), "rb").read()
    keys = struct.unpack_from("<%dH" % E["V9_NKEY"], head, E["V9_STK_B"] * 8192)
    cells = b"".join(open(f, "rb").read() for f in sorted(glob.glob(os.path.join(game, "v9c[0-9].bin"))))
    ref = []
    for k in range(E["V9_NSTORE"]):
        cid, fl = keys[k] >> 2, keys[k] & 3
        rows = [cells[cid * 128 + 8 * r:cid * 128 + 8 * r + 8] for r in range(16)]
        if fl & 1:
            rows = rows[::-1]
        if fl & 2:
            rows = [bytes(((b >> 4) | ((b & 15) << 4)) for b in r[::-1]) for r in rows]
        row = k // 16
        y = E["V9_ST_Y1"] + 16 * row if row < E["V9_ST_R1"] else 1792 + 16 * (row - E["V9_ST_R1"])
        ref.append(((y * 128 + (k % 16) * 8), rows))
    return ref


def store_bad(d, ref):
    """The keys whose store place in the dump differs from the converter's cell."""
    return [k for k, (a, rows) in enumerate(ref)
            if any(bytes(d.vram[a + 128 * r:a + 128 * r + 8]) != rows[r] for r in range(16))]


def main(argv):
    run, game = argv[0], argv[1]
    E = equates(os.path.join(game, "v9k.inc"))
    if os.path.exists(os.path.join(game, "v9k_scenes.inc")):
        E.update(equates(os.path.join(game, "v9k_scenes.inc")))
    data = open(os.path.join(game, "v9p.bin"), "rb").read()
    ref = store_ref(game, E)
    names = sorted(f[:-7] for f in os.listdir(run) if f.endswith(".v9vram"))
    fails = 0
    prev = {}
    for n in names:
        p = os.path.join(run, n)
        d = V.load(p)
        if not os.path.exists(p + ".v9vars"):
            print(f"{n}: no .v9vars (no frame captured)")
            fails += 1
            continue
        vars_ = [int(x) for x in open(p + ".v9vars").read().split()]
        camxw, back, bad = tiles(d, vars_, data, E)
        sw = swaps(d)
        sb = store_bad(d, ref)
        line = (f"{n}: camxw {camxw} back {back} tiles_bad {len(bad)} {bad[:3]} canvas {tiles.canvas} swap_px {sw}"
                f" store_bad {len(sb)} {sb[:3]}")
        m = re.match(r"(d\d+\.\d)_(\d+)$", n)
        if m:
            key, k = m.group(1), int(m.group(2))
            cur = {L: layer_idx(d, L) for L in "AB"}
            cur["cv"] = canvas_px(d, E)
            cur["cvb"] = canvas_px(d, E, "B")
            if key in prev and prev[key][0] == k - 1:
                skip = {"A": cur["cv"] | prev[key][1]["cv"], "B": cur["cvb"] | prev[key][1]["cvb"]}
                diff = {L: sum(1 for a, v in cur[L].items() if a in prev[key][1][L] and prev[key][1][L][a] != v
                               and a not in skip[L]) for L in "AB"}
                line += f" coherent_diff A {diff['A']} B {diff['B']}"
                fails += diff["A"] + diff["B"] > 0
            prev[key] = (k, cur)
        fails += len(bad) > 0 or bool(sw) or len(sb) > 0
        print(line)
    print(f"v9check: {len(names)} dumps, {fails} with faults")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
