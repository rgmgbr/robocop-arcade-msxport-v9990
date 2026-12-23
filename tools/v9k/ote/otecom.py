"""otecom.py (step ote, 2026-12-23): what the arcade's ending is, for its maker (mkv9end.py), its model and its checks. Everything is read from the set and from the program at build
time, the palette from the capture that the MSX2 edition's converter reads too (tools/mameending.lua: build/mame/ending). The arcade's states and rules were measured on MAME, every frame
of the ending (endcap.lua); frame numbers are that capture's: $243800 becomes 1 at frame 953.

THE PICTURE. BAC06 #1 holds the car and RoboCop (144 x 128 dots, see-through in the car's windows), BAC06 #2 the skyline (512 x 128, seen through the windows alone), the text layer the
credits' column (12 characters, x 152-247), all of it on MAME's lines 56-183, black around it.

THE STATES ($243800), by their first frames: 1 (953) the round's last picture fades out, a step every 4 frames; 2 (1031) this picture fades in, a step every 3; 3 (1113) stands; 4 (1119) the
skyline goes left and the column up, a dot every 2 frames; 5 (3824) the column stands, the skyline goes on; 6 (3951) all fades out, a step every 3; 0 (4009) the round's end."""
import os
import struct
import sys
import zipfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import msxending as E  # noqa: E402
from levelmap import REGIONS, decode_tiles, palette  # noqa: E402
from msxhud import char_ROM, char_pens  # noqa: E402

BUILD = Path(os.environ.get("BUILD") or ROOT / "build")
OUT = Path(os.environ.get("OTE_OUT") or BUILD / "v9k/end")
SET = Path(os.environ.get("SET") or ROOT / "arcade/robocop.zip")
S1, S2, S3, S4, S5, S6, S0 = 953, 1031, 1113, 1119, 3824, 3951, 4009            # the states' first frames
PIC_W, PIC_H, STRIP = 144, 128, 512
MAME_Y, WIN = 56, 42                    # the picture's first line on MAME's frame and on the V9990's (240 lines centred on 212)
TEXT_X, CW = 152, 12
S_FIRST = -192                          # the column's line at the window's top when state 4 begins

# The fades (8 bits a channel): out, a colour is max(0, c - level); in, min(c, level). The four groups of the arcade's palette have a level each: T the text's, S the sprites', A BAC06 #1's, B
# BAC06 #2's. The levels are the steps' numbers as the program's own multiplications leave them, the first at the frame given, then every STEP frames; past the last one: nothing is left
# (out), the colour itself (in).
OUT1 = {"T": (955, (4, 16, 28, 40, 52, 64, 76, 88, 100, 112, 124, 136, 148, 160, 172, 184, 196, 208, 224)),
        "S": (956, (4, 16, 28, 40, 52, 64, 76, 88, 100, 112, 124, 136, 148, 164, 176, 188, 200, 212, 224)),
        "A": (957, (8, 20, 32, 44, 56, 68, 80, 92, 104, 116, 128, 140, 152, 164, 176, 188, 200, 216, 228)),
        "B": (958, (8, 20, 32, 44, 56, 68, 80, 92, 104, 116, 128, 140, 156, 168, 180, 192, 204, 216, 228))}
IN2 = {"T": (1032, (4, 12, 20, 28, 36, 44, 52, 64, 72, 80, 88, 96, 104, 112, 120, 128, 140, 148, 156, 164, 172, 180, 192, 200, 208, 216, 224, 230)),
       "A": (1033, (4, 12, 24, 32, 40, 48, 56, 64, 72, 80, 88, 96, 104, 116, 124, 132, 140, 148, 156, 164, 176, 184, 192, 200, 208, 216, 228)),
       "B": (1034, (8, 16, 24, 32, 40, 48, 56, 64, 72, 84, 92, 100, 108, 116, 124, 132, 140, 152, 160, 168, 176, 184, 192, 204, 212, 220, 228))}
OUT6 = {"T": (3953, tuple(4 + 12 * k for k in range(19))), "A": (3954, tuple(8 + 12 * k for k in range(19))), "B": (3955, tuple(12 + 12 * k for k in range(19)))}


