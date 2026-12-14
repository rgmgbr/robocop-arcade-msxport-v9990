#!/usr/bin/env python3
"""Step m2k: map 2's colours on the V9990 at round 2 (openMSX dumps from tools/v9k/m2k/m2k_hooks.tcl) against what
each band, character and HUD pixel should show, and beside MAME run m2n.

    m2k_caps.py V9K M2F D2S MAP1 OUT DUMPDIR [--low JSON] [--mame RUN] [--car NPZ] [--pics NAME...]  (~/.venvs/msxports python)

V9K: build/v9k (map2/window.npz, mame2/m2n/snap); M2F: m2f's folder (fit.npz: map 2's sprite banks 1-3); D2S: d2s's
runs (bank0.npz: L5c's scene banks); MAP1: the prefix of a dump of map 1's play on the product ROM (its bands give the
HUD's colours); DUMPDIR: the hooks' folder (m2k_dumps.txt and the dumps). --pics: the dumps to picture (default: the
cameras', the places past the cuts and the cut frames).

The bands. rg_dump9 writes "band 0" with the palette at the first line interrupt's entry and "band L" with the
palette at the next interrupt's entry. The blank's runs come from the line interrupt at 227, after the VI that starts
the capture, so "band 0" holds the palette before them and "band 227" the top band's (lines 0-26). Here the top band
takes the palette of the band at 212 or later when there is one (checked on MAP1: its top band must hold map 1's top
HUD colours, bank 0 entries 4-15).

What each pixel should show, by band (entry 0 is never checked):
(m2k3) With --low JSON (build/v9k/game2/m2k3_low.json): the bottom band as m2k3 builds it. LOW's writes go out one
entry a line (msx/v9k/v9r.asm bandw: the run's entry k in force from line 184 + k, TM2E's plan), so lines 183-195 take
the palette before LOW with the first k entries from the band after it; the dump's stretch is the one whose writes
the band after LOW holds; the bottom band's expected entries are the play's but those written; a bottom HUD pixel
(bank, pen) shows map 1's colour of the glyph pen the stretch maps to that entry (none: differing); the scenery is
checked against the scene's bank 0 on every line (an entry LOW writes and the scenery shows counts).
- bank 0, every band: L5c's scene bank (banks_c) at the dump's course s = camxw + camyw - 548 (cuts 512, 768, 1144);
- banks 1-3: m2f's fit banks, except the HUD's entries: the top band's bank 2 entries 2-15 (map 2's top group, both
  parts: entries 4-15 map 1's top band bank 0 4-15, entries 2-3 map 1's bank 1 14-15) and the bottom band's (183-211)
  bank 1 entries 3-15 (map 1's bottom band bank 1 3-15, as on map 1);
- a character's sprite pixel (sprite table entries from hud_n on): the fit bank's colour of its pen, whatever the band;
- a HUD sprite pixel (entries before hud_n, .v9vars): what map 1 shows on that line for the same glyph pen (map 1's
  line palette; map 2's top group in bank 2: pens 4-15 as map 1's bank 0, pens 2-3 as map 1's bank 1 14-15).
Printed and in OUT/m2k_caps.json: per dump the bands' entries differing, the character and HUD pixels differing (by
band and bank), the sprite banks, the characters' types (the hooks' slots); per cut the frames' scenes (each band's
bank 0 against the four scenes), the blank's swap's margin before line 0 and the window pixels the cut changes.
(m2i) With DUMPDIR/m2i_pics.txt (tools/v9k/m2i/m2i_obj.tcl): per dump "objects", each enemy slot's object drawn,
its palette and flash against the game's state and MAME's RUN (default m2n) at the picture's tick
(tools/v9k/m2i/m2i_objchk.py), and their summary by type in the totals.
(m2i3) With --car NPZ (m2f's car.npz): a dump whose bands hold the car band's line (CARL, after MID: car_on) expects bank 3's
swapped entries from that band on as the car's; the car's sprite entries (bank 3, behind layer A, whose pattern is one
of its cells) are checked against the car's bank 3 (car_pixels, car_pixels_differing), every other entry as
before (a character's bank-3 pixel in a swapped entry below the car band would differ).
Pictures OUT/m2k_NAME.png: MAME m2n's nearest frame | the V9990's picture | the differences (red: a character's
pixel, yellow: the HUD's, cyan: the scenery's).
(m2j4) --raster: a dump with PREFIX.v9pw (tools/v9k/m2j4/m2j4_lab.tcl: the frame's palette writes and their times) is
checked and pictured on its true raster (tools/v9k/m2j4/m2j4_raster.py: each write in force from the line after the
beam's), not on this file's model of the bands; the model's line palettes are counted against the raster's
(model_vs_raster: the (line, entry) pairs that differ; 0 where the model holds). The dump's bands as rg_dump9 writes
them hold each band's palette at the next interrupt, after all of its run's writes: tools/v9990screen.py's pictures
showed RoboCop's feet in the bottom HUD's colours where LOW writes them one a line (m2j3_vs_t02340.png).
(m2j4) --mamepx: a dump with a MAME tick (its m2k_dumps.txt line's "mame M", or a name ending in tNNNNN: m2j3_lab's
dumps) has its characters checked against MAME's pixels at that tick (tools/v9k/m2j4/m2j4_vsmame.py: a foreign colour,
none of MAME's sprite colours near it, is a fault in red; a matched character's colour where MAME shows another is a
suspect, for a look at the picture). Not our own palette's choice: the fit's colours stand in for MAME's only here.
(m2k5) --layout m2k|m2k5 (default: m2k5 when V9K/game2/m2d_map2.json has "m2k5_top"): m2k5's top group keeps off the
hit flash's greens (bank 2's 7, 8, 12): part 0's pens 4-15 in bank 2 but pens 7, 8, 12 at entries 1, 2, 3, part 1's
pens 14-15 in bank 1's 4 and 8 (the hostage's), so the top band's HUD entries are those and a bottom HUD pixel in bank
1's 4 or 8 is not taken for the top group's; m2k's (before m2k5) as above.
(m2j4) The van's arena (item 3): from Way A's switch at T + 59 (layer B's Y + 256, R#22 bit 0, with s >= 1280) bank 0
is d2s's B0_L5 (arena.npz: msx/v9k/v9van.asm's scene record), entries 9-15 B0_flash_L5's while the van flashes. The
door's steps show layer B's first half (VV_DH: R#22 bit 0 clear) with B0_L5 still in force, so with DUMPDIR/m2j3.txt
(tools/v9k/m2j3/m2j3_lab.tcl's "P n v" lines, VV_PH) a dump from VV_PH 8's first tick + 2 on takes B0_L5 whatever R#22
holds. Without m2j3.txt, R#22 bit 0 alone: a dump on a door's step then shows bank 0 and the scenery as differing.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import v9990screen as V  # noqa: E402
sys.path.insert(0, str(HERE.parent / "m2i"))
import m2i_objchk as OC  # noqa: E402
sys.path.insert(0, str(HERE.parent / "m2j4"))
import m2j4_raster as TR  # noqa: E402

CUTS = (512, 768, 1144)
TOP, MID, LOW = 27, 183, 212
CARL = 119                      # (m2i3) map 1's car band line (msx/v9k/v9r.asm V9_BL_CAR), map 2's too
FRONT = {}
_p1s = V.p1_sprites


def _tap(d, pal, window, y, line, info):
    FRONT[y] = list(info)
    _p1s(d, pal, window, y, line, info)


V.p1_sprites = _tap


def pal64(p):
    return np.array(p, np.int64).reshape(64, 4)[:, :3] & 0x1F


def fixed_bands(d):
    """The bands for lines 0-211: (first line, 256 numbers), the top band's palette from the band at 212 or later."""
    late = [b for b in d.bands if b[0] >= LOW]
    out = [(0, late[0][1] if late else d.bands[0][1])] + [b for b in d.bands if 0 < b[0] < LOW]
    return sorted(out)


