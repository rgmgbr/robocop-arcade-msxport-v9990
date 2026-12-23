"""otemodel.py (step ote, 2026-12-23): the ending as the V9990 must show it, for every arcade frame of states 2 to 6: both layers out of mkv9end.py's streams, unpacked, through their names, at
their scrolls; over them the credits' column as the text layer draws it, a dot a dot (otecom.Arcade.column), cut at its window; all with the palette of that frame and line. How the
machine gets the column there (sprites, covers, patterns that take turns) is not looked at here: the picture must be this one. The checks hold it against MAME's frames (otecheck.py) and the
machine's pictures against it (oterun.py).

A picture is 212 x 256 of 15 bits (5 a channel: red << 10 | green << 5 | blue), as tools/v9k/sim/machine.py gives them."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mkv9end as M  # noqa: E402
import otecom as C  # noqa: E402
import zx0  # noqa: E402

LINES = np.arange(212)


def pack15(c5):
    c5 = np.asarray(c5)
    return (c5[..., 0] << 10 | c5[..., 1] << 5 | c5[..., 2]).astype(np.uint16)


class Model:
    def __init__(self, out=None):
        out = Path(out or C.OUT)
        self.d = json.loads((out / "end.json").read_text())
        self.arcade = C.Arcade(*self.d["texts"])
        self.ext, self.col = self.arcade.ext, M.inked(self.arcade.column())
        self.frames = C.S0 - C.S2 + self.ext                                # of states 2 to 6
        v = np.zeros(0x80000, np.uint8)
        for i, (at, n) in enumerate(self.d["parts"]):
            b = zx0.unpack((out / f"end{i}.zx0").read_bytes())
            assert len(b) == n
            v[at:at + n] = np.frombuffer(b, np.uint8)
        self.v = v
        self.a, self.b = self.plane(M.NAMES_A, 0), self.plane(M.NAMES_B, 0x40000)

    def plane(self, names, pats):
        n = (self.v[names:names + 8192:2] | self.v[names + 1:names + 8193:2].astype(int) << 8).reshape(64, 64)
        g = self.v[pats:pats + 0x10000].reshape(64, 8, 32, 4).swapaxes(1, 2).reshape(2048, 8, 4)
        g = np.stack([g >> 4, g & 15], -1).reshape(2048, 8, 8)
        return g[n].swapaxes(1, 2).reshape(512, 512)

    def palette(self, f):
        """the 64 entries (5 bits a channel) over the change and from it on, one line each: (64 x 3, [(line, entry, colour)])"""
        out = np.zeros((64, 3), int)
        for k, g in enumerate("BAT"):
            out[16 * k:16 * k + 16] = C.five(C.faded(self.d["banks"][k], C.level(g, f, self.ext)))
        return out, [(M.BAND + i, e, C.five(C.faded(c, C.level("B", f, self.ext)))) for i, (e, c) in enumerate(self.d["band"])]

    def picture(self, f):
        s, sx = C.places(f, self.ext)
        pal, band = self.palette(f)
        by = np.repeat(pal[None], 212, 0)
        for line, e, c in band:
            by[line:, e] = c
        a, b = self.a[LINES + 6][:, :256], self.b[LINES + 6][:, (np.arange(256) + sx) % 512]
        e = np.where(a > 0, 16 + a, b)
        n = np.arange(C.PIC_H) + s                                          # the column's lines in the window
        ok, pen = (n >= 0) & (n < len(self.col)), np.zeros((C.PIC_H, 8 * C.CW), int)
        pen[ok] = self.col[n[ok]]
        box = e[C.WIN:C.WIN + C.PIC_H, C.TEXT_X:C.TEXT_X + 8 * C.CW]
        box[pen > 0] = 32 + pen[pen > 0]
        return pack15(np.take_along_axis(by, e[..., None].repeat(3, -1), 1))
