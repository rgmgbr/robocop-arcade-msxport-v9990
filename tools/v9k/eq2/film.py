#!/usr/bin/env python3
"""The V9990's picture, frame by frame, from what tools/v9k/eq2/eyes.tcl kept of a run (eq2v, 2026-12-21).

Run with ~/.venvs/msxports/bin/python3 (numpy, PIL). As a module (tools/v9k/eq2/look.py uses it):
    for fr in Film(RUN / "ey.bin").frames(): ...      a Frame each V9990 frame: its number, time, the game's state, the picture
As a program:
    film.py --check PREFIX...          a dump of tools/v9k/bn2/bnshot.tcl drawn here and by tools/v9k/bn2/shot.py: the same dots?
    film.py --png RUN OUT.png T [T..]  the frames at these seconds, side by side (scale 2)
    film.py --strip RUN OUT.png T0 N   N frames in a row from T0 on
    film.py --crop RUN OUT.png T0 T1 X0 Y0 X1 Y1 [ZOOM [COLS]] a part of the picture, large: every one that differs from the one before, its time and the frames it stood
    film.py --every RUN OUT T0 T1 STEP [COLS ROWS [SCALE]]     a picture every STEP seconds on sheets OUT_00.png, OUT_01.png ... (8 x 6, scale 1), its time and its
                                       game's place (round, camera, his state) under it
    film.py --info RUN                 frames, seconds, what the file holds
    film.py --trust RUN                is the film whole: no frame left out or doubled, the palette and the registers rebuilt from the writes equal to the next sample's, at which
                                       of a line's clocks the palette's bytes come

The drawing is tools/v9990screen.py's P1 (openMSX 22's own code, transcribed) on whole arrays: both layers with their scroll, the priority region, the
palette banks (R#13), the sprites with the 16-a-line rule, the backdrop. The memory is the one of the picture's first line, but where the recorder kept
finer samples (::ey_fine): there each line has the memory that the beam met. Registers and palette by lines: a write before a line's
first dot holds for it, a later one from the next line on (Frame.palbad has the palette bytes that came amid a line's dots). R#8's display bit is taken as openMSX takes it, at the chip's frame start (28 lines before the picture's first line).
"""
import struct
import sys
import zlib
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "bn2"), str(HERE.parents[1])]

W, H = 256, 212
LINE = 1368.0 / 21477270.0
FRAME = 262 * LINE
STATE = struct.Struct("<4Bi4h8B")                       # eyes.tcl ey_state's first part; then 512 bytes of the renderer's RAM and three marks (and a 1 where the slots' 256 keys follow)
ST_LEN = STATE.size + 516
NAMES = "map round flow hold tick camx camy rx ry rstate energy lives weapon edph front joy".split()
YS = np.arange(H)
XS = np.arange(W)


class Rec:
    __slots__ = ("kind", "n", "t", "line", "state", "v", "keys", "ev", "regs", "pal", "lines", "data")


def records(path):
    """the file's samples, one after another"""
    with open(path, "rb") as f:
        while True:
            h = f.read(21)
            if len(h) < 21:
                return
            kind, n, t, line, ln = struct.unpack("<cidii", h)
            z = f.read(ln)
            if len(z) < ln:
                return                                  # (a run cut short)
            x = zlib.decompress(z, -15)
            r = Rec()
            r.kind, r.n, r.t, r.line = kind.decode(), n, t, line
            p = 0
            r.state, r.v, r.keys, r.ev = None, None, None, []
            if r.kind == "A":
                s = STATE.unpack_from(x)
                r.state = dict(zip(NAMES, s))
                r.v = x[STATE.size:ST_LEN]
                p = ST_LEN
                if r.v[515]:
                    r.keys = np.frombuffer(x, "<u2", 256, p)
                    p += 512
                m, = struct.unpack_from("<i", x, p)
                p += 4
                r.ev = list(struct.iter_unpack("<d3B", x[p:p + m]))
                p += m
            r.regs = np.frombuffer(x, np.uint8, 64, p)
            r.pal = np.frombuffer(x, np.uint8, 256, p + 64)
            p += 320
            k = (len(x) - p) // 130
            d = np.frombuffer(x, np.uint8, k * 130, p).reshape(k, 130)
            r.lines = d[:, 0].astype(np.int64) + 256 * d[:, 1].astype(np.int64)
            r.data = d[:, 2:]
            yield r


