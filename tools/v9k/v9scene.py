"""The V9990 bench's scenes, described once (K0, 2026-11-30; docs/V9990_PLAN.md).

Every pixel of every scene follows from this description, and two readers use it:
- tools/v9k/mkv9test.py encodes it into the test ROM's uploads (VRAM bytes, registers, palette), from the
  layouts of the V9990 programmer's manual;
- tests/v9k_model.py draws the expected pictures from it, from the manual's display rules, with no VRAM layout.
tools/v9990screen.py, the renderer of openMSX's dumps, reads neither: it sees only a dump.

The scenes are the bench's own test patterns: no arcade data.
"""

# The 64 palette entries (5-bit R, G, B), all different: entries i and i + 32 differ in blue.
PALETTE = [((i * 9 + 2) % 32, (i * 5 + 7) % 32, (i // 32) * 16 + (i * 3) % 16) for i in range(64)]


def a_cell(p):
    """Layer A's 8x8 pattern number p (colour indexes 0-15; 0 is transparent in front)."""
    rows = []
    for y in range(8):
        row = []
        for x in range(8):
            if p == 0:
                c = 0
            elif x in (0, 7) or y in (0, 7):
                c = 1 + (p + x + 2 * y) % 15
            elif x == y:
                c = 1 + (3 * p) % 15
            elif x + y == 7 and p % 2:
                c = 1 + (p + 5) % 15
            else:
                c = 0
            row.append(c)
        rows.append(row)
    return rows


def b_cell(p):
    """Layer B's 8x8 pattern number p (0 shows the backdrop when B is behind)."""
    rows = []
    for y in range(8):
        row = []
        for x in range(8):
            if p == 0 or (p + y) % 4 == 0 or (x == 3 and p % 3 == 0):
                c = 0
            else:
                c = 1 + (p * 3 + x * 2 + y) % 15
            row.append(c)
        rows.append(row)
    return rows


def a_name(col, row):
    """The pattern number at layer A's name-table cell (col, row), 64 x 64 cells: some high numbers (bits 10-12)."""
    if (col * 7 + row * 3) % 5 == 0:
        return 0
    if (col + row) % 11 == 0:
        return 1100
    if (col * row) % 13 == 1:
        return 4100
    if (col + 2 * row) % 17 == 3:
        return 45
    return 1 + (col * 5 + row * 3) % 12


def b_name(col, row):
    """The pattern number at layer B's cell (col, row): B's numbers go up to 7679."""
    if (col + row * 2) % 7 == 0:
        return 0
    if (col * 3 + row) % 19 == 5:
        return 2000
    if (col + row) % 23 == 7:
        return 7000
    return 1 + (col * 3 + row * 5) % 10


def _cell16(f):
    return [[f(x, y) for x in range(16)] for y in range(16)]


def _flag(x, y):            # left and right differ: the mirrored copy must show it
    if x < 3:
        return 1 + y % 15
    if y < 4 and x < 12:
        return 1 + (x + y) % 15
    if 6 <= y < 9 and x < 9:
        return 15 - x % 15
    if y == 13 and x > 10:
        return 7
    return 0


def _block(x, y):           # opaque, every pixel's colour from its place
    return 1 + (x + 3 * y) % 15


def _ring(x, y):
    d = (2 * x - 15) ** 2 + (2 * y - 15) ** 2
    return 1 + (x * y) % 15 if 100 <= d <= 225 else 0


def _band(x, y):
    return 1 + x % 15 if abs(x - y) <= 2 else 0


# The sprite cells by pattern number (16 x 16). Cell 1 is cell 0 mirrored: the ROM builds it on the R800
# (the V9990 has no mirror bit), the model mirrors cell 0.
SPRITE_CELLS = {0: _cell16(_flag), 2: _cell16(_block), 17: _cell16(_ring), 250: _cell16(_band)}
SPRITE_CELLS[1] = [row[::-1] for row in SPRITE_CELLS[0]]
MIRRORED = {1: 0}           # built by the ROM: cell -> its source

# A sprite: (x, y, pattern, palette bank, behind layer A, disabled), in the sprite space (x 0-1023, y 0-255);
# a sprite shows one line below its y. PARK: an unused entry, below the picture and disabled.
PARK = (0, 220, 0, 0, False, True)


def _line(y, back_odd):
    """17 sprites on the lines y+1 to y+16, 14 pixels apart (each over its neighbour by 2), every bank."""
    return [(4 + 14 * i, y, 2 if i % 2 == 0 else 17, i % 4, back_odd and i % 2 == 1, False) for i in range(17)]


SPRITES_1 = _line(99, False) + [
    (40, 30, 0, 1, False, False),       # 17: cell 0
    (60, 30, 1, 1, False, False),       # 18: its mirrored copy
    (100, 40, 2, 3, True, False),       # 19: behind layer A
    (106, 46, 17, 0, False, False),     # 20: in front, but after 19 in the table: 19's pixels hide it
    (150, 40, 250, 2, False, False),    # 21
    (1016, 60, 2, 3, False, False),     # 22: x = -8 (the 1024-wide space wraps)
    (200, 250, 0, 0, False, False),     # 23: y = 250: lines 251-255, then 0-10 (the 256-line space wraps)
    (250, 150, 17, 2, False, False),    # 24: cut by the right edge
    (300, 150, 2, 1, False, False),     # 25: x = 300, off the picture
]
SPRITES_1 += [PARK] * (125 - len(SPRITES_1))

SPRITES_2 = _line(180, True) + [
    (200, 20, 0, 2, False, False),
    (220, 20, 1, 2, False, False),
    (120, 120, 2, 1, True, False),      # behind, across x = 128 where layer B comes in front (PRX = 2)
    (126, 126, 17, 3, False, False),
    (60, 100, 250, 0, True, False),
    (1020, 5, 17, 1, False, False),     # x = -4
    (30, 255, 2, 2, False, False),      # y = 255: lines 0-15
    (240, 200, 0, 3, False, False),
    (512, 100, 2, 0, False, False),     # off the picture
]
SPRITES_2 += [PARK] * (125 - len(SPRITES_2))


def b1_row(k, x):
    """B1's row pattern k (0-7) at pixel x: colour indexes 1-15 (index 0 is left out: the manual does not say
    whether B1 shows it as a colour or as the backdrop)."""
    return 1 + (x * (k + 1) + 5 * k + (x >> 4)) % 15


def b1_row_of_line(y):
    return (y + (y >> 3)) % 8


# The scenes. P1: each layer's scroll (x, y) in its 512 x 512 image, its palette bank, the backdrop (a palette
# entry), the priority switch (prx, pry: B in front right of prx * 64 and below pry * 64; 0 = never).
# Frames: the frames each scene is held (tools/v9k/mkv9test.py places the dumps in them).
SCENES = {
    1: dict(mode="P1", scroll_a=(300, 270), scroll_b=(77, 333), bank_a=1, bank_b=2, backdrop=42,
            prx=0, pry=0, sprites=SPRITES_1),
    2: dict(mode="P1", scroll_a=(13, 500), scroll_b=(511, 5), bank_a=3, bank_b=0, backdrop=5,
            prx=2, pry=3, sprites=SPRITES_2),
    3: dict(mode="B1", depth=4, bank=2, backdrop=9),
}
