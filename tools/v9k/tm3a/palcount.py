#!/usr/bin/env python3
"""TM3A (2026-12-03): can the play's palette hold every colour test ROM 26 shows with no write during the picture?

    palcount.py BUILD_V9K [--json OUT]

BUILD_V9K is a build's build/v9k (game/: layers_final.npz, v9h.bin, v9k.inc, v9game.json; map1/: hud.npz). For every
camera of map 1 (the window's world x, as tools/v9k/v9win.py walks them) it collects the colours (5-bit RGB) each
element shows over the whole picture, with each line's palette as test ROM 26's bands give it (the design lines: the
top from the vertical blank's runs, MID/MIDL at 32, LT at 55, CAR at 120, LOW at 192):
- layer A (bank 1): the play's colours of the entries its pixels show, the traffic light's own (v9win's LIGHT lines),
  the police car's two (entries 7 and 15 on the car's lines);
- layer B (bank 0): the back's play colours where layer A is transparent, the light's own, the car's 15;
- the HUD's sprites (hud.npz: the top group with the blank's colours, the bottom group with LOW's) and the bottom
  HUD's bars (v9win's BARS entries, LOW's colours);
- the characters: banks 2-3, every entry 1-15 (each arcade palette whole in one bank: every one may be on screen).
With one palette for the whole picture (and one R#13, as the reference game), the picture needs: layer A <= 15 colours,
layer B <= 15, every sprite's colours in one bank, all of them in 60 entries (each bank's entry 0 is transparent).
"""
import json
import sys
import numpy as np

sys.path.insert(0, __file__.rsplit("/", 2)[0])
from v9win import LT_CAMS, LIGHT, CAR_LINES, BARS  # noqa: E402

DESIGN = {"MID": 32, "LT": 55, "CAR": 120, "LOW": 192}