def rgb555(pal):
    """256 bytes of the palette: 64 colours, 15 bits"""
    p = pal.reshape(64, 4).astype(np.uint16) & 31
    return (p[:, 0] << 10) | (p[:, 1] << 5) | p[:, 2]


def to_rgb(pic):
    """15-bit colours as 8 bits a channel"""
    p = pic.astype(np.int64)
    return (np.stack([p >> 10, (p >> 5) & 31, p & 31], -1) * 255 // 31).astype(np.uint8)


class Chip:
    """the memory, drawn"""

    def __init__(self):
        self.vram = np.zeros((4096, 128), np.uint8)
        self.px = np.zeros((4096, 256), np.uint8)

    def put(self, lines, data):
        if len(lines):
            self.vram[lines] = data
            self.px[lines, 0::2] = data >> 4
            self.px[lines, 1::2] = data & 15

    def names(self):
        w = self.vram[3968:4096].reshape(2, 64, 128)      # 7C000h, 7E000h
        return (w[:, :, 0::2].astype(np.int64) | (w[:, :, 1::2].astype(np.int64) << 8)) & 0x1FFF

    def draw(self, regs, y0=0, y1=H, on=True):
        """lines y0 to y1: the colour's entry (0-63) of every dot, where it comes from (0 the backdrop, 1 layer B, 2 layer A, 3 a sprite), the sprite's
        number (-1), what the 16-a-line rule left out [(line, sprite)], and the VRAM's lines that were read"""
        r = [int(v) for v in regs]
        ys = YS[y0:y1]
        n = len(ys)
        used = np.zeros(4096, bool)
        idx = np.full((n, W), r[15] & 63, np.uint8)
        src = np.zeros((n, W), np.uint8)
        sid = np.full((n, W), -1, np.int16)
        self.pens = None, None
        if not on or r[6] & 0xC0:
            return idx, src, sid, [], used
        ax, ay, bx, by = r[19] % 8 + 8 * r[20], r[17] + 256 * r[18], r[23] % 8 + 8 * r[24], r[21] + 256 * r[22]
        rmask = {0: 0x1FF, 1: 0xFF, 2: 0x1FF, 3: 0xFF}[r[18] >> 6]
        off = r[13] & 15
        nm = self.names()
        dots = []
        for k, (sx, dy, bank) in enumerate(((ax, (ay & ~rmask & 0x1FF) + ((ys + ay) & rmask), (off & 3) << 4), (bx, (ys + by) & 0x1FF, (off & 12) << 2))):
            X = (XS + sx) & 511
            num = nm[k][dy >> 3][:, X >> 3]
            ln = (num >> 5) * 8 + (dy & 7)[:, None] + 2048 * k
            used[ln[:, ::8]] = True
            used[ln[:, -1]] = True
            used[3968 + 64 * k + (dy >> 3)] = True
            d = self.px.ravel()[ln * 256 + (num & 31) * 8 + (X & 7)[None, :]]
            dots.append((d, bank))
        t = r[27] & 3
        px0 = 256 if t == 0 else t << 6
        t = r[27] & 12
        py = 256 if t == 0 else t << 4
        a, b = dots
        front = a[0] != 0
        back = b[0] != 0
        if px0 >= 256:
            idx = np.where(back, b[1] + b[0], idx).astype(np.uint8)
            src[back] = 1
            idx = np.where(front, a[1] + a[0], idx).astype(np.uint8)
            src[front] = 2
            top = front
        else:
            swap = (XS[None, :] >= np.where(ys >= py, 0, px0)[:, None])
            for sw, (lo, l0), (hi, h0) in ((~swap, (b, 1), (a, 2)), (swap, (a, 2), (b, 1))):
                m = sw & (lo[0] != 0)
                idx[m] = (lo[1] + lo[0])[m]
                src[m] = l0
                m = sw & (hi[0] != 0)
                idx[m] = (hi[1] + hi[0])[m]
                src[m] = h0
            top = np.where(swap, back, front)
        drop = []
        if not r[8] & 0x40:
            tab = self.vram[2044:2048].reshape(128, 4)[:125]            # 3FE00h
            used[2044:2048] = True
            sy = tab[:, 0].astype(np.int64) + 1
            rel = (ys[:, None] - sy[None, :]) & 255
            vis = rel < 16
            cnt = np.cumsum(vis, 1)
            shown = ~(tab[:, 3] & 0x10).astype(bool)
            show = vis & (cnt <= 16) & shown
            lost = vis & (cnt > 16) & shown
            pat0 = ((r[25] & 14) << 14) // 128
            scol = np.zeros((n, W), np.uint8)
            slev = np.zeros((n, W), bool)
            for s in np.nonzero(show.any(0) | lost.any(0))[0][::-1]:
                at = int(tab[s, 3])
                x0 = int(tab[s, 2]) + 256 * (at & 3)
                if x0 > 1008:
                    x0 -= 1024
                xa, xb = max(x0, 0), min(x0 + 16, W)
                if xa >= xb:
                    continue
                num = int(tab[s, 1])
                cell = self.px[pat0 + (num & 0xF0):pat0 + (num & 0xF0) + 16, (num & 15) * 16:(num & 15) * 16 + 16]
                rows = np.nonzero(show[:, s])[0]
                if len(rows):
                    used[pat0 + (num & 0xF0) + rel[rows, s]] = True
                    c = cell[rel[rows, s]][:, xa - x0:xb - x0]
                    m = c != 0
                    bank = (at >> 2) & 0x30
                    for a_, v in ((scol, c + bank), (sid, s), (slev, not at & 0x20)):
                        z = a_[rows[0]:rows[-1] + 1, xa:xb] if rows[-1] - rows[0] + 1 == len(rows) else None
                        if z is not None:
                            z[m] = v[m] if isinstance(v, np.ndarray) else v
                        else:
                            z = a_[rows][:, xa:xb]
                            z[m] = v[m] if isinstance(v, np.ndarray) else v
                            a_[rows, xa:xb] = z
                rows = np.nonzero(lost[:, s])[0]
                for y in rows:
                    k = int((cell[rel[y, s]][xa - x0:xb - x0] != 0).sum())
                    if k:
                        drop.append((int(ys[y]), int(s), k))
            m = (sid >= 0) & (slev | ~top)
            sid[~m] = -1
            idx = np.where(m, scol, idx)
            src[m] = 3
        self.pens = a[0], b[0]
        return idx, src, sid, drop, used


class Frame:
    __slots__ = ("n", "t", "s", "v", "regs", "pal", "on", "idx", "src", "sid", "drop", "rgb", "used", "ev", "pals", "bands", "mid", "fresh", "table", "amid", "scroll",
                 "changed", "amid_lines", "palbad", "pa", "pb", "keys", "end")


class Film:
    def __init__(self, path):
        self.path = Path(path)
        self.chip = Chip()

    def frames(self, t0=0.0, t1=1e9, amid=True):
        """every frame of the V9990 from t0 to t1. fr.fresh: not the same dots as the frame before; fr.amid: (dots, lines) that differ at the picture's end by
        what the VRAM got while it was drawn"""
        ch = self.chip
        q = []
        r8 = 0x80
        old = None
        for r in records(self.path):
            if r.kind != "A" or not q:
                if q or r.kind == "A":
                    q.append(r)
                else:
                    ch.put(r.lines, r.data)
                continue
            fr = self._one(q, r.ev, old, t0 <= q[0].t < t1, amid)
            q = [r]
            if fr.t >= t1:
                return
            if fr.t >= t0:
                yield fr
                old = fr

    def _one(self, q, ev, old, want, amid):
        """the frame of q[0] (its A), with the events that came after it"""
        ch = self.chip
        a = q[0]
        ch.put(a.lines, a.data)
        fr = Frame()
        fr.n, fr.t, fr.s, fr.regs, fr.pal = a.n, a.t, a.state, a.regs, a.pal
        fr.v, fr.keys = a.v, a.keys
        # R#8 as the chip's frame start found it
        r8, late = int(a.regs[8]), a.t - 28 * LINE
        for t, k, x, y in reversed(a.ev):
            if t < late:
                break
            if k == 2 and x == 8:
                r8 = -1                                  # (changed since: the value before it, below)
        if r8 < 0:
            r8 = getattr(self, "r8", 0x80)
            for t, k, x, y in a.ev:
                if t >= late:
                    break
                if k == 2 and x == 8:
                    r8 = y
        fr.on = bool(r8 & 0x80)
        self.r8 = int(a.regs[8])
        fr.ev = ev
        fr.changed = a.lines
        if want:
            # the registers and the palette by lines
            regs = a.regs.copy()
            pal = a.pal.copy()
            cuts, pals, palbad = [(0, regs.copy())], [(0, rgb555(pal))], []
            for t, k, x, y in ev:
                ln = (t - a.t) / LINE
                if ln >= 212:
                    break
                u = (ln % 1) * 1368                           # (the line's clock: its first dot at 252, its last at 1275; the rest is the blank and the borders)
                first = int(ln) + (u >= 252)
                if k == 1:
                    e = (x - (2 if x & 3 == 0 else 1)) & 255
                    pal[e] = y
                    if pals[-1][0] == first:
                        pals[-1] = (first, rgb555(pal))
                    else:
                        pals.append((first, rgb555(pal)))
                    if 252 <= u < 1276:
                        palbad.append((int(ln), int(u)))
                elif x not in (8, 9, 10, 11, 12, 14) and regs[x] != y:
                    regs[x] = y
                    if cuts[-1][0] == first:
                        cuts[-1] = (first, regs.copy())
                    else:
                        cuts.append((first, regs.copy()))
            fr.palbad = palbad
            fr.mid = [c for c in cuts[1:] if c[0] < H]
            cuts = [c for c in cuts if c[0] < H]
            p = np.zeros((H, 64), np.uint16)
            for ln, c in pals:
                p[ln:] = c
            fr.pals = p
            fr.bands = [ln for ln, _ in pals if ln < H]
            key = (a.regs[6:29].tobytes(), fr.on, p.tobytes(), tuple((c[0], c[1].tobytes()) for c in cuts))
            same = old is not None and getattr(self, "key", None) == key and not (len(a.lines) and old.used[a.lines].any()) and not self.dirty
            self.key = key
            if any(r.kind == "F" and r.line < H for r in q[1:]):
                return self._fine(fr, q, old, cuts)
            if same:
                for k in ("idx", "src", "sid", "drop", "rgb", "used", "table", "scroll", "pa", "pb"):
                    setattr(fr, k, getattr(old, k))
                fr.fresh = False
            else:
                parts = [ch.draw(c[1], c[0], cuts[i + 1][0] if i + 1 < len(cuts) else H, fr.on) for i, c in enumerate(cuts)]
                fr.idx, fr.src, fr.sid = (np.concatenate([p_[k] for p_ in parts]) if len(parts) > 1 else parts[0][k] for k in range(3))
                fr.drop = [d for p_ in parts for d in p_[3]]
                fr.pa, fr.pb = ch.pens if len(parts) == 1 else (None, None)
                fr.used = np.logical_or.reduce([p_[4] for p_ in parts])
                fr.rgb = np.take_along_axis(fr.pals, fr.idx.astype(np.int64), 1)
                fr.table = ch.vram[2044:2048].reshape(128, 4)[:125].copy()
                r = a.regs.astype(int)
                fr.scroll = (r[19] % 8 + 8 * r[20], (r[17] + 256 * r[18]) & 511, r[23] % 8 + 8 * r[24], (r[21] + 256 * r[22]) & 511)
                fr.fresh = old is None or not np.array_equal(fr.rgb, old.rgb)
        # what came into the memory while the picture was drawn
        fr.amid = (0, 0)
        fr.amid_lines = None
        fr.end = None                                           # (the entries as the memory at the picture's end gives them, where it changed under the beam)
        self.dirty = False
        for r in q[1:]:
            ch.put(r.lines, r.data)
            if want and r.line <= 212 and len(r.lines) and fr.used[r.lines].any():
                self.dirty = True
                fr.amid_lines = r.lines if fr.amid_lines is None else np.concatenate([fr.amid_lines, r.lines])
        if self.dirty and amid:
            idx, *_ = ch.draw(a.regs, 0, H, fr.on)
            fr.end = idx
            d = np.take_along_axis(fr.pals, idx.astype(np.int64), 1) != fr.rgb
            if fr.mid:
                d[fr.mid[0][0]:] = False
            fr.amid = (int(d.sum()), int(d.any(1).sum()))
        return fr


    def _fine(self, fr, q, old, cuts):
        """the picture from the memory as the beam met it (eyes.tcl's ey_fine: a sample every few lines): the lines from one sample to the next with what the
        memory held at the first of the two; fr.amid: the dots that the second one's memory gives another colour (nobody knows which of the two was seen)"""
        ch = self.chip
        a = q[0]

        def lines(y0, y1):
            out = []
            for i, (at, regs) in enumerate(cuts):
                s, e = max(at, y0), min(cuts[i + 1][0] if i + 1 < len(cuts) else H, y1)
                if s < e:
                    out.append(ch.draw(regs, s, e, fr.on))
            return out
        parts, later, y0 = [], [], 0
        fr.table = ch.vram[2044:2048].reshape(128, 4)[:125].copy()
        for r in q[1:]:
            y1 = min(max(r.line, y0), H)
            parts += lines(y0, y1)
            ch.put(r.lines, r.data)
            later += lines(y0, y1)
            y0 = y1
        parts += lines(y0, H)
        fr.idx, fr.src, fr.sid = (np.concatenate([p[k] for p in parts]) for k in range(3))
        fr.drop = [d for p in parts for d in p[3]]
        fr.used = np.logical_or.reduce([p[4] for p in parts])
        fr.pa = fr.pb = None
        fr.rgb = np.take_along_axis(fr.pals, fr.idx.astype(np.int64), 1)
        k = np.concatenate([p[0] for p in later])
        fr.end = fr.idx.copy()
        fr.end[:len(k)] = k
        d = np.take_along_axis(fr.pals[:len(k)], k.astype(np.int64), 1) != fr.rgb[:len(k)]
        fr.amid, fr.amid_lines = (int(d.sum()), int(d.any(1).sum())), None
        r = a.regs.astype(int)
        fr.scroll = (r[19] % 8 + 8 * r[20], (r[17] + 256 * r[18]) & 511, r[23] % 8 + 8 * r[24], (r[21] + 256 * r[22]) & 511)
        fr.fresh = old is None or not np.array_equal(fr.rgb, old.rgb)
        self.dirty = True                                       # (the next frame is drawn anew)
        return fr


def png(pics, out, cols=None, scale=2, names=None):
    from PIL import Image, ImageDraw
    cols = cols or len(pics)
    rows = -(-len(pics) // cols)
    h, w = pics[0].shape[:2]
    sheet = Image.new("RGB", (cols * (w * scale + 4), rows * (h * scale + 14)), (60, 0, 60))
    dr = ImageDraw.Draw(sheet)
    for i, p in enumerate(pics):
        a = to_rgb(p) if p.ndim == 2 else p
        im = Image.fromarray(a).resize((w * scale, h * scale), Image.NEAREST)
        x, y = i % cols * (w * scale + 4) + 2, i // cols * (h * scale + 14) + 1
        sheet.paste(im, (x, y))
        if names:
            dr.text((x, y + h * scale), names[i], fill=(255, 255, 255))
    sheet.save(out)


def main(argv):
    if len(argv) >= 2 and argv[0] == "--check":
        import shot
        import v9990screen as V
        bad = 0
        for p in argv[1:]:
            ref, notes = shot.frame(p)
            d = V.load(p)
            c = Chip()
            c.put(np.arange(4096), np.frombuffer(bytes(d.vram), np.uint8).reshape(4096, 128))
            r13 = {}
            for ln in open(f"{p}.v9r13"):
                f = ln.split()
                if f[0] not in ("bad", "vram", "lines"):
                    r13[int(f[0])] = int(f[1])
            cuts = sorted(r13)
            parts = []
            for i, y in enumerate(cuts):
                g = np.array(d.regs, np.uint8)
                g[13] = r13[y]
                parts.append(c.draw(g, y, cuts[i + 1] if i + 1 < len(cuts) else H, bool(d.regs[8] & 0x80)))
            idx = np.concatenate([q[0] for q in parts])
            pal = np.array(V.line_palettes(d), np.int64)
            mine = np.take_along_axis(pal, idx.astype(np.int64)[:, :, None].repeat(3, 2), 1) if d.regs[8] & 0x80 else np.zeros((H, W, 3), np.int64)
            k = int((mine != ref).any(2).sum())
            bad += k > 0
            print(f"{Path(p).name}: {'the same' if not k else f'{k} dots differ'}  drops {len([1 for q in parts for _ in q[3]])}")
        return 1 if bad else 0
    if len(argv) >= 4 and argv[0] in ("--png", "--strip"):
        f = Film(Path(argv[1]) / "ey.bin")
        pics, names = [], []
        if argv[0] == "--strip":
            t0, n = float(argv[3]), int(argv[4])
            for fr in f.frames(t0, t0 + (n + 0.5) * FRAME):
                pics.append(fr.rgb)
                names.append(f"{fr.t:.3f}{'' if fr.fresh else ' ='}")
        else:
            ts = sorted(float(x) for x in argv[3:])
            for fr in f.frames(ts[0] - FRAME, ts[-1] + FRAME):
                if ts and fr.t + FRAME > ts[0]:
                    pics.append(fr.rgb)
                    names.append(f"{fr.t:.3f}")
                    ts.pop(0)
        png(pics, argv[2], min(4, len(pics)), 2, names)
        return 0
    if len(argv) >= 6 and argv[0] == "--every":
        t0, t1, step = (float(v) for v in argv[3:6])
        cols, rows, scale = (int(v) for v in (argv[6:9] + ["8", "6", "1"][len(argv[6:9]):]))
        pics, names, k, want = [], [], 0, t0
        for fr in Film(Path(argv[1]) / "ey.bin").frames(t0, t1, amid=False):
            if fr.t >= want:
                want = max(want + step, fr.t + FRAME / 2)
                pics.append(fr.rgb)
                s = fr.s
                names.append(f"{fr.t:.2f} r{s['round']} {s['camx']},{s['camy']}" + ("" if s["flow"] == 0 and s["hold"] == 0 else f" f{s['flow']}h{s['hold']}"))
                if len(pics) == cols * rows:
                    png(pics, f"{argv[2]}_{k:02d}.png", cols, scale, names)
                    pics, names, k = [], [], k + 1
        if pics:
            png(pics, f"{argv[2]}_{k:02d}.png", cols, scale, names)
            k += 1
        print(f"{k} sheets")
        return 0
    if len(argv) >= 9 and argv[0] == "--crop":
        t0, t1 = float(argv[3]), float(argv[4])
        x0, y0, x1, y1 = (int(v) for v in argv[5:9])
        zoom, cols = (int(v) for v in (argv[9:11] + ["4", "8"][len(argv[9:11]):]))
        pics, names, stood = [], [], []
        for fr in Film(Path(argv[1]) / "ey.bin").frames(t0, t1, amid=False):
            c = fr.rgb[y0:y1, x0:x1]
            if pics and np.array_equal(c, pics[-1]):
                stood[-1] += 1
                continue
            pics.append(c)
            stood.append(1)
            names.append(f"{fr.t:.3f}")
        png(pics, argv[2], min(cols, len(pics)), zoom, [f"{n} {k}" for n, k in zip(names, stood)])
        print(f"{argv[2]}: {len(pics)} pictures")
        return 0
    if len(argv) == 2 and argv[0] == "--trust":
        last = a = None
        gaps = far = palw = regw = 0
        clocks = np.zeros(1368 // 57, int)
        amid = 0
        for r in records(Path(argv[1]) / "ey.bin"):
            if r.kind != "A":
                continue
            if last is not None:
                gaps += r.n != last.n + 1
                far += abs(r.t - last.t - (r.n - last.n) * FRAME) > LINE
                pal, regs = last.pal.copy(), last.regs.copy()
                for t, k, x, y in r.ev:
                    if k == 1:
                        pal[(x - (2 if x & 3 == 0 else 1)) & 255] = y
                        ln = (t - last.t) / LINE
                        clocks[int(ln % 1 * 1368) // 57] += 1
                        amid += 0 <= ln < 212 and 252 <= ln % 1 * 1368 < 1276
                    else:
                        regs[x] = y
                k = np.arange(256) & 3 != 3
                palw += not np.array_equal(pal[k] & 31, r.pal[k] & 31)
                regw += not np.array_equal(regs[15:29], r.regs[15:29])
            else:
                first = r
            last = r
        print(f"{last.n - first.n + 1} frames from {first.t:.3f} s to {last.t:.3f} s: {gaps} out of row, {far} off their time by a line or more; palette not as written {palw}, "
              f"registers 15-28 not as written {regw}; palette bytes by the line's clock (57 a step): {clocks.tolist()}, amid a picture's dots {amid}")
        return 1 if gaps or far or palw or regw else 0
    if len(argv) == 2 and argv[0] == "--info":
        n = b = 0
        kinds = {}
        first = last = 0
        for r in records(Path(argv[1]) / "ey.bin"):
            kinds[r.kind] = kinds.get(r.kind, 0) + 1
            first = first or r.t
            last = r.t
            b += len(r.lines)
        print(f"{kinds} from {first:.3f} s to {last:.3f} s, {b} lines of VRAM")
        return 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
