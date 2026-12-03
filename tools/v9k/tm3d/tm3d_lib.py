#!/usr/bin/env python3
"""TM3D (2026-12-03): the play's palette with no write during the picture, the data side.

- model(G): map 1's colours by camera and element as test ROM 26 shows them, from a build's build/v9k (G), with each
  line's palette as its bands give it (TM3A's model, tools/v9k/tm3a/palcount.py: the design lines). Per camera (the
  window's world x, 256-1536): layer A's and layer B's colours with their pixel counts; the HUD's cells (hud.npz, every
  snapshot) with their colours; the bottom HUD's bars (tools/v9k/v9win.py BARS: layer A's bank under LOW's colours);
  the characters' 30 colours (banks 2-3, every entry).
- render_tagged(prefix): a V9990 dump (tools/openmsx_game.tcl rg_dump9) rendered as tools/v9990screen.py renders P1
  (its bands: what test ROM 26 shows), with each pixel's source: the backdrop, layer A, layer B or a sprite (its bank).
- camera_of(dump, model): the dump's camera, by matching its layer A's indices against layers_final.npz's front.
A colour is a 5-bit (r, g, b) tuple throughout.
"""
import os
import sys
from collections import Counter

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
V9K = os.path.dirname(HERE)
TOOLS = os.path.dirname(V9K)
for _p in (os.path.join(V9K, "tm3a"), V9K, TOOLS):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import palcount as PC  # noqa: E402
import v9990screen as VS  # noqa: E402
from v9win import BARS, LT_CAMS  # noqa: E402

CAR_W = 300          # I: the car's 15 colours' pixels a camera (palcount counts them without pixels)
BAR_W = 200          # I: each bar entry's pixels a picture (the bars' cells are dynamic, not in hud.npz)
FIGHT = 1536         # the camera of ED-209's fight (TM3A)
# (TM3D) the traffic light's part in layer B (msx/v9k/v9r.asm lt_vbl writes it into the back's ring at the light's
# cameras; layers_final.npz's back has no such block, so TM3A's count left it out): its colours in bank 0's light
# entries (v9win.LIGHT: 1 and 3 on lines 0-30, 6-8 on lines 36-43), with the pixels the walk's dumps show at cameras
# 627-808 (TM3B's WN, p1t00180-p1t00300; I: the same at every camera of the light)
LIGHT_B = {(11, 7, 0): 97, (4, 2, 0): 86, (2, 2, 0): 3, (0, 0, 4): 2, (9, 9, 7): 2}


class Model:
    pass


