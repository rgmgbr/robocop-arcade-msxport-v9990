#!/usr/bin/env python3
"""Step m2b, part l1l4: a P1 renderer for designs L1 and L4 (numpy), checked against tools/v9990screen.py's P1 model.

    V9K_MAP=2 ~/.venvs/msxports/bin/python -I tools/v9k/m2b/l1l4/l1l4_render.py check [run tick ...]

The picture of window A at a tick: layer B (L1's scenery and the car, 5-bit, its pixel 0 the backdrop black), layer A
(the props; L4 also its moved scenery cells), the tick's cells from MAME's list as P1 sprites (16 x 16, table order:
the HUD, the explosions and the HELP bubble first, then the others in the arcade's front-to-back order), PR1 by the
design (L1: every play cell but the explosions and HELP; L4: the cells whose 16 x 16 box meets a prop cell's box), and
the first 16 sprites a line only when limit16 is set (the previews draw every cell, as the brief asks). Sprites take the
arcade's 8-bit colours in the previews; in the check they take one fitted 15-colour bank so that both renderers draw
the same 5-bit picture. P1's rules: [AM] p. 30-32 (PDF 36-38) and tools/v9990screen.py (openMSX 22's converter).
"""
import json
import pickle
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import l1l4common as L  # noqa: E402

A, V = L.A, L.V
X0, Y0 = 256, 256
WT, WH = A.WIN_TOP, A.WIN_H


def crop(a, wx, wy, h=WH, w=256):
    out = np.zeros((h, w) + a.shape[2:], a.dtype)
    r0, r1, c0, c1 = max(wy, Y0), min(wy + h, Y0 + a.shape[0]), max(wx, X0), min(wx + w, X0 + a.shape[1])
    if r0 < r1 and c0 < c1:
        out[r0 - wy:r1 - wy, c0 - wx:c1 - wx] = a[r0 - Y0:r1 - Y0, c0 - X0:c1 - X0]
    return out


