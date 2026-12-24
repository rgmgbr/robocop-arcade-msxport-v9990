#!/usr/bin/env python3
"""ot3_layers.py: round 9's two layers as the V9990's patterns and names.

    build(fit, bk) -> a dict with everything of the layers that mkv9r9.py writes

One list of patterns serves everything: 0 the empty one, then the front's of the top row (few enough for four rows of layer A's half: A_ROW_N), then
the shaft's other ones, the city's, and those of the fight's one picture. Layer B's half has the whole list from its first row on (a name's number
there is the list's); layer A's half has the first A_ROW_N of it from number A_ROW on (a name's number there is the list's + A_ROW).

Layer B's 64 x 64 names (world row r, y = 256 + 8 r, stands in name row (r + 32) and 63, as on round 8):
- columns 0-31: the front, x 256-511, by a ring of 64 rows, 32 names a row: the shaft, and over it the top row's left part;
- columns 32-63, which the shaft never shows, hold from the set-up on what the top row needs: in name rows 40-59 THE CITY (x 336-591: column = x / 8 - 10;
  its last column, x 592-599, falls on column 0 and is written in the fight), in name rows 0-27 THE PICTURE, front and city in one at the fight's
  camera, cut on the city's grid, so that its first dot is the window's first.
Layer A: in the shaft the beams and the spike (round 8's pictures) and the lifts' cages (cages()), bank 1; on the top row the front (bank 0), column = (x - 256) / 8 and 63: x 512-767
in columns 32-63 from the set-up on, x 256-511 when he is up there, x 768-1023 in their place in the fight; in the fight the robot, in name rows 0-31.

The maps go by tiles of 2 x 2 names, blocks of 16 tiles a row."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ot3com as C  # noqa: E402
import oc3_layers as LY8  # noqa: E402

J, V = C.J, C.V
B_MOST = 640                                    # layer B's patterns at the most: rows 0-9 of its half
A_ROW, A_ROW_N = 4096, 256                      # the top row's front in layer A's half: from this number on (row 64), four rows
TALK_AT = 4352                                  # the talk's letters: row 68
CAGE_AT = 4416                                  # the lifts' cages: rows 69 and 70
CAGE_W, CAGE_H, CAGE_DX, CAGE_DY = 5, 11, -15, -79            # a cage's box in names; its corner (32 x 80 dots) from the lift's place
R0 = 4                                          # the first world row that the top row's window shows (y 288; 0-3 lie over it, always)
CITY = (336, 320, 34, 20)                       # x, y, names across, names down: what the panes ever show of it, and a column of the last tile more
CITY_COL = 10                                   # its column in layer B = x / 8 - this
PIC_ROWS = 27                                   # rows of the fight's picture: the window's lines 0-211 lie on lines 4-215 of them
BOX = (784, 288, 28, 14)                        # the talk's black box in layer A: x, y, names
TEXT_PENS = (1, 2, 5)                           # palette 5's: (230, 230, 230), black, (208, 208, 208)
TALK = ("[Nice shooting son !", "What's your name?]", "[Murphy, Alex Murphy!!]", "STAGE BONUS", "RESCUE PRESIDENT - 0123456789", "STAGE CLEAR - ", "ALL CLEAR - ")
CURSOR = 0x8B


def code_of(ch):
    """The arcade's character of a letter: ASCII, the small letters from $90 on."""
    return ord(ch) - ord("a") + 0x90 if "a" <= ch <= "z" else ord(ch)


def put(pats, img):
    """The names of an image's 8 x 8 cells; new patterns go to the list's end."""
    h, w = img.shape[0] // 8, img.shape[1] // 8
    t = np.ascontiguousarray(img.astype(np.uint8)).reshape(h, 8, w, 8).transpose(0, 2, 1, 3)
    n = np.zeros((h, w), np.int64)
    for r in range(h):
        for c in range(w):
            n[r, c] = pats.setdefault(t[r, c].tobytes(), len(pats))
    return n


