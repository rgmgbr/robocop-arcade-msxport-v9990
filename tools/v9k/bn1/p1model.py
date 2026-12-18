#!/usr/bin/env python3
"""Step bn1: a model of the V9990's P1 picture of the bonus round, drawn from the ROM's own data (build/v9k/bonus).

Data(folder): the packed files unpacked (tools/zx0.py) into a 512 KiB VRAM at bases a loader could choose, the tables
read through v9bonus.json's equates (v9bonus.inc's). state_of(run, i): what the round's code would know at a frame of a
MAME run (tools/v9k/bn1/bn1.lua), from the arcade's own variables and texts. draw(data, state): the names, the sprite
table, the registers and the palettes by line. render(...): the picture, 212 x 256 x 3, 5 bits a channel, by the
rules of tools/v9990screen.py (openMSX's PxConverter): the first 16 sprites of a line, lower numbers in front, the ones
behind layer A under its pixels; layer A over layer B over the backdrop.
expected(snapshot): MAME's picture in our layout, 5 bits a channel (v9conv.to5).

Usage: p1model.py BONUS_DIR RUN_DIR [first last step [256] [any]]: compares the frames that have a snapshot (frames from the
round's start; 256: the camera's, map 2's way in; any: the palettes' changes at another allowed line in every frame).
"""
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from zx0 import unpack  # noqa: E402

H, W = 212, 256
BASE_A, BASE_B, WINDOW = 1024, 0, 0             # patterns; the sprite patterns' window
NA, NB, SAT = 0x7C000, 0x7E000, 0x3FE00
FAM = {0: 0, 1: 32, 2: 44, 4: 52}
OBJ, GUN = 0xFF8FC6, 0xFF921E


def s8(v):
    return v - 256 if v >= 128 else v


