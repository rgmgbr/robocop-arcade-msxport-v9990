"""m2r4_side.py OUT.png ITEM [ITEM ...]: side-by-side pairs for m2r4's report, MAME's picture left, the V9990's right.

An ITEM is "MAME_PNG|-:Y0:DUMP|-:LABEL": MAME's picture from its line Y0 (the V9990's window shows 212 lines: the play's
layout A shows the arcade's lines 28-239, the front and the name entry its lines from 8: msx/far15.asm BT_EDY), and a
V9990 dump's prefix (tools/openmsx_game.tcl rg_dump9 or rg_dump9_now), rendered by tools/v9990screen.py. A dump with
bands (.v9bands, rg_dump9) is rendered as tools/v9k/m2k/m2k_caps.py renders it: the top band's palette from the band at
212 or later (fixed_bands), the bottom band's entries line by line (low_lines, build/v9k/game2/m2k3_low.json when it
is there); a dump without bands (rg_dump9_now) holds one palette only, so its HUD and characters may show false
colours. LABEL is written over the pair.

Run with the shared venv (PIL): ~/.venvs/msxports/bin/python -I tools/v9k/m2r4/m2r4_side.py ...
"""
import json
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import v9990screen as V  # noqa: E402
sys.path.insert(0, os.path.join(HERE, "..", "m2k"))
import m2k_caps as K  # noqa: E402

LOWJ = os.path.join(HERE, "..", "..", "..", "build", "v9k", "game2", "m2k3_low.json")
_low = None

W, H, GAP, TOP = 256, 212, 6, 12


def v9(prefix):
    global _low
    d = V.load(prefix)
    if d.bands:
        bands = K.fixed_bands(d)
        if _low is None and os.path.exists(LOWJ):
            with open(LOWJ) as f:
                _low = json.load(f)
            for v in _low.values():
                v["inv"] = {(b, e): int(p) for p, (b, e) in v["ent"].items()}
        if _low:
            bands, _ = K.low_lines(bands, _low)
        d = V.Dump(d.vram, d.regs, d.pal, d.info, bands)
    pic, _ = V.render(d)
    im = Image.new("RGB", (W, H))
    im.putdata([tuple((c * 255 + 15) // 31 for c in px) for row in pic[:H] for px in row])
    return im


def mame(path, y0):
    im = Image.open(path).convert("RGB")
    if im.size[0] != W:
        im = im.resize((W, im.size[1] * W // im.size[0]))
    return im.crop((0, y0, W, y0 + H))


def main(argv):
    if len(argv) < 3:
        sys.exit(__doc__)
    items = [a.split(":", 3) for a in argv[2:]]
    out = Image.new("RGB", (2 * W + GAP, len(items) * (H + TOP + GAP)), (48, 48, 48))
    d = ImageDraw.Draw(out)
    for i, (mp, y0, dp, label) in enumerate(items):
        y = i * (H + TOP + GAP)
        d.text((2, y), label, fill=(255, 255, 0))
        if mp != "-":
            out.paste(mame(mp, int(y0)), (0, y + TOP))
        if dp != "-":
            out.paste(v9(dp), (W + GAP, y + TOP))
    out.save(argv[1])


if __name__ == "__main__":
    main(sys.argv)