def picture(fit, cx=C.LOCK_CX):
    """The window's entries at a camera of the top row: the front, the city through its holes; and what is hole."""
    import ot3_bank0 as B0
    f, h = (a[C.ROW_CY + B0.R0:C.ROW_CY + B0.R1, cx:cx + 256] for a in (fit["front"], fit["hole"]))
    return np.where(h, fit["city"][B0.city_at(cx, C.ROW_CY)], f), h


def tiles(tab, names):
    """The map of a names' block by tiles of 2 x 2 (top left, top right, bottom left, bottom right); new tiles go to the table's end."""
    h, w = names.shape
    m = np.zeros((h // 2, w // 2), np.int64)
    for r in range(h // 2):
        for c in range(w // 2):
            m[r, c] = tab.setdefault(tuple(int(v) for v in names[2 * r:2 * r + 2, 2 * c:2 * c + 2].ravel()), len(tab))
    return m


def talk(fit):
    """The talk's letters in the last scene's colours: {"codes": the arcade's characters, "pats": their patterns, the first one the box's black}."""
    import v9hud
    bank = fit["banks"][-1]
    pal = C.pal()
    ent = {0: None}
    for p in TEXT_PENS:
        ent[p] = 1 + int(V.nearest(pal[16 * 5 + p][None], bank[1:])[0])
    black = ent[2]
    codes = sorted({code_of(ch) for s in TALK for ch in s if ch != " "} | {CURSOR})
    out = [np.full((8, 8), black, np.uint8)]
    for c in codes:
        q = np.asarray(v9hud.arcade_pens(J.rom(), c)).reshape(8, 8)
        out.append(np.array([[ent.get(int(v)) or black for v in row] for row in q], np.uint8))
    return {"codes": codes, "pats": out, "ent": {p: ent[p] for p in TEXT_PENS}}


def cages(bk):
    """The lifts' cages as names of layer A: {"img": its 80 x 32 entries of bank 1, those of its sprite record; "pats": the patterns, "names": by phase (4 x 11 x 5, 0 the
    empty one, k + 1 the k-th pattern)}. A lift's x is 0 modulo 16, its y even: the corner stands at dot 1 of its first column and, by the phase (y & 7) / 2, on line 1, 3, 5
    or 7 of its first row."""
    img = np.zeros((80, 32), np.uint8)
    for px, bank, fl, ox, oy in bk.recs[bk.named["CAGE"][0]]:
        assert bank == 1 and not fl
        for y, x in zip(*np.nonzero(px)):
            assert img[oy - CAGE_DY + y, ox - CAGE_DX + x] == 0, "two pieces of the cage on one dot"
            img[oy - CAGE_DY + y, ox - CAGE_DX + x] = px[y, x]
    pats, names = {bytes(64): 0}, []
    for phase in range(4):
        box = np.zeros((8 * CAGE_H, 8 * CAGE_W), np.uint8)
        box[2 * phase + 1:2 * phase + 81, 1:33] = img
        names.append(put(pats, box))
    return {"img": img, "pats": LY8.array(pats)[1:], "names": np.stack(names)}


def build(fit, bk):
    front, city, hole = fit["front"], fit["city"], fit["hole"]
    pats = {bytes(64): 0}
    y0 = C.WY0 + 8 * R0
    nS = np.zeros((C.ROWS, C.SHAFT_COLS), np.int64)
    # the top row first: layer A needs these. Its last line of names (y 504 on) shows only from the shaft: layer B's alone
    nS[R0:31] = put(pats, front[y0:C.WY0 + 8 * 31, 256:512])
    nR = np.zeros((28, 64), np.int64)
    nR[:27] = put(pats, front[y0:y0 + 8 * 27, 512:1024])
    n_row = len(pats)
    assert n_row <= A_ROW_N, ("layer A's front", n_row)
    nS[31:] = put(pats, front[C.WY0 + 8 * 31:C.WY0 + 8 * C.ROWS, 256:512])
    n_front = len(pats)
    x, y, w, h = CITY
    nC = put(pats, city[y:y + 8 * h, x:x + 8 * w])
    n_city = len(pats)
    pic, _ = picture(fit)
    img = np.zeros((8 * PIC_ROWS, 256), np.int64)
    img[4:4 + J.WINH] = pic
    # its first four lines lie over the window: as in the pattern that is there already, if there is one, else the fifth line's again
    have = np.stack([np.frombuffer(p, np.uint8).reshape(8, 8) for p in pats])
    for c in range(32):
        t = img[:8, 8 * c:8 * c + 8]
        same = np.flatnonzero((have[:, 4:] == t[4:]).all((1, 2)))
        t[:4] = have[same[0]][:4] if len(same) else t[4]
    nP = np.zeros((28, 32), np.int64)
    nP[:27] = put(pats, img)
    assert len(pats) <= B_MOST, ("layer B's patterns", len(pats))
    tab = {}
    maps = {"SMAP": tiles(tab, nS), "RMAP": np.concatenate([tiles(tab, nR[:, :32]), tiles(tab, nR[:, 32:])]), "CMAP": tiles(tab, nC[:, :32]), "PMAP": tiles(tab, nP)}
    n1 = len(tab)
    pA, gr = LY8.grid(bk)
    L = {"pats": LY8.array(pats), "counts": {"row": n_row, "front": n_front, "with the city": n_city, "all": len(pats), "tiles": n1}, "nS": nS, "nR": nR, "nC": nC, "nP": nP,
         "tab": tab, "maps": maps, "patW": LY8.array(pA), "grid": gr, "gridbox": LY8.GRID, "talk": talk(fit), "cage": cages(bk)}
    check(L, fit)
    return L


def draw(L, names, at=0):
    """The entries of a block of names by the list's patterns."""
    p = np.stack(L["pats"])[names]
    return p.transpose(0, 2, 1, 3).reshape(8 * names.shape[0], 8 * names.shape[1])


def check(L, fit):
    """The pictures again from patterns, names and tiles."""
    inv = np.array(sorted(L["tab"], key=L["tab"].get))

    def names(m):
        q = inv[m]
        n = np.zeros((2 * m.shape[0], 2 * m.shape[1]), np.int64)
        n[0::2, 0::2], n[0::2, 1::2], n[1::2, 0::2], n[1::2, 1::2] = (q[:, :, k] for k in range(4))
        return n
    m = L["maps"]
    assert (names(m["SMAP"]) == L["nS"]).all() and (names(m["CMAP"]) == L["nC"][:, :32]).all() and (names(m["PMAP"]) == L["nP"]).all()
    assert (names(m["RMAP"][:14]) == L["nR"][:, :32]).all() and (names(m["RMAP"][14:]) == L["nR"][:, 32:]).all()
    f = fit["front"]
    assert (draw(L, L["nS"])[8 * R0:] == f[C.WY0 + 8 * R0:C.WY0 + 8 * C.ROWS, 256:512]).all()
    assert (draw(L, L["nR"])[:8 * 27] == f[288:288 + 216, 512:1024]).all()
    x, y, w, h = CITY
    assert (draw(L, L["nC"]) == fit["city"][y:y + 8 * h, x:x + 8 * w]).all()
    pic, hole = picture(fit)
    assert (draw(L, L["nP"])[4:4 + J.WINH] == pic).all(), "the fight's picture is not front and city"
    assert not (pic[~hole] == 0).any()
    a = np.concatenate([L["nS"][R0:31], L["nR"][:27]], 1)
    assert a.max() < A_ROW_N and L["nR"].max() < A_ROW_N


if __name__ == "__main__":
    import json
    import ot3_bank0 as B0
    import ot3_sprites as S
    f = B0.fit(view=B0.View())
    L = build(f, S.book8())
    print("patterns", L["counts"], "walk", len(L["patW"]), "letters", len(L["talk"]["pats"]), L["talk"]["ent"])
    for n, p in (("scenery", L["pats"]), ("letters", L["talk"]["pats"])):
        raw = C.vram_rows(p)
        print(n, len(raw), [(len(z), r) for z, r in C.streams(raw, 12288)])
    raw = {k: v.astype(np.uint8).tobytes() for k, v in L["maps"].items()}
    print("maps", {k: (len(v), len(C.zx(v))) for k, v in raw.items()}, "tiles", 8 * L["counts"]["tiles"])