class Data:
    def __init__(self, folder):
        d = Path(folder)
        self.info = json.loads((d / "v9bonus.json").read_text())
        self.eq = self.info["eq"]
        files = {n: (d / f"{n.lower()}.bin").read_bytes() for n in self.info["files"]}
        self.tab = files["V9BT"]
        at = {"B": 0x40000 + BASE_B * 32, "A": BASE_A * 32, "S": WINDOW}
        self.vram = np.zeros(0x80000, np.uint8)
        for part, off, ln, f, pos, zlen in self.info["streams"]:
            raw = unpack(files[f][pos:pos + zlen])
            assert len(raw) == ln
            self.vram[at[part] + off:at[part] + off + ln] = np.frombuffer(raw, np.uint8)
        self.namesB = np.frombuffer(files["V9B3"], "<u2", 27 * 32, self.eq["V9B_NB"]).reshape(27, 32).astype(np.int64)
        self.NA = self.arr("V9B_NA", 27 * 32).reshape(27, 32)
        self.NL = self.arr("V9B_NL", 27 * 32).reshape(27, 32)

    def arr(self, name, n, off=0):
        a = self.eq[name] + off
        return np.frombuffer(self.tab, np.uint8, n, a).astype(np.int64)

    def rgb(self, name, n=None, off=0):
        n = self.eq[name + "_N"] if n is None else n
        return self.arr(name, n, off).reshape(-1, 3)

    def pieces(self, at):
        out = []
        while self.tab[at] != 0x80:
            dy, dx, p, a = self.tab[at:at + 4]
            out.append((s8(dy), s8(dx), p, a))
            at += 4
        return out

    def text(self, name):
        a = self.eq["V9B_X" + name[:4]]
        r, c, n = self.tab[a:a + 3]
        return r, c, list(self.tab[a + 3:a + 3 + n])

    def pattern(self, base, n):
        """Layer pattern n (A: base 0, B: base 40000h) as an 8 x 8 index picture."""
        a = base + (n // 32) * 1024 + (n % 32) * 4
        b = np.stack([self.vram[a + 128 * y:a + 128 * y + 4] for y in range(8)])
        return np.stack([b >> 4, b & 15], 2).reshape(8, 8)


def state_of(run, i, cam=None):
    """The round's state behind record i's picture: the texts are record i's, the objects record i - 1's."""
    t, j = run.text(i), i - 1
    L = run.line(i)
    st = {"play": L["s"] == "1.0" or (L["s"] == "2.0" and run.line(i - 1)["s"] == "1.0")}
    st["shown"] = bool((t[4] & 0xFFF).any())    # (the frame: the range's screen on)
    st["up1"] = (int(t[3, 1]) & 0xFFF) == 0x82
    dig = lambda r, c, b=0x30: ((int(t[r, c]) & 0xFFF) - b) if (int(t[r, c]) & 0xFFF) >= b else None
    st["score"] = [dig(3, c) for c in range(3, 11)]
    st["hi"] = [dig(2, c) for c in range(13, 21)]
    st["hits"] = [(dig(17, c, 0xAC) // 2 if dig(17, c, 0xAC) is not None else None) for c in (3, 4)]
    st["time"] = [dig(28, c) for c in (27, 28)]
    bar = []
    for c in range(13, 22):                     # (column 22 of our row 25 is TIME's)
        v = int(t[29, c]) & 0xFFF
        bar.append(None if v in (0, 0x20) else 0 if v == 0x8F else 8 - (v - 0x64))
    st["bar"] = bar
    st["texts"] = []
    for name, r, c, v in (("PLAYER", 14, 12, 0x50), ("READY", 16, 11, 0x47), ("GO", 16, 15, 0x47), ("OVER", 16, 12, 0x54),
                          ("TGT", 12, 8, 0x54), ("PCT", 12, 18, 0x25), ("PTS", 18, 6, 0x42), ("PERF", 15, 8, 0x50)):
        if (int(t[r, c]) & 0xFFF) == v and not (name == "GO" and (int(t[16, 11]) & 0xFFF)):
            st["texts"].append(name)
    st["cycle"] = None
    if (int(t[29, 2]) & 0xFFF) == 0x54:
        st["texts"].append("TGTH")
        st["cycle"] = int(t[29, 2]) >> 12
    if "PERF" in st["texts"]:
        st["cycle"] = int(t[15, 8]) >> 12
    st["pct"] = [(dig(11, c, 0xAC) // 2 if dig(11, c, 0xAC) is not None else None) for c in (15, 16, 17)]
    st["points"] = [dig(18, c) for c in range(20, 25)] if "PTS" in st["texts"] else [None] * 5
    # the objects (record j); cam: what the camera adds to their x and y
    if cam is None:
        cam = 256 if run.cam256 else 0
    st["objs"], st["gun"], st["cross"], st["box"] = [], None, None, None
    if run.line(j)["s"] != "1.0" or run.line(j - 1)["s"] != "1.0":     # (nothing shown yet behind the set-up's frame)
        return st
    for k in range(14, -1, -1):
        a = OBJ + 40 * k
        f = run.byte(j, a)
        if not f & 0x80 or f & 0x20:
            continue
        pid = FAM[run.obj(j, a + 10)] + 2 * run.obj(j, a + 12) + (f >> 6 & 1)
        st["objs"].append((pid, run.byte(j, a + 1) >> 6 & 1, run.obj(j, a + 2) - cam, run.obj(j, a + 6) - cam))
    st["gun"] = (run.obj(j, GUN + 12), run.obj(j, GUN + 2) - cam, run.obj(j, GUN + 6) - cam)
    st["cross"] = (run.var(j, 0xFFB4F0) - cam, run.var(j, 0xFFB4F4) - cam)
    if run.var(j, 0xFFB4EE) & 0x100 and (run.var(j, 0xFFB4FA) or run.var(j, 0xFFB4FC)):
        st["box"] = run.var(j, 0xFFB4FA)        # ($FFB4FA: $13AEE by the beeps' count $FFB4FC, 0 until the first one)
    return st


CYC = {2: 1, 4: 2, 6: 3, 5: 4, 0: 0}            # a palette's step in V9B_CY (0 2 4 6 5 0 2 4)


def lined(D, A, r, c, s):
    """The cell of row r, column c with the crosshair's colour on its line s."""
    n, big = int(A[r, c]), D.eq["V9B_BIG0"]
    if big <= n < big + 20:
        return D.eq["V9B_BIGL"] + 8 * (n - big) + s
    return D.NL[r, c] + s if D.NL[r, c] else n


def draw(D, st):
    """(names A, names B, sprites, palettes by part, play) of a state: what the round's code writes."""
    e = D.eq
    A = D.NA.copy() if st["shown"] else np.zeros((27, 32), np.int64)
    B = D.namesB.copy() if st["shown"] else np.zeros((27, 32), np.int64)
    if st["shown"]:
        for k, v in enumerate(st["score"]):
            A[0, 3 + k] = 0 if v is None else e["V9B_DIG0"] + v
        for k, v in enumerate(st["hi"]):
            A[0, 13 + k] = 0 if v is None else e["V9B_DIG0"] + v
        for k, v in enumerate(st["time"]):
            A[25, 27 + k] = 0 if v is None else e["V9B_DIG5"] + v
        for k, v in enumerate(st["bar"]):
            A[25, 13 + k] = 0 if v is None else e["V9B_BAR"] + v
        for k, v in enumerate(st["points"]):
            if v is not None:
                A[15, 20 + k] = e["V9B_DIG0"] + v
        for k, v in enumerate(st["pct"]):
            for h in (0, 1):
                if v is not None:
                    A[8 + h, 15 + k] = e["V9B_BIG2"] + 2 * v + h
        for name in st["texts"] + (["UP1"] if st["up1"] else []):
            r, c, names = D.text(name)
            for k, n in enumerate(names):
                if n:
                    A[r, c + k] = n
        for k, v in enumerate(st["hits"]):
            for h in (0, 1):
                if v is not None:
                    A[14 + h, 3 + k] = e["V9B_BIG0"] + 2 * v + h
        if st["cross"]:                         # the horizontal line
            y = st["cross"][1] - 25
            for c in range(32):
                A[y >> 3, c] = lined(D, A, y >> 3, c, y & 7)
    spr = []

    def add(at, x, y):
        for dy, dx, p, a in D.pieces(at):
            if -16 < y + dy + 1 < 212:
                spr.append(((y + dy) & 255, p, (x + dx) & 1023, a))
    if st["cross"]:
        cx, cy = st["cross"]
        if st["box"] is not None:
            o = e["V9B_LB"] + 2 * st["box"]
            add(e["V9B_LB"] + D.tab[o] + 256 * D.tab[o + 1], cx, cy)
            o = e["V9B_LE"] + 8 * st["box"]     # the middle of its edges
            k1, k2, span, _, lo, hi = D.tab[o:o + 6]
            r, c, s = cy - 25 >> 3, cx - 1 >> 3, cy - 25 & 7
            for k in (-k1, k1, -k2, k2):
                if k and 2 <= r + k <= 24:
                    for i in range(max(0, c - span), min(31, c + span) + 1):
                        A[r + k, i] = lined(D, A, r + k, i, s)
                elif k and r + k in (0, 1, 25, 26):
                    add(e["V9B_LB"] + lo + 256 * hi, cx, cy + 8 * k)
        spr += [(7 + 16 * k, e["V9B_LV"], (cx - 1) & 1023, 0x20) for k in range(12)]
        add(e["V9B_GF"] if st["gun"][0] else e["V9B_GI"], st["gun"][1], st["gun"][2])
        for pid, lock, x, y in st["objs"]:
            at = e["V9B_PO"] + 16 * (pid + 60 * lock)
            for k in range(4):
                dy, dx, p, a = D.tab[at + 4 * k:at + 4 * k + 4]
                if dy == 0x80:
                    break
                if -16 < y + s8(dy) + 1 < 212:
                    spr.append(((y + s8(dy)) & 255, p, (x + s8(dx)) & 1023, a))
    return A, B, spr


LINES = (120, 138, 150, 195)                    # where the changes take effect: V9B_C1R, R#13, the gun's colours, V9B_C2


def any_lines(n):
    """Lines that the format allows (v9bonus.inc, THE PALETTES), by a number: each first and last one now and then."""
    r = n * 2654435761 & 0xFFFFFFFF
    l1 = 136 + (r >> 8) % 7
    return 114 + (r >> 4) % (l1 - 113), l1, l1 + (r >> 16) % (159 - l1), 192 + (r >> 24) % 9


def palettes(D, st, lines=LINES):
    """A 64 x 3 palette and layer B's bank for each of the 212 lines, the changes taken at the given lines."""
    lr, l1, lg, l2 = lines
    e = D.eq
    pal = D.arr("V9B_PP" if st["play"] and st["cross"] else "V9B_PT", 192).reshape(64, 3).copy()
    cyc = D.arr("V9B_CY", 6, 6 * CYC[st["cycle"]]).reshape(2, 3) if st["cycle"] is not None else None
    play = bool(st["cross"])
    if play and "OVER" in st["texts"]:          # TIME OVER's first picture, with the last sprites: the text's whites
        pal[6:8] = D.arr("V9B_PT", 192).reshape(64, 3)[6:8]
    if not play and cyc is not None:
        pal[e["V9B_CY_P"] // 4:e["V9B_CY_P"] // 4 + 2] = cyc
    out, bb = [], []
    for y in range(H):
        for at, nm in ((lr, "V9B_C1R"), (lg, "V9B_C1GF" if play and st["gun"][0] else "V9B_C1GI")):
            if y == at and play:
                a, c = e[nm + "_P"] // 4, D.rgb(nm)
                pal = pal.copy()
                pal[a:a + len(c)] = c
        if y == l2 and play:
            pal = pal.copy()
            c = D.rgb("V9B_C2")
            pal[e["V9B_C2_P"] // 4:e["V9B_C2_P"] // 4 + len(c)] = c
            if cyc is not None:
                pal[e["V9B_CY_P"] // 4:e["V9B_CY_P"] // 4 + 2] = cyc
        out.append(pal)
        bb.append((e["V9B_R13L"] if y >= l1 else e["V9B_R13P"]) >> 2 & 3)
    return out, bb


def render(D, st, lines=LINES):
    """(picture, most sprites on a line, sprites left out)"""
    A, B, spr = draw(D, st)
    if not hasattr(D, "cache"):
        D.cache = {}

    def layer(names, base, key):
        k = (key, names.tobytes())
        if k not in D.cache:
            if len(D.cache) > 400:
                D.cache.clear()
            D.cache[k] = np.concatenate([np.concatenate([D.pat(base, int(n)) for n in row], 1) for row in names], 0)[:H]
        return D.cache[k]
    ia = layer(A + np.where(A >= 0, BASE_A, 0), 0, "A")
    ib = layer(B + BASE_B, 0x40000, "B")
    pals, bb = palettes(D, st, lines)
    P = np.stack(pals)                          # 212 x 64 x 3
    yy = np.arange(H)[:, None]
    bb = np.array(bb)[:, None]
    img = np.where((ib > 0)[..., None], P[yy, bb * 16 + ib], 0)
    img = np.where((ia > 0)[..., None], P[yy, ia], img)
    taken = ia > 0                              # (every sprite here is behind layer A)
    count = np.zeros(H, np.int64)
    lost = 0
    for sy, p, sx, a in spr:
        assert a & 0x20
        top = (sy + 1) & 255
        x = sx - 1024 if sx > 1008 else sx
        pic = D.spr(p)
        for r in range(16):
            y = (top + r) & 255
            if y >= H:
                continue
            count[y] += 1
            if count[y] > 16:
                lost += 1
                continue
            x0, x1 = max(0, x), min(W, x + 16)
            if x0 >= x1:
                continue
            row = pic[r, x0 - x:x1 - x]
            m = (row > 0) & ~taken[y, x0:x1]
            img[y, x0:x1][m] = P[y, (a >> 6) * 16 + row[m]]
            taken[y, x0:x1] |= m
    return img, int(count.max()), lost


def _pat(self, base, n):
    k = (base, n)
    if k not in self.pc:
        self.pc[k] = self.pattern(base, n).astype(np.int64)
    return self.pc[k]


def _spr(self, n):
    if ("s", n) not in self.pc:
        a = WINDOW + (n // 16) * 2048 + (n % 16) * 8
        b = np.stack([self.vram[a + 128 * y:a + 128 * y + 8] for y in range(16)])
        self.pc["s", n] = np.stack([b >> 4, b & 15], 2).reshape(16, 16).astype(np.int64)
    return self.pc["s", n]


Data.pc = {}
Data.pat = _pat
Data.spr = _spr


def layout(pic):
    """MAME's 240 lines in our 212 (docs/V9990_BONUS_PLAN.md, section 3)."""
    out = np.zeros((H, W, 3), pic.dtype)
    out[0:8, :96] = pic[16:24, :96]
    out[0:8, 96:] = pic[8:16, 96:]
    out[8:200] = pic[24:216]
    out[200:208, :176] = pic[224:232, :176]
    out[200:208, 176:] = pic[216:224, 176:]
    return out


def main(argv):
    from arc import Run, V
    D, run = Data(argv[1]), Run(argv[2])
    run.cam256 = "256" in argv[6:]
    a, b, step = (int(v) for v in argv[3:6]) if len(argv) > 5 else (99, 10 ** 9, 1)
    n = bad = 0
    worst = 0
    listed = {(tuple(m["from"]), tuple(m["to"])) for m in D.info["merges"]}
    used, exact = Counter(), 0
    play, text = (D.arr(nm, 192).reshape(64, 3).tolist() for nm in ("V9B_PP", "V9B_PT"))
    whites = {(tuple(play[i]), tuple(text[i])) for i in (6, 7)}
    for f in range(a, b, step):
        fr = run.b0 + f
        i = run.idx(fr)
        if i >= run.n:
            break
        if fr not in run.snaps or i < 1:
            continue
        st = state_of(run, i)
        pic, mx, lost = render(D, st, any_lines(f) if "any" in argv[6:] else LINES)
        raw = V.to5(run.snap(fr)).astype(np.int64)
        exp = layout(raw)
        ys, xs = np.nonzero((pic != exp).any(2))
        n += 1
        worst = max(worst, mx)
        exact += not len(ys)
        out = []
        for y, x in zip(ys, xs):
            k = (tuple(exp[y, x].tolist()), tuple(pic[y, x].tolist()))
            if k in listed:
                used[k] += 1
            elif st["cross"] and "OVER" in st["texts"] and k in whites:
                used["TIME OVER's first picture: a burst's two lightest colours, white"] += 1
            elif not 8 <= y < 200 and k[1] == (0, 28, 0) == tuple(raw[y + 16, x].tolist()):
                used["the lock box past the range, at its own place under our text rows"] += 1
            elif not 8 <= y < 200 and st["box"] is not None and (0, 28, 0) in k:
                used["the lock box past the range, where the arcade has the other text row (the layout)"] += 1
            else:
                out.append((int(x), int(y), k))
        if out or lost:
            bad += 1
            if bad <= 40:
                print(f"+{f} {run.line(i)['s']} unlisted {len(out)} x {min(o[0] for o in out)}-{max(o[0] for o in out)} "
                      f"y {min(o[1] for o in out)}-{max(o[1] for o in out)} sprites {mx} lost {lost} first {out[:3]}"
                      if out else f"+{f} lost {lost}")
    print(f"{n} frames: {exact} exact, {n - exact - bad} but for the listed colours, {bad} otherwise; {worst} sprites a line at most")
    for m, k in used.most_common():
        print(f"  {m if isinstance(m, str) else '%s -> %s' % m}: {k} pixels")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
