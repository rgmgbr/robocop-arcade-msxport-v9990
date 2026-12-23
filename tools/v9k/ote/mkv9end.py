#!/usr/bin/env python3
"""mkv9end.py (step ote, 2026-12-23): the arcade's ending as the V9990's data: build/v9k/end (the Makefile's block for the ending).

    mkv9end.py [--portline "A|B||C"] [--thanks "A|B"] [--testers "NAME|NAME"]      (~/.venvs/msxports python; $BUILD, $OTE_OUT, $ENDING_CAP, $SET: other places)

The picture is drawn in P1, once, with the display off; from then on no command runs. What moves is layer B's scroll, 66 sprites' lines and patterns, and colours:
- layer A: the car and RoboCop, 18 x 16 cells, see-through at the car's windows; right of them 14 x 14 cells of opaque black, for layer B goes on there;
- layer B: the skyline, 64 x 14 cells, a whole turn of the plane: its scroll X alone moves it;
- the sprites: the credits' column, 9 rows of 6 at the most, a sprite two characters by two; six black ones over the window's top edge and six over its bottom edge, in front of them, cut
  the column where the arcade's window ends: 12 a line at the most. The arcade's own rows have their patterns from the start. The port's lines (otecom.py; any number of them) share the
  places of ten lines: the six patterns of a line are written, one with a picture (64 bytes in the blank behind the sprite table), while the line is still under the window;
- the palette: bank 0 the skyline's 15 colours (four of them change once amid the picture, where neither of the two colours is), bank 1 the car's 15, bank 2 the letters'. Each is the
  arcade's own, to the nearest of the chip's 5 bits. They are kept with 8 bits, for the fades count in them.

Files: v9endq.inc and v9end.inc (the equates and the tables of the bank's code, msx/v9k/v9end.asm), end0.zx0 ... (all that the V9990's memory holds, ZX0 streams for msx/v9k/v9unz.asm, whose offsets are 256 at the
most: the patterns of layer A, of layer B, of the sprites in two, the names of both layers' rows 0 to 27, the sprite table), end.json (what the model and the checks read), end.txt (a
report)."""
import argparse
import itertools
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import otecom as C  # noqa: E402
import zx0  # noqa: E402

SKY_ROWS = 14                                   # cells: the windows end at line 106 of the picture
BAND = 122                                      # the first of the lines whose blanks before them change the skyline's four colours, one each
PART, RING = 0x4000, 256                        # a stream's bytes at the most (it stands whole in one room of a bank: the Makefile's V9ENP), the unpacker's ring
A_PAT, B_PAT, S_PAT = 0x00000, 0x40000, 0x30000
NAMES_A, NAMES_B, SAT, NAME_ROWS = 0x7C000, 0x7E000, 0x3FE00, 28
ROW0 = (C.WIN + 6) // 8                         # the picture's first row of names: both layers' scroll Y is 6
BLANKS = 12                                     # rows of sprites with nothing in them before the credits' first one
TURN = 10                                       # the port's lines whose patterns stand in the memory at once: nine rows of sprites are in the table, the tenth is being written
INK, BLACK4 = {1: 1, 3: 2, 2: 3, 6: 4}, 5       # the column's pens -> bank 2's entries; the black of the covers


