"""YM1: replay an openMSX log of the V9990's port writes (ym1run.tcl) on its VRAM dump, with P1's commands under
variant semantics, and render the page shown at given times.
  V0  openMSX's (V9990CmdEngine.cc): the source pixel from SX9's layer, the write to DX9's layer only (its WM byte)
  V1  the write mask taken literally: the destination's address written in BOTH layers, each by its own WM byte
  V2  no crossing: the source pixel read from the destination's layer (SX9 ignored)
  V3  V1 and V2
Usage: replay.py LOG_PREFIX OUTDIR VARIANT T0 T1 STEP [CHECK]"""
import sys
import numpy as np
from PIL import Image

pre, out, var, t0, t1, step = sys.argv[1], sys.argv[2], sys.argv[3], *map(float, sys.argv[4:7])
check = len(sys.argv) > 7
vb = np.frombuffer(open(pre + '.t0.v9vram', 'rb').read(), np.uint8)
pix = np.empty(0x100000, np.uint8)
pix[0::2] = vb >> 4
pix[1::2] = vb & 15
regs = [0] * 64
pal = np.zeros((64, 3), np.uint8)
pp = 0
wa = 0
stats = []


def pidx(x, y):
    a = ((x & 0x200) << 9) | ((y * 128 + ((x & 0xFF) >> 1)) & 0x3FFFF)
    return 2 * a + (x & 1)


def lop(src, dst, op):
    out = np.zeros_like(dst)
    for b in range(4):
        s = (src >> b) & 1
        d = (dst >> b) & 1
        out |= (((op >> (s * 2 + d)) & 1) << b).astype(np.uint8)
    return out


def execute(t):
    op = regs[52] >> 4
    sx = regs[32] | (regs[33] & 7) << 8
    sy = regs[34] | (regs[35] & 15) << 8
    dx = regs[36] | (regs[37] & 7) << 8
    dy = regs[38] | (regs[39] & 15) << 8
    nx = (regs[40] | (regs[41] & 7) << 8) or 2048
    ny = (regs[42] | (regs[43] & 15) << 8) or 4096
    arg, lo = regs[44], regs[45]
    wm = regs[46] | regs[47] << 8
    fc = regs[48] | regs[49] << 8
    stats.append((t, op, sx, sy, dx, dy, nx, ny, arg, lo, wm))
    if op not in (2, 4):
        return
    sgx = -1 if arg & 4 else 1
    sgy = -1 if arg & 8 else 1
    i = np.arange(nx)
    j = np.arange(ny)
    DX = (dx + sgx * i) & 0x7FF
    DY = (dy + sgy * j) & 0xFFF
    X, Y = np.meshgrid(DX, DY)
    di = pidx(X, Y)
    dlay = (X >> 9) & 1
    if op == 2:
        src = np.where(dlay == 1, (fc >> 8) & 15, fc & 15).astype(np.uint8)
    else:
        SX = (sx + sgx * i) & 0x7FF
        SY = (sy + sgy * j) & 0xFFF
        XS, YS = np.meshgrid(SX, SY)
        if var in ('V2', 'V3'):
            XS = (XS & ~0x200) | (X & 0x200)
        src = pix[pidx(XS, YS)]
    keep = np.ones(src.shape, bool) if not (lo & 0x10) else (src != 0)
    lanes = [None] if var in ('V0', 'V2') else [0, 1]
    for lane in lanes:
        if lane is None:
            idx = di
            wb = np.where(dlay == 1, wm >> 8, wm & 255)
        else:
            idx = (di & ~(1 << 19)) | (lane << 19)
            wb = np.full(di.shape, (wm >> 8) if lane else (wm & 255))
        nib = np.where((X & 1) == 0, wb >> 4, wb & 15).astype(np.uint8)
        dst = pix[idx]
        new = lop(src, dst, lo & 15)
        res = (dst & ~nib) | (new & nib)
        res = np.where(keep, res, dst)
        pix[idx.ravel()] = res.ravel()


def render():
    r13 = regs[13]
    scay = regs[17] | (regs[18] & 31) << 8
    scax = (regs[19] & 7) | regs[20] << 3
    scbx = (regs[23] & 7) | regs[24] << 3
    ys = np.arange(212)[:, None]
    xs = np.arange(256)[None, :]
    if scay < 216:
        page = 1 if scax == 256 else 0
        a = pix[pidx(xs, (ys + scay + page * 256) & 0x7FF)]
    else:
        a = np.zeros((212, 256), np.uint8)
    b = pix[pidx(xs + 512, ys)] if scbx == 256 else np.zeros((212, 256), np.uint8)
    ent = np.where(a != 0, a + ((r13 >> 2) & 3) * 16, np.where(b != 0, b + ((r13 >> 4) & 3) * 16, regs[15] & 63))
    return (pal[ent].astype(np.uint16) * 255 // 31).astype(np.uint8)


frames = []
nxt = t0
for line in open(pre + '.log'):
    p = line.split()
    t = float(p[1])
    while nxt <= t and nxt <= t1:
        frames.append((nxt, render()))
        nxt += step
    k = p[0]
    if k == 'D':
        data = np.frombuffer(bytes.fromhex(p[2]), np.uint8)
        n = len(data)
        a = (wa + np.arange(n)) & 0x7FFFF if not regs[2] & 0x80 else np.full(n, wa)
        pix[2 * a] = data >> 4
        pix[2 * a + 1] = data & 15
        if not regs[2] & 0x80:
            wa = (wa + n) & 0x7FFFF
    elif k == 'R':
        r, v = int(p[2]), int(p[3], 16)
        regs[r] = v
        if r <= 2:
            wa = ((regs[2] & 7) << 16) | regs[1] << 8 | regs[0]
        elif r == 14:
            pp = v
        elif r == 52:
            execute(t)
    elif k == 'P' and p[2] == '61':
        v = int(p[3], 16)
        if pp & 3 != 3:
            pal[pp >> 2, pp & 3] = v & 31
        pp = (pp & ~3) | ((pp & 3) + 1) if (pp & 3) < 2 else ((pp >> 2) + 1 & 63) << 2
while nxt <= t1:
    frames.append((nxt, render()))
    nxt += step
cols = 8
rows = (len(frames) + cols - 1) // cols
sheet = Image.new('RGB', (cols * 260, rows * 216), (60, 60, 60))
for n, (t, f) in enumerate(frames):
    sheet.paste(Image.fromarray(f), ((n % cols) * 260 + 2, (n // cols) * 216 + 2))
sheet.save(f'{out}/sheet_{var}_{t0:.0f}_{t1:.0f}.png')
np.save(f'{out}/frames_{var}_{t0:.0f}_{t1:.0f}.npy', np.array([f for _, f in frames]))
if check:
    vb2 = np.frombuffer(open(pre + '.tE.v9vram', 'rb').read(), np.uint8)
    mine = (pix[0::2] << 4) | pix[1::2]
    d = np.nonzero(mine != vb2)[0]
    print('VRAM vs openMSX at the end: bytes differing', len(d), 'first', [hex(x) for x in d[:8]])
cnt = {}
for s in stats:
    key = (s[1], (s[2] >> 9) & 1 if s[1] == 4 else '-', (s[4] >> 9) & 1, hex(s[10]), hex(s[9]))
    cnt[key] = cnt.get(key, 0) + 1
print('commands (op, SX9, DX9, WM, LOP):', cnt)
