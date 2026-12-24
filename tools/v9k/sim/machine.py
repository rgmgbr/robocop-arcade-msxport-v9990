"""machine.py (hw62f, hw63f, 2026-12-22): the machine of machine.c from Python: a build and its labels, runs with break points, keys, the pictures shown.

A game's ROM runs in it some forty times faster than on the machine, so a judge can try hundreds of moments: START at every moment of the attract (startany.py), whole games by chance
(chance.py). It is no emulator for looking at a game: no sprites' or commands' waits beyond openMSX's, no BIOS, no FM sound. What it finds is shown again in openMSX, and what the chips do is
in docs/HW_V9990.md and docs/HW_OPL4.md.

It needs a C compiler (cc); the library goes into build/sim/ by the source's own checksum."""
import ctypes as C
import hashlib
import os
import re
import shutil
import struct
import subprocess
import zlib
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
S = 42954540.0                                                              # ticks a second
LN = 2736                                                                   # ticks a line
P = C.c_void_p
FREC = np.dtype([("t", "<i8"), ("h", "<u8"), ("ha", "<u8"), ("hb", "<u8"), ("n", "<i4"), ("tad", "<i4"), ("a0", "<i2"), ("a1", "<i2"), ("b0", "<i2"), ("b1", "<i2"),
                 ("t0", "<i2"), ("t1", "<i2"), ("tn", "<i2"), ("tpc", "<u2"), ("tbk", "u1"), ("on", "u1"), ("onlat", "u1"), ("st", "u1", 12)],
                align=True)      # a frame shown: its end, its lines' sum (h), what stood at its start (ha) and end (hb); t*: machine.c torn()
EVD = np.dtype([("t", "<i8"), ("frame", "<i4"), ("line", "<i2"), ("kind", "u1"), ("a", "u1"), ("b", "u1"), ("bk", "u1"), ("pc", "<u2")], align=True)
STATE = ("front_mode", "st_map", "flow", "V9_HOLD", "STY_N", "STY_X", "STY_Y", "ED_PH", "st_round", "mus_q", "opl_on")                        # FREC's st, in this order
_lib = None


def library(flags=()):
    """machine.c compiled (once for each state of the source, and of the compiler's FLAGS when the first call gives some: ot0/deadrun.py); None without a C compiler"""
    global _lib
    if _lib:
        return _lib
    src = HERE / "machine.c"
    out = Path(os.environ.get("BUILD") or ROOT / "build") / "sim" / f"machine-{hashlib.sha256(src.read_bytes() + ' '.join(flags).encode()).hexdigest()[:12]}.so"
    if not out.exists():
        cc = shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")
        if not cc:
            return None
        out.parent.mkdir(parents=True, exist_ok=True)
        tmp = out.with_suffix(f".{os.getpid()}")
        subprocess.run([cc, "-O2", "-w", *flags, "-shared", "-fPIC", "-o", str(tmp), str(src)], check=True)
        tmp.replace(out)
    lib, i, q = C.CDLL(str(out)), C.c_int, C.c_int64
    for n, r, a in (("m_new", P, [P, i, i]), ("m_free", None, [P]), ("m_clone", P, [P]), ("m_run", i, [P, q, q]), ("m_brk", None, [P, i, i]), ("m_peek", i, [P, i]), ("m_poke", None, [P, i, i]),
                    ("m_t", q, [P]), ("m_get", i, [P, i]), ("m_set", None, [P, i, q]), ("m_get64", q, [P, i]), ("m_key", None, [P, i, i, i]), ("m_ptr", P, [P, i]), ("m_cap", None, [P, i, i, P]),
                    ("m_draw", None, [P, P]), ("m_size", i, [i]), ("m_shift", None, [P, i, i]), ("m_fill", None, [P, i]), ("m_torn", None, [P, i, i, P]), ("m_tornframe", i, [P, i])):
        f = getattr(lib, n)
        f.restype, f.argtypes = r, a
    assert FREC.itemsize == lib.m_size(0) and EVD.itemsize == lib.m_size(1)
    _lib = lib
    return lib


def labels(path):
    return {m[1]: int(m[2], 16) for m in re.finditer(r"^(\w+):\s+equ\s+\$([0-9a-fA-F]+)", Path(path).read_text(), re.M)}


