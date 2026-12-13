"""m2r2_side.py OUT.png MAME_PNG|- DUMP|- [MAME_PNG|- DUMP|- ...]: side-by-side rows, MAME's picture (its lines
28-239, the edition's window: layout A) left and the V9990's (a dump's prefix, rendered by tools/v9990screen.py)
right, for the step's report (m2r2: the round change's and map 2's screens against the arcade's).

Run with the shared venv (PIL): ~/.venvs/msxports/bin/python -I tools/v9k/m2r2/m2r2_side.py ...
"""
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import v9990screen as V  # noqa: E402

W, H, GAP = 256, 212, 8


def v9(prefix):
    pic, _ = V.render(V.load(prefix))
    im = Image.new("RGB", (W, H))
    im.putdata([tuple((c * 255 + 15) // 31 for c in px) for row in pic for px in row])
    return im


def mame(path):
    im = Image.open(path).convert("RGB")
    return im.crop((0, 28, W, 28 + H)) if im.size[1] >= 240 else im.resize((W, H))


def main(argv):
    out, rest = argv[0], argv[1:]
    rows = [(rest[i], rest[i + 1]) for i in range(0, len(rest) - 1, 2)]
    sheet = Image.new("RGB", (2 * W + GAP, len(rows) * (H + GAP) - GAP), (40, 40, 40))
    for k, (m, d) in enumerate(rows):
        y = k * (H + GAP)
        if m != "-":
            sheet.paste(mame(m), (0, y))
        if d != "-":
            sheet.paste(v9(d), (W + GAP, y))
    sheet.save(out)
    print(f"{out}: {len(rows)} rows (MAME | V9990)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
