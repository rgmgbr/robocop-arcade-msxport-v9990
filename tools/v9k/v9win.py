#!/usr/bin/env python3
"""The raster swaps' windows (TM2A, 2026-12-02): on which window lines each palette entry of the layers' banks shows, at
every camera of map 1, and whether a band's writes (4 bytes in each line's horizontal blank, a run's bytes in order, each
run from a new line) change every entry on lines where neither its old nor its new colour shows.

    v9win.py GAMEDIR HUDDIR [--plan [--late N]]

--late N (TM2E): the plan checked also with every band started 1 to N lines late (its line interrupt held back by
another interrupt's routine): each entry's bytes N lines on, on top of the on-time check.

Classes of cameras (the window's world x, camxw): the police car's (camxw < 295 + V9_CAR_X1: layer B scrolls with layer
A, which is opaque but for the car's place), the traffic light's (545-847: K3v's light, its own colours on its lines)
and the others. A layer-B entry shows where layer A's pixel is transparent. The light's own uses are K3v's (layer A's
13, 10 on lines 0-54, 7, 14, 15 on 36-54; layer B's 1, 3 on 0-30, 6-8 on 36-43); the HUD's from HUDDIR/hud.npz.
"""
import sys
import numpy as np

LT_CAMS = (545, 847)
LIGHT = {(1, 13): (0, 54), (1, 10): (0, 54), (1, 7): (36, 54), (1, 14): (36, 54), (1, 15): (36, 54),
         (0, 1): (0, 30), (0, 3): (0, 30), (0, 6): (36, 43), (0, 7): (36, 43), (0, 8): (36, 43)}
CAR_LINES = (140, 187)
# (TM2E) The bottom HUD's first line for each layer-A entry as the play's pictures show it (tools/v9k/palline.py on
# TM2E's dumps): its bars and their frames (dynamic cells, not in hud.npz's sprites) use entries 10 and 11 from lines
# 196 and 197, before hud.npz's first use.
BARS = {1: 196, 3: 196, 4: 196, 5: 197, 6: 198, 7: 197, 8: 197, 9: 199, 10: 196, 11: 197, 12: 205, 13: 198, 14: 199,
        15: 196}


def usage(gamedir):
    d = np.load(f"{gamedir}/layers_final.npz")
    inc = {ln.split(":")[0]: ln.split("equ")[1].strip() for ln in open(f"{gamedir}/v9k.inc") if ": equ" in ln}
    car_x = 295 + int(inc["V9_CAR_X1"])

    def img(p, c):
        n, r = c.shape
        return p[c.T].transpose(0, 2, 1, 3).reshape(r * 8, n * 8)
    fimg, bimg = img(d["FP"], d["FCOL"]), img(d["BPAT"], d["BCOL"])
    fx0, fy0 = d["front_box"][:2]
    bx0, by0 = d["back_box"][:2]
    rows = np.arange(212) + int(d["scroll_y"])
    fw, bw = fimg[rows - fy0], bimg[rows - by0]
    use = {c: np.zeros((2, 212), np.int64) for c in ("normal", "car", "light")}   # [bank][line]: a mask of entries
    for f in range(int(d["camf"].min()), int(d["camf"].max()) + 1):
        fa = fw[:, f - fx0:f - fx0 + 256]
        cls = "car" if f < car_x else "light" if LT_CAMS[0] <= f <= LT_CAMS[1] else "normal"
        use[cls][1] |= np.bitwise_or.reduce(np.left_shift(1, fa.astype(np.int64)), axis=1) & ~1
        if cls == "car":
            use[cls][0][CAR_LINES[0]:CAR_LINES[1] + 1] |= 0xFFFE          # the car's body in layer B, all 15 entries
        else:
            b = 256 + (f - 256) // 4
            ba = bw[:, b - bx0:b - bx0 + 256]
            use[cls][0] |= np.bitwise_or.reduce(np.where(fa == 0, np.left_shift(1, ba.astype(np.int64)), 0), axis=1) & ~1
    for (b, e), (a, z) in LIGHT.items():                                    # the light's own lines: not the play's
        use["light"][b][a:z + 1] &= ~(1 << e)
    return use


def hud_lines(huddir):
    h = np.load(f"{huddir}/hud.npz", allow_pickle=True)
    out = {}
    for s in h["sprites"]:
        for cid, _x, y, b in s:
            c = h["cells"][cid]
            for r in range(16):
                for e in set(c[r].tolist()) - {0}:
                    out.setdefault((int(b), int(e)), set()).add(int(y) + r)
    return out


def lines_of(use, cls, b, e):
    return [ln for ln in range(212) if use[cls][b][ln] >> e & 1]