def line_pals(bands):
    out, k = [], 0
    for y in range(LOW):
        while k + 1 < len(bands) and bands[k + 1][0] <= y:
            k += 1
        out.append(pal64(bands[k][1]))
    return out


def low_lines(bands, low):
    """(m2k3) The bands with LOW's writes line by line, and the dump's stretch (None: no stretch's writes match)."""
    i = [k for k, b in enumerate(bands) if b[0] == MID]
    if not i or i[0] == 0:
        return bands, None
    i = i[0]
    q = pal64(bands[i][1])
    st = None
    for sn, v in low.items():
        if all((q[16 * b + e] == np.array(c)).all() for b, e, c in v["writes"]):
            st = sn
            break
    if st is None:
        return bands, None
    cur = list(bands[i - 1][1])
    out = bands[:i] + [(MID, list(cur))]
    for k, (b, e, _) in enumerate(low[st]["writes"]):
        x = 4 * (16 * b + e)
        cur[x:x + 3] = list(bands[i][1][x:x + 3])
        out.append((MID + 1 + k, list(cur)))
    return out + bands[i + 1:], st


def band_of(y):
    return "top" if y < TOP else ("play" if y < MID else "bottom")


def sprite_tags(d):
    """(y, x) -> (table entry, palette index) of each shown sprite pixel (v9990screen.p1_sprites' rules)."""
    window = (d.regs[25] & 0x0E) << 14
    tags = {}
    for y in range(LOW):
        info = list(FRONT.get(y, [0] * V.W))
        visible, index_max = [], V.SPRITES_A_LINE
        for s in range(125):
            a = 0x3FE00 + 4 * s
            if ((y - ((d.v(a) + 1) & 0xFF)) & 0xFF) < 16:
                if d.v(a + 3) & 0x10:
                    index_max -= 1
                else:
                    visible.append(s)
                if len(visible) == index_max:
                    break
        for s in visible:
            a = 0x3FE00 + 4 * s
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
                    if 0 <= x < V.W and p:
                        if info[x] < level:
                            tags[(y, x)] = (s, bank + p)
                        if V.BACK_MASKS or level == 2:
                            info[x] = 2
    return tags


