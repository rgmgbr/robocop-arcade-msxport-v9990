#!/usr/bin/env python3
"""ED-209 (type $2C, stage 1's boss) for the play field: its body, gun and smoke at ED_SCALE (80 %: the
user's choice on ROBOCOP_ARCADE_ed209_sizes2.png, 2026-11-09; test30 had 2/3), drawn by the VDP in all
16 colours (docs/ENGINE2_PLAN.md "ED-209").

Each picture is drawn as draw_2c draws it (tools/msxenemies.py's picture): its body from the $38194
frame set (frames 1-8, palette 1), its gun from $3AC0E (by +$38: across, diagonal, down), its smoke
from $3BB9E (4 frames of palette 4 flames, while its energy is 0); scaled about its anchor
(tools/msxenemies.py's scaled), its pixels matched to the stage's frozen palette as the field objects'
are (tools/msxfield.py), never on entry 0 (the VDP's TIMP copies leave 0 out) nor on 15 (the hit
flash's green: msx/ed209.asm draws its flash as 15 over every pixel of its pictures, two copies of
the frame, TNOT then TOR).

While it fights the camera stays at the map's end: VRAM page 2 (the tile cache's lines) and a part of
the display page not shown (x 32-239, lines 0-233: the V9958's ring there holds no column, the V9938
builds no page, the HUD's strip is below) are its. Page 2's top holds the cache of the background under
it and the scratch where a picture is composed (ED_BOX_W x ED_BOX_H each, a box and a stride wide); the
rest of both holds one facing's cells (the VDP cannot mirror a copy: the other facing's cells are loaded
when it turns): its 8 body frames, 3 gun frames and 4 smoke frames, at even x with even widths (loaded
as bytes). A cell's y is page 2's line (512-767) or 1024 + the free page's line.

Writes <out>/ed209.bin (the two facings' cells, right then left, each set from a 1 KiB step: the
ROM's blob ED), ed209.inc (ED_* equates), ed209_tab.inc (the cells' tables, the gun's and smoke's
places, the muzzle, the boxes; the gun's place, the muzzle and the boxes at the arcade's own size in
the V9990 edition, which draws ED-209 so, its touch there by its frame), ed209.npz (for
tools/checkframe.py) and ed209.png.

usage: msxed209.py <set .zip> <maincpu.bin> <pal.bin> <palx.bin> <stage .pal> <out dir>
"""
from __future__ import annotations

import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from enemy_frames import frame_set  # noqa: E402
from levelmap import palette  # noqa: E402
from msxenemies import LIGHT_TOL, LIGHT_W, MATCH_SHOWN, picture, scaled  # noqa: E402
from msxgrade import DEFAULT as GRADE_DEFAULT, grade_pal  # noqa: E402
from msxlevel import LAB_W, lab  # noqa: E402
from robocop_frames import sprite_cells  # noqa: E402

ED_SCALE = 0.8
ED_TYPE = 0x2C
ED_PAL = 1              # its frames' palette (the record's +$13; its pieces carry it too)
STRIDE = 16             # its x moves 16 px a stride (the arcade's; the world is not scaled)
FLASH = 15
GUNS = 0x3AC0E          # draw_2c's gun records by +$38 - 1
SMOKES = 0x3BB9E        # draw_2c's smoke records by +$43 - 1
GUN_AT = 0xBE06         # FUN_B772: the gun's place from the anchor by body frame (dx mirrored, dy)
MUZZLE = 0xBE26         # FUN_B772: the muzzle from the gun's place by gun frame
SMOKE_DY = 0xBF40       # draw_2c: the smoke's place, y + this by body frame (x its anchor's)
HITS = [(3, -86, 16, 12), (7, -74, 20, 16)]     # $D71A (frame 1; frames 2/6 -3, 3/4/7/8 -6): head, body
BOBS = [0, -3, -6, -6, 0, -3, -6, -6]
TOUCH = [(8, -12, 36, 12), (-16, -48, 12, 48), (0, -84, 24, 12)]   # $D176 (frame 1)
HIT_BOXES = 0xD334      # obj_step2: longs by type - 1, then by frame - 1: a list: its boxes less 1, then dx, dy, half w, h each
TOUCH_BOXES = 0xCCD0    # obj_step5: alike
FREE = (32, 1024, 208, 234)     # the free page's part: x, y (1024 + its line), w, h


