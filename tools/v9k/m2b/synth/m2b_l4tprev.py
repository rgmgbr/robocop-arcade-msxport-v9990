#!/usr/bin/env python3
"""Step m2b, part synth: the previews of L4t (L4 with the HUD's top band kept in layer B), made by l1l4's own preview
script on m2b_l4t.py's variant.

    M2B_RUNS=<the run folders> V9K_MAP=2 ~/.venvs/msxports/bin/python -I tools/v9k/m2b/synth/m2b_l4tprev.py VARIANTDIR PREVDIR

VARIANTDIR is m2b_l4t.py's OUTDIR/L4t (its layers_L4.npz and bands.json; l1l4's other inputs are linked in). Runs
tools/v9k/m2b/l1l4/l1l4_prev.py's main() unchanged, with its inputs read from VARIANTDIR and its pictures written into
PREVDIR. Its third panel is then L4t's picture with L4t's HUD (bands.json's L4_k8 = the variant), and its labels name it
L4t. Its depth previews are l1l4's (the depth of L4t is L4's: the props and the play cells do not change).
"""
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "l1l4"))

import l1l4common as L  # noqa: E402

LINKED = ("runs.pkl", "depth_ticks.json", "prop_life.pkl", "lines.json", "rom.json", "layers.npz", "layers.json")


def main(vdir, pdir):
    vdir, pdir = Path(vdir), Path(pdir)
    for f in LINKED:
        if not (vdir / f).exists() and (L.OUT / f).exists():
            os.symlink(L.OUT / f, vdir / f)
    pdir.mkdir(parents=True, exist_ok=True)
    L.OUT, L.PREV = vdir, pdir
    import l1l4_prev as P                      # binds OUTD = L.PREV at import
    orig = P.label

    def label(img, text, n=14):
        text = text.replace("(k = 8: scenery cells in A away from props)",
                            "(k = 8: scenery cells in A away from the props and off the HUD's top band)")
        text = text.replace("step m2b, part l1l4", "step m2b, part synth: L4t = L4 with the HUD's top band in B")
        return orig(img, re.sub(r"\bL4\b", "L4t", text), n)

    P.label = label
    P.main()


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
