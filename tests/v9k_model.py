"""The V9990 bench's expected pictures, drawn from the scene description alone (K0, 2026-11-30).

It reads tools/v9k/v9scene.py and nothing of the VRAM's layout, the registers' bit fields or openMSX's code: it is
the check that tools/v9990screen.py (a transcription of openMSX) is held to. Its rules come from the V9990
programmer's manual ([PM], msxbanzai.tni.nl/v9990/manual.html; docs/V9990_PLAN.md's ledger):
- P1 ("Pattern display function", R#13, R#17-R#24, R#27): two layers of 8x8 patterns, each a 512 x 512 image
  scrolled by its own (x, y) and wrapping; layer A in front of B, and B in front right of PRX * 64 and below
  PRY * 64 (R#27's example table: the union of the two); the front layer's colour 0 is transparent, the back
  layer's shows the backdrop (R#15); each layer one 16-colour bank.
- Sprites ("Sprite display function"): 16 x 16; "Sprites that are listed first ... have a higher priority"; "up
  to 16 sprites can be displayed on one horizontal line"; shown one line below their y; "the Sprite coordinate
  space is 1024x256 and display wrapping is done along its edges"; P = 1 puts a sprite behind the front layer; each
  sprite one of the four banks; colour 0 transparent.
  The model's reading (I): at a pixel, the first listed sprite with a colour there is the one shown or, when it is
  behind and the front layer has a colour there, hidden by the front layer (a later sprite does not show through).
  Disabled sprites on a shown line are not modelled: the scenes keep them off the picture (asserted).
- B1 at 4 bits a pixel (BP4): pixel x of line y from the scene's rows; the bank from R#13's PLTO5-4.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools", "v9k"))
import v9scene as S  # noqa: E402

W, H = 256, 212


def _sprites_on_line(sprites, y):
    on = []
    for s in sprites:
        x, sy, pat, bank, back, off = s
        if (y - (sy + 1)) % 256 < 16:
            assert not off, f"a disabled sprite on line {y}: the model does not decide that case"
            on.append(s)
    return on


def expected(scene_no, sprites_a_line=16):
    """The picture of scene scene_no: H rows of W (r, g, b) 5-bit tuples."""
    sc = S.SCENES[scene_no]
    pal = S.PALETTE
    if sc["mode"] == "B1":
        base = sc["bank"] * 16
        return [[pal[base + S.b1_row(S.b1_row_of_line(y), x)] for x in range(W)] for y in range(H)]
    a_cells, b_cells = {}, {}

    def pix(name_fn, cell_fn, cells, u, v):
        p = name_fn(u // 8, v // 8)
        if p not in cells:
            cells[p] = cell_fn(p)
        return cells[p][v % 8][u % 8]

    (ax, ay), (bx, by) = sc["scroll_a"], sc["scroll_b"]
    out = []
    for y in range(H):
        on = _sprites_on_line(sc["sprites"], y)[:sprites_a_line]
        row = []
        for x in range(W):
            a = (pix(S.a_name, S.a_cell, a_cells, (x + ax) % 512, (y + ay) % 512), sc["bank_a"])
            b = (pix(S.b_name, S.b_cell, b_cells, (x + bx) % 512, (y + by) % 512), sc["bank_b"])
            swapped = (sc["prx"] and x >= sc["prx"] * 64) or (sc["pry"] and y >= sc["pry"] * 64)
            front, back = (b, a) if swapped else (a, b)
            spr = None
            for sx, sy, pat, bank, behind, off in on:
                i = (x - sx) % 1024
                if i < 16:
                    c = S.SPRITE_CELLS[pat][(y - (sy + 1)) % 256][i]
                    if c:
                        spr = (c, bank, behind)
                        break
            if spr and not (spr[2] and front[0]):
                colour = pal[spr[1] * 16 + spr[0]]
            elif front[0]:
                colour = pal[front[1] * 16 + front[0]]
            elif back[0]:
                colour = pal[back[1] * 16 + back[0]]
            else:
                colour = pal[sc["backdrop"]]
            row.append(colour)
        out.append(row)
    return out