class Build:
    """a ROM with its label files: PREFIX.rom, PREFIX.labels, PREFIX.farN.labels"""

    def __init__(self, prefix):
        self.prefix = str(prefix)
        self.rom = Path(self.prefix + ".rom").read_bytes()
        self.buf = C.create_string_buffer(self.rom, len(self.rom))
        self.g = labels(self.prefix + ".labels")
        self.f = {}

    def far(self, n):
        if n not in self.f:
            self.f[n] = labels(f"{self.prefix}.far{n if n != 1 else ''}.labels")
        return self.f[n]


class Machine:
    """a machine just powered: opl 1 with an OPL4; phase: how many lines the V9990's frame stands behind the V9958's; noise: 0 its memories full of zeros, else of bytes by chance (the main
    memory, the V9990's memory and palette, the OPL4's memory) as a real one's are; slow: the processor slower by so many per cent; WAVE (below): the KB of the OPL4's wave memory"""
    WAVE = 256                                                              # (128: with its mirrors behind it, up to 4 MB, as a cartridge's)

    def __init__(self, build, opl=1, phase=0, noise=0, slow=0, _of=None):
        self.L, self.b, self.br = library(), build, {}
        if not self.L:
            raise RuntimeError("tools/v9k/sim: no C compiler")
        self.m = _of or self.L.m_new(C.addressof(build.buf), opl, phase)
        if _of:
            return
        g = build.g
        st = np.ctypeslib.as_array(C.cast(self.L.m_ptr(self.m, 10), C.POINTER(C.c_int)), (12,))
        for i, k in enumerate(STATE):
            st[i] = g.get(k, 0)
        st[11] = (g["pcm_s"] if "pcm_s" in g else build.far(16)["pcm_s"]) + 16                      # (the effect that plays)
        if noise:
            self.L.m_fill(self.m, noise)
        if slow:
            self.L.m_set(self.m, 12, slow)
        if self.WAVE == 128:
            self.L.m_set(self.m, 21, 0x1FFFF)

    def wave(self, a, n):
        """n bytes of the OPL4's wave memory from 200000h + a"""
        return C.string_at(self.L.m_ptr(self.m, 16) + a, n)

    def __del__(self):
        if getattr(self, "m", None):
            self.L.m_free(self.m)
            self.m = None

    def clone(self):
        c = Machine(self.b, _of=self.L.m_clone(self.m))
        c.br = dict(self.br)
        c.L.m_torn(c.m, 0, 0, None)
        return c

    # --- the time
    @property
    def t(self):
        return self.L.m_t(self.m) / S

    def run(self, sec=None, until=None, steps=4_000_000_000):
        """SEC seconds on, or UNTIL a time: None, or the address of the break point that ended it; an error of the program (a store where there is no memory, an unknown instruction) is raised"""
        end = int((until if until is not None else self.t + sec) * S)
        while True:
            r = self.L.m_run(self.m, end, steps)
            if r == 1:
                pc = self.L.m_get(self.m, 0)
                for bank, fn in list(self.br.get(pc, [])):
                    if (bank is None or self.L.m_get(self.m, 3) == bank) and (fn is None or fn(self)):
                        return pc
                continue
            if r == 2:
                raise RuntimeError("fault: " + C.string_at(self.L.m_ptr(self.m, 7)).decode())
            if r == 3:
                raise RuntimeError("no end")
            return None

    def stop_at(self, a, bank=None, fn=None):
        """run() ends at address A (with that bank at A000h) when FN, if any, answers true"""
        a = self.b.g[a] if isinstance(a, str) else a
        self.br.setdefault(a, []).append((bank, fn))
        self.L.m_brk(self.m, a, 1)

    def go_on(self, a):
        a = self.b.g[a] if isinstance(a, str) else a
        self.br.pop(a, None)
        self.L.m_brk(self.m, a, 0)

    # --- the memory, the inputs
    def peek(self, a, n=1):
        a = self.b.g[a] if isinstance(a, str) else a
        return sum(self.L.m_peek(self.m, a + i) << 8 * i for i in range(n))

    def poke(self, a, *v):
        a = self.b.g[a] if isinstance(a, str) else a
        for i, x in enumerate(v):
            self.L.m_poke(self.m, a + i, x)

    def key(self, row, bit, down=True):
        self.L.m_key(self.m, row, bit, int(down))

    def joystick(self, pressed):
        """1 up, 2 down, 4 left, 8 right, 10h attack, 20h jump"""
        self.L.m_set(self.m, 5, 0x3F & ~pressed)

    def shift(self, lines):
        """the V9990's frame LINES later from here on"""
        self.L.m_shift(self.m, lines, 0)

    def latched(self):
        """from here on a Y scroll is taken as openMSX takes it: its ninth bit (R#18, R#22) at the frame's start alone, 22 lines behind the VI, and R#17 or R#21 written in the picture begins
        its layer anew from that line (without this the machine takes each at once, in the line that it comes in)"""
        self.L.m_set(self.m, 22, 1)

    def torn(self, least=1):
        """from here on every frame is held against the V9990's memory as it stood at its first line (machine.c torn(): the fields t0, t1, tn, tpc, tbk, tad of frames())"""
        self.pairs = np.zeros((64, 2, 212, 256), "<u2")
        self.L.m_torn(self.m, 1, least, self.pairs.ctypes.data)

    def torn_pictures(self):
        """[(the frame's place in frames(), the picture from the memory of its first line, from that of its end)], the first 64"""
        at = [self.L.m_tornframe(self.m, i) for i in range(64)]
        return [(n, *self.pairs[i]) for i, n in enumerate(at) if n >= 0]

    # --- what was shown and told
    def frames(self):
        n = self.L.m_get(self.m, 4)
        return np.frombuffer(C.string_at(self.L.m_ptr(self.m, 0), n * FREC.itemsize), FREC).copy() if n else np.zeros(0, FREC)

    def events(self):
        n = self.L.m_get(self.m, 5)
        return np.frombuffer(C.string_at(self.L.m_ptr(self.m, 1), n * EVD.itemsize), EVD).copy() if n else np.zeros(0, EVD)

    def notes(self):
        """what no program of ours should do: a command over another, a mask not its layer's, an unknown port"""
        return C.string_at(self.L.m_ptr(self.m, 8)).decode()

    def samples(self):
        n = self.L.m_get(self.m, 14)
        return C.string_at(self.L.m_ptr(self.m, 5), n) if n else b""

    def fm(self):
        """(the sum of the FM's writes, their number)"""
        return self.L.m_get64(self.m, 2), self.L.m_get64(self.m, 4)

    def picture(self):
        """the 212 x 256 dots as they stand now, 15 bits each"""
        o = np.zeros((212, 256), "<u2")
        self.L.m_draw(self.m, o.ctypes.data)
        return o