def sc(v: float) -> int:
    """A distance from the anchor at ED_SCALE."""
    return int(round(v * ED_SCALE))


def pack(size: list[tuple[int, int]], regions: list[tuple[int, int, int, int]]):
    """Places (x, y) for cells of size (w, h) on shelves in the regions (x, y, w, h): the tallest first,
    each on a shelf already open or on a new one, searched depth first (a greedy pass leaves no room)."""
    order = sorted(range(len(size)), key=lambda k: (-size[k][1], -size[k][0]))
    places = [None] * len(size)
    shelves = []                # [region, y, h, x used]
    tops = [r[1] for r in regions]

    def go(i: int) -> bool:
        if i == len(order):
            return True
        k = order[i]
        w, h = size[k]
        tried = set()
        for s in shelves:
            ri, y, sh, used = s
            if h <= sh and used + w <= regions[ri][2] and (ri, sh, used) not in tried:
                tried.add((ri, sh, used))
                places[k] = (regions[ri][0] + used, y)
                s[3] += w
                if go(i + 1):
                    return True
                s[3] -= w
        for ri, (rx, ry, rw, rh) in enumerate(regions):
            if w <= rw and tops[ri] + h <= ry + rh:
                shelves.append([ri, tops[ri], h, w])
                places[k] = (rx, tops[ri])
                tops[ri] += h
                if go(i + 1):
                    return True
                tops[ri] -= h
                shelves.pop()
        return False

    return places if go(0) else None