class Scene:
    """The designs' static layers (from l1l4_layers.py's outputs)."""

    def __init__(self):
        self.world = A.load_world()
        self.Ld = np.load(L.OUT / "layers.npz")
        self.L4 = np.load(L.OUT / "layers_L4.npz")
        self.lj = json.load(open(L.OUT / "layers.json"))
        self.R = pickle.load(open(L.OUT / "runs.pkl", "rb"))
        self.pal = A.palette(A.CAPS["m2n"])
        Ld, L4 = self.Ld, self.L4
        bank0 = Ld["bank0"].astype(np.int64)
        self.carbank = bank0.copy()
        sw = self.lj["car"]["L1_in_B_swap"]
        for e, c in zip(sw["entries"], sw["colours5"]):
            self.carbank[e] = c
        self.B5 = Ld["show1"].astype(np.int64)                       # layer B, 5-bit, both designs
        pm = Ld["prop_mask"]
        self.prop_m = pm
        self.A5 = {}
        self.Aop = {}
        for dn, key, k in (("L1", "bank1_k15", 15), ("L4", "bank1_k8", 8)):
            b1 = np.array(L4[key], np.int64)
            a = np.zeros_like(self.B5)
            u, inv = np.unique(Ld["prop_rgb"][pm], axis=0, return_inverse=True)
            a[pm] = b1[1:1 + k][V.nearest(u, b1[1:1 + k])[inv.reshape(-1)]]
            op = pm.copy()
            if dn == "L4":
                mv = np.repeat(np.repeat(L4["moved_k8"], 8, 0), 8, 1)
                ap = mv & (L4["show4_k8"].astype(np.int64) != self.B5).any(-1)
                a[ap] = L4["show4_k8"].astype(np.int64)[ap]
                op |= ap
            self.A5[dn], self.Aop[dn] = a, op
        self.boxes = [(int(x), int(y)) for x, y, p in Ld["boxes"]]
        self.light = {int(c): (int(x), int(y)) for c, x, y in Ld["light"]}

    def light5(self, code, fx, fy):
        """The light's phase in layer B's colours (the car's swap bank)."""
        c = L.pens(code, fx, fy)
        out = np.zeros((16, 16, 3), np.int64)
        m = c > 0
        cols = np.array([self.pal[256 + 16 * 4 + int(v)] for v in c[m]])
        out[m] = self.carbank[V.nearest(cols, self.carbank)] if len(cols) else 0
        return out, m

    def render(self, design, run, tick, sprite_bank5=None, limit16=False, hud=None):
        """(212, 256, 3) uint8: the design's picture. sprite_bank5: draw the sprites in one 5-bit bank (the check);
        hud: (top (32, 256, 3) uint8 or None, mask; bottom (16, 256, 3), mask) drawn first in the table."""
        cx, cy, s, cl, kk = self.R[run][tick]
        wx, wy = cx, cy + WT
        lay = crop(self.B5, wx, wy)
        for (code, p, fx, fy, x, y), k in zip(cl, kk):          # the light's phase: names written in layer B
            if k == "light":
                l5, lm = self.light5(code, fx, fy)
                for r in range(16):
                    for q in range(16):
                        rr, cc = cy + y + r - wy, cx + x + q - wx
                        if lm[r, q] and 0 <= rr < WH and 0 <= cc < 256:
                            lay[rr, cc] = l5[r, q]
        aop = crop(self.Aop[design], wx, wy)
        lay = np.where(aop[..., None], crop(self.A5[design], wx, wy), lay)
        lay8 = np.round(V.shown(lay)).astype(np.uint8)
        # the sprite table
        ids = [i for i in range(len(cl)) if kk[i] in ("boom", "help")][::-1] + \
              [i for i in range(len(cl)) if kk[i] not in ("boom", "help", "prop", "car", "light")][::-1]
        back = {}
        for i in ids:
            code, p, fx, fy, x, y = cl[i]
            if kk[i] in ("boom", "help"):
                back[i] = False
            elif design == "L1":
                back[i] = True
            else:
                bw, bh = cx + x, cy + y
                back[i] = any(bx < bw + 16 and bw < bx + 16 and by < bh + 16 and bh < by + 16 for bx, by in self.boxes)
        first = np.full((WH, 256), -1, np.int64)
        frgb = np.zeros((WH, 256, 3), np.uint8)
        fback = np.zeros((WH, 256), bool)
        table = []                                               # (kind, id, y top, pens, rgb8)
        if hud is not None:
            for part, y0 in ((hud[0], 0), (hud[1], 196)):
                if part is None:
                    continue
                img, m = part
                table.append(("hud", -1, y0, m, img))
        for i in ids:
            code, p, fx, fy, x, y = cl[i]
            c = L.pens(code, fx, fy)
            m = c > 0
            if sprite_bank5 is not None:
                cols = np.array([self.pal[256 + 16 * p + int(v)] for v in c[m]]) if m.any() else np.zeros((0, 3))
                rgb = np.zeros((16, 16, 3), np.uint8)
                if len(cols):
                    rgb[m] = np.round(V.shown(sprite_bank5[V.nearest(cols, sprite_bank5)])).astype(np.uint8)
            else:
                rgb = np.zeros((16, 16, 3), np.uint8)
                if m.any():
                    rgb[m] = np.array([self.pal[256 + 16 * p + int(v)] for v in c[m]])
            table.append(("cell", i, (y - WT, x), m, rgb))
        count = np.zeros(WH, np.int64)
        for kind, i, pos, m, rgb in table:
            if kind == "hud":
                y0, x0 = pos, 0
                h, w = m.shape
            else:
                y0, x0 = pos
                h, w = 16, 16
            rows = range(max(0, y0), min(WH, y0 + h))
            for rr in rows:
                if limit16:
                    if count[rr] >= 16:
                        continue
                    count[rr] += 1 if kind == "cell" else 0
                r = rr - y0
                for q in range(w):
                    cc = x0 + q
                    if 0 <= cc < 256 and m[r, q] and first[rr, cc] < 0 and not (first[rr, cc] == -2):
                        first[rr, cc] = i if kind == "cell" else 10 ** 6
                        frgb[rr, cc] = rgb[r, q]
                        fback[rr, cc] = back.get(i, False) if kind == "cell" else False
        out = lay8.copy()
        show = (first >= 0) & ~(fback & aop)
        out[show] = frgb[show]
        return out