def model(G):
    M = Model()
    h = open(f"{G}/game/v9h.bin", "rb").read()
    inc = {}
    for ln in open(f"{G}/game/v9k.inc"):
        if ": equ" in ln:
            v = ln.split("equ")[1].split(";")[0].strip()
            if v.lstrip("-").isdigit():
                inc[ln.split(":")[0]] = int(v)
    base = [tuple(h[2 + 3 * i:5 + 3 * i]) for i in range(64)]
    R = lambda n, e=0: PC.runs(h, inc, n, e)  # noqa: E731
    top = {"normal": PC.apply(base, R("BLANK")), "light": PC.apply(base, R("BLANK", inc["V9_NLT_B"]))}
    top["car"] = top["normal"]
    play = {"normal": PC.apply(top["normal"], R("MID")), "light": PC.apply(top["light"], R("MIDL"))}
    play["car"] = play["normal"]
    lt = PC.apply(play["light"], R("LT"))
    car = PC.apply(play["car"], R("CAR"))
    low = {c: PC.apply(car if c == "car" else lt if c == "light" else play[c], R("LOW")) for c in top}
    D = PC.DESIGN

    def line_pal(cls, y):
        if y >= D["LOW"]:
            return low[cls]
        if cls == "car" and y >= D["CAR"]:
            return car
        if cls == "light" and y >= D["LT"]:
            return lt
        return play[cls] if y >= D["MID"] else top[cls]
    M.base, M.top, M.play, M.lt, M.car, M.low, M.inc = base, top, play, lt, car, low, inc
    M.chars = {b: [base[16 * b + e] for e in range(1, 16)] for b in (2, 3)}
    # the HUD's cells: (group, bank) -> Counter colour -> pixels over hud.npz's snapshots
    hd = np.load(f"{G}/map1/hud.npz", allow_pickle=True)
    M.hud_cells = []                    # (cid, x, y, bank, group, {colour: pixels})
    uses = Counter()
    for s in hd["sprites"]:
        for cid, x, y, b in s:
            uses[(int(cid), int(x), int(y), int(b))] += 1
    M.hud_snapshots = len(hd["sprites"])
    for (cid, x, y, b), n in sorted(uses.items()):
        grp = "top" if y < 100 else "bottom"
        pal = top["normal"] if grp == "top" else low["normal"]
        cnt = Counter()
        for e, k in zip(*np.unique(hd["cells"][cid], return_counts=True)):
            if e:
                cnt[pal[16 * b + int(e)]] += int(k) * n
        M.hud_cells.append((cid, x, y, b, grp, dict(cnt)))
    M.bars = {low["normal"][16 + e]: BAR_W * M.hud_snapshots for e in BARS}
    M.hud = {"top": Counter(), "bottom": Counter()}
    for *_r, grp, cnt in M.hud_cells:
        M.hud[grp].update(cnt)
    M.hud["bottom"].update(M.bars)
    # the layers, camera by camera
    d = np.load(f"{G}/game/layers_final.npz")
    M.car_x = 295 + inc["V9_CAR_X1"]

    def img(p, c):
        n, r = c.shape
        return p[c.T].transpose(0, 2, 1, 3).reshape(r * 8, n * 8)
    fimg, bimg = img(d["FP"], d["FCOL"]), img(d["BPAT"], d["BCOL"])
    M.fx0, fy0 = (int(v) for v in d["front_box"][:2])
    bx0, by0 = (int(v) for v in d["back_box"][:2])
    rows = np.arange(212) + int(d["scroll_y"])
    M.fw, bw = fimg[rows - fy0], bimg[rows - by0]
    allc = sorted(set(c for p in list(top.values()) + list(play.values()) + [lt, car] + list(low.values()) for c in p))
    cid = {c: i for i, c in enumerate(allc)}
    lp = {cls: np.array([[cid[c] for c in line_pal(cls, y)] for y in range(212)]) for cls in top}
    ya = np.repeat(np.arange(212)[:, None], 256, axis=1)
    M.cams = []                         # (f, cls, {colour: px} layer A, {colour: px} layer B)
    for f in range(int(d["camf"].min()), int(d["camf"].max()) + 1):
        cls = ("car" if f < M.car_x else "light" if LT_CAMS[0] <= f <= LT_CAMS[1] else "normal")
        fa = M.fw[:, f - M.fx0:f - M.fx0 + 256].astype(np.int64)
        m = fa > 0
        ca = np.bincount(lp[cls][ya[m], 16 + fa[m]], minlength=len(allc))
        A = {allc[i]: int(ca[i]) for i in np.nonzero(ca)[0]}
        if cls == "car":
            B = {c: CAR_W for c in car[1:16]}
        else:
            b = 256 + (f - 256) // 4
            ba = bw[:, b - bx0:b - bx0 + 256].astype(np.int64)
            mb = (fa == 0) & (ba > 0)
            cb = np.bincount(lp[cls][ya[mb], ba[mb]], minlength=len(allc))
            B = {allc[i]: int(cb[i]) for i in np.nonzero(cb)[0]}
            if cls == "light":
                for c, n in LIGHT_B.items():
                    B[c] = B.get(c, 0) + n
        M.cams.append((f, cls, A, B))
    lc = {top["light"][1], top["light"][3]} | {play["light"][e] for e in (6, 7, 8)}
    assert set(LIGHT_B) == lc, (sorted(lc), sorted(LIGHT_B))
    return M


def cam_class(M, f):
    if f >= FIGHT:
        return "fight"
    return "car" if f < M.car_x else "light" if LT_CAMS[0] <= f <= LT_CAMS[1] else "normal"