def main(argv: list[str]) -> int:
    if len(argv) != 7:
        print(__doc__.strip().splitlines()[-1], file=sys.stderr)
        return 2
    cells = sprite_cells(Path(argv[1]))
    prog = Path(argv[2]).read_bytes()
    arc = palette(Path(argv[3]).read_bytes(), Path(argv[4]).read_bytes())
    raw = Path(argv[5]).read_bytes()
    out = Path(argv[6])
    msx = np.array([((raw[2 * i] >> 4) & 7, raw[2 * i + 1] & 7, raw[2 * i] & 7) for i in range(16)])
    g = grade_pal(raw, GRADE_DEFAULT)
    shown = (np.array([((g[2 * i] >> 4) & 7, g[2 * i + 1] & 7, g[2 * i] & 7) for i in range(16)]) * 255 // 7)
    target = shown.astype(np.float64) if MATCH_SHOWN else msx * 255.0 / 7
    la, lt = lab(arc[256:512].astype(np.float64)), lab(target)
    dpen = (((la[:, None, :] - lt[None]) ** 2) * LAB_W).sum(-1)
    dpen += LIGHT_W * np.maximum(0.0, np.abs(la[:, None, 0] - lt[None, :, 0]) - LIGHT_TOL) ** 2
    dpen[:, 0] = 1e9
    dpen[:, FLASH] = 1e9
    best = dpen.argmin(1)
    L = lambda a: struct.unpack_from(">I", prog, a)[0]
    W = lambda a: struct.unpack_from(">h", prog, a)[0]

    def pic(at: int, facing: bool, pal: int):
        img, ax, ay = picture(prog, at, facing, cells, pal)
        h0 = img.shape[0]
        img, sax, say = scaled(img, ax, ay, ED_SCALE, arc)
        # (scaled() keeps the anchor inside the picture; the smoke's lies 72 px under it, its pieces
        # being drawn at dy 72-88 above ED-209's feet: that clamp put the smoke at its legs, test31)
        ax, ay = int(ax * ED_SCALE), (say if ay == h0 - 1 else int(ay * ED_SCALE))
        ys, xs = np.nonzero(img)
        img = img[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        pix = np.where(img > 0, best[img], 0).astype(np.uint8)
        if pix.shape[1] & 1:                    # (even widths: loaded as bytes)
            pix = np.hstack([pix, np.zeros((pix.shape[0], 1), np.uint8)])
        return pix, int(ax - xs.min()), int(ay - ys.min())

    fs = frame_set(prog, ED_TYPE)
    assert len(fs) == 8
    gun_at = [(sc(W(GUN_AT + 4 * f)), sc(W(GUN_AT + 4 * f + 2))) for f in range(8)]
    muzzle = [(sc(W(MUZZLE + 4 * k)), sc(W(MUZZLE + 4 * k + 2))) for k in range(3)]
    smoke_dy = [sc(W(SMOKE_DY + 2 * (f + 1))) for f in range(8)]     # (by frame 1-8: $BF40's words 1-8)
    sets = []           # per facing: 15 pictures (body 1-8, gun 1-3, smoke 1-4): (pix, ax, ay)
    for facing in (False, True):
        sets.append([pic(at, facing, ED_PAL) for at in fs]
                    + [pic(L(GUNS + 4 * k), facing, ED_PAL) for k in range(3)]
                    + [pic(L(SMOKES + 4 * k), facing, 4) for k in range(4)])
    # its box per facing: every body frame with its gun frames and smoke frames at their places
    boxes = []
    for fi in range(2):
        x0 = y0 = 10 ** 6
        x1 = y1 = -10 ** 6
        for f in range(8):
            pix, ax, ay = sets[fi][f]
            x0, y0 = min(x0, -ax), min(y0, -ay)
            x1, y1 = max(x1, -ax + pix.shape[1]), max(y1, -ay + pix.shape[0])
            gx, gy = gun_at[f]
            gx = -gx if fi else gx
            for k in range(3):
                pix, ax, ay = sets[fi][8 + k]
                x0, y0 = min(x0, gx - ax), min(y0, gy - ay)
                x1, y1 = max(x1, gx - ax + pix.shape[1]), max(y1, gy - ay + pix.shape[0])
            for k in range(4):
                pix, ax, ay = sets[fi][11 + k]
                x0, y0 = min(x0, -ax), min(y0, smoke_dy[f] - ay)
                x1, y1 = max(x1, -ax + pix.shape[1]), max(y1, smoke_dy[f] - ay + pix.shape[0])
        x0, x1 = x0 - (x0 & 1), x1 + (x1 & 1)
        boxes.append((x0, y0, x1 - x0, y1 - y0))
    box_w = max(b[2] for b in boxes) + STRIDE
    top = min(b[1] for b in boxes)
    box_h = max(b[1] + b[3] for b in boxes) - top
    assert 2 * box_w <= 256, ("the cache and the scratch do not fit page 2's width", box_w)
    # the cells' places, the same for both facings (each cell as big as its larger facing): shelves in
    # page 2 beside and under the cache and the scratch, and in the free page's part
    regions = [(2 * box_w, 512, 256 - 2 * box_w, box_h), (0, 512 + box_h, 256, 256 - box_h), FREE]
    size = [(max(s[k][0].shape[1] for s in sets), max(s[k][0].shape[0] for s in sets)) for k in range(15)]
    places = pack(size, regions)
    assert places, "no room for ED-209's cells"
    # the blob: per facing its cells' bytes in the upload list's order (k 0-14), each set from 1 KiB
    def cell_bytes(pix):
        return ((pix[:, 0::2] << 4) | pix[:, 1::2]).astype(np.uint8).tobytes()
    set_len = sum(len(cell_bytes(sets[0][k][0])) for k in range(15))
    pad = -(-set_len // 1024) * 1024
    blob = b"".join(b"".join(cell_bytes(s[k][0]) for k in range(15)).ljust(pad, b"\0") for s in sets)
    out.mkdir(parents=True, exist_ok=True)
    (out / "ed209.bin").write_bytes(blob)
    hits = [(sc(dx), sc(dy), sc(w), sc(h)) for dx, dy, w, h in HITS]
    touch = [(sc(dx), sc(dy), sc(w), sc(h)) for dx, dy, w, h in TOUCH]
    (out / "ed209.inc").write_text(       # (a blob's .inc: equates only, tools/mkrom.py puts it in rom.inc)
        "; generated by tools/msxed209.py: ED-209 for the play field (VRAM page 2 and the free page's part)\n"
        f"ED_SET:     equ {set_len}             ; a facing's cells' bytes; ED_PAD its room in the blob\n"
        f"ED_PAD:     equ {pad}\n"
        f"ED_CELLS:   equ 15\n"
        f"ED_CY:      equ 512             ; the cache (x 0) and the scratch (x ED_BOX_W): page 2's top\n"
        f"ED_BOX_W:   equ {box_w}             ; its box (body, gun and smoke) and a stride\n"
        f"ED_BOX_H:   equ {box_h}\n"
        f"ED_BOX_DY:  equ {top}             ; the box's top from its feet\n"
        + "".join(f"ED_BOX{fi}_DX: equ {b[0]}\nED_BOX{fi}_W: equ {b[2]}\n" for fi, b in enumerate(boxes)))
    rows = ["; generated by tools/msxed209.py at ED_SCALE " + str(ED_SCALE) + ". A cell: x, y (VRAM; y 1024 +: the",
            "; free page's line), w, h, then its top left from its place (dx, dy): 6 words.",
            "ed_tab:  ; per facing (right, left) and picture: body 1-8, gun 1-3, smoke 1-4"]
    for s in sets:
        for k in range(15):
            pix, ax, ay = s[k]
            px, py = places[k]
            rows.append(f"        dw {px},{py},{pix.shape[1]},{pix.shape[0]},{-ax},{-ay}")
    rows += ["ed_off:  ; per facing and picture: its bytes' offset in the blob (4 bits a pixel, a line after another)"]
    for fi, s in enumerate(sets):
        offs = np.cumsum([0] + [len(cell_bytes(s[k][0])) for k in range(14)]) + fi * pad
        rows.append("        dw " + ",".join(str(int(v)) for v in offs))
    def boxes_by_frame(table):
        """the arcade's lists of ED-209's boxes by its frame 1-8"""
        lists = [L(L(table + 4 * (ED_TYPE - 1)) + 4 * f) for f in range(8)]
        return [[tuple(W(a + 2 + 8 * i + 2 * j) for j in range(4)) for i in range(W(a) + 1)] for a in lists]
    hit9, touch9 = boxes_by_frame(HIT_BOXES), boxes_by_frame(TOUCH_BOXES)
    if hit9 != [[(dx, dy + b, w, h) for dx, dy, w, h in HITS] for b in BOBS] or touch9[0] != TOUCH or touch9[:4] != touch9[4:]:
        raise SystemExit("msxed209.py: ED-209's boxes in the program are not those of HITS, BOBS and TOUCH")
    # (fx71) the V9990 edition draws ED-209 at the arcade's own size (tools/v9k/mkv9game.py), so its shells leave the
    # arcade's own places there; at 80 % they left 9 to 19 px off its gun's muzzle
    rows += ["ed_gun_at:  ; by body frame 1-8: the gun's place from the anchor (dx facing right, dy)", "        if V9K"]
    rows += [f"        db {W(GUN_AT + 4 * f)},{W(GUN_AT + 4 * f + 2)}" for f in range(8)] + ["        else"]
    rows += [f"        db {gx},{gy}" for gx, gy in gun_at] + ["        endif"]
    rows += ["ed_smoke_dy:  ; by body frame 1-8: the smoke's place, y from the anchor's"]
    rows += ["        db " + ",".join(str(v) for v in smoke_dy)]
    rows += ["ed_muzzle:  ; by gun frame 1-3: the muzzle from the gun's place (dx facing right, dy)", "        if V9K"]
    rows += [f"        db {W(MUZZLE + 4 * k)},{W(MUZZLE + 4 * k + 2)}" for k in range(3)] + ["        else"]
    rows += [f"        db {mx},{my}" for mx, my in muzzle] + ["        endif"]
    # (fx73) its boxes: the arcade's own in the V9990 edition, its touch by its frame ($D196, $D1B0, $D1CA, $D1EC); at 80 % he was hit and touched up to a fifth nearer than he is drawn,
    # and touched in his frame 1's pose whatever he did
    rows += ["ed_box_hd:  ; its hits ($D71A, frame 1's; 2/6 and 3/4/7/8 higher, ed_bobs): dx, dy, half w, h, 2 spare", "        if V9K"]
    rows += [f"        db {dx},{dy},{w},{h},0,0" for dx, dy, w, h in HITS] + ["        else"]
    rows += [f"        db {dx},{dy},{w},{h},0,0" for dx, dy, w, h in hits] + ["        endif"]
    rows += ["ed_bobs:  ; by body frame 1-8: its boxes' dy from frame 1's", "        if V9K"]
    rows += ["        db " + ",".join(str(v) for v in BOBS), "        else"]
    rows += ["        db " + ",".join(str(sc(v)) for v in BOBS), "        endif"]
    rows += ["        if V9K", "ed_tchi:  ; its touch ($D176): each list's place by body frame 1-4 (5-8 the same)"]
    offs = np.cumsum([0] + [1 + 4 * len(v) for v in touch9[:4]])
    rows += ["        db " + ",".join(str(int(v)) for v in offs[:4]), "ed_touch_boxes:  ; a list: how many, then dx, dy, half w, h each"]
    rows += ["        db " + ",".join(str(v) for v in [len(q), *(n for r in q for n in r)]) for q in touch9[:4]] + ["        else"]
    rows += ["ed_touch_boxes:  ; its touch ($D176, frame 1's): dx, dy, half w, h"]
    rows += [f"        db {dx},{dy},{w},{h}" for dx, dy, w, h in touch] + ["        endif"]
    (out / "ed209_tab.inc").write_text("\n".join(rows) + "\n")
    np.savez_compressed(out / "ed209.npz", **{f"c{fi}_{k}": sets[fi][k][0] for fi in range(2) for k in range(15)},
                        places=np.array(places),
                        anchors=np.array([[(s[k][1], s[k][2]) for k in range(15)] for s in sets]),
                        gun_at=np.array(gun_at), smoke_dy=np.array(smoke_dy), boxes=np.array(boxes), top=top,
                        box_w=box_w, box_h=box_h)
    rgb = shown.astype(np.uint8)
    sheet = np.zeros((256 + 4 + 234, 512 + 8), np.uint8)
    for fi in range(2):
        for k in range(15):
            pix = sets[fi][k][0]
            px, py = places[k]
            yy = py - 512 if py < 1024 else 256 + 4 + py - 1024
            sheet[yy:yy + pix.shape[0], fi * 264 + px:fi * 264 + px + pix.shape[1]] = pix
    im = Image.fromarray(rgb[sheet])
    im.resize((im.width * 2, im.height * 2), Image.NEAREST).save(out / "ed209.png")
    used = max([p[1] + sets[0][k][0].shape[0] - 1024 for k, p in enumerate(places) if p[1] >= 1024] or [0])
    print(f"{out / 'ed209.bin'}: 2 sets of {set_len} bytes ({len(blob)}); box {box_w} x {box_h} (top {top}) "
          f"{boxes}; the free page used to line {used}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