def place(start, runs, nb=4):
    """Each entry's (first, last) line whose blank its bytes go into."""
    out, ln = {}, start
    for b, e0, n in runs:
        for k in range(3 * n):
            e = e0 + k // 3
            f, l = out.get((b, e), (ln + k // nb, ln + k // nb))
            out[(b, e)] = (min(f, ln + k // nb), max(l, ln + k // nb))
        ln += (3 * n + nb - 1) // nb
    return out, ln


def check(name, start, runs, use, hud, classes, old, new, nb=4, late=0):
    pl, end = place(start + late, runs, nb)
    bad = []
    for (b, e), (l1, l2) in pl.items():
        for cls in classes:
            lo, hi = old(cls, b, e), new(cls, b, e)       # the old colour's last line, the new one's first
            ok = (lo is None or l1 >= lo) and (hi is None or l2 < hi)
            if not ok:
                bad.append(f"{cls} b{b}e{e} lines {l1}-{l2} window after {lo} before {hi}")
    print(f"{name}{f' {late} late' if late else ''}: lines {start + late}-{end - 1} ({end - start - late}), "
          f"{sum(3 * n for _, _, n in runs)} bytes; "
          f"{'ok' if not bad else 'VIOLATIONS: ' + '; '.join(bad)}")
    return not bad


def plan(gamedir, huddir, late=0):
    """(TM2A) The built bands (v9h.bin's runs, v9k.inc's lines) against the windows: 0 if every entry changes on lines
    showing neither its old nor its new colour. Old: the top HUD's (MID), the light's own (LT, MIDL's play colours), the
    play's above the band's line; new: the play's from the band's line, the light's from its first line (MIDL's light
    colours), the bottom HUD's (LOW). CAR's layer-A entries change at the car's line by design (K3t): not checked."""
    use, hud = usage(gamedir), hud_lines(huddir)
    inc = {}
    for ln in open(f"{gamedir}/v9k.inc"):
        if ": equ" in ln:
            v = ln.split("equ")[1].split(";")[0].strip()
            if v.lstrip("-").isdigit():
                inc[ln.split(":")[0]] = int(v)
    h = open(f"{gamedir}/v9h.bin", "rb").read()

    def runs(name):
        p = inc["V9_SW_" + name]
        out, vals = [], {}
        for _ in range(h[p]):
            ptr, n = h[p + 1], h[p + 2]
            b, e0 = (ptr >> 2) // 16, (ptr >> 2) % 16
            out.append((b, e0, n // 3))
            for i in range(n // 3):
                vals[(b, e0 + i)] = h[p + 3 + 3 * i:p + 6 + 3 * i]
            p += 2 + n
        return out, vals

    def mx(*v):
        v = [x for x in v if x is not None]
        return max(v) if v else None
    top = lambda b, e: mx(*[ln for ln in hud.get((b, e), ()) if ln < 100])
    bot = lambda b, e: min([ln for ln in hud.get((b, e), ()) if ln >= 100] + ([BARS[e]] if b == 1 and e in BARS else []),
                           default=None)
    before = lambda c, b, e, s: mx(*[ln for ln in lines_of(use, c, b, e) if ln < s])
    after = lambda c, b, e, s: next((ln for ln in lines_of(use, c, b, e) if ln >= s), None)
    blank, bv = runs("BLANK")
    bvl = {}
    p = inc["V9_SW_BLANK"] + 1
    for k in range(len(blank) + inc["V9_NLT_B"]):             # the blank's light runs past its count
        ptr, n = h[p], h[p + 1]
        for i in range(n // 3):
            bvl[((ptr >> 2) // 16, (ptr >> 2) % 16 + i)] = h[p + 2 + 3 * i:p + 5 + 3 * i]
        p += 2 + n
    ldata = {(1, 14), (1, 15), (1, 7), (0, 6), (0, 7), (0, 8)}
    nb = inc["V9_BANDN"]
    ok = True
    same = set()
    for k in range(late + 1):
        s = inc["V9_BL_MID"]
        r, _ = runs("MID")
        ok &= check("MID", s, r, use, hud, ("normal", "car"), lambda c, b, e: mx(top(b, e), before(c, b, e, s)),
                    lambda c, b, e: after(c, b, e, s), nb, k)
        r, v = runs("MIDL")
        same = {k for k in v if bvl.get(k) == v[k]}                 # rewritten with the colour it has: no change
        ok &= check("MIDL", s, r, use, hud, ("light",),
                    lambda c, b, e: None if (b, e) in same else mx(top(b, e), before(c, b, e, 36 if (b, e) in ldata else s),
                                                                     None if (b, e) in ldata else LIGHT.get((b, e), (0, None))[1]),
                    lambda c, b, e: None if (b, e) in same else LIGHT[(b, e)][0] if (b, e) in ldata else after(c, b, e, s), nb, k)
        s = inc["V9_IL_LT"]
        prior = {**bvl, **v}
        r, v = runs("LT")
        same_lt = {k for k in v if prior.get(k) == v[k]}
        same |= same_lt
        ok &= check("LT", s, r, use, hud, ("light",),
                    lambda c, b, e: None if (b, e) in same_lt else mx(LIGHT.get((b, e), (0, None))[1], before(c, b, e, s)),
                    lambda c, b, e: None if (b, e) in same_lt else after(c, b, e, s), nb, k)
        s = inc["V9_CAR_IL"] - 1
        r, _ = runs("CAR")
        ok &= check("CAR", s, r, use, hud, ("car",), lambda c, b, e: None if b else before(c, b, e, s),
                    lambda c, b, e: None if b else after(c, b, e, s), nb, k)
        s = inc["V9_BL_LOW"]
        r, _ = runs("LOW")
        ok &= check("LOW", s, r, use, hud, ("normal", "car", "light"), lambda c, b, e: before(c, b, e, 212),
                    lambda c, b, e: bot(b, e), nb, k)
    print(f"v9win: the bands {'fit their windows' if ok else 'BREAK their windows'} (same colour rewritten: {sorted(same)})")
    return 0 if ok else 1


if __name__ == "__main__":
    if "--plan" in sys.argv:
        late = int(sys.argv[sys.argv.index("--late") + 1]) if "--late" in sys.argv else 0
        sys.exit(plan(sys.argv[1], sys.argv[2], late))
    use, hud = usage(sys.argv[1]), hud_lines(sys.argv[2])
    for cls in ("normal", "car", "light"):
        for b in (0, 1):
            print(cls, f"bank {b}:", " ".join(f"e{e}:{(l[0], l[-1]) if (l := lines_of(use, cls, b, e)) else '-'}"
                                             for e in range(1, 16)))