def five(v):
    """8 bits a channel -> the V9990's 5, to the nearest"""
    return (np.asarray(v).astype(int) * 31 * 2 + 255) // 510


def level(group, f):
    """(kind, level) of a group at frame F of states 2 to 6: kind 0 the colour as it is, 1 min(c, level), 2 max(0, c - level)"""
    if f < S3:
        at, lv = IN2[group]
        k = (f - at) // 3
        return (1, 0) if k < 0 else (1, lv[k]) if k < len(lv) else (0, 0)
    if f < S6:
        return 0, 0
    at, lv = OUT6[group]
    k = (f - at) // 3
    return (0, 0) if k < 0 else (2, lv[k]) if k < len(lv) else (2, 255)


def faded(c, kind_level):
    k, v = kind_level
    c = np.asarray(c).astype(int)
    return c if k == 0 else np.minimum(c, v) if k == 1 else np.maximum(0, c - v)


def places(f):
    """(the column's line at the window's top, the skyline's x) at frame F of states 2 to 6. As state 5 begins the arcade counts the skyline's step twice: two dots at frame 3825"""
    n = max(0, f - S4)
    return S_FIRST + min(n, S5 - 1 - S4) // 2, (min(n, S6 - S4) // 2 + (f > S5)) % STRIP


class Arcade:
    def __init__(self, portline=""):
        self.prog = (BUILD / "arcade/maincpu.bin").read_bytes()
        cap = Path(os.environ.get("ENDING_CAP") or BUILD / "mame/ending")
        self.pal = palette((cap / "pal_1200.bin").read_bytes(), (cap / "palx_1200.bin").read_bytes()).astype(int)
        with zipfile.ZipFile(SET) as z:
            self.files = {n: z.read(n) for n in z.namelist()}
        self.car = self.layer("tiles1", [E.PF1])[64:64 + PIC_H, :PIC_W]            # palette entries, -1 see-through
        self.sky = self.layer("tiles2", E.PF2)[64:64 + PIC_H]
        self.rom = char_ROM(str(SET))
        self.rows, self.port = self.texts(portline)

    def layer(self, region, ats):
        parts, size, base = REGIONS[region]
        raw = bytearray(size)
        for f, off in parts:
            raw[off:off + len(self.files[f])] = self.files[f]
        tiles = decode_tiles(bytes(raw)).astype(int)
        out = np.zeros((256, 256 * len(ats)), int)
        for p, at in enumerate(ats):
            for k, w in enumerate(struct.unpack_from(">256H", self.prog, at)):
                y, x = 16 * (k // 16), 256 * p + 16 * (k % 16)
                t = tiles[(w & 0xFFF) % len(tiles)]
                out[y:y + 16, x:x + 16] = np.where(t > 0, base + (w >> 12) * 16 + t, -1)
        return out

    def texts(self, portline):
        """(the credits' rows, each 12 character codes, the port's lines among them; where those stand: tools/msxending.py's places, the MSX2 edition's)"""
        rows = E.credits(self.prog)
        shown = ["".join(E.show(ord(c)) for c in t) for t, _ in rows]
        text = [t or " " * CW for t, _ in rows]
        port = portline.split("|") if portline else []
        at = {}
        if port:
            end = next(i for i, t in enumerate(shown) if t.strip() == "THE")
            last = max(i for i, (t, _) in enumerate(rows) if t and i < end)
            first = last + 1 + max(1, (end - last - 1 - 2 * len(port) + 1) // 2)
            if len(port) > 8 or first + 2 * len(port) - 2 >= end:
                raise ValueError("the port's lines reach THE END")
            for k, r in enumerate(port):
                if r.strip():
                    if len(r) > CW or rows[first + 2 * k][0]:
                        raise ValueError(f"the port's line {r!r}: too long, or over a credit")
                    text[first + 2 * k] = "".join(chr(0x90 + ord(c) - 97 if "a" <= c <= "z" else ord(c)) for c in r.center(CW))
                    at[first + 2 * k] = r
        return text, at

    def glyph(self, c):
        return np.array(char_pens(self.rom, ord(c)))

    def column(self):
        """the credits' column: its dots' pens (0 to 15), 8 lines a row"""
        return np.concatenate([np.concatenate([self.glyph(c) for c in t], 1) for t in self.rows])