def rgb(pic):
    return np.round(np.array(pic, np.float64) * 255 / 31).astype(np.uint8)


def render(d, bands):
    FRONT.clear()
    dd = V.Dump(d.vram, d.regs, d.pal, d.info, bands)
    return np.array(V.render(dd)[0], np.int64)


def timing(d):
    w = d.info.get("timing", "").split()
    out = {}
    for i in range(len(w) - 1):
        try:
            out[w[i]] = float(w[i + 1]) if not w[i][0].isdigit() and w[i][0] != "-" else out.get(w[i])
        except ValueError:
            pass
    return {k: v for k, v in out.items() if v is not None}


def main(argv):
    v9k, m2f, d2s, map1, out, ddir = (Path(a) for a in argv[1:7])
    global TOP
    if "--top" in argv:                                 # (m2k2) MID's line on map 2 (its site mp_blm: 32)
        i = argv.index("--top"); TOP = int(argv[i + 1]); argv = argv[:i] + argv[i + 2:]
    low = None
    if "--low" in argv:                                 # (m2k3) the bottom band by stretch
        i = argv.index("--low"); low = json.loads(Path(argv[i + 1]).read_text()); argv = argv[:i] + argv[i + 2:]
        for v in low.values():
            v["inv"] = {(b, e): int(p) for p, (b, e) in v["ent"].items()}
    mrun = "m2n"
    if "--mame" in argv:                                # (m2i) the MAME run beside the course (m2n: m2clear's)
        i = argv.index("--mame"); mrun = argv[i + 1]; argv = argv[:i] + argv[i + 2:]
    car = None
    if "--car" in argv:                                 # (m2i3) the police car: its band and its sprites (m2f's car.npz)
        i = argv.index("--car"); car = np.load(argv[i + 1]); argv = argv[:i] + argv[i + 2:]
        car_b3, car_sw = car["bank3"].astype(np.int64) & 0x1F, [int(e) for e in car["swapped"]]
        car_px = {np.ascontiguousarray(c[::fy or 1, ::fx or 1]).astype(np.uint8).tobytes()
                  for c in car["cells"] for fx in (1, -1) for fy in (1, -1)}
        car_lt = {np.ascontiguousarray(car["cells"][i][::fy or 1, ::fx or 1]).astype(np.uint8).tobytes(): int(k[0])
                  for i, k in enumerate(car["keys"]) if k[1] != 5 for fx in (1, -1) for fy in (1, -1)}
    layout = None                                       # (m2k5) the top group's entries: m2k's (bank 2's 2-15) or m2k5's
    if "--layout" in argv:                              # (part 0 in bank 2 but the flash's 7, 8, 12; part 1 in bank 1's
        i = argv.index("--layout"); layout = argv[i + 1]; argv = argv[:i] + argv[i + 2:]   # 4 and 8); default: the build's
    if layout is None:                                  # (V9K/game2/m2d_map2.json's "m2k5_top")
        mj = v9k / "game2" / "m2d_map2.json"
        layout = "m2k5" if mj.exists() and "m2k5_top" in json.loads(mj.read_text()) else "m2k"
    raster = "--raster" in argv                         # (m2j4) the frame's true raster from PREFIX.v9pw
    mamepx = "--mamepx" in argv                         # (m2j4) the characters against MAME's pixels at the dump's tick
    argv = [a for a in argv if a not in ("--raster", "--mamepx")]
    pics = argv[argv.index("--pics") + 1:] if "--pics" in argv else None
    out.mkdir(parents=True, exist_ok=True)
    fit = np.load(m2f / "fit.npz")["banks"].astype(np.int64) & 0x1F
    opics = OC.load_pics(ddir / "m2i_pics.txt") if (ddir / "m2i_pics.txt").exists() else None
    if opics is not None:                               # (m2i) each character's palette and flash (m2i_objchk.py)
        omame, bank_of = OC.Mame(v9k / "mame2" / mrun), np.load(m2f / "fit.npz")["bank_of"]
        ores = {}
    banks_c = np.load(d2s / "bank0.npz")["banks_c"].astype(np.int64)
    arena = np.load(d2s / "arena.npz")                  # (m2j4) the van's arena: bank 0 from Way A's switch at T + 59
    b0_l5, b0_fl = arena["B0_L5"].astype(np.int64), arena["B0_flash_L5"].astype(np.int64)
    if mamepx:
        import m2j4_vsmame as VM
        mcols = VM.MameCols(v9k / "mame2" / mrun)
    tab = np.load(v9k / "map2" / "window.npz")["tab_m2n"]
    snaps = sorted(int(p.stem[1:]) for p in (v9k / "mame2" / "m2n" / "snap").glob("t*.png"))
    # map 1's HUD colours from its own dump
    m1 = V.Dump(b"", [0] * 64, [0] * 256, {}, sorted(
        (int(w[1]), [int(x) for x in w[2:]]) for w in (ln.split() for ln in Path(str(map1) + ".v9bands").read_text()
                                                       .splitlines()) if w and w[0] == "band"))
    m1b = fixed_bands(m1)
    m1top, m1low = pal64(m1b[0][1]), pal64([b for b in m1b if b[0] == MID][0][1])
    known = [(0, 0, 0), (0, 15, 4), (4, 24, 11), (11, 0, 0), (11, 11, 11), (17, 0, 0), (24, 0, 2), (25, 21, 11),
             (28, 2, 7), (28, 2, 13), (28, 28, 0), (28, 28, 28)]
    m1chk = {"map1_bands": [b[0] for b in m1.bands],
             "top_band_bank0_4_15_is_map1_top_hud": bool((m1top[4:16] == np.array(known)).all()),
             "band0_bank0_4_15_is_map1_top_hud": bool((pal64(m1.bands[0][1])[4:16] == np.array(known)).all())}
    print("map 1:", json.dumps(m1chk))
    if layout == "m2k5":                                # (m2k5) part 0's pens 7, 8, 12 at bank 2's 1, 2, 3; part 1 in bank 1
        m1idx = {32 + {7: 1, 8: 2, 12: 3}.get(p, p): p for p in range(4, 16)}
        m1idx.update({16 + 4: 30, 16 + 8: 31})
    else:
        m1idx = {32 + p: p for p in range(4, 16)}              # map 2's top group (bank 2) as map 1's glyph pens
        m1idx.update({34: 30, 35: 31})
    hud_top = {i: m1top[p] for i, p in m1idx.items()}
    print("top group's layout:", layout, {f"{i // 16}:{i % 16}": f"{p // 16}:{p % 16}" for i, p in sorted(m1idx.items())})
    m1lp = line_pals(m1b)
    lines = [ln.split() for ln in (ddir / "m2k_dumps.txt").read_text().splitlines()]
    sw_tick = None                                      # (m2j4) Way A's switch: VV_PH 8's first tick (m2j3_lab's P lines)
    if (ddir / "m2j3.txt").exists():
        sw = [int(w[1]) for w in (ln.split() for ln in (ddir / "m2j3.txt").read_text().splitlines())
              if len(w) == 3 and w[0] == "P" and int(w[2]) >= 8 and int(w[1]) > 0]
        sw_tick = min(sw) if sw else None
    meta = {w[1]: w for w in lines if w[0] == "dump"}
    names = list(meta)
    if pics is None:
        pics = [n for n in names if n.startswith(("cam", "s", "cut"))]
    res = {"map1": m1chk, "dumps": {}, "cuts": {}}
    tot = {"char": {}, "hud": {}, "band": {}}
    for name in names:
        w = meta[name]
        f = {w[i]: w[i + 1] for i in range(2, 18, 2)}
        camxw, camyw, s = int(f["camxw"]), int(f["camyw"]), int(f["s"])
        key_s = camxw + camyw - 548
        scene = sum(1 for c in CUTS if key_s >= c)
        d = V.load(str(ddir / name))
        pw = Path(str(ddir / name) + ".v9pw")
        tb = TR.true_bands(ddir / name) if raster and pw.exists() else None
        # (m2j4) the arena's bank 0 (item 3): from Way A's switch (layer B's Y + 256: R#22 bit 0, in stretch F) d2s's
        # B0_L5 (msx/v9k/v9van.asm), its entries 9-15 B0_flash_L5's while the van flashes (vn_fl); before it L5c's
        b0exp, b0kind = banks_c[scene], "scene"
        if key_s >= 1280 and (d.regs[22] & 1 or (sw_tick is not None and int(f["n"]) >= sw_tick + 2)):
            play = pal64(d.pal)
            b0exp, b0kind = (b0_fl, "B0_flash_L5") if (play[9:16] == b0_fl[9:16]).all() else (b0_l5, "B0_L5")
        bands = fixed_bands(d)
        st = None
        if low is not None:
            bands, st = low_lines(bands, low)
            tot.setdefault("low_stretch", {})
            tot["low_stretch"][str(st)] = tot["low_stretch"].get(str(st), 0) + 1
        lp = line_pals(bands)
        car_on = car is not None and any(b0 == CARL for b0, _ in bands)      # (m2i3) the car band ran (MID -> CARL)
        exp, exps = {}, {}
        for b0, _ in bands:
            e = np.concatenate([b0exp, fit[1], fit[2], fit[3]])
            if car_on and b0 >= CARL:                   # its swapped entries from the car band to the blank
                for ce in car_sw:
                    e[48 + ce] = car_b3[ce]
            if b0 < TOP:
                for i, c in hud_top.items():
                    e[i] = c
            if b0 >= MID and low is None:
                e[16 + 3:32] = m1low[16 + 3:32]
            exps[b0] = e.copy()
            if b0 >= MID and st is not None:
                for k, (b, ee, c) in enumerate(low[st]["writes"]):
                    if b0 >= MID + 1 + k:
                        e[16 * b + ee] = c
            exp[b0] = e
        r = {"tick": int(w[3]), "camxw": camxw, "camyw": camyw, "s": key_s, "scene": scene, "low_stretch": st,
             "bank0": b0kind, "types": sorted({t.split(":")[0] for t in w[w.index("slots") + 1:]})}
        tot.setdefault("bank0", {})
        tot["bank0"][b0kind] = tot["bank0"].get(b0kind, 0) + 1
        if tb is not None:                              # (m2j4) the model's lines against the true raster's
            tlp = line_pals(tb)
            mis = [(y, i // 16, i % 16) for y in range(LOW) for i in range(64)
                   if i % 16 and (lp[y][i] != tlp[y][i]).any()]
            r["model_vs_raster"] = len(mis)
            if mis:
                r["model_vs_raster_first"] = mis[:8]
            tot["model_vs_raster"] = tot.get("model_vs_raster", 0) + len(mis)
            tot["raster_dumps"] = tot.get("raster_dumps", 0) + 1
            lp = tlp
        bad = {}
        for b0, p in bands:
            dif = [(i // 16, i % 16) for i in range(64) if i % 16 and (pal64(p)[i] != exp[b0][i]).any()]
            bad[b0] = dif
            for bk in {x[0] for x in dif}:
                tot["band"][f"{band_of(b0)} bank {bk}"] = tot["band"].get(f"{band_of(b0)} bank {bk}", 0) + 1
        r["band_entries_differing"] = {str(k): v for k, v in bad.items() if v}
        pic = render(d, tb if tb is not None else bands)
        tags = sprite_tags(d)
        vars_ = [int(x) for x in (ddir / (name + ".v9vars")).read_text().split()]
        hud_n = vars_[0x36]
        # (m2k3) the shown table's HUD entries: its leading entries with the HUD's slots (V9_HUD_SLOT0 = 176 on). The RAM's
        # hud_n is the picture's in the making: while a long picture is built (a stretch change), it may already be the
        # next picture's count while the blank has not yet shown its table
        sat_hud = 0
        while sat_hud < 125 and d.v(0x3FE00 + 4 * sat_hud + 1) >= 176:
            sat_hud += 1
        if sat_hud != hud_n:
            r["hud_n_ram"] = hud_n
            hud_n = sat_hud
        cbad, hbad, nchar, nhud, sbanks = {}, {}, 0, 0, {}
        car_sn, ncar, carbad = set(), 0, 0
        if car is not None:                             # (m2i3) the car's entries: bank 3, behind layer A, a car cell's
            window = (d.regs[25] & 0x0E) << 14                                      # pixels in its pattern
            for sn in range(125):
                a = 0x3FE00 + 4 * sn
                attr, n = d.v(a + 3), d.v(a + 1)
                if (attr >> 6) != 3 or not attr & 0x20 or attr & 0x10:
                    continue
                cpx = bytes(v for row in range(16) for k in range(8)
                            for v in (d.v(window + 128 * ((n & 0xF0) + row) + 8 * (n & 0x0F) + k) >> 4,
                                      d.v(window + 128 * ((n & 0xF0) + row) + 8 * (n & 0x0F) + k) & 15))
                if cpx in car_px:
                    car_sn.add(sn)
                if cpx in car_lt:                       # the roof light's piece (its own palette): its code and place
                    r["car_light"] = [car_lt[cpx], d.v(a + 2) | (attr & 3) << 8, d.v(a)]
            r["car_entries"] = len(car_sn)
        mask = np.zeros((LOW, V.W), np.int64)
        for (y, x), (sn, idx) in tags.items():
            bank, pen = idx // 16, idx % 16
            shown = lp[y][idx]
            if sn in car_sn:
                ncar += 1
                if (shown != car_b3[pen]).any():
                    carbad += 1
                    mask[y, x] = 1
                continue
            if sn >= hud_n:
                nchar += 1
                sbanks[bank] = sbanks.get(bank, 0) + 1
                want = b0exp[pen] if bank == 0 else fit[bank][pen]
                if (shown != want).any():
                    k = f"{band_of(y)} bank {bank}"
                    cbad[k] = cbad.get(k, 0) + 1
                    mask[y, x] = 1
            else:
                nhud += 1
                src = m1top if y < TOP and idx in m1idx else m1lp[y]   # (m2k2) the top group to MID's line: map 1's top band
                want = src[m1idx.get(idx, idx) if y < TOP or idx >= 32 else idx] if bank != 2 or idx in m1idx else None
                if low is not None and y >= MID:                        # (m2k3) the stretch's entry: map 1's glyph pen
                    orig = low[st]["inv"].get((bank, pen)) if st is not None else None
                    want = m1low[16 + orig] if orig is not None else None
                if want is None or (shown != want).any():
                    k = f"{band_of(y)} bank {bank} pen {pen}"
                    hbad[k] = hbad.get(k, 0) + 1
                    mask[y, x] = 2
        mt = int(f["mame"]) if "mame" in f else (int(name[-5:]) if name[-6:-5] == "t" and name[-5:].isdigit() else None)
        if mamepx and mt is not None and (v9k / "mame2" / mrun / "snap" / f"t{mt:05d}.png").exists():
            m8 = np.asarray(Image.open(v9k / "mame2" / mrun / "snap" / f"t{mt:05d}.png").convert("RGB")
                            .crop((0, 28, 256, 240)), dtype=np.int64)
            mc_, _ = mcols.colours(mt)
            vr = VM.compare(VM.rgb8(pic)[:LOW], m8, tags, d, hud_n, mc_)
            r["mame_px"] = {"tick": mt, "characters": len(vr), "matched": sum(1 for x in vr if x.get("matched")),
                            "faults": [dict(f_, entries=x["entries"]) for x in vr for f_ in x["faults"]],
                            "suspects": [dict(f_, entries=x["entries"]) for x in vr for f_ in x.get("suspects", [])]}
            tm_ = tot.setdefault("mame_px", {"dumps": 0, "characters": 0, "matched": 0, "faults": 0, "fault_pixels": 0,
                                             "suspects": 0, "suspect_pixels": 0})
            tm_["dumps"] += 1
            tm_["characters"] += len(vr)
            tm_["matched"] += r["mame_px"]["matched"]
            tm_["faults"] += len(r["mame_px"]["faults"])
            tm_["fault_pixels"] += sum(f_["pixels"] for f_ in r["mame_px"]["faults"])
            tm_["suspects"] += len(r["mame_px"]["suspects"])
            tm_["suspect_pixels"] += sum(f_["pixels"] for f_ in r["mame_px"]["suspects"])
            for x in vr:
                for (yy, xx) in x["fault_px"]:
                    mask[yy, xx] = 1
        for k, v in cbad.items():
            tot["char"][k] = tot["char"].get(k, 0) + v
        for k, v in hbad.items():
            tot["hud"][k] = tot["hud"].get(k, 0) + v
        if car is not None:
            r.update({"car_band": car_on, "car_pixels": ncar, "car_pixels_differing": carbad})
            tot.setdefault("car", {"dumps": 0, "band": 0, "pixels": 0, "differing": 0})
            tot["car"]["dumps"] += 1 if car_sn else 0
            tot["car"]["band"] += 1 if car_on else 0
            tot["car"]["pixels"] += ncar
            tot["car"]["differing"] += carbad
        r.update({"char_pixels": nchar, "char_pixels_differing": cbad, "char_sprite_pixels_by_bank": sbanks,
                  "hud_pixels": nhud, "hud_n": hud_n, "hud_pixels_differing": hbad})
        if opics is not None:
            ores[name] = OC.check(d, tags, hud_n, opics, r["tick"], omame, bank_of)
            r["objects"] = ores[name]
        # the scenery: pixels whose colour differs from the same picture in its expected palettes
        ebands = [(b0, [v for c in (exps if low is not None else exp)[b0] for v in (int(c[0]), int(c[1]), int(c[2]), 0)])
                  for b0, _ in bands]
        pe = render(d, ebands)
        lay = ((pic != pe).any(2)) & (mask == 0)
        for (y, x) in tags:
            lay[y, x] = False
        r["scenery_pixels_differing"] = int(lay.sum())
        mask[lay] = 3
        if name.startswith("cut"):
            sc = {}
            wr = {}                                     # (m2k3) bank 0's entries LOW wrote by each band's line
            for b0, _ in bands:
                wr[b0] = {e for k, (b, e, _) in enumerate(low[st]["writes"]) if b == 0 and b0 >= MID + 1 + k} \
                    if st is not None else set()
            for b0, p in bands:
                keep = [e for e in range(1, 16) if e not in wr[b0]]
                m = [k for k in range(4) if (pal64(p)[keep] == banks_c[k][keep]).all()]
                sc[str(b0)] = m[0] if m else -1
            r["bands_scene"] = sc
            tm = timing(d)
            hl = {int(tm[k]): k[:-5] for k in tm if k.endswith("_line")}
            if 227 in hl and TOP in hl:
                h7, h27 = hl[227], hl[TOP]
                r["blank_swap_margin_lines"] = round(tm[h27 + "_at"] - TOP - tm[h7 + "_at"] - tm[h7 + "_swap"], 2)
            r["timing"] = tm
            # the pixels the cut changes: the picture with every band's bank 0 the other scenes'
            ch = {}
            for k in range(4):
                if k == scene:
                    continue
                ob = []
                for b0, p in bands:
                    b0p = banks_c[k].copy()
                    for e in wr[b0]:
                        b0p[e] = pal64(p)[e]
                    ob.append((b0, [v for c in np.concatenate([b0p, pal64(p)[16:]]) for v in (*map(int, c), 0)]))
                ch[k] = int((render(d, ob) != pic).any(2).sum())
            r["pixels_changed_with_scene"] = ch
        res["dumps"][name] = r
        print(name, json.dumps({k: r[k] for k in r if k not in ("timing",)}))
        if name in pics:
            dd = np.abs(tab[:, 4].astype(int) - camxw) + np.abs(tab[:, 5].astype(int) - camyw)
            mt = int(tab[int(np.argmin(dd)), 1])
            snap = min(snaps, key=lambda t: abs(t - mt))
            mrow = tab[np.argmin(np.abs(tab[:, 1].astype(int) - snap))]
            arc = np.asarray(Image.open(v9k / "mame2" / "m2n" / "snap" / f"t{snap:05d}.png").convert("RGB"))
            S, gap, head = 2, 24, 40
            im = Image.new("RGB", (3 * 256 * S + 2 * gap, 240 * S + head), (24, 24, 24))
            im.paste(Image.fromarray(arc).resize((256 * S, arc.shape[0] * S), Image.NEAREST), (0, head))
            v9 = rgb(pic)
            dm = (v9 // 3).astype(np.uint8)
            for k, c in ((1, (255, 40, 40)), (2, (255, 230, 0)), (3, (0, 230, 230))):
                dm[mask == k] = c
            for k, p in ((1, v9), (2, dm)):
                im.paste(Image.fromarray(p).resize((256 * S, 212 * S), Image.NEAREST), (k * (256 * S + gap), head + 28 * S))
            dr = ImageDraw.Draw(im)
            for k, t in enumerate((f"MAME m2n tick {snap}, window x {int(mrow[4])} y {int(mrow[5])}",
                                   f"V9990 openMSX FS-A1GT, round 2 tick {r['tick']}, camxw {camxw} camyw {camyw}",
                                   f"differences: red character, yellow HUD, cyan scenery (s {key_s}, scene {scene})")):
                dr.text((k * (256 * S + gap) + 4, 4), t, fill=(255, 255, 255))
            im.save(out / f"m2k_{name}.png")
    if opics is not None:
        tot["objects"] = OC.summary(ores)
        tot["course_flash"] = OC.course_flash(opics, omame)
    res["totals"] = tot
    (out / "m2k_caps.json").write_text(json.dumps(res, indent=1) + "\n")
    print("totals", json.dumps(tot))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
