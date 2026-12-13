#!/usr/bin/env python3
"""Step m2g: map 2's layers on the V9990 at round 2 (openMSX dumps, tools/openmsx_game.tcl rg_dump9) against their
data and beside MAME run m2n.

    m2g_caps.py V9K D2S OUT DUMP...      (~/.venvs/msxports python; DUMP: a dump's prefix, e.g. RUN/cam494)

For each dump, the verdicts (printed, and OUT/m2g_caps.json):
- the patterns: VRAM 00000h-007FFh against layer A's image, 40000h-473FFh against layer B's (tools/v9k/m2g/mkv9p2.py's,
  rebuilt from D2S's bank0.npz): the unpacker's bytes;
- the name tables: every ring column the window shows (layer A: world columns x/8 - 1 to x/8 + 34 of camxw, as cq_layer
  walks them; layer B: of its own x, map 1's 256 + cam_x / 4 until m2e), rows 36-62 of A's table and 4-30 of B's,
  against the columns' window entries; and no entry of map 1's patterns (none past each layer's pattern count);
- the palette: bank 0 against L5c's scene bank at that camera (d2s's cuts at s 512, 768, 1144).
Pictures (OUT/m2g_camN.png): MAME m2n's frame nearest that place (its window's left world x and top y) | the V9990's
picture from the dump (tools/v9990screen.py) | L5c's layers at the port's camera in L5c's colours (d2s's sB_c and sA_c,
no sprites): the reference for the patterns' places.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools" / "v9k"))
import mkv9p2 as P  # noqa: E402
import v9990screen  # noqa: E402

CUTS = (512, 768, 1144)


def main(argv):
    v9k, d2s, out = Path(argv[1]), Path(argv[2]), Path(argv[3])
    out.mkdir(parents=True, exist_ok=True)
    b0 = np.load(d2s / "bank0.npz")
    seen = np.load(v9k / "map2" / "layers.npz", allow_pickle=True)["seen"]
    keepB = seen.reshape(64, 8, 160, 8).any((1, 3))
    keepA = (b0["idxA_c"] > 0).reshape(64, 8, 160, 8).any((1, 3))
    pB, nB = P.patterns(b0["idxB_c"], keepB)
    pA, nA = P.patterns(b0["idxA_c"], keepA)
    bB, bA = P.vram_rows(pB), P.vram_rows(pA)
    a_cols = [c for c in range(160) if nA[:, c].any()]
    a0, a1 = 32 + a_cols[0], 32 + a_cols[-1] + 1                # A's world columns
    tab = np.load(v9k / "map2" / "window.npz")["tab_m2n"]         # MAME m2n: frame, tick, fx, fy, wx, wy, ...
    snaps = sorted(int(p.stem[1:]) for p in (v9k / "mame2" / "m2n" / "snap").glob("t*.png"))
    sB, sA = b0["sB_c"], b0["sA_c"]
    res = {}
    for pre in argv[4:]:
        pre = Path(pre)
        name = pre.name
        vram = np.frombuffer((pre.parent / (name + ".v9vram")).read_bytes(), np.uint8)
        meta = (pre.parent / (name + ".v9")).read_text().split()
        lab = (pre.parent / "m2a_lab2.txt").read_text().split("\n")
        line = next(ln for ln in lab if ln.startswith(f"dump {name} "))
        f = line.split()
        camxw, tick, camy = int(f[f.index("camera") + 1]), int(f[f.index("tick") + 1]), int(f[f.index("camy") + 1])
        r = {"camera": camxw, "tick": tick, "cam_y": camy, "time": float(meta[1])}
        r["patterns_A_equal"] = bool((vram[:len(bA)] == np.frombuffer(bA, np.uint8)).all())
        r["patterns_B_equal"] = bool((vram[0x40000:0x40000 + len(bB)] == np.frombuffer(bB, np.uint8)).all())
        r["patterns_B_bytes_differing"] = int((vram[0x40000:0x40000 + len(bB)] != np.frombuffer(bB, np.uint8)).sum())
        nt = lambda base, row, k: int(vram[base + row * 128 + 2 * k]) | (int(vram[base + row * 128 + 2 * k + 1]) << 8)
        bx = 256 + (camxw - 256) // 4                               # layer B's x (map 1's parallax until m2e)
        bad = {"A": 0, "B": 0}
        cnt = {"A": 0, "B": 0}
        past = {"A": 0, "B": 0}
        # every walked column in the box, A's empty ones too (the first build's A span 64-189 left map 1's names
        # in the window's columns 32-63: m2g section 4)
        for lay, x, base, row0, names, lo, hi, npat in (("A", camxw, 0x7C000, 36, nA, 32, 192, len(pA)),
                                                        ("B", bx, 0x7E000, 4, nB, 32, 192, len(pB))):
            for w in range(x // 8 - 1, x // 8 + 35):
                if not lo <= w < hi:
                    continue
                k = w & 63
                for i in range(27):
                    got = nt(base, row0 + i, k)
                    want = int(names[(36 + i + 32) % 64, w - 32])
                    cnt[lay] += 1
                    bad[lay] += got != want
                    past[lay] += (got & 0x1FFF) >= npat
        r["name_entries_checked"], r["name_entries_differing"], r["entries_past_the_layer's_patterns"] = cnt, bad, past
        s = (camxw - 256) + (camy - 256)
        scene = sum(1 for c in CUTS if s >= c)
        r["course_s"], r["scene"] = s, scene
        L5 = b0["banks_c"][scene]
        dd = v9990screen.load(str(pre))                             # the palette: 4 bytes an entry; the bands' banks 0
        r["bands_bank0_entries_differing_from_L5c"] = {
            int(ln): int((np.array(p[:64], np.int64).reshape(16, 4)[:, :3] & 0x1F != L5).any(1).sum()) for ln, p in dd.bands}
        r["head_bank0_is_L5c_scene0"] = True                         # (mkv9p2.py; the ROM's checked in the report)
        # the pictures: as openMSX shows it; the same dump with every band's bank 0 L5c's (the swap runs' and the
        # scenes' colours for map 2 are m2e's and m2k's); L5c's layers at the port's camera
        rgb = lambda d_: np.round(np.array(v9990screen.render(d_)[0], np.float64) * 255 / 31).astype(np.uint8)
        v9 = rgb(dd)
        l5 = [v for e in L5 for v in (int(e[0]), int(e[1]), int(e[2]), 0)]
        dl5 = v9990screen.Dump(dd.vram, dd.regs, l5 + list(dd.pal[64:]), dd.info,
                               [(ln, l5 + list(p[64:])) for ln, p in dd.bands])
        v9l5 = rgb(dl5)
        wx, wy = camxw - 256, camy + 36 - 256                       # the box's [y, x] of the window's top left
        ref = sB[wy:wy + 212, wx:wx + 256].copy()
        ma = b0["idxA_c"][wy:wy + 212, wx:wx + 256] > 0
        ref[ma] = sA[wy:wy + 212, wx:wx + 256][ma]
        ref = np.round(ref.astype(np.float64) * 255 / 31).astype(np.uint8)
        d = np.abs(tab[:, 4].astype(int) - camxw) + np.abs(tab[:, 5].astype(int) - (camy + 36))
        mt = int(tab[int(np.argmin(d)), 1])
        snap = min(snaps, key=lambda t: abs(t - mt))
        mrow = tab[np.argmin(np.abs(tab[:, 1].astype(int) - snap))]
        r["mame"] = {"tick": snap, "window": [int(mrow[4]), int(mrow[5])]}
        arc = np.asarray(Image.open(v9k / "mame2" / "m2n" / "snap" / f"t{snap:05d}.png").convert("RGB"))
        S, gap, head = 2, 24, 40
        im = Image.new("RGB", (4 * 256 * S + 3 * gap, 240 * S + head), (24, 24, 24))
        im.paste(Image.fromarray(arc).resize((256 * S, arc.shape[0] * S), Image.NEAREST), (0, head))
        for k, pic in ((1, v9), (2, v9l5), (3, ref)):
            im.paste(Image.fromarray(pic[:212]).resize((256 * S, 212 * S), Image.NEAREST), (k * (256 * S + gap), head + 28 * S))
        dr = ImageDraw.Draw(im)
        for k, t in enumerate((f"MAME m2n tick {snap}, window x {int(mrow[4])} y {int(mrow[5])}",
                               f"V9990 openMSX FS-A1GT, round 2 tick {tick}, camera {camxw}",
                               f"the same, bank 0 L5c's (scene {scene})", f"L5c's layers at camera {camxw}, no sprites")):
            dr.text((k * (256 * S + gap) + 4, 4), t, fill=(255, 255, 255))
        dr.text((256 * S + gap + 4, 18), "layer B at map 1's x (256 + cam_x/4) and colours until m2e", fill=(230, 200, 0))
        im.save(out / f"m2g_{name}.png")
        res[name] = r
        print(name, json.dumps(r))
    (out / "m2g_caps.json").write_text(json.dumps(res, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