def runs(h, inc, name, extra=0):
    p = inc["V9_SW_" + name]
    n0 = h[p]
    p += 1
    out = []
    for _ in range(n0 + extra):
        ptr, n = h[p], h[p + 1]
        b, e0 = (ptr >> 2) // 16, (ptr >> 2) % 16
        out.append((b, e0, [tuple(h[p + 2 + 3 * i:p + 5 + 3 * i]) for i in range(n // 3)]))
        p += 2 + n
    return out


def apply(pal, rs):
    pal = list(pal)
    for b, e0, cols in rs:
        for i, c in enumerate(cols):
            pal[16 * b + e0 + i] = c
    return pal


def main(argv):
    G = argv[1]
    h = open(f"{G}/game/v9h.bin", "rb").read()
    inc = {}
    for ln in open(f"{G}/game/v9k.inc"):
        if ": equ" in ln:
            v = ln.split("equ")[1].split(";")[0].strip()
            if v.lstrip("-").isdigit():
                inc[ln.split(":")[0]] = int(v)
    base = [tuple(h[2 + 3 * i:5 + 3 * i]) for i in range(64)]
    blank_n = runs(h, inc, "BLANK")
    blank_l = runs(h, inc, "BLANK", inc["V9_NLT_B"])
    top = {"normal": apply(base, blank_n), "car": apply(base, blank_n), "light": apply(base, blank_l)}
    play = {"normal": apply(top["normal"], runs(h, inc, "MID")), "light": apply(top["light"], runs(h, inc, "MIDL"))}
    play["car"] = play["normal"]
    lt = apply(play["light"], runs(h, inc, "LT"))
    car = apply(play["car"], runs(h, inc, "CAR"))
    low = {c: apply(car if c == "car" else lt if c == "light" else play[c], runs(h, inc, "LOW")) for c in top}

    def line_pal(cls, y):
        if y >= DESIGN["LOW"]:
            return low[cls]
        if cls == "car" and y >= DESIGN["CAR"]:
            return car
        if cls == "light" and y >= DESIGN["LT"]:
            return lt
        return play[cls] if y >= DESIGN["MID"] else top[cls]

    # the HUD's colours: its sprites (top from the blank, bottom from LOW) and the bottom bars
    hd = np.load(f"{G}/map1/hud.npz", allow_pickle=True)
    hud_top, hud_bot = {}, {}
    for s in hd["sprites"]:
        for cid, _x, y, b in s:
            es = set(hd["cells"][cid].ravel().tolist()) - {0}
            for e in es:
                (hud_top if y < 100 else hud_bot)[(int(b), int(e))] = 1
    hudc = {"top": {}, "bottom": {}}
    for (b, e) in hud_top:
        hudc["top"].setdefault(top["normal"][16 * b + e], set()).add((b, e))
    for (b, e) in hud_bot:
        hudc["bottom"].setdefault(low["normal"][16 * b + e], set()).add((b, e))
    for e in BARS:
        hudc["bottom"].setdefault(low["normal"][16 + e], set()).add((1, e))
    chars = {}
    for b in (2, 3):
        for e in range(1, 16):
            chars.setdefault(base[16 * b + e], set()).add((b, e))

    d = np.load(f"{G}/game/layers_final.npz")
    car_x = 295 + inc["V9_CAR_X1"]

    def img(p, c):
        n, r = c.shape
        return p[c.T].transpose(0, 2, 1, 3).reshape(r * 8, n * 8)
    fimg, bimg = img(d["FP"], d["FCOL"]), img(d["BPAT"], d["BCOL"])
    fx0, fy0 = d["front_box"][:2]
    bx0, by0 = d["back_box"][:2]
    rows = np.arange(212) + int(d["scroll_y"])
    fw, bw = fimg[rows - fy0], bimg[rows - by0]
    # per-line palettes as arrays [cls][y][entry] -> colour id
    allc = sorted(set(top["normal"]) | set(top["light"]) | set(play["light"]) | set(lt) | set(car) |
                  set(low["normal"]) | set(base))
    cid = {c: i for i, c in enumerate(allc)}
    lp = {cls: np.array([[cid[c] for c in line_pal(cls, y)] for y in range(212)]) for cls in top}
    out = []
    for f in range(int(d["camf"].min()), int(d["camf"].max()) + 1):
        cls = "car" if f < car_x else "light" if LT_CAMS[0] <= f <= LT_CAMS[1] else "normal"
        fa = fw[:, f - fx0:f - fx0 + 256].astype(np.int64)
        ya = np.repeat(np.arange(212)[:, None], 256, axis=1)
        a_cols = set(np.unique(lp[cls][ya[fa > 0], 16 + fa[fa > 0]]).tolist())
        if cls == "car":
            b_cols = set(cid[c] for c in car[1:16])                      # the car's body: bank 0's 15 (v9win)
        else:
            b = 256 + (f - 256) // 4
            ba = bw[:, b - bx0:b - bx0 + 256].astype(np.int64)
            m = (fa == 0) & (ba > 0)
            b_cols = set(np.unique(lp[cls][ya[m], ba[m]]).tolist())
        out.append((f, cls, a_cols, b_cols))
    H = set(cid.get(c, -1) for c in list(hudc["top"]) + list(hudc["bottom"]))
    newc = [c for c in list(hudc["top"]) + list(hudc["bottom"]) + list(chars) if c not in cid]
    for c in newc:
        cid[c] = len(allc)
        allc.append(c)
    H = set(cid[c] for c in list(hudc["top"]) + list(hudc["bottom"]))
    C = set(cid[c] for c in chars)
    print(f"HUD colours: top {len(hudc['top'])}, bottom {len(hudc['bottom'])}, both {len(H)}; characters {len(C)} "
          f"(banks 2-3, 30 entries); HUD and characters share {len(H & C)}: "
          f"{[allc[i] for i in sorted(H & C)]}")
    print("HUD top:", {c: sorted(v) for c, v in hudc["top"].items()})
    print("HUD bottom:", {c: sorted(v) for c, v in hudc["bottom"].items()})
    summ = {}
    worst = {}
    for f, cls, A, B in out:
        U = A | B | H | C
        key = (cls, len(A), len(B), len(U))
        summ.setdefault(key, []).append(f)
        over = len(U) - 60
        if over > worst.get(cls, (-99,))[0]:
            worst[cls] = (over, f, len(A), len(B), len(A | B), len((A | B) & (H | C)), len(H - A - B - C))
    print("cls |A| |B| |union| cameras")
    for k in sorted(summ):
        fs = summ[k]
        print(k, f"{fs[0]}-{fs[-1]} ({len(fs)})")
    for cls, w in worst.items():
        print(f"worst {cls}: over 60 by {w[0]} at camera {w[1]}: A {w[2]}, B {w[3]}, layers {w[4]}, layers shared with "
              f"HUD/characters {w[5]}, HUD colours in no layer or character bank {w[6]}")
    if "--json" in argv:
        json.dump({"cams": [(f, cls, sorted(A), sorted(B)) for f, cls, A, B in out], "colours": allc,
                   "hud_top": [[list(c), sorted(v)] for c, v in hudc["top"].items()],
                   "hud_bottom": [[list(c), sorted(v)] for c, v in hudc["bottom"].items()],
                   "chars": [[list(c), sorted(v)] for c, v in chars.items()]},
                  open(argv[argv.index("--json") + 1], "w"))


if __name__ == "__main__":
    main(sys.argv)
