#!/usr/bin/env python3
"""tools/v9k/m2j2/mkv9van.py (m2j2, 2026-12-13): map 2's van under Way A (the van alone in layer A, docs/V9990_MAP2_PLAN.md
T2) as the V9990 renderer's data: a blob for the tail of V9C7's last bank (tools/mkrom.py --blobtail V9VN=V9C7) and
its include for FAR33 (msx/v9k/v9van.asm).

    mkv9van.py SET MAINCPU FRAME_PAL FRAME_PALX D2S OUT        (~/.venvs/msxports python; from the clone's root)

SET the arcade's set (arcade/robocop.zip), MAINCPU build/arcade/maincpu.bin, FRAME_PAL and FRAME_PALX build/mame/
stagepal2's dumps, D2S step d2s's folder (build/v9k/d2s_runs: bank0.npz's banks_c, arena.npz's B0_L5 and B0_flash_L5),
OUT build/v9k/game2: v9van.bin, m2j2.inc, v9van.json (the figures) and v9van.png (the arcade's | Way A's, 3x).

The van as tools/v9k/m2j/v9vana.py measured it (m2j): the body, then a wheel frame over it (list 3's order), each
pixel the nearest of bank 0's entries 9-15 (d2s's B0_L5). Here both wheel frames share one box (the union), cut into
8 x 8 cells from its left and top edges: the unique non-empty cells are the patterns, a grid a frame names them.

The blob (offsets in m2j2.inc):
- VV_RGB: B0_L5's entries 1-15 (45 bytes, 5 bits each, R G B): a scene record's colours (msx/v9k/v9ovf.asm scn_apply);
- VV_FLR: B0_flash_L5's entries 9-15 (21 bytes): the hit's flash;
- VV_G1, VV_G2: the grids (VV_W x VV_H bytes, row by row): 0 an empty cell, else 1 + the pattern's number;
- VV_Z0, VV_Z1, ...: the patterns as layer A's VRAM holds them, a row of 32 (1 KiB) a ZX0 stream (tools/zx0.py, offsets
  of at most 256, as msx/v9k/v9unz.asm's): FAR33 unpacks one a picture (msx/v9k/v9van.asm);
- VV_DOOR (m2j3): the door's frames for layer B (list 1, behind the body: draw_0c's $39978, frame 1 at S, frame 2 at
  S + 8), at the van's stop (x VV_SX, y VAN_Y): for each frame a count, then per 8 x 8 cell of the world's grid with a
  door pixel a byte (its row from VV_DR0's by 4 + its column from VV_DC0's) and its 32 bytes as layer B's VRAM holds a
  pattern's lines, each pixel the nearest of B0_L5's entries 9-15, 0 where the door has none (the scenery's kept):
  msx/van.asm vn_dstep lays them over the cells layer B names there (FAR8).

The include also holds the nibble map of the arena's scenery from scene 3's bank (d2s's banks_c[3], the arena's before
T) to B0_L5's entries 1-8: each scene-3 entry the B0_L5 entry most of its pixels take in d2s's fit (m2j2's count over
the arena's window, build/archive/m2j2: 28,223 pixels, 123 of entry 9 off the fit); entries the window does not use
(10, 13) their nearest colour. Two 16-byte tables: the low nibble's and the high nibble's (x 16)."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools" / "v9k" / "m2j"))
import vanframes as vf  # noqa: E402
import zx0  # noqa: E402
import v9vana as va  # noqa: E402
from enemy_frames import entries, pieces, render  # noqa: E402
from levelmap import palette  # noqa: E402
from robocop_frames import sprite_cells  # noqa: E402

# scene 3's entry -> B0_L5's: m2j2's majority count (the arena's window, d2s's idxB_c against the nearest of 1-8)
NIB_USED = {0: 0, 1: 6, 2: 7, 3: 2, 4: 1, 5: 4, 6: 8, 7: 2, 8: 2, 9: 5, 11: 7, 12: 8, 14: 8, 15: 3}
# (m2j3) the door: the van's stop (msx/van.asm: x 1439, MAME m2n's from tick 1720), its y, the door's grid
VV_SX, VAN_Y = 1439, 735
VV_DC0, VV_DR0 = 188, 81            # the door's box's first world column (x 1504) and row (y 648)
VV_DNX = 40                         # its patterns: layer B's 1972-2011 (msx/v9k/v9van.asm VV_NC0's 20 before)


def main(argv):
    if len(argv) != 7:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    cells = sprite_cells(Path(argv[1]))
    prog = Path(argv[2]).read_bytes()
    arc = palette(Path(argv[3]).read_bytes(), Path(argv[4]).read_bytes()).astype(np.int32)
    d2s, out = Path(argv[5]), Path(argv[6])
    z = np.load(d2s / "arena.npz")
    b0, bf = z["B0_L5"].astype(np.int64), z["B0_flash_L5"].astype(np.int64)
    s3 = np.load(d2s / "bank0.npz")["banks_c"][3].astype(np.int64)
    out.mkdir(parents=True, exist_ok=True)
    P = vf.parts(prog)
    ents = list(range(9, 16))

    def layer(at):
        pens, pals, left, top = render(entries(pieces(prog, at), False, vf.OBJ_PAL), cells)
        rgb = arc[256 + pals.astype(np.int32) * 16 + pens.astype(np.int32)]
        return pens > 0, rgb, int(left), int(top)

    fr = {k: [layer(P["body"][0]), layer(P["wheels"][k - 1])] for k in (1, 2)}
    allp = fr[1] + fr[2]
    x0 = min(p[2] for p in allp)
    y0 = min(p[3] for p in allp)
    x1 = max(p[2] + p[0].shape[1] for p in allp)
    y1 = max(p[3] + p[0].shape[0] for p in allp)
    W, H = (x1 - x0 + 7) // 8, (y1 - y0 + 7) // 8
    pics, ons, rgbs, des = {}, {}, {}, []
    for k, parts in fr.items():
        on = np.zeros((H * 8, W * 8), bool)
        rgb = np.zeros((H * 8, W * 8, 3), np.int32)
        for m, c, lx, ty in parts:                      # list 3's order: the wheel over the body
            ys, xs = ty - y0, lx - x0
            on[ys:ys + m.shape[0], xs:xs + m.shape[1]] |= m
            rgb[ys:ys + m.shape[0], xs:xs + m.shape[1]][m] = c[m]
        idx = np.zeros(on.shape, np.uint8)
        e, de = va.nearest(rgb[on].astype(np.float64), b0, ents)
        idx[on] = e
        des.extend(de.tolist())
        pics[k], ons[k], rgbs[k] = idx, on, rgb
    pats, grids = {}, {}
    for k in (1, 2):
        g = np.zeros((H, W), np.uint8)
        for cy in range(H):
            for cx in range(W):
                c = pics[k][cy * 8:cy * 8 + 8, cx * 8:cx * 8 + 8]
                if c.any():
                    g[cy, cx] = pats.setdefault(c.tobytes(), len(pats)) + 1
        grids[k] = g
    np_ = len(pats)
    if np_ > 255:
        print(f"mkv9van.py: {np_} patterns: past the grids' 255", file=sys.stderr)
        return 1
    # the patterns as layer A's VRAM holds them (pattern n at row n // 32, line y: 128 y + 4 (n % 32), the left pixel
    # high), a row of 32 a ZX0 stream of 1 KiB (offsets of at most 256: msx/v9k/v9van.asm vz_v9, the ring at SATBUF)
    nrow = (np_ + 31) // 32
    img = np.zeros((nrow * 8, 128), np.uint8)
    for n, key in enumerate(pats):
        c = np.frombuffer(key, np.uint8).reshape(8, 8)
        r, col = divmod(n, 32)
        img[r * 8:r * 8 + 8, col * 4:col * 4 + 4] = c[:, 0::2] << 4 | c[:, 1::2]
    streams = []
    for r in range(nrow):
        raw = img[r * 8:r * 8 + 8].tobytes()
        z = zx0.pack(raw, max_offset=256)
        if zx0.unpack(z) != raw:
            print("mkv9van.py: a stream does not unpack to its row", file=sys.stderr)
            return 1
        streams.append(z)
    # (m2j3) the door at the van's stop: its frames' pixels on the world's 8 x 8 grid
    door, ndc, dde = bytearray(), [], []
    for at in P["door"]:
        m, c, lx, ty = layer(at)
        wx, wy = VV_SX + lx, VAN_Y + ty
        c0, r0 = wx // 8, wy // 8
        w8, h8 = (wx + m.shape[1] + 7) // 8 - c0, (wy + m.shape[0] + 7) // 8 - r0
        on = np.zeros((h8 * 8, w8 * 8), bool)
        rgb = np.zeros((h8 * 8, w8 * 8, 3), np.int32)
        on[wy - r0 * 8:wy - r0 * 8 + m.shape[0], wx - c0 * 8:wx - c0 * 8 + m.shape[1]] = m
        rgb[wy - r0 * 8:wy - r0 * 8 + m.shape[0], wx - c0 * 8:wx - c0 * 8 + m.shape[1]][m] = c[m]
        idx = np.zeros(on.shape, np.uint8)
        e, de = va.nearest(rgb[on].astype(np.float64), b0, ents)
        idx[on] = e
        dde.extend(de.tolist())
        cl = []
        for cy in range(h8):
            for cx in range(w8):
                cell = idx[cy * 8:cy * 8 + 8, cx * 8:cx * 8 + 8]
                if cell.any():
                    dc, dr = c0 + cx - VV_DC0, r0 + cy - VV_DR0
                    if not (0 <= dc < 4 and 0 <= dr < 64):
                        print(f"mkv9van.py: a door cell off its grid ({c0 + cx}, {r0 + cy})", file=sys.stderr)
                        return 1
                    cl.append(bytes([dr * 4 + dc]) + (cell[:, 0::2] << 4 | cell[:, 1::2]).tobytes())
        ndc.append(len(cl))
        door += bytes([len(cl)]) + b"".join(cl)
    if sum(ndc) > VV_DNX:
        print(f"mkv9van.py: the door's {sum(ndc)} cells past its {VV_DNX} patterns", file=sys.stderr)
        return 1
    rgb5 = lambda pal, lo, hi: bytes(int(v) for e in range(lo, hi + 1) for v in pal[e])  # noqa: E731
    blob = bytearray()
    off = {}
    parts = [("VV_RGB", rgb5(b0, 1, 15)), ("VV_FLR", rgb5(bf, 9, 15)), ("VV_G1", grids[1].tobytes()),
             ("VV_G2", grids[2].tobytes())] + [(f"VV_Z{r}", z) for r, z in enumerate(streams)] + [("VV_DOOR", bytes(door))]
    for name, data in parts:
        off[name] = len(blob)
        blob += data
    (out / "v9van.bin").write_bytes(bytes(blob))
    # the nibble map: the used entries from the count, the rest their nearest of 1-8 and 10
    lab = lambda p: va.lab(va.to8(p).reshape(-1, 3))  # noqa: E731
    nib = []
    for e in range(16):
        if e in NIB_USED:
            nib.append(NIB_USED[e])
        else:
            cand = [1, 2, 3, 4, 5, 6, 7, 8, 10]
            d = ((lab(b0[cand]) - lab(s3[[e]])) ** 2).sum(1)
            nib.append(cand[int(d.argmin())])
    vx = x0                                             # the box's place from the van's (x, y): the arcade's offsets
    vy = y0
    figs = {"box": [vx, vy, W, H], "patterns": np_, "names_frame1": int((grids[1] > 0).sum()),
            "names_frame2": int((grids[2] > 0).sum()), "names_the_wheels_change": int((grids[1] != grids[2]).sum()),
            "blob_bytes": len(blob), "raw_pattern_bytes": 32 * np_, "pattern_rows": nrow,
            "zx0_bytes_by_row": [len(z) for z in streams],
            "colours_mean_p95_dE": [round(float(np.mean(des)), 2), round(float(np.percentile(des, 95)), 1)],
            "nibble_map": nib, "offsets": off,
            "door_cells_by_frame": ndc, "door_bytes": len(door),
            "door_colours_mean_p95_dE": [round(float(np.mean(dde)), 2), round(float(np.percentile(dde, 95)), 1)]}
    (out / "v9van.json").write_text(json.dumps(figs, indent=1))
    inc = ["; build/v9k/game2/m2j2.inc: tools/v9k/m2j2/mkv9van.py's (m2j2): map 2's van under Way A (generated)"]
    inc += [f"{k}: equ {v}" for k, v in off.items()]
    inc += [f"VV_BLOB_LEN: equ {len(blob)}", f"VV_NP: equ {np_}", f"VV_NROW: equ {nrow}", f"VV_W: equ {W}", f"VV_H: equ {H}",
            f"VV_DX: equ {vx}            ; the box's left edge from the van's x", f"VV_DY: equ {vy}            ; its top from VAN_Y",
            f"VV_DC0: equ {VV_DC0 & 63}           ; (m2j3) the door's first column in layer B's ring (the world's {VV_DC0})",
            f"VV_DR0: equ {VV_DR0}          ; its first world row", f"VV_DN1: equ {ndc[0]}           ; frame 1's cells",
            f"VV_DN2: equ {ndc[1]}           ; frame 2's"]
    inc.append("vv_nlo: db " + ",".join(str(v) for v in nib) + "        ; scene 3's entry -> B0_L5's (low nibble)")
    inc.append("vv_nhi: db " + ",".join(str(v * 16) for v in nib) + "  ; (high nibble)")
    (out / "m2j2.inc").write_text("\n".join(inc) + "\n")
    # the preview: per frame the arcade's | Way A's (3x)
    bank = va.to8(b0).round().astype(np.uint8)
    rws = []
    for k in (1, 2):
        a = np.where(ons[k][..., None], rgbs[k], 40).astype(np.uint8)
        b = np.where(ons[k][..., None], bank[pics[k]], 40).astype(np.uint8)
        rws.append(np.concatenate([a, np.full((H * 8, 8, 3), 255, np.uint8), b], 1))
    img = np.concatenate([np.pad(r, ((0, 8), (0, 0), (0, 0)), constant_values=255) for r in rws], 0)
    Image.fromarray(img).resize((img.shape[1] * 3, img.shape[0] * 3), Image.NEAREST).save(out / "v9van.png")
    print(json.dumps({k: v for k, v in figs.items() if k != "offsets"}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