def check(sc, run, tick, design="L1"):
    """Build the V9990's VRAM, registers and palette for the design at the tick (sprites in one fitted bank), render
    it with tools/v9990screen.py and with Scene.render (limit16), and count the pixels that differ."""
    import v9990screen as VS
    import l1l4_rom as RM
    cx, cy, s, cl, kk = sc.R[run][tick]
    assert not any(k in ("car", "light") for k in kk), "check: a window without the car (one palette a picture)"
    H, W = 512, 1280
    world = sc.world
    vram = bytearray(0x80000)
    # layer B: the base indices (bank 0); layer A: the design's bank 1 indices
    idxB = world["idx"].astype(np.int64)
    pB, nB = RM.patterns(idxB, np.ones((H // 8, W // 8), bool))
    key = "bank1_k15" if design == "L1" else "bank1_k8"
    b1 = np.array(sc.L4[key], np.int64)
    a5 = sc.A5[design]
    idxA = np.zeros((H, W), np.int64)
    op = sc.Aop[design]
    match = (a5[op][:, None, :] == b1[None, 1:, :]).all(-1)
    assert match.any(1).all()
    idxA[op] = match.argmax(1) + 1
    pA, nA = RM.patterns(idxA, op.reshape(H // 8, 8, W // 8, 8).any((1, 3)))
    vram[0x40000:0x40000 + len(RM.vram_rows(pB))] = RM.vram_rows(pB)
    vram[0x00000:len(RM.vram_rows(pA))] = RM.vram_rows(pA)
    for base, names in ((0x7C000, nA), (0x7E000, nB)):
        for r in range(H // 8):
            for c in range(W // 8):
                wy, wxx = Y0 + 8 * r, X0 + 8 * c
                if not cx - 8 <= wxx < cx + 264:              # the ring holds 512 px of x: the window's columns only
                    continue
                a = base + (((wy % 512) // 8) * 64 + (wxx % 512) // 8) * 2
                v = int(names[r, c])
                vram[a], vram[a + 1] = v & 0xFF, v >> 8
    # the sprites: one bank (bank 2) fitted to the tick's sprite colours
    cols = []
    ids = [i for i in range(len(cl)) if kk[i] in ("boom", "help")][::-1] + \
          [i for i in range(len(cl)) if kk[i] not in ("boom", "help", "prop", "car", "light")][::-1]
    for i in ids:
        code, p, fx, fy, x, y = cl[i]
        c = L.pens(code, fx, fy)
        cols += [sc.pal[256 + 16 * p + int(v)] for v in c[c > 0]]
    u, w = A.colours_of(np.array(cols, np.uint8))
    sb = A.fit_bank(u, w, k=15, fixed5=())["bank5"]
    sat = 0x3FE00
    pats = {}
    nspr = 0
    for i in ids:
        code, p, fx, fy, x, y = cl[i]
        c = L.pens(code, fx, fy)
        img = np.zeros((16, 16), np.int64)
        m = c > 0
        if m.any():
            img[m] = V.nearest(np.array([sc.pal[256 + 16 * p + int(v)] for v in c[m]]), sb) + 1
        b = img.tobytes()
        if b not in pats:
            n = len(pats)
            pats[b] = n
            for r in range(16):
                for k in range(8):
                    vram[0x30000 + 128 * ((n & 0xF0) + r) + 8 * (n & 0x0F) + k] = (int(img[r, 2 * k]) << 4) | int(img[r, 2 * k + 1])
        n = pats[b]
        if kk[i] in ("boom", "help"):
            back = False
        elif design == "L1":
            back = True
        else:
            bw, bh = cx + x, cy + y
            back = any(bx < bw + 16 and bw < bx + 16 and by < bh + 16 and bh < by + 16 for bx, by in sc.boxes)
        a = sat + 4 * nspr
        yy = (y - WT - 1) & 0xFF
        xx = x & 0x3FF
        vram[a], vram[a + 1], vram[a + 2] = yy, n, xx & 0xFF
        vram[a + 3] = (2 << 6) | (0x20 if back else 0) | (xx >> 8)
        nspr += 1
    for s_ in range(nspr, 125):                                   # the rest hidden (PR0)
        vram[sat + 4 * s_ + 3] = 0x10
        vram[sat + 4 * s_] = 0xD7                                   # lines 216-231: off the 212-line picture
    regs = [0] * 64
    ax, ay, bx, by = cx % 512, (cy + WT) % 512, cx % 512, (cy + WT) % 512
    regs[17], regs[18], regs[19], regs[20] = ay & 0xFF, (ay >> 8) & 0x1F, ax & 7, ax >> 3
    regs[21], regs[22], regs[23], regs[24] = by & 0xFF, by >> 8, bx & 7, bx >> 3
    regs[6], regs[8], regs[13], regs[15], regs[25], regs[27] = 0x00, 0x80, 0x01, 0, 0x0C, 0
    palb = []
    banks = [sc.Ld["bank0"].astype(np.int64), b1, sb, np.zeros((16, 3), np.int64)]
    for bk in banks:
        bk = np.vstack([bk[:1], bk[1:]]) if len(bk) == 16 else np.vstack([[[0, 0, 0]], bk])
        for e in range(16):
            palb += [int(bk[e][0]), int(bk[e][1]), int(bk[e][2]), 0]
    d = VS.Dump(vram, regs, palb)
    pic, warn = VS.render(d)
    ref = np.round(V.shown(np.array(pic, np.int64))).astype(np.uint8)
    sb_full = np.vstack([[[0, 0, 0]], sb])
    mine = sc.render(design, run, tick, sprite_bank5=sb_full[1:], limit16=True)
    diff = int((ref != mine).any(-1).sum())
    return {"run": run, "tick": tick, "design": design, "sprites": nspr, "sprite_patterns": len(pats),
            "pixels_differ": diff, "warnings": warn}


if __name__ == "__main__":
    sys.path.insert(0, str(L.ROOT / "tools"))
    sc = Scene()
    args = sys.argv[2:] or ["m2n", "400", "m2q", "300"]
    out = []
    for j in range(0, len(args), 2):
        for dn in ("L1", "L4"):
            r = check(sc, args[j], int(args[j + 1]), dn)
            print(r)
            out.append(r)
    json.dump(out, open(L.OUT / "render_check.json", "w"), indent=1)
