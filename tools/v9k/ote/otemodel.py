"""otemodel.py (step ote, 2026-12-23): the ending as the V9990 must show it: from mkv9end.py's data (the streams unpacked, end.json) the chip's memory, its registers and its palette of
every arcade frame of states 2 to 6, and the picture that P1 draws from them. The checks hold it against MAME's frames (otecheck.py) and the machine's pictures against it (oterun.py).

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
        v = np.zeros(0x80000, np.uint8)
        for i, (at, n) in enumerate(self.d["parts"]):
            b = zx0.unpack((out / f"end{i}.zx0").read_bytes())
            assert len(b) == n
            v[at:at + n] = np.frombuffer(b, np.uint8)
        self.v, self.rows = v, np.array(self.d["rows"])
        self.a, self.b = self.plane(M.NAMES_A, 0), self.plane(M.NAMES_B, 0x40000)
        p = v[M.S_PAT:M.S_PAT + 0x8000].reshape(16, 16, 128)
        p = np.stack([p >> 4, p & 15], -1).reshape(16, 16, 16, 16)
        self.s = p.swapaxes(1, 2).reshape(256, 16, 16)                      # (number, line, dot)

    def plane(self, names, pats):
        n = (self.v[names:names + 8192:2] | self.v[names + 1:names + 8193:2].astype(int) << 8).reshape(64, 64)
        g = self.v[pats:pats + 0x10000].reshape(64, 8, 32, 4).swapaxes(1, 2).reshape(2048, 8, 4)
        g = np.stack([g >> 4, g & 15], -1).reshape(2048, 8, 8)
        return g[n].swapaxes(1, 2).reshape(512, 512)

    def sat(self, f):
        """the sprite table's 125 entries: Y (a line less), pattern, X, attribute"""
        s, _ = C.places(f)
        t = [(C.WIN - 17, 1, C.TEXT_X + 16 * k, 0x80) for k in range(6)] + [(C.WIN + C.PIC_H - 1, 1, C.TEXT_X + 16 * k, 0x80) for k in range(6)]
        if f >= C.S4:
            top = s + 8                                                     # (row r: the column's lines 16 r - 8 and on)
            r = top // 16
            for q in range(r, r + 9):
                y = C.WIN + 16 * q - top - 1
                t += [(y, int(self.rows[q][k]) if 0 <= q < len(self.rows) else 0, C.TEXT_X + 16 * k, 0x80) for k in range(6)]
        return t + [(0xE0, 0, 0, 0x10)] * (125 - len(t))

    def palette(self, f):
        """the 64 entries (5 bits a channel) over the change and from it on, one line each: (64 x 3, [(line, entry, colour)])"""
        out = np.zeros((64, 3), int)
        for k, g in enumerate("BAT"):
            out[16 * k:16 * k + 16] = C.five(C.faded(self.d["banks"][k], C.level(g, f)))
        return out, [(M.BAND + i, e, C.five(C.faded(c, C.level("B", f)))) for i, (e, c) in enumerate(self.d["band"])]

    def picture(self, f):
        _, sx = C.places(f)
        pal, band = self.palette(f)
        by = np.repeat(pal[None], 212, 0)
        for line, e, c in band:
            by[line:, e] = c
        a, b = self.a[LINES + 6][:, :256], self.b[LINES + 6][:, (np.arange(256) + sx) % 512]
        e = np.where(a > 0, 16 + a, b)
        done, count = np.zeros((212, 256), bool), np.zeros(212, int)
        for y, n, x, at in self.sat(f):
            y = (y + 1) & 255
            for i in range(16):
                if y + i < 212:
                    count[y + i] += 1
                    if count[y + i] <= 16 and not at & 0x10:
                        q = self.s[n][i]
                        put = (q > 0) & ~done[y + i, x:x + 16]
                        e[y + i, x:x + 16][put] = (at >> 6) * 16 + q[put]
                        done[y + i, x:x + 16] |= q > 0
        self.most = count.max()
        return pack15(np.take_along_axis(by, e[..., None].repeat(3, -1), 1))