def render_tagged(prefix):
    """(pic, tag, d): pic[y][x] the colour test ROM 26 shows; tag[y][x] = ('d',) the backdrop, ('A', entry),
    ('B', entry) or ('S', bank, entry, sprite number). v9990screen.render_p1's code, with the sources kept."""
    d = VS.load(prefix)
    r = d.regs
    pals = VS.line_palettes(d)
    ax, ay, bx, by = VS.scroll(r)
    t = r[27] & 0x03
    prio_x0 = 256 if t == 0 else t << 6
    t = r[27] & 0x0C
    prio_y = 256 if t == 0 else t << 4
    off = r[13] & 0x0F
    pal_a, pal_b = (off & 0x03) << 4, (off & 0x0C) << 2
    rmask = VS.roll_mask(r, 0x1FF)
    window = (r[25] & 0x0E) << 14
    pic, tag = [], []
    for y in range(VS.H):
        pal = pals[y]
        prio_x = 0 if y >= prio_y else prio_x0
        end1 = max(0, min(prio_x, VS.W))
        day = (ay & ~rmask & 0x1FF) + ((y + ay) & rmask)
        dby = (y + by) & 0x1FF
        line, tl, info = [], [], []
        for x in range(VS.W):
            pa = VS.layer_index(d, 0x7C000, 0x00000, (x + ax) & 511, day)
            pb = VS.layer_index(d, 0x7E000, 0x40000, (x + bx) & 511, dby)
            if x < end1:
                back, bpal, bt, front, fpal, ft = pb, pal_b, "B", pa, pal_a, "A"
            else:
                back, bpal, bt, front, fpal, ft = pa, pal_a, "A", pb, pal_b, "B"
            if back == 0:
                c, tg = pal[r[15] & 63], ("d",)
            else:
                c, tg = pal[bpal + back], (bt, back)
            if front:
                c, tg = pal[fpal + front], (ft, front)
            line.append(c)
            tl.append(tg)
            info.append(1 if front else 0)
        if not r[8] & 0x40:
            _sprites(d, pal, window, y, line, tl, info)
        pic.append(line)
        tag.append(tl)
    return pic, tag, d


def _sprites(d, pal, window, y, line, tl, info):
    table = 0x3FE00
    visible, index_max = [], VS.SPRITES_A_LINE
    for s in range(125):
        a = table + 4 * s
        sy = (d.v(a) + 1) & 0xFF
        if ((y - sy) & 0xFF) < 16:
            if d.v(a + 3) & 0x10:
                index_max -= 1
            else:
                visible.append(s)
            if len(visible) == index_max:
                break
    for s in visible:
        a = table + 4 * s
        attr = d.v(a + 3)
        level = 2 if not attr & 0x20 else 1
        sx = d.v(a + 2) + 256 * (attr & 0x03)
        if sx > 1008:
            sx -= 1024
        row = (y - (d.v(a) + 1)) & 0xFF
        n = d.v(a + 1)
        pat = window + 128 * ((n & 0xF0) + row) + 8 * (n & 0x0F)
        bank = (attr >> 2) & 0x30
        for k in range(8):
            data = d.v(pat + k)
            for x, p in ((sx + 2 * k, data >> 4), (sx + 2 * k + 1, data & 0x0F)):
                if 0 <= x < VS.W and p:
                    if info[x] < level:
                        line[x] = pal[bank + p]
                        tl[x] = ("S", bank >> 4, p, s)
                    info[x] = 2


def camera_of(d, M):
    """The camera (world x of the window's left) whose front matches the dump's layer A best, and the match share."""
    r = d.regs
    ax, ay, _bx, _by = VS.scroll(r)
    rmask = VS.roll_mask(r, 0x1FF)
    ys = list(range(36, 190, 8))
    got = np.array([[VS.layer_index(d, 0x7C000, 0x00000, (x + ax) & 511, (ay & ~rmask & 0x1FF) + ((y + ay) & rmask))
                     for x in range(256)] for y in ys])
    fw = M.fw[ys]
    best, bf = -1, None
    for f in range(256, 1537):
        k = int((fw[:, f - M.fx0:f - M.fx0 + 256] == got).sum())
        if k > best:
            best, bf = k, f
    return bf, best / got.size