def cells(dots):
    """a picture's 8 x 8 cells, row by row"""
    h, w = dots.shape
    return dots.reshape(h // 8, 8, w // 8, 8).swapaxes(1, 2).reshape(-1, 8, 8)


def sheet(pats, wide, side):
    """patterns -> the bytes of a bitmap 256 dots wide, WIDE patterns a row, whole rows"""
    n = -(-len(pats) // wide) * wide
    full = np.zeros((n, side, side), int)
    full[:len(pats)] = pats
    d = full.reshape(-1, wide, side, side).swapaxes(1, 2).reshape(-1, 256)
    return (d[:, 0::2] << 4 | d[:, 1::2]).astype(np.uint8).tobytes()


def number(pats, first):
    """(the different ones behind FIRST, each cell's number)"""
    seen = {p.tobytes(): i for i, p in reversed(list(enumerate(first)))}
    out, at = list(first), []
    for p in pats:
        k = p.tobytes()
        if k not in seen:
            seen[k] = len(out)
            out.append(p)
        at.append(seen[k])
    return np.array(out), np.array(at)


def classes(dots, pal):
    """{a 5-bit colour: [the entries of the arcade's that become it, the one most seen first]}"""
    e, n = np.unique(dots[dots >= 0], return_counts=True)
    got = {}
    for k in np.argsort(-n):
        got.setdefault(tuple(int(v) for v in C.five(pal[e[k]])), []).append(int(e[k]))
    return got


def car_bank(a):
    """layer A's dots (0 see-through), bank 1's 16 colours of 8 bits, the entry of its black"""
    got = classes(a.car, a.pal)
    if len(got) > 15:
        raise ValueError(f"the car has {len(got)} colours")
    order = sorted(got, key=lambda c: (sum(c), c))
    dots = np.zeros_like(a.car)
    for i, c in enumerate(order):
        dots[np.isin(a.car, got[c])] = i + 1
    return dots, [(0, 0, 0)] + [tuple(int(v) for v in a.pal[got[c][0]]) for c in order], order.index((0, 0, 0)) + 1


def sky_bank(a):
    """layer B's dots, bank 0's 16 colours of 8 bits, and what changes at BAND: [(entry, colour)]"""
    strip = a.sky[:8 * SKY_ROWS].copy()
    strip[107:] = -1                            # (under the windows: never seen)
    got = classes(strip, a.pal)
    got.pop((0, 0, 0), None)                    # black is the backdrop's
    lines = {c: np.nonzero(np.isin(strip, es).any(1))[0] + C.WIN for c, es in got.items()}
    over, under = [c for c in got if lines[c].max() < BAND - 2], [c for c in got if lines[c].min() > BAND + 5]
    if len(got) - 15 != len(under) or len(over) < len(under):
        raise ValueError(f"the skyline: {len(got)} colours, {len(over)} only over line {BAND}, {len(under)} only under it")
    far = lambda o: sum((x - y) ** 2 for a_, b_ in zip(o, under) for x, y in zip(a_, b_))                            # noqa: E731
    pairs = list(zip(min(itertools.permutations(over, len(under)), key=far), under))                                # (the likest two share an entry)
    late = {u for _, u in pairs}
    order = sorted((c for c in got if c not in late), key=lambda c: (sum(c), c))
    dots = np.zeros_like(strip)
    for i, c in enumerate(order):
        dots[np.isin(strip, got[c])] = i + 1
    for o, u in pairs:
        dots[np.isin(strip, got[u])] = order.index(o) + 1
    col = lambda c: tuple(int(v) for v in a.pal[got[c][0]])                                                         # noqa: E731
    return dots, [(0, 0, 0)] + [col(c) for c in order] + [(0, 0, 0)] * (15 - len(order)), sorted((order.index(o) + 1, col(u)) for o, u in pairs)


def inked(col):
    """the column's dots by their pens -> by bank 2's entries (pen 4 is black on black: nothing)"""
    ink = np.zeros(16, int)
    for p, e in INK.items():
        ink[p] = e
    if set(np.unique(col)) - set(INK) - {0, 4}:
        raise ValueError("the credits: a pen without a colour")
    return ink[col]


def letters(a):
    """(the sprites' patterns: 0 nothing, 1 the cover, the arcade's lines', then the places of ten lines of the port's; the rows of 6 numbers, the first one's upper half before the credits'
    first line; what the code needs of the port's lines)"""
    col, n, first = inked(a.column()), len(a.lines), a.first
    for k in range(n):
        col[8 * (first + 2 * k):8 * (first + 2 * k) + 8] = 0
    d = np.concatenate([np.zeros((8, 8 * C.CW), int), col])
    d = np.concatenate([d, np.zeros((-len(d) % 16, d.shape[1]), int)])
    c = d.reshape(len(d) // 16, 16, C.CW // 2, 16).swapaxes(1, 2).reshape(-1, 16, 16)
    pats, at = number(c, [np.zeros((16, 16), int), np.full((16, 16), BLACK4)])
    rows, base, q = at.reshape(-1, C.CW // 2), -(-len(pats) // 16) * 16, (first + 1) // 2
    own = dict(row=q, lines=n, base=base, low=1 - first % 2)                                                        # (row q: the column's lines 16 q - 8 to 16 q + 7)
    if rows[q:q + n].any():
        raise ValueError("the port's lines: an arcade's line in a row of theirs")
    if n:
        if base + 6 * TURN > 256:
            raise ValueError(f"the letters: {base} patterns and the port's {6 * TURN}")
        rows[q:q + n] = base + 6 * (np.arange(n) % TURN)[:, None] + np.arange(6)
        pats = np.concatenate([pats, np.zeros((base + 6 * TURN - len(pats), 16, 16), int)])
    codes = [a.rows[first + 2 * k] for k in range(n)]
    signs = [" "] + sorted(set("".join(codes)) - {" "})
    own["glyphs"] = [int(v) for s in signs for v in pairs(inked(a.glyph(s)))]
    own["text"] = [[signs.index(s) for s in t] for t in codes]
    return pats, rows, own


def pairs(g):
    """a sign's 8 x 8 dots -> its 32 bytes"""
    return (g[:, 0::2] << 4 | g[:, 1::2]).ravel()


def packed(b):
    z = zx0.pack(b, max_offset=RING)
    if zx0.unpack(z) != b:
        raise ValueError("a stream does not give its bytes back")
    return z


def names(at, wide, black=0):
    """a layer's names, rows 0 to 27: the picture's from column 0 on, BLACK right of it"""
    n = np.zeros((NAME_ROWS, 64), "<u2")
    n[ROW0:ROW0 + len(at) // wide, :wide] = at.reshape(-1, wide)
    if black:
        n[ROW0:ROW0 + SKY_ROWS, wide:32] = black
    return n


def table():
    """the sprite table's 125 entries (Y less one, pattern, X, attribute): the 12 covers, 9 rows of 6 without a letter yet, the rest hidden"""
    x = [C.TEXT_X + 16 * k for k in range(6)]
    t = [(C.WIN - 17, 1, k, 0x80) for k in x] + [(C.WIN + C.PIC_H - 1, 1, k, 0x80) for k in x] + [(C.WIN - 9 + 16 * r, 0, k, 0x80) for r in range(9) for k in x]
    return bytes(v for e in t + [(0xE0, 0, 0, 0x10)] * (125 - len(t)) for v in e)


def make(*own_):
    a = C.Arcade(*own_)
    bdots, bank0, band = sky_bank(a)
    adots, bank1, black = car_bank(a)
    spr, rows, own = letters(a)
    bank2 = [(0, 0, 0)] + [C.E.PENS[p] for p in INK] + [(0, 0, 0)] * 11
    apat, aname = number(cells(adots), [np.zeros((8, 8), int), np.full((8, 8), black)])
    bpat, bname = number(cells(bdots), [np.zeros((8, 8), int)])
    sp = sheet(spr, 16, 16)
    parts = [(A_PAT, sheet(apat, 32, 8)), (B_PAT, sheet(bpat, 32, 8))] + [(S_PAT + i, sp[i:i + PART]) for i in range(0, len(sp), PART)]
    parts += [(NAMES_A, names(aname, 18, 1).tobytes()), (NAMES_B, names(bname, 64).tobytes()), (SAT, table())]
    return dict(banks=[bank0, bank1, bank2], band=band, rows=rows, own=own, ext=a.ext, texts=[*own_, *[""] * (3 - len(own_))], n=(len(apat), len(bpat), len(spr)), parts=parts)


def equates(d):
    """v9endq.inc: what the code asks before its tables"""
    q = (("EZ_BL", BAND - 1, "the line interrupt of the change amid the picture"), ("EZ_WY", C.WIN, "the window's first line"), ("EZ_TX", C.TEXT_X, "the credits' x"),
         ("EZ_SY", 8 * ROW0 - C.WIN, "both layers' scroll Y"), ("EZ_NP", len(d["parts"]), "the streams"), ("EZ_NIN", FADE, "state 2's steps of three frames"),
         ("EZ_EXT", d["ext"], "the arcade's frames that the port's lines add to state 4"), ("EZ_RN", d["own"]["lines"], "the port's lines,"),
         ("EZ_RQ", BLANKS + d["own"]["row"], "  the first one's row in ez_rows,"), ("EZ_RP", d["own"]["base"], "  the first of their patterns (ten lines take turns),"),
         ("EZ_RH", 4 * d["own"]["low"], "  a line's half of them: 0 the upper, 4 the lower (a high byte)"))
    return "; build/v9k/end/v9endq.inc: written by tools/v9k/ote/mkv9end.py (msx/v9k/v9end.asm)\n" + "".join(f"{n + ':':10} equ {v:<16}; {t}\n" for n, v, t in q)


def inc(d, z):
    """v9end.inc: the bank's tables"""
    db = lambda v, n=16: "".join("        db " + ",".join(map(str, v[i:i + n])) + "\n" for i in range(0, len(v), n))      # noqa: E731
    flat = lambda c: [int(v) for k in c for v in k]                                                                    # noqa: E731
    line = lambda t: list(t) + [255] * (FADE - len(t))                                                                 # noqa: E731
    top = d["banks"][0]
    return "".join((
        "; build/v9k/end/v9end.inc: written by tools/v9k/ote/mkv9end.py (msx/v9k/v9end.asm)\n",
        "ez_zt:                          ; the streams: A18-A16, A15-A0, the bank, the place at 8000h\n",
        *(f"        db {at >> 16}\n        dw {at & 0xFFFF}\n        db V9EN{i}_BANK\n        dw V9EN{i}_AT             ; {len(b)} B, {len(s)} packed\n" for i, ((at, b), s) in enumerate(zip(d["parts"], z))),
        "ez_base:                        ; the banks 0 to 2, 8 bits a channel\n", *(db(flat(b), 12) for b in d["banks"]),
        "ez_bnd:                         ; from the change on: the entry x 4, its colour; then the same entries' over it\n",
        db(flat((4 * e, *c) for e, c in d["band"]), 4), db(flat((4 * e, *top[e]) for e, _ in d["band"]), 4),
        "ez_rows:                        ; the rows of sprites: 6 patterns each\n", db([0] * (6 * BLANKS) + d["rows"].ravel().tolist(), 24),
        "ez_txt:                         ; the port's lines: 12 signs each,\n", *(db(t, 12) for t in d["own"]["text"]),
        "ez_gly:                         ;   and the signs: 32 bytes each, the first one empty\n", db(d["own"]["glyphs"], 32),
        "ez_in:                          ; state 2's levels: the letters', the car's, the skyline's\n", *(db(line(C.IN2[g][1]), 30) for g in "TAB"),
        "ee_out:                         ; state 1's: the texts', the sprites', the layers'\n", *(db(list(C.OUT1[g][1]) + [255], 20) for g in "TSA")))


FADE = 29                                       # state 2's steps of three frames


def main():
    ap = argparse.ArgumentParser()
    for t in ("portline", "thanks", "testers"):
        ap.add_argument("--" + t, default="")
    d = make(*(getattr(ap.parse_args(), t) for t in ("portline", "thanks", "testers")))
    out = C.OUT
    out.mkdir(parents=True, exist_ok=True)
    for f in out.glob("end*.zx0"):
        f.unlink()
    with ProcessPoolExecutor(3) as ex:
        z = list(ex.map(packed, [b for _, b in d["parts"]]))
    for i, s in enumerate(z):
        (out / f"end{i}.zx0").write_bytes(s)
    (out / "v9endq.inc").write_text(equates(d))
    (out / "v9end.inc").write_text(inc(d, z))
    js = {k: v.tolist() if isinstance(v, np.ndarray) else v for k, v in d.items() if k != "parts"}
    js["parts"] = [(at, len(b)) for at, b in d["parts"]]
    (out / "end.json").write_text(json.dumps(js))
    five = lambda b: " ".join("%d.%d.%d" % tuple(C.five(c)) for c in b)                                               # noqa: E731
    rep = ["patterns: layer A %d, layer B %d, sprites %d; rows of sprites %d" % (*d["n"], len(d["rows"])),
           "streams: " + ", ".join(f"{at:05X}h {len(b)} -> {len(s)}" for (at, b), s in zip(d["parts"], z)) + f": {sum(len(b) for _, b in d['parts'])} -> {sum(map(len, z))} B",
           *(f"bank {i}: {five(b)}" for i, b in enumerate(d["banks"])),
           "from line %d on: " % BAND + ", ".join("%d: %d.%d.%d" % (e, *C.five(c)) for e, c in d["band"]),
           "the port's lines: {lines}, from row {row} on, their patterns from {base} on".format(**d["own"]) + f"; state 4 longer by {d['ext']} of the arcade's frames"]
    (out / "end.txt").write_text("\n".join(rep) + "\n")
    print("\n".join(rep))


if __name__ == "__main__":
    try:
        main()
    except ValueError as e:
        sys.exit(f"mkv9end: {e}")