# --- the game's own ways
KEY = {2: (0, 2), 3: (0, 3), 4: (0, 4), 5: (0, 5), 6: (0, 6), 7: (0, 7), 8: (1, 0), 9: (1, 1), 10: (0, 0)}   # the test builds' keys of the rounds (3 and 6: the shooting range; 10, the 0 key: the ending)


def press(m, sec=0.1):
    """START"""
    m.key(8, 0, True)
    m.run(sec)
    m.key(8, 0, False)


def enter(m, n):
    """START with round N's key held till the game sets the round up. START for 0.9 s: between its pictures the front looks at no key for up to 0.7 s"""
    if n in KEY:
        m.key(*KEY[n], True)
    press(m, 0.9)
    end = m.t + 40
    while (m.peek("st_map") != 0xFF if n == 10 else m.peek("st_round") == 0) and m.t < end:       # (the ending is no round)
        m.run(0.02)
    m.run(0.2)
    if n in KEY:
        m.key(*KEY[n], False)


def clear(m):
    """the round's end as msx/far3.asm x_map_end sets it"""
    m.poke("ED_PH", 3)
    m.poke("mus_q", 255)
    m.poke("t_run", 0)
    m.poke("clr_ev", 0)
    m.poke("clr_vt", 0, 0)
    m.poke("clr_vl", m.peek("vbl_count"))
    m.poke("h_e", 255)


def png(path, dots):
    """a picture() as a PNG"""
    q = dots.astype(np.int64)
    img = (np.stack([q >> 10, q >> 5 & 31, q & 31], -1) * 255 // 31).astype(np.uint8)
    raw = b"".join(b"\0" + r.tobytes() for r in img)

    def part(k, d):
        return struct.pack(">I", len(d)) + k + d + struct.pack(">I", zlib.crc32(k + d))
    Path(path).write_bytes(b"\x89PNG\r\n\x1a\n" + part(b"IHDR", struct.pack(">IIBBBBB", img.shape[1], img.shape[0], 8, 2, 0, 0, 0)) + part(b"IDAT", zlib.compress(raw, 6)) + part(b"IEND", b""))
